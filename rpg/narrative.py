"""Slice-of-life multi-girl scene generation, per-character appearance/action spotlights, and player turn resolution."""

import random
from typing import Dict, Any, List, Tuple
from rpg.data import (
    CHARACTERS,
    CAFE_MENU,
    LOCATIONS,
    CUTE_ANIMAL_FACTS,
)
from rpg.metabolism import get_character_metrics, apply_cafe_treat
from rpg.appearance import describe_female_character, get_character_micro_action


# Individualized slice-of-life arrival/activity vignettes for ALL 8 female characters.
GIRL_SCENE_ARRIVALS: Dict[str, Dict[str, str]] = {
    "delphine": {
        "cafe": (
            "The brass door chime announces **Delphine Vauclair**, who steps into the warm espresso-scented air as though "
            "entering a Paris salon—until her sapphire eyes lock onto you behind the counter and she slows down to arrange "
            "herself at the nearest counter stool, pretending she merely happened to be passing by."
        ),
        "campus": (
            "Near the stone pathway, **Delphine Vauclair** slows her pace the instant she spots you and your ethology binder, "
            "casually flipping her champagne-blonde hair over one shoulder while waiting for you to look up and admire her."
        ),
    },
    "nessa": {
        "cafe": (
            "Tucked into her favorite sunlit wooden booth just past the pastry case, **Nessa Quillan** props her psychology "
            "reader open against a ceramic sugar jar, watching the counter with warm, amused amber eyes and tapping her fingers "
            "in anticipation of fresh baked goods and free romantic comedy."
        ),
        "campus": (
            "**Nessa Quillan** strolls up with a coffee sleeve in hand and a mischievous curve to her lips, clearly delighted "
            "to stumble across your quiet study spot away from noisy lecture halls."
        ),
    },
    "ione": {
        "cafe": (
            "Fresh from kinesiology practicals with a healthy flush on her lightly tanned cheeks, **Ione Mercer** swings the "
            "café door wide, inhales the rich aroma of browned butter with an unabashed grin, and heads straight for your counter."
        ),
        "campus": (
            "**Ione Mercer** jogs lightly down the path with her gym bag slung over one shoulder, spotting you and immediately "
            "veering over with a bright, unpretentious wave."
        ),
    },
    "maelys": {
        "cafe": (
            "Over by the rain-speckled front window, **Maëlys Corven** glides into a velvet-cushioned chair with catlike quietness, "
            "setting her designer handbag aside as her cool silver-gray eyes take in every subtle glance around your counter."
        ),
        "campus": (
            "**Maëlys Corven** pauses beneath the archway with a sleek notebook against her hip, her knowing half-smile "
            "suggesting she finds your peaceful obliviousness infinitely more intriguing than campus politics."
        ),
    },
    "elowen": {
        "cafe": (
            "With a bright bounce in her step and her satin hair ribbon fluttering, **Elowen Vauclair** presses close to the "
            "glass pastry display, her sky-blue eyes lighting up at the trays of warm cinnamon brioches and cream tarts."
        ),
        "campus": (
            "**Elowen Vauclair** trots over carrying an oversized Art History portfolio under one arm, beaming cheerfully "
            "the moment she recognizes your messy animal-doodle notebook."
        ),
    },
    "yselle": {
        "cafe": (
            "**Yselle Marceau** claims a quiet table near the espresso bar with surgical composure, laying out her fountain pen "
            "and Debate Society briefs while trying—and failing—to ignore the intoxicating scent of vanilla pastry cream."
        ),
        "campus": (
            "**Yselle Marceau** walks past with immaculate posture and a stack of political philosophy volumes, pausing "
            "with a raised silver eyebrow when she sees what you're earnestly sketching in your seminar margins."
        ),
    },
    "saskia": {
        "cafe": (
            "Curled in the cozy lamp-lit nook beside the counter, **Saskia Bellant** peeks shyly over her thin-framed reading "
            "glasses from behind a stack of astrophysics star charts, her overstuffed backpack resting by her feet."
        ),
        "campus": (
            "**Saskia Bellant** nearly wanders past with her nose buried in an orbital mechanics textbook before blinking "
            "warmly in recognition and drifting shyly toward your bench."
        ),
    },
    "leonie": {
        "cafe": (
            "**Léonie Serrat** marches into the café with her event-planning tablet glowing under one arm, exhaling a long, "
            "overworked breath as the warm bakery air hits her and immediately eyeing the pastry counter like a lifeline."
        ),
        "campus": (
            "**Léonie Serrat** briskly checks off three venue items on her clipboard before slowing beside your spot, "
            "visibly relieved to stand next to someone who isn't demanding an emergency gala budget increase."
        ),
    },
}


# Bespoke per-girl eating & denial reactions for ALL 8 characters during turn resolution.
GIRL_TREAT_REACTIONS: Dict[str, str] = {
    "delphine": (
        "**Delphine** intends to take one dainty, aristocratic taste while holding your gaze—yet the velvety butterfat makes "
        "her sapphire eyes flutter shut in momentary bliss. Before she even notices, she has cleared every crumb on her porcelain "
        "plate ({kcal_str}), subtly smoothing her palm over her {fit_lower} waistband as her softer stomach presses snugly against "
        "the fabric."
    ),
    "nessa": (
        "**Nessa** grins wickedly over her mug and tears right into her serving ({kcal_str}), dunking pieces into the whipped "
        "foam while watching your spacey expression. Halfway through her final bite, she shifts in the wooden booth, hooking a "
        "finger discreetly into her {fit_lower} skirt waist as her {waist_cm} cm middle presses warmer and fuller against the seam."
    ),
    "ione": (
        "**Ione** lights up—*\"Seriously, {player_name}, nobody bakes like you!\"*—and polishes off the entire {kcal_str} treat "
        "with post-practice gusto. Licking a fleck of cream from her thumb, she stretches her arms overhead and hastily tugs her "
        "{fit_lower} top back down when it rides up over the plush, rounded curve of her waist."
    ),
    "maelys": (
        "**Maëlys** murmurs a cool thank-you, claiming she'll 'merely sample the glaze,' yet her silver demitasse spoon moves in "
        "slow, hypnotic rhythm until the entire {kcal_str} portion has vanished. Crossing her legs more carefully than usual, she "
        "glides her fingers over where her {fit_lower} dark knit clings tightly across her {hips_cm} cm hips and fuller tummy."
    ),
    "elowen": (
        "**Elowen** gasps happily at the cute animal garnish, snaps a quick photo, and happily munches through every sweet, creamy "
        "bite ({kcal_str}) while swinging her heels against the stool rung. Giggling with a tiny dab of foam on her rosy cheek, "
        "she tugs her sweater hem over her {fit_lower} pleated waistband as it pinches gently into her soft middle."
    ),
    "yselle": (
        "**Yselle** sections her pastry with geometric precision while citing cognitive glucose requirements, methodically consuming "
        "every last bite ({kcal_str}) without breaking her regal posture—until a quiet, full-bellied exhale makes her {fit_lower} "
        "buttons pull noticeably taut across her {bust_cm} cm chest and softened waist."
    ),
    "saskia": (
        "**Saskia** beams shyly behind her glasses and reaches absently for bite after bite ({kcal_str}) while listening to you talk, "
        "blinking in startled surprise when her fingertips tap an empty, sugar-dusted plate. Resting her palm over her rounder lap "
        "beneath her {fit_lower} knitwear, a soft blush creeps up her fuller cheeks."
    ),
    "leonie": (
        "**Léonie** mutters that she only has thirty seconds between gala spreadsheets, yet stress-eats the rich {kcal_str} serving "
        "in record time with her free hand. Setting her fork down with a satisfied sigh, she frowns at how tightly her {fit_lower} "
        "waistband and lapels hug her {waist_cm} cm midsection, instinctively angling her tablet in front of her stomach."
    ),
}


def select_present_girls(
    location_id: str,
    week: int,
    slot_idx: int,
    char_states: Dict[str, Dict[str, Any]],
    rng: random.Random,
    preferred_girl: str = "auto",
) -> List[str]:
    """Selects 1 to 3 female characters naturally present at the chosen location."""
    loc = LOCATIONS[location_id]
    pool = list(loc["frequent_girls"])

    if location_id == "valecourt_house" and week in (7, 14):
        base = ["delphine", "leonie", "nessa"]
        if preferred_girl != "auto" and preferred_girl in CHARACTERS and preferred_girl not in base:
            base[-1] = preferred_girl
        return base
    if location_id == "lantern_dice":
        if preferred_girl != "auto" and preferred_girl in CHARACTERS and preferred_girl != "delphine":
            return ["delphine", preferred_girl]
        return ["delphine", "nessa"] if rng.random() < 0.30 else ["delphine"]

    selected: List[str] = []
    if preferred_girl != "auto" and preferred_girl in CHARACTERS:
        selected.append(preferred_girl)

    candidates = [g for g in pool if g not in selected]
    if loc["is_cafe"]:
        weights = [char_states[g]["cafe_habit"] + (0.20 if g == "delphine" else 0.0) for g in candidates]
    else:
        weights = [1.0 for _ in candidates]

    target_count = 2 if (loc["is_cafe"] or rng.random() < 0.70) else 1
    if loc["is_cafe"] and rng.random() < 0.45:
        target_count = 3

    while len(selected) < target_count and candidates:
        pick = rng.choices(candidates, weights=weights, k=1)[0]
        idx = candidates.index(pick)
        selected.append(pick)
        candidates.pop(idx)
        weights.pop(idx)

    return selected


def build_scene_opening(
    player_name: str,
    location_id: str,
    week: int,
    day: int,
    slot_name: str,
    present_ids: List[str],
    char_states: Dict[str, Dict[str, Any]],
    secrets_known: Dict[str, bool],
    rng: random.Random,
) -> Dict[str, Any]:
    """
    Constructs a rich, slice-of-life opening scene that describes the physical appearance,
    wardrobe fit, and everyday actions of EVERY present female character.
    """
    loc = LOCATIONS[location_id]
    animal_note = rng.choice(CUTE_ANIMAL_FACTS)
    spotlights = [describe_female_character(char_states[cid], location_id, week) for cid in present_ids]
    spot_map = {s["id"]: s for s in spotlights}

    paragraphs: List[str] = []

    # 1. Cozy slice-of-life setting opener from airheaded protagonist's POV
    if loc["is_cafe"]:
        paragraphs.append(
            f"Afternoon light filters through the amber glass of **{loc['name']}**, catching motes of cinnamon sugar and "
            f"warm espresso steam. Behind the counter, you (**{player_name}**) wipe down a milk pitcher in a flour-dusted apron, "
            f"your *Animals Are Cute Studies* (*ETHO-204*) notebook propped open to a hand-drawn margin sketch of **{animal_note['animal']}**—quietly "
            f"handsome, unassuming, and blissfully lost in your own cozy world."
        )
    elif location_id == "lantern_dice":
        paragraphs.append(
            f"The quiet bell above **{loc['name']}** chimes softly as you wander down the aisles of miniature paint pots and "
            f"felt-topped gaming tables, hunting for tiny woodland badger models to use as visual props for your *Animals Are Cute Studies* "
            f"seminar on **{animal_note['animal']}**."
        )
    elif location_id == "valecourt_house" and week in (7, 14):
        event_name = "The Founders' Masquerade" if week == 7 else "The Winter Charity Gala"
        paragraphs.append(
            f"Warm chandelier glow spills across the marble ballroom of **{loc['name']}** during **{event_name}**. Tucked behind "
            f"the Gilded Finch artisan pastry and hot-chocolate table in a neat dress shirt—with **{animal_note['animal']}** flashcards "
            f"still poking out of your breast pocket—you watch guests drift over toward the sweet aroma of warm ganache and browned butter."
        )
    else:
        paragraphs.append(
            f"Crisp autumn breeze drifts across **{loc['name']}**. {loc['desc']} You sit on a quiet corner bench with your "
            f"*Animals Are Cute Studies* binder open to **{animal_note['animal']}** and a warm bakery box of leftover Gilded Finch "
            f"test-batch pastries resting beside you."
        )

    # 2. Dedicated appearance + slice-of-life action paragraph for EVERY present female character!
    env_key = "cafe" if loc["is_cafe"] else "campus"
    for cid in present_ids:
        spec = CHARACTERS[cid]
        spot = spot_map[cid]
        m = spot["metrics"]
        sol = get_character_micro_action(cid, m["stage"])

        if location_id == "lantern_dice" and cid == "delphine":
            if not secrets_known.get("lantern_dice"):
                secrets_known["lantern_dice"] = True
                lead_in = (
                    "Hunched over a rear strategy table clutching silver polyhedral dice is none other than **Delphine Vauclair**—"
                    "dressed far away from her campus couture! Spotting you, she freezes crimson-faced and stammers that she's merely "
                    "'auditing tabletop resin supply chains' before warning you not to tell a soul."
                )
            else:
                lead_in = (
                    "**Delphine Vauclair** is engrossed over a painted miniature army at the corner felt table, biting her lip over "
                    "a dice roll before brightening awkwardly when she sees you."
                )
        else:
            lead_in = GIRL_SCENE_ARRIVALS[cid][env_key]

        if m["stage"] == 0:
            body_clause = (
                f"Her {spec['hair']} frames {spec['eyes']}, and at {m['total_weight_kg']:.1f} kg ({m['bust_cm']:.0f}-{m['waist_cm']:.0f}-{m['hips_cm']:.0f} cm), "
                f"{spot['outfit']} drapes cleanly along {spec['base_build']} as she {sol['idle_habit']}."
            )
        else:
            body_clause = (
                f"Her {spec['hair']} catches the light around noticeably softer, warmer cheeks and {spec['eyes']}. "
                f"Now at {m['total_weight_kg']:.1f} kg (+{m['gained_kg']:.1f} kg above September, {m['bust_cm']:.0f}-{m['waist_cm']:.0f}-{m['hips_cm']:.0f} cm), "
                f"her {spot['outfit']} shows {m['fit_status'].lower()} across her fuller curves; she {sol['idle_habit']} while she {sol['fit_action']}."
            )
        paragraphs.append(f"{lead_in} {body_clause}")

    # 3. Slice-of-life multi-girl chemistry & secret discovery moments
    if (
        location_id in ("ashdown_library", "marlowe_hall")
        and "delphine" in present_ids
        and char_states["delphine"]["affection"] >= 55
        and not secrets_known.get("heartbreaker")
    ):
        secrets_known["heartbreaker"] = True
        paragraphs.append(
            "As Delphine hurriedly snaps her tablet cover shut to greet you, the bold header **'DEAR HEARTBREAKER — Anonymous Column Draft'** "
            "flashes clearly on her screen; flustered pink, she slaps her planner on top of it and insists she's 'merely editing for a friend.'"
        )
    elif len(present_ids) >= 2:
        names = [CHARACTERS[c]["name"].split()[0] for c in present_ids]
        if "delphine" in present_ids and "nessa" in present_ids:
            paragraphs.append(
                "From her seat, Nessa watches Delphine angle for your attention with an irrepressible, teasing smirk, mouthing silent "
                "scorecard ratings over her mug while Delphine shoots her a mortified glare whenever you look back down at your animal notes."
            )
        elif "delphine" in present_ids and "elowen" in present_ids:
            paragraphs.append(
                "\"Ooh, Big Sis, you're lingering at the counter again!\" Elowen chirps innocently, leaning right past Delphine to peek at "
                "your latte-art pitcher while Delphine haughtily insists she came solely for 'acoustically peaceful studying.'"
            )
        elif "delphine" in present_ids and ("ione" in present_ids or "yselle" in present_ids):
            rival = "Ione's easygoing familiarity" if "ione" in present_ids else "Yselle's dry academic composure"
            paragraphs.append(
                f"Bristling subtly at {rival} right beside your counter, Delphine refuses to yield her spot—settling in even closer "
                f"as if lingering longest will settle an unspoken competition you don't even realize is happening."
            )
        else:
            paragraphs.append(
                f"An easy, unhurried slice-of-life rhythm settles over {', '.join(names)} as the scent of warm vanilla and espresso "
                f"draws their focus toward your counter and the quiet, judgment-free calm you radiate."
            )

    full_text = "\n\n".join(paragraphs)
    return {
        "full_narrative": full_text,
        "spotlights": spotlights,
        "animal_note": animal_note,
        "present_ids": present_ids,
    }


def resolve_player_choice(
    choice_type: str,
    player_name: str,
    location_id: str,
    week: int,
    present_ids: List[str],
    char_states: Dict[str, Dict[str, Any]],
    menu_item_id: str,
    extra_portion: bool,
    secrets_known: Dict[str, bool],
    rng: random.Random,
    custom_text: str = "",
) -> Tuple[str, str, List[Dict[str, Any]], List[str]]:
    """
    Executes the player's chosen interaction, updates café calories/affection/flustered meters,
    and returns:
      (procedural_slice_of_life_prose, clean_factual_action_ledger_for_llm, updated_spotlights, girls_fed_today)
    """
    menu_lookup = {m["id"]: m for m in CAFE_MENU}
    chosen_item = menu_lookup.get(menu_item_id, CAFE_MENU[0])
    animal_note = rng.choice(CUTE_ANIMAL_FACTS)
    fed_today: List[str] = []
    paragraphs: List[str] = []
    ledger_lines: List[str] = []

    if choice_type == "serve_rich_treat":
        action_desc = (
            f"{player_name} spacily and earnestly prepares '{chosen_item['name']}' "
            + (
                "with an extra-generous 'winter mammal insulation' swirl of heavy breve whipped cream and a warm complimentary test-batch scone."
                if extra_portion
                else "finished with a chubby sculpted foam animal on top."
            )
        )
        ledger_lines.append(f"Player Action: {action_desc}")
        paragraphs.append(
            f"With spacey, wholehearted care, you set down freshly made **{chosen_item['name']}** "
            + (
                "alongside an extra swirl of heavy whipped cream and a warm complimentary test-batch scone—murmuring earnestly "
                "that autumn mammals always feel happier with proper winter insulation."
                if extra_portion
                else "topped with a meticulously sculpted, round little foam animal that wobbles gently on the cream."
            )
        )

        for cid in present_ids:
            spec = CHARACTERS[cid]
            cstate = char_states[cid]
            res = apply_cafe_treat(cstate, chosen_item, extra_airheaded_portion=extra_portion)
            if res["kcal_added"] > 100:
                fed_today.append(cid)
            cstate["affection"] = min(100, cstate["affection"] + 5)
            cstate["flustered"] = min(100, cstate["flustered"] + 4)

            spot = describe_female_character(cstate, location_id, week)
            m = spot["metrics"]
            sol = get_character_micro_action(cid, m["stage"])

            reaction = GIRL_TREAT_REACTIONS[cid].format(
                player_name=player_name,
                kcal_str=f"+{res['kcal_added']} kcal",
                fit_lower=m["fit_status"].lower(),
                waist_cm=f"{m['waist_cm']:.1f}",
                hips_cm=f"{m['hips_cm']:.1f}",
                bust_cm=f"{m['bust_cm']:.1f}",
            )
            paragraphs.append(f"{reaction} *{spot['denial_quote']}*")
            ledger_lines.append(
                f"- {spec['name']} consumed {res['item_label']} (+{res['kcal_added']} kcal; stomach now holds {cstate['current_meal_kcal']:.0f} kcal). "
                f"Mannerism: {sol['eating_habit']}. Physical state: {m['total_weight_kg']:.1f} kg ({m['gained_kg']:+.2f} kg), "
                f"{m['bust_cm']:.0f}-{m['waist_cm']:.0f}-{m['hips_cm']:.0f} cm, wearing {spot['outfit']} ({m['fit_status']}), "
                f"micro-action: {sol['fit_action']}."
            )

    elif choice_type == "oblivious_animal_comment":
        ledger_lines.append(
            f"Player Action: {player_name} looks up innocently from his 'Animals Are Cute Studies' notes on {animal_note['animal']} "
            f"and says: {animal_note['oblivious_line']}"
        )
        paragraphs.append(animal_note["oblivious_line"])

        for cid in present_ids:
            spec = CHARACTERS[cid]
            cstate = char_states[cid]
            cstate["flustered"] = min(100, cstate["flustered"] + 11)
            cstate["affection"] = min(100, cstate["affection"] + 6)

            ate_stress_snack = ""
            ledger_snack = "Did not order extra pastry."
            if LOCATIONS[location_id]["is_cafe"] and rng.random() < 0.72:
                snack = rng.choice([m for m in CAFE_MENU if m["kcal"] > 500])
                res = apply_cafe_treat(cstate, snack, extra_airheaded_portion=False)
                fed_today.append(cid)
                ate_stress_snack = (
                    f" Flustered pink, she absentmindedly stress-nibbles through an entire **{snack['name']}** "
                    f"(+{res['kcal_added']} kcal) while trying to regain her composure!"
                )
                ledger_snack = f"Flustered stress-eating: consumed {snack['name']} (+{res['kcal_added']} kcal) while protesting!"

            spot = describe_female_character(cstate, location_id, week)
            m = spot["metrics"]
            sol = get_character_micro_action(cid, m["stage"])

            if m["stage"] == 0:
                paragraphs.append(
                    f"**{spec['name']}** blinks at your serene, handsome face in pure disbelief as she {sol['fit_action']}, "
                    f"half-charmed and half-exasperated that your entire worldview revolves around chubby woodland creatures."
                    f"{ate_stress_snack} *{spot['denial_quote']}*"
                )
            else:
                paragraphs.append(
                    f"**{spec['name']}** flushes crimson to the tips of her ears, immediately pressing a self-conscious hand against "
                    f"her {m['fit_status'].lower()} {spot['outfit']} ({m['bust_cm']:.0f}-{m['waist_cm']:.0f}-{m['hips_cm']:.0f} cm, "
                    f"+{m['gained_kg']:.1f} kg softer than September) as she {sol['fit_action']}—desperately trying to tell if you just "
                    f"compared her plush autumn figure to a well-fed {animal_note['animal'].lower()}!{ate_stress_snack} *{spot['denial_quote']}*"
                )
            ledger_lines.append(
                f"- {spec['name']} reacted with flustered denial (Flustered {cstate['flustered']}/100). {ledger_snack} "
                f"Current physique: {m['total_weight_kg']:.1f} kg ({m['gained_kg']:+.2f} kg), {m['fit_status']} in {spot['outfit']}; {sol['fit_action']}."
            )

    elif choice_type == "light_tea_and_walk":
        tea = menu_lookup["herbal_tea"]
        ledger_lines.append(
            f"Player Action: {player_name} brews light zero-surplus Chamomile & Lemon Balm herbal tea (+15 kcal) and walks/chats calmly "
            f"about autumn animals without serving heavy pastries."
        )
        paragraphs.append(
            "You steep fragrant chamomile-and-lemon-balm cups (+15 kcal) and step out for an unhurried, breezy slice-of-life "
            "chat along the autumn walkway, pointing out chipmunks gathering acorns with quiet enthusiasm."
        )
        for cid in present_ids:
            spec = CHARACTERS[cid]
            cstate = char_states[cid]
            apply_cafe_treat(cstate, tea, extra_airheaded_portion=False)
            cstate["affection"] = min(100, cstate["affection"] + 5)
            spot = describe_female_character(cstate, location_id, week)
            m = spot["metrics"]
            sol = get_character_micro_action(cid, m["stage"])

            if m["stage"] >= 2:
                paragraphs.append(
                    f"**{spec['name']}** cradles the warm herbal cup as she walks beside you, her {m['fit_status'].lower()} "
                    f"{spot['outfit']} swaying snugly across her {m['hips_cm']:.1f} cm hips while she {sol['fit_action']}—quietly "
                    f"winded by the stone steps, though she insists the campus incline was 'recently re-graded steeper.'"
                )
            else:
                paragraphs.append(
                    f"**{spec['name']}** matches your relaxed pace as she {sol['fit_action']}, visibly unwinding in your "
                    f"unpretentious, zero-pressure company."
                )
            ledger_lines.append(
                f"- {spec['name']} sipped 15 kcal herbal tea (no caloric surplus added). Current state: {m['total_weight_kg']:.1f} kg "
                f"({m['gained_kg']:+.2f} kg), wearing {spot['outfit']} ({m['fit_status']})."
            )

    elif choice_type == "sincere_moment":
        ledger_lines.append(
            f"Player Action: {player_name} sets his animal flashcards aside, looks up with quiet, handsome, unguarded warmth, "
            f"and admits he isn't very social, so having them spend time around his counter genuinely brightens his week."
        )
        paragraphs.append(
            "Setting your animal flashcards down, you rub the back of your neck with a quiet, unguarded smile—admitting softly "
            "that big campus crowds overwhelm you, so having familiar company stop by your corner genuinely makes your day."
        )
        for cid in present_ids:
            spec = CHARACTERS[cid]
            cstate = char_states[cid]
            cstate["affection"] = min(100, cstate["affection"] + 10)
            cstate["flustered"] = min(100, cstate["flustered"] + 8)
            spot = describe_female_character(cstate, location_id, week)
            m = spot["metrics"]
            sol = get_character_micro_action(cid, m["stage"])

            if cid == "delphine" and cstate["affection"] >= 70 and not secrets_known.get("bet"):
                secrets_known["bet"] = True
                paragraphs.append(
                    f"**Delphine's** rehearsed confidence shatters completely. Her cheeks burn beneath her champagne-blonde curls "
                    f"as her chest rises against her {m['fit_status'].lower()} bodice; leaning over the counter in a breathless rush, "
                    f"she whispers—*\"Listen to me, {player_name}, if anyone ever mentions some foolish September wager Nessa started... "
                    f"that hasn't been why I visit you for weeks, do you hear me?! Stop smiling like that and hand me a brioche!\"* "
                    f"(**Secret Unlocked:** Delphine's Autumn Wager—and how thoroughly it backfired on her own heart!)"
                )
                ledger_lines.append(
                    f"- SECRET UNLOCKED: Delphine panicked at {player_name}'s genuine warmth and blurted out the truth about the September wager, "
                    f"confessing she visits for real now!"
                )
            else:
                extra_bite = ""
                if LOCATIONS[location_id]["is_cafe"] and chosen_item["kcal"] > 100:
                    res = apply_cafe_treat(cstate, chosen_item, extra_airheaded_portion=False)
                    fed_today.append(cid)
                    spot = describe_female_character(cstate, location_id, week)
                    m = spot["metrics"]
                    extra_bite = (
                        f" Hiding her warm blush behind a porcelain saucer, she absentmindedly finishes a **{chosen_item['name']}** "
                        f"(+{res['kcal_added']} kcal) while her {m['fit_status'].lower()} waistband hugs her softer middle."
                    )
                    ledger_lines.append(
                        f"- {spec['name']} was deeply charmed (Affection {cstate['affection']}/100) and ate {chosen_item['name']} "
                        f"(+{res['kcal_added']} kcal) to hide her blush. Now {m['total_weight_kg']:.1f} kg, {m['fit_status']}."
                    )
                else:
                    ledger_lines.append(
                        f"- {spec['name']} was deeply charmed (Affection {cstate['affection']}/100), {sol['fit_action']} in {spot['outfit']}."
                    )
                paragraphs.append(
                    f"**{spec['name']}** softens visibly at your quiet, handsome sincerity, her usual poise melting into a flustered "
                    f"warmth as she {sol['fit_action']}.{extra_bite}"
                )

    else:  # Custom freeform player action / dialogue
        clean_action = custom_text.strip() or "smile dreamily and slide over a plate of warm house pastries"
        lowered = clean_action.lower()
        serves_food = any(
            kw in lowered
            for kw in [
                "pastry", "tart", "brioche", "mocha", "cream", "scone", "bake", "feed",
                "cake", "cookie", "puff", "eat", "treat", "latte", "breve", "chocolate", "plate", "second",
            ]
        )
        mentions_fit = any(
            kw in lowered
            for kw in [
                "weight", "chubby", "plump", "soft", "tight", "button", "skirt", "round",
                "waist", "gain", "full", "curve", "tummy", "belly", "fit", "seam", "shrink",
            ]
        )

        paragraphs.append(f"**Your Action:** *{clean_action}*")
        ledger_lines.append(f"Player Custom Action / Dialogue: {clean_action}")

        for cid in present_ids:
            spec = CHARACTERS[cid]
            cstate = char_states[cid]
            cstate["affection"] = min(100, cstate["affection"] + 6)

            treat_note = ""
            ledger_food = "No food consumed on this action."
            if serves_food:
                extra_flag = any(w in lowered for w in ["extra", "double", "box", "second", "plenty", "more"])
                item_to_use = chosen_item if chosen_item["kcal"] > 100 else CAFE_MENU[0]
                res = apply_cafe_treat(cstate, item_to_use, extra_airheaded_portion=extra_flag)
                fed_today.append(cid)
                treat_note = (
                    f" Drawn in by the warm buttery aroma, she winds up polishing off **{res['item_label']}** "
                    f"(+{res['kcal_added']} kcal) right in the middle of the exchange."
                )
                ledger_food = f"Consumed {res['item_label']} (+{res['kcal_added']} kcal; stomach fullness {cstate['current_meal_kcal']:.0f} kcal)."

            spot = describe_female_character(cstate, location_id, week)
            m = spot["metrics"]
            sol = get_character_micro_action(cid, m["stage"])

            if mentions_fit:
                cstate["flustered"] = min(100, cstate["flustered"] + 15)
                paragraphs.append(
                    f"**{spec['name']}** gasps in flustered disbelief, instinctively {sol['fit_action']} across her "
                    f"{m['bust_cm']:.0f}-{m['waist_cm']:.0f}-{m['hips_cm']:.0f} cm silhouette ({m['fit_status']})!{treat_note} "
                    f"Because your expression is so spacey and guileless, she gets twice as flustered and blurts out: *{spot['denial_quote']}*"
                )
            else:
                cstate["flustered"] = min(100, cstate["flustered"] + 6)
                paragraphs.append(
                    f"**{spec['name']}** responds in signature slice-of-life fashion—{sol['idle_habit']} while she {sol['fit_action']} "
                    f"in her {m['fit_status'].lower()} {spot['outfit']}.{treat_note} *{spot['denial_quote']}*"
                )

            ledger_lines.append(
                f"- {spec['name']}: {ledger_food} Updated state: {m['total_weight_kg']:.1f} kg ({m['gained_kg']:+.2f} kg), "
                f"{m['bust_cm']:.0f}-{m['waist_cm']:.0f}-{m['hips_cm']:.0f} cm, {m['fit_status']} in {spot['outfit']}, "
                f"micro-action: {sol['fit_action']}, flustered: {cstate['flustered']}/100."
            )

    updated_spotlights = [describe_female_character(char_states[cid], location_id, week) for cid in present_ids]

    if week == 14 and location_id == "valecourt_house":
        d_metrics = get_character_metrics(char_states["delphine"])
        if char_states["delphine"]["affection"] >= 70:
            climax = (
                f"✨ **Winter Charity Gala Finale:** Beneath the crystal glow of Valecourt House, Delphine Vauclair—now "
                f"{d_metrics['total_weight_kg']:.1f} kg (+{d_metrics['gained_kg']:.1f} kg of autumn café softness straining the "
                f"couture seams of her sapphire silk gown, which she *still* blames on ballroom humidity)—abandons Nessa's wager "
                f"entirely, pulling you aside by your sleeve to confess she fell hopelessly in love with you first... right as "
                f"you innocently offer her a warm red-panda brioche from your tray."
            )
            paragraphs.append(climax)
            ledger_lines.append(f"MILESTONE CLIMAX: {climax}")

    return "\n\n".join(paragraphs), "\n".join(ledger_lines), updated_spotlights, fed_today
