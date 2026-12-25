"""Streamlit session state management, multi-week time-skip execution, and JSON save/load."""

import json
import random
from typing import Dict, Any, Optional, List
import streamlit as st

from rpg.data import (
    CHARACTERS,
    SLOTS_PER_DAY,
    DAYS_PER_WEEK,
    SEMESTER_WEEKS,
    SEMESTER_MILESTONES,
)
from rpg.metabolism import (
    init_character_state,
    simulate_end_of_day_metabolism,
    simulate_timeskip,
    _upgrade_legacy_char_state,
)
from rpg.narrative import select_present_girls, build_scene_opening
from rpg.llm import generate_scene_opening_with_claude


def _recent_story_snippets(story_log: List[Dict[str, Any]]) -> List[str]:
    """Extracts last 2 turns of narrative context for slice-of-life continuity."""
    snippets: List[str] = []
    for entry in story_log[-2:]:
        scene_txt = entry.get("scene_text") or (
            f"{entry.get('intro', '')}\n\n{entry.get('hook', '')}".strip()
        )
        out_txt = entry.get("outcome") or ""
        combined = f"[{entry.get('header', '')}]\n{scene_txt}\n{out_txt}".strip()
        if combined:
            snippets.append(combined[:1800])
    return snippets


def create_new_game(
    player_name: str = "Leo",
    seed: int = 2026,
    llm_config: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Creates a clean initial RPG game state with Leo as protagonist."""
    player_name = "Leo"
    rng = random.Random(seed)
    char_states = {cid: init_character_state(cid) for cid in CHARACTERS}
    secrets_known = {"bet": False, "heartbreaker": False, "lantern_dice": False}

    week = 1
    day = 1
    slot_idx = 1  # Afternoon Café Shift
    location_id = "gilded_finch"

    present_ids = ["delphine", "nessa"]
    current_scene = build_scene_opening(
        player_name=player_name,
        location_id=location_id,
        week=week,
        day=day,
        slot_name=SLOTS_PER_DAY[slot_idx],
        present_ids=present_ids,
        char_states=char_states,
        secrets_known=secrets_known,
        rng=rng,
    )

    llm_error = None
    if llm_config and llm_config.get("enabled"):
        claude_text, err = generate_scene_opening_with_claude(
            config=llm_config,
            player_name=player_name,
            location_id=location_id,
            week=week,
            day=day,
            slot_name=SLOTS_PER_DAY[slot_idx],
            present_ids=present_ids,
            char_states=char_states,
            secrets_known=secrets_known,
            animal_note=current_scene["animal_note"],
            recent_history=[],
        )
        if claude_text:
            current_scene["full_narrative"] = claude_text
            current_scene["generated_by"] = llm_config["model_id"]
        else:
            llm_error = err

    return {
        "player_name": "Leo",
        "seed": seed,
        "turn_count": 1,
        "week": week,
        "day": day,
        "slot_idx": slot_idx,
        "location_id": location_id,
        "characters": char_states,
        "secrets_known": secrets_known,
        "fed_at_cafe_today": [],
        "current_scene": current_scene,
        "last_timeskip_report": None,
        "awaiting_next_slot": False,
        "last_outcome_text": "",
        "last_action_ledger": "",
        "last_outcome_generated_by": "",
        "last_llm_error": llm_error,
        "daily_metabolism_notes": [],
        "story_log": [
            {
                "turn": 1,
                "header": f"Week 1, Day 1 — {SLOTS_PER_DAY[slot_idx]} @ The Gilded Finch",
                "scene_text": current_scene["full_narrative"],
                "outcome": None,
                "spotlights": current_scene["spotlights"],
            }
        ],
    }


def ensure_game_state(llm_config: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Initializes st.session_state['rpg_state'] if absent and upgrades older save schemas seamlessly."""
    if "rpg_state" not in st.session_state:
        st.session_state["rpg_state"] = create_new_game(llm_config=llm_config)
    game = st.session_state["rpg_state"]
    game["player_name"] = "Leo"

    for cstate in game.get("characters", {}).values():
        _upgrade_legacy_char_state(cstate)

    sc = game.get("current_scene", {})
    if "full_narrative" not in sc:
        sc["full_narrative"] = f"{sc.get('intro', '')}\n\n{sc.get('interaction_hook', '')}".strip()
    game.setdefault("last_action_ledger", "")
    game.setdefault("last_outcome_generated_by", "")
    game.setdefault("last_timeskip_report", None)
    return game


def advance_to_next_slot(
    game: Dict[str, Any],
    next_location_id: str,
    preferred_girl: str = "auto",
    llm_config: Optional[Dict[str, Any]] = None,
) -> None:
    """Advances time by one slot, runs end-of-day metabolism on night transitions, and opens next scene."""
    rng = random.Random(game["seed"] + game["turn_count"] * 7919)

    for cstate in game["characters"].values():
        cstate["current_meal_kcal"] = max(0.0, cstate["current_meal_kcal"] * 0.35)

    game["slot_idx"] += 1
    game["daily_metabolism_notes"] = []
    game["last_llm_error"] = None
    game["last_timeskip_report"] = None

    if game["slot_idx"] >= len(SLOTS_PER_DAY):
        notes = simulate_end_of_day_metabolism(
            all_char_states=game["characters"],
            week=game["week"],
            day=game["day"],
            interacted_today_at_cafe=game["fed_at_cafe_today"],
            rng=rng,
        )
        game["daily_metabolism_notes"] = notes
        game["fed_at_cafe_today"] = []
        game["slot_idx"] = 0
        game["day"] += 1
        if game["day"] > DAYS_PER_WEEK:
            game["day"] = 1
            game["week"] = min(SEMESTER_WEEKS, game["week"] + 1)

    game["location_id"] = next_location_id
    game["turn_count"] += 1
    game["awaiting_next_slot"] = False
    game["last_outcome_text"] = ""
    game["last_action_ledger"] = ""
    game["last_outcome_generated_by"] = ""

    present_ids = select_present_girls(
        location_id=game["location_id"],
        week=game["week"],
        slot_idx=game["slot_idx"],
        char_states=game["characters"],
        rng=rng,
        preferred_girl=preferred_girl,
    )

    scene = build_scene_opening(
        player_name="Leo",
        location_id=game["location_id"],
        week=game["week"],
        day=game["day"],
        slot_name=SLOTS_PER_DAY[game["slot_idx"]],
        present_ids=present_ids,
        char_states=game["characters"],
        secrets_known=game["secrets_known"],
        rng=rng,
    )

    if llm_config and llm_config.get("enabled"):
        prior_hist = _recent_story_snippets(game["story_log"])
        claude_text, err = generate_scene_opening_with_claude(
            config=llm_config,
            player_name="Leo",
            location_id=game["location_id"],
            week=game["week"],
            day=game["day"],
            slot_name=SLOTS_PER_DAY[game["slot_idx"]],
            present_ids=present_ids,
            char_states=game["characters"],
            secrets_known=game["secrets_known"],
            animal_note=scene["animal_note"],
            recent_history=prior_hist,
        )
        if claude_text:
            scene["full_narrative"] = claude_text
            scene["generated_by"] = llm_config["model_id"]
        else:
            game["last_llm_error"] = err

    game["current_scene"] = scene

    milestone = SEMESTER_MILESTONES.get(game["week"])
    milestone_prefix = (
        f"📌 **{milestone['title']}** — *{milestone['summary']}*\n\n"
        if (milestone and game["day"] == 1 and game["slot_idx"] == 0)
        else ""
    )

    game["story_log"].append(
        {
            "turn": game["turn_count"],
            "header": f"Week {game['week']}, Day {game['day']} — {SLOTS_PER_DAY[game['slot_idx']]}",
            "scene_text": milestone_prefix + scene["full_narrative"],
            "outcome": None,
            "spotlights": scene["spotlights"],
        }
    )


def execute_multiweek_timeskip(
    game: Dict[str, Any],
    days_to_skip: int,
    regime_key: str = "generous_barista",
    next_location_id: str = "gilded_finch",
    focus_girls: Optional[List[str]] = None,
    include_thanksgiving_feast: bool = False,
    thanksgiving_kcal_scale: float = 1.0,
    llm_config: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Runs a multi-week (14–21 days) to 1-month+ (30–60 days) physiological time skip,
    updates all 8 girls' weights, Body Fat %, and measurements, and generates a post-skip reunion scene!
    """
    rng = random.Random(game["seed"] + game["turn_count"] * 4253 + days_to_skip)

    report = simulate_timeskip(
        all_char_states=game["characters"],
        start_week=game["week"],
        start_day=game["day"],
        days_to_skip=days_to_skip,
        regime_key=regime_key,
        rng=rng,
        focus_girls=focus_girls,
        include_thanksgiving_feast=include_thanksgiving_feast,
        thanksgiving_kcal_scale=thanksgiving_kcal_scale,
    )

    game["week"] = report["new_week"]
    game["day"] = report["new_day"]
    game["slot_idx"] = 1  # Land right on Afternoon Café Shift (or chosen venue)
    game["location_id"] = next_location_id
    game["turn_count"] += 1
    game["fed_at_cafe_today"] = []
    game["daily_metabolism_notes"] = report["wardrobe_notes"][-4:]  # Show most recent wardrobe incidents
    game["last_timeskip_report"] = report
    game["awaiting_next_slot"] = False
    game["last_outcome_text"] = ""
    game["last_action_ledger"] = ""
    game["last_outcome_generated_by"] = ""
    game["last_llm_error"] = None

    # Pick up to 3 girls to spotlight in the post-skip scene (prioritizing focus_girls or top gainers)
    if focus_girls:
        present_ids = [g for g in focus_girls if g in CHARACTERS][:3]
        if len(present_ids) < 2:
            extra = select_present_girls(next_location_id, game["week"], 1, game["characters"], rng)
            for eg in extra:
                if eg not in present_ids and len(present_ids) < 3:
                    present_ids.append(eg)
    else:
        sorted_gainers = sorted(report["per_girl"], key=lambda r: r["delta_kg"], reverse=True)
        present_ids = [r["id"] for r in sorted_gainers[:3]]

    scene = build_scene_opening(
        player_name="Leo",
        location_id=game["location_id"],
        week=game["week"],
        day=game["day"],
        slot_name=SLOTS_PER_DAY[game["slot_idx"]],
        present_ids=present_ids,
        char_states=game["characters"],
        secrets_known=game["secrets_known"],
        rng=rng,
        timeskip_report=report,
    )

    if llm_config and llm_config.get("enabled"):
        prior_hist = _recent_story_snippets(game["story_log"])
        claude_text, err = generate_scene_opening_with_claude(
            config=llm_config,
            player_name="Leo",
            location_id=game["location_id"],
            week=game["week"],
            day=game["day"],
            slot_name=SLOTS_PER_DAY[game["slot_idx"]],
            present_ids=present_ids,
            char_states=game["characters"],
            secrets_known=game["secrets_known"],
            animal_note=scene["animal_note"],
            recent_history=prior_hist,
            timeskip_report=report,
        )
        if claude_text:
            scene["full_narrative"] = claude_text
            scene["generated_by"] = llm_config["model_id"]
        else:
            game["last_llm_error"] = err

    game["current_scene"] = scene
    tg_badge = " (+ 🦃 Thanksgiving Feast)" if report["thanksgiving_days_included"] > 0 else ""

    game["story_log"].append(
        {
            "turn": game["turn_count"],
            "header": f"⏭️ +{days_to_skip}-Day Time Skip{tg_badge} → Week {game['week']}, Day {game['day']}",
            "scene_text": scene["full_narrative"],
            "outcome": None,
            "spotlights": scene["spotlights"],
        }
    )
    return report


def export_save_json(game: Dict[str, Any]) -> str:
    """Serializes game state to portable JSON."""
    return json.dumps(game, indent=2)


def import_save_json(raw_json: str) -> Dict[str, Any]:
    """Deserializes and validates uploaded JSON save file, upgrading legacy schemas."""
    loaded = json.loads(raw_json)
    required = {"player_name", "week", "day", "slot_idx", "characters", "current_scene"}
    if not required.issubset(loaded.keys()):
        raise ValueError("Invalid Caldemere RPG save file format.")
    for cstate in loaded.get("characters", {}).values():
        _upgrade_legacy_char_state(cstate)
    sc = loaded.get("current_scene", {})
    if "full_narrative" not in sc:
        sc["full_narrative"] = f"{sc.get('intro', '')}\n\n{sc.get('interaction_hook', '')}".strip()
    loaded["player_name"] = "Leo"
    loaded.setdefault("last_timeskip_report", None)
    return loaded
