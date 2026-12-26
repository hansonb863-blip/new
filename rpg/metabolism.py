"""
Physiologically accurate two-compartment metabolism, Body Fat %, consumption rates,
realistic BLOAT DIGESTION (water/volume fading + surplus calorie conversion into permanent tissue),
Thanksgiving holiday feast calories, and multi-week / 1-month time-skip mechanics.
"""

import math
import re
import random
from typing import Dict, Any, List, Optional, Tuple
from rpg.data import (
    CHARACTERS,
    CAFE_MENU,
    DAYS_PER_WEEK,
    SEMESTER_WEEKS,
    THANKSGIVING_WEEK,
    INTRADAY_SLOT_HOURS,
)

RHO_FAT_KCAL_PER_KG = 9400.0   # Energy density of pure human adipose fat tissue
RHO_LEAN_KCAL_PER_KG = 1800.0  # Energy density of supporting lean/hydrated tissue
KG_TO_LBS = 2.20462

TIMESKIP_REGIMES: Dict[str, Dict[str, Any]] = {
    "generous_barista": {
        "label": "🥐 Leo's Generous Counter (Extra Breve Cream & Free Test-Batch Boxes)",
        "portion_mult": 1.32,
        "visit_mult": 1.18,
        "pal_offset": -0.02,
        "desc": "Leo spacily hands out extra 'winter mammal insulation' whipped cream and leftover pastry boxes all month.",
    },
    "normal_shifts": {
        "label": "☕ Standard Gilded Finch Shifts (Habit-Driven Café Visits)",
        "portion_mult": 1.00,
        "visit_mult": 1.00,
        "pal_offset": 0.00,
        "desc": "Regular menu portions; frequent visitors steadily soften while occasional visitors stay near maintenance.",
    },
    "cozy_crunch": {
        "label": "🌧️ Chilly Study-Booth & Exam Crunch (Low Activity + Stress Pastries)",
        "portion_mult": 1.24,
        "visit_mult": 1.25,
        "pal_offset": -0.07,
        "desc": "Cold rain and exam papers keep the girls motionless in café booths ordering second pastries for weeks.",
    },
    "tea_and_walks": {
        "label": "🍵 Light Chamomile Infusions & Campus Walks (Settle Bloat / Low Surplus)",
        "portion_mult": 0.25,
        "visit_mult": 0.55,
        "pal_offset": 0.04,
        "desc": "Leo mostly brews herbal tea; temporary glycogen/water bloat sheds away, revealing true permanent weight!",
    },
}


def compute_bmr(
    true_weight_kg: float,
    lean_mass_kg: float,
    fat_gain_kg: float,
    height_cm: float,
    age: int,
    metabolic_rate_factor: float = 1.0,
) -> float:
    """Hybrid Mifflin-St Jeor & Katch-McArdle female BMR scaled by personal metabolic efficiency."""
    mifflin = (10.0 * true_weight_kg) + (6.25 * height_cm) - (5.0 * age) - 161.0
    katch = 370.0 + (21.6 * lean_mass_kg) + (4.5 * max(0.0, fat_gain_kg))
    blended = 0.55 * mifflin + 0.45 * katch
    return blended * metabolic_rate_factor


def compute_tdee(bmr: float, effective_pal: float) -> float:
    """Total Daily Energy Expenditure = BMR * Effective Physical Activity Level."""
    return bmr * effective_pal


def partition_net_calories(
    net_kcal: float,
    current_fat_kg: float,
    is_athletic: bool = False,
) -> Tuple[float, float]:
    """Forbes / Hall NIH two-compartment energy partitioning between Adipose Fat and Lean Tissue."""
    if abs(net_kcal) < 1e-6:
        return 0.0, 0.0

    forbes_c = 6.0 if is_athletic else 4.1
    safe_fm = max(6.0, current_fat_kg)
    lean_mass_fraction = forbes_c / (forbes_c + safe_fm)
    fat_mass_fraction = 1.0 - lean_mass_fraction

    effective_rho = (fat_mass_fraction * RHO_FAT_KCAL_PER_KG) + (lean_mass_fraction * RHO_LEAN_KCAL_PER_KG)
    total_delta_kg = net_kcal / effective_rho
    return total_delta_kg * fat_mass_fraction, total_delta_kg * lean_mass_fraction


def get_weight_stage(true_gain_kg: float) -> int:
    """Maps PERMANENT tissue weight gained (kg) into 6 physical tiers (0..5) — never triggered by bloat alone!"""
    if true_gain_kg < 1.8:
        return 0
    elif true_gain_kg < 4.5:
        return 1
    elif true_gain_kg < 8.0:
        return 2
    elif true_gain_kg < 12.5:
        return 3
    elif true_gain_kg < 18.0:
        return 4
    else:
        return 5


STAGE_LABELS = {
    0: "Trim Baseline Figure (No Permanent Gain)",
    1: "Subtle Permanent Softness (+1.8–4.5 kg Real Tissue)",
    2: "Plush Permanent Curves (+4.5–8 kg Real Tissue)",
    3: "Rounded Silhouette & Full Curves (+8–12.5 kg Real Tissue)",
    4: "Lush, Heavy Chubby Curves (+12.5–18 kg Real Tissue)",
    5: "Softly Plump & Luxuriantly Curvy (+18+ kg Real Tissue)",
}


def _classify_fit(tension_kg: float) -> str:
    if tension_kg < 1.35:
        return "Tailored & Comfortable"
    elif tension_kg < 3.5:
        return "Subtly Snug at Waist & Bust"
    elif tension_kg < 6.6:
        return "Taut Seams & Pulling Buttons"
    elif tension_kg < 10.2:
        return "Straining Fabric & Pinching Hems"
    else:
        return "Critical Seam Tension (Buttons Holding for Dear Life)"


def init_character_state(char_id: str) -> Dict[str, Any]:
    """Creates initial metabolic, Body Fat %, permanent tissue, and temporary bloat/digestion state."""
    spec = CHARACTERS[char_id]
    base_w = spec["base_weight_kg"]
    base_bf_pct = spec["base_bf_pct"]
    base_fat_kg = base_w * (base_bf_pct / 100.0)
    base_lean_kg = base_w - base_fat_kg

    bmr = compute_bmr(
        true_weight_kg=base_w,
        lean_mass_kg=base_lean_kg,
        fat_gain_kg=0.0,
        height_cm=spec["height_cm"],
        age=spec["age"],
        metabolic_rate_factor=spec["metabolic_rate_factor"],
    )
    tdee = compute_tdee(bmr, spec["activity_pal"])

    return {
        "id": char_id,
        "bloat_physiology_v2": True,
        "fat_gain_kg": 0.0,                 # Permanent adipose fat delta (kg)
        "lean_gain_kg": 0.0,                # Permanent supporting lean tissue delta (kg)
        "tissue_gain_kg": 0.0,              # fat_gain_kg + lean_gain_kg (TRUE permanent gain)
        "stomach_food_kg": 0.0,             # Physical food/liquid bolus in stomach (fades/digests per girl's hourly rate)
        "stomach_fat_g": 0.0,               # Undigested dietary fat in stomach (modulates live CCK gastric-emptying speed)
        "gastric_stretch_kg": 0.0,          # Habitual stomach capacity accommodation (+kg above base_stomach_capacity_kg)
        "glycogen_water_kg": 0.0,           # Transient carb/sodium water retention (drains per girl's hourly water rate)
        "current_meal_kcal": 0.0,           # Undigested calories currently sitting in stomach
        "unabsorbed_surplus_kcal": 0.0,     # Net surplus kcal in gut waiting to convert to tissue as bloat digests
        "converted_intraday_kcal": 0.0,     # Net surplus kcal already converted during intraday slot advances today
        "daily_displaced_kcal": 0.0,        # Regular meal kcal displaced today (capped realistically at one ~650 kcal dinner!)
        "last_bloat_faded_kg": 0.0,         # How much temporary bloat mass faded away on most recent slot/night
        "last_bloat_converted_kg": 0.0,     # How much permanent tissue synthesized as that bloat digested
        "wardrobe_allowance_kg": 0.0,
        "cafe_visits": 0,
        "pastries_eaten": 0,
        "thanksgiving_feasts": 0,
        "thanksgiving_kcal_total": 0,
        "cafe_habit": spec["base_cafe_visit_prob"],
        "affection": 12 if char_id != "delphine" else 18,
        "flustered": 10 if char_id != "delphine" else 25,
        "bet_determination": 80 if char_id == "delphine" else 0,
        "last_tdee": round(tdee),
        "last_intake": round(tdee),
        "last_cafe_kcal": 0,
        "last_order_names": [],
        "true_weight_history": [round(base_w, 2)],
        "weight_history": [round(base_w, 2)],
        "bf_history": [round(base_bf_pct, 2)],
    }


def _upgrade_legacy_char_state(char_state: Dict[str, Any]) -> None:
    """Seamlessly upgrades older save files and heals stuck v1 morning glycogen_water_kg bloat."""
    cid = char_state["id"]
    spec = CHARACTERS[cid]
    if "fat_gain_kg" not in char_state:
        tg = float(char_state.get("tissue_gain_kg", 0.0))
        fat_share = 0.72 if cid == "ione" else 0.82
        char_state["fat_gain_kg"] = tg * fat_share
        char_state["lean_gain_kg"] = tg * (1.0 - fat_share)
    char_state["tissue_gain_kg"] = float(char_state.get("fat_gain_kg", 0.0)) + float(char_state.get("lean_gain_kg", 0.0))
    char_state.setdefault("stomach_food_kg", 0.0)
    char_state.setdefault("stomach_fat_g", 0.0)
    if "gastric_stretch_kg" not in char_state:
        # Backfill realistic stomach stretching on existing saves from prior pastries & gained weight
        pastries = int(char_state.get("pastries_eaten", 0))
        s_rate = float(spec.get("gastric_stretch_rate", 0.016))
        max_s = float(spec.get("max_gastric_stretch_kg", 0.55))
        char_state["gastric_stretch_kg"] = round(min(max_s, pastries * s_rate * 0.45), 3)
    char_state.setdefault("glycogen_water_kg", 0.0)
    char_state.setdefault("current_meal_kcal", 0.0)
    char_state.setdefault("unabsorbed_surplus_kcal", 0.0)
    char_state.setdefault("converted_intraday_kcal", 0.0)
    char_state.setdefault("daily_displaced_kcal", 0.0)
    char_state.setdefault("last_bloat_faded_kg", 0.0)
    char_state.setdefault("last_bloat_converted_kg", 0.0)
    char_state.setdefault("thanksgiving_feasts", 0)
    char_state.setdefault("thanksgiving_kcal_total", 0)

    # One-time migration fix: clear phantom stuck water bloat from older saves when stomach is already empty
    if not char_state.get("bloat_physiology_v2"):
        if float(char_state.get("stomach_food_kg", 0.0)) < 0.05 and float(char_state.get("current_meal_kcal", 0.0)) < 50:
            old_water = float(char_state.get("glycogen_water_kg", 0.0))
            if old_water > 0.0:
                healed_water = round(old_water * 0.10, 3)
                char_state["glycogen_water_kg"] = 0.0 if healed_water < 0.08 else healed_water
                char_state["last_bloat_faded_kg"] = round(old_water - char_state["glycogen_water_kg"], 2)
        char_state["bloat_physiology_v2"] = True

    base_w = spec["base_weight_kg"]
    if "true_weight_history" not in char_state:
        wh = char_state.get("weight_history", [base_w])
        char_state["true_weight_history"] = list(wh)
    if "bf_history" not in char_state:
        base_fat = base_w * (spec["base_bf_pct"] / 100.0)
        wh = char_state.get("true_weight_history", [base_w])
        char_state["bf_history"] = [
            round(((base_fat + max(0.0, (w - base_w) * 0.80)) / max(40.0, w)) * 100.0, 2)
            for w in wh
        ]


def get_gastric_capacity_kg(char_state: Dict[str, Any]) -> float:
    """Returns comfortable stomach capacity (kg), expanding individually as regular pastries stretch gastric compliance."""
    _upgrade_legacy_char_state(char_state)
    spec = CHARACTERS[char_state["id"]]
    base_cap = float(spec.get("base_stomach_capacity_kg", 0.82))
    max_stretch = float(spec.get("max_gastric_stretch_kg", 0.55))
    stretch = min(max_stretch, max(0.0, float(char_state.get("gastric_stretch_kg", 0.0))))
    return round(base_cap + stretch, 2)


def get_effective_hourly_digestion_rates(char_state: Dict[str, Any]) -> Tuple[float, float]:
    """
    Returns (hourly_stomach_rate, hourly_water_rate) tailored to THIS girl's individual physiology AND current weight:
      1. Personal baseline speed (Saskia 12.5%/hr up to Ione 25.0%/hr).
      2. Individual weight-gain motility & water-clearance slowdown (`digestion_slowdown_per_kg` up to `digestion_max_slowdown`)
         as gained adipose curves & snug outfits reduce brisk movement (and recovers if she trims back down!).
      3. Live dietary-fat CCK slowing when rich butterfat/ganache (>25g) is currently digesting.
    """
    _upgrade_legacy_char_state(char_state)
    spec = CHARACTERS[char_state["id"]]
    base_stomach_hr = float(spec.get("hourly_stomach_digestion_rate", 0.175))
    base_water_hr = float(spec.get("hourly_water_clearance_rate", 0.140))

    true_gain_kg = max(0.0, float(char_state.get("fat_gain_kg", 0.0)) + float(char_state.get("lean_gain_kg", 0.0)))
    slow_per_kg = float(spec.get("digestion_slowdown_per_kg", 0.011))
    max_slow = float(spec.get("digestion_max_slowdown", 0.22))
    weight_slowdown = min(max_slow, true_gain_kg * slow_per_kg)
    water_weight_slowdown = weight_slowdown * 0.90

    stomach_fat = max(0.0, float(char_state.get("stomach_fat_g", 0.0)))
    cck_fat_slowdown = max(0.88, 1.0 - max(0.0, stomach_fat - 25.0) * 0.0022)

    eff_stomach_hr = min(0.42, max(0.075, base_stomach_hr * (1.0 - weight_slowdown) * cck_fat_slowdown))
    eff_water_hr = min(0.36, max(0.065, base_water_hr * (1.0 - water_weight_slowdown)))
    return eff_stomach_hr, eff_water_hr


def decay_intraday_bloat(
    char_state: Dict[str, Any],
    overnight: bool = False,
    hours_elapsed: float = 4.5,
) -> Dict[str, float]:
    """
    Models individualized hourly intraday digestion across `hours_elapsed` (or overnight):
      1. Uses each girl's personal hourly stomach-emptying & water-clearance rates:
         remaining_stomach = stomach * (1 - r_stomach_hr) ** hours_elapsed
         remaining_water   = water   * (1 - r_water_hr)   ** hours_elapsed
      2. Physical water/fluid volume excretes/exhales -> BLOAT FADES at her personal pace
         (fast for Ione & Léonie, lingering into evening for Delphine, Maëlys & Saskia!).
      3. The digested fraction of unabsorbed_surplus_kcal converts via Forbes/Hall partitioning
         into actual permanent fat/lean tissue.
    """
    _upgrade_legacy_char_state(char_state)
    cid = char_state["id"]
    spec = CHARACTERS[cid]
    base_w = spec["base_weight_kg"]
    base_fat_kg = base_w * (spec["base_bf_pct"] / 100.0)
    cur_fat_kg = max(5.0, base_fat_kg + char_state["fat_gain_kg"])

    eff_stomach_hr, eff_water_hr = get_effective_hourly_digestion_rates(char_state)
    before_bloat = float(char_state["stomach_food_kg"]) + float(char_state["glycogen_water_kg"])
    converted_tissue_kg = 0.0

    if overnight:
        sleep_hrs = max(9.0, hours_elapsed)
        absorbed_surplus = float(char_state.get("unabsorbed_surplus_kcal", 0.0))
        if absorbed_surplus > 1.0:
            d_fat, d_lean = partition_net_calories(
                net_kcal=absorbed_surplus,
                current_fat_kg=cur_fat_kg,
                is_athletic=(cid == "ione"),
            )
            char_state["fat_gain_kg"] = max(-2.5, char_state["fat_gain_kg"] + d_fat)
            char_state["lean_gain_kg"] = max(-1.0, char_state["lean_gain_kg"] + d_lean)
            char_state["tissue_gain_kg"] = char_state["fat_gain_kg"] + char_state["lean_gain_kg"]
            char_state["converted_intraday_kcal"] = float(char_state.get("converted_intraday_kcal", 0.0)) + absorbed_surplus
            converted_tissue_kg = d_fat + d_lean

        char_state["unabsorbed_surplus_kcal"] = 0.0
        char_state["stomach_food_kg"] = 0.0
        char_state["stomach_fat_g"] = 0.0
        char_state["current_meal_kcal"] = 0.0

        new_water = round(float(char_state["glycogen_water_kg"]) * ((1.0 - eff_water_hr) ** sleep_hrs), 3)
        char_state["glycogen_water_kg"] = 0.0 if new_water < 0.08 else new_water
    else:
        hrs = max(0.5, float(hours_elapsed))
        stomach_retained = (1.0 - eff_stomach_hr) ** hrs
        emptied_share = 1.0 - stomach_retained
        water_retained = (1.0 - eff_water_hr) ** hrs

        absorbed_surplus = float(char_state.get("unabsorbed_surplus_kcal", 0.0)) * emptied_share
        if absorbed_surplus > 4.0:
            d_fat, d_lean = partition_net_calories(
                net_kcal=absorbed_surplus,
                current_fat_kg=cur_fat_kg,
                is_athletic=(cid == "ione"),
            )
            char_state["fat_gain_kg"] = max(-2.5, char_state["fat_gain_kg"] + d_fat)
            char_state["lean_gain_kg"] = max(-1.0, char_state["lean_gain_kg"] + d_lean)
            char_state["tissue_gain_kg"] = char_state["fat_gain_kg"] + char_state["lean_gain_kg"]
            char_state["unabsorbed_surplus_kcal"] = round(
                max(0.0, float(char_state["unabsorbed_surplus_kcal"]) - absorbed_surplus), 1
            )
            char_state["converted_intraday_kcal"] = float(char_state.get("converted_intraday_kcal", 0.0)) + absorbed_surplus
            converted_tissue_kg = d_fat + d_lean
        elif float(char_state.get("unabsorbed_surplus_kcal", 0.0)) <= 4.0:
            char_state["unabsorbed_surplus_kcal"] = 0.0

        rem_stomach = round(float(char_state["stomach_food_kg"]) * stomach_retained, 3)
        rem_fat_g = round(float(char_state.get("stomach_fat_g", 0.0)) * stomach_retained, 1)
        rem_kcal = round(float(char_state["current_meal_kcal"]) * stomach_retained, 1)
        if rem_stomach < 0.05 or rem_kcal < 40.0:
            char_state["stomach_food_kg"] = 0.0
            char_state["stomach_fat_g"] = 0.0
            char_state["current_meal_kcal"] = 0.0
            char_state["unabsorbed_surplus_kcal"] = 0.0
        else:
            char_state["stomach_food_kg"] = rem_stomach
            char_state["stomach_fat_g"] = rem_fat_g
            char_state["current_meal_kcal"] = rem_kcal

        rem_water = round(float(char_state["glycogen_water_kg"]) * water_retained, 3)
        char_state["glycogen_water_kg"] = 0.0 if rem_water < 0.06 else rem_water

    after_bloat = float(char_state["stomach_food_kg"]) + float(char_state["glycogen_water_kg"])
    faded_kg = max(0.0, before_bloat - after_bloat)
    if before_bloat > 0.05:
        char_state["last_bloat_faded_kg"] = round(faded_kg, 2)
        char_state["last_bloat_converted_kg"] = round(max(0.0, converted_tissue_kg), 3)
    else:
        char_state["last_bloat_faded_kg"] = 0.0
        char_state["last_bloat_converted_kg"] = 0.0

    return {
        "bloat_faded_kg": round(faded_kg, 3),
        "tissue_converted_kg": round(converted_tissue_kg, 4),
        "hourly_rate_pct": round(eff_stomach_hr * 100.0, 1),
    }


def settle_bloat_via_tea_and_walk(char_state: Dict[str, Any], walk_hours: float = 1.75) -> Dict[str, float]:
    """
    Warm herbal tea + brisk campus walk accelerates THIS girl's personal hourly digestion/water clearance
    by 1.55x across `walk_hours` AND burns active walking kcal scaled by her body mass & PAL!
    """
    _upgrade_legacy_char_state(char_state)
    spec = CHARACTERS[char_state["id"]]
    eff_stomach_hr, eff_water_hr = get_effective_hourly_digestion_rates(char_state)
    before_bloat = float(char_state["stomach_food_kg"]) + float(char_state["glycogen_water_kg"])

    # Walking energy burn scales naturally with her weight & athletic stride (115 - 165 kcal)
    walk_burn_cap = round(95.0 + (spec["activity_pal"] * 38.0), 1)
    pending = float(char_state.get("unabsorbed_surplus_kcal", 0.0))
    burned_off = min(pending, walk_burn_cap)
    char_state["unabsorbed_surplus_kcal"] = round(max(0.0, pending - burned_off), 1)

    boosted_s_hr = min(0.55, eff_stomach_hr * 1.65)
    boosted_w_hr = min(0.48, eff_water_hr * 1.70)
    stomach_ret = (1.0 - boosted_s_hr) ** walk_hours
    water_ret = (1.0 - boosted_w_hr) ** walk_hours

    rem_stomach = round(float(char_state["stomach_food_kg"]) * stomach_ret, 3)
    rem_fat_g = round(float(char_state.get("stomach_fat_g", 0.0)) * stomach_ret, 1)
    rem_kcal = round(float(char_state["current_meal_kcal"]) * stomach_ret, 1)
    if rem_stomach < 0.05 or rem_kcal < 40.0:
        char_state["stomach_food_kg"] = 0.0
        char_state["stomach_fat_g"] = 0.0
        char_state["current_meal_kcal"] = 0.0
    else:
        char_state["stomach_food_kg"] = rem_stomach
        char_state["stomach_fat_g"] = rem_fat_g
        char_state["current_meal_kcal"] = rem_kcal

    rem_water = round(float(char_state["glycogen_water_kg"]) * water_ret, 3)
    char_state["glycogen_water_kg"] = 0.0 if rem_water < 0.06 else rem_water

    after_bloat = float(char_state["stomach_food_kg"]) + float(char_state["glycogen_water_kg"])
    faded = max(0.0, before_bloat - after_bloat)
    char_state["last_bloat_faded_kg"] = round(faded, 2)
    char_state["last_bloat_converted_kg"] = 0.0
    return {"bloat_faded_kg": round(faded, 3), "kcal_walked_off": round(burned_off, 1)}


def get_character_metrics(char_state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Computes strictly separated metrics for:
      - PERMANENT TRUE TISSUE WEIGHT & BODY FAT % (never inflated by stomach food or transient water)
      - TEMPORARY BLOAT (stomach food/drink bolus + glycogen-bound water, expanding waist ONLY)
    """
    _upgrade_legacy_char_state(char_state)
    cid = char_state["id"]
    spec = CHARACTERS[cid]

    base_w = spec["base_weight_kg"]
    base_bf_pct = spec["base_bf_pct"]
    base_fat_kg = base_w * (base_bf_pct / 100.0)
    base_lean_kg = base_w - base_fat_kg

    fat_kg = max(5.0, base_fat_kg + char_state["fat_gain_kg"])
    lean_true_kg = max(30.0, base_lean_kg + char_state["lean_gain_kg"])
    true_w = fat_kg + lean_true_kg
    true_gain_kg = true_w - base_w

    stomach_bloat_kg = max(0.0, float(char_state["stomach_food_kg"]))
    water_bloat_kg = max(0.0, float(char_state["glycogen_water_kg"]))
    total_bloat_kg = stomach_bloat_kg + water_bloat_kg

    scale_total_w = true_w + total_bloat_kg
    gained_scale_kg = scale_total_w - base_w

    body_fat_pct = (fat_kg / true_w) * 100.0
    delta_bf_pct = body_fat_pct - base_bf_pct

    height_m = spec["height_cm"] / 100.0
    bmi = true_w / (height_m * height_m)
    bmr = compute_bmr(
        true_weight_kg=true_w,
        lean_mass_kg=lean_true_kg,
        fat_gain_kg=char_state["fat_gain_kg"],
        height_cm=spec["height_cm"],
        age=spec["age"],
        metabolic_rate_factor=spec["metabolic_rate_factor"],
    )
    tdee = compute_tdee(bmr, spec["activity_pal"])

    permanent_weighted_gain = max(0.0, (char_state["fat_gain_kg"] * 1.05) + (char_state["lean_gain_kg"] * 0.75))
    base_m = spec["measurements_base_cm"]
    rates = spec["gain_cm_per_kg"]

    bust_cm = base_m["bust"] + (permanent_weighted_gain * rates["bust"])
    resting_waist_cm = base_m["waist"] + (permanent_weighted_gain * rates["waist"])
    hips_cm = base_m["hips"] + (permanent_weighted_gain * rates["hips"])
    thigh_cm = base_m["thigh"] + (permanent_weighted_gain * rates["thigh"])

    bloat_waist_cm = (stomach_bloat_kg * 3.10) + (water_bloat_kg * 1.05)
    live_waist_cm = resting_waist_cm + bloat_waist_cm

    resting_tension_kg = max(0.0, true_gain_kg - char_state["wardrobe_allowance_kg"])
    live_tension_kg = resting_tension_kg + (stomach_bloat_kg * 2.15) + (water_bloat_kg * 0.65)

    resting_fit_status = _classify_fit(resting_tension_kg)
    fit_status = _classify_fit(live_tension_kg)

    stage = get_weight_stage(max(0.0, true_gain_kg))

    base_cap_kg = float(spec.get("base_stomach_capacity_kg", 0.82))
    stomach_cap_kg = get_gastric_capacity_kg(char_state)
    gastric_stretch_kg = max(0.0, stomach_cap_kg - base_cap_kg)
    stretch_ratio = gastric_stretch_kg / max(0.5, base_cap_kg)
    stomach_fill_pct = min(360.0, (stomach_bloat_kg / max(0.5, stomach_cap_kg)) * 100.0)

    unabs_kcal = max(0.0, float(char_state.get("unabsorbed_surplus_kcal", 0.0)))
    pend_fat_kg, pend_lean_kg = partition_net_calories(
        net_kcal=unabs_kcal,
        current_fat_kg=fat_kg,
        is_athletic=(cid == "ione"),
    )
    pending_tissue_kg = max(0.0, pend_fat_kg + pend_lean_kg)
    current_meal_kcal = max(0.0, float(char_state.get("current_meal_kcal", 0.0)))

    if bloat_waist_cm < 0.45 and total_bloat_kg < 0.20:
        bloat_level = 0
        bloat_label = "Flat / Settled Stomach"
    elif bloat_waist_cm < 2.00 and stomach_fill_pct < 98.0:
        bloat_level = 1
        bloat_label = (
            "Comfortably Full (Stretched Appetite)" if (gastric_stretch_kg >= 0.18 and stomach_fill_pct < 75.0)
            else "Warm Post-Pastry Tummy Swell"
        )
    else:
        bloat_level = 2
        if stomach_fill_pct >= 118.0:
            bloat_label = f"Way Past Stomach Capacity ({stomach_fill_pct:.0f}% Overstuffed!)"
        elif stomach_fill_pct >= 98.0:
            bloat_label = f"At/Over Stomach Capacity ({stomach_fill_pct:.0f}% Stuffed Taut!)"
        elif gastric_stretch_kg >= 0.25 and stomach_fill_pct < 95.0:
            bloat_label = "Visibly Bloated (Yet Barely Feels Stuffed!)"
        else:
            bloat_label = "Stuffed & Tightly Bloated Tummy"

    has_real_gain = stage >= 1 or true_gain_kg >= 1.5
    has_active_bloat = bloat_level >= 1

    if not has_real_gain and not has_active_bloat:
        bvg_state = "baseline_clean"
        bvg_badge = "🌿 Trim Baseline (No Bloat, No Gain)"
    elif not has_real_gain and has_active_bloat:
        bvg_state = "bloat_only"
        bvg_badge = "🎈 Temporary Bloat Only (Fades / Digests as Hours Pass)"
    elif has_real_gain and not has_active_bloat:
        bvg_state = "actual_gain_unbloated"
        bvg_badge = "🍑 Actual Permanent Gain (Zero Active Bloat)"
    else:
        bvg_state = "gain_plus_bloat"
        bvg_badge = "🍑+🎈 Permanent Curves + Active Meal Bloat"

    # Gastric accommodation gently boosts her comfortable portion size (+up to ~18% as stomach stretches!)
    eff_consumption = spec["consumption_rate"] * (1.0 + stretch_ratio * 0.24)
    if cid == "delphine" and char_state["affection"] > 45:
        eff_consumption += min(0.16, (char_state["affection"] - 45) * 0.003)

    base_stomach_hr = float(spec.get("hourly_stomach_digestion_rate", 0.175))
    eff_stomach_hr, eff_water_hr = get_effective_hourly_digestion_rates(char_state)
    digestion_delta_pct = (eff_stomach_hr - base_stomach_hr) * 100.0
    slot_hrs = INTRADAY_SLOT_HOURS.get(0, 4.5)
    slot_digestion_pct = (1.0 - ((1.0 - eff_stomach_hr) ** slot_hrs)) * 100.0
    gastric_half_life_hrs = math.log(0.5) / math.log(1.0 - eff_stomach_hr)

    return {
        "base_weight_kg": round(base_w, 1),
        "true_weight_kg": round(true_w, 2),
        "true_weight_lbs": round(true_w * KG_TO_LBS, 1),
        "true_gain_kg": round(true_gain_kg, 2),
        "true_gain_lbs": round(true_gain_kg * KG_TO_LBS, 1),
        "stomach_bloat_kg": round(stomach_bloat_kg, 2),
        "glycogen_water_kg": round(water_bloat_kg, 2),
        "total_bloat_kg": round(total_bloat_kg, 2),
        "current_meal_kcal": round(current_meal_kcal),
        "pending_tissue_kg": round(pending_tissue_kg, 3),
        "base_hourly_stomach_rate_pct": round(base_stomach_hr * 100.0, 1),
        "hourly_stomach_rate_pct": round(eff_stomach_hr * 100.0, 1),
        "digestion_delta_pct": round(digestion_delta_pct, 1),
        "hourly_water_rate_pct": round(eff_water_hr * 100.0, 1),
        "slot_digestion_pct": round(slot_digestion_pct, 1),
        "gastric_half_life_hrs": round(gastric_half_life_hrs, 1),
        "base_stomach_capacity_kg": round(base_cap_kg, 2),
        "stomach_capacity_kg": round(stomach_cap_kg, 2),
        "gastric_stretch_kg": round(gastric_stretch_kg, 2),
        "stomach_fill_pct": round(stomach_fill_pct, 0),
        "digestion_label": spec.get("digestion_label", "Balanced Digestion"),
        "last_bloat_faded_kg": round(float(char_state.get("last_bloat_faded_kg", 0.0)), 2),
        "last_bloat_converted_kg": round(float(char_state.get("last_bloat_converted_kg", 0.0)), 3),
        "total_weight_kg": round(scale_total_w, 2),
        "total_weight_lbs": round(scale_total_w * KG_TO_LBS, 1),
        "gained_kg": round(gained_scale_kg, 2),
        "gained_lbs": round(gained_scale_kg * KG_TO_LBS, 1),
        "base_bf_pct": round(base_bf_pct, 1),
        "body_fat_pct": round(body_fat_pct, 1),
        "delta_bf_pct": round(delta_bf_pct, 1),
        "fat_mass_kg": round(fat_kg, 2),
        "lean_mass_kg": round(lean_true_kg, 2),
        "bmi": round(bmi, 1),
        "bmr": round(bmr),
        "tdee": round(tdee),
        "metabolic_factor": spec["metabolic_rate_factor"],
        "consumption_rate": round(eff_consumption, 2),
        "thanksgiving_feast_kcal": spec["thanksgiving_feast_kcal"],
        "bust_cm": round(bust_cm, 1),
        "resting_waist_cm": round(resting_waist_cm, 1),
        "bloat_waist_cm": round(bloat_waist_cm, 1),
        "waist_cm": round(live_waist_cm, 1),
        "hips_cm": round(hips_cm, 1),
        "thigh_cm": round(thigh_cm, 1),
        "unacknowledged_kg": round(resting_tension_kg, 2),
        "resting_fit_status": resting_fit_status,
        "fit_status": fit_status,
        "stage": stage,
        "stage_label": STAGE_LABELS[stage],
        "bloat_level": bloat_level,
        "bloat_label": bloat_label,
        "bloat_vs_gain_state": bvg_state,
        "bloat_vs_gain_badge": bvg_badge,
    }


MAX_DAILY_DISPLACED_DINNER_KCAL = 650.0  # Even stuffed past capacity, skipping dinner can only displace ~1 normal meal!

# Profiles for off-menu or generic roleplay treats ("five strawberry tarts", "5 drinks", "a dozen donuts", etc.)
_GENERIC_TREAT_ARCHETYPES: List[Tuple[List[str], Dict[str, Any]]] = [
    (
        ["pie", "pecan", "pumpkin"],
        {"name": "Warm Chantilly Cream Pie Slice", "unit_noun": "cream pie slice", "is_drink": False, "serving_mass_kg": 0.29, "kcal": 940, "carbs_g": 94, "fat_g": 55, "craving_boost": 0.06},
    ),
    (
        ["tart", "tarts", "tartlet", "tartlets"],
        {"name": "House Butter-Crust Mascarpone Tart", "unit_noun": "mascarpone tart", "is_drink": False, "serving_mass_kg": 0.24, "kcal": 770, "carbs_g": 81, "fat_g": 45, "craving_boost": 0.05},
    ),
    (
        ["brioche", "brioches", "bun", "buns", "roll", "rolls"],
        {"name": "Glazed Brown-Butter Cinnamon Brioche", "unit_noun": "glazed brioche", "is_drink": False, "serving_mass_kg": 0.23, "kcal": 710, "carbs_g": 87, "fat_g": 35, "craving_boost": 0.05},
    ),
    (
        ["puff", "puffs", "chouquette", "chouquettes", "choux", "eclair", "eclairs"],
        {"name": "Double-Cream Vanilla Pastry Puff", "unit_noun": "double-cream puff", "is_drink": False, "serving_mass_kg": 0.18, "kcal": 560, "carbs_g": 60, "fat_g": 33, "craving_boost": 0.05},
    ),
    (
        ["scone", "scones", "croissant", "croissants", "danish", "danishes", "turnover", "turnovers"],
        {"name": "Buttery Clotted-Cream Bakery Scone", "unit_noun": "buttery scone", "is_drink": False, "serving_mass_kg": 0.22, "kcal": 680, "carbs_g": 74, "fat_g": 38, "craving_boost": 0.04},
    ),
    (
        ["cake", "cakes", "cheesecake", "slice", "slices", "torte", "brownie", "brownies", "ganache"],
        {"name": "Rich Dark-Ganache & Mascarpone Cake Slice", "unit_noun": "cake slice", "is_drink": False, "serving_mass_kg": 0.26, "kcal": 850, "carbs_g": 88, "fat_g": 49, "craving_boost": 0.06},
    ),
    (
        ["donut", "donuts", "doughnut", "doughnuts", "muffin", "muffins", "cupcake", "cupcakes", "cookie", "cookies", "macaron", "macarons"],
        {"name": "Custard-Filled Bakery Sweet", "unit_noun": "custard pastry", "is_drink": False, "serving_mass_kg": 0.16, "kcal": 510, "carbs_g": 61, "fat_g": 27, "craving_boost": 0.04},
    ),
    (
        ["shake", "shakes", "milkshake", "milkshakes", "frappe", "frappes", "hot chocolate", "cocoa"],
        {"name": "Whipped Heavy-Cream Café Shake", "unit_noun": "whipped-cream shake", "is_drink": True, "serving_mass_kg": 0.48, "kcal": 760, "carbs_g": 86, "fat_g": 41, "craving_boost": 0.05},
    ),
    (
        ["drink", "drinks", "latte", "lattes", "mocha", "mochas", "breve", "breves", "coffee", "coffees", "cup", "cups", "mug", "mugs", "beverage", "beverages"],
        {"name": "Steamed-Cream Specialty Café Drink", "unit_noun": "steamed-cream café drink", "is_drink": True, "serving_mass_kg": 0.45, "kcal": 625, "carbs_g": 68, "fat_g": 36, "craving_boost": 0.04},
    ),
    (
        ["box", "boxes", "platter", "platters", "tray", "trays", "basket", "baskets"],
        {"name": "Assorted Gilded Finch Pastry Box", "unit_noun": "assorted pastry box", "is_drink": False, "serving_mass_kg": 0.42, "kcal": 1280, "carbs_g": 138, "fat_g": 72, "craving_boost": 0.07},
    ),
    (
        ["pastry", "pastries", "treat", "treats", "dessert", "desserts", "sweet", "sweets", "plate", "plates", "serving", "servings"],
        {"name": "Warm House Cream Pastry", "unit_noun": "warm cream pastry", "is_drink": False, "serving_mass_kg": 0.24, "kcal": 740, "carbs_g": 80, "fat_g": 42, "craving_boost": 0.05},
    ),
]

_WORD_NUMBERS: Dict[str, float] = {
    "a": 1.0,
    "an": 1.0,
    "one": 1.0,
    "single": 1.0,
    "another": 1.0,
    "two": 2.0,
    "couple": 2.0,
    "pair": 2.0,
    "double": 2.0,
    "second": 2.0,
    "three": 3.0,
    "few": 3.0,
    "trio": 3.0,
    "triple": 3.0,
    "several": 3.5,
    "four": 4.0,
    "quadruple": 4.0,
    "five": 5.0,
    "six": 6.0,
    "seven": 7.0,
    "eight": 8.0,
    "nine": 9.0,
    "ten": 10.0,
    "eleven": 11.0,
    "twelve": 12.0,
    "dozen": 12.0,
    "fifteen": 15.0,
    "twenty": 20.0,
}

_STOPWORDS_FOR_FLAVOR = {
    "of", "the", "a", "an", "some", "those", "these", "that", "this", "her", "their", "them",
    "blank", "more", "extra", "warm", "fresh", "big", "large", "full", "whole", "entire",
    "feed", "feeds", "feeding", "give", "gives", "slide", "slides", "serve", "serves",
    "pour", "pours", "hand", "hands", "bring", "brings", "eat", "eats", "drink", "drinks",
    "till", "until", "to", "past", "over", "beyond", "stomach", "capacity", "limit", "stuffed",
    "delphine", "della", "nessa", "ione", "maelys", "maëlys", "elowen", "yselle", "saskia", "leonie", "léonie",
}


def resolve_treat_spec_from_phrase(
    phrase: str,
    fallback_item: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Matches a natural-language food/drink phrase either to an exact CAFE_MENU specialty
    or to a custom-flavored Gilded Finch treat/drink with realistic serving_mass_kg & kcal.
    """
    low = phrase.lower().strip()
    menu_by_id = {m["id"]: m for m in CAFE_MENU}

    # 1. Exact canonical Gilded Finch specialty matches
    if any(k in low for k in ["otter", "white mocha"]):
        return dict(menu_by_id["otter_mocha"])
    if any(k in low for k in ["capybara", "mascarpone tart", "salted caramel tart"]):
        return dict(menu_by_id["capybara_tart"])
    if any(k in low for k in ["red panda", "red-panda", "maple brioche"]):
        return dict(menu_by_id["red_panda_brioche"])
    if any(k in low for k in ["wombat", "breve", "hazelnut"]):
        return dict(menu_by_id["wombat_breve"])
    if any(k in low for k in ["pallas", "chouquette"]):
        return dict(menu_by_id["pallas_cat_puff"])
    if any(k in low for k in ["chipmunk", "pecan pie", "pumpkin", "thanksgiving pie"]):
        return dict(menu_by_id["pumpkin_pecan_pie"])
    if any(k in low for k in ["chamomile", "lemon balm", "herbal tea"]):
        return dict(menu_by_id["herbal_tea"])

    # 2. Generic or custom-flavored food/drink nouns (e.g., "five strawberry tarts", "5 blank tarts", "4 caramel drinks")
    for keywords, archetype in _GENERIC_TREAT_ARCHETYPES:
        matched_kw = next((kw for kw in keywords if re.search(rf"\b{re.escape(kw)}\b", low)), None)
        if matched_kw:
            # Check if the player attached a custom flavor adjective right before the noun (e.g., "strawberry tarts")
            m_flav = re.search(rf"\b([a-z][a-z\-]{{2,18}})(?:\s+([a-z][a-z\-]{{2,18}}))?\s+{re.escape(matched_kw)}\b", low)
            flavor_words: List[str] = []
            if m_flav:
                for grp in (m_flav.group(1), m_flav.group(2)):
                    if (
                        grp
                        and grp not in _STOPWORDS_FOR_FLAVOR
                        and grp not in _WORD_NUMBERS
                        and not grp.isdigit()
                    ):
                        flavor_words.append(grp)

            # If no custom flavor was named and the counter's selected menu item matches the same category, use it!
            if not flavor_words and fallback_item and fallback_item.get("kcal", 0) > 100:
                fb_low = fallback_item["name"].lower()
                if matched_kw.rstrip("s") in fb_low or (
                    archetype["is_drink"] and fallback_item.get("is_drink") and matched_kw in ("drink", "drinks", "cup", "cups", "mug", "mugs")
                ):
                    return dict(fallback_item)

            spec = dict(archetype)
            spec["id"] = f"custom_{matched_kw.rstrip('s')}"
            if flavor_words:
                singular_noun = matched_kw[:-2] if matched_kw.endswith("es") and matched_kw not in ("brioches", "cakes", "scones", "pies", "shakes", "lattes", "breves", "brownies", "cookies", "cupcakes") else matched_kw.rstrip("s")
                pretty_flavor = " ".join(w.capitalize() for w in flavor_words)
                spec["name"] = f"{pretty_flavor} {singular_noun.capitalize()}"
                spec["unit_noun"] = f"{pretty_flavor.lower()} {singular_noun}"
            return spec

    # 3. Fallback to selected counter menu item (ensuring a caloric treat if feeding for fullness)
    if fallback_item and fallback_item.get("kcal", 0) > 100:
        return dict(fallback_item)
    return dict(menu_by_id["capybara_tart"])


def _extract_quantity_from_clause(clause: str, rng: random.Random) -> Tuple[Optional[float], bool]:
    """
    Extracts a serving count from a natural-language clause.
    Returns (quantity_or_None, had_explicit_number).
    """
    low = clause.lower()

    if "half a dozen" in low or "half-dozen" in low or "half dozen" in low:
        return 6.0, True
    if re.search(r"\b(?:a\s+)?dozen\b", low):
        m_mult = re.search(r"\b(\d+|two|three)\s+dozen\b", low)
        if m_mult:
            tok = m_mult.group(1)
            mult = float(tok) if tok.isdigit() else _WORD_NUMBERS.get(tok, 1.0)
            return min(36.0, mult * 12.0), True
        return 12.0, True

    # Range like "4 or 5 tarts" or "4-5 drinks" -> organic draw in range!
    m_range = re.search(r"\b(\d{1,2})\s*(?:-|to|or)\s*(\d{1,2})\b", low)
    if m_range:
        lo, hi = float(m_range.group(1)), float(m_range.group(2))
        if 1.0 <= lo <= hi <= 40.0:
            return round(rng.uniform(lo, hi), 1), True

    # Fractional like "two and a half" / "3 and a half"
    m_half = re.search(
        r"\b(\d{1,2}|one|two|three|four|five|six|seven|eight|nine|ten)\s+and\s+a\s+half\b",
        low,
    )
    if m_half:
        tok = m_half.group(1)
        base_n = float(tok) if tok.isdigit() else _WORD_NUMBERS.get(tok, 1.0)
        return base_n + 0.5, True

    # Digit quantity like "5 tarts", "5x drinks", "x5", "5 of blank tarts"
    m_digit = re.search(r"(?:\bx\s*(\d{1,2})\b|\b(\d{1,2})(?:\.\d)?\s*x?\b)", low)
    if m_digit:
        raw_num = m_digit.group(0).lower().replace("x", "").strip()
        try:
            val = float(raw_num)
            if 1.0 <= val <= 40.0:
                return val, True
        except ValueError:
            pass

    # Word quantity like "five of blank tarts", "couple of mochas", "a few scones"
    word_keys = sorted([k for k in _WORD_NUMBERS.keys() if k not in ("a", "an")], key=len, reverse=True)
    word_pat = r"\b(" + "|".join(re.escape(k) for k in word_keys) + r")\b"
    m_word = re.search(word_pat, low)
    if m_word:
        tok = m_word.group(1)
        val = _WORD_NUMBERS[tok]
        if tok == "several":
            val = round(rng.uniform(3.0, 4.2), 1)
        elif tok == "few":
            val = round(rng.uniform(2.8, 3.5), 1)
        return val, True

    return None, False


def parse_feeding_intent_from_text(
    text: str,
    present_ids: List[str],
    default_menu_item: Optional[Dict[str, Any]] = None,
    rng: Optional[random.Random] = None,
) -> Dict[str, Any]:
    """
    Parses freeform player roleplay text for:
      - Named quantities (e.g., '5 strawberry tarts', 'five of blank tarts or drinks', '3 tarts and 2 white mochas')
      - Stomach-capacity & over-capacity feeding ('I feed them till their stomach capacity', 'past capacity', 'and more')
      - Specific target girls present in the scene (or all present girls if 'them'/'her'/unspecified).
    """
    local_rng = rng or random.SystemRandom()
    low = text.lower().strip()

    over_cap_patterns = [
        r"past\s+(?:her|their|max|full|stomach\s+)?capacity",
        r"over\s+(?:her|their|max|full|stomach\s+)?capacity",
        r"beyond\s+(?:her|their|max|full|stomach\s+)?capacity",
        r"more\s+than\s+(?:her|their)\s+(?:stomach\s+)?capacity",
        r"stomach\s+capacity\s+(?:and|or)\s+more",
        r"capacity\s+and\s+(?:beyond|more|then\s+some)",
        r"\boverstuff(?:ed|ing)?\b",
        r"\bbursting\b",
        r"past\s+(?:her|their)\s+limit",
        r"until\s+(?:she|they)\s+can(?:'t|\s+not)\s+(?:eat|fit|hold|take)\s+(?:another|any\s*more)",
        r"till\s+(?:she|they)\s+can(?:'t|\s+not)\s+(?:eat|fit|hold|take)\s+(?:another|any\s*more)",
    ]
    to_cap_patterns = [
        r"stomach\s+capacit(?:y|ies)",
        r"(?:till|until|to)\s+(?:her|their|full|max)?\s*capacit(?:y|ies)",
        r"(?:till|until)\s+(?:she(?:'s|\s+is)|they(?:'re|\s+are))?\s*(?:completely\s+|totally\s+)?(?:full|stuffed)",
        r"fill\s+(?:her|their)\s+stomachs?",
        r"as\s+much\s+as\s+(?:she|they)\s+can\s+(?:eat|hold|fit|stomach)",
        r"feed\s+(?:her|them|[a-z]+)\s+full\b",
    ]

    is_over_cap = any(re.search(p, low) for p in over_cap_patterns)
    is_to_cap = is_over_cap or any(re.search(p, low) for p in to_cap_patterns)
    if is_to_cap and any(p in low for p in ["and more", "or more", "and beyond", "even more", "plus one more", "extra"]):
        is_over_cap = True

    capacity_mode = "over_capacity" if is_over_cap else ("to_capacity" if is_to_cap else "none")

    food_verbs = [
        "feed", "feeds", "feeding", "serve", "serves", "serving", "slide", "slides", "sliding",
        "give", "gives", "hand", "hands", "pour", "pours", "bring", "brings", "offer", "offers",
        "stuff", "stuffs", "stuffing", "eat", "eats", "drink", "drinks", "bake", "plate",
    ]
    food_nouns = [
        "pastry", "pastries", "tart", "tarts", "brioche", "brioches", "mocha", "mochas",
        "cream", "scone", "scones", "cake", "cakes", "cookie", "cookies", "puff", "puffs",
        "chouquette", "chouquettes", "treat", "treats", "latte", "lattes", "breve", "breves",
        "chocolate", "pie", "pies", "thanksgiving", "drink", "drinks", "shake", "shakes",
        "milkshake", "milkshakes", "donut", "donuts", "doughnut", "muffin", "muffins",
        "croissant", "croissants", "cupcake", "cupcakes", "dessert", "desserts", "box", "boxes",
        "platter", "tray", "mug", "mugs", "cup", "cups",
    ]

    has_food_cue = is_to_cap or any(re.search(rf"\b{re.escape(w)}\b", low) for w in (food_verbs + food_nouns))
    if not has_food_cue:
        return {
            "is_feeding": False,
            "target_ids": list(present_ids),
            "capacity_mode": "none",
            "orders": [],
            "extra_bonus": False,
        }

    # Detect if specific present girls were named (e.g. "feed Delphine 5 tarts")
    alias_map = {
        "delphine": ["delphine", "della"],
        "nessa": ["nessa", "quillan"],
        "ione": ["ione", "mercer"],
        "maelys": ["maelys", "maëlys", "corven"],
        "elowen": ["elowen"],
        "yselle": ["yselle", "marceau"],
        "saskia": ["saskia", "bellant"],
        "leonie": ["leonie", "léonie", "serrat"],
    }
    named_targets = [
        cid for cid in present_ids
        if any(re.search(rf"\b{re.escape(alias)}\b", low) for alias in alias_map.get(cid, [cid]))
    ]
    target_ids = named_targets if named_targets else list(present_ids)

    extra_bonus = any(
        w in low for w in ["extra cream", "whipped cream", "heavy cream", "feast", "heaping", "overflowing"]
    )

    # Split multi-item orders ("3 strawberry tarts and 2 white mochas") into clauses
    raw_clauses = re.split(r"\s*(?:,|\band\b|\bplus\b|\bwith\b)\s*", low)
    orders: List[Dict[str, Any]] = []
    for cl in raw_clauses:
        if not cl.strip():
            continue
        cl_has_noun = any(re.search(rf"\b{re.escape(fn)}\b", cl) for fn in food_nouns)
        qty, explicit_num = _extract_quantity_from_clause(cl, local_rng)
        if cl_has_noun or (explicit_num and len(raw_clauses) == 1):
            item_spec = resolve_treat_spec_from_phrase(cl, fallback_item=default_menu_item)
            orders.append(
                {
                    "item": item_spec,
                    "quantity": qty if qty is not None else 1.0,
                    "explicit_quantity": explicit_num,
                }
            )

    if not orders:
        item_spec = resolve_treat_spec_from_phrase(low, fallback_item=default_menu_item)
        qty, explicit_num = _extract_quantity_from_clause(low, local_rng)
        orders.append(
            {
                "item": item_spec,
                "quantity": qty if qty is not None else 1.0,
                "explicit_quantity": explicit_num,
            }
        )

    return {
        "is_feeding": True,
        "target_ids": target_ids,
        "capacity_mode": capacity_mode,
        "orders": orders,
        "extra_bonus": extra_bonus,
    }


def apply_cafe_treat(
    char_state: Dict[str, Any],
    menu_item: Dict[str, Any],
    extra_airheaded_portion: bool = False,
    quantity: float = 1.0,
    capacity_mode: str = "none",
    explicit_quantity: bool = False,
    rng: Optional[random.Random] = None,
) -> Dict[str, Any]:
    """
    Applies immediate café treat/drink consumption with organic (never 'bang-on') real-world variance:
      - Supports exact/approximate quantities (e.g. 5 tarts or 5 drinks) AND feeding to/past stomach capacity!
      - Converts physical servings into realistic immediate stomach mass (kg) + carb-bound water bloat (kg).
      - Computes net surplus kcal (capping displaced regular dinner at ~650 kcal/day so large multi-item feedings
        convert all excess calories accurately!) and returns exact Forbes/Hall calorie-to-kilogram tissue conversion.
    """
    _upgrade_legacy_char_state(char_state)
    local_rng = rng or random.SystemRandom()
    cid = char_state["id"]
    spec = CHARACTERS[cid]

    base_cap = float(spec.get("base_stomach_capacity_kg", 0.82))
    stomach_cap_before = get_gastric_capacity_kg(char_state)
    cur_stretch = float(char_state.get("gastric_stretch_kg", 0.0))
    stomach_before_kg = float(char_state.get("stomach_food_kg", 0.0))
    stretch_mult = 1.0 + (cur_stretch / max(0.5, base_cap)) * 0.24

    unit_kcal = float(menu_item["kcal"])
    unit_carbs = float(menu_item.get("carbs_g", 0.0))
    unit_fat = float(menu_item.get("fat_g", 0.0))
    unit_mass_kg = float(
        menu_item.get("serving_mass_kg")
        or (0.33 if unit_kcal <= 100 else (0.44 if menu_item.get("is_drink") else 0.24))
    )

    # Organic handmade bakery/barista & plate-scraping variance so numbers are NEVER robotically bang-on!
    pour_mass_jitter = max(0.89, min(1.14, local_rng.gauss(1.0, 0.055)))
    glaze_kcal_jitter = max(0.93, min(1.10, local_rng.gauss(1.01, 0.042)))
    leo_kcal_mult = local_rng.uniform(1.34, 1.48) if extra_airheaded_portion else 1.0
    leo_mass_mult = local_rng.uniform(1.20, 1.32) if extra_airheaded_portion else 1.0

    if capacity_mode in ("to_capacity", "over_capacity"):
        # Ensure we use a rich caloric item if herbal tea was accidentally highlighted during capacity feeding
        if unit_kcal <= 100:
            fallback_tart = next((m for m in CAFE_MENU if m["id"] == "capybara_tart"), CAFE_MENU[0])
            menu_item = fallback_tart
            unit_kcal = float(menu_item["kcal"])
            unit_carbs = float(menu_item["carbs_g"])
            unit_fat = float(menu_item.get("fat_g", 0.0))
            unit_mass_kg = float(menu_item.get("serving_mass_kg", 0.24))

        sweet_push = max(0.0, (float(spec["sweet_tooth"]) - 0.76) * 0.24)
        if capacity_mode == "over_capacity":
            # Explicitly past capacity / overstuffed: ~119% to 146% of her live stomach capacity
            target_fill_ratio = local_rng.uniform(1.19, 1.42) + sweet_push
        else:
            # "Till stomach capacity": reaches her stomach capacity and/or spills past it (~103% to 121%), never bang-on 100%!
            target_fill_ratio = local_rng.uniform(1.03, 1.18) + (sweet_push * 0.75)

        desired_stomach_kg = stomach_cap_before * target_fill_ratio
        eff_single_mass = unit_mass_kg * leo_mass_mult * pour_mass_jitter
        min_extra_kg = max(eff_single_mass * local_rng.uniform(1.05, 1.55), stomach_cap_before * local_rng.uniform(0.18, 0.30))
        needed_bolus_kg = max(min_extra_kg, desired_stomach_kg - stomach_before_kg)

        # Discrete pastry/mug lumpiness ("finished 3 whole tarts and most of a 4th!") so final kg is organic
        raw_servings = needed_bolus_kg / max(0.10, eff_single_mass)
        servings_eaten = max(1.0, round(raw_servings + local_rng.uniform(-0.12, 0.32), 2))
        bolus_kg = round(servings_eaten * eff_single_mass, 2)
        # Safety guarantee: always reaches >= her stomach_cap_before (with organic non-exact margin!)
        if (stomach_before_kg + bolus_kg) < (stomach_cap_before * 1.02):
            bump = round((stomach_cap_before * local_rng.uniform(1.03, 1.11)) - (stomach_before_kg + bolus_kg), 2)
            bolus_kg = round(bolus_kg + max(0.04, bump), 2)
            servings_eaten = round(bolus_kg / max(0.10, eff_single_mass), 2)

        kcal = round(servings_eaten * unit_kcal * leo_kcal_mult * pour_mass_jitter * glaze_kcal_jitter)
        carbs = servings_eaten * unit_carbs * leo_kcal_mult * pour_mass_jitter
        fat_g = servings_eaten * unit_fat * leo_kcal_mult * pour_mass_jitter

    elif explicit_quantity or quantity > 1.05:
        # Player specified an explicit count (e.g., "5 tarts" or "5 drinks"):
        # Keep the count anchored to ~N items while baking/pouring & crumb-scraping add realistic organic variance!
        req_qty = max(0.5, float(quantity))
        nibble_bias = 0.96 + min(0.09, max(-0.03, (spec["consumption_rate"] - 1.0) * 0.16))
        servings_eaten = round(req_qty * local_rng.uniform(0.96, 1.05), 2)
        bolus_kg = round(max(0.08, req_qty * unit_mass_kg * leo_mass_mult * pour_mass_jitter * nibble_bias), 2)
        kcal = round(req_qty * unit_kcal * leo_kcal_mult * pour_mass_jitter * glaze_kcal_jitter * nibble_bias)
        carbs = req_qty * unit_carbs * leo_kcal_mult * pour_mass_jitter * nibble_bias
        fat_g = req_qty * unit_fat * leo_kcal_mult * pour_mass_jitter * nibble_bias

    else:
        # Standard casual 1-click counter order (scaled by her personal appetite & organic barista variance)
        girl_rate = (spec["consumption_rate"] * stretch_mult) if unit_kcal > 100 else 1.0
        servings_eaten = round(girl_rate * pour_mass_jitter, 2)
        total_kcal_mult = leo_kcal_mult * girl_rate * pour_mass_jitter * glaze_kcal_jitter
        kcal = round(unit_kcal * total_kcal_mult)
        carbs = unit_carbs * total_kcal_mult
        fat_g = unit_fat * total_kcal_mult
        base_bolus = unit_mass_kg if unit_kcal <= 100 else max(unit_mass_kg, 0.28 + unit_kcal / 3400.0)
        bolus_kg = round(base_bolus * leo_mass_mult * min(1.38, girl_rate) * pour_mass_jitter, 2)

    new_stomach_kg = round(min(5.60, stomach_before_kg + bolus_kg), 3)
    actual_bolus_added = round(max(0.0, new_stomach_kg - stomach_before_kg), 2)
    char_state["stomach_food_kg"] = new_stomach_kg
    char_state["stomach_fat_g"] = round(min(480.0, float(char_state.get("stomach_fat_g", 0.0)) + fat_g), 1)
    char_state["current_meal_kcal"] = round(float(char_state.get("current_meal_kcal", 0.0)) + kcal, 1)
    char_state["last_cafe_kcal"] = round(float(char_state.get("last_cafe_kcal", 0.0)) + kcal)
    char_state["cafe_visits"] += 1

    water_added_kg = 0.0
    if kcal > 100:
        raw_water = (carbs / 345.0) * local_rng.uniform(0.92, 1.09)
        prev_water = float(char_state.get("glycogen_water_kg", 0.0))
        new_water = round(min(1.85, prev_water + min(0.95, raw_water)), 3)
        water_added_kg = round(max(0.0, new_water - prev_water), 2)
        char_state["glycogen_water_kg"] = new_water

    queued_surplus = 0.0
    est_tissue_converted_kg = 0.0
    stretch_added_kg = 0.0
    fill_pct_after = round((new_stomach_kg / max(0.5, stomach_cap_before)) * 100.0, 0)

    if kcal > 100:
        pastry_units = max(1, int(round(servings_eaten)))
        char_state["pastries_eaten"] += pastry_units
        craving_bump = float(menu_item.get("craving_boost", 0.04)) * min(2.4, 0.75 + 0.25 * pastry_units)
        char_state["cafe_habit"] = min(0.97, char_state["cafe_habit"] + craving_bump)

        # Stomach-wall stretching scales with volume AND accelerates when stuffed to/past stomach capacity!
        s_rate = float(spec.get("gastric_stretch_rate", 0.016))
        max_s = float(spec.get("max_gastric_stretch_kg", 0.55))
        # Repeated over-capacity stuffings can gradually push her upper stretch ceiling slightly higher
        eff_max_s = max_s * (1.35 if fill_pct_after >= 105.0 else 1.0)
        vol_ratio = actual_bolus_added / max(0.5, base_cap)
        overfill_bonus = s_rate * min(1.8, max(0.0, (fill_pct_after - 95.0) / 32.0)) if fill_pct_after >= 98.0 else 0.0
        stretch_gain = (s_rate * max(0.35, vol_ratio * 0.85)) + overfill_bonus
        new_stretch = round(min(eff_max_s, cur_stretch + stretch_gain), 3)
        stretch_added_kg = round(max(0.0, new_stretch - cur_stretch), 3)
        char_state["gastric_stretch_kg"] = new_stretch

        # Capped dinner displacement: eating 4,000 kcal can't displace more than ~650 kcal of regular dinner!
        eff_disp = max(0.08, spec["satiety_displacement"] * (1.0 - (cur_stretch / max(0.5, base_cap)) * 0.25))
        already_disp = float(char_state.get("daily_displaced_kcal", 0.0))
        rem_disp_room = max(0.0, MAX_DAILY_DISPLACED_DINNER_KCAL - already_disp)
        displaced_now = min(rem_disp_room, kcal * eff_disp)
        char_state["daily_displaced_kcal"] = round(already_disp + displaced_now, 1)

        non_displaced_kcal = max(0.0, kcal - displaced_now)
        # Being stuffed to/past capacity induces cozy food-coma stillness (slightly less NEAT fidgeting!)
        lethargy_offset = 0.035 if fill_pct_after >= 100.0 else 0.0
        burn_frac = max(0.08, (0.10 + spec["neat_adaptation_rate"]) - lethargy_offset)
        net_factor = min(0.90, max(0.72, (1.0 - burn_frac) * local_rng.uniform(0.97, 1.03)))
        queued_surplus = round(non_displaced_kcal * net_factor, 1)
        char_state["unabsorbed_surplus_kcal"] = round(
            float(char_state.get("unabsorbed_surplus_kcal", 0.0)) + queued_surplus, 1
        )

        base_fat_kg = spec["base_weight_kg"] * (spec["base_bf_pct"] / 100.0)
        cur_fat_kg = max(5.0, base_fat_kg + float(char_state.get("fat_gain_kg", 0.0)))
        df, dl = partition_net_calories(
            net_kcal=queued_surplus,
            current_fat_kg=cur_fat_kg,
            is_athletic=(cid == "ione"),
        )
        est_tissue_converted_kg = round(max(0.0, df + dl), 3)

    # Build natural roleplay order label reflecting quantity / capacity
    if capacity_mode in ("to_capacity", "over_capacity"):
        qty_prefix = f"~{servings_eaten:.1f}× "
        cap_tag = " [stuffed past stomach capacity]" if fill_pct_after >= 112.0 else " [to stomach capacity]"
    elif explicit_quantity or quantity > 1.05:
        disp_q = f"{int(round(quantity))}" if abs(quantity - round(quantity)) < 0.12 else f"~{quantity:.1f}"
        qty_prefix = f"{disp_q}× "
        cap_tag = ""
    else:
        qty_prefix = ""
        cap_tag = ""

    bonus_tag = " (+ Leo's Extra Cream)" if extra_airheaded_portion else ""
    label = f"{qty_prefix}{menu_item['name']}{bonus_tag}{cap_tag}"
    char_state["last_order_names"].append(label)

    gross_kcal_kg_equiv = round(kcal / 7700.0, 3)

    return {
        "kcal_added": int(kcal),
        "bolus_kg_added": actual_bolus_added,
        "water_kg_added": water_added_kg,
        "total_bloat_kg_added": round(actual_bolus_added + water_added_kg, 2),
        "queued_surplus_kcal": round(queued_surplus),
        "gross_kcal_kg_equiv": gross_kcal_kg_equiv,
        "est_tissue_kg_converted": est_tissue_converted_kg,
        "servings_eaten": servings_eaten,
        "requested_quantity": quantity,
        "capacity_mode": capacity_mode,
        "stomach_before_kg": round(stomach_before_kg, 2),
        "stomach_after_kg": round(new_stomach_kg, 2),
        "stomach_capacity_kg": round(stomach_cap_before, 2),
        "stomach_fill_pct": int(fill_pct_after),
        "gastric_stretch_added_kg": stretch_added_kg,
        "item_label": label,
        "unit_noun": menu_item.get("unit_noun", menu_item["name"]),
        "consumption_mult": round(servings_eaten, 2),
    }


def apply_feeding_plan(
    char_state: Dict[str, Any],
    orders: List[Dict[str, Any]],
    capacity_mode: str = "none",
    extra_airheaded_portion: bool = False,
    rng: Optional[random.Random] = None,
) -> Dict[str, Any]:
    """
    Executes one or multiple item orders (e.g. '3 strawberry tarts and 2 white mochas' or 'till stomach capacity')
    on a character and aggregates total servings, calories, immediate stomach/water kg, and tissue kg conversion.
    """
    local_rng = rng or random.SystemRandom()
    stomach_start = round(float(char_state.get("stomach_food_kg", 0.0)), 2)
    cap_before = get_gastric_capacity_kg(char_state)

    total_kcal = 0
    total_bolus_kg = 0.0
    total_water_kg = 0.0
    total_surplus_kcal = 0
    total_est_tissue_kg = 0.0
    total_servings = 0.0
    total_stretch_added = 0.0
    labels: List[str] = []

    if capacity_mode in ("to_capacity", "over_capacity") and len(orders) > 1:
        # Multi-item capacity stuffing (e.g. "feed her tarts and white mochas till her stomach capacity"):
        # apply earlier items at their named counts (or 1-2 each), then finish filling to/past capacity with the last item!
        for idx, ord_entry in enumerate(orders):
            is_last = idx == (len(orders) - 1)
            res = apply_cafe_treat(
                char_state=char_state,
                menu_item=ord_entry["item"],
                extra_airheaded_portion=extra_airheaded_portion,
                quantity=ord_entry.get("quantity", 1.0),
                capacity_mode=capacity_mode if is_last else "none",
                explicit_quantity=bool(ord_entry.get("explicit_quantity", True)),
                rng=local_rng,
            )
            total_kcal += res["kcal_added"]
            total_bolus_kg += res["bolus_kg_added"]
            total_water_kg += res["water_kg_added"]
            total_surplus_kcal += res["queued_surplus_kcal"]
            total_est_tissue_kg += res["est_tissue_kg_converted"]
            total_servings += res["servings_eaten"]
            total_stretch_added += res["gastric_stretch_added_kg"]
            labels.append(res["item_label"])
    else:
        for ord_entry in orders:
            res = apply_cafe_treat(
                char_state=char_state,
                menu_item=ord_entry["item"],
                extra_airheaded_portion=extra_airheaded_portion,
                quantity=ord_entry.get("quantity", 1.0),
                capacity_mode=capacity_mode,
                explicit_quantity=bool(ord_entry.get("explicit_quantity", False)),
                rng=local_rng,
            )
            total_kcal += res["kcal_added"]
            total_bolus_kg += res["bolus_kg_added"]
            total_water_kg += res["water_kg_added"]
            total_surplus_kcal += res["queued_surplus_kcal"]
            total_est_tissue_kg += res["est_tissue_kg_converted"]
            total_servings += res["servings_eaten"]
            total_stretch_added += res["gastric_stretch_added_kg"]
            labels.append(res["item_label"])

    stomach_end = round(float(char_state.get("stomach_food_kg", 0.0)), 2)
    fill_pct_end = int(round((stomach_end / max(0.5, cap_before)) * 100.0))

    return {
        "kcal_added": total_kcal,
        "bolus_kg_added": round(total_bolus_kg, 2),
        "water_kg_added": round(total_water_kg, 2),
        "total_bloat_kg_added": round(total_bolus_kg + total_water_kg, 2),
        "queued_surplus_kcal": total_surplus_kcal,
        "gross_kcal_kg_equiv": round(total_kcal / 7700.0, 3),
        "est_tissue_kg_converted": round(total_est_tissue_kg, 3),
        "servings_eaten": round(total_servings, 2),
        "capacity_mode": capacity_mode,
        "stomach_before_kg": stomach_start,
        "stomach_after_kg": stomach_end,
        "stomach_capacity_kg": round(cap_before, 2),
        "stomach_fill_pct": fill_pct_end,
        "gastric_stretch_added_kg": round(total_stretch_added, 3),
        "item_label": " + ".join(labels),
    }


def is_thanksgiving_feast_day(week: int, day: int) -> bool:
    """True during Caldemere's 4-day Thanksgiving Break & Harvest Feast (Week 11, Days 4–7)."""
    return week == THANKSGIVING_WEEK and day in (4, 5, 6, 7)


def simulate_end_of_day_metabolism(
    all_char_states: Dict[str, Dict[str, Any]],
    week: int,
    interacted_today_at_cafe: List[str],
    rng: random.Random,
    day: int = 1,
    regime_key: str = "normal_shifts",
    focus_girls: Optional[List[str]] = None,
    force_thanksgiving_day: Optional[int] = None,
    thanksgiving_kcal_scale: float = 1.0,
) -> List[str]:
    """
    Overnight physiological transition:
    1. Empties 100% of remaining stomach_food_kg and drains overnight glycogen_water_kg so normal mornings wake up UNBLOATED (0.00 kg bloat).
    2. Converts full-day net caloric surplus (minus any intraday surplus already converted during daytime slot advances!)
       into permanent fat_gain_kg & lean_gain_kg (or burns tissue if in a daily deficit).
    """
    daily_notes: List[str] = []
    rich_items = [m for m in CAFE_MENU if m["kcal"] > 400]
    regime = TIMESKIP_REGIMES.get(regime_key, TIMESKIP_REGIMES["normal_shifts"])
    focus_set = set(focus_girls or [])

    tg_day_index = force_thanksgiving_day
    if tg_day_index is None and is_thanksgiving_feast_day(week, day):
        tg_day_index = day - 3

    for cid, cstate in all_char_states.items():
        _upgrade_legacy_char_state(cstate)
        spec = CHARACTERS[cid]
        base_w = spec["base_weight_kg"]
        base_fat_kg = base_w * (spec["base_bf_pct"] / 100.0)
        base_lean_kg = base_w - base_fat_kg

        before_bloat = float(cstate["stomach_food_kg"]) + float(cstate["glycogen_water_kg"])
        before_true_gain = float(cstate["fat_gain_kg"]) + float(cstate["lean_gain_kg"])

        cur_fat_kg = max(5.0, base_fat_kg + cstate["fat_gain_kg"])
        cur_lean_kg = max(30.0, base_lean_kg + cstate["lean_gain_kg"])
        true_w = cur_fat_kg + cur_lean_kg

        pal = spec["activity_pal"] + regime["pal_offset"]
        if week in (4, 12, 24):
            pal -= 0.06
        if cid == "delphine" and cstate["bet_determination"] > 70:
            pal -= 0.04
        if tg_day_index is not None:
            pal -= 0.10

        visited_cafe_today = cid in interacted_today_at_cafe
        cafe_kcal_today = cstate["last_cafe_kcal"]

        base_cap = float(spec.get("base_stomach_capacity_kg", 0.82))
        cur_stretch = float(cstate.get("gastric_stretch_kg", 0.0))
        stretch_mult = 1.0 + (cur_stretch / max(0.5, base_cap)) * 0.24
        s_rate = float(spec.get("gastric_stretch_rate", 0.016))
        max_s = float(spec.get("max_gastric_stretch_kg", 0.55))

        if not visited_cafe_today:
            focus_boost = 0.28 if cid in focus_set else 0.0
            visit_prob = min(0.96, (cstate["cafe_habit"] * 0.68 * regime["visit_mult"]) + focus_boost)
            if rng.random() < visit_prob:
                visited_cafe_today = True
                chosen = [rng.choice(rich_items)]
                second_item_prob = spec["sweet_tooth"] * 0.48 * spec["consumption_rate"] * stretch_mult * regime["portion_mult"]
                if rng.random() < min(0.90, second_item_prob):
                    chosen.append(rng.choice(rich_items))

                girl_rate = spec["consumption_rate"] * stretch_mult * regime["portion_mult"]
                for item in chosen:
                    item_kcal = round(item["kcal"] * girl_rate)
                    cafe_kcal_today += item_kcal
                    if item_kcal > 100:
                        cstate["pastries_eaten"] += 1
                        cur_stretch = min(max_s, cur_stretch + s_rate * 0.35)
                    cstate["last_order_names"].append(item["name"])
                cstate["cafe_visits"] += 1
                if cafe_kcal_today > 500:
                    cstate["cafe_habit"] = min(0.95, cstate["cafe_habit"] + 0.012)

        if tg_day_index is not None:
            # Multi-course Thanksgiving banquets strongly stretch stomach accommodation!
            cur_stretch = min(max_s * 1.35, cur_stretch + s_rate * 0.85)
        elif not visited_cafe_today or cafe_kcal_today < 150:
            # Low-volume days gently tone stomach capacity back by ~2.5%
            cur_stretch = max(0.0, cur_stretch * 0.975)
        cstate["gastric_stretch_kg"] = round(cur_stretch, 3)

        if visited_cafe_today and cid == "ione":
            pal -= 0.08

        pal = max(1.18, pal)
        bmr = compute_bmr(
            true_weight_kg=true_w,
            lean_mass_kg=cur_lean_kg,
            fat_gain_kg=cstate["fat_gain_kg"],
            height_cm=spec["height_cm"],
            age=spec["age"],
            metabolic_rate_factor=spec["metabolic_rate_factor"],
        )
        tdee = compute_tdee(bmr, pal)

        orig_bmr = compute_bmr(
            true_weight_kg=base_w,
            lean_mass_kg=base_lean_kg,
            fat_gain_kg=0.0,
            height_cm=spec["height_cm"],
            age=spec["age"],
            metabolic_rate_factor=spec["metabolic_rate_factor"],
        )
        orig_tdee = compute_tdee(orig_bmr, spec["activity_pal"])

        if tg_day_index is not None:
            day_curve = {1: 1.00, 2: 0.86, 3: 0.82, 4: 0.78}.get(tg_day_index, 0.85)
            tg_feast_kcal = round(
                spec["thanksgiving_feast_kcal"] * stretch_mult * thanksgiving_kcal_scale * day_curve * rng.uniform(0.95, 1.06)
            )
            total_intake = tg_feast_kcal + (cafe_kcal_today * 0.55)
            cstate["thanksgiving_feasts"] += 1
            cstate["thanksgiving_kcal_total"] += round(total_intake)
        else:
            eff_disp = max(0.08, spec["satiety_displacement"] * (1.0 - (cur_stretch / max(0.5, base_cap)) * 0.25))
            habitual_meals_kcal = orig_tdee + spec["non_cafe_balance_kcal"] + rng.uniform(-80.0, 90.0)
            meal_displacement = min(MAX_DAILY_DISPLACED_DINNER_KCAL, cafe_kcal_today * eff_disp)
            total_intake = habitual_meals_kcal - meal_displacement + cafe_kcal_today

        raw_balance = total_intake - tdee
        if raw_balance > 0:
            burn_fraction = 0.10 + spec["neat_adaptation_rate"]
            if cafe_kcal_today >= 2400:
                burn_fraction = max(0.08, burn_fraction - 0.03)
            full_day_net_kcal = raw_balance * max(0.70, 1.0 - burn_fraction)
        else:
            full_day_net_kcal = raw_balance * 0.94

        # Subtract any net surplus kcal already converted to permanent tissue during intraday slot advances today!
        already_converted = float(cstate.get("converted_intraday_kcal", 0.0))
        remaining_net_kcal = full_day_net_kcal - already_converted

        d_fat, d_lean = partition_net_calories(
            net_kcal=remaining_net_kcal,
            current_fat_kg=cur_fat_kg,
            is_athletic=(cid == "ione" and tg_day_index is None),
        )

        cstate["fat_gain_kg"] = max(-2.5, cstate["fat_gain_kg"] + d_fat)
        cstate["lean_gain_kg"] = max(-1.0, cstate["lean_gain_kg"] + d_lean)
        cstate["tissue_gain_kg"] = cstate["fat_gain_kg"] + cstate["lean_gain_kg"]

        # Clear 100% of physical stomach bolus & intraday conversion trackers overnight
        _, eff_water_hr = get_effective_hourly_digestion_rates(cstate)
        overnight_hrs = INTRADAY_SLOT_HOURS.get(2, 11.0)
        overnight_water_ret = (1.0 - eff_water_hr) ** overnight_hrs

        cstate["stomach_food_kg"] = 0.0
        cstate["stomach_fat_g"] = 0.0
        cstate["current_meal_kcal"] = 0.0
        cstate["unabsorbed_surplus_kcal"] = 0.0
        cstate["converted_intraday_kcal"] = 0.0
        cstate["daily_displaced_kcal"] = 0.0

        # Overnight water-bloat drainage also respects each girl's personal hourly clearance rate:
        # Fast clearers (Ione 20%/hr, Léonie 17.5%/hr) wake up flat; slower clearers (Saskia 10.5%/hr, Maëlys 11%/hr)
        # hold slightly more morning puffiness after Thanksgiving feasts or late 1,500+ kcal pastry binges.
        if tg_day_index is not None:
            feast_puff = 0.08 + (1.0 - eff_water_hr * 3.2) * 0.16
            rem_w = round(min(0.30, max(0.08, float(cstate["glycogen_water_kg"]) * overnight_water_ret + feast_puff)), 3)
            cstate["glycogen_water_kg"] = 0.0 if rem_w < 0.08 else rem_w
        elif cafe_kcal_today >= 1500:
            rem_w = round(float(cstate["glycogen_water_kg"]) * overnight_water_ret * 1.25, 3)
            cstate["glycogen_water_kg"] = 0.0 if rem_w < 0.08 else min(0.22, rem_w)
        else:
            rem_w = round(float(cstate["glycogen_water_kg"]) * overnight_water_ret, 3)
            cstate["glycogen_water_kg"] = 0.0 if rem_w < 0.08 else rem_w
            if not visited_cafe_today or cafe_kcal_today < 150:
                cstate["cafe_habit"] = max(spec["base_cafe_visit_prob"] * 0.72, cstate["cafe_habit"] - 0.008)

        after_bloat = float(cstate["stomach_food_kg"]) + float(cstate["glycogen_water_kg"])
        after_true_gain = float(cstate["fat_gain_kg"]) + float(cstate["lean_gain_kg"])
        cstate["last_bloat_faded_kg"] = round(max(0.0, before_bloat - after_bloat), 2)
        cstate["last_bloat_converted_kg"] = round(max(0.0, after_true_gain - before_true_gain), 3)

        new_fat = max(5.0, base_fat_kg + cstate["fat_gain_kg"])
        new_lean = max(30.0, base_lean_kg + cstate["lean_gain_kg"])
        new_true_w = new_fat + new_lean
        scale_morning_w = new_true_w + cstate["glycogen_water_kg"]
        bf_pct = (new_fat / new_true_w) * 100.0

        cstate["true_weight_history"].append(round(new_true_w, 2))
        cstate["weight_history"].append(round(scale_morning_w, 2))
        cstate["bf_history"].append(round(bf_pct, 2))
        cstate["last_tdee"] = round(tdee)
        cstate["last_intake"] = round(total_intake)

        true_gained = new_true_w - base_w
        if (true_gained - cstate["wardrobe_allowance_kg"]) > 9.5:
            cstate["wardrobe_allowance_kg"] += 3.5
            daily_notes.append(
                f"{spec['name']} quietly retired a 'badly shrunk' outfit for a slightly roomier size—"
                f"while insisting campus laundry heat or manufacturer sizing charts are to blame."
            )

        cstate["last_cafe_kcal"] = 0
        cstate["last_order_names"] = []

    return daily_notes


def parse_timeskip_from_text(text: str) -> Optional[Dict[str, Any]]:
    """Detects natural-language time-skip phrases in player custom actions."""
    lowered = text.lower().strip()
    skip_cue = any(
        kw in lowered
        for kw in [
            "skip", "later", "pass", "passes", "passed", "fast forward", "fast-forward",
            "next month", "couple weeks", "couple of weeks", "few weeks", "over the next",
            "after thanksgiving", "through thanksgiving",
        ]
    )
    if not skip_cue:
        return None

    include_tg = "thanksgiving" in lowered
    days = 0
    word_to_num = {
        "one": 1, "a": 1, "an": 1, "two": 2, "couple": 2, "three": 3, "few": 3,
        "four": 4, "five": 5, "six": 6,
    }

    m_month = re.search(r"\b(\d+|one|a|two|couple)\s+months?\b", lowered)
    m_week = re.search(r"\b(\d+|one|a|two|couple|three|few|four|five|six)\s+(?:of\s+)?weeks?\b", lowered)
    m_day = re.search(r"\b(\d+)\s+days?\b", lowered)

    if "couple of weeks" in lowered or "couple weeks" in lowered:
        days = 14
    elif "few weeks" in lowered:
        days = 21
    elif m_month:
        tok = m_month.group(1)
        n = int(tok) if tok.isdigit() else word_to_num.get(tok, 1)
        days = min(60, n * 30)
    elif m_week:
        tok = m_week.group(1)
        n = int(tok) if tok.isdigit() else word_to_num.get(tok, 2)
        days = min(60, n * 7)
    elif m_day:
        days = min(60, max(2, int(m_day.group(1))))
    elif "next month" in lowered:
        days = 30
    elif include_tg:
        days = 14

    if days < 3:
        return None

    return {"days": days, "include_thanksgiving": include_tg}


def simulate_timeskip(
    all_char_states: Dict[str, Dict[str, Any]],
    start_week: int,
    start_day: int,
    days_to_skip: int,
    regime_key: str,
    rng: random.Random,
    focus_girls: Optional[List[str]] = None,
    include_thanksgiving_feast: bool = False,
    thanksgiving_kcal_scale: float = 1.0,
) -> Dict[str, Any]:
    """Simulates multi-week to monthly time skips day-by-day, separating permanent tissue gain from residual water bloat."""
    before_snapshots: Dict[str, Dict[str, Any]] = {}
    for cid, cstate in all_char_states.items():
        m = get_character_metrics(cstate)
        before_snapshots[cid] = {
            "true_kg": m["true_weight_kg"],
            "bf_pct": m["body_fat_pct"],
            "resting_waist_cm": m["resting_waist_cm"],
            "hips_cm": m["hips_cm"],
            "stage": m["stage"],
            "visits": cstate["cafe_visits"],
            "pastries": cstate["pastries_eaten"],
            "tg_kcal": cstate["thanksgiving_kcal_total"],
        }

    cur_week = start_week
    cur_day = start_day
    all_notes: List[str] = []
    natural_tg_hit = False

    probe_w, probe_d = start_week, start_day
    for _ in range(days_to_skip):
        if is_thanksgiving_feast_day(probe_w, probe_d):
            natural_tg_hit = True
            break
        probe_d += 1
        if probe_d > DAYS_PER_WEEK:
            probe_d = 1
            probe_w = min(SEMESTER_WEEKS, probe_w + 1)

    synthetic_tg_start = max(1, (days_to_skip // 2) - 1) if (include_thanksgiving_feast and not natural_tg_hit) else -999
    tg_days_simulated = 0

    for step_idx in range(days_to_skip):
        forced_tg: Optional[int] = None
        if synthetic_tg_start <= step_idx < synthetic_tg_start + 4:
            forced_tg = (step_idx - synthetic_tg_start) + 1

        if forced_tg is not None or is_thanksgiving_feast_day(cur_week, cur_day):
            tg_days_simulated += 1

        notes = simulate_end_of_day_metabolism(
            all_char_states=all_char_states,
            week=cur_week,
            day=cur_day,
            interacted_today_at_cafe=[],
            rng=rng,
            regime_key=regime_key,
            focus_girls=focus_girls,
            force_thanksgiving_day=forced_tg,
            thanksgiving_kcal_scale=thanksgiving_kcal_scale,
        )
        all_notes.extend(notes)

        cur_day += 1
        if cur_day > DAYS_PER_WEEK:
            cur_day = 1
            cur_week = min(SEMESTER_WEEKS, cur_week + 1)

    per_girl_report: List[Dict[str, Any]] = []
    for cid, spec in CHARACTERS.items():
        cstate = all_char_states[cid]
        after_m = get_character_metrics(cstate)
        bef = before_snapshots[cid]

        d_kg = round(after_m["true_weight_kg"] - bef["true_kg"], 2)
        d_lbs = round(d_kg * KG_TO_LBS, 1)
        d_bf = round(after_m["body_fat_pct"] - bef["bf_pct"], 1)
        d_waist = round(after_m["resting_waist_cm"] - bef["resting_waist_cm"], 1)
        d_hips = round(after_m["hips_cm"] - bef["hips_cm"], 1)
        visits_added = cstate["cafe_visits"] - bef["visits"]
        pastries_added = cstate["pastries_eaten"] - bef["pastries"]
        tg_kcal_added = cstate["thanksgiving_kcal_total"] - bef["tg_kcal"]

        per_girl_report.append(
            {
                "id": cid,
                "name": spec["name"],
                "emoji": spec["emoji"],
                "start_kg": bef["true_kg"],
                "end_kg": after_m["true_weight_kg"],
                "delta_kg": d_kg,
                "delta_lbs": d_lbs,
                "bloat_kg": after_m["total_bloat_kg"],
                "start_bf_pct": bef["bf_pct"],
                "end_bf_pct": after_m["body_fat_pct"],
                "delta_bf_pct": d_bf,
                "delta_waist_cm": d_waist,
                "delta_hips_cm": d_hips,
                "visits_during_skip": visits_added,
                "pastries_during_skip": pastries_added,
                "thanksgiving_kcal": tg_kcal_added,
                "start_stage": bef["stage"],
                "end_stage": after_m["stage"],
                "stage_advanced": after_m["stage"] > bef["stage"],
                "fit_status": after_m["resting_fit_status"],
            }
        )

    return {
        "days_skipped": days_to_skip,
        "regime_key": regime_key,
        "regime_label": TIMESKIP_REGIMES.get(regime_key, TIMESKIP_REGIMES["normal_shifts"])["label"],
        "thanksgiving_days_included": tg_days_simulated,
        "new_week": cur_week,
        "new_day": cur_day,
        "wardrobe_notes": all_notes,
        "per_girl": per_girl_report,
    }
