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
    stomach_fill_pct = min(180.0, (stomach_bloat_kg / max(0.5, stomach_cap_kg)) * 100.0)

    if bloat_waist_cm < 0.45 and total_bloat_kg < 0.20:
        bloat_level = 0
        bloat_label = "Flat / Settled Stomach"
    elif bloat_waist_cm < 2.00:
        bloat_level = 1
        bloat_label = (
            "Comfortably Full (Stretched Appetite)" if (gastric_stretch_kg >= 0.18 and stomach_fill_pct < 75.0)
            else "Warm Post-Pastry Tummy Swell"
        )
    else:
        bloat_level = 2
        bloat_label = (
            "Visibly Bloated (Yet Barely Feels Stuffed!)" if (gastric_stretch_kg >= 0.25 and stomach_fill_pct < 95.0)
            else "Stuffed & Tightly Bloated Tummy"
        )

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


def apply_cafe_treat(
    char_state: Dict[str, Any],
    menu_item: Dict[str, Any],
    extra_airheaded_portion: bool = False,
) -> Dict[str, Any]:
    """
    Applies immediate café treat consumption:
    - Adds immediate physical food/drink weight to stomach_food_kg + transient carb water to glycogen_water_kg.
    - Queues net uncompensated surplus kcal into unabsorbed_surplus_kcal so as the bloat fades across subsequent
      hours/overnight, ~85-90% of the physical bloat mass vanishes as water/CO2 while the true calorie surplus
      converts smoothly into permanent adipose/lean tissue!
    """
    _upgrade_legacy_char_state(char_state)
    spec = CHARACTERS[char_state["id"]]
    base_cap = float(spec.get("base_stomach_capacity_kg", 0.82))
    cur_stretch = float(char_state.get("gastric_stretch_kg", 0.0))
    stretch_mult = 1.0 + (cur_stretch / max(0.5, base_cap)) * 0.24

    leo_mult = 1.42 if extra_airheaded_portion else 1.0
    girl_rate = (spec["consumption_rate"] * stretch_mult) if menu_item["kcal"] > 100 else 1.0
    total_mult = leo_mult * girl_rate

    kcal = round(menu_item["kcal"] * total_mult)
    carbs = menu_item["carbs_g"] * total_mult
    fat_g = menu_item.get("fat_g", 0.0) * total_mult

    base_bolus = 0.22 if menu_item["kcal"] <= 100 else (0.34 + menu_item["kcal"] / 3200.0)
    bolus_kg = round(base_bolus * (1.26 if extra_airheaded_portion else 1.0) * min(1.38, girl_rate), 2)

    char_state["stomach_food_kg"] = round(min(2.60, char_state["stomach_food_kg"] + bolus_kg), 3)
    char_state["stomach_fat_g"] = round(min(160.0, float(char_state.get("stomach_fat_g", 0.0)) + fat_g), 1)
    char_state["current_meal_kcal"] += kcal
    char_state["last_cafe_kcal"] += kcal
    char_state["cafe_visits"] += 1

    if kcal > 100:
        char_state["pastries_eaten"] += 1
        char_state["cafe_habit"] = min(0.95, char_state["cafe_habit"] + menu_item["craving_boost"])
        # Habitual rich servings gradually stretch comfortable stomach capacity at her individual gastric_stretch_rate
        s_rate = float(spec.get("gastric_stretch_rate", 0.016))
        max_s = float(spec.get("max_gastric_stretch_kg", 0.55))
        stretch_gain = s_rate * (0.55 if extra_airheaded_portion else 0.35)
        char_state["gastric_stretch_kg"] = round(min(max_s, cur_stretch + stretch_gain), 3)

        # Stretched stomach displaces slightly less regular dinner!
        eff_disp = max(0.08, spec["satiety_displacement"] * (1.0 - (cur_stretch / max(0.5, base_cap)) * 0.25))
        non_displaced_kcal = kcal * (1.0 - eff_disp)
        net_factor = max(0.70, 1.0 - (0.10 + spec["neat_adaptation_rate"]))
        queued_surplus = round(non_displaced_kcal * net_factor, 1)
        char_state["unabsorbed_surplus_kcal"] = float(char_state.get("unabsorbed_surplus_kcal", 0.0)) + queued_surplus

    label = menu_item["name"] + (" (+ Leo's Extra Cream & Bonus Scone)" if extra_airheaded_portion else "")
    char_state["last_order_names"].append(label)

    water_bump = min(0.22, carbs / 380.0) if kcal > 100 else 0.0
    char_state["glycogen_water_kg"] = round(min(0.85, char_state["glycogen_water_kg"] + water_bump), 3)

    return {
        "kcal_added": kcal,
        "bolus_kg_added": bolus_kg,
        "item_label": label,
        "consumption_mult": round(total_mult, 2),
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
            cur_stretch = min(max_s, cur_stretch + s_rate * 0.85)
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
            meal_displacement = cafe_kcal_today * eff_disp
            total_intake = habitual_meals_kcal - meal_displacement + cafe_kcal_today

        raw_balance = total_intake - tdee
        if raw_balance > 0:
            burn_fraction = 0.10 + spec["neat_adaptation_rate"]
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
