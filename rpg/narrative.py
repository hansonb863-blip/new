"""Dynamic scene generation, multi-girl interactions, secret discoveries, and airheaded protagonist actions."""

import random
from typing import Dict, Any, List, Tuple
from rpg.data import (
    CHARACTERS,
    CAFE_MENU,
    LOCATIONS,
    CUTE_ANIMAL_FACTS,
    SEMESTER_MILESTONES,
)
from rpg.metabolism import get_character_metrics, apply_cafe_treat
from rpg.appearance import describe_female_character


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

    # Special milestone overrides
    if location_id == "valecourt_house" and week in (7, 14):
        return ["delphine", "leonie", "nessa"]
    if location_id == "lantern_dice":
        # Delphine's secret hobby spot; occasionally Nessa drops by to tease her
        return ["delphine", "nessa"] if rng.random() < 0.30 else ["delphine"]

    selected: List[str] = []
    if preferred_girl != "auto" and preferred_girl in CHARACTERS:
        selected.append(preferred_girl)

    # Weight candidates by their café habit when at The Gilded Finch
    candidates = [g for g in pool if g not in selected]
    if loc["is_cafe"]:
        weights = [char_states[g]["cafe_habit"] + (0.25 if g == "delphine" else 0.0) for g in candidates]
    else:
        weights = [1.0 for _ in candidates]

    target_count = 2 if (loc["is_cafe"] or rng.random() < 0.65) else 1
    if loc["is_cafe"] and rng.random() < 0.40:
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
    """Constructs the scene narrative and detailed appearance spotlights for ALL present females."""
    loc = LOCATIONS[location_id]
    animal_note = rng.choice(CUTE_ANIMAL_FACTS)
    spotlights = [describe_female_character(char_states[cid], location_id, week) for cid in present_ids]

    # Build atmospheric opening rooted in the airheaded protagonist's POV
    if loc["is_cafe"]:
        intro = (
            f"**Week {week}, Day {day} ({slot_name}) — {loc['name']}**\n\n"
            f"Sunlight slants across the espresso counter where you, **{player_name}**, stand with a dusting of pastry flour "
            f"on your apron and your *Animals Are Cute Studies* (*ETHO-204*) notebook propped open beside the steam wand—currently "
            f"annotated with a little doodle about **{animal_note['animal']}**. Despite being quietly handsome in an unassuming, "
            f"soft-spoken way, your head is miles up in the clouds as the brass door chime rings."
        )
    elif location_id == "lantern_dice":
        intro = (
            f"**Week {week}, Day {day} ({slot_name}) — {loc['name']}**\n\n"
            f"You wandered into the quiet downtown hobby shop looking for tiny woodland badger figurines to use as visual aids "
            f"for your *Animals Are Cute Studies* presentation. Near the rear felt-topped strategy tables, a very familiar "
            f"champagne-blonde student freezes mid-dice-roll."
        )
    elif location_id == "valecourt_house" and week in (7, 14):
        event_name = "The Founders' Masquerade" if week == 7 else "The Winter Charity Gala"
        intro = (
            f"**Week {week}, Day {day} ({slot_name}) — {loc['name']} ({event_name})**\n\n"
            f"Crystal chandeliers glitter overhead at Valecourt House. You were roped into tending the complimentary Gilded Finch "
            f"artisan pastry & hot-chocolate station in a borrowed dress shirt—still carrying cute mammal flashcards in your pocket—as "
            f"Caldemere's finest arrive in formal evening gowns tailored weeks ago."
        )
    else:
        intro = (
            f"**Week {week}, Day {day} ({slot_name}) — {loc['name']}**\n\n"
            f"{loc['desc']} You sit quietly on a bench reviewing notes on **{animal_note['animal']}**, a warm paper box of leftover "
            f"Gilded Finch test-batch pastries resting beside your bag, blissfully unaware of how many glances drift your way."
        )

    # Dynamic character interaction hook
    interaction_paragraphs: List[str] = []
    if location_id == "lantern_dice" and "delphine" in present_ids and not secrets_known.get("lantern_dice"):
        secrets_known["lantern_dice"] = True
        interaction_paragraphs.append(
            "Delphine Vauclair—Caldemere's untouchable fashion queen—is hunched over a miniature battlefield in casual clothes, "
            "clutching a pair of silver polyhedral dice! Her cheeks turn crimson when she spots you. "
            "*\"Y-you! What are you doing here?! I am merely... conducting ergonomic supply-chain research on resin miniatures! "
            "And don't you dare breathe a word of this on campus!\"*"
        )
    elif "delphine" in present_ids and "ione" in present_ids:
        interaction_paragraphs.append(
            "Ione waves cheerfully and leans right against the counter to ask how your animal seminar went, utterly unbothered "
            "by social hierarchy. Beside her, Delphine's sapphire eyes narrow in instant competitive indignation; refusing to cede "
            "an inch of counter space, Delphine tosses her hair and demands whatever signature specialty you're making today so she "
            "has an excuse to stay longer than Ione."
        )
    elif "delphine" in present_ids and "nessa" in present_ids:
        d_aff = char_states["delphine"]["affection"]
        if d_aff >= 60:
            interaction_paragraphs.append(
                "Delphine rests her chin on her hand, staring at you with an oddly genuine, flustered softness whenever you ramble "
                "about fluffy animals—until Nessa coughs pointedly behind her mug with a wicked grin. *\"Careful, Della,\"* Nessa "
                "murmurs under her breath so you don't hear, *\"you're looking awfully fond for someone just trying to win our little autumn wager.\"*"
            )
        else:
            interaction_paragraphs.append(
                "Delphine strikes what she clearly believes is an irresistible magazine-cover pose against the counter, waiting for you "
                "to swoon. You blink blankly and ask if she dropped a contact lens. Behind her, Nessa hides a delighted snort behind "
                "a pastry napkin, mouthing *'Zero out of ten, Della'* while settling in to watch."
            )
    elif "delphine" in present_ids and "yselle" in present_ids:
        interaction_paragraphs.append(
            "Delphine and Yselle arrive within thirty seconds of each other, locked in a clipped, aristocratic exchange over "
            "economics seminar rankings—each refusing to leave the counter first lest it look like a retreat."
        )
    elif "delphine" in present_ids and "elowen" in present_ids:
        interaction_paragraphs.append(
            "Elowen pops up right beside her older sister with a bright grin. *\"Ooh, Big Sis, you're at the café counter AGAIN? "
            "That's four times this week!\"* Delphine nearly chokes on her poise, insisting she only came for the 'ambient acoustics.'"
        )
    else:
        lead = CHARACTERS[present_ids[0]]
        interaction_paragraphs.append(
            f"{lead['name']} approaches your spot, drawn in by the warm aroma of browned butter and your peaceful, unpretentious "
            f"presence—completely free of the social scheming that dominates the rest of Caldemere."
        )

    # Check natural discovery of Dear Heartbreaker in Ashdown Library / Marlowe Hall late in relationship
    if (
        location_id in ("ashdown_library", "marlowe_hall")
        and "delphine" in present_ids
        and char_states["delphine"]["affection"] >= 55
        and not secrets_known.get("heartbreaker")
    ):
        secrets_known["heartbreaker"] = True
        interaction_paragraphs.append(
            "As Delphine hurriedly snaps her tablet case shut to greet you, a draft header briefly flashes across her screen: "
            "**'DEAR HEARTBREAKER — Week's Advice Draft.'** Seeing your gaze drift near it, she blushes furiously and slaps "
            "a notebook over the screen, stammering that she was merely 'proofreading for an anonymous friend'!"
        )

    return {
        "intro": intro,
        "interaction_hook": "\n\n".join(interaction_paragraphs),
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
) -> Tuple[str, List[Dict[str, Any]], List[str]]:
    """
    Executes the player's chosen interaction, updates café calories/affection/flustered meters,
    and returns:
      (outcome_narrative, updated_appearance_spotlights, girls_fed_at_cafe_today)
    """
    menu_lookup = {m["id"]: m for m in CAFE_MENU}
    chosen_item = menu_lookup.get(menu_item_id, CAFE_MENU[0])
    animal_note = rng.choice(CUTE_ANIMAL_FACTS)
    fed_today: List[str] = []
    paragraphs: List[str] = []

    if choice_type == "serve_rich_treat":
        paragraphs.append(
            f"With spacey, wholehearted earnestness, you prepare **{chosen_item['name']}** "
            + (
                "and—convinced that autumn mammals need extra winter insulation—absentmindedly pile on an extra swirl "
                "of heavy whipped cream plus a complimentary warm test-batch scone on the side!"
                if extra_portion
                else "topped with a meticulously sculpted, chubby little foam animal."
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

            metrics = get_character_metrics(cstate)
            denial_quote = describe_female_character(cstate, location_id, week)["denial_quote"]

            if cid == "delphine":
                paragraphs.append(
                    f"**Delphine** originally intended to take one dainty, aristocratic sip while locking eyes with you—yet the "
                    f"brown-butter richness makes her sapphire eyes flutter, and before she realizes it she has polished off every "
                    f"last crumb (+{res['kcal_added']} kcal). As her {metrics['fit_status'].lower()} outfit presses noticeably tighter "
                    f"against her soft stomach, she straightens her shoulders haughtily: *{denial_quote}*"
                )
            elif cid == "saskia":
                paragraphs.append(
                    f"**Saskia** blinks gratefully behind her glasses and nibbles away while listening to you talk, finishing the "
                    f"entire +{res['kcal_added']} kcal plate completely on autopilot. Pressing a hand to her rounder lap beneath "
                    f"her sweater, she murmurs: *{denial_quote}*"
                )
            elif cid == "ione":
                paragraphs.append(
                    f"**Ione** grins brightly—*\"Aw, man, you're the best, {player_name}!\"*—and devours her +{res['kcal_added']} kcal "
                    f"portion with zero hesitation, tugging her snug athletic top down over her softer waist without a shred of self-awareness: "
                    f"*{denial_quote}*"
                )
            else:
                paragraphs.append(
                    f"**{spec['name']}** savors every rich bite (+{res['kcal_added']} kcal), subtly shifting in her seat as her "
                    f"waistband hugs her {metrics['waist_cm']:.1f} cm midsection tighter. Catching her own reflection, she immediately "
                    f"deflects: *{denial_quote}*"
                )

    elif choice_type == "oblivious_animal_comment":
        paragraphs.append(animal_note["oblivious_line"])
        for cid in present_ids:
            spec = CHARACTERS[cid]
            cstate = char_states[cid]
            metrics = get_character_metrics(cstate)
            cstate["flustered"] = min(100, cstate["flustered"] + 11)
            cstate["affection"] = min(100, cstate["affection"] + 6)

            # Half the time, flustered girls stress-nibble a café pastry while protesting!
            if LOCATIONS[location_id]["is_cafe"] and rng.random() < 0.70:
                snack = rng.choice([m for m in CAFE_MENU if m["kcal"] > 500])
                res = apply_cafe_treat(cstate, snack, extra_airheaded_portion=False)
                fed_today.append(cid)
                snack_clause = (
                    f" Flustered beyond belief, she stress-eats an entire **{snack['name']}** (+{res['kcal_added']} kcal) "
                    f"while arguing with you, completely oblivious to the irony!"
                )
            else:
                snack_clause = ""

            denial_quote = describe_female_character(cstate, location_id, week)["denial_quote"]
            if metrics["stage"] == 0:
                paragraphs.append(
                    f"**{spec['name']}** stares at you in disbelief, wondering how someone so quietly handsome can have "
                    f"nothing inside his head except chubby woodland critters.{snack_clause} *{denial_quote}*"
                )
            else:
                paragraphs.append(
                    f"**{spec['name']}** turns bright pink, instinctively smoothing a hand over her +{metrics['gained_kg']:.1f} kg "
                    f"softer curves ({metrics['fit_status']}) while assuming you couldn't *possibly* be comparing her figure to a "
                    f"plump autumn {animal_note['animal'].lower()}—even though your innocent smile offers zero reassurance!{snack_clause} "
                    f"*{denial_quote}*"
                )

    elif choice_type == "light_tea_and_walk":
        tea = menu_lookup["herbal_tea"]
        paragraphs.append(
            "You brew fragrant, zero-calorie chamomile-lemon infusions (+15 kcal) and invite everyone to stroll across the "
            "breezy stone paths while you point out squirrel caches in the oak trees—showing that nobody gains an ounce when "
            "they skip the heavy cream pastries!"
        )
        for cid in present_ids:
            spec = CHARACTERS[cid]
            cstate = char_states[cid]
            apply_cafe_treat(cstate, tea, extra_airheaded_portion=False)
            cstate["affection"] = min(100, cstate["affection"] + 5)
            metrics = get_character_metrics(cstate)
            if metrics["stage"] >= 2:
                paragraphs.append(
                    f"**{spec['name']}** walks beside you sipping her herbal tea, quietly grateful for a lighter cup as her "
                    f"{metrics['fit_status'].lower()} skirt sways across her {metrics['hips_cm']:.1f} cm hips—though she still insists "
                    f"she's only out of breath on the steps because 'campus stone stairs are steeper than regulation.'"
                )
            else:
                paragraphs.append(
                    f"**{spec['name']}** enjoys the crisp walk and calm conversation, charmed despite herself by how utterly relaxed "
                    f"and agenda-free you are."
                )

    elif choice_type == "sincere_moment":
        paragraphs.append(
            f"For once, you set your flashcards down, look up with warm, unguarded eyes, and sincerely thank them for keeping "
            f"you company—admitting you're not great at crowded campus socializing, so having familiar faces visit means a lot."
        )
        for cid in present_ids:
            spec = CHARACTERS[cid]
            cstate = char_states[cid]
            cstate["affection"] = min(100, cstate["affection"] + 10)
            cstate["flustered"] = min(100, cstate["flustered"] + 8)
            metrics = get_character_metrics(cstate)

            if cid == "delphine":
                if cstate["affection"] >= 70 and not secrets_known.get("bet"):
                    secrets_known["bet"] = True
                    paragraphs.append(
                        f"**Delphine's** breath catches. Her proud, practiced smirk melts into genuine vulnerability, her heart "
                        f"hammering under her {metrics['fit_status'].lower()} bodice. When Maëlys or a passing acquaintance glances over, "
                        f"Delphine suddenly blurts out in a panicked whisper—*\"Listen to me, {player_name}, even if Nessa ever mentions "
                        f"some stupid September wager... that isn't why I keep coming to your counter anymore, alright?! Don't look at me "
                        f"like that, just make me another mocha!\"* (Secret Discovered: **The Autumn Wager—and The Queen Falling First!**)"
                    )
                else:
                    paragraphs.append(
                        f"**Delphine** forgets every calculated flirtation she rehearsed in her mirror. Stammering furiously, she tugs at "
                        f"her {metrics['fit_status'].lower()} hem over her {metrics['hips_cm']:.1f} cm hips and mutters that *obviously* "
                        f"anyone should feel honored by her company—before quietly ordering a comfort pastry just to hide her blush."
                    )
                    if LOCATIONS[location_id]["is_cafe"]:
                        res = apply_cafe_treat(cstate, chosen_item, extra_airheaded_portion=False)
                        fed_today.append(cid)
            else:
                paragraphs.append(
                    f"**{spec['name']}** softens visibly at your quiet, handsome sincerity—her teasing or composure slipping into a warm "
                    f"blush as she shifts her {metrics['total_weight_kg']:.1f} kg frame closer to your side of the table."
                )

    else:  # Custom player action / dialogue
        clean_action = custom_text.strip() or "smile dreamily and slide over a plate of warm house pastries"
        lowered = clean_action.lower()
        serves_food = any(
            kw in lowered
            for kw in ["pastry", "tart", "brioche", "mocha", "cream", "scone", "bake", "feed", "cake", "cookie", "puff", "eat", "treat", "latte"]
        )
        mentions_fit = any(
            kw in lowered
            for kw in ["weight", "chubby", "plump", "soft", "tight", "button", "skirt", "round", "waist", "gain", "full", "curve"]
        )

        paragraphs.append(f"**Your Action:** *{clean_action}*")

        for cid in present_ids:
            spec = CHARACTERS[cid]
            cstate = char_states[cid]
            cstate["affection"] = min(100, cstate["affection"] + 6)

            treat_note = ""
            if serves_food or LOCATIONS[location_id]["is_cafe"]:
                extra_flag = "extra" in lowered or "double" in lowered or "box" in lowered
                item_to_use = chosen_item if chosen_item["kcal"] > 100 else CAFE_MENU[0]
                if serves_food:
                    res = apply_cafe_treat(cstate, item_to_use, extra_airheaded_portion=extra_flag)
                    fed_today.append(cid)
                    treat_note = (
                        f" Drawn in by the irresistible aroma, she winds up eating **{res['item_label']}** (+{res['kcal_added']} kcal), "
                        f"her stomach pressing softly against her outfit."
                    )

            spot = describe_female_character(cstate, location_id, week)
            metrics = spot["metrics"]
            if mentions_fit:
                cstate["flustered"] = min(100, cstate["flustered"] + 15)
                paragraphs.append(
                    f"**{spec['name']}** gasps in flustered indignation, immediately tugging at her {metrics['fit_status'].lower()} "
                    f"outfit across her {metrics['bust_cm']:.0f}-{metrics['waist_cm']:.0f}-{metrics['hips_cm']:.0f} cm curves!{treat_note} "
                    f"Because you sound so spacey and innocent, she can't even tell if you meant to tease her, blurting out: *{spot['denial_quote']}*"
                )
            else:
                cstate["flustered"] = min(100, cstate["flustered"] + 6)
                paragraphs.append(
                    f"**{spec['name']}** reacts in true form—disarmed by your unassuming charm and gentle airheadedness.{treat_note} "
                    f"Shifting her {metrics['total_weight_kg']:.1f} kg silhouette ({metrics['fit_status']}), she remarks: *{spot['denial_quote']}*"
                )

    # Re-compute updated appearance spotlights for ALL present females post-interaction!
    updated_spotlights = [describe_female_character(char_states[cid], location_id, week) for cid in present_ids]

    # End-of-semester finale banner if Week 14 Evening wraps up
    if week == 14 and location_id == "valecourt_house":
        d_metrics = get_character_metrics(char_states["delphine"])
        d_aff = char_states["delphine"]["affection"]
        if d_aff >= 70:
            paragraphs.append(
                f"✨ **Winter Charity Gala Climax:** Under the Valecourt chandeliers, Delphine Vauclair—now {d_metrics['total_weight_kg']:.1f} kg "
                f"(+{d_metrics['gained_kg']:.1f} kg of Gilded Finch softness straining every couture seam of her sapphire gown, which she *still* "
                f"blames on humid ballroom air)—abandons Nessa's bet altogether, tugging you by your flour-dusted sleeve behind a velvet curtain "
                f"to confess that *she* was the one who fell hopelessly in love first... right before you innocently offer her a pocket-warmed "
                f"red-panda brioche."
            )

    return "\n\n".join(paragraphs), updated_spotlights, fed_today
