"""
Physiologically accurate two-compartment metabolism, Body Fat %, consumption rates,
bounded trainable consumption limits, pushable single-meal ceilings, post-feast next-morning
satiety hangover (like the morning after Thanksgiving), heavy-weight satiety resistance,
realistic BLOAT DIGESTION, Thanksgiving holiday feast calories, and multi-week time-skip mechanics.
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
    HEROINE_REVEALING_UNLOCK_DAYS,
)
from rpg.canadian_calendar import (
    get_active_canadian_holiday,
    get_daily_canadian_weather,
)
from rpg.continuity import init_heroine_episodic_memory, ensure_heroine_episodic_memory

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


WEIGHT_GAIN_PACE_MULTIPLIER = 0.75  # Slows permanent weight-gain progression by 25% (a quarter) for every heroine


def partition_net_calories(
    net_kcal: float,
    current_fat_kg: float,
    is_athletic: bool = False,
    forbes_c: Optional[float] = None,
) -> Tuple[float, float]:
    """Forbes / Hall NIH two-compartment energy partitioning between Adipose Fat and Lean Tissue, tailored per heroine build."""
    if abs(net_kcal) < 1e-6:
        return 0.0, 0.0

    eff_forbes_c = float(forbes_c) if forbes_c is not None else (6.0 if is_athletic else 4.1)
    safe_fm = max(6.0, current_fat_kg)
    lean_mass_fraction = eff_forbes_c / (eff_forbes_c + safe_fm)
    fat_mass_fraction = 1.0 - lean_mass_fraction

    effective_rho = (fat_mass_fraction * RHO_FAT_KCAL_PER_KG) + (lean_mass_fraction * RHO_LEAN_KCAL_PER_KG)
    pace_mult = WEIGHT_GAIN_PACE_MULTIPLIER if net_kcal > 0.0 else 1.0
    total_delta_kg = (net_kcal / effective_rho) * pace_mult
    return total_delta_kg * fat_mass_fraction, total_delta_kg * lean_mass_fraction


def get_weight_stage(true_gain_kg: float) -> int:
    """Maps PERMANENT tissue weight gained (kg) into 10 physical tiers (0..9, up to +50+ kg) — never triggered by bloat alone!"""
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
    elif true_gain_kg < 25.0:
        return 5
    elif true_gain_kg < 33.0:
        return 6
    elif true_gain_kg < 41.0:
        return 7
    elif true_gain_kg < 50.0:
        return 8
    else:
        return 9


DELPHINE_LATE_S4_HABIT_START_KG = 16.0  # Late end of Stage 4 (+16.0 kg -> Stage 5+ rapid 3-phase progression)

STAGE_LABELS = {
    0: "Stage 0 · Trim Baseline (At Most a Trace Loss of Sharp Definition)",
    1: "Stage 1 · Lost Core Definition (Tiny Lower-Belly Pooch Only Near Late End)",
    2: "Stage 2 · Emerging Soft Curves (Becoming Noticeable More & More, +4.5–8 kg)",
    3: "Stage 3 · Softly Rounded & Early Chubby-Curvy (+8–12.5 kg Real Tissue)",
    4: "Stage 4 · Clearly Chubby & Soft-Waisted (+12.5–18 kg Real Tissue)",
    5: "Stage 5 · Softly Plump & Full-Curved (+18–25 kg Real Tissue)",
    6: "Stage 6 · Deeply Plump & Cushion-Curved (+25–33 kg Real Tissue)",
    7: "Stage 7 · Heavily Voluptuous & Doughy-Soft (+33–41 kg Real Tissue)",
    8: "Stage 8 · Lavishly Heavy & Pillowy-Round (+41–50 kg Real Tissue)",
    9: "Stage 9 · Sumptuously Massive & Ultra-Plump (+50+ kg Real Tissue)",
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
    """Creates initial metabolic, Body Fat %, permanent tissue, trainable consumption limit, and bloat/digestion state."""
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
        "gastric_stretch_kg": 0.0,          # Bounded trainable stomach stretch (+kg above base_stomach_capacity_kg)
        "satiety_hangover": 0.0,            # Post-feast appetite suppression carryover (0.0..0.95, like morning after Thanksgiving)
        "hangover_is_post_sleep": False,    # True once a post-feast hangover has carried across overnight sleep into morning
        "last_feast_raw_hangover": 0.0,     # Pre-resistance feast hangover (tracks when heavy weight shrugged off hangover!)
        "glycogen_water_kg": 0.0,           # Transient carb/sodium water retention (drains per girl's hourly water rate)
        "current_meal_kcal": 0.0,           # Undigested calories currently sitting in stomach
        "unabsorbed_surplus_kcal": 0.0,     # Net surplus kcal in gut waiting to convert to tissue as bloat digests
        "converted_intraday_kcal": 0.0,     # Net surplus kcal already converted during intraday slot advances today
        "daily_displaced_kcal": 0.0,        # Regular meal kcal displaced today (capped realistically at one ~650 kcal dinner!)
        "last_bloat_faded_kg": 0.0,         # How much temporary bloat mass faded away on most recent slot/night
        "last_bloat_converted_kg": 0.0,     # How much permanent tissue synthesized as that bloat digested
        "wardrobe_allowance_kg": 0.0,
        "broken_outfits_today": {},
        "broken_underwear_today": {},
        "locked_broken_outfit_today": None,
        "replaced_outfits": {},
        "replaced_underwear": {},
        "destroyed_wardrobe_history": [],
        "episodic_memory": init_heroine_episodic_memory(char_id),
        "private_days_with_leo": 0,
        "triggered_private_milestones": [],
        "late_s4_habit_start_abs_day": None,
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


def get_trainable_stretch_cap_kg(char_state: Dict[str, Any]) -> float:
    """Maximum trainable stomach stretch (+kg) achievable via repeated full/pushed meals (bounded anatomical training cap)."""
    spec = CHARACTERS[char_state["id"]]
    return round(float(spec.get("max_gastric_stretch_kg", 0.55)) * 1.40, 2)


def get_heavy_weight_satiety_resistance(char_state: Dict[str, Any]) -> float:
    """
    Models heavy-weight leptin & post-prandial satiety resistance (0.00 -> 0.94):
      - Trim / mild gain (+0 to +8 kg): ~0.00 - 0.03 (gets full post-feast 'Thanksgiving next-morning' appetite loss).
      - Moderate curvy (+14 to +20 kg): ~0.15 - 0.35 (noticeable hangover, softening gradually).
      - Fairly heavy Stage-5 weight (+28 to +45+ kg, ~90-110+ kg): ~0.65 - 0.90+ (almost completely eliminates
        post-feast appetite hangover, capping at ~94% so only a faint ~6% trace remains!).
    """
    spec = CHARACTERS[char_state["id"]]
    base_w = float(spec["base_weight_kg"])
    base_fat = base_w * (float(spec["base_bf_pct"]) / 100.0)
    fat_gain = float(char_state.get("fat_gain_kg", 0.0))
    lean_gain = float(char_state.get("lean_gain_kg", 0.0))
    true_gain_kg = max(0.0, fat_gain + lean_gain)

    fat_kg = max(5.0, base_fat + fat_gain)
    true_w = max(40.0, base_w + fat_gain + lean_gain)
    bf_pct = (fat_kg / true_w) * 100.0

    eff_gain = max(0.0, true_gain_kg - 3.5)
    if eff_gain <= 0.0:
        return 0.0
    # Smooth Hill curve centered around +23.5 kg real tissue gain (eff_gain = 20.0)
    midpoint_kg = float(spec.get("heavy_resistance_midpoint_kg", 17.5))
    num = eff_gain ** 2.65
    den = (midpoint_kg ** 2.65) + num
    hill = num / den
    bf_bonus = min(0.04, max(0.0, (bf_pct - 42.0) * 0.0025))
    return round(min(0.94, (0.91 * hill) + bf_bonus), 3)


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
    trainable_cap = get_trainable_stretch_cap_kg(char_state)
    if "gastric_stretch_kg" not in char_state:
        pastries = int(char_state.get("pastries_eaten", 0))
        s_rate = float(spec.get("gastric_stretch_rate", 0.016))
        char_state["gastric_stretch_kg"] = round(min(trainable_cap, pastries * s_rate * 0.45), 3)
    else:
        char_state["gastric_stretch_kg"] = round(
            min(trainable_cap, max(0.0, float(char_state.get("gastric_stretch_kg", 0.0)))), 3
        )
    char_state.setdefault("satiety_hangover", 0.0)
    char_state.setdefault("hangover_is_post_sleep", False)
    char_state.setdefault("last_feast_raw_hangover", 0.0)
    char_state.setdefault("glycogen_water_kg", 0.0)
    char_state.setdefault("current_meal_kcal", 0.0)
    char_state.setdefault("unabsorbed_surplus_kcal", 0.0)
    char_state.setdefault("converted_intraday_kcal", 0.0)
    char_state.setdefault("daily_displaced_kcal", 0.0)
    char_state.setdefault("last_bloat_faded_kg", 0.0)
    char_state.setdefault("last_bloat_converted_kg", 0.0)
    char_state.setdefault("thanksgiving_feasts", 0)
    char_state.setdefault("thanksgiving_kcal_total", 0)
    char_state.setdefault("broken_outfits_today", {})
    char_state.setdefault("broken_underwear_today", {})
    char_state.setdefault("locked_broken_outfit_today", None)
    char_state.setdefault("replaced_outfits", {})
    char_state.setdefault("replaced_underwear", {})
    char_state.setdefault("destroyed_wardrobe_history", [])
    char_state.setdefault("private_days_with_leo", 0)
    char_state.setdefault("triggered_private_milestones", [])
    char_state.setdefault("late_s4_habit_start_abs_day", None)
    ensure_heroine_episodic_memory(cid, char_state)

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


def get_consumption_limits(char_state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Computes the heroine's live consumption limits and post-feast appetite state:
      1. Bounded Trainable Comfortable Limit (`comfortable_cap_kg`): base + trained stretch (capped) + heavy-weight allowance.
      2. Pushable Single-Meal Ceiling (`max_push_cap_kg`, ~148-176% of comfortable limit): can be pushed past for one big feast,
         but physically caps consumption at that ceiling.
      3. Post-Feast Satiety Hangover (`satiety_hangover`): pushing past her comfortable limit leaves her unhungry or eating
         significantly less in the next slot / next morning (like the morning after Thanksgiving)—unless fairly heavy permanent
         weight (`heavy_resistance` up to 94%) has almost completely eliminated that off-switch!
    """
    _upgrade_legacy_char_state(char_state)
    spec = CHARACTERS[char_state["id"]]
    base_cap = float(spec.get("base_stomach_capacity_kg", 0.82))
    trainable_cap = get_trainable_stretch_cap_kg(char_state)
    trained_stretch = min(trainable_cap, max(0.0, float(char_state.get("gastric_stretch_kg", 0.0))))
    stretch_trained_pct = round((trained_stretch / max(0.1, trainable_cap)) * 100.0, 0)

    heavy_res = get_heavy_weight_satiety_resistance(char_state)
    heavy_cap_mult = float(spec.get("heavy_cap_bonus_mult", 0.42))
    heavy_cap_bonus = round(base_cap * heavy_cap_mult * heavy_res, 2)
    comfortable_cap = round(base_cap + trained_stretch + heavy_cap_bonus, 2)

    if "base_push_limit_mult" in spec:
        base_push_mult = float(spec["base_push_limit_mult"])
    else:
        base_push_mult = 1.46 + max(0.0, (float(spec.get("sweet_tooth", 0.80)) - 0.75) * 0.40)
    heavy_push_bonus = float(spec.get("heavy_push_bonus_mult", 0.24))
    push_mult = base_push_mult + (heavy_push_bonus * heavy_res)
    max_push_cap = round(comfortable_cap * push_mult, 2)
    max_push_pct = round(push_mult * 100.0, 0)

    stomach_now = max(0.0, float(char_state.get("stomach_food_kg", 0.0)))
    hangover = min(0.95, max(0.0, float(char_state.get("satiety_hangover", 0.0))))
    raw_last_feast = float(char_state.get("last_feast_raw_hangover", 0.0))
    is_full_100 = (stomach_now < 0.06) and (hangover < 0.04)

    if stomach_now >= (max_push_cap - 0.12) or stomach_now >= (comfortable_cap * 1.32):
        appetite_mult = 0.0
        can_push = False
        appetite_status = "Stuffed to Max Limit — Needs Tea & Walk or Belly Massage (0% Appetite)"
    elif hangover >= 0.52:
        appetite_mult = round(max(0.10, 0.26 - (hangover - 0.52) * 0.36), 2)
        can_push = False
        appetite_status = f"Post-Feast Hangover — Needs Tea & Walk or Belly Massage ({int(round(appetite_mult * 100))}% Appetite)"
    elif hangover >= 0.04 or stomach_now >= 0.06:
        stomach_pen = min(0.75, (stomach_now / max(0.5, comfortable_cap)) * 0.72) if stomach_now >= 0.06 else 0.0
        hang_pen = hangover * 1.15 if hangover >= 0.04 else 0.0
        appetite_mult = round(min(0.95, max(0.25, 1.0 - max(stomach_pen, hang_pen) - 0.25 * min(stomach_pen, hang_pen))), 2)
        can_push = False
        appetite_status = f"Below 100% Appetite — Needs Tea & Walk or Belly Massage ({int(round(appetite_mult * 100))}% Appetite)"
    else:
        appetite_mult = 1.0
        can_push = True
        if heavy_res >= 0.65 and raw_last_feast >= 0.45:
            appetite_status = (
                f"Heavy-Weight Appetite — Feast Hangover {int(round(heavy_res * 100))}% Shrugged Off "
                f"(100% Ready — Eats to Max!)"
            )
        else:
            appetite_status = "Hungry & Ready — Eats to Max Limit (100% Appetite)"

    readiness_pct = 100 if is_full_100 else min(95, int(round(appetite_mult * 100.0)))
    return {
        "base_cap_kg": round(base_cap, 2),
        "trainable_stretch_cap_kg": trainable_cap,
        "trained_stretch_kg": round(trained_stretch, 2),
        "stretch_trained_pct": int(stretch_trained_pct),
        "heavy_cap_bonus_kg": heavy_cap_bonus,
        "comfortable_cap_kg": comfortable_cap,
        "max_push_cap_kg": max_push_cap,
        "max_push_pct": int(max_push_pct),
        "satiety_hangover": round(hangover, 3),
        "heavy_resistance": heavy_res,
        "heavy_resistance_pct": int(round(heavy_res * 100.0)),
        "appetite_mult": appetite_mult,
        "appetite_readiness_pct": readiness_pct,
        "is_at_full_appetite": is_full_100,
        "can_push_past_limit": can_push,
        "appetite_status_label": appetite_status,
    }


def get_gastric_capacity_kg(char_state: Dict[str, Any]) -> float:
    """Returns comfortable meal consumption limit (kg), combining bounded trained stretch + heavy-weight adaptation."""
    return get_consumption_limits(char_state)["comfortable_cap_kg"]


def get_effective_hourly_digestion_rates(char_state: Dict[str, Any]) -> Tuple[float, float]:
    """
    Returns (hourly_stomach_rate, hourly_water_rate) tailored to THIS girl's individual physiology AND current weight:
      1. Personal baseline speed (Yselle 15.2%/hr up to Ione 21.5%/hr).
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
    week: Optional[int] = None,
    day: Optional[int] = None,
) -> Dict[str, float]:
    """
    Models individualized hourly intraday digestion across `hours_elapsed` (or overnight),
    plus smooth progression of Post-Feast Satiety Hangover.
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
            if (
                cid == "delphine"
                and char_state["tissue_gain_kg"] >= DELPHINE_LATE_S4_HABIT_START_KG
                and char_state.get("late_s4_habit_start_abs_day") is None
                and week is not None
                and day is not None
            ):
                char_state["late_s4_habit_start_abs_day"] = max(1, (int(week) - 1) * DAYS_PER_WEEK + int(day))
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

    # Decay post-feast satiety hangover across elapsed hours (lingering into next morning like Thanksgiving, clearing by evening!)
    heavy_res = get_heavy_weight_satiety_resistance(char_state)
    cur_hang = float(char_state.get("satiety_hangover", 0.0))
    if cur_hang > 0.0:
        if overnight:
            next_hang = round(cur_hang * max(0.18, 0.74 - 0.42 * heavy_res), 3)
            char_state["hangover_is_post_sleep"] = True
        elif char_state.get("hangover_is_post_sleep", False):
            # Morning-after hangover clears progressively from Morning -> Afternoon -> Evening
            next_hang = round(cur_hang * max(0.15, 0.50 - 0.25 * heavy_res), 3)
        else:
            # Same-day post-feast fullness stays potent for the rest of the day
            next_hang = round(cur_hang * max(0.28, 0.78 - 0.34 * heavy_res), 3)
        if next_hang < 0.08:
            char_state["satiety_hangover"] = 0.0
            char_state["hangover_is_post_sleep"] = False
            char_state["last_feast_raw_hangover"] = 0.0
        else:
            char_state["satiety_hangover"] = next_hang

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
    by 1.65x across `walk_hours`, gently eases post-feast satiety hangover, AND burns active walking kcal!
    """
    _upgrade_legacy_char_state(char_state)
    spec = CHARACTERS[char_state["id"]]
    eff_stomach_hr, eff_water_hr = get_effective_hourly_digestion_rates(char_state)
    before_bloat = float(char_state["stomach_food_kg"]) + float(char_state["glycogen_water_kg"])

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
    if rem_stomach < 0.08 or rem_kcal < 60.0:
        char_state["stomach_food_kg"] = 0.0
        char_state["stomach_fat_g"] = 0.0
        char_state["current_meal_kcal"] = 0.0
    else:
        char_state["stomach_food_kg"] = rem_stomach
        char_state["stomach_fat_g"] = rem_fat_g
        char_state["current_meal_kcal"] = rem_kcal

    rem_water = round(float(char_state["glycogen_water_kg"]) * water_ret, 3)
    char_state["glycogen_water_kg"] = 0.0 if rem_water < 0.06 else rem_water

    # Warm herbal tea & brisk movement soothe ~72% of lingering post-feast satiety hangover toward 100% readiness
    cur_hang = float(char_state.get("satiety_hangover", 0.0))
    if cur_hang > 0.0:
        eased_hang = round(cur_hang * 0.28, 3)
        char_state["satiety_hangover"] = 0.0 if eased_hang < 0.08 else eased_hang
        if char_state["satiety_hangover"] == 0.0:
            char_state["hangover_is_post_sleep"] = False

    after_bloat = float(char_state["stomach_food_kg"]) + float(char_state["glycogen_water_kg"])
    faded = max(0.0, before_bloat - after_bloat)
    char_state["last_bloat_faded_kg"] = round(faded, 2)
    char_state["last_bloat_converted_kg"] = 0.0
    return {"bloat_faded_kg": round(faded, 3), "kcal_walked_off": round(burned_off, 1)}


def apply_belly_massage_relief(char_state: Dict[str, Any]) -> Dict[str, float]:
    """
    Gentle, warm clockwise abdominal massage relieves temporary stomach fullness/bloat (~62%),
    eases glycogen/sodium water tightness (~50%), and clears ~78% of lingering satiety/hunger
    hangover—helping restore her back toward 100% appetite without burning pending surplus calories.
    """
    _upgrade_legacy_char_state(char_state)
    before_bloat = float(char_state["stomach_food_kg"]) + float(char_state["glycogen_water_kg"])
    before_hangover = float(char_state.get("satiety_hangover", 0.0))

    stomach_ret = 0.38
    water_ret = 0.50

    rem_stomach = round(float(char_state["stomach_food_kg"]) * stomach_ret, 3)
    rem_fat_g = round(float(char_state.get("stomach_fat_g", 0.0)) * stomach_ret, 1)
    rem_kcal = round(float(char_state["current_meal_kcal"]) * stomach_ret, 1)
    if rem_stomach < 0.08 or rem_kcal < 60.0:
        char_state["stomach_food_kg"] = 0.0
        char_state["stomach_fat_g"] = 0.0
        char_state["current_meal_kcal"] = 0.0
    else:
        char_state["stomach_food_kg"] = rem_stomach
        char_state["stomach_fat_g"] = rem_fat_g
        char_state["current_meal_kcal"] = rem_kcal

    rem_water = round(float(char_state["glycogen_water_kg"]) * water_ret, 3)
    char_state["glycogen_water_kg"] = 0.0 if rem_water < 0.06 else rem_water

    # Relieve ~78% of lingering post-feast satiety/hunger hangover toward 100% readiness
    if before_hangover > 0.0:
        eased_hang = round(before_hangover * 0.22, 3)
        char_state["satiety_hangover"] = 0.0 if eased_hang < 0.08 else eased_hang
        if char_state["satiety_hangover"] == 0.0:
            char_state["hangover_is_post_sleep"] = False

    after_bloat = float(char_state["stomach_food_kg"]) + float(char_state["glycogen_water_kg"])
    after_hangover = float(char_state.get("satiety_hangover", 0.0))
    faded = max(0.0, before_bloat - after_bloat)
    hangover_eased = max(0.0, before_hangover - after_hangover)

    char_state["last_bloat_faded_kg"] = round(faded, 2)
    char_state["last_bloat_converted_kg"] = 0.0
    return {
        "bloat_faded_kg": round(faded, 3),
        "hangover_eased": round(hangover_eased, 3),
        "hangover_remaining": round(after_hangover, 3),
    }


def get_outfit_allowance_kg(char_state: Dict[str, Any], outfit_key: str) -> float:
    """Returns the permanent tailoring allowance (kg) for a specific outfit (0.0 until broken & permanently replaced)."""
    base_allow = float(char_state.get("wardrobe_allowance_kg", 0.0))
    rep = char_state.get("replaced_outfits", {}).get(outfit_key)
    if rep:
        return max(base_allow, float(rep.get("allowance_kg", 0.0)))
    return base_allow


def get_underwear_allowance_kg(char_state: Dict[str, Any], underwear_key: str) -> float:
    """Returns the permanent sizing allowance (kg) for a specific underwear set."""
    base_allow = float(char_state.get("wardrobe_allowance_kg", 0.0))
    rep = char_state.get("replaced_underwear", {}).get(underwear_key)
    if rep:
        return max(base_allow, float(rep.get("allowance_kg", 0.0)))
    return base_allow


def mark_outfit_broken_today(
    char_state: Dict[str, Any],
    outfit_key: str,
    outfit_label: str,
    headline: str,
    detail_core: str,
    tier_badge_core: str,
    cause_tag: str,
    inline_prose: str,
    weight_kg: float = 0.0,
) -> Dict[str, Any]:
    """
    Marks `outfit_key` as critically broken for the entire rest of the day!
    It stays broken even as intraday bloat digests, and is permanently retired & replaced overnight.
    """
    _upgrade_legacy_char_state(char_state)
    bmap = char_state.setdefault("broken_outfits_today", {})
    if outfit_key not in bmap:
        bmap[outfit_key] = {
            "outfit_key": outfit_key,
            "outfit_label": outfit_label,
            "headline": headline,
            "detail_core": detail_core,
            "tier_badge_core": tier_badge_core,
            "cause_tag": cause_tag,
            "inline_prose": inline_prose,
            "broken_at_weight_kg": round(weight_kg, 1),
        }
    if not char_state.get("locked_broken_outfit_today"):
        char_state["locked_broken_outfit_today"] = outfit_key
    return bmap[outfit_key]


def mark_underwear_broken_today(
    char_state: Dict[str, Any],
    underwear_key: str,
    underwear_label: str,
    detail_core: str,
    weight_kg: float = 0.0,
) -> Dict[str, Any]:
    """Marks `underwear_key` as snapped/rolled-broken for the rest of today, queued for permanent overnight replacement."""
    _upgrade_legacy_char_state(char_state)
    umap = char_state.setdefault("broken_underwear_today", {})
    if underwear_key not in umap:
        umap[underwear_key] = {
            "underwear_key": underwear_key,
            "underwear_label": underwear_label,
            "detail_core": detail_core,
            "broken_at_weight_kg": round(weight_kg, 1),
        }
    return umap[underwear_key]


def get_outfit_fit_metrics(
    char_state: Dict[str, Any],
    outfit_key: str,
    metrics: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Computes per-outfit resting & live tension, honoring broken-today persistence and upsized permanent replacements."""
    _upgrade_legacy_char_state(char_state)
    spec = CHARACTERS[char_state["id"]]
    m = metrics if metrics is not None else get_character_metrics(char_state)
    allow_kg = get_outfit_allowance_kg(char_state, outfit_key)
    rep_info = char_state.get("replaced_outfits", {}).get(outfit_key, {})
    times_rep = int(rep_info.get("times_replaced", 0))
    broken_info = char_state.get("broken_outfits_today", {}).get(outfit_key)
    is_broken = broken_info is not None

    bloat_mult = float(spec.get("bloat_waist_mult", 1.0))
    rest_tension = max(0.0, float(m["true_gain_kg"]) - allow_kg)
    live_tension = rest_tension + ((float(m["stomach_bloat_kg"]) * 2.15) + (float(m["glycogen_water_kg"]) * 0.65)) * bloat_mult

    if is_broken:
        rest_fit = "💥 Broken for Rest of Today (Replaced Overnight)"
        live_fit = "💥 Broken for Rest of Today (Blown Fastener / Split Seam!)"
    else:
        rest_fit = _classify_fit(rest_tension)
        live_fit = _classify_fit(live_tension)

    return {
        "outfit_key": outfit_key,
        "allowance_kg": round(allow_kg, 2),
        "times_replaced": times_rep,
        "is_broken_today": is_broken,
        "broken_record": broken_info,
        "resting_tension_kg": round(rest_tension, 2),
        "live_tension_kg": round(live_tension, 2),
        "resting_fit_status": rest_fit,
        "fit_status": live_fit,
    }


def compute_regional_folds_and_rolls(
    cid: str,
    true_gain_kg: float,
    body_fat_pct: float,
    delta_bust_cm: float,
    delta_waist_cm: float,
    delta_hips_cm: float,
    bloat_waist_cm: float,
    live_tension_kg: float,
) -> Dict[str, Any]:
    """
    Computes build-specific emergence of muffin-tops, love-handles, waist/bra-band rolls,
    bosom-to-belly creases, and lap-overlapping belly folds at each heroine's individual
    `gain_cm_per_kg`, `height_cm`, and `body_fat_pct` rates (never permanent at Stage 0!).
    """
    spec = CHARACTERS[cid]
    compact = 166.0 / float(spec["height_cm"])
    bf_soft = float(body_fat_pct) / 24.0

    if true_gain_kg < 1.8:
        if bloat_waist_cm >= 2.2 and live_tension_kg >= 1.8:
            return {
                "has_permanent_rolls": False,
                "muffin_top_stage": 0,
                "love_handles_stage": 0,
                "rolls_stage": 0,
                "folds_stage": 0,
                "has_bosom_belly_crease": False,
                "has_lap_belly_overlap": False,
                "summary_badge": "🎈 Temporary Bloat Waistband Pinch (Zero Permanent Rolls or Pooch)",
                "prose_clause": "",
            }
        if true_gain_kg >= 0.7:
            return {
                "has_permanent_rolls": False,
                "muffin_top_stage": 0,
                "love_handles_stage": 0,
                "rolls_stage": 0,
                "folds_stage": 0,
                "has_bosom_belly_crease": False,
                "has_lap_belly_overlap": False,
                "summary_badge": "🌿 Stage 0 · Trace Loss of Sharp Ab Definition (Flat Stomach, Zero Pooch)",
                "prose_clause": "Aside from losing a tiny trace of sharp abdominal surface definition, her stomach stays flat with zero rolls or pooch.",
            }
        return {
            "has_permanent_rolls": False,
            "muffin_top_stage": 0,
            "love_handles_stage": 0,
            "rolls_stage": 0,
            "folds_stage": 0,
            "has_bosom_belly_crease": False,
            "has_lap_belly_overlap": False,
            "summary_badge": "🌿 Stage 0 · Crisp Baseline Definition (No Rolls, Folds, or Pooch)",
            "prose_clause": "",
        }

    if true_gain_kg < 3.6:
        return {
            "has_permanent_rolls": False,
            "muffin_top_stage": 0,
            "love_handles_stage": 0,
            "rolls_stage": 0,
            "folds_stage": 0,
            "has_bosom_belly_crease": False,
            "has_lap_belly_overlap": False,
            "summary_badge": "🌿 Early/Mid Stage 1 · Softened Midriff Definition (No Obvious Tells Yet)",
            "prose_clause": "She has lost crisp abdominal and oblique muscle definition into a smooth un-toned midsection, without any obvious weight-gain tells or rolls yet.",
        }

    if true_gain_kg < 4.5:
        return {
            "has_permanent_rolls": False,
            "muffin_top_stage": 0,
            "love_handles_stage": 0,
            "rolls_stage": 0,
            "folds_stage": 0,
            "has_bosom_belly_crease": False,
            "has_lap_belly_overlap": False,
            "summary_badge": "🌱 Late Stage 1 · First Tiny Lower-Belly Pooch (Zero Rolls or Love-Handles)",
            "prose_clause": "Having lost sharp midriff definition across Stage 1, her first subtle tell has appeared at the late end of Stage 1: a tiny, soft lower-belly pooch just below her navel.",
        }

    waist_crest = (0.68 * delta_waist_cm + 0.32 * delta_hips_cm) * compact * bf_soft + (
        0.35 * bloat_waist_cm if live_tension_kg >= 1.5 else 0.0
    )
    flank_score = (0.52 * delta_waist_cm + 0.48 * delta_hips_cm) * bf_soft
    roll_score = delta_waist_cm * compact * bf_soft
    bosom_belly_score = (0.54 * delta_bust_cm + 0.46 * delta_waist_cm) * compact * bf_soft
    apron_lap_score = (0.64 * delta_waist_cm + 0.36 * delta_hips_cm) * compact * bf_soft

    # 1. Gradual Muffin-top over snug waistbands (starts gently in mid/late Stage 2+ when tight clothes pinch)
    if true_gain_kg < 5.3 or (live_tension_kg < 1.45 and waist_crest < 10.5):
        muffin_stage = 0
    elif true_gain_kg >= 20.0 and waist_crest >= 18.0 and live_tension_kg >= 2.2:
        muffin_stage = 3
    elif true_gain_kg >= 12.5 and waist_crest >= 11.0 and live_tension_kg >= 1.7:
        muffin_stage = 2
    elif waist_crest >= 4.2 and live_tension_kg >= 1.45:
        muffin_stage = 1
    else:
        muffin_stage = 0

    # 2. Gradual Love-handles at flanks & hip crests (gentle onset in late Stage 2, deeper in Stage 3+)
    if true_gain_kg >= 22.0 and flank_score >= 19.5:
        lh_stage = 3
    elif true_gain_kg >= 13.5 and flank_score >= 12.2:
        lh_stage = 2
    elif true_gain_kg >= 6.4 and flank_score >= 5.5:
        lh_stage = 1
    else:
        lh_stage = 0

    # 3. Gradual Waist & bra-line rolls (no standing rolls in Stage 2; seated crease in Stage 3, standing rolls in Stage 4+)
    if true_gain_kg >= 33.0 and roll_score >= 28.0:
        rolls_stage = 4
    elif true_gain_kg >= 23.0 and roll_score >= 19.5:
        rolls_stage = 3
    elif true_gain_kg >= 14.2 and roll_score >= 12.5:
        rolls_stage = 2
    elif true_gain_kg >= 9.0 and roll_score >= 8.2:
        rolls_stage = 1
    else:
        rolls_stage = 0

    # 4. Deep belly folds, bosom-meets-belly crease, and belly-covers-lap apron overlap (Stage 4 late / Stage 5+)
    has_bosom_belly = (bosom_belly_score >= 15.8 and true_gain_kg >= 14.0) or true_gain_kg >= 18.0
    has_lap_overlap = true_gain_kg >= 20.0 or apron_lap_score >= 21.0
    if true_gain_kg >= 30.0 or apron_lap_score >= 28.0:
        folds_stage = 3
    elif has_lap_overlap:
        folds_stage = 2
    elif has_bosom_belly or (true_gain_kg >= 14.5 and apron_lap_score >= 14.5):
        folds_stage = 1
    else:
        folds_stage = 0

    badges: List[str] = []
    parts: List[str] = []

    if muffin_stage == 1:
        badges.append("Gentle Waistband Crest")
        parts.append("a gentle soft muffin-top curve resting lightly above her snug waistband")
    elif muffin_stage == 2:
        badges.append("Plush Muffin-Top")
        parts.append("a plush, unmistakable muffin-top swelling softly over her pinched waistband")
    elif muffin_stage == 3:
        badges.append("Heavy Overhanging Muffin-Top")
        parts.append("a deep, pillowy muffin-top spilling heavily over and burying her waistband")

    if lh_stage == 1:
        badges.append("Subtle Flank Padding")
        parts.append("subtle soft love-handle padding smoothing out her hip crests")
    elif lh_stage == 2:
        badges.append("Plush Love-Handles")
        parts.append("plush, hand-filling love-handles rounding out both flanks")
    elif lh_stage == 3:
        badges.append("Deep Cushioned Love-Handles")
        parts.append("thick, deeply cushioned love-handles flaring generously over her hips")

    if rolls_stage == 1:
        badges.append("Soft Seated Waist Crease")
        parts.append("a soft natural waist crease when seated and a faint bra-band indentation")
    elif rolls_stage == 2:
        badges.append("Soft Standing Waist Roll")
        parts.append("soft standing waist rolls and gentle bra-line cushions")
    elif rolls_stage == 3:
        badges.append("Double-Tiered Waist Rolls")
        parts.append("thick, double-tiered waist and plush back rolls")
    elif rolls_stage == 4:
        badges.append("Multi-Tiered Stacked Rolls")
        parts.append("deep, multi-tiered stacked waist and ribcage rolls")

    if folds_stage == 1:
        if has_bosom_belly:
            badges.append("Bosom-to-Belly Crease")
            parts.append("a warm crease where her full bosom begins brushing her soft upper belly")
        else:
            badges.append("Soft Lower-Belly Fold")
            parts.append("a soft under-navel lower-belly crease")
    elif folds_stage == 2:
        badges.append("Bosom-Belly Fold & Lap Overlap")
        parts.append(
            "a warm fold where her heavy bosom meets her rounded upper belly and a plush lower-belly overlap resting onto her upper lap"
        )
    elif folds_stage == 3:
        badges.append("Deep Bosom-Belly & Apron Lap Folds")
        parts.append(
            "a deep, velvety crease where her heavy bosom rests directly atop her belly alongside a heavy apron belly fold covering her upper lap"
        )

    has_any = bool(parts)
    if not has_any:
        stage2_note = (
            "Her late-Stage-1 pooch has grown into a noticeably softer lower-tummy curve and fuller hip line, gradually becoming easier to spot without forming deep rolls yet."
            if true_gain_kg < 8.0
            else "Her silhouette has rounded out smoothly across her waist, tummy, and hips without deep standing folds yet."
        )
        return {
            "has_permanent_rolls": False,
            "muffin_top_stage": 0,
            "love_handles_stage": 0,
            "rolls_stage": 0,
            "folds_stage": 0,
            "has_bosom_belly_crease": False,
            "has_lap_belly_overlap": False,
            "summary_badge": "🍑 Stage 2 · Emerging Soft Tummy Curve & Fuller Hips (Smooth, No Deep Rolls Yet)",
            "prose_clause": stage2_note,
        }

    if len(parts) == 1:
        joined = parts[0]
    elif len(parts) == 2:
        joined = f"{parts[0]} and {parts[1]}"
    else:
        joined = ", ".join(parts[:-1]) + f", and {parts[-1]}"

    return {
        "has_permanent_rolls": True,
        "muffin_top_stage": muffin_stage,
        "love_handles_stage": lh_stage,
        "rolls_stage": rolls_stage,
        "folds_stage": folds_stage,
        "has_bosom_belly_crease": has_bosom_belly,
        "has_lap_belly_overlap": has_lap_overlap,
        "summary_badge": " · ".join(badges),
        "prose_clause": f"At her personal gain distribution, her softened silhouette now shows {joined}.",
    }


def get_character_metrics(char_state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Computes strictly separated metrics for:
      - PERMANENT TRUE TISSUE WEIGHT & BODY FAT % (never inflated by stomach food or transient water)
      - TEMPORARY BLOAT (stomach food/drink bolus + glycogen-bound water, expanding waist ONLY)
      - BUILD-SPECIFIC ROLLS, FOLDS, LOVE-HANDLES & MUFFIN-TOPS
      - BOUNDED TRAINABLE CONSUMPTION LIMIT, PUSHABLE CEILING, POST-FEAST HANGOVER & HEAVY-WEIGHT RESISTANCE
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
    thigh_cm = base_m.get("thigh", 55.0) + (permanent_weighted_gain * rates.get("thigh", 0.68))

    bloat_waist_mult = float(spec.get("bloat_waist_mult", 1.0))
    bloat_waist_cm = ((stomach_bloat_kg * 3.10) + (water_bloat_kg * 1.05)) * bloat_waist_mult
    live_waist_cm = resting_waist_cm + bloat_waist_cm

    resting_tension_kg = max(0.0, true_gain_kg - char_state["wardrobe_allowance_kg"])
    live_tension_kg = resting_tension_kg + ((stomach_bloat_kg * 2.15) + (water_bloat_kg * 0.65)) * bloat_waist_mult

    resting_fit_status = _classify_fit(resting_tension_kg)
    fit_status = _classify_fit(live_tension_kg)

    stage = get_weight_stage(max(0.0, true_gain_kg))

    limits = get_consumption_limits(char_state)
    base_cap_kg = limits["base_cap_kg"]
    stomach_cap_kg = limits["comfortable_cap_kg"]
    gastric_stretch_kg = limits["trained_stretch_kg"]
    stretch_ratio = gastric_stretch_kg / max(0.5, base_cap_kg)
    stomach_fill_pct = min(360.0, (stomach_bloat_kg / max(0.5, stomach_cap_kg)) * 100.0)

    char_forbes_c = float(spec.get("forbes_c", 6.0 if cid == "ione" else 4.1))
    unabs_kcal = max(0.0, float(char_state.get("unabsorbed_surplus_kcal", 0.0)))
    pend_fat_kg, pend_lean_kg = partition_net_calories(
        net_kcal=unabs_kcal,
        current_fat_kg=fat_kg,
        is_athletic=(cid == "ione"),
        forbes_c=char_forbes_c,
    )
    pending_tissue_kg = max(0.0, pend_fat_kg + pend_lean_kg)
    current_meal_kcal = max(0.0, float(char_state.get("current_meal_kcal", 0.0)))

    if bloat_waist_cm < 0.75:
        bloat_level = 0
        bloat_label = (
            "Empty Stomach (Still Full from Yesterday's Feast!)" if limits["satiety_hangover"] >= 0.40
            else "Flat / Settled Stomach"
        )
    elif bloat_waist_cm < 1.50 and stomach_fill_pct < 70.0:
        bloat_level = 1
        bloat_label = "Faint Post-Snack Fullness"
    elif bloat_waist_cm < 2.50 and stomach_fill_pct < 96.0:
        bloat_level = 1
        bloat_label = (
            "Comfortably Full (Trained Appetite)" if (gastric_stretch_kg >= 0.18 and stomach_fill_pct < 75.0)
            else "Gentle Post-Pastry Lower-Tummy Swell"
        )
    else:
        bloat_level = 2
        if stomach_fill_pct >= 135.0 or bloat_waist_cm >= 5.40:
            bloat_label = f"Pushed Near Physical Limit ({stomach_fill_pct:.0f}% Feast-Stuffed!)"
        elif stomach_fill_pct >= 104.0 or bloat_waist_cm >= 4.20:
            bloat_label = f"Pushed Past Comfortable Limit ({stomach_fill_pct:.0f}% Overstuffed!)"
        elif stomach_fill_pct >= 96.0:
            bloat_label = f"At Comfortable Limit ({stomach_fill_pct:.0f}% Full!)"
        elif gastric_stretch_kg >= 0.25 and stomach_fill_pct < 95.0:
            bloat_label = "Visibly Bloated (Yet Trained Stomach Has Room!)"
        else:
            bloat_label = "Rounded & Bloated Post-Meal Tummy"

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

    eff_consumption = spec["consumption_rate"] * (1.0 + stretch_ratio * 0.24 + limits["heavy_resistance"] * 0.18) * max(0.25, limits["appetite_mult"])
    if cid == "delphine" and char_state["affection"] > 45:
        eff_consumption += min(0.16, (char_state["affection"] - 45) * 0.003)

    base_stomach_hr = float(spec.get("hourly_stomach_digestion_rate", 0.175))
    eff_stomach_hr, eff_water_hr = get_effective_hourly_digestion_rates(char_state)
    digestion_delta_pct = (eff_stomach_hr - base_stomach_hr) * 100.0
    slot_hrs = INTRADAY_SLOT_HOURS.get(0, 8.5)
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
        "build_archetype": spec.get("build_archetype", "Balanced Feminine Frame"),
        "gain_focus_short": spec.get("gain_focus_short", "Balanced Curves"),
        "gain_pattern_prose": spec.get("gain_pattern_prose", ""),
        "forbes_c": round(char_forbes_c, 2),
        "bloat_waist_mult": round(bloat_waist_mult, 2),
        "base_stomach_capacity_kg": round(base_cap_kg, 2),
        "max_trained_comfortable_cap_kg": round(base_cap_kg + limits["trainable_stretch_cap_kg"], 2),
        "stomach_capacity_kg": round(stomach_cap_kg, 2),
        "gastric_stretch_kg": round(gastric_stretch_kg, 2),
        "trainable_stretch_cap_kg": limits["trainable_stretch_cap_kg"],
        "stretch_trained_pct": limits["stretch_trained_pct"],
        "heavy_cap_bonus_kg": limits["heavy_cap_bonus_kg"],
        "max_push_capacity_kg": limits["max_push_cap_kg"],
        "max_push_pct": limits["max_push_pct"],
        "satiety_hangover": limits["satiety_hangover"],
        "heavy_resistance_pct": limits["heavy_resistance_pct"],
        "appetite_readiness_pct": limits["appetite_readiness_pct"],
        "is_at_full_appetite": limits["is_at_full_appetite"],
        "can_push_past_limit": limits["can_push_past_limit"],
        "appetite_status_label": limits["appetite_status_label"],
        "stomach_fill_pct": round(stomach_fill_pct, 0),
        "digestion_label": spec.get("digestion_label", "Balanced Digestion"),
        "last_bloat_faded_kg": round(float(char_state.get("last_bloat_faded_kg", 0.0)), 2),
        "last_bloat_converted_kg": round(float(char_state.get("last_bloat_converted_kg", 0.0)), 3),
        "private_days_with_leo": int(char_state.get("private_days_with_leo", 0)),
        "revealing_private_unlock_days": int(HEROINE_REVEALING_UNLOCK_DAYS.get(cid, 0)),
        "revealing_private_unlocked": bool(
            cid not in HEROINE_REVEALING_UNLOCK_DAYS
            or int(char_state.get("private_days_with_leo", 0)) >= int(HEROINE_REVEALING_UNLOCK_DAYS.get(cid, 0))
        ),
        "late_s4_habit_start_abs_day": char_state.get("late_s4_habit_start_abs_day"),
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
        "base_thigh_cm": round(base_m.get("thigh", 55.0), 1),
        "delta_bust_cm": round(bust_cm - base_m["bust"], 1),
        "delta_waist_cm": round(resting_waist_cm - base_m["waist"], 1),
        "delta_hips_cm": round(hips_cm - base_m["hips"], 1),
        "delta_thigh_cm": round(thigh_cm - base_m.get("thigh", 55.0), 1),
        "unacknowledged_kg": round(resting_tension_kg, 2),
        "resting_fit_status": resting_fit_status,
        "fit_status": fit_status,
        "anatomy_folds": compute_regional_folds_and_rolls(
            cid=cid,
            true_gain_kg=true_gain_kg,
            body_fat_pct=body_fat_pct,
            delta_bust_cm=bust_cm - base_m["bust"],
            delta_waist_cm=resting_waist_cm - base_m["waist"],
            delta_hips_cm=hips_cm - base_m["hips"],
            bloat_waist_cm=bloat_waist_cm,
            live_tension_kg=live_tension_kg,
        ),
        "broken_outfits_count": len(char_state.get("broken_outfits_today", {})),
        "replaced_outfits_count": len(char_state.get("replaced_outfits", {})),
        "destroyed_history_count": len(char_state.get("destroyed_wardrobe_history", [])),
        "stage": stage,
        "stage_label": STAGE_LABELS.get(stage, STAGE_LABELS[9]),
        "bloat_level": bloat_level,
        "bloat_label": bloat_label,
        "bloat_vs_gain_state": bvg_state,
        "bloat_vs_gain_badge": bvg_badge,
    }

MAX_DAILY_DISPLACED_DINNER_KCAL = 650.0  # Even stuffed past capacity, skipping dinner can only displace ~1 normal meal!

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
    "delphine", "della", "nessa", "ione", "maelys", "maëlys", "elowen", "yselle", "leonie", "léonie",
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

    if any(k in low for k in ["butter tart", "butter-tart", "butter tarts"]):
        return dict(menu_by_id["butter_tart_flight"])
    if any(k in low for k in ["turkey", "cranberry", "stuffing"]):
        return dict(menu_by_id["turkey_cranberry_brioche"])
    if any(k in low for k in ["nanaimo"]):
        return dict(menu_by_id["nanaimo_bar_stack"])
    if any(k in low for k in ["beavertail", "beaver tail", "beavertails", "winterlude"]):
        return dict(menu_by_id["winterlude_beavertail"])
    if any(k in low for k in ["poutine", "cheese curd", "curds", "gravy"]):
        return dict(menu_by_id["quebec_poutine_bowl"])
    if any(k in low for k in ["eggnog", "yule", "buche", "bûche", "boxing day"]):
        return dict(menu_by_id["boxing_day_yule_eggnog"])
    if any(k in low for k in ["cabane", "taffy", "tarte au sucre", "sugar pie", "sugar shack"]):
        return dict(menu_by_id["cabane_maple_taffy_pie"])
    if any(k in low for k in ["hot cross", "hot-cross", "easter"]):
        return dict(menu_by_id["easter_hot_cross_cream"])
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

    for keywords, archetype in _GENERIC_TREAT_ARCHETYPES:
        matched_kw = next((kw for kw in keywords if re.search(rf"\b{re.escape(kw)}\b", low)), None)
        if matched_kw:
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

    m_range = re.search(r"\b(\d{1,2})\s*(?:-|to|or)\s*(\d{1,2})\b", low)
    if m_range:
        lo, hi = float(m_range.group(1)), float(m_range.group(2))
        if 1.0 <= lo <= hi <= 40.0:
            return round(rng.uniform(lo, hi), 1), True

    m_half = re.search(
        r"\b(\d{1,2}|one|two|three|four|five|six|seven|eight|nine|ten)\s+and\s+a\s+half\b",
        low,
    )
    if m_half:
        tok = m_half.group(1)
        base_n = float(tok) if tok.isdigit() else _WORD_NUMBERS.get(tok, 1.0)
        return base_n + 0.5, True

    m_digit = re.search(r"(?:\bx\s*(\d{1,2})\b|\b(\d{1,2})(?:\.\d)?\s*x?\b)", low)
    if m_digit:
        raw_num = m_digit.group(0).lower().replace("x", "").strip()
        try:
            val = float(raw_num)
            if 1.0 <= val <= 40.0:
                return val, True
        except ValueError:
            pass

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
      - Stomach-capacity & push-past-limit feeding ('I feed them till their stomach capacity', 'push past her limit', 'and more')
      - Specific target girls present in the scene (or all present girls if 'them'/'her'/unspecified).
    """
    local_rng = rng or random.SystemRandom()
    low = text.lower().strip()

    over_cap_patterns = [
        r"past\s+(?:her|their|max|full|stomach\s+|consumption\s+)?(?:capacity|limit)",
        r"over\s+(?:her|their|max|full|stomach\s+|consumption\s+)?(?:capacity|limit)",
        r"beyond\s+(?:her|their|max|full|stomach\s+|consumption\s+)?(?:capacity|limit)",
        r"push\s+(?:past|beyond|over)\s+(?:her|their|the)?\s*(?:limit|capacity)?",
        r"more\s+than\s+(?:her|their)\s+(?:stomach\s+)?(?:capacity|limit)",
        r"stomach\s+capacity\s+(?:and|or)\s+more",
        r"capacity\s+and\s+(?:beyond|more|then\s+some)",
        r"\boverstuff(?:ed|ing)?\b",
        r"\bbursting\b",
        r"thanksgiving[\-\s]*(?:size|style|level)?\s*(?:meal|feast)",
        r"until\s+(?:she|they)\s+can(?:'t|\s+not)\s+(?:eat|fit|hold|take)\s+(?:another|any\s*more)",
        r"till\s+(?:she|they)\s+can(?:'t|\s+not)\s+(?:eat|fit|hold|take)\s+(?:another|any\s*more)",
    ]
    to_cap_patterns = [
        r"stomach\s+capacit(?:y|ies)",
        r"consumption\s+limits?",
        r"(?:till|until|to)\s+(?:her|their|full|max)?\s*(?:capacit(?:y|ies)|limits?)",
        r"(?:till|until)\s+(?:she(?:'s|\s+is)|they(?:'re|\s+are))?\s*(?:completely\s+|totally\s+)?(?:full|stuffed)",
        r"fill\s+(?:her|their)\s+stomachs?",
        r"as\s+much\s+as\s+(?:she|they)\s+can\s+(?:eat|hold|fit|stomach)",
        r"feed\s+(?:her|them|[a-z]+)\s+full\b",
    ]

    is_over_cap = any(re.search(p, low) for p in over_cap_patterns)
    is_to_cap = is_over_cap or any(re.search(p, low) for p in to_cap_patterns)
    if is_to_cap and any(p in low for p in ["and more", "or more", "and beyond", "even more", "plus one more", "extra", "push"]):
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
        "platter", "tray", "mug", "mugs", "cup", "cups", "feast",
        "nanaimo", "beavertail", "beavertails", "poutine", "eggnog", "taffy", "turkey", "cranberry",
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

    alias_map = {
        "delphine": ["delphine", "della"],
        "nessa": ["nessa", "quillan"],
        "ione": ["ione", "mercer"],
        "maelys": ["maelys", "maëlys", "corven"],
        "elowen": ["elowen"],
        "yselle": ["yselle", "marceau"],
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
    Applies immediate café treat/drink consumption with a trainable comfortable consumption limit,
    a pushable single-meal ceiling, Thanksgiving-style post-feast satiety hangover, and heavy-weight resistance:
      1. Comfortable Limit (`comfortable_cap_kg`) trains up to a bounded cap (`trainable_stretch_cap_kg`) with full/pushed meals.
      2. She CAN push past her comfortable limit for a single big meal up to `max_push_cap_kg` (~148-176%), physically
         tapping out at that push ceiling (leaving any excess offered items behind!).
      3. Pushing past her comfortable limit creates a Post-Feast Satiety Hangover (`satiety_hangover`) so in the next slot
         or next morning she isn't hungry (barely nibbles or eats significantly less)—UNLESS she is at a fairly heavy
         permanent weight (`heavy_resistance` up to 94%), which almost completely gets rid of the hangover!
    """
    _upgrade_legacy_char_state(char_state)
    local_rng = rng or random.SystemRandom()
    cid = char_state["id"]
    spec = CHARACTERS[cid]

    limits = get_consumption_limits(char_state)
    base_cap = limits["base_cap_kg"]
    trainable_cap = limits["trainable_stretch_cap_kg"]
    stomach_cap_before = limits["comfortable_cap_kg"]
    max_push_base = limits["max_push_cap_kg"]
    cur_stretch = float(char_state.get("gastric_stretch_kg", 0.0))
    stomach_before_kg = float(char_state.get("stomach_food_kg", 0.0))
    hangover_before = limits["satiety_hangover"]
    heavy_res = limits["heavy_resistance"]
    raw_last_feast = float(char_state.get("last_feast_raw_hangover", 0.0))
    stretch_mult = 1.0 + (cur_stretch / max(0.5, base_cap)) * 0.24 + (heavy_res * 0.16)

    if capacity_mode in ("to_capacity", "over_capacity") and float(menu_item["kcal"]) <= 100:
        menu_item = next((m for m in CAFE_MENU if m["id"] == "capybara_tart"), CAFE_MENU[0])

    unit_kcal = float(menu_item["kcal"])
    unit_carbs = float(menu_item.get("carbs_g", 0.0))
    unit_fat = float(menu_item.get("fat_g", 0.0))
    unit_mass_kg = float(
        menu_item.get("serving_mass_kg")
        or (0.33 if unit_kcal <= 100 else (0.44 if menu_item.get("is_drink") else 0.24))
    )

    pour_mass_jitter = max(0.89, min(1.14, local_rng.gauss(1.0, 0.055)))
    glaze_kcal_jitter = max(0.93, min(1.10, local_rng.gauss(1.01, 0.042)))
    leo_kcal_mult = local_rng.uniform(1.34, 1.48) if extra_airheaded_portion else 1.0
    leo_mass_mult = local_rng.uniform(1.20, 1.32) if extra_airheaded_portion else 1.0

    eff_single_mass = max(0.10, unit_mass_kg * leo_mass_mult * pour_mass_jitter)
    eff_single_kcal = unit_kcal * leo_kcal_mult * pour_mass_jitter * glaze_kcal_jitter
    eff_single_carbs = unit_carbs * leo_kcal_mult * pour_mass_jitter
    eff_single_fat = unit_fat * leo_kcal_mult * pour_mass_jitter

    # Organic per-meal jitter on her physical push ceiling so she never taps out at a robotic decimal
    live_max_push_kg = round(max_push_base * local_rng.uniform(0.96, 1.04), 2)
    remaining_push_room_kg = max(0.0, live_max_push_kg - stomach_before_kg)

    limit_outcome = "normal"
    servings_offered = max(1.0, float(quantity))
    servings_left_behind = 0.0
    heavy_shrugged_off = bool(heavy_res >= 0.65 and raw_last_feast >= 0.45 and hangover_before < 0.20)

    # Zero-surplus herbal tea can gently soothe a full tummy unless literally at 100% push ceiling
    if unit_kcal <= 100:
        bolus_kg = round(min(max(0.08, remaining_push_room_kg), unit_mass_kg * pour_mass_jitter), 2)
        servings_eaten = round(bolus_kg / max(0.10, unit_mass_kg), 2)
        kcal = round(unit_kcal * servings_eaten)
        carbs = unit_carbs * servings_eaten
        fat_g = 0.0
        if hangover_before > 0.0:
            char_state["satiety_hangover"] = round(max(0.0, hangover_before - 0.06), 3)

    elif remaining_push_room_kg <= 0.12 or stomach_before_kg >= (stomach_cap_before * 1.32):
        # Case 1: Already physically stuffed right up to her pushable meal ceiling!
        limit_outcome = "at_physical_limit"
        servings_eaten = 0.0
        bolus_kg = 0.0
        kcal = 0
        carbs = 0.0
        fat_g = 0.0
        servings_left_behind = round(servings_offered, 1)

    elif hangover_before >= 0.52:
        # Case 2: Strong Post-Feast Satiety Hangover (like waking up the morning after Thanksgiving dinner!)
        # Not hungry at all — cannot push past capacity; takes only a tiny polite taste/nibble and waves the rest off.
        limit_outcome = "post_feast_unhungry"
        nibble_servings = round(local_rng.uniform(0.10, 0.24), 2)
        max_nibble_bolus = min(remaining_push_room_kg, round(stomach_cap_before * 0.18, 2))
        bolus_kg = round(min(max_nibble_bolus, nibble_servings * eff_single_mass), 2)
        servings_eaten = round(bolus_kg / eff_single_mass, 2) if bolus_kg > 0.01 else 0.0
        kcal = round(servings_eaten * eff_single_kcal)
        carbs = servings_eaten * eff_single_carbs
        fat_g = servings_eaten * eff_single_fat
        servings_left_behind = round(max(0.0, servings_offered - servings_eaten), 1)

    elif hangover_before >= 0.14:
        # Case 3: Lingering Post-Feast Fullness — eats SIGNIFICANTLY LESS and refuses to push past comfortable limit!
        limit_outcome = "post_feast_reduced"
        app_mult = limits["appetite_mult"]  # ~0.30 to 0.82
        hangover_ceiling_kg = max(stomach_before_kg + 0.12, stomach_cap_before * (1.0 - 0.28 * hangover_before))
        avail_hang_room = min(remaining_push_room_kg, max(0.08, hangover_ceiling_kg - stomach_before_kg))

        if capacity_mode in ("to_capacity", "over_capacity"):
            desired_bolus = avail_hang_room * local_rng.uniform(0.88, 1.0)
            servings_offered = round(max(2.0, (stomach_cap_before * 1.25) / eff_single_mass), 1)
        elif explicit_quantity or quantity > 1.05:
            req_qty = max(0.5, float(quantity))
            servings_offered = req_qty
            desired_bolus = min(avail_hang_room, req_qty * app_mult * eff_single_mass)
        else:
            girl_rate = spec["consumption_rate"] * stretch_mult * app_mult
            servings_offered = round(spec["consumption_rate"] * stretch_mult, 1)
            desired_bolus = min(avail_hang_room, girl_rate * eff_single_mass)

        bolus_kg = round(max(0.06, min(avail_hang_room, desired_bolus)), 2)
        servings_eaten = round(bolus_kg / eff_single_mass, 2)
        kcal = round(servings_eaten * eff_single_kcal)
        carbs = servings_eaten * eff_single_carbs
        fat_g = servings_eaten * eff_single_fat
        servings_left_behind = round(max(0.0, servings_offered - servings_eaten), 1)

    else:
        # Case 4: At 100% Appetite Readiness — by default, girls ALWAYS eat all the way to their max push limit!
        if limits.get("is_at_full_appetite", True) and not explicit_quantity and capacity_mode != "to_capacity":
            bolus_kg = round(max(0.08, remaining_push_room_kg), 2)
            servings_eaten = round(bolus_kg / eff_single_mass, 2)
            servings_offered = servings_eaten
            kcal = round(servings_eaten * eff_single_kcal)
            carbs = servings_eaten * eff_single_carbs
            fat_g = servings_eaten * eff_single_fat
            limit_outcome = "hit_push_ceiling"
        elif capacity_mode in ("to_capacity", "over_capacity"):
            sweet_push = max(0.0, (float(spec["sweet_tooth"]) - 0.76) * 0.22)
            if capacity_mode == "over_capacity":
                desired_stomach_kg = live_max_push_kg
            else:
                desired_stomach_kg = min(live_max_push_kg, stomach_cap_before * (local_rng.uniform(1.04, 1.22) + sweet_push * 0.7))

            needed_bolus_kg = max(min(remaining_push_room_kg, eff_single_mass * 0.85), desired_stomach_kg - stomach_before_kg)
            bolus_kg = round(min(remaining_push_room_kg, max(0.08, needed_bolus_kg)), 2)
            servings_eaten = round(bolus_kg / eff_single_mass, 2)
            servings_offered = servings_eaten
            kcal = round(servings_eaten * eff_single_kcal)
            carbs = servings_eaten * eff_single_carbs
            fat_g = servings_eaten * eff_single_fat
            if (stomach_before_kg + bolus_kg) >= (live_max_push_kg - 0.06):
                limit_outcome = "hit_push_ceiling"
            elif (stomach_before_kg + bolus_kg) > (stomach_cap_before * 1.03):
                limit_outcome = "pushed_past_limit"

        elif explicit_quantity or quantity > 1.05:
            req_qty = max(0.5, float(quantity))
            servings_offered = req_qty
            nibble_bias = 0.96 + min(0.09, max(-0.03, (spec["consumption_rate"] - 1.0) * 0.16))
            desired_servings = req_qty * local_rng.uniform(0.96, 1.05) * nibble_bias
            desired_bolus = desired_servings * eff_single_mass

            if desired_bolus > remaining_push_room_kg:
                bolus_kg = round(remaining_push_room_kg, 2)
                servings_eaten = round(bolus_kg / eff_single_mass, 2)
                servings_left_behind = round(max(0.0, req_qty - servings_eaten), 1)
                limit_outcome = "hit_push_ceiling"
            else:
                bolus_kg = round(max(0.08, desired_bolus), 2)
                servings_eaten = round(bolus_kg / eff_single_mass, 2)
                if (stomach_before_kg + bolus_kg) > (stomach_cap_before * 1.03):
                    limit_outcome = "pushed_past_limit"

            kcal = round(servings_eaten * eff_single_kcal)
            carbs = servings_eaten * eff_single_carbs
            fat_g = servings_eaten * eff_single_fat

        else:
            bolus_kg = round(max(0.08, remaining_push_room_kg), 2)
            servings_eaten = round(bolus_kg / eff_single_mass, 2)
            servings_offered = servings_eaten
            kcal = round(servings_eaten * eff_single_kcal)
            carbs = servings_eaten * eff_single_carbs
            fat_g = servings_eaten * eff_single_fat
            limit_outcome = "hit_push_ceiling"

        if heavy_shrugged_off and limit_outcome == "normal":
            limit_outcome = "heavy_shrugged_off"

    new_stomach_kg = round(min(live_max_push_kg, stomach_before_kg + bolus_kg), 3)
    actual_bolus_added = round(max(0.0, new_stomach_kg - stomach_before_kg), 2)
    char_state["stomach_food_kg"] = new_stomach_kg
    char_state["stomach_fat_g"] = round(min(480.0, float(char_state.get("stomach_fat_g", 0.0)) + fat_g), 1)
    char_state["current_meal_kcal"] = round(float(char_state.get("current_meal_kcal", 0.0)) + kcal, 1)
    char_state["last_cafe_kcal"] = round(float(char_state.get("last_cafe_kcal", 0.0)) + kcal)
    if actual_bolus_added >= 0.05 or unit_kcal <= 100:
        char_state["cafe_visits"] += 1

    water_added_kg = 0.0
    if kcal > 60:
        raw_water = (carbs / 345.0) * local_rng.uniform(0.92, 1.09)
        prev_water = float(char_state.get("glycogen_water_kg", 0.0))
        new_water = round(min(1.85, prev_water + min(0.95, raw_water)), 3)
        water_added_kg = round(max(0.0, new_water - prev_water), 2)
        char_state["glycogen_water_kg"] = new_water

    queued_surplus = 0.0
    est_tissue_converted_kg = 0.0
    stretch_added_kg = 0.0
    hangover_added = 0.0
    fill_pct_after = round((new_stomach_kg / max(0.5, stomach_cap_before)) * 100.0, 0)

    if kcal > 60:
        pastry_units = max(1, int(round(servings_eaten))) if servings_eaten >= 0.45 else 0
        char_state["pastries_eaten"] += pastry_units
        if pastry_units >= 1:
            craving_bump = float(menu_item.get("craving_boost", 0.04)) * min(2.2, 0.75 + 0.22 * pastry_units)
            char_state["cafe_habit"] = min(0.97, char_state["cafe_habit"] + craving_bump)

        # 1. Bounded Capacity Training: eating full meals (>=78% cap) or pushing past 100% trains stretch up to trainable_cap!
        s_rate = float(spec.get("gastric_stretch_rate", 0.016))
        headroom_frac = max(0.0, 1.0 - (cur_stretch / max(0.1, trainable_cap)))
        if fill_pct_after >= 78.0 and headroom_frac > 0.0:
            vol_ratio = actual_bolus_added / max(0.5, base_cap)
            push_train_mult = 1.0 + min(1.45, max(0.0, (fill_pct_after - 95.0) / 36.0))
            stretch_gain = s_rate * max(0.28, vol_ratio * 0.80) * push_train_mult * headroom_frac
            new_stretch = round(min(trainable_cap, cur_stretch + stretch_gain), 3)
            stretch_added_kg = round(max(0.0, new_stretch - cur_stretch), 3)
            char_state["gastric_stretch_kg"] = new_stretch

        # 2. Post-Feast Satiety Hangover: pushing past her comfortable limit (>102%) triggers next-slot/morning appetite drop
        #    (almost completely blunted at a fairly heavy permanent weight!)
        if new_stomach_kg > (stomach_cap_before * 1.02):
            overpush_frac = (new_stomach_kg - stomach_cap_before) / max(0.4, stomach_cap_before)
            raw_hang = min(0.95, 0.36 + (overpush_frac * 1.08))
            char_state["last_feast_raw_hangover"] = round(max(raw_last_feast, raw_hang), 3)
            damped_hang = round(raw_hang * (1.0 - heavy_res), 3)
            if damped_hang >= 0.08 and damped_hang > float(char_state.get("satiety_hangover", 0.0)):
                hangover_added = round(damped_hang - float(char_state.get("satiety_hangover", 0.0)), 3)
                char_state["satiety_hangover"] = damped_hang
                char_state["hangover_is_post_sleep"] = False

        # 3. Capped dinner displacement & Forbes/Hall surplus conversion
        eff_disp = max(0.08, spec["satiety_displacement"] * (1.0 - (cur_stretch / max(0.5, base_cap)) * 0.25))
        already_disp = float(char_state.get("daily_displaced_kcal", 0.0))
        rem_disp_room = max(0.0, MAX_DAILY_DISPLACED_DINNER_KCAL - already_disp)
        displaced_now = min(rem_disp_room, kcal * eff_disp)
        char_state["daily_displaced_kcal"] = round(already_disp + displaced_now, 1)

        non_displaced_kcal = max(0.0, kcal - displaced_now)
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

    if limit_outcome == "at_physical_limit":
        label = f"Refused {menu_item['name']} [already stuffed at {live_max_push_kg:.2f} kg push limit!]"
    elif limit_outcome == "post_feast_unhungry":
        label = f"Tiny polite nibble (~{servings_eaten:.2f}×) of {menu_item['name']} [post-feast hangover — not hungry!]"
    elif limit_outcome == "post_feast_reduced":
        label = f"~{servings_eaten:.1f}× {menu_item['name']} [ate much less — lingering post-feast fullness]"
    elif limit_outcome == "hit_push_ceiling":
        left_note = f", left ~{servings_left_behind:.1f}× behind" if servings_left_behind >= 0.4 else ""
        label = f"~{servings_eaten:.1f}× {menu_item['name']} [pushed to {int(fill_pct_after)}% max meal limit{left_note}!]"
    elif capacity_mode in ("to_capacity", "over_capacity") or limit_outcome == "pushed_past_limit":
        qty_prefix = f"~{servings_eaten:.1f}× "
        cap_tag = " [pushed past comfortable limit!]" if fill_pct_after >= 104.0 else " [to comfortable limit]"
        bonus_tag = " (+ Leo's Extra Cream)" if extra_airheaded_portion else ""
        label = f"{qty_prefix}{menu_item['name']}{bonus_tag}{cap_tag}"
    elif explicit_quantity or quantity > 1.05:
        disp_q = f"{int(round(servings_eaten))}" if abs(servings_eaten - round(servings_eaten)) < 0.14 else f"~{servings_eaten:.1f}"
        bonus_tag = " (+ Leo's Extra Cream)" if extra_airheaded_portion else ""
        label = f"{disp_q}× {menu_item['name']}{bonus_tag}"
    else:
        bonus_tag = " (+ Leo's Extra Cream)" if extra_airheaded_portion else ""
        label = f"{menu_item['name']}{bonus_tag}"

    if actual_bolus_added >= 0.03:
        char_state["last_order_names"].append(label)

    after_limits = get_consumption_limits(char_state)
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
        "servings_offered": round(servings_offered, 2),
        "servings_left_behind": servings_left_behind,
        "requested_quantity": quantity,
        "capacity_mode": capacity_mode,
        "limit_outcome": limit_outcome,
        "heavy_shrugged_off": heavy_shrugged_off,
        "stomach_before_kg": round(stomach_before_kg, 2),
        "stomach_after_kg": round(new_stomach_kg, 2),
        "stomach_capacity_kg": round(stomach_cap_before, 2),
        "max_push_capacity_kg": round(live_max_push_kg, 2),
        "stomach_fill_pct": int(fill_pct_after),
        "gastric_stretch_added_kg": stretch_added_kg,
        "stretch_trained_pct": after_limits["stretch_trained_pct"],
        "satiety_hangover_before": round(hangover_before, 2),
        "satiety_hangover_after": after_limits["satiety_hangover"],
        "satiety_hangover_added": hangover_added,
        "heavy_resistance_pct": after_limits["heavy_resistance_pct"],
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
    on a character while enforcing her live pushable meal ceiling and post-feast satiety hangover.
    """
    local_rng = rng or random.SystemRandom()
    before_limits = get_consumption_limits(char_state)
    stomach_start = round(float(char_state.get("stomach_food_kg", 0.0)), 2)
    cap_before = before_limits["comfortable_cap_kg"]
    hang_before = before_limits["satiety_hangover"]

    total_kcal = 0
    total_bolus_kg = 0.0
    total_water_kg = 0.0
    total_surplus_kcal = 0
    total_est_tissue_kg = 0.0
    total_servings = 0.0
    total_offered = 0.0
    total_left_behind = 0.0
    total_stretch_added = 0.0
    labels: List[str] = []
    outcomes: List[str] = []
    max_push_seen = before_limits["max_push_cap_kg"]
    any_heavy_shrug = False

    for idx, ord_entry in enumerate(orders):
        is_last = idx == (len(orders) - 1)
        step_cap_mode = (capacity_mode if (len(orders) == 1 or is_last) else "none")
        res = apply_cafe_treat(
            char_state=char_state,
            menu_item=ord_entry["item"],
            extra_airheaded_portion=extra_airheaded_portion,
            quantity=ord_entry.get("quantity", 1.0),
            capacity_mode=step_cap_mode,
            explicit_quantity=bool(ord_entry.get("explicit_quantity", len(orders) > 1)),
            rng=local_rng,
        )
        total_kcal += res["kcal_added"]
        total_bolus_kg += res["bolus_kg_added"]
        total_water_kg += res["water_kg_added"]
        total_surplus_kcal += res["queued_surplus_kcal"]
        total_est_tissue_kg += res["est_tissue_kg_converted"]
        total_servings += res["servings_eaten"]
        total_offered += res["servings_offered"]
        total_left_behind += res["servings_left_behind"]
        total_stretch_added += res["gastric_stretch_added_kg"]
        max_push_seen = max(max_push_seen, res["max_push_capacity_kg"])
        any_heavy_shrug = any_heavy_shrug or res["heavy_shrugged_off"]
        labels.append(res["item_label"])
        outcomes.append(res["limit_outcome"])
        if res["limit_outcome"] in ("at_physical_limit", "hit_push_ceiling", "post_feast_unhungry"):
            for skipped in orders[idx + 1 :]:
                rem_q = float(skipped.get("quantity", 1.0))
                total_offered += rem_q
                total_left_behind += rem_q
            break

    stomach_end = round(float(char_state.get("stomach_food_kg", 0.0)), 2)
    fill_pct_end = int(round((stomach_end / max(0.5, cap_before)) * 100.0))
    after_limits = get_consumption_limits(char_state)

    priority = [
        "post_feast_unhungry",
        "at_physical_limit",
        "hit_push_ceiling",
        "post_feast_reduced",
        "pushed_past_limit",
        "heavy_shrugged_off",
        "normal",
    ]
    primary_outcome = next((p for p in priority if p in outcomes), "normal")
    if total_bolus_kg > 0.08 and primary_outcome == "at_physical_limit":
        primary_outcome = "hit_push_ceiling"

    return {
        "kcal_added": total_kcal,
        "bolus_kg_added": round(total_bolus_kg, 2),
        "water_kg_added": round(total_water_kg, 2),
        "total_bloat_kg_added": round(total_bolus_kg + total_water_kg, 2),
        "queued_surplus_kcal": total_surplus_kcal,
        "gross_kcal_kg_equiv": round(total_kcal / 7700.0, 3),
        "est_tissue_kg_converted": round(total_est_tissue_kg, 3),
        "servings_eaten": round(total_servings, 2),
        "servings_offered": round(total_offered, 2),
        "servings_left_behind": round(total_left_behind, 1),
        "capacity_mode": capacity_mode,
        "limit_outcome": primary_outcome,
        "heavy_shrugged_off": any_heavy_shrug,
        "stomach_before_kg": stomach_start,
        "stomach_after_kg": stomach_end,
        "stomach_capacity_kg": round(cap_before, 2),
        "max_push_capacity_kg": round(max_push_seen, 2),
        "stomach_fill_pct": fill_pct_end,
        "gastric_stretch_added_kg": round(total_stretch_added, 3),
        "stretch_trained_pct": after_limits["stretch_trained_pct"],
        "satiety_hangover_before": round(hang_before, 2),
        "satiety_hangover_after": after_limits["satiety_hangover"],
        "heavy_resistance_pct": after_limits["heavy_resistance_pct"],
        "item_label": " + ".join(labels),
    }


def is_thanksgiving_feast_day(week: int, day: int) -> bool:
    """True during Canadian statutory/campus feast holidays (e.g., Oct Canadian Thanksgiving, Boxing Day, Winterlude, Cabane à Sucre)."""
    hol = get_active_canadian_holiday(week, day)
    if hol and hol.get("is_feast_holiday"):
        return True
    return week == THANKSGIVING_WEEK and day in (5, 6, 7)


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
      2. Converts full-day net caloric surplus into permanent fat_gain_kg & lean_gain_kg.
      3. Carries Post-Feast Satiety Hangover into the next morning after pushed-past-limit meals or Thanksgiving feasts
         (making trim/mid-weight heroines unhungry the next morning, while heavy-weight resistance almost eliminates it!).
    """
    daily_notes: List[str] = []
    weather = get_daily_canadian_weather(week, day)
    active_hol = weather.get("active_holiday")
    season_key = weather["season_key"]
    menu_by_id = {m["id"]: m for m in CAFE_MENU}
    seasonal_items = [
        m for m in CAFE_MENU
        if m["kcal"] > 400 and season_key in m.get("featured_seasons", [season_key])
    ] or [m for m in CAFE_MENU if m["kcal"] > 400]
    if active_hol and active_hol.get("featured_foods"):
        hol_items = [menu_by_id[fid] for fid in active_hol["featured_foods"] if fid in menu_by_id and menu_by_id[fid]["kcal"] > 400]
        rich_items = (hol_items * 2 + seasonal_items) if hol_items else seasonal_items
    else:
        rich_items = seasonal_items
    regime = TIMESKIP_REGIMES.get(regime_key, TIMESKIP_REGIMES["normal_shifts"])
    focus_set = set(focus_girls or [])

    tg_day_index = force_thanksgiving_day
    hol_feast_scale = float(active_hol.get("feast_scale", 1.0)) if active_hol else 1.0
    if tg_day_index is None and is_thanksgiving_feast_day(week, day):
        if active_hol and (week, day) in active_hol.get("weeks_days", []):
            tg_day_index = active_hol["weeks_days"].index((week, day)) + 1
        else:
            tg_day_index = 1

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

        pal = spec["activity_pal"] + regime["pal_offset"] + weather["pal_mod"]
        if week in (4, 12, 24):
            pal -= 0.06
        if cid == "delphine" and cstate["bet_determination"] > 70:
            pal -= 0.04
        if tg_day_index is not None:
            pal -= 0.10

        visited_cafe_today = cid in interacted_today_at_cafe
        cafe_kcal_today = cstate["last_cafe_kcal"]

        limits = get_consumption_limits(cstate)
        base_cap = limits["base_cap_kg"]
        trainable_cap = limits["trainable_stretch_cap_kg"]
        cur_stretch = float(cstate.get("gastric_stretch_kg", 0.0))
        heavy_res = limits["heavy_resistance"]
        morning_hangover = float(cstate.get("satiety_hangover", 0.0))
        day_appetite_mult = max(0.32, 1.0 - morning_hangover * 0.72)
        stretch_mult = 1.0 + (cur_stretch / max(0.5, base_cap)) * 0.24 + (heavy_res * 0.16)
        s_rate = float(spec.get("gastric_stretch_rate", 0.016))

        if not visited_cafe_today:
            focus_boost = 0.28 if cid in focus_set else 0.0
            hang_visit_factor = max(0.28, 1.0 - morning_hangover * 0.75)
            visit_prob = min(
                0.97,
                ((cstate["cafe_habit"] * 0.68 * regime["visit_mult"]) + focus_boost + weather["craving_mod"]) * hang_visit_factor,
            )
            if rng.random() < visit_prob:
                visited_cafe_today = True
                chosen = [rng.choice(rich_items)]
                second_item_prob = (
                    spec["sweet_tooth"] * 0.48 * spec["consumption_rate"] * stretch_mult * regime["portion_mult"] * day_appetite_mult
                )
                if morning_hangover < 0.35 and rng.random() < min(0.90, second_item_prob):
                    chosen.append(rng.choice(rich_items))

                max_day_cafe_kcal = round(limits["max_push_cap_kg"] * 3300.0)
                girl_rate = spec["consumption_rate"] * stretch_mult * regime["portion_mult"] * day_appetite_mult
                for item in chosen:
                    item_kcal = min(max(0, max_day_cafe_kcal - cafe_kcal_today), round(item["kcal"] * girl_rate))
                    cafe_kcal_today += item_kcal
                    if item_kcal > 100:
                        cstate["pastries_eaten"] += 1
                        headroom = max(0.0, 1.0 - (cur_stretch / max(0.1, trainable_cap)))
                        cur_stretch = min(trainable_cap, cur_stretch + s_rate * 0.35 * headroom)
                    cstate["last_order_names"].append(item["name"])
                cstate["cafe_visits"] += 1
                if cafe_kcal_today > 500:
                    cstate["cafe_habit"] = min(0.95, cstate["cafe_habit"] + 0.012)

        if tg_day_index is not None:
            headroom = max(0.0, 1.0 - (cur_stretch / max(0.1, trainable_cap)))
            cur_stretch = min(trainable_cap, cur_stretch + s_rate * 0.95 * headroom)
        elif not visited_cafe_today or cafe_kcal_today < 150:
            cur_stretch = max(0.0, cur_stretch * 0.98)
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

        # Skipping/eating light breakfast the morning after a pushed-past-limit feast (almost vanishes at heavy weight!)
        hangover_breakfast_skip_kcal = round(min(580.0, morning_hangover * 680.0))

        if tg_day_index is not None:
            day_curve = {1: 1.00, 2: 0.88, 3: 0.84, 4: 0.80}.get(tg_day_index, 0.85)
            tg_hang_damp = max(0.74, 1.0 - morning_hangover * 0.28)
            tg_feast_kcal = round(
                spec["thanksgiving_feast_kcal"] * hol_feast_scale * stretch_mult * thanksgiving_kcal_scale * day_curve * tg_hang_damp * rng.uniform(0.95, 1.06)
            )
            total_intake = tg_feast_kcal + (cafe_kcal_today * 0.55)
            cstate["thanksgiving_feasts"] += 1
            cstate["thanksgiving_kcal_total"] += round(total_intake)
        else:
            eff_disp = max(0.08, spec["satiety_displacement"] * (1.0 - (cur_stretch / max(0.5, base_cap)) * 0.25))
            habitual_meals_kcal = max(900.0, orig_tdee + spec["non_cafe_balance_kcal"] + rng.uniform(-80.0, 90.0) - hangover_breakfast_skip_kcal)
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
        if (
            cid == "delphine"
            and cstate["tissue_gain_kg"] >= DELPHINE_LATE_S4_HABIT_START_KG
            and cstate.get("late_s4_habit_start_abs_day") is None
        ):
            cstate["late_s4_habit_start_abs_day"] = max(1, (int(week) - 1) * DAYS_PER_WEEK + int(day))

        # Compute end-of-day -> next-morning Post-Feast Satiety Hangover carryover (damped by new heavy-weight resistance!)
        new_heavy_res = get_heavy_weight_satiety_resistance(cstate)
        feast_threshold_kcal = limits["comfortable_cap_kg"] * 2850.0
        raw_eod_hang = 0.0
        if tg_day_index is not None:
            raw_eod_hang = 0.92 if tg_day_index == 1 else 0.82
        elif cafe_kcal_today > feast_threshold_kcal:
            over_ratio = (cafe_kcal_today - feast_threshold_kcal) / max(1000.0, feast_threshold_kcal)
            raw_eod_hang = min(0.92, 0.42 + over_ratio * 0.85)

        peak_eod_hang = max(morning_hangover * 0.35, float(cstate.get("satiety_hangover", 0.0)), raw_eod_hang * (1.0 - new_heavy_res))
        if raw_eod_hang >= 0.45:
            cstate["last_feast_raw_hangover"] = round(raw_eod_hang, 3)
        next_morning_hang = round(peak_eod_hang * max(0.18, 0.76 - 0.40 * new_heavy_res), 3)
        if next_morning_hang < 0.08:
            cstate["satiety_hangover"] = 0.0
            cstate["hangover_is_post_sleep"] = False
            if raw_eod_hang < 0.45:
                cstate["last_feast_raw_hangover"] = 0.0
        else:
            cstate["satiety_hangover"] = next_morning_hang
            cstate["hangover_is_post_sleep"] = True

        _, eff_water_hr = get_effective_hourly_digestion_rates(cstate)
        overnight_hrs = INTRADAY_SLOT_HOURS.get(max(INTRADAY_SLOT_HOURS.keys()), 11.5)
        overnight_water_ret = (1.0 - eff_water_hr) ** overnight_hrs

        cstate["stomach_food_kg"] = 0.0
        cstate["stomach_fat_g"] = 0.0
        cstate["current_meal_kcal"] = 0.0
        cstate["unabsorbed_surplus_kcal"] = 0.0
        cstate["converted_intraday_kcal"] = 0.0
        cstate["daily_displaced_kcal"] = 0.0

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
        broken_today = dict(cstate.get("broken_outfits_today", {}))

        # During simulated off-screen / time-skip days, check if today's worn outfit burst past its seam limit (>=10.2 kg tension)
        if not broken_today:
            day_cycle = [
                "campus", "cafe", "campus_alt", "cafe_alt", "study_library", "cafe_weekend", "rainy_day",
            ] + [f"daily_{i}" for i in range(1, 19) if f"daily_{i}" in spec["wardrobe"]]
            worn_key = day_cycle[(week * 3 + day + sum(ord(ch) for ch in cid)) % len(day_cycle)]
            if worn_key in spec["wardrobe"] and (true_gained - get_outfit_allowance_kg(cstate, worn_key)) >= 10.2:
                broken_today[worn_key] = {
                    "outfit_key": worn_key,
                    "outfit_label": worn_key.replace("_", " ").title(),
                    "headline": "Popped fastener & split seam from permanent curves",
                }
            if cid == "delphine":
                ac_cycle = [
                    "after_close_velvet_slip",
                    "after_close_lace_bustier",
                    "after_close_cropped_wrap",
                    "after_close_silk_halter",
                    "after_close_offshoulder_knit",
                    "after_close_satin_peignoir",
                    "after_close_emerald_corset_mini",
                    "after_close_chiffon_babydoll",
                    "after_close_gold_chain_bandeau",
                    "after_close_sheer_mesh_bodysuit",
                    "after_close_crimson_kimono_lounge",
                    "after_close_midnight_velvet_bustier_dress",
                    "after_close_rose_silk_cowl_mini",
                    "after_close_black_lace_corset_romper",
                    "after_close_wine_satin_wrap_bralette",
                    "after_close_champagne_mesh_cutout_dress",
                    "after_close_sapphire_chiffon_slip_set",
                    "after_close_pearl_halter_chain_mini",
                    "after_close_burgundy_velvet_corset_shorts",
                    "after_close_ivory_silk_camisole_slit",
                    "after_close_obsidian_sheer_cardigan_mini",
                ]
                ac_key = ac_cycle[(week * 5 + day) % len(ac_cycle)]
                if ac_key in spec["wardrobe"] and (true_gained - get_outfit_allowance_kg(cstate, ac_key)) >= 10.2:
                    broken_today[ac_key] = {
                        "outfit_key": ac_key,
                        "outfit_label": ac_key.replace("_", " ").title(),
                        "headline": "Split hideaway seam during private after-close ambush",
                    }

        for okey, binfo in broken_today.items():
            prev_rep = cstate["replaced_outfits"].get(okey, {})
            times_rep = int(prev_rep.get("times_replaced", 0)) + 1
            new_allow = round(max(true_gained - 1.0, float(prev_rep.get("allowance_kg", 0.0)) + 5.5), 2)
            cstate["replaced_outfits"][okey] = {
                "times_replaced": times_rep,
                "allowance_kg": new_allow,
                "last_replaced_week": week,
                "last_replaced_day": day,
                "retired_at_weight_kg": round(new_true_w, 1),
            }
            olabel = binfo.get("outfit_label", okey.replace("_", " ").title())
            cstate["destroyed_wardrobe_history"].append(
                {
                    "week": week,
                    "day": day,
                    "outfit_key": okey,
                    "outfit_label": olabel,
                    "times_replaced": times_rep,
                    "weight_kg": round(new_true_w, 1),
                    "gain_kg": round(true_gained, 2),
                    "reason": binfo.get("headline", "Popped fastener & split seam"),
                }
            )
            daily_notes.append(
                f"💥 Permanent Outfit Replacement ({spec['name']}): Her '{olabel}' stayed broken for the day after "
                f"popping/splitting at {new_true_w:.1f} kg (+{true_gained:.1f} kg) and was permanently retired & replaced "
                f"overnight with upsized replacement #{times_rep} (while her unbroken outfits keep their original tighter fit!)."
            )

        for ukey, uinfo in list(cstate.get("broken_underwear_today", {}).items()):
            prev_urep = cstate["replaced_underwear"].get(ukey, {})
            utimes = int(prev_urep.get("times_replaced", 0)) + 1
            uallow = round(max(true_gained - 0.8, float(prev_urep.get("allowance_kg", 0.0)) + 5.5), 2)
            cstate["replaced_underwear"][ukey] = {
                "times_replaced": utimes,
                "allowance_kg": uallow,
                "last_replaced_week": week,
                "last_replaced_day": day,
            }
            daily_notes.append(
                f"🎀 Underwear Replaced ({spec['name']}): Retired her snapped '{uinfo.get('underwear_label', ukey)}' "
                f"and permanently sized up to replacement set #{utimes}."
            )

        cstate["broken_outfits_today"] = {}
        cstate["broken_underwear_today"] = {}
        cstate["locked_broken_outfit_today"] = None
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
