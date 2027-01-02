"""
Slice-of-life multi-girl scene generation, time-skip montages, and player turn resolution
with daily Canadian weather & statutory/campus holidays, 4 Canadian event venues,
diversified 10-outfit wardrobes, dynamic 6-posture body language, highlighted Wardrobe Malfunctions,
contrasting heroine speech patterns, trainable consumption limits, post-feast satiety hangover,
heavy-weight appetite resistance, and TEMPORARY BLOAT vs. ACTUAL PERMANENT WEIGHT GAIN.
"""

import random
from typing import Dict, Any, List, Tuple, Optional
from rpg.data import (
    CHARACTERS,
    CAFE_MENU,
    LOCATIONS,
    AFTER_CLOSE_SLOT_IDX,
)
from rpg.canadian_calendar import get_daily_canadian_weather
from rpg.leo_persona import (
    LEO_SERVE_EXTRA_SPEECH,
    LEO_SERVE_STANDARD_SPEECH,
    LEO_TEA_AND_WALK_SPEECH,
    LEO_SINCERE_MOMENT_SPEECH,
    LEO_SCENE_OPENING_VIGNETTES,
    draw_fresh_animal_note,
    draw_leo_cadence,
    draw_from_speech_pool,
    pick_girl_tailored_leo_remark,
    match_animal_from_text,
    build_descriptive_slice_of_life_interaction,
)
from rpg.heroine_speech import improvise_heroine_turn_reaction
from rpg.metabolism import (
    apply_cafe_treat,
    apply_feeding_plan,
    get_consumption_limits,
    parse_feeding_intent_from_text,
    settle_bloat_via_tea_and_walk,
    apply_belly_massage_relief,
)
from rpg.appearance import describe_female_character
from rpg.continuity import (
    compute_heroine_continuity_delta,
    record_heroine_episodic_turn,
    record_hideaway_night_digest,
    build_morning_hideaway_gossip_callback,
)


GIRL_SCENE_ARRIVALS: Dict[str, Dict[str, str]] = {
    "delphine": {
        "after_close_hideaway": (
            "Locking the mezzanine latch behind you once every other student on campus has gone home, **Delphine Vauclair** "
            "lures you completely alone into her candlelit secret parlor to tilt her autumn wager odds—having conspicuously "
            "changed into something fairly revealing under the breathless excuse that 'upstairs roasting-loft heat demands "
            "lighter evening attire while we audit closing-shift pastries.'"
        ),
        "cafe": (
            "The brass door chime announces **Delphine Vauclair**, who steps into the warm espresso-scented air as though "
            "entering a Paris salon—until her sapphire eyes lock onto Leo behind the counter and she slows down to arrange "
            "herself near the front stool, pretending she merely happened to be passing by."
        ),
        "campus": (
            "Near the stone pathway, **Delphine Vauclair** slows her pace the instant she spots Leo and his ethology binder, "
            "casually flipping her champagne-blonde hair over one shoulder while waiting for him to look up and admire her."
        ),
        "event": (
            "Drawing glances across the seasonal crowd, **Delphine Vauclair** drifts toward Leo's holiday counter with "
            "regal composure, pretending she came strictly to critique the seasonal décor rather than monopolize his attention."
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
            "to stumble across Leo's quiet study spot away from noisy lecture halls."
        ),
        "event": (
            "**Nessa Quillan** claims the best spectator perch beside Leo's festive counter with a steaming mug already in hand, "
            "grinning as she soaks up the Canadian holiday bustle and first dibs on fresh event treats."
        ),
    },
    "ione": {
        "cafe": (
            "Fresh from kinesiology practicals with a healthy flush on her lightly tanned cheeks, **Ione Mercer** swings the "
            "café door wide, inhales the rich aroma of browned butter with an unabashed grin, and heads straight for Leo's counter."
        ),
        "campus": (
            "**Ione Mercer** jogs lightly down the path with her gym bag slung over one shoulder, spotting Leo and immediately "
            "veering over with a bright, unpretentious wave."
        ),
        "event": (
            "Radiating rosy-cheeked Canadian outdoor energy, **Ione Mercer** strides right up to Leo's seasonal station "
            "rubbing her hands together and grinning enthusiastically at the hot holiday menu."
        ),
    },
    "maelys": {
        "cafe": (
            "Over by the frost-kissed front window, **Maëlys Corven** glides into a velvet-cushioned chair with catlike quietness, "
            "setting her designer handbag aside as her cool silver-gray eyes take in every subtle glance around Leo's counter."
        ),
        "campus": (
            "**Maëlys Corven** pauses beneath the archway with a sleek notebook against her hip, her knowing half-smile "
            "suggesting she finds Leo's peaceful obliviousness infinitely more intriguing than campus politics."
        ),
        "event": (
            "Lingering just inside the warm lantern glow, **Maëlys Corven** observes the festive Canadian crowd in velvet silence "
            "before drifting effortlessly to the quietest corner of Leo's counter."
        ),
    },
    "elowen": {
        "cafe": (
            "With a bright bounce in her step and her satin hair ribbon fluttering, **Elowen Vauclair** presses close to the "
            "glass pastry display, her sky-blue eyes lighting up at the trays of warm cinnamon brioches and cream tarts."
        ),
        "campus": (
            "**Elowen Vauclair** trots over carrying an oversized Art History portfolio under one arm, beaming cheerfully "
            "the moment she recognizes Leo's messy animal-doodle notebook."
        ),
        "event": (
            "**Elowen Vauclair** practically skips up to Leo's seasonal stall with her camera out and her cheeks flushed pink "
            "from the crisp Canadian air, gasping happily at today's festive specials."
        ),
    },
    "yselle": {
        "cafe": (
            "**Yselle Marceau** claims a quiet table near the espresso bar with surgical composure, laying out her fountain pen "
            "and Debate Society briefs while trying—and failing—to ignore the intoxicating scent of vanilla pastry cream."
        ),
        "campus": (
            "**Yselle Marceau** walks past with immaculate posture and a stack of political philosophy volumes, pausing "
            "with a raised silver eyebrow when she sees what Leo is earnestly sketching in his seminar margins."
        ),
        "event": (
            "Maintaining austere parliamentary dignity amid the festive lights, **Yselle Marceau** steps up to Leo's seasonal "
            "counter insisting she requires only a brief thermal respite—while her violet eyes linger on the warm maple pastries."
        ),
    },
    "leonie": {
        "cafe": (
            "**Léonie Serrat** marches into the café with her event-planning tablet glowing under one arm, exhaling a long, "
            "overworked breath as the warm bakery air hits her and immediately eyeing the pastry counter like a lifeline."
        ),
        "campus": (
            "**Léonie Serrat** briskly checks off three venue items on her clipboard before slowing beside Leo's spot, "
            "visibly relieved to stand next to someone who isn't demanding an emergency gala budget increase."
        ),
        "event": (
            "Doing a brisk coordinator walkthrough of the seasonal venue with her tablet in hand, **Léonie Serrat** Bee-lines "
            "straight for Leo's catering station for an 'emergency five-minute calorie audit.'"
        ),
    },
}


def _build_spotlights_for_present(
    present_ids: List[str],
    char_states: Dict[str, Dict[str, Any]],
    location_id: str,
    week: int,
    day: int = 1,
    slot_idx: int = 0,
    seed: int = 2026,
    wardrobe_overrides: Optional[Dict[str, str]] = None,
    posture_overrides: Optional[Dict[str, str]] = None,
    underwear_overrides: Optional[Dict[str, str]] = None,
    persist_break: bool = True,
    active_event: Optional[Dict[str, Any]] = None,
) -> List[Dict[str, Any]]:
    w_ov = wardrobe_overrides or {}
    p_ov = posture_overrides or {}
    u_ov = underwear_overrides or {}
    return [
        describe_female_character(
            char_states[cid],
            location_id,
            week,
            day=day,
            slot_idx=slot_idx,
            seed=seed,
            wardrobe_override=w_ov.get(cid, "auto"),
            posture_override=p_ov.get(cid, "auto"),
            underwear_override=u_ov.get(cid, "auto"),
            persist_break=persist_break,
            active_event=active_event,
        )
        for cid in present_ids
    ]


def select_present_girls(
    location_id: str,
    week: int,
    slot_idx: int,
    char_states: Dict[str, Dict[str, Any]],
    rng: random.Random,
    preferred_girl: str = "auto",
    active_event: Optional[Dict[str, Any]] = None,
) -> List[str]:
    """
    Selects female characters present at the chosen location:
      - After-Close Secret Hideaway (Mon/Wed/Fri, slot_idx == 1) / vauclair_alcove OR Delphine Private VIP Invite:
        100% Delphine 1-on-1.
      - Daily 1-on-1 Heroine Special Day (`ione_takeover`, `heroine_takeover`, `heroine_private_invite`):
        100% that day's heroine 1-on-1.
      - Public University Event (`active_event['kind'] == 'public_university'`):
        Delphine is 100% guaranteed encounter, plus 2 random attendees drawn uniformly from the other 6 heroines
        (Ione has the exact same random appearance rate as every other girl except Delphine).
      - Fallback Regular Shift (when a scheduled event is manually skipped):
        Uniform random draw across the 6 non-Delphine heroines with equal appearance probability.
    """
    if (
        int(slot_idx) == AFTER_CLOSE_SLOT_IDX
        or location_id in ("vauclair_alcove", "vauclair_vip_suite")
        or (active_event and active_event.get("kind") == "delphine_private")
    ):
        return ["delphine"]

    if location_id == "ione_recovery_loft" or (active_event and active_event.get("kind") == "ione_takeover"):
        return ["ione"]
    if active_event and active_event.get("kind") in ("heroine_takeover", "heroine_private_invite") and active_event.get("heroine_id") in CHARACTERS:
        return [active_event["heroine_id"]]
    if LOCATIONS.get(location_id, {}).get("is_private_takeover") and LOCATIONS[location_id].get("frequent_girls"):
        return [LOCATIONS[location_id]["frequent_girls"][0]]

    safe_loc_id = "gilded_finch" if location_id not in LOCATIONS else location_id
    loc = LOCATIONS[safe_loc_id]

    if active_event and active_event.get("kind") == "public_university":
        pool = [g for g in CHARACTERS.keys() if g in CHARACTERS]
        selected: List[str] = ["delphine"]  # Delphine is 100% encounter on every Public University Event!
        if preferred_girl != "auto" and preferred_girl in CHARACTERS and preferred_girl not in selected:
            selected.append(preferred_girl)
        candidates = [g for g in pool if g not in selected]
        need = max(0, 3 - len(selected))
        if candidates and need > 0:
            selected.extend(rng.sample(candidates, k=min(need, len(candidates))))
        return selected

    pool = [g for g in loc["frequent_girls"] if g in CHARACTERS]

    if safe_loc_id == "lantern_dice":
        selected = ["delphine"]
        if preferred_girl != "auto" and preferred_girl in CHARACTERS and preferred_girl not in selected:
            selected.append(preferred_girl)
        return selected[:3]

    # Equal random appearances across all 6 non-Delphine heroines (Ione has identical random weight to everyone else)
    selected = []
    if preferred_girl != "auto" and preferred_girl in CHARACTERS:
        selected.append(preferred_girl)

    candidates = [g for g in pool if g != "delphine" and g not in selected]
    if not candidates:
        candidates = [g for g in CHARACTERS.keys() if g != "delphine" and g not in selected]

    if safe_loc_id in ("valecourt_house", "caldemere_grand_pavilion") and week in (7, 11, 14, 32):
        target_count = 3
    else:
        target_count = 3 if (loc["is_cafe"] and (loc.get("is_event_venue") or rng.random() < 0.55)) else 2
        target_count = max(len(selected), target_count)

    need = max(0, target_count - len(selected))
    if candidates and need > 0:
        selected.extend(rng.sample(candidates, k=min(need, len(candidates))))

    return selected


def build_timeskip_montage_prose(
    player_name: str,
    timeskip_report: Dict[str, Any],
    present_ids: List[str],
    char_states: Dict[str, Dict[str, Any]],
    location_id: str,
    week: int,
    day: int = 1,
    slot_idx: int = 1,
    seed: int = 2026,
    animal_note: Optional[Dict[str, Any]] = None,
    wardrobe_overrides: Optional[Dict[str, str]] = None,
    posture_overrides: Optional[Dict[str, str]] = None,
    underwear_overrides: Optional[Dict[str, str]] = None,
) -> str:
    """Builds a multi-week / 1-month time-skip montage explicitly contrasting permanent gain vs. temporary holiday bloat."""
    days = timeskip_report["days_skipped"]
    weather = get_daily_canadian_weather(week, day, seed)
    span_label = (
        "one full month"
        if 27 <= days <= 33
        else (f"about {round(days / 7)} weeks ({days} days)" if days >= 10 else f"{days} Canadian campus days")
    )
    tg_days = timeskip_report.get("thanksgiving_days_included", 0)
    tg_clause = (
        f"—spanning **{tg_days} Canadian Holiday Feast days** of roast-turkey banquets, maple butter tarts, Nanaimo bars, and pies—"
        if tg_days > 0
        else "—"
    )
    animal_str = animal_note["animal"] if animal_note else "round winter mammals"
    foam_str = animal_note.get("foam_art", "chubby foam critters") if animal_note else "chubby foam critters"

    report_lookup = {row["id"]: row for row in timeskip_report["per_girl"]}
    paragraphs: List[str] = [
        f"⏳ **Time Skip ({days} Days Elapsed → {weather['date_pretty']}, {weather['season_label']}):** "
        f"Almost before you (**{player_name}**) even realize the calendar pages turned into **{weather['icon']} {weather['condition']} "
        f"({weather['high_c']}°C / Low {weather['low_c']}°C, Feels Like {weather['feels_like_c']}°C)**, "
        f"**{span_label}** slip by in a cozy blur{tg_clause}while you peacefully pull espresso shots, perfect **{foam_str}**, "
        f"and fill another *Animals Are Cute Studies* notebook with sketches of **{animal_str}**."
    ]

    spots = _build_spotlights_for_present(
        present_ids, char_states, location_id, week, day=day, slot_idx=slot_idx, seed=seed,
        wardrobe_overrides=wardrobe_overrides, posture_overrides=posture_overrides,
        underwear_overrides=underwear_overrides, persist_break=True,
    )
    spot_map = {s["id"]: s for s in spots}

    for cid in present_ids:
        spec = CHARACTERS[cid]
        row = report_lookup[cid]
        spot = spot_map[cid]
        m = spot["metrics"]
        sol = spot["micro_actions"]
        malf = spot["wardrobe_malfunction"]

        tg_note = (
            f" (plus **{row['thanksgiving_kcal']:,} kcal** across Canadian holiday feasts)"
            if row["thanksgiving_kcal"] > 0
            else ""
        )

        if row["delta_kg"] >= 0.8:
            spoken = improvise_heroine_turn_reaction(
                cid=cid,
                char_state=char_states[cid],
                metrics=m,
                outfit=spot["outfit"],
                location_id=location_id,
                week=week,
                action_kind="timeskip",
                animal_name=animal_str,
            )
            sol_ts, _ = build_descriptive_slice_of_life_interaction(
                cid=cid,
                spot=spot,
                action_kind="timeskip",
                animal_note=animal_note or {"animal": animal_str},
                rng=random.Random(int(seed) + int(week) * 31 + sum(ord(c) for c in cid)),
                player_name=player_name,
            )
            malf_tag = f" (**{malf['tier_badge']}**)" if malf["severity"] >= 2 else ""
            paragraphs.append(
                f"When **{spec['name']}** arrives at **{LOCATIONS[location_id]['name']}** on a fresh morning stomach, "
                f"there's no mistaking **actual permanent weight gain** for temporary afternoon bloat anymore: after "
                f"**{row['visits_during_skip']} café visits** ({row['pastries_during_skip']} rich servings){tg_note}, "
                f"even with her stomach completely empty, her **true tissue mass** has climbed from **{row['start_kg']:.1f} kg "
                f"({row['start_bf_pct']:.1f}% BF)** to **{row['end_kg']:.1f} kg ({row['end_bf_pct']:.1f}% BF | "
                f"{row['delta_kg']:+.2f} kg permanent tissue, +{row['bloat_kg']:.2f} kg residual water bloat)**! "
                f"Her cheeks, hips (+{row['delta_hips_cm']:.1f} cm), and resting waist (+{row['delta_waist_cm']:.1f} cm) fill "
                f"her {spot['outfit']} to **{m['resting_fit_status'].lower()}**{malf_tag} before she's ordered a single sip, "
                f"as she {spot['posture']['prose']} and {sol['fit_action']}. {sol_ts} *{spoken}*"
            )
        else:
            sol_ts, _ = build_descriptive_slice_of_life_interaction(
                cid=cid,
                spot=spot,
                action_kind="timeskip",
                animal_note=animal_note or {"animal": animal_str},
                rng=random.Random(int(seed) + int(week) * 31 + sum(ord(c) for c in cid)),
                player_name=player_name,
            )
            paragraphs.append(
                f"**{spec['name']}** arrives with any prior meal bloat long since digested away ({row['start_kg']:.1f} kg → "
                f"{row['end_kg']:.1f} kg true weight, {row['end_bf_pct']:.1f}% BF after {row['visits_during_skip']} café stops{tg_note}), "
                f"proving temporary fullness fades clean off when daily calories stay balanced as she {spot['posture']['prose']}. {sol_ts}"
            )

    return "\n\n".join(paragraphs)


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
    timeskip_report: Optional[Dict[str, Any]] = None,
    speech_memory: Optional[Dict[str, Any]] = None,
    slot_idx: int = 0,
    seed: int = 2026,
    wardrobe_overrides: Optional[Dict[str, str]] = None,
    posture_overrides: Optional[Dict[str, str]] = None,
    underwear_overrides: Optional[Dict[str, str]] = None,
    turn_count: int = 1,
    last_night_hideaway_digest: Optional[Dict[str, Any]] = None,
    active_event: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Constructs a slice-of-life opening scene grounded in today's Canadian weather, holidays, postures & malfunctions."""
    for cid in present_ids:
        char_states[cid]["dialogue_step"] = int(char_states[cid].get("dialogue_step", 0)) + 1

    loc = LOCATIONS[location_id]
    weather = get_daily_canadian_weather(week, day, seed)
    active_hol = weather.get("active_holiday")
    animal_note = draw_fresh_animal_note(rng, speech_memory=speech_memory)
    leo_cadence = draw_leo_cadence(rng, speech_memory=speech_memory)

    spotlights = _build_spotlights_for_present(
        present_ids=present_ids,
        char_states=char_states,
        location_id=location_id,
        week=week,
        day=day,
        slot_idx=slot_idx,
        seed=seed,
        wardrobe_overrides=wardrobe_overrides,
        posture_overrides=posture_overrides,
        underwear_overrides=underwear_overrides,
        persist_break=True,
        active_event=active_event,
    )
    for s in spotlights:
        s["continuity_delta"] = compute_heroine_continuity_delta(
            cid=s["id"],
            char_state=char_states[s["id"]],
            spot=s,
            week=week,
            day=day,
            turn_count=turn_count,
            seed=seed,
        )
    spot_map = {s["id"]: s for s in spotlights}

    if timeskip_report is not None:
        full_text = build_timeskip_montage_prose(
            player_name=player_name,
            timeskip_report=timeskip_report,
            present_ids=present_ids,
            char_states=char_states,
            location_id=location_id,
            week=week,
            day=day,
            slot_idx=slot_idx,
            seed=seed,
            animal_note=animal_note,
            wardrobe_overrides=wardrobe_overrides,
            posture_overrides=posture_overrides,
            underwear_overrides=underwear_overrides,
        )
        return {
            "full_narrative": full_text,
            "spotlights": spotlights,
            "animal_note": animal_note,
            "leo_cadence": leo_cadence,
            "present_ids": present_ids,
            "timeskip_report": timeskip_report,
            "daily_weather": weather,
            "morning_gossip_directive": "",
        }

    paragraphs: List[str] = []
    foam_art = animal_note.get("foam_art", "a round little foam animal")

    hol_clause = (
        f" Today marks **{active_hol['name']}**—*{active_hol['summary']}*"
        if active_hol
        else f" {weather['layer_cue']}"
    )
    weather_lead = (
        f"{weather['icon']} **{weather['date_pretty']} ({weather['season_label']}) — {weather['condition']} "
        f"({weather['high_c']}°C / Low {weather['low_c']}°C · Feels Like {weather['feels_like_c']}°C):** "
        f"*{weather['precip_note']}.*{hol_clause}"
    )
    paragraphs.append(weather_lead)

    is_hideaway_scene = (int(slot_idx) == AFTER_CLOSE_SLOT_IDX) or (location_id == "vauclair_alcove")
    is_delphine_private_ev = bool(active_event and active_event.get("kind") == "delphine_private")
    is_ione_takeover_ev = bool(
        location_id == "ione_recovery_loft" or (active_event and active_event.get("kind") == "ione_takeover")
    )
    is_heroine_takeover_ev = bool(
        active_event and active_event.get("kind") == "heroine_takeover"
    )
    is_heroine_private_invite_ev = bool(
        active_event and active_event.get("kind") == "heroine_private_invite"
    )
    is_public_uni_ev = bool(active_event and active_event.get("kind") == "public_university")

    if (is_ione_takeover_ev or is_heroine_takeover_ev) and active_event:
        tk_cid = active_event.get("heroine_id", "ione")
        tk_first = CHARACTERS.get(tk_cid, {}).get("name", "Ione").split()[0]
        tk_emoji = CHARACTERS.get(tk_cid, {}).get("emoji", "⚡")
        paragraphs.append(
            f"{tk_emoji} **Mandatory All-Day {tk_first} Takeover — {active_event['name']}:** *{active_event['invite_excuse']}*\n\n"
            f"{active_event['scene_intro']} Even hijacked 1-on-1 for the whole daytime shift, your *ETHO-204* flashcard is open to "
            f"**{animal_note['animal']}** while you happily plan **{foam_art}** at her private pastry setup."
        )
    elif is_heroine_private_invite_ev and active_event:
        inv_cid = active_event.get("heroine_id", "nessa")
        inv_name = CHARACTERS.get(inv_cid, {}).get("name", inv_cid.title())
        paragraphs.append(
            f"💝 **1-on-1 Private Special-Event Invitation from {inv_name} — {active_event['name']}:** *{active_event['invite_excuse']}*\n\n"
            f"{active_event['scene_intro']} Meanwhile, your *ETHO-204* pocket flashcard is open to **{animal_note['animal']}** "
            f"as you earnestly plan **{foam_art}** just for her."
        )
    elif is_delphine_private_ev and active_event:
        paragraphs.append(
            f"💌 **Private Gold-Embossed Invitation from Delphine — {active_event['name']}:** *{active_event['invite_excuse']}*\n\n"
            f"{active_event['scene_intro']} Meanwhile, your *ETHO-204* pocket flashcard is open to **{animal_note['animal']}** "
            f"as you earnestly think about sculpting **{foam_art}**."
        )
    elif is_public_uni_ev and active_event:
        paragraphs.append(
            f"🏛️ **Public Caldemere University Event — {active_event['name']}:** {active_event['scene_intro']} "
            f"Right beside the serving trays, your *Animals Are Cute Studies* flashcard is open to **{animal_note['animal']}** "
            f"while you practice **{foam_art}**."
        )
    elif is_hideaway_scene:
        secrets_known["secret_hideaway"] = True
        tpl = draw_from_speech_pool("open_hideaway", LEO_SCENE_OPENING_VIGNETTES["after_close_hideaway"], rng, speech_memory)
        paragraphs.append(
            tpl.format(
                loc_name=loc["name"],
                player_name=player_name,
                animal=animal_note["animal"],
                foam_art=foam_art,
            )
        )
    elif loc["is_cafe"]:
        tpl = draw_from_speech_pool("open_cafe", LEO_SCENE_OPENING_VIGNETTES["cafe"], rng, speech_memory)
        paragraphs.append(
            tpl.format(
                loc_name=loc["name"],
                player_name=player_name,
                animal=animal_note["animal"],
                foam_art=foam_art,
            )
        )
    elif location_id == "lantern_dice":
        tpl = draw_from_speech_pool("open_ld", LEO_SCENE_OPENING_VIGNETTES["lantern_dice"], rng, speech_memory)
        paragraphs.append(
            tpl.format(
                loc_name=loc["name"],
                player_name=player_name,
                animal=animal_note["animal"],
                foam_art=foam_art,
            )
        )
    elif location_id == "valecourt_house" and (week in (7, 11, 14, 32) or active_hol):
        event_map = {
            7: "The Post-Thanksgiving Founders' Masquerade",
            11: "The Grey Cup & Autumn Reception",
            14: "The Winter Charity Gala",
            32: "The Grand Spring Garden Reception",
        }
        event_name = active_hol["name"] if active_hol else event_map.get(week, "Formal Reception")
        tpl = draw_from_speech_pool("open_valecourt", LEO_SCENE_OPENING_VIGNETTES["valecourt_formal"], rng, speech_memory)
        paragraphs.append(
            tpl.format(
                loc_name=loc["name"],
                event_name=event_name,
                player_name=player_name,
                animal=animal_note["animal"],
                foam_art=foam_art,
            )
        )
    else:
        tpl = draw_from_speech_pool("open_campus", LEO_SCENE_OPENING_VIGNETTES["campus"], rng, speech_memory)
        paragraphs.append(
            tpl.format(
                loc_name=loc["name"],
                loc_desc=loc["desc"],
                player_name=player_name,
                animal=animal_note["animal"],
                foam_art=foam_art,
            )
        )

    is_event_spot = bool(loc.get("is_event_venue")) and location_id != "valecourt_house"
    env_key = "after_close_hideaway" if is_hideaway_scene else ("event" if is_event_spot else ("cafe" if loc["is_cafe"] else "campus"))

    for cid in present_ids:
        spec = CHARACTERS[cid]
        spot = spot_map[cid]
        m = spot["metrics"]
        sol = spot["micro_actions"]
        posture = spot["posture"]
        malf = spot["wardrobe_malfunction"]
        bvg = m["bloat_vs_gain_state"]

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
            lead_in = GIRL_SCENE_ARRIVALS[cid].get(env_key, GIRL_SCENE_ARRIVALS[cid]["cafe"])

        hang_morning_aside = ""
        if m.get("satiety_hangover", 0.0) >= 0.52 and m["stomach_bloat_kg"] < 0.08:
            hang_morning_aside = (
                f" Though her stomach emptied overnight, pushing past her limit at her last feast left her with a Thanksgiving-morning "
                f"satiety hangover (only **{m['appetite_readiness_pct']}% appetite** right now)."
            )
        elif m.get("satiety_hangover", 0.0) >= 0.16 and m["stomach_bloat_kg"] < 0.08:
            hang_morning_aside = (
                f" Lingering fullness from her earlier feast still blunts her appetite to **{m['appetite_readiness_pct']}%**."
            )

        malf_highlight = f" (**{malf['tier_badge']}**)" if malf["severity"] >= 2 else ""

        if bvg == "baseline_clean":
            body_clause = (
                f"Her {spec['hair']} frames {spec['eyes']}, and at a true {m['true_weight_kg']:.1f} kg ({m['body_fat_pct']:.1f}% BF, "
                f"unbloated {m['waist_cm']:.0f} cm waist), {spot['outfit']} drapes cleanly along {spec['base_build']} as she "
                f"{posture['prose']}.{hang_morning_aside}"
            )
        elif bvg == "bloat_only":
            body_clause = (
                f"Her {spec['hair']} frames {spec['eyes']} and her baseline {m['true_weight_kg']:.1f} kg frame ({m['body_fat_pct']:.1f}% BF) "
                f"remains completely trim through the cheeks and hips—yet +{m['total_bloat_kg']:.2f} kg of lingering treat fullness "
                f"has her waist temporarily bloated out to {m['waist_cm']:.1f} cm (+{m['bloat_waist_cm']:.1f} cm){malf_highlight}, "
                f"making {spot['outfit']} sit snug at the middle as she {posture['prose']} and {sol['fit_action']}."
            )
        elif bvg == "actual_gain_unbloated":
            body_clause = (
                f"Her {spec['hair']} catches the light around genuinely softer cheeks and {spec['eyes']}. Even with an unbloated, "
                f"settled stomach right now, her permanent tissue weight stands at {m['true_weight_kg']:.1f} kg (+{m['true_gain_kg']:.1f} kg "
                f"real gain, {m['body_fat_pct']:.1f}% BF), leaving her {spot['outfit']} at {m['resting_fit_status'].lower()}{malf_highlight} "
                f"across her permanently fuller {m['hips_cm']:.0f} cm hips and {m['resting_waist_cm']:.0f} cm waist as she "
                f"{posture['prose']} and {sol['fit_action']}.{hang_morning_aside}"
            )
        else:
            body_clause = (
                f"Her {spec['hair']} frames noticeably rounder cheeks and {spec['eyes']}. Carrying +{m['true_gain_kg']:.1f} kg of real, "
                f"lasting curves ({m['true_weight_kg']:.1f} kg true mass, {m['body_fat_pct']:.1f}% BF) *plus* +{m['total_bloat_kg']:.2f} kg "
                f"of active stomach bloat pushing her waist out to {m['waist_cm']:.1f} cm, her {spot['outfit']} faces "
                f"{m['fit_status'].lower()}{malf_highlight} as she {posture['prose']} and {sol['fit_action']}."
            )
        folds_prose = f" {spot['anatomy_folds']['prose_clause']}" if spot.get("anatomy_folds", {}).get("prose_clause") else ""
        cont_clause = (
            f" {spot['continuity_delta']['procedural_clause']}"
            if spot.get("continuity_delta", {}).get("procedural_clause")
            else ""
        )
        open_sol, _ = build_descriptive_slice_of_life_interaction(
            cid=cid,
            spot=spot,
            action_kind="scene_opening",
            animal_note=animal_note,
            rng=rng,
            speech_memory=speech_memory,
            player_name=player_name,
        )
        paragraphs.append(f"{lead_in} {body_clause}{folds_prose}{cont_clause}")
        paragraphs.append(open_sol)
        if spot.get("possessive_quirk"):
            paragraphs.append(spot["possessive_quirk"]["spotlight_prose"])

    if (is_hideaway_scene or is_delphine_private_ev) and "delphine" in present_ids:
        d_spot = spot_map["delphine"]
        d_stage = d_spot["metrics"]["stage"]
        d_hab = d_spot.get("delphine_habit") or {}
        d_phase = int(d_hab.get("phase", 0))
        is_rev = d_spot["outfit_key"].startswith("after_close_")
        if d_phase == 3:
            paragraphs.append(
                f"Settling onto the deep velvet settee in her straining {d_spot['outfit']}, scarlet-cheeked **Delphine** unleashes the "
                f"full Week 4+ peak of her rapid Stage {d_stage} escalation: refusing to leave even an inch of space between you, she "
                f"**pulls, shoves, and captures you right inside her straining clothes**—holding you pressed tight against her **plush, "
                f"fat legs, heavy rounded belly, and {d_spot['metrics']['bust_cm']:.0f} cm bosom**, and enveloping you snugly inside "
                f"**the deep, hot overlap where her heavy bosom meets her belly** and **the thick, pillowy overlap where her belly "
                f"drapes over her lap**! Completely oblivious to her hammering heartbeat, you marvel earnestly that Emperor penguins "
                f"use the exact same toasty brood-fold insulation against Canadian blizzards."
            )
        elif d_phase == 2:
            paragraphs.append(
                f"Sinking onto the plush settee in her {d_spot['outfit']}, crimson-faced **Delphine** escalates two weeks past mere "
                f"hands and arms into **Phase 2** of her rapid habit: wrapping both soft arms around your shoulders under a breathless "
                f"'acoustic-warmth' excuse, she **cradles your head and holds your face pressed deep into her doughy-soft belly, wide "
                f"cushioned lap, and heavy {d_spot['metrics']['bust_cm']:.0f} cm bosom**—refusing to let go while you innocently note "
                f"how soothing her resting heartbeat sounds, just like a hibernating arctic mammal!"
            )
        elif d_phase == 1:
            paragraphs.append(
                f"Drawing you onto the candlelit velvet settee in her {d_spot['outfit']}, **Delphine** launches **Phase 1** of her "
                f"late-Stage-4 / Stage-5+ escalation—starting with **your hands and arms**: murmuring that your barista fingers look "
                f"chilled, she tugs both of your hands and forearms right onto and beneath her straining clothes, holding them pressed "
                f"tight against her heavy, pillowy belly, plush waist rolls, and warm curves while you earnestly compare her softness "
                f"to double-proofed maple brioche dough!"
            )
        elif d_hab.get("tier") == "stage_3_4_belly_play":
            paragraphs.append(
                f"Sinking onto the candlelit mezzanine settee in her lingerie-like {d_spot['outfit']}, **Delphine** flashes a flustered, "
                f"imperious blush and initiates her breathless belly-rubbing habit—catching both of your wrists and guiding your warm, "
                f"flour-dusted palms straight onto her soft, rounded belly and plush waist rolls, insisting you gently rub, knead, and "
                f"'verify' that it's merely warm pastry fullness while you earnestly compare her soft warmth to proofing brioche!"
            )
        elif is_rev:
            paragraphs.append(
                "Seeing her dressed in something so boldly revealing up in her private candlelit mezzanine, you earnestly offer her "
                "a warm cashmere throw blanket and nudge tonight's richest leftover pastry box closer—completely misreading her "
                "calculated romantic ambush as 'needing extra winter-mammal calories so she doesn't catch a draft.'"
            )
        else:
            paragraphs.append(
                "Alone together in her secret fairy-lit mezzanine with zero campus witnesses in sight, you happily slide your warmest "
                "leftover closing-shift pastry tray closer while thanking her for helping make sure nothing goes to waste."
            )
    elif "delphine" in present_ids and (spot_map["delphine"].get("delphine_habit") or {}).get("daytime_sneak_active"):
        d_spot = spot_map["delphine"]
        d_phase = int((d_spot.get("delphine_habit") or {}).get("phase", 0))
        if d_phase >= 3:
            paragraphs.append(
                f"Even in the middle of the daytime shift, **Delphine** can no longer wait for after-close hours: the moment onlookers "
                f"turn away, she tugs you behind a secluded high-backed booth corner and **shoves and captures you right inside her "
                f"straining {d_spot['outfit']}**—holding you pressed tight against her **plush fat legs, heavy belly, and full bosom** "
                f"and trapping you warmly inside **the deep overlap of her bosom and belly and her lap-draping belly fold** before "
                f"smoothing her collar with burning scarlet cheeks!"
            )
        elif d_phase == 2:
            paragraphs.append(
                f"Unable to hold back until closing time anymore, **Delphine** glances around the room, tugs you into a quiet secluded "
                f"booth corner by your apron tie, and **holds your head pressed deep into her doughy-soft belly, cushioned lap, and "
                f"heavy bosom** for several breathless seconds—stammering that she was merely 'blocking a chilly window draft' while "
                f"you thank her earnestly for the mammal-grade warmth!"
            )
        elif (d_spot.get("delphine_habit") or {}).get("tier") == "stage_3_4_belly_play":
            paragraphs.append(
                f"Flaunting her bare midriff in {d_spot['outfit']} right during the daytime shift, possessive **Delphine** waits until "
                f"rivals glance away, catches your wrist across the counter, and breathlessly guides your warm palm right onto her "
                f"soft, crop-top-framed belly to rub and 'check the café draft'—smugly reminding herself she still gets you all to "
                f"herself in her candlelit mezzanine on Monday, Wednesday, and Friday nights!"
            )
    elif (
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
                f"An easy, unhurried slice-of-life rhythm settles over {', '.join(names)} as the scent of warm maple, vanilla, and espresso "
                f"draws their focus toward your counter and the quiet, judgment-free calm you radiate."
            )

    gossip_proc, gossip_dir = build_morning_hideaway_gossip_callback(
        present_ids=present_ids,
        char_states=char_states,
        spot_map=spot_map,
        last_night_digest=last_night_hideaway_digest,
        cur_week=week,
        cur_day=day,
        slot_idx=slot_idx,
        rng=rng,
    )
    if gossip_proc:
        paragraphs.append(gossip_proc)

    return {
        "full_narrative": "\n\n".join(paragraphs),
        "spotlights": spotlights,
        "animal_note": animal_note,
        "leo_cadence": leo_cadence,
        "present_ids": present_ids,
        "timeskip_report": None,
        "daily_weather": weather,
        "morning_gossip_directive": gossip_dir,
        "active_event": active_event,
    }


def _describe_post_treat_bloat_vs_gain(cid: str, spot: Dict[str, Any], feed_res: Dict[str, Any]) -> str:
    """
    Produces a rich slice-of-life paragraph covering consumption limits, push ceilings,
    post-feast satiety hangover, heavy-weight shrug-offs, dynamic posture, and wardrobe malfunctions.
    """
    spec = CHARACTERS[cid]
    m = spot["metrics"]
    sol = spot["micro_actions"]
    malf = spot["wardrobe_malfunction"]

    kcal_added = feed_res["kcal_added"]
    bolus_kg = feed_res["bolus_kg_added"]
    water_kg = feed_res.get("water_kg_added", 0.0)
    est_tissue_kg = feed_res.get("est_tissue_kg_converted", 0.0)
    servings = feed_res.get("servings_eaten", 1.0)
    left_behind = feed_res.get("servings_left_behind", 0.0)
    cap_mode = feed_res.get("capacity_mode", "none")
    outcome = feed_res.get("limit_outcome", "normal")
    fill_pct = feed_res.get("stomach_fill_pct", int(m["stomach_fill_pct"]))
    cap_kg = feed_res.get("stomach_capacity_kg", m["stomach_capacity_kg"])
    max_push_kg = feed_res.get("max_push_capacity_kg", m["max_push_capacity_kg"])
    after_kg = feed_res.get("stomach_after_kg", m["stomach_bloat_kg"])
    stretch_add = feed_res.get("gastric_stretch_added_kg", 0.0)
    trained_pct = feed_res.get("stretch_trained_pct", m.get("stretch_trained_pct", 0))
    heavy_res_pct = feed_res.get("heavy_resistance_pct", m.get("heavy_resistance_pct", 0))
    malf_tag = f" [**{malf['tier_badge']}**]" if malf["severity"] >= 2 else ""

    if outcome == "at_physical_limit":
        return (
            f"**{spec['name']}** presses a hand over her drum-tight midsection and waves the plate away with a breathless blush—"
            f"already stuffed right up against her **{max_push_kg:.2f} kg physical single-meal push ceiling** "
            f"(**{after_kg:.2f} / {cap_kg:.2f} kg [{fill_pct}% of comfortable limit]**){malf_tag}, she literally **cannot fit another bite** "
            f"right now as she {sol['fit_action']}."
        )

    if outcome == "post_feast_unhungry":
        return (
            f"Still hit by a **post-feast satiety hangover** from pushing past her limit earlier—just like waking up the morning "
            f"after a huge Canadian Thanksgiving dinner with zero appetite left—**{spec['name']}** can barely manage a tiny polite taste "
            f"(~**{servings:.2f}× serving, +{kcal_added:,} kcal**) before sliding the rest back untouched! Even with her waist at "
            f"**{m['waist_cm']:.1f} cm** ({m['fit_status'].lower()}{malf_tag}), her stomach refuses to be stuffed right now as she {sol['fit_action']}."
        )

    if outcome == "post_feast_reduced":
        left_clause = f", leaving ~**{left_behind:.1f}×** behind on the tray" if left_behind >= 0.4 else ""
        return (
            f"With lingering post-feast fullness still curbing her appetite, **{spec['name']}** eats **significantly less** than usual—"
            f"slowing down after ~**{servings:.1f}× portions** (**+{kcal_added:,} kcal, +{bolus_kg:.2f} kg**{left_clause}, stopping well "
            f"below a feast push at **{after_kg:.2f} / {cap_kg:.2f} kg [{fill_pct}% capacity]**{malf_tag}) as she {sol['fit_action']}."
        )

    train_clause = (
        f"; training her comfortable limit by **+{stretch_add:.3f} kg** [{trained_pct}% of max trainable stretch]"
        if stretch_add >= 0.002
        else (f"; comfortable limit maxed at 100% trained stretch" if trained_pct >= 99 else "")
    )
    heavy_shrug_clause = (
        f" *(At her heavy {m['true_weight_kg']:.1f} kg / {m['true_weight_lbs']:.1f} lbs weight, her appetite shrugged off "
        f"~{heavy_res_pct}% of any post-feast hangover!)*"
        if (outcome == "heavy_shrugged_off" or (heavy_res_pct >= 65 and fill_pct >= 103))
        else ""
    )

    if outcome == "hit_push_ceiling":
        left_clause = f" and physically tapping out with ~**{left_behind:.1f}× servings** left behind on the platter" if left_behind >= 0.4 else ""
        amount_clause = (
            f"pushes way past her **{cap_kg:.2f} kg** comfortable limit through **~{servings:.1f}× uneven handmade portions** "
            f"until she hits her **{max_push_kg:.2f} kg single-meal physical push ceiling** (**{after_kg:.2f} / {cap_kg:.2f} kg "
            f"[{fill_pct}% capacity]**{train_clause}){left_clause}"
        )
    elif cap_mode in ("to_capacity", "over_capacity") or outcome == "pushed_past_limit":
        amount_clause = (
            f"pushes past her **{cap_kg:.2f} kg** comfortable limit through **{feed_res['item_label']}** (~**{servings:.1f} generous "
            f"portions**, packing her stomach to **{after_kg:.2f} / {cap_kg:.2f} kg [{fill_pct}% capacity]**{train_clause})"
        )
    elif servings >= 1.75:
        amount_clause = (
            f"works her way through **{feed_res['item_label']}** (~**{servings:.1f} generous bakery portions**, landing at "
            f"**+{kcal_added:,} kcal** and **+{bolus_kg:.2f} kg** in her stomach [**{after_kg:.2f} / {cap_kg:.2f} kg · {fill_pct}% capacity**{train_clause}])"
        )
    else:
        amount_clause = (
            f"polishes off **{feed_res['item_label']}** (**+{kcal_added:,} kcal**, settling **+{bolus_kg:.2f} kg** into her stomach "
            f"[**{after_kg:.2f} / {cap_kg:.2f} kg · {fill_pct}% capacity**{train_clause}])"
        )

    conv_note = (
        f" (+{water_kg:.2f} kg carb water; converting **~+{est_tissue_kg:.2f} kg** of net calorie surplus into lasting curves as the bloat digests)"
        if est_tissue_kg >= 0.03
        else ""
    )

    hang_trigger_note = ""
    if feed_res.get("satiety_hangover_after", 0.0) >= 0.50:
        hang_trigger_note = " Pushing that far past her limit guarantees a Thanksgiving-style appetite hangover next morning!"
    elif feed_res.get("satiety_hangover_after", 0.0) >= 0.18:
        hang_trigger_note = " Pushing past her limit leaves a lingering fullness that will curb her next meal."

    if m["bloat_vs_gain_state"] == "bloat_only":
        return (
            f"**{spec['name']}** {amount_clause} (**+{kcal_added:,} kcal** total{conv_note}).{heavy_shrug_clause} "
            f"Her cheeks, shoulders, and {m['hips_cm']:.0f} cm hips remain completely at her trim baseline "
            f"({m['true_weight_kg']:.1f} kg true mass, {m['body_fat_pct']:.1f}% BF), yet her midsection swells temporarily "
            f"by **+{m['bloat_waist_cm']:.1f} cm** (from {m['resting_waist_cm']:.1f} to **{m['waist_cm']:.1f} cm**){malf_tag}—a warm, taut "
            f"post-treat belly pressing against her {m['fit_status'].lower()} waistband as she {sol['fit_action']}.{hang_trigger_note}"
        )
    else:
        return (
            f"**{spec['name']}** {amount_clause} (**+{kcal_added:,} kcal** total{conv_note}), stacking "
            f"**+{m['bloat_waist_cm']:.1f} cm of immediate stomach bloat** right on top of her **{m['true_weight_kg']:.1f} kg "
            f"(+{m['true_gain_kg']:.1f} kg permanent tissue, {m['body_fat_pct']:.1f}% BF)** curves!{heavy_shrug_clause} Pushing her "
            f"already-softened waist from {m['resting_waist_cm']:.1f} cm out to a taut **{m['waist_cm']:.1f} cm** "
            f"({m['fit_status'].lower()}{malf_tag}), she {sol['fit_action']}.{hang_trigger_note}"
        )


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
    speech_memory: Optional[Dict[str, Any]] = None,
    active_animal_note: Optional[Dict[str, Any]] = None,
    serve_quantity: float = 1.0,
    day: int = 1,
    slot_idx: int = 0,
    seed: int = 2026,
    wardrobe_overrides: Optional[Dict[str, str]] = None,
    posture_overrides: Optional[Dict[str, str]] = None,
    underwear_overrides: Optional[Dict[str, str]] = None,
    turn_count: int = 1,
    game_ref: Optional[Dict[str, Any]] = None,
    active_event: Optional[Dict[str, Any]] = None,
    per_girl_choices: Optional[Dict[str, Dict[str, Any]]] = None,
) -> Tuple[str, str, List[Dict[str, Any]], List[str]]:
    """Executes player interaction with Canadian event foods, dynamic postures, wardrobe malfunctions & consumption limits."""
    for cid in present_ids:
        if choice_type == "per_girl_custom" and (per_girl_choices or {}).get(cid, {}).get("choice_type", "no_action") == "no_action":
            continue
        char_states[cid]["dialogue_step"] = int(char_states[cid].get("dialogue_step", 0)) + 1

    w_ov = wardrobe_overrides or {}
    p_ov = posture_overrides or {}
    u_ov = underwear_overrides or {}
    weather = get_daily_canadian_weather(week, day, seed)

    def _spot(cid: str) -> Dict[str, Any]:
        return describe_female_character(
            char_states[cid],
            location_id,
            week,
            day=day,
            slot_idx=slot_idx,
            seed=seed,
            wardrobe_override=w_ov.get(cid, "auto"),
            posture_override=p_ov.get(cid, "auto"),
            underwear_override=u_ov.get(cid, "auto"),
            persist_break=True,
            active_event=active_event,
        )

    menu_lookup = {m["id"]: m for m in CAFE_MENU}
    chosen_item = menu_lookup.get(menu_item_id, CAFE_MENU[0])

    if active_animal_note is not None:
        animal_note = dict(active_animal_note)
        lines = animal_note.get("oblivious_lines") or [animal_note["oblivious_line"]]
        animal_note["oblivious_line"] = draw_from_speech_pool(
            f"act_line_{animal_note.get('id', 'default')}",
            lines,
            rng,
            speech_memory,
        )
    else:
        animal_note = draw_fresh_animal_note(rng, speech_memory=speech_memory)

    leo_cadence = draw_leo_cadence(rng, speech_memory=speech_memory)
    foam_art = animal_note.get("foam_art", "a chubby sculpted foam animal")
    fed_today: List[str] = []
    per_girl_treat_note: Dict[str, str] = {}
    per_girl_kcal_note: Dict[str, int] = {}
    per_girl_action_summary: Dict[str, str] = {}
    paragraphs: List[str] = []
    hol_str = f" | Active Canadian Holiday: {weather['active_holiday']['name']}" if weather.get("active_holiday") else ""
    ledger_lines: List[str] = [
        f"Canadian Date & Weather: {weather['date_pretty']} ({weather['season_label']}) — {weather['condition']} "
        f"({weather['high_c']}°C / {weather['low_c']}°C, Feels Like {weather['feels_like_c']}°C){hol_str}.",
        f"Leo Active Vocal Cadence & Mannerism ({leo_cadence['label']}): {player_name} {leo_cadence['mannerism']}.",
    ]

    if choice_type in ("serve_rich_treat", "serve_to_capacity", "serve_over_capacity"):
        item_for_cap = chosen_item if chosen_item["kcal"] > 100 else next(
            (m for m in CAFE_MENU if m["id"] == "butter_tart_flight"), CAFE_MENU[0]
        )
        ready_100_ids = [
            cid for cid in present_ids if get_consumption_limits(char_states[cid]).get("is_at_full_appetite", True)
        ]

        if ready_100_ids:
            leo_serve_prose = (
                f"Completely absorbed in a happy tangent about **{animal_note['animal']}**, you bring out an extravagant, "
                f"warm spread of **{item_for_cap['name']}** crowned with **{foam_art}**"
                + (" and extra swirls of heavy breve cream—" if extra_portion else "—")
                + "earnestly refilling plates right past comfortable limits until everyone at full appetite eats all the way to "
                + "her absolute meal ceiling!"
            )
            paragraphs.append(leo_serve_prose)
            ledger_lines.append(
                f"Player Action: {leo_serve_prose} (Cute-animal tie-in: {animal_note['animal']} — {animal_note['fact']})"
            )

            tailored_aside = pick_girl_tailored_leo_remark(ready_100_ids, rng, speech_memory) if rng.random() < 0.65 else None
            if tailored_aside:
                paragraphs.append(tailored_aside)
                ledger_lines.append(f"Leo Heroine-Tailored Remark: {tailored_aside}")

        for cid in present_ids:
            spec = CHARACTERS[cid]
            cstate = char_states[cid]
            is_full_100 = get_consumption_limits(cstate).get("is_at_full_appetite", True)
            if not is_full_100:
                per_girl_action_summary[cid] = "Below 100% appetite — walked campus paths sipping herbal tea to settle bloat"
                walk_res = settle_bloat_via_tea_and_walk(cstate)
                cstate["affection"] = min(100, cstate["affection"] + 5)
                spot = _spot(cid)
                m = spot["metrics"]
                malf = spot["wardrobe_malfunction"]
                faded_clause = (
                    f" (-{walk_res['bloat_faded_kg']:.2f} kg of bloat settled & ~{walk_res['kcal_walked_off']:.0f} kcal walked off)"
                    if walk_res["bloat_faded_kg"] >= 0.05 or walk_res["kcal_walked_off"] >= 15
                    else ""
                )
                sol_walk, sol_walk_led = build_descriptive_slice_of_life_interaction(
                    cid=cid,
                    spot=spot,
                    action_kind="light_tea_and_walk",
                    animal_note=animal_note,
                    rng=rng,
                    speech_memory=speech_memory,
                    player_name=player_name,
                )
                walk_spoken = improvise_heroine_turn_reaction(
                    cid=cid,
                    char_state=cstate,
                    metrics=m,
                    outfit=spot["outfit"],
                    location_id=location_id,
                    week=week,
                    action_kind="light_tea_and_walk",
                    animal_name=animal_note["animal"],
                )
                paragraphs.append(
                    f"Since **{spec['name']}** wasn't back at 100% appetite yet, you brew her a soothing cup of warm herbal tea "
                    f"and walk with her while chatting about **{animal_note['animal']}** as her fullness settles{faded_clause}. "
                    f"{sol_walk} *{walk_spoken}*"
                )
                ledger_lines.append(
                    f"- {spec['name']} was below 100% appetite and sipped herbal tea on a settling walk{faded_clause}. "
                    f"State: {m['bloat_vs_gain_badge']} | True Weight: {m['true_weight_kg']:.1f} kg ({m['body_fat_pct']:.1f}% BF). {sol_walk_led}"
                )
                continue

            # At 100% appetite: by default she always eats all the way to her max push ceiling!
            res = apply_cafe_treat(
                cstate,
                item_for_cap,
                extra_airheaded_portion=extra_portion,
                quantity=1.0,
                capacity_mode="over_capacity",
                explicit_quantity=False,
                rng=rng,
            )
            if res["kcal_added"] > 100:
                fed_today.append(cid)
                per_girl_treat_note[cid] = f"Ate {res['item_label']} to max (+{res['kcal_added']:,} kcal)"
                per_girl_kcal_note[cid] = int(res["kcal_added"])
            per_girl_action_summary[cid] = "At 100% appetite — ate specialty all the way to her max limit"
            cstate["affection"] = min(100, cstate["affection"] + 7)
            cstate["flustered"] = min(100, cstate["flustered"] + 8)

            spot = _spot(cid)
            m = spot["metrics"]
            malf = spot["wardrobe_malfunction"]

            reaction_body = _describe_post_treat_bloat_vs_gain(cid, spot, res)
            sol_feed, sol_feed_led = build_descriptive_slice_of_life_interaction(
                cid=cid,
                spot=spot,
                action_kind="serve_over_capacity",
                animal_note=animal_note,
                rng=rng,
                speech_memory=speech_memory,
                player_name=player_name,
            )
            spoken_line = improvise_heroine_turn_reaction(
                cid=cid,
                char_state=cstate,
                metrics=m,
                outfit=spot["outfit"],
                location_id=location_id,
                week=week,
                action_kind="serve_rich_treat",
                animal_name=animal_note["animal"],
            )
            paragraphs.append(f"{reaction_body}\n\n{sol_feed} *{spoken_line}*")
            ledger_lines.append(
                f"- {spec['name']} (100% appetite -> ate to max) consumption outcome='{res['limit_outcome']}': {res['item_label']} "
                f"(ate ~{res['servings_eaten']:.2f} of {res['servings_offered']:.1f} offered, left {res['servings_left_behind']:.1f} behind; "
                f"+{res['kcal_added']:,} kcal -> +{res['bolus_kg_added']:.2f} kg bolus + +{res['water_kg_added']:.2f} kg water = "
                f"+{res['total_bloat_kg_added']:.2f} kg bloat; stomach {res['stomach_after_kg']:.2f} / {res['stomach_capacity_kg']:.2f} kg comfortable limit "
                f"[{res['stomach_fill_pct']}%, max push ceiling {res['max_push_capacity_kg']:.2f} kg, stretch {res['stretch_trained_pct']}% trained]; "
                f"post-feast hangover {res['satiety_hangover_before']:.2f} -> {res['satiety_hangover_after']:.2f} "
                f"[heavy-weight hangover resistance {res['heavy_resistance_pct']}%]; ~+{res['est_tissue_kg_converted']:.2f} kg real tissue converting). "
                f"STATE: {m['bloat_vs_gain_badge']} | True Weight: {m['true_weight_kg']:.1f} kg ({m['body_fat_pct']:.1f}% BF) | "
                f"Outfit ({spot['outfit_label']}): {spot['outfit']} | Posture: {spot['posture']['label']} | "
                f"Underwear ({spot['underwear_label']}): {spot['underwear']} [{spot['underwear_fit']['status_badge']}] | "
                f"Rolls & Folds: {spot['anatomy_folds']['summary_badge']} | "
                f"Wardrobe Malfunction ({malf['tier_badge']} · {malf['replacement_badge']}): {malf['detail']} | {sol_feed_led}"
            )

    elif choice_type in ("oblivious_animal_comment", "heroine_animal_parallel"):
        bonus_animal = draw_fresh_animal_note(rng, speech_memory=speech_memory)
        tailored_remark = pick_girl_tailored_leo_remark(present_ids, rng, speech_memory)

        if choice_type == "heroine_animal_parallel" and tailored_remark:
            opening_leo_speech = f"{tailored_remark}\n\n{bonus_animal['oblivious_line']}"
            ledger_lines.append(
                f"Player Action: {player_name} makes an earnest heroine-specific cute-animal comparison: {tailored_remark} "
                f"and adds a second fun fact about {bonus_animal['animal']} ({bonus_animal['fact']}): {bonus_animal['oblivious_line']}"
            )
            featured_animal_name = bonus_animal["animal"]
        else:
            opening_leo_speech = (
                f"As you {leo_cadence['mannerism'].replace('his ', 'your ').replace('he ', 'you ')}, "
                f"{animal_note['oblivious_line']}"
            )
            if tailored_remark and rng.random() < 0.55:
                opening_leo_speech += f"\n\n{tailored_remark}"
            ledger_lines.append(
                f"Player Action: {player_name} looks up innocently from his 'Animals Are Cute Studies' notes on {animal_note['animal']} "
                f"({animal_note['fact']}) and says: {animal_note['oblivious_line']}"
                + (f" Follow-up remark: {tailored_remark}" if tailored_remark else "")
            )
            featured_animal_name = animal_note["animal"]

        paragraphs.append(opening_leo_speech)

        season_snacks = [
            m for m in CAFE_MENU
            if m["kcal"] > 500 and weather["season_key"] in m.get("featured_seasons", [weather["season_key"]])
        ] or [m for m in CAFE_MENU if m["kcal"] > 500]

        for cid in present_ids:
            spec = CHARACTERS[cid]
            cstate = char_states[cid]
            cstate["flustered"] = min(100, cstate["flustered"] + 12)
            cstate["affection"] = min(100, cstate["affection"] + 7)

            ate_stress_snack = ""
            ledger_snack = "Did not order extra pastry."
            if LOCATIONS[location_id]["is_cafe"] and rng.random() < 0.72:
                snack = rng.choice(season_snacks)
                res = apply_cafe_treat(cstate, snack, extra_airheaded_portion=False, rng=rng)
                if res["kcal_added"] > 100:
                    fed_today.append(cid)
                    ate_stress_snack = (
                        f" Flustered pink, she absentmindedly stress-eats **{res['item_label']}** "
                        f"(+{res['kcal_added']} kcal, adding +{res['bolus_kg_added']:.2f} kg of fresh stomach fullness) while protesting!"
                    )
                    ledger_snack = (
                        f"Flustered stress-eating ({res['limit_outcome']}): {res['item_label']} (+{res['kcal_added']} kcal, +{res['bolus_kg_added']:.2f} kg)."
                    )

            spot = _spot(cid)
            m = spot["metrics"]
            sol = spot["micro_actions"]
            malf = spot["wardrobe_malfunction"]
            spoken_line = improvise_heroine_turn_reaction(
                cid=cid,
                char_state=cstate,
                metrics=m,
                outfit=spot["outfit"],
                location_id=location_id,
                week=week,
                action_kind=choice_type,
                animal_name=featured_animal_name,
            )

            sol_anim, sol_anim_led = build_descriptive_slice_of_life_interaction(
                cid=cid,
                spot=spot,
                action_kind=choice_type,
                animal_note={"animal": featured_animal_name},
                rng=rng,
                speech_memory=speech_memory,
                player_name=player_name,
            )
            if m["bloat_vs_gain_state"] == "baseline_clean":
                paragraphs.append(
                    f"**{spec['name']}** blinks at your serene, handsome face in disbelief as she {spot['posture']['prose']}, "
                    f"wondering how your entire worldview revolves around round critters like **{featured_animal_name}**.{ate_stress_snack}\n\n{sol_anim} *{spoken_line}*"
                )
            elif m["bloat_vs_gain_state"] == "bloat_only":
                paragraphs.append(
                    f"**{spec['name']}** blushes over her temporarily rounded, post-treat tummy (+{m['bloat_waist_cm']:.1f} cm waist bloat "
                    f"on an otherwise still-trim {m['true_weight_kg']:.1f} kg frame) as she {sol['fit_action']}.{ate_stress_snack}\n\n{sol_anim} "
                    f"*{spoken_line}*"
                )
            else:
                malf_tag = f" [**{malf['tier_badge']}**]" if malf["severity"] >= 2 else ""
                paragraphs.append(
                    f"**{spec['name']}** flushes crimson, pressing a self-conscious hand to her {m['fit_status'].lower()} {spot['outfit']}{malf_tag} "
                    f"(+{m['true_gain_kg']:.1f} kg of permanent curves at {m['body_fat_pct']:.1f}% BF, plus +{m['bloat_waist_cm']:.1f} cm "
                    f"active bloat) as she {sol['fit_action']}—desperately hoping you didn't just compare her to a cozy, well-fed "
                    f"{featured_animal_name.lower()}!{ate_stress_snack}\n\n{sol_anim} *{spoken_line}*"
                )
            ledger_lines.append(
                f"- {spec['name']}: {ledger_snack} State: {m['bloat_vs_gain_badge']} | True Weight {m['true_weight_kg']:.1f} kg "
                f"({m['body_fat_pct']:.1f}% BF) | Posture: {spot['posture']['label']} | Malfunction: {malf['tier_badge']} — {malf['detail']} | {sol_anim_led}"
            )

    elif choice_type == "light_tea_and_walk":
        walk_tpl = draw_from_speech_pool("tea_walk", LEO_TEA_AND_WALK_SPEECH, rng, speech_memory)
        walk_prose = walk_tpl.format(animal=animal_note["animal"])
        ledger_lines.append(
            f"Player Action: {walk_prose} (Cute-animal walking tangent: {animal_note['animal']} — {animal_note['fact']}). "
            f"Helps temporary bloat and post-feast satiety hangover settle while exposing any real permanent curves underneath."
        )
        paragraphs.append(walk_prose)

        for cid in present_ids:
            spec = CHARACTERS[cid]
            cstate = char_states[cid]
            walk_res = settle_bloat_via_tea_and_walk(cstate)
            cstate["affection"] = min(100, cstate["affection"] + 5)

            spot = _spot(cid)
            m = spot["metrics"]
            malf = spot["wardrobe_malfunction"]
            faded_clause = (
                f" (-{walk_res['bloat_faded_kg']:.2f} kg of bloat settled & ~{walk_res['kcal_walked_off']:.0f} kcal walked off before converting to fat)"
                if walk_res["bloat_faded_kg"] >= 0.05 or walk_res["kcal_walked_off"] >= 15
                else ""
            )

            sol_walk, sol_walk_led = build_descriptive_slice_of_life_interaction(
                cid=cid,
                spot=spot,
                action_kind="light_tea_and_walk",
                animal_note=animal_note,
                rng=rng,
                speech_memory=speech_memory,
                player_name=player_name,
            )
            spoken_line = improvise_heroine_turn_reaction(
                cid=cid,
                char_state=cstate,
                metrics=m,
                outfit=spot["outfit"],
                location_id=location_id,
                week=week,
                action_kind="light_tea_and_walk",
                animal_name=animal_note["animal"],
            )
            if m["stage"] >= 2:
                paragraphs.append(
                    f"**{spec['name']}** sips the warm herbal infusion gratefully as her stomach and appetite settle{faded_clause}—only to privately realize "
                    f"that even as temporary bloat fades away, her {spot['outfit']} still triggers **{malf['tier_badge']}** ({m['resting_fit_status'].lower()}) across "
                    f"her permanently fuller {m['hips_cm']:.1f} cm hips and +{m['true_gain_kg']:.1f} kg curves ({m['body_fat_pct']:.1f}% BF)!\n\n{sol_walk} *{spoken_line}*"
                )
            else:
                paragraphs.append(
                    f"**{spec['name']}** feels noticeably lighter on the walk as her temporary fullness and post-meal heaviness settle right down{faded_clause}, "
                    f"easing toward her {m['true_weight_kg']:.1f} kg frame in your zero-pressure company.\n\n{sol_walk} *{spoken_line}*"
                )
            ledger_lines.append(
                f"- {spec['name']} sipped herbal tea and walked off bloat{faded_clause}. State: {m['bloat_vs_gain_badge']} | "
                f"True Weight: {m['true_weight_kg']:.1f} kg ({m['body_fat_pct']:.1f}% BF), Posture: {spot['posture']['label']}, Malfunction: {malf['tier_badge']}. {sol_walk_led}"
            )

    elif choice_type == "massage_belly":
        massage_openers = [
            (
                "With completely earnest barista concern, you offer to help settle any post-feast tightness with a slow, "
                "gentle clockwise belly massage—explaining cheerfully that zoo caretakers use the exact same soothing circular "
                "technique on sleepy {animal} pups after a big winter meal so their digestion settles comfortably."
            ),
            (
                "Remembering a mammal-physiology comfort technique from ETHO-204, you warm your hands by the espresso steam wand "
                "and offer a gentle, unhurried digestive stomach massage—beaming innocently as you explain how rhythmic warmth "
                "helps a {animal} ease post-meal fullness and hunger hangover without losing any cozy winter energy."
            ),
            (
                "Noticing the tight post-meal sigh, you earnestly suggest a soothing clockwise belly rub over her knitwear to "
                "ease the bloating and satiety hangover—comparing it warmly to how wildlife rehabilitators calm a stuffed "
                "{animal} after an autumn harvest feast."
            ),
        ]
        massage_prose = rng.choice(massage_openers).format(animal=animal_note["animal"])
        ledger_lines.append(
            f"Player Action: {massage_prose} (Wholesome digestive belly massage to relieve temporary bloat & satiety/hunger hangover "
            f"without erasing permanent tissue; animal tangent: {animal_note['animal']})."
        )
        paragraphs.append(massage_prose)

        for cid in present_ids:
            spec = CHARACTERS[cid]
            cstate = char_states[cid]
            m_res = apply_belly_massage_relief(cstate)
            cstate["affection"] = min(100, cstate["affection"] + 7)
            cstate["flustered"] = min(100, cstate["flustered"] + 10)

            spot = _spot(cid)
            m = spot["metrics"]
            malf = spot["wardrobe_malfunction"]

            relief_parts = []
            if m_res["bloat_faded_kg"] >= 0.04:
                relief_parts.append(f"-{m_res['bloat_faded_kg']:.2f} kg temporary bloat relieved")
            if m_res["hangover_eased"] >= 0.05:
                pct_eased = int(round(m_res["hangover_eased"] * 100))
                relief_parts.append(f"-{pct_eased}% satiety/hunger hangover eased")
            relief_clause = f" ({', '.join(relief_parts)})" if relief_parts else " (soothing any lingering post-meal tightness)"

            spoken_line = improvise_heroine_turn_reaction(
                cid=cid,
                char_state=cstate,
                metrics=m,
                outfit=spot["outfit"],
                location_id=location_id,
                week=week,
                action_kind="light_tea_and_walk",
                animal_name=animal_note["animal"],
            )

            sol_msg, sol_msg_led = build_descriptive_slice_of_life_interaction(
                cid=cid,
                spot=spot,
                action_kind="massage_belly",
                animal_note=animal_note,
                rng=rng,
                speech_memory=speech_memory,
                player_name=player_name,
            )
            if m["stage"] >= 2:
                paragraphs.append(
                    f"**{spec['name']}** goes crimson to the tips of her ears at first—only to melt with an involuntary, "
                    f"relieved exhale beneath your warm, steady circular strokes{relief_clause}. As the tight stomach pressure "
                    f"and sluggish hunger hangover dissolve, her appetite gently wakes back up—even while her {spot['outfit']} "
                    f"still hugs her real permanent +{m['true_gain_kg']:.1f} kg curves ({m['body_fat_pct']:.1f}% BF, "
                    f"**{malf['tier_badge']}**).\n\n{sol_msg} *{spoken_line}*"
                )
            else:
                paragraphs.append(
                    f"**{spec['name']}** flushes bright pink at your earnest offer, then lets out a soft, grateful sigh as the "
                    f"warm circular belly massage eases away her temporary fullness and lingering satiety hangover{relief_clause}, "
                    f"leaving her feeling relaxed, comfortable, and ready for another bite if she wants one.\n\n{sol_msg} *{spoken_line}*"
                )

            ledger_lines.append(
                f"- {spec['name']} received a soothing belly massage{relief_clause}. State: {m['bloat_vs_gain_badge']} | "
                f"True Weight: {m['true_weight_kg']:.1f} kg ({m['body_fat_pct']:.1f}% BF) | Hangover remaining: "
                f"{m_res['hangover_remaining']:.2f} | Malfunction: {malf['tier_badge']}. {sol_msg_led}"
            )

    elif choice_type == "per_girl_custom":
        pg_map = per_girl_choices or {}
        active_summary_bits: List[str] = []
        for cid in present_ids:
            g_act = pg_map.get(cid, {}).get("choice_type", "no_action")
            if g_act != "no_action":
                active_summary_bits.append(f"{CHARACTERS[cid]['name']} -> {g_act}")
        ledger_lines.append(
            f"Player Individualized Per-Girl Actions (Cute-animal tie-in: {animal_note['animal']} — {animal_note['fact']}): "
            + (", ".join(active_summary_bits) if active_summary_bits else "Observed present girls")
        )

        for cid in present_ids:
            spec = CHARACTERS[cid]
            cstate = char_states[cid]
            g_cfg = pg_map.get(cid, {})
            g_action = g_cfg.get("choice_type", "no_action")
            g_menu_id = g_cfg.get("menu_item_id", menu_item_id)
            g_item = menu_lookup.get(g_menu_id, chosen_item)
            g_extra = bool(g_cfg.get("extra_portion", extra_portion))
            is_full_100 = get_consumption_limits(cstate).get("is_at_full_appetite", True)
            if is_full_100:
                g_action = "serve_over_capacity"
            elif g_action not in ("massage_belly", "light_tea_and_walk"):
                g_action = "light_tea_and_walk"

            if g_action == "serve_over_capacity":
                item_for_disp = (
                    g_item
                    if g_item["kcal"] > 100
                    else next((m for m in CAFE_MENU if m["id"] == "butter_tart_flight"), CAFE_MENU[0])
                )
                lead_in = (
                    f"Chatting happily about **{animal_note['animal']}**, you keep refilling **{spec['name']}'s** plate with "
                    f"warm **{item_for_disp['name']}** crowned with **{foam_art}**"
                    + (" and extra swirls of heavy breve cream" if g_extra else "")
                    + " until she eats all the way to her max limit!"
                )
                per_girl_action_summary[cid] = "At 100% appetite — ate specialty all the way to her max limit"

                res = apply_cafe_treat(
                    cstate,
                    item_for_disp,
                    extra_airheaded_portion=g_extra,
                    quantity=1.0,
                    capacity_mode="over_capacity",
                    explicit_quantity=False,
                    rng=rng,
                )
                if res["kcal_added"] > 100:
                    fed_today.append(cid)
                    per_girl_treat_note[cid] = f"Ate {res['item_label']} to max (+{res['kcal_added']:,} kcal)"
                    per_girl_kcal_note[cid] = int(res["kcal_added"])
                cstate["affection"] = min(100, cstate["affection"] + 7)
                cstate["flustered"] = min(100, cstate["flustered"] + 8)

                spot = _spot(cid)
                m = spot["metrics"]
                malf = spot["wardrobe_malfunction"]
                reaction_body = _describe_post_treat_bloat_vs_gain(cid, spot, res)
                sol_pg_feed, sol_pg_feed_led = build_descriptive_slice_of_life_interaction(
                    cid=cid,
                    spot=spot,
                    action_kind="serve_over_capacity",
                    animal_note=animal_note,
                    rng=rng,
                    speech_memory=speech_memory,
                    player_name=player_name,
                )
                spoken_line = improvise_heroine_turn_reaction(
                    cid=cid,
                    char_state=cstate,
                    metrics=m,
                    outfit=spot["outfit"],
                    location_id=location_id,
                    week=week,
                    action_kind="serve_rich_treat",
                    animal_name=animal_note["animal"],
                )
                paragraphs.append(f"{lead_in} {reaction_body}\n\n{sol_pg_feed} *{spoken_line}*")
                ledger_lines.append(
                    f"- [Targeted Action: {g_action}] {spec['name']} consumption outcome='{res['limit_outcome']}': {res['item_label']} "
                    f"(ate ~{res['servings_eaten']:.2f} of {res['servings_offered']:.1f} offered, left {res['servings_left_behind']:.1f} behind; "
                    f"+{res['kcal_added']:,} kcal -> +{res['bolus_kg_added']:.2f} kg bolus + +{res['water_kg_added']:.2f} kg water = "
                    f"+{res['total_bloat_kg_added']:.2f} kg bloat; stomach {res['stomach_after_kg']:.2f} / {res['stomach_capacity_kg']:.2f} kg comfortable limit "
                    f"[{res['stomach_fill_pct']}%, max push ceiling {res['max_push_capacity_kg']:.2f} kg, stretch {res['stretch_trained_pct']}% trained]; "
                    f"post-feast hangover {res['satiety_hangover_before']:.2f} -> {res['satiety_hangover_after']:.2f} "
                    f"[heavy-weight hangover resistance {res['heavy_resistance_pct']}%]; ~+{res['est_tissue_kg_converted']:.2f} kg real tissue converting). "
                    f"STATE: {m['bloat_vs_gain_badge']} | True Weight: {m['true_weight_kg']:.1f} kg ({m['body_fat_pct']:.1f}% BF) | "
                    f"Outfit ({spot['outfit_label']}): {spot['outfit']} | Posture: {spot['posture']['label']} | "
                    f"Underwear ({spot['underwear_label']}): {spot['underwear']} [{spot['underwear_fit']['status_badge']}] | "
                    f"Rolls & Folds: {spot['anatomy_folds']['summary_badge']} | "
                    f"Wardrobe Malfunction ({malf['tier_badge']} · {malf['replacement_badge']}): {malf['detail']} | {sol_pg_feed_led}"
                )

            elif g_action == "light_tea_and_walk":
                per_girl_action_summary[cid] = "Walked campus paths sipping herbal tea to settle bloat"
                walk_res = settle_bloat_via_tea_and_walk(cstate)
                cstate["affection"] = min(100, cstate["affection"] + 5)
                spot = _spot(cid)
                m = spot["metrics"]
                malf = spot["wardrobe_malfunction"]
                faded_clause = (
                    f" (-{walk_res['bloat_faded_kg']:.2f} kg of bloat settled & ~{walk_res['kcal_walked_off']:.0f} kcal walked off before converting to fat)"
                    if walk_res["bloat_faded_kg"] >= 0.05 or walk_res["kcal_walked_off"] >= 15
                    else ""
                )
                sol_pg_walk, sol_pg_walk_led = build_descriptive_slice_of_life_interaction(
                    cid=cid,
                    spot=spot,
                    action_kind="light_tea_and_walk",
                    animal_note=animal_note,
                    rng=rng,
                    speech_memory=speech_memory,
                    player_name=player_name,
                )
                spoken_line = improvise_heroine_turn_reaction(
                    cid=cid,
                    char_state=cstate,
                    metrics=m,
                    outfit=spot["outfit"],
                    location_id=location_id,
                    week=week,
                    action_kind="light_tea_and_walk",
                    animal_name=animal_note["animal"],
                )
                if m["stage"] >= 2:
                    paragraphs.append(
                        f"You brew a soothing cup of warm herbal tea for **{spec['name']}** and take an unhurried campus walk together while chatting "
                        f"about **{animal_note['animal']}**. She sips gratefully as her stomach and appetite settle{faded_clause}—only to privately "
                        f"realize that even as temporary bloat fades, her {spot['outfit']} still triggers **{malf['tier_badge']}** "
                        f"({m['resting_fit_status'].lower()}) across her permanently fuller {m['hips_cm']:.1f} cm hips and +{m['true_gain_kg']:.1f} kg "
                        f"curves ({m['body_fat_pct']:.1f}% BF)!\n\n{sol_pg_walk} *{spoken_line}*"
                    )
                else:
                    paragraphs.append(
                        f"You brew warm herbal tea for **{spec['name']}** and take a gentle walk together chatting about **{animal_note['animal']}**; "
                        f"she feels noticeably lighter as her temporary fullness settles right down{faded_clause}, easing toward her "
                        f"{m['true_weight_kg']:.1f} kg frame.\n\n{sol_pg_walk} *{spoken_line}*"
                    )
                ledger_lines.append(
                    f"- [Targeted Action: light_tea_and_walk] {spec['name']} sipped herbal tea and walked off bloat{faded_clause}. "
                    f"State: {m['bloat_vs_gain_badge']} | True Weight: {m['true_weight_kg']:.1f} kg ({m['body_fat_pct']:.1f}% BF), "
                    f"Posture: {spot['posture']['label']}, Malfunction: {malf['tier_badge']}. {sol_pg_walk_led}"
                )

            elif g_action == "massage_belly":
                per_girl_action_summary[cid] = "Gave a soothing digestive belly massage to relieve bloat & satiety hangover"
                m_res = apply_belly_massage_relief(cstate)
                cstate["affection"] = min(100, cstate["affection"] + 7)
                cstate["flustered"] = min(100, cstate["flustered"] + 10)
                spot = _spot(cid)
                m = spot["metrics"]
                malf = spot["wardrobe_malfunction"]
                relief_parts = []
                if m_res["bloat_faded_kg"] >= 0.04:
                    relief_parts.append(f"-{m_res['bloat_faded_kg']:.2f} kg temporary bloat relieved")
                if m_res["hangover_eased"] >= 0.05:
                    pct_eased = int(round(m_res["hangover_eased"] * 100))
                    relief_parts.append(f"-{pct_eased}% satiety/hunger hangover eased")
                relief_clause = f" ({', '.join(relief_parts)})" if relief_parts else " (soothing any lingering post-meal tightness)"
                sol_pg_msg, sol_pg_msg_led = build_descriptive_slice_of_life_interaction(
                    cid=cid,
                    spot=spot,
                    action_kind="massage_belly",
                    animal_note=animal_note,
                    rng=rng,
                    speech_memory=speech_memory,
                    player_name=player_name,
                )
                spoken_line = improvise_heroine_turn_reaction(
                    cid=cid,
                    char_state=cstate,
                    metrics=m,
                    outfit=spot["outfit"],
                    location_id=location_id,
                    week=week,
                    action_kind="light_tea_and_walk",
                    animal_name=animal_note["animal"],
                )
                if m["stage"] >= 2:
                    paragraphs.append(
                        f"Warming your hands with earnest barista care, you offer **{spec['name']}** a gentle clockwise digestive belly massage "
                        f"(comparing it cheerfully to soothing sleepy **{animal_note['animal']}** pups). She goes crimson at first—then melts "
                        f"with a relieved exhale{relief_clause} as tight stomach pressure and hunger hangover dissolve, even while her "
                        f"{spot['outfit']} still hugs her permanent +{m['true_gain_kg']:.1f} kg curves ({m['body_fat_pct']:.1f}% BF, "
                        f"**{malf['tier_badge']}**).\n\n{sol_pg_msg} *{spoken_line}*"
                    )
                else:
                    paragraphs.append(
                        f"With earnest *ETHO-204* care, you give **{spec['name']}** a gentle circular belly massage while chatting about "
                        f"**{animal_note['animal']}**; blushing pink, she sighs gratefully as temporary fullness and satiety hangover ease "
                        f"away{relief_clause}, leaving her relaxed and comfortable.\n\n{sol_pg_msg} *{spoken_line}*"
                    )
                ledger_lines.append(
                    f"- [Targeted Action: massage_belly] {spec['name']} received a soothing belly massage{relief_clause}. "
                    f"State: {m['bloat_vs_gain_badge']} | True Weight: {m['true_weight_kg']:.1f} kg ({m['body_fat_pct']:.1f}% BF) | "
                    f"Hangover remaining: {m_res['hangover_remaining']:.2f} | Malfunction: {malf['tier_badge']}. {sol_pg_msg_led}"
                )

            else:
                per_girl_action_summary[cid] = "Present nearby during shift (shared slice-of-life moment)"
                spot = _spot(cid)
                m = spot["metrics"]
                malf = spot["wardrobe_malfunction"]
                sol_pg_idle, sol_pg_idle_led = build_descriptive_slice_of_life_interaction(
                    cid=cid,
                    spot=spot,
                    action_kind="custom",
                    animal_note=animal_note,
                    rng=rng,
                    speech_memory=speech_memory,
                    player_name=player_name,
                )
                paragraphs.append(sol_pg_idle)
                ledger_lines.append(
                    f"- [Nearby Slice-of-Life Moment] {spec['name']} lingers nearby in the scene. "
                    f"State: {m['bloat_vs_gain_badge']} | True Weight: {m['true_weight_kg']:.1f} kg ({m['body_fat_pct']:.1f}% BF) | "
                    f"Posture: {spot['posture']['label']} | Malfunction: {malf['tier_badge']}. {sol_pg_idle_led}"
                )

    elif choice_type == "delphine_belly_habit" and "delphine" in present_ids:
        cstate = char_states["delphine"]
        cstate["affection"] = min(100, cstate["affection"] + 14)
        cstate["flustered"] = min(100, cstate["flustered"] + 18)

        # Delphine stress-nibbles a rich hideaway treat while Leo indulges her belly/fold habit if she has room!
        snack_clause = ""
        if LOCATIONS[location_id]["is_cafe"] and chosen_item["kcal"] > 100:
            res = apply_cafe_treat(cstate, chosen_item, extra_airheaded_portion=extra_portion, rng=rng)
            if res["kcal_added"] > 100:
                fed_today.append("delphine")
                per_girl_treat_note["delphine"] = f"Stress-ate {res['item_label']} (+{res['kcal_added']:,} kcal) during hideaway belly/fold habit"
                per_girl_kcal_note["delphine"] = int(res["kcal_added"])
                snack_clause = (
                    f" Trying to steady her racing pulse with one hand, she absentmindedly feeds herself **{res['item_label']}** "
                    f"(**+{res['kcal_added']:,} kcal**, adding **+{res['bolus_kg_added']:.2f} kg** of warm fullness right beneath your palms)!"
                )

        spot = _spot("delphine")
        m = spot["metrics"]
        malf = spot["wardrobe_malfunction"]
        folds_badge = spot["anatomy_folds"]["summary_badge"]
        spoken = improvise_heroine_turn_reaction(
            cid="delphine",
            char_state=cstate,
            metrics=m,
            outfit=spot["outfit"],
            location_id=location_id,
            week=week,
            action_kind="delphine_belly_habit",
            animal_name=animal_note["animal"],
        )

        d_phase_act = int((spot.get("delphine_habit") or {}).get("phase", 0))
        if d_phase_act >= 3:
            leo_fold_prose = (
                f"Taking Delphine's breathless 'winter thermal audit' excuse at 100% earnest face value, you let her pull and "
                f"**shove/capture you right inside her straining {spot['outfit']}** ({spot['underwear_label']} straining underneath) "
                f"against her luxuriantly plump **{m['true_weight_kg']:.1f} kg ({m['body_fat_pct']:.1f}% BF)** figure—holding you "
                f"pressed tight against her **fat legs, heavy belly, and {m['bust_cm']:.0f} cm bosom**, and enveloping you deep inside "
                f"**the hot overlap where her bosom meets her belly** and **the heavy overlap where her plush belly covers her lap**!"
            )
            paragraphs.append(leo_fold_prose)
            paragraphs.append(
                f"You blink with pure, spacey *ETHO-204* awe—earnestly remarking that **{animal_note['animal']}** and nesting Emperor "
                f"penguins rely on deep, insulated body folds at almost thirty-eight degrees Celsius so nobody ever catches a chill, "
                f"completely oblivious to how fiercely Delphine is blushing as her **{folds_badge}** envelop you!{snack_clause} *{spoken}*"
            )
            ledger_lines.append(
                f"Player Action (Delphine Phase 3 Full Capture Inside Clothes): Delphine shoves/captures {player_name} inside her "
                f"{spot['outfit']}, holding him against her fat legs, belly, and bosom and inside her bosom-belly and belly-lap overlaps! "
                f"Folds: {folds_badge} | Malfunction: {malf['tier_badge']}."
            )
        elif d_phase_act == 2:
            leo_head_prose = (
                f"Obligingly leaning close at Delphine's breathless insistence, you let her wrap both soft arms around you and "
                f"**hold your head pressed deep into her doughy-soft {m['waist_cm']:.0f} cm belly, wide cushioned lap, and heavy "
                f"{m['bust_cm']:.0f} cm bosom** beneath her straining {spot['outfit']} ({m['true_weight_kg']:.1f} kg, {m['body_fat_pct']:.1f}% BF)!"
            )
            paragraphs.append(leo_head_prose)
            paragraphs.append(
                f"Muffled happily against her plush warmth, you compare her cozy insulation to **{animal_note['animal']}** winter "
                f"nesting while scarlet-faced Delphine refuses to release your head!{snack_clause} *{spoken}*"
            )
            ledger_lines.append(
                f"Player Action (Delphine Phase 2 Head Embrace): Delphine cradles and holds {player_name}'s head pressed into her "
                f"soft belly, lap, and bosom ({folds_badge}). Malfunction: {malf['tier_badge']}."
            )
        elif d_phase_act == 1:
            leo_arms_prose = (
                f"Taking Delphine's 'chilled barista hands' excuse seriously, you let her pull both of **your hands and forearms** "
                f"right onto and beneath her straining {spot['outfit']}—pressing and holding your hands and arms deep against her "
                f"pillowy **{m['true_weight_kg']:.1f} kg ({m['body_fat_pct']:.1f}% BF)** belly and thick waist rolls ({folds_badge})!"
            )
            paragraphs.append(leo_arms_prose)
            paragraphs.append(
                f"You nod approvingly and compare her toasty softness to proofing brioche and **{animal_note['animal']}** winter fluff "
                f"while crimson-cheeked Delphine holds your forearms tighter!{snack_clause} *{spoken}*"
            )
            ledger_lines.append(
                f"Player Action (Delphine Phase 1 Hands & Arms Habit): Delphine pulls and holds {player_name}'s hands and forearms "
                f"inside/against her straining {spot['outfit']} over her soft belly and rolls ({folds_badge}). Malfunction: {malf['tier_badge']}."
            )
        else:
            leo_belly_prose = (
                f"Obligingly setting your **{animal_note['animal']}** flashcard aside, you let a crimson-faced **Delphine** catch both of "
                f"your wrists and guide your warm, flour-dusted palms directly onto her soft, pillowy **{m['waist_cm']:.1f} cm** belly and "
                f"cushioned waist rolls ({m['true_weight_kg']:.1f} kg, +{m['true_gain_kg']:.1f} kg permanent tissue, {m['body_fat_pct']:.1f}% BF) "
                f"beneath her {spot['outfit']}!"
            )
            paragraphs.append(leo_belly_prose)
            paragraphs.append(
                f"Gently kneading and cradling the plush curve of her tummy and **{folds_badge}** with earnest baker's care, you nod "
                f"approvingly and tell her it feels even softer and toastier than double-proofed maple brioche dough or a well-fed autumn "
                f"{animal_note['animal'].lower()}—making Delphine bite her lip in flustered, heart-fluttering triumph while refusing to "
                f"let go of your hands.{snack_clause}"
            )
            ledger_lines.append(
                f"Player Action (Delphine Stage {m['stage']} Belly-Play Habit): Delphine guides {player_name} to play with, knead, and rub "
                f"her soft belly and waist rolls ({folds_badge}) under her {spot['outfit']} ({spot['underwear_label']} underneath), while "
                f"{player_name} earnestly compares her plush tummy warmth to proofing brioche and {animal_note['animal']}. Malfunction: {malf['tier_badge']}."
            )
        sol_delph, sol_delph_led = build_descriptive_slice_of_life_interaction(
            cid="delphine",
            spot=spot,
            action_kind="delphine_belly_habit",
            animal_note=animal_note,
            rng=rng,
            speech_memory=speech_memory,
            player_name=player_name,
        )
        paragraphs.append(f"{sol_delph} *{spoken}*")
        ledger_lines.append(sol_delph_led)

    elif choice_type == "sincere_moment":
        sincere_tpl = draw_from_speech_pool("sincere_leo", LEO_SINCERE_MOMENT_SPEECH, rng, speech_memory)
        sincere_prose = sincere_tpl.format(animal=animal_note["animal"])
        ledger_lines.append(
            f"Player Action: {sincere_prose} (Animal anchor: {animal_note['animal']} — {animal_note['fact']})"
        )
        paragraphs.append(sincere_prose)

        for cid in present_ids:
            spec = CHARACTERS[cid]
            cstate = char_states[cid]
            cstate["affection"] = min(100, cstate["affection"] + 10)
            cstate["flustered"] = min(100, cstate["flustered"] + 8)
            spot = _spot(cid)
            m = spot["metrics"]
            sol = spot["micro_actions"]

            if cid == "delphine" and cstate["affection"] >= 70 and not secrets_known.get("bet"):
                secrets_known["bet"] = True
                paragraphs.append(
                    f"**Delphine's** rehearsed confidence shatters completely. Her cheeks burn beneath her champagne-blonde curls "
                    f"as her chest rises against her {m['fit_status'].lower()} bodice; leaning over the counter in a breathless rush, "
                    f"she whispers—*\"Listen to me, {player_name}, if anyone ever mentions some foolish September wager Nessa started... "
                    f"that hasn't been why I visit you for weeks, do you hear me?! Stop smiling like that and hand me a butter tart!\"* "
                    f"(**Secret Unlocked:** Delphine's Autumn Wager!)"
                )
                ledger_lines.append("- SECRET UNLOCKED: Delphine confessed the September wager hasn't been her motive for weeks!")
            else:
                extra_bite = ""
                if LOCATIONS[location_id]["is_cafe"] and chosen_item["kcal"] > 100:
                    res = apply_cafe_treat(cstate, chosen_item, extra_airheaded_portion=False, rng=rng)
                    if res["kcal_added"] > 100:
                        fed_today.append(cid)
                        spot = _spot(cid)
                        m = spot["metrics"]
                        sol = spot["micro_actions"]
                        extra_bite = (
                            f" Hiding her warm blush behind a porcelain saucer, she absentmindedly enjoys **{res['item_label']}** "
                            f"(+{res['kcal_added']} kcal, adding +{m['bloat_waist_cm']:.1f} cm of warm stomach fullness against her "
                            f"{m['fit_status'].lower()} waistband)."
                        )
                spoken_line = improvise_heroine_turn_reaction(
                    cid=cid,
                    char_state=cstate,
                    metrics=m,
                    outfit=spot["outfit"],
                    location_id=location_id,
                    week=week,
                    action_kind="sincere_moment",
                    animal_name=animal_note["animal"],
                )
                sol_sinc, sol_sinc_led = build_descriptive_slice_of_life_interaction(
                    cid=cid,
                    spot=spot,
                    action_kind="sincere_moment",
                    animal_note=animal_note,
                    rng=rng,
                    speech_memory=speech_memory,
                    player_name=player_name,
                )
                paragraphs.append(
                    f"**{spec['name']}** softens visibly at your quiet, handsome sincerity, her usual poise melting into a flustered "
                    f"warmth as she {spot['posture']['prose']} and {sol['fit_action']}.{extra_bite}\n\n{sol_sinc} *{spoken_line}*"
                )
                ledger_lines.append(
                    f"- {spec['name']} was deeply charmed. State: {m['bloat_vs_gain_badge']} | True Weight {m['true_weight_kg']:.1f} kg "
                    f"({m['body_fat_pct']:.1f}% BF) | Malfunction: {spot['wardrobe_malfunction']['tier_badge']}. {sol_sinc_led}"
                )

    else:
        clean_action = custom_text.strip() or "smile dreamily and slide over a plate of warm house pastries"
        lowered = clean_action.lower()
        if any(
            phrase in lowered
            for phrase in [
                "massage belly", "massage her belly", "belly massage", "stomach massage",
                "rub her tummy", "massage tummy", "relieve bloat", "ease her bloat",
            ]
        ):
            return resolve_player_choice(
                choice_type="massage_belly",
                player_name=player_name,
                location_id=location_id,
                week=week,
                present_ids=present_ids,
                char_states=char_states,
                menu_item_id=menu_item_id,
                extra_portion=extra_portion,
                secrets_known=secrets_known,
                rng=rng,
                custom_text=custom_text,
                speech_memory=speech_memory,
                active_animal_note=active_animal_note,
                serve_quantity=serve_quantity,
                slot_idx=slot_idx,
                day=day,
                turn_count=turn_count,
                seed=seed,
                active_event=active_event,
                posture_overrides=posture_overrides,
            )
        if "delphine" in present_ids and any(
            phrase in lowered
            for phrase in [
                "play with her belly", "rub her belly", "knead her belly", "belly fold", "bosom meets",
                "under her belly", "belly overlap", "covers her lap", "inside her clothes", "shoves him in",
            ]
        ):
            return resolve_player_choice(
                choice_type="delphine_belly_habit",
                player_name=player_name,
                location_id=location_id,
                week=week,
                present_ids=present_ids,
                char_states=char_states,
                menu_item_id=menu_item_id,
                extra_portion=extra_portion,
                secrets_known=secrets_known,
                rng=rng,
                custom_text=custom_text,
                speech_memory=speech_memory,
                active_animal_note=active_animal_note,
                serve_quantity=serve_quantity,
                day=day,
                slot_idx=slot_idx,
                seed=seed,
                wardrobe_overrides=wardrobe_overrides,
                posture_overrides=posture_overrides,
                underwear_overrides=underwear_overrides,
                turn_count=turn_count,
                game_ref=game_ref,
                active_event=active_event,
            )
        matched_aid = match_animal_from_text(clean_action)
        if matched_aid:
            animal_note = draw_fresh_animal_note(rng, speech_memory=speech_memory, preferred_id=matched_aid)

        feeding_intent = parse_feeding_intent_from_text(
            text=clean_action,
            present_ids=present_ids,
            default_menu_item=chosen_item,
            rng=rng,
        )
        mentions_fit = any(
            kw in lowered
            for kw in [
                "weight", "chubby", "plump", "soft", "tight", "button", "skirt", "round", "malfunction", "zipper",
                "waist", "gain", "full", "curve", "tummy", "belly", "fit", "seam", "shrink", "body fat", "bloat", "bloated", "stuffed",
            ]
        )

        paragraphs.append(f"**Your Action:** *{clean_action}*\n\n{animal_note['oblivious_line']}")
        ledger_lines.append(
            f"Player Custom Action / Dialogue: {clean_action} "
            f"(Leo's cute-animal tangent on {animal_note['animal']}: {animal_note['fact']})"
        )

        target_set = set(feeding_intent["target_ids"])
        for cid in present_ids:
            spec = CHARACTERS[cid]
            cstate = char_states[cid]
            cstate["affection"] = min(100, cstate["affection"] + 6)

            is_fed_this_turn = feeding_intent["is_feeding"] and (cid in target_set)
            feed_res: Optional[Dict[str, Any]] = None
            ledger_food = "No food consumed on this action."

            if is_fed_this_turn:
                use_extra = extra_portion or feeding_intent["extra_bonus"]
                feed_res = apply_feeding_plan(
                    char_state=cstate,
                    orders=feeding_intent["orders"],
                    capacity_mode=feeding_intent["capacity_mode"],
                    extra_airheaded_portion=use_extra,
                    rng=rng,
                )
                if feed_res["kcal_added"] > 100:
                    fed_today.append(cid)
                    per_girl_treat_note[cid] = f"Ate {feed_res['item_label']} (+{feed_res['kcal_added']:,} kcal)"
                    per_girl_kcal_note[cid] = int(feed_res["kcal_added"])
                ledger_food = (
                    f"Consumption outcome='{feed_res['limit_outcome']}': {feed_res['item_label']} "
                    f"(ate ~{feed_res['servings_eaten']:.2f} of {feed_res['servings_offered']:.1f} offered, left {feed_res['servings_left_behind']:.1f} behind; "
                    f"+{feed_res['kcal_added']:,} kcal -> +{feed_res['bolus_kg_added']:.2f} kg bolus + +{feed_res['water_kg_added']:.2f} kg water = "
                    f"+{feed_res['total_bloat_kg_added']:.2f} kg bloat; stomach {feed_res['stomach_before_kg']:.2f} -> {feed_res['stomach_after_kg']:.2f} / "
                    f"{feed_res['stomach_capacity_kg']:.2f} kg comfortable limit [{feed_res['stomach_fill_pct']}%, max push ceiling {feed_res['max_push_capacity_kg']:.2f} kg, "
                    f"stretch {feed_res['stretch_trained_pct']}% trained]; post-feast hangover {feed_res['satiety_hangover_before']:.2f} -> "
                    f"{feed_res['satiety_hangover_after']:.2f} [heavy-weight hangover resistance {feed_res['heavy_resistance_pct']}%]; "
                    f"~+{feed_res['est_tissue_kg_converted']:.2f} kg permanent tissue converting)."
                )

            spot = _spot(cid)
            m = spot["metrics"]
            sol = spot["micro_actions"]
            malf = spot["wardrobe_malfunction"]
            spoken_line = improvise_heroine_turn_reaction(
                cid=cid,
                char_state=cstate,
                metrics=m,
                outfit=spot["outfit"],
                location_id=location_id,
                week=week,
                action_kind="oblivious_animal_comment" if mentions_fit else ("serve_rich_treat" if is_fed_this_turn else "custom"),
                animal_name=animal_note["animal"],
            )

            sol_cust, sol_cust_led = build_descriptive_slice_of_life_interaction(
                cid=cid,
                spot=spot,
                action_kind="serve_rich_treat" if is_fed_this_turn else "custom",
                animal_note=animal_note,
                rng=rng,
                speech_memory=speech_memory,
                player_name=player_name,
            )
            if is_fed_this_turn and feed_res is not None:
                cstate["flustered"] = min(100, cstate["flustered"] + (12 if mentions_fit or feed_res["stomach_fill_pct"] >= 100 else 7))
                reaction_body = _describe_post_treat_bloat_vs_gain(cid, spot, feed_res)
                paragraphs.append(f"{reaction_body}\n\n{sol_cust} *{spoken_line}*")
            elif mentions_fit:
                cstate["flustered"] = min(100, cstate["flustered"] + 15)
                paragraphs.append(
                    f"**{spec['name']}** gasps in flustered disbelief, instinctively {sol['fit_action']} "
                    f"({malf['tier_badge']} · {m['bloat_vs_gain_badge']} — {m['true_weight_kg']:.1f} kg true weight, "
                    f"{m['body_fat_pct']:.1f}% BF, waist {m['resting_waist_cm']:.0f}→{m['waist_cm']:.0f} cm)!\n\n{sol_cust} *{spoken_line}*"
                )
            else:
                cstate["flustered"] = min(100, cstate["flustered"] + 6)
                paragraphs.append(
                    f"**{spec['name']}** responds in signature slice-of-life fashion—{spot['posture']['prose']} while she {sol['fit_action']} "
                    f"({m['bloat_vs_gain_badge']}).\n\n{sol_cust} *{spoken_line}*"
                )

            ledger_lines.append(
                f"- {spec['name']}: {ledger_food} State: {m['bloat_vs_gain_badge']} | True Weight: {m['true_weight_kg']:.1f} kg "
                f"({m['true_gain_kg']:+.2f} kg permanent, {m['body_fat_pct']:.1f}% BF) | Posture: {spot['posture']['label']} | "
                f"Underwear ({spot['underwear_label']}): {spot['underwear']} [{spot['underwear_fit']['status_badge']}] | "
                f"Rolls & Folds: {spot['anatomy_folds']['summary_badge']} | "
                f"Wardrobe Malfunction ({malf['tier_badge']} · {malf['replacement_badge']}): {malf['detail']} | {sol_cust_led}"
            )

    if active_event and active_event.get("id") in (
        "invite_thanksgiving_dinner",
        "invite_christmas_dinner",
        "invite_new_years_dinner",
        "invite_valentines_dinner",
    ) and "delphine" in present_ids:
        hol_banter_map = {
            "invite_thanksgiving_dinner": (
                "Across the candlelit table for two, **Delphine** rests her manicured hand deliberately over yours and says "
                "in a velvet murmur, *\"Leo... I cleared the entire penthouse tonight so we could have a proper Thanksgiving "
                "dinner date—just the two of us. Do you understand what I'm saying?\"* You grin warmly, pat her hand like a "
                "proud café colleague, and reply, *\"Totally! You're an S-tier harvest host—this whole candlelit setup is "
                "basically the human version of a beaver's autumn food lodge!\"* Delphine buries her crimson face in her linen napkin."
            ),
            "invite_christmas_dinner": (
                "Pointing unmistakably straight up at the ribbon-tied mistletoe hanging above your shared velvet sofa, **Delphine** "
                "exhales sharply: *\"Leo. Mistletoe. Candlelight. Christmas dinner for two. We are on a Christmas date!\"* "
                "Your eyes sparkle with pure ETHO-204 enthusiasm: *\"Oh, awesome—fresh Viscum album! Cedar waxwings go wild "
                "for those berries in December! Thanks for throwing such an educational barista appreciation night, Delphine!\"* "
                "She stares at you in speechless, blushing disbelief."
            ),
            "invite_new_years_dinner": (
                "As the distant clocktower begins the final countdown to midnight on the snow-lit terrace, **Delphine** leans "
                "close with fluttering lashes and whispers, *\"Ten seconds left, Leo... you know what two people on a New Year's "
                "Eve date are supposed to do at midnight, don't you?\"* Right on cue at zero, you cheer and uncap a steaming "
                "thermos of maple cocoa: *\"Happy New Year! Toast to the hibernating Vancouver Island marmots! Best café "
                "regular of the whole year!\"* Delphine sputters into her champagne flute, cheeks glowing brighter than the fireworks."
            ),
            "invite_valentines_dinner": (
                "**Delphine** taps the gold-embossed heart-shaped card between your plates with an exasperated blush: *\"Read "
                "the title out loud, Leo! 'Delphine & Leo — Our Valentine's Day Dinner Date'! There is no vendor audit—I am "
                "literally on a romantic Valentine's date with you!\"* You admire the scalloped border with heartfelt awe: "
                "*\"Seriously, your print shop nailed the exact shape of a sea otter's favorite clam-cracking pebble—what an "
                "unbelievable February friend-mentor dinner theme!\"* Delphine lets out a helpless, fond groan and reaches for "
                "another ruby-ganache truffle."
            ),
        }
        paragraphs.append(hol_banter_map[active_event["id"]])
        ledger_lines.append(f"- Holiday Private Date Beat ({active_event['id']}): Delphine dropped an unmistakable romantic date hint; Leo remained hilariously, earnestly oblivious.")

    updated_spotlights = [_spot(cid) for cid in present_ids]
    slot_label_now = "After-Close Secret Hideaway" if int(slot_idx) == AFTER_CLOSE_SLOT_IDX else "Daytime Campus & Café Shift"
    action_tag_map = {
        "serve_rich_treat": "Shared Gilded Finch treats",
        "serve_to_capacity": "Fed right up to comfortable stomach limit",
        "serve_over_capacity": "Pushed past limit in a holiday-sized feast",
        "oblivious_animal_comment": f"Listened to Leo's {animal_note['animal']} tangent",
        "heroine_animal_parallel": f"Flustered by Leo's {animal_note['animal']} comparison",
        "light_tea_and_walk": "Walked campus paths sipping herbal tea to settle bloat",
        "massage_belly": "Gave a soothing digestive belly massage to relieve bloat & satiety hangover",
        "delphine_belly_habit": "Indulged Delphine's private belly/fold habit in her hideaway",
        "sincere_moment": "Charmed by Leo's quiet penguin-pebble sincerity",
        "custom": (custom_text.strip()[:90] if custom_text.strip() else "Shared a cozy café moment"),
        "per_girl_custom": "Custom per-girl café actions",
    }
    act_summary = action_tag_map.get(choice_type, choice_type)

    for s in updated_spotlights:
        cid_s = s["id"]
        # Compute delta BEFORE overwriting snapshot so UI pill stays informative this turn, then record turn snapshot!
        prev_delta = compute_heroine_continuity_delta(
            cid=cid_s,
            char_state=char_states[cid_s],
            spot=s,
            week=week,
            day=day,
            turn_count=turn_count,
            seed=seed,
        )
        record_heroine_episodic_turn(
            cid=cid_s,
            char_state=char_states[cid_s],
            spot=s,
            week=week,
            day=day,
            slot_name=slot_label_now,
            location_id=location_id,
            turn_count=turn_count,
            seed=seed,
            action_summary=per_girl_action_summary.get(cid_s, act_summary),
            treat_summary=per_girl_treat_note.get(cid_s, ""),
        )
        s["continuity_delta"] = prev_delta

    if (int(slot_idx) == AFTER_CLOSE_SLOT_IDX or location_id == "vauclair_alcove") and "delphine" in present_ids and game_ref is not None:
        d_spot_now = next((s for s in updated_spotlights if s["id"] == "delphine"), None)
        d_eff_action = (
            (per_girl_choices or {}).get("delphine", {}).get("choice_type", "no_action")
            if choice_type == "per_girl_custom"
            else choice_type
        )
        if d_spot_now is not None:
            record_hideaway_night_digest(
                game=game_ref,
                week=week,
                day=day,
                delphine_spot=d_spot_now,
                action_type=d_eff_action,
                treat_label=per_girl_treat_note.get("delphine", ""),
                kcal_added=per_girl_kcal_note.get("delphine", 0),
            )

    return "\n\n".join(paragraphs), "\n".join(ledger_lines), updated_spotlights, fed_today
