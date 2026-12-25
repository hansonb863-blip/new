"""Streamlit session state management, Claude Sonnet 5.6 hooks, time advancement, and JSON save/load."""

import json
import random
from typing import Dict, Any, Optional
import streamlit as st

from rpg.data import (
    CHARACTERS,
    SLOTS_PER_DAY,
    DAYS_PER_WEEK,
    SEMESTER_WEEKS,
    SEMESTER_MILESTONES,
)
from rpg.metabolism import init_character_state, simulate_end_of_day_metabolism
from rpg.narrative import select_present_girls, build_scene_opening
from rpg.llm import generate_scene_opening_with_claude


def create_new_game(
    player_name: str = "Leo",
    seed: int = 2026,
    llm_config: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Creates a clean initial RPG game state, using Claude Sonnet 5.6 when API key is present."""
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
        )
        if claude_text:
            current_scene["interaction_hook"] = claude_text
            current_scene["generated_by"] = llm_config["model_id"]
        else:
            llm_error = err

    return {
        "player_name": player_name,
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
        "awaiting_next_slot": False,
        "last_outcome_text": "",
        "last_llm_error": llm_error,
        "daily_metabolism_notes": [],
        "story_log": [
            {
                "turn": 1,
                "header": f"Week 1, Day 1 — {SLOTS_PER_DAY[slot_idx]} @ The Gilded Finch",
                "intro": current_scene["intro"],
                "hook": current_scene["interaction_hook"],
                "outcome": None,
                "spotlights": current_scene["spotlights"],
            }
        ],
    }


def ensure_game_state(llm_config: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Initializes st.session_state['rpg_state'] if absent."""
    if "rpg_state" not in st.session_state:
        st.session_state["rpg_state"] = create_new_game(llm_config=llm_config)
    return st.session_state["rpg_state"]


def advance_to_next_slot(
    game: Dict[str, Any],
    next_location_id: str,
    preferred_girl: str = "auto",
    llm_config: Optional[Dict[str, Any]] = None,
) -> None:
    """Advances time by one slot, runs end-of-day metabolism on night transitions, and calls Claude Sonnet 5.6."""
    rng = random.Random(game["seed"] + game["turn_count"] * 7919)

    for cstate in game["characters"].values():
        cstate["current_meal_kcal"] = max(0.0, cstate["current_meal_kcal"] * 0.35)

    game["slot_idx"] += 1
    game["daily_metabolism_notes"] = []
    game["last_llm_error"] = None

    if game["slot_idx"] >= len(SLOTS_PER_DAY):
        notes = simulate_end_of_day_metabolism(
            all_char_states=game["characters"],
            week=game["week"],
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

    present_ids = select_present_girls(
        location_id=game["location_id"],
        week=game["week"],
        slot_idx=game["slot_idx"],
        char_states=game["characters"],
        rng=rng,
        preferred_girl=preferred_girl,
    )

    scene = build_scene_opening(
        player_name=game["player_name"],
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
        claude_text, err = generate_scene_opening_with_claude(
            config=llm_config,
            player_name=game["player_name"],
            location_id=game["location_id"],
            week=game["week"],
            day=game["day"],
            slot_name=SLOTS_PER_DAY[game["slot_idx"]],
            present_ids=present_ids,
            char_states=game["characters"],
            secrets_known=game["secrets_known"],
            animal_note=scene["animal_note"],
        )
        if claude_text:
            scene["interaction_hook"] = claude_text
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
            "intro": milestone_prefix + scene["intro"],
            "hook": scene["interaction_hook"],
            "outcome": None,
            "spotlights": scene["spotlights"],
        }
    )


def export_save_json(game: Dict[str, Any]) -> str:
    """Serializes game state to portable JSON."""
    return json.dumps(game, indent=2)


def import_save_json(raw_json: str) -> Dict[str, Any]:
    """Deserializes and validates uploaded JSON save file."""
    loaded = json.loads(raw_json)
    required = {"player_name", "week", "day", "slot_idx", "characters", "current_scene"}
    if not required.issubset(loaded.keys()):
        raise ValueError("Invalid Caldemere RPG save file format.")
    return loaded
