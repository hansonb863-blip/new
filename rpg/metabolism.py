"""
Physiologically accurate two-compartment metabolism, Body Fat %, consumption rates,
Thanksgiving holiday feast calories, multi-week time skips, and strict separation
between TEMPORARY BLOAT (stomach food/liquid bolus + glycogen water) vs. ACTUAL PERMANENT WEIGHT GAIN.
"""

import re
import random
from typing import Dict, Any, List, Optional, Tuple
from rpg.data import (
    CHARACTERS,
    CAFE_MENU,
    DAYS_PER_WEEK,
    SEMESTER_WEEKS,
    THANKSGIVING_WEEK,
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
        "label": "🍵 Light Chamomile Infusions & Campus Walks (De-Bloat & Maintenance)",
        "portion_mult": 0.25,
        "visit_mult": 0.55,
        "pal_offset": 0.04,
        "desc": "Leo mostly brews herbal tea; temporary glycogen/water bloat sheds away, revealing true permanent weight!",
    },
}

STAGE_LABELS = {
    0: "Baseline Figure (No Permanent Gain)",
    1: "Subtle Permanent Softness (+1.8–4.5 kg True Tissue)",
    2: "Plush Permanent Curves (+4.5–8 kg True Tissue)",
    3: "Rounded Silhouette & Straining Seams (+8–12.5 kg True Tissue)",
    4: "Lush, Heavy Curves & Seam Crisis (+12.5–18 kg True Tissue)",
    5: "Softly Plump & Luxuriantly Curvy (+18+ kg True Tissue)",
}

BLOAT_LABELS = {
    0: "Unbloated (Empty / Settled Stomach)",
    1: "Mild Post-Treat Stomach Fullness",
    2: "Visibly Bloated & Full-Bellied Midsection",
    3: "Stuffed & Tautly Distended Pastry/Feast Bloat",
}


def compute_bmr(
    true_weight_kg: float,
    lean_mass_kg: float,
    fat_gain_kg: float,
    height_cm: float,
    age: int,
    metabolic_rate_factor: float = 1.0,
) -> float:
    """
    Hybrid Mifflin-St Jeor & Katch-McArdle female BMR scaled by personal metabolic efficiency.
    Depends ONLY on true metabolically active tissue mass (never temporary stomach food or water bloat).
    """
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
    """
    Forbes / Hall NIH two-compartment energy partitioning:
    Splits net energy balance (after TEF & NEAT) into permanent (delta_fat_kg, delta_lean_kg)
    such that 9400 * delta_fat_kg + 1800 * delta_lean_kg == net_kcal.
    """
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
    """Maps ACTUAL permanent tissue gain (kg) into 6 physique stages (0..5), unskewed by temporary bloat."""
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


def get_bloat_level(total_bloat_kg: float, bloat_waist_cm: float) -> int:
    """Maps temporary stomach + glycogen/water bloat into 4 acute distension tiers (0..3)."""
    score = (total_bloat_kg * 1.15) + (bloat_waist_cm * 0.35)
    if score < 0.65:
        return 0
    elif score < 1.45:
        return 1
    elif score < 2.55:
        return 2
    else:
        return 3


def _classify_fit_tension(effective_unack_kg: float) -> str:
    """Maps unacknowledged curve/bloat tension into human-readable clothing fit labels."""
    if effective_unack_kg < 1.5:
        return "Tailored & Comfortable"
    elif effective_unack_kg < 3.8:
        return "Subtly Snug at Waist & Seams"
    elif effective_unack_kg < 6.8:
        return "Taut Seams & Pulling Buttons"
    elif effective_unack_kg < 10.5:
        return "Straining Fabric & Pinching Hems"
    else:
        return "Critical Seam Tension (Buttons Holding for Dear Life)"


def estimate_item_physical_mass_kg(menu_item: Dict[str, Any], total_mult: float) -> float:
    """
    Estimates actual physical food + beverage bolus weight (kg) entering the stomach right now.
    Beverages (mochas, breves, tea) carry ~340-420g of liquid mass; dense pastries carry ~200-280g.
    """
    item_id = menu_item["id"]
    if item_id == "herbal_tea":
        base_mass_kg = 0.28  # Warm cup of zero-calorie tea sits lightly and clears quickly
    elif "mocha" in item_id or "breve" in item_id:
        base_mass_kg = 0.42  # 14-16 oz steamed whole milk / half-and-half + whipped cream
    elif "pie" in item_id or "puff" in item_id:
        base_mass_kg = 0.29  # Dense custard / pecan pie filling
    else:
        base_mass_kg = 0.24  # Laminated brioche / mascarpone tart
    return round(base_mass_kg * total_mult, 3)


def init_character_state(char_id: str) -> Dict[str, Any]:
    """Creates initial metabolic, Body Fat %, bloat-vs-gain, and RPG state for one female character."""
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
        "fat_gain_kg": 0.0,            # Permanent adipose fat delta (kg)
        "lean_gain_kg": 0.0,           # Permanent supporting lean tissue delta (kg)
        "tissue_gain_kg": 0.0,         # Permanent true weight gain = fat_gain_kg + lean_gain_kg
        "glycogen_water_kg": 0.0,      # Temporary carb-glycogen & water bloat (0.0 - 1.5 kg; sheds on low-carb/tea days)
        "stomach_food_kg": 0.0,        # Temporary physical food/drink weight currently sitting in stomach (clears overnight)
        "current_meal_kcal": 0.0,      # Immediate undigested calories in stomach during current scene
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
        "weight_history": [round(base_w, 2)],       # Total morning scale weight (true tissue + morning water retention)
        "true_weight_history": [round(base_w, 2)],  # Strictly permanent tissue weight (no water/stomach bloat)
        "bf_history": [round(base_bf_pct, 2)],
    }


def _upgrade_legacy_char_state(char_state: Dict[str, Any]) -> None:
    """Seamlessly upgrades older save files to include stomach_food_kg and true_weight_history."""
    cid = char_state["id"]
    spec = CHARACTERS[cid]
    if "fat_gain_kg" not in char_state:
        tg = float(char_state.get("tissue_gain_kg", 0.0))
        fat_share = 0.72 if cid == "ione" else 0.82
        char_state["fat_gain_kg"] = tg * fat_share
        char_state["lean_gain_kg"] = tg * (1.0 - fat_share)
    char_state.setdefault("stomach_food_kg", round(char_state.get("current_meal_kcal", 0.0) / 1900.0, 3))
    char_state.setdefault("thanksgiving_feasts", 0)
    char_state.setdefault("thanksgiving_kcal_total", 0)

    base_w = spec["base_weight_kg"]
    wh = char_state.get("weight_history", [base_w])
    if "true_weight_history" not in char_state:
        # Approximate historical true weight by subtracting small water component from scale history
        char_state["true_weight_history"] = [
            round(base_w + max(0.0, (w - base_w) * 0.88), 2) if idx > 0 else round(base_w, 2)
            for idx, w in enumerate(wh)
        ]
    if "bf_history" not in char_state:
        base_fat = base_w * (spec["base_bf_pct"] / 100.0)
        char_state["bf_history"] = [
            round(((base_fat + max(0.0, (tw - base_w) * 0.80)) / max(40.0, tw)) * 100.0, 2)
            for tw in char_state["true_weight_history"]
        ]


def decay_intraday_bloat(char_state: Dict[str, Any], overnight: bool = False) -> None:
    """
    Digests physical stomach food/liquid volume across time slots:
    - Between Morning -> Afternoon -> Evening slots: ~60% of stomach bolus empties into digestion.
    - Overnight: 100% of stomach bolus empties by Morning (leaving ONLY true tissue gain + residual glycogen water).
    """
    _upgrade_legacy_char_state(char_state)
    if overnight:
        char_state["stomach_food_kg"] = 0.0
        char_state["current_meal_kcal"] = 0.0
    else:
        char_state["stomach_food_kg"] = round(char_state["stomach_food_kg"] * 0.40, 3)
        char_state["current_meal_kcal"] = round(char_state["current_meal_kcal"] * 0.35, 1)
        if char_state["stomach_food_kg"] < 0.04:
            char_state["stomach_food_kg"] = 0.0
            char_state["current_meal_kcal"] = 0.0


def get_character_metrics(char_state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Computes strictly separated metrics for:
      1. ACTUAL PERMANENT WEIGHT GAIN (fat_gain_kg + lean_gain_kg -> true_weight_kg, true_stage, body_fat_pct, resting measurements)
      2. TEMPORARY BLOAT (stomach_food_kg + glycogen_water_kg -> total_bloat_kg, bloat_waist_cm, bloat_level, live waistband fit)
    """
    _upgrade_legacy_char_state(char_state)
    cid = char_state["id"]
    spec = CHARACTERS[cid]

    base_w = spec["base_weight_kg"]
    base_bf_pct = spec["base_bf_pct"]
    base_fat_kg = base_w * (base_bf_pct / 100.0)
    base_lean_kg = base_w - base_fat_kg

    # 1. Permanent Tissue Compartments (Actual Weight)
    fat_kg = max(5.0, base_fat_kg + char_state["fat_gain_kg"])
    lean_true_kg = max(30.0, base_lean_kg + char_state["lean_gain_kg"])
    true_w = fat_kg + lean_true_kg
    true_gain_kg = true_w - base_w

    # True structural Body Fat % (based on actual tissue mass so drinking water doesn't falsely 'lower' BF%!)
    body_fat_pct = (fat_kg / true_w) * 100.0
    delta_bf_pct = body_fat_pct - base_bf_pct

    # 2. Temporary Bloat Compartments (Transient Stomach Fullness + Glycogen/Water Retention)
    stomach_bloat_kg = max(0.0, float(char_state.get("stomach_food_kg", 0.0)))
    water_bloat_kg = max(0.0, float(char_state.get("glycogen_water_kg", 0.0)))
    total_bloat_kg = stomach_bloat_kg + water_bloat_kg

    # Live Scale Weight (if she stepped on a scale right this second with food/water inside)
    scale_w = true_w + total_bloat_kg
    scale_delta_kg = scale_w - base_w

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

    # 3. Anthropometric Separation:
    # Permanent curves (bust, hips, thighs, resting waist) ONLY expand from permanent fat & lean tissue gain!
    permanent_curve_driver = max(0.0, (char_state["fat_gain_kg"] * 1.08) + (char_state["lean_gain_kg"] * 0.72))
    base_m = spec["measurements_base_cm"]
    rates = spec["gain_cm_per_kg"]

    bust_cm = base_m["bust"] + (permanent_curve_driver * rates["bust"])
    resting_waist_cm = base_m["waist"] + (permanent_curve_driver * rates["waist"])
    hips_cm = base_m["hips"] + (permanent_curve_driver * rates["hips"])
    thigh_cm = base_m["thigh"] + (permanent_curve_driver * rates["thigh"])

    # Temporary bloat distends ONLY the stomach / live waistline!
    bloat_waist_cm = (stomach_bloat_kg * 3.2) + (water_bloat_kg * 1.05) + (char_state["current_meal_kcal"] / 800.0)
    live_waist_cm = resting_waist_cm + bloat_waist_cm

    # 4. Separate Permanent Wardrobe Fit vs. Live Bloated Waistband Fit
    resting_unack_kg = max(0.0, true_gain_kg - char_state["wardrobe_allowance_kg"])
    live_unack_kg = resting_unack_kg + (bloat_waist_cm * 0.68)

    resting_fit_status = _classify_fit_tension(resting_unack_kg)
    live_fit_status = _classify_fit_tension(live_unack_kg)

    true_stage = get_weight_stage(max(0.0, true_gain_kg))
    bloat_level = get_bloat_level(total_bloat_kg, bloat_waist_cm)

    # 5. Clear 4-State Bloat vs. Actual Gain Diagnostic Classification
    has_real_gain = true_gain_kg >= 1.8
    has_active_bloat = bloat_level >= 1

    if not has_real_gain and not has_active_bloat:
        bvg_state = "baseline_clean"
        bvg_badge = "🌿 Baseline Figure (Unbloated & No Permanent Gain)"
    elif not has_real_gain and has_active_bloat:
        bvg_state = "bloat_only"
        bvg_badge = "🫧 Temporary Pastry/Drink Bloat Only (Trim Frame Underneath)"
    elif has_real_gain and not has_active_bloat:
        bvg_state = "actual_gain_unbloated"
        bvg_badge = "🍑 Actual Permanent Weight Gain (Even on an Empty Stomach)"
    else:
        bvg_state = "actual_gain_plus_bloat"
        bvg_badge = "🍑+🫧 Permanent Weight Gain + Active Pastry Bloat Stacked"

    eff_consumption = spec["consumption_rate"]
    if cid == "delphine" and char_state["affection"] > 45:
        eff_consumption += min(0.16, (char_state["affection"] - 45) * 0.003)

    return {
        "base_weight_kg": round(base_w, 1),
        # Permanent Actual Tissue Weight & Gain
        "true_weight_kg": round(true_w, 2),
        "true_weight_lbs": round(true_w * KG_TO_LBS, 1),
        "true_gain_kg": round(true_gain_kg, 2),
        "true_gain_lbs": round(true_gain_kg * KG_TO_LBS, 1),
        # Live Scale Weight (True Tissue + Temporary Bloat)
        "total_weight_kg": round(scale_w, 2),
        "total_weight_lbs": round(scale_w * KG_TO_LBS, 1),
        "gained_kg": round(true_gain_kg, 2),        # Primary 'gained_kg' now reports TRUE permanent gain!
        "gained_lbs": round(true_gain_kg * KG_TO_LBS, 1),
        "scale_delta_kg": round(scale_delta_kg, 2),
        "scale_delta_lbs": round(scale_delta_kg * KG_TO_LBS, 1),
        # Temporary Bloat Breakdown
        "stomach_bloat_kg": round(stomach_bloat_kg, 2),
        "glycogen_water_kg": round(water_bloat_kg, 2),
        "total_bloat_kg": round(total_bloat_kg, 2),
        "total_bloat_lbs": round(total_bloat_kg * KG_TO_LBS, 1),
        "bloat_waist_cm": round(bloat_waist_cm, 1),
        "bloat_level": bloat_level,
        "bloat_label": BLOAT_LABELS[bloat_level],
        "bloat_vs_gain_state": bvg_state,
        "bloat_vs_gain_badge": bvg_badge,
        # Body Composition & Metabolism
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
        # Resting vs. Bloated Measurements & Clothing Fit
        "bust_cm": round(bust_cm, 1),
        "resting_waist_cm": round(resting_waist_cm, 1),
        "waist_cm": round(live_waist_cm, 1),
        "hips_cm": round(hips_cm, 1),
        "thigh_cm": round(thigh_cm, 1),
        "unacknowledged_kg": round(live_unack_kg, 2),
        "resting_fit_status": resting_fit_status,
        "fit_status": live_fit_status,
        "stage": true_stage,
        "stage_label": STAGE_LABELS[true_stage],
    }


def apply_cafe_treat(
    char_state: Dict[str, Any],
    menu_item: Dict[str, Any],
    extra_airheaded_portion: bool = False,
) -> Dict[str, Any]:
    """
    Applies immediate café treat consumption:
    - Immediately adds physical stomach bolus weight (stomach_food_kg) & transient carb-water bloat (glycogen_water_kg),
      causing immediate TEMPORARY waist/belly fullness during the scene.
    - Actual permanent adipose/lean weight gain only synthesizes when daily caloric surplus exceeds TDEE!
    """
    _upgrade_legacy_char_state(char_state)
    spec = CHARACTERS[char_state["id"]]
    leo_mult = 1.42 if extra_airheaded_portion else 1.0
    girl_rate = spec["consumption_rate"] if menu_item["kcal"] > 100 else 1.0
    total_mult = leo_mult * girl_rate

    kcal = round(menu_item["kcal"] * total_mult)
    carbs = menu_item["carbs_g"] * total_mult
    bolus_kg = estimate_item_physical_mass_kg(menu_item, total_mult)

    char_state["current_meal_kcal"] += kcal
    char_state["stomach_food_kg"] = round(min(2.20, char_state["stomach_food_kg"] + bolus_kg), 3)
    char_state["last_cafe_kcal"] += kcal
    char_state["cafe_visits"] += 1
    if kcal > 100:
        char_state["pastries_eaten"] += 1
        char_state["cafe_habit"] = min(0.95, char_state["cafe_habit"] + menu_item["craving_boost"])

    label = menu_item["name"] + (" (+ Leo's Extra Cream & Bonus Scone)" if extra_airheaded_portion else "")
    char_state["last_order_names"].append(label)

    water_bump = min(0.36, carbs / 250.0)
    char_state["glycogen_water_kg"] = min(1.50, char_state["glycogen_water_kg"] + water_bump)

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
    Runs overnight digestion and daily two-compartment energy balance across all 8 female students:
    - Clears physical stomach bolus overnight (stomach_food_kg -> 0 by morning).
    - Converts net caloric surplus above TDEE into permanent Fat Mass + Lean Mass.
    - Sheds transient glycogen/water bloat on non-café / low-carb days, proving temporary bloat disappears while real fat stays!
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

        if not visited_cafe_today:
            focus_boost = 0.28 if cid in focus_set else 0.0
            visit_prob = min(0.96, (cstate["cafe_habit"] * 0.68 * regime["visit_mult"]) + focus_boost)
            if rng.random() < visit_prob:
                visited_cafe_today = True
                chosen = [rng.choice(rich_items)]
                second_item_prob = spec["sweet_tooth"] * 0.48 * spec["consumption_rate"] * regime["portion_mult"]
                if rng.random() < min(0.88, second_item_prob):
                    chosen.append(rng.choice(rich_items))

                girl_rate = spec["consumption_rate"] * regime["portion_mult"]
                for item in chosen:
                    item_kcal = round(item["kcal"] * girl_rate)
                    cafe_kcal_today += item_kcal
                    if item_kcal > 100:
                        cstate["pastries_eaten"] += 1
                    cstate["last_order_names"].append(item["name"])
                cstate["cafe_visits"] += 1
                carbs_sum = sum(i["carbs_g"] * girl_rate for i in chosen)
                cstate["glycogen_water_kg"] = min(1.50, cstate["glycogen_water_kg"] + (carbs_sum / 310.0))
                if cafe_kcal_today > 500:
                    cstate["cafe_habit"] = min(0.95, cstate["cafe_habit"] + 0.012)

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
                spec["thanksgiving_feast_kcal"] * thanksgiving_kcal_scale * day_curve * rng.uniform(0.95, 1.06)
            )
            total_intake = tg_feast_kcal + (cafe_kcal_today * 0.55)
            cstate["thanksgiving_feasts"] += 1
            cstate["thanksgiving_kcal_total"] += round(total_intake)
            cstate["glycogen_water_kg"] = min(1.50, cstate["glycogen_water_kg"] + 0.42)
        else:
            habitual_meals_kcal = orig_tdee + spec["non_cafe_balance_kcal"] + rng.uniform(-80.0, 90.0)
            meal_displacement = cafe_kcal_today * spec["satiety_displacement"]
            total_intake = habitual_meals_kcal - meal_displacement + cafe_kcal_today

        raw_balance = total_intake - tdee
        if raw_balance > 0:
            burn_fraction = 0.10 + spec["neat_adaptation_rate"]
            net_energy_kcal = raw_balance * max(0.70, 1.0 - burn_fraction)
        else:
            net_energy_kcal = raw_balance * 0.94

        d_fat, d_lean = partition_net_calories(
            net_kcal=net_energy_kcal,
            current_fat_kg=cur_fat_kg,
            is_athletic=(cid == "ione" and tg_day_index is None),
        )

        cstate["fat_gain_kg"] = max(-2.5, cstate["fat_gain_kg"] + d_fat)
        cstate["lean_gain_kg"] = max(-1.0, cstate["lean_gain_kg"] + d_lean)
        cstate["tissue_gain_kg"] = cstate["fat_gain_kg"] + cstate["lean_gain_kg"]

        if tg_day_index is None and (not visited_cafe_today or cafe_kcal_today < 150):
            cstate["glycogen_water_kg"] = max(0.0, cstate["glycogen_water_kg"] * 0.62)
            cstate["cafe_habit"] = max(spec["base_cafe_visit_prob"] * 0.72, cstate["cafe_habit"] - 0.008)

        new_fat = max(5.0, base_fat_kg + cstate["fat_gain_kg"])
        new_lean_true = max(30.0, base_lean_kg + cstate["lean_gain_kg"])
        new_true_w = new_fat + new_lean_true
        morning_scale_w = new_true_w + cstate["glycogen_water_kg"]
        bf_pct = (new_fat / new_true_w) * 100.0

        cstate["true_weight_history"].append(round(new_true_w, 2))
        cstate["weight_history"].append(round(morning_scale_w, 2))
        cstate["bf_history"].append(round(bf_pct, 2))
        cstate["last_tdee"] = round(tdee)
        cstate["last_intake"] = round(total_intake)

        # Wardrobe retirement checks PERMANENT true gain (nobody buys new clothes over one bloated afternoon!)
        true_gained_total = new_true_w - base_w
        if (true_gained_total - cstate["wardrobe_allowance_kg"]) > 9.5:
            cstate["wardrobe_allowance_kg"] += 3.5
            daily_notes.append(
                f"{spec['name']} tried putting on an outfit on an empty morning stomach, realized it STILL wouldn't zip "
                f"(proving it wasn't 'just café bloat'), and quietly swapped to a roomier cut while blaming laundry heat."
            )

        # Overnight gastric emptying clears yesterday's stomach food bolus completely
        decay_intraday_bloat(cstate, overnight=True)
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
    """
    Simulates multi-week to monthly time skips day-by-day, reporting BOTH actual permanent tissue gain
    AND residual post-holiday/post-café water bloat separately for every girl.
    """
    before_snapshots: Dict[str, Dict[str, Any]] = {}
    for cid, cstate in all_char_states.items():
        m = get_character_metrics(cstate)
        before_snapshots[cid] = {
            "true_kg": m["true_weight_kg"],
            "scale_kg": m["total_weight_kg"],
            "bloat_kg": m["total_bloat_kg"],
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

        d_true_kg = round(after_m["true_weight_kg"] - bef["true_kg"], 2)
        d_true_lbs = round(d_true_kg * KG_TO_LBS, 1)
        d_bf = round(after_m["body_fat_pct"] - bef["bf_pct"], 1)
        d_waist = round(after_m["resting_waist_cm"] - bef["resting_waist_cm"], 1)
        d_hips = round(after_m["hips_cm"] - bef["hips_cm"], 1)

        per_girl_report.append(
            {
                "id": cid,
                "name": spec["name"],
                "emoji": spec["emoji"],
                "start_kg": bef["true_kg"],
                "end_kg": after_m["true_weight_kg"],
                "scale_end_kg": after_m["total_weight_kg"],
                "bloat_kg": after_m["total_bloat_kg"],
                "delta_kg": d_true_kg,
                "delta_lbs": d_true_lbs,
                "start_bf_pct": bef["bf_pct"],
                "end_bf_pct": after_m["body_fat_pct"],
                "delta_bf_pct": d_bf,
                "delta_waist_cm": d_waist,
                "delta_hips_cm": d_hips,
                "visits_during_skip": cstate["cafe_visits"] - bef["visits"],
                "pastries_during_skip": cstate["pastries_eaten"] - bef["pastries"],
                "thanksgiving_kcal": cstate["thanksgiving_kcal_total"] - bef["tg_kcal"],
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
