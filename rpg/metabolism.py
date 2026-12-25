"""Physiologically grounded metabolism, energy balance, glycogen/water, and anthropometric mechanics."""

import random
from typing import Dict, Any, List
from rpg.data import CHARACTERS, CAFE_MENU

KCAL_PER_KG_TISSUE = 7700.0  # Established human adipose/lean tissue energy density (~3,500 kcal/lb)
KG_TO_LBS = 2.20462


def compute_bmr(weight_kg: float, height_cm: float, age: int) -> float:
    """Mifflin-St Jeor equation for adult females (kcal/day)."""
    return (10.0 * weight_kg) + (6.25 * height_cm) - (5.0 * age) - 161.0


def compute_tdee(bmr: float, effective_pal: float) -> float:
    """Total Daily Energy Expenditure = BMR * Physical Activity Level."""
    return bmr * effective_pal


def get_weight_stage(gained_kg: float) -> int:
    """Maps total weight gained (kg) into 6 descriptive physical tiers (0..5)."""
    if gained_kg < 1.8:
        return 0  # Baseline figure
    elif gained_kg < 4.5:
        return 1  # Subtle softening & fuller cheeks/hips
    elif gained_kg < 8.0:
        return 2  # Noticeably plush curves & snug waistbands
    elif gained_kg < 12.5:
        return 3  # Full, rounded silhouette & straining tailoring
    elif gained_kg < 18.0:
        return 4  # Lush, heavy curves & frequent wardrobe denial crises
    else:
        return 5  # Softly plump, deeply curvaceous & unmistakably transformed


STAGE_LABELS = {
    0: "Baseline Figure (Unchanged)",
    1: "Subtle Autumn Softness (+2–4 kg)",
    2: "Plush Curves & Snug Seams (+4.5–8 kg)",
    3: "Rounded Silhouette & Straining Buttons (+8–12.5 kg)",
    4: "Lush, Heavy Curves & Seam Crisis (+12.5–18 kg)",
    5: "Softly Plump & Luxuriantly Curvy (+18+ kg)",
}


def init_character_state(char_id: str) -> Dict[str, Any]:
    """Creates initial metabolic and RPG tracking state for one female character."""
    spec = CHARACTERS[char_id]
    base_w = spec["base_weight_kg"]
    bmr = compute_bmr(base_w, spec["height_cm"], spec["age"])
    tdee = compute_tdee(bmr, spec["activity_pal"])

    return {
        "id": char_id,
        "tissue_gain_kg": 0.0,         # Permanent adipose/lean tissue delta
        "glycogen_water_kg": 0.0,      # Transient carb/hydration retention (0.0 - 1.4 kg)
        "current_meal_kcal": 0.0,      # Immediate stomach fullness during current scene
        "wardrobe_allowance_kg": 0.0,  # Only increases slightly if forced into stretchier clothes later
        "cafe_visits": 0,
        "pastries_eaten": 0,
        "cafe_habit": spec["base_cafe_visit_prob"],  # Grows slightly when fed delicious treats, decays if ignored
        "affection": 12 if char_id != "delphine" else 18,  # Interest/fondness (or obsessed pride for Delphine)
        "flustered": 10 if char_id != "delphine" else 25,
        "bet_determination": 80 if char_id == "delphine" else 0,
        "last_tdee": round(tdee),
        "last_intake": round(tdee),
        "last_cafe_kcal": 0,
        "last_order_names": [],
        "weight_history": [round(base_w, 2)],
    }


def get_character_metrics(char_state: Dict[str, Any]) -> Dict[str, Any]:
    """Computes live physical metrics, BMI, measurements, BMR/TDEE, and clothing fit tension."""
    cid = char_state["id"]
    spec = CHARACTERS[cid]
    base_w = spec["base_weight_kg"]
    true_w = max(base_w - 2.0, base_w + char_state["tissue_gain_kg"])
    total_w = true_w + char_state["glycogen_water_kg"]
    gained_kg = total_w - base_w

    height_m = spec["height_cm"] / 100.0
    bmi = total_w / (height_m * height_m)
    bmr = compute_bmr(true_w, spec["height_cm"], spec["age"])
    tdee = compute_tdee(bmr, spec["activity_pal"])

    # Anthropometric expansion (including slight transient waist expansion from current meal + glycogen)
    bloating_waist_cm = (char_state["glycogen_water_kg"] * 0.85) + (char_state["current_meal_kcal"] / 550.0)
    effective_gain_for_curves = max(0.0, gained_kg)

    base_m = spec["measurements_base_cm"]
    rates = spec["gain_cm_per_kg"]

    bust_cm = base_m["bust"] + (effective_gain_for_curves * rates["bust"])
    waist_cm = base_m["waist"] + (effective_gain_for_curves * rates["waist"]) + bloating_waist_cm
    hips_cm = base_m["hips"] + (effective_gain_for_curves * rates["hips"])
    thigh_cm = base_m["thigh"] + (effective_gain_for_curves * rates["thigh"])

    # Clothing tension measures how many unacknowledged kg of curve are pressing against her current wardrobe
    unacknowledged_kg = max(0.0, gained_kg - char_state["wardrobe_allowance_kg"]) + (
        char_state["current_meal_kcal"] / 900.0
    )

    if unacknowledged_kg < 1.5:
        fit_status = "Tailored & Comfortable"
    elif unacknowledged_kg < 3.8:
        fit_status = " subtly Snug at Waist & Bust"
    elif unacknowledged_kg < 6.8:
        fit_status = "Taut Seams & Pulling Buttons"
    elif unacknowledged_kg < 10.5:
        fit_status = "Straining Fabric & Pinching Hems"
    else:
        fit_status = "Critical Seam Tension (Buttons Holding for Dear Life)"

    stage = get_weight_stage(max(0.0, gained_kg))

    return {
        "base_weight_kg": round(base_w, 1),
        "true_weight_kg": round(true_w, 2),
        "total_weight_kg": round(total_w, 2),
        "total_weight_lbs": round(total_w * KG_TO_LBS, 1),
        "gained_kg": round(gained_kg, 2),
        "gained_lbs": round(gained_kg * KG_TO_LBS, 1),
        "glycogen_water_kg": round(char_state["glycogen_water_kg"], 2),
        "bmi": round(bmi, 1),
        "bmr": round(bmr),
        "tdee": round(tdee),
        "bust_cm": round(bust_cm, 1),
        "waist_cm": round(waist_cm, 1),
        "hips_cm": round(hips_cm, 1),
        "thigh_cm": round(thigh_cm, 1),
        "unacknowledged_kg": round(unacknowledged_kg, 2),
        "fit_status": fit_status.strip(),
        "stage": stage,
        "stage_label": STAGE_LABELS[stage],
    }


def apply_cafe_treat(
    char_state: Dict[str, Any],
    menu_item: Dict[str, Any],
    extra_airheaded_portion: bool = False,
) -> Dict[str, Any]:
    """Applies immediate café treat consumption during an active player interaction."""
    multiplier = 1.45 if extra_airheaded_portion else 1.0
    kcal = round(menu_item["kcal"] * multiplier)
    carbs = menu_item["carbs_g"] * multiplier

    char_state["current_meal_kcal"] += kcal
    char_state["last_cafe_kcal"] += kcal
    char_state["cafe_visits"] += 1
    if kcal > 100:
        char_state["pastries_eaten"] += 1
        # Palatable butterfat/sugar combinations reinforce habitual café visits
        char_state["cafe_habit"] = min(0.94, char_state["cafe_habit"] + menu_item["craving_boost"])

    label = menu_item["name"] + (" (+ Extra 'Winter Mammal' Cream & Bonus Scone)" if extra_airheaded_portion else "")
    char_state["last_order_names"].append(label)

    # Immediate carb-driven glycogen/water uptick (capped at 1.45 kg)
    water_bump = min(0.32, (carbs / 260.0))
    char_state["glycogen_water_kg"] = min(1.45, char_state["glycogen_water_kg"] + water_bump)

    return {"kcal_added": kcal, "item_label": label}


def simulate_end_of_day_metabolism(
    all_char_states: Dict[str, Dict[str, Any]],
    week: int,
    interacted_today_at_cafe: List[str],
    rng: random.Random,
) -> List[str]:
    """
    Runs accurate daily energy balance across all 8 female students at the end of the day.
    - Weight gain is NOT guaranteed: girls who skip the café eat near their baseline maintenance
      (and active girls like Ione may slightly dip or shed transient water weight).
    - Girls who visited the café (with the player or independently while lingering near his shift)
      consume high-palatability pastries/drinks that only partially displace regular meals (~22% compensation),
      creating a realistic caloric surplus partitioned via 7,700 kcal/kg + 10% dietary thermogenesis.
    """
    daily_notes: List[str] = []
    rich_items = [m for m in CAFE_MENU if m["kcal"] > 400]

    for cid, cstate in all_char_states.items():
        spec = CHARACTERS[cid]
        base_w = spec["base_weight_kg"]
        true_w = max(base_w - 2.0, base_w + cstate["tissue_gain_kg"])

        # Dynamic PAL modifiers based on semester schedule & café lounging
        pal = spec["activity_pal"]
        if week in (4, 12):  # Exam / crunch weeks = more sitting
            pal -= 0.06
        if cid == "delphine" and cstate["bet_determination"] > 70:
            # Spending hours sitting in a café booth waiting for {{user}} reduces daily walking
            pal -= 0.04

        visited_cafe_today = cid in interacted_today_at_cafe
        cafe_kcal_today = cstate["last_cafe_kcal"]

        # Independent background café stop if she didn't already eat with {{user}} today
        if not visited_cafe_today:
            visit_roll = rng.random()
            if visit_roll < (cstate["cafe_habit"] * 0.65):
                visited_cafe_today = True
                # Picks 1 or 2 items depending on sweet tooth & habit
                chosen = [rng.choice(rich_items)]
                if rng.random() < (spec["sweet_tooth"] * 0.55):
                    chosen.append(rng.choice(rich_items))
                for item in chosen:
                    cafe_kcal_today += item["kcal"]
                    cstate["pastries_eaten"] += 1
                    cstate["last_order_names"].append(item["name"])
                cstate["cafe_visits"] += 1
                carbs_sum = sum(i["carbs_g"] for i in chosen)
                cstate["glycogen_water_kg"] = min(1.45, cstate["glycogen_water_kg"] + (carbs_sum / 320.0))

        # If she spent a long afternoon lounging in The Gilded Finch, activity drops slightly
        if visited_cafe_today and cid == "ione":
            pal -= 0.08  # Skipped extra cardio cooldown for café pastries!

        pal = max(1.20, pal)
        bmr = compute_bmr(true_w, spec["height_cm"], spec["age"])
        tdee = compute_tdee(bmr, pal)

        # Baseline habitual meals (anchored to her original maintenance so rising BMR naturally resists runaway gain unless café intake scales!)
        orig_bmr = compute_bmr(base_w, spec["height_cm"], spec["age"])
        orig_tdee = compute_tdee(orig_bmr, spec["activity_pal"])
        habitual_meals_kcal = orig_tdee + spec["non_cafe_balance_kcal"] + rng.uniform(-85.0, 95.0)

        # Liquid cream drinks & pastries only displace ~22% of normal meal appetite
        meal_displacement = cafe_kcal_today * 0.22
        total_intake = habitual_meals_kcal - meal_displacement + cafe_kcal_today

        raw_balance = total_intake - tdee
        # Thermic Effect of Food (TEF / DIT) absorbs ~10% of positive caloric surplus
        net_surplus = raw_balance * 0.90 if raw_balance > 0 else raw_balance

        delta_tissue_kg = net_surplus / KCAL_PER_KG_TISSUE
        cstate["tissue_gain_kg"] = max(-1.5, cstate["tissue_gain_kg"] + delta_tissue_kg)

        # Glycogen/water decays naturally on non-café days, proving realistic physiology
        if not visited_cafe_today or cafe_kcal_today < 150:
            cstate["glycogen_water_kg"] = max(0.0, cstate["glycogen_water_kg"] * 0.65)
            # Slight habit decay if she goes days without visiting
            cstate["cafe_habit"] = max(spec["base_cafe_visit_prob"] * 0.75, cstate["cafe_habit"] - 0.01)

        total_w = base_w + cstate["tissue_gain_kg"] + cstate["glycogen_water_kg"]
        cstate["weight_history"].append(round(total_w, 2))
        cstate["last_tdee"] = round(tdee)
        cstate["last_intake"] = round(total_intake)

        # Reluctant partial wardrobe adjustment only when seams reach emergency threshold (>9.5 kg unacknowledged)
        gained_total = total_w - base_w
        if (gained_total - cstate["wardrobe_allowance_kg"]) > 9.5:
            cstate["wardrobe_allowance_kg"] += 3.5
            daily_notes.append(
                f"{spec['name']} quietly retired a 'defective, badly laundered' outfit for a slightly roomier cut—"
                f"while insisting manufacturers changed their sizing charts."
            )

        # Reset intra-day counters for tomorrow
        cstate["current_meal_kcal"] = 0.0
        cstate["last_cafe_kcal"] = 0
        cstate["last_order_names"] = []

    return daily_notes
