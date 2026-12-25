"""Streamlit session state management, time advancement, and JSON save/load."""

import json
import random
from typing import Dict, Any, List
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


def create_new_game(player_name: str = "Leo", seed: int = 2026) -> Dict[str, Any]:
    """Creates a clean initial RPG game state."""
    rng = random.Random(seed)
    char_states = {cid: init_character_state(cid) for cid in CHARACTERS}
    secrets_known = {"bet": False, "heartbreaker": False, "lantern_dice": False}

    # Start on Week 1, Day 1, Afternoon Café Shift at The Gilded Finch!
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


def ensure_game_state() -> Dict[str, Any]:
    """Initializes st.session_state['rpg_state'] if absent."""
    if "rpg_state" not in st.session_state:
        st.session_state["rpg_state"] = create_new_game()
    return st.session_state["rpg_state"]


def advance_to_next_slot(
    game: Dict[str, Any],
    next_location_id: str,
    preferred_girl: str = "auto",
) -> None:
    """Advances time by one slot, runs accurate end-of-day metabolism on night transitions, and opens next scene."""
    rng = random.Random(game["seed"] + game["turn_count"] * 7919)

    # Clear immediate stomach fullness between slots (digested into daily balance)
    for cstate in game["characters"].values():
        cstate["current_meal_kcal"] = max(0.0, cstate["current_meal_kcal"] * 0.35)

    game["slot_idx"] += 1
    game["daily_metabolism_notes"] = []

    if game["slot_idx"] >= len(SLOTS_PER_DAY):
        # End of Day -> Run physiological energy balance across all 8 girls!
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

    # Default Afternoon slot to The Gilded Finch unless player specifically picked elsewhere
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
    game["current_scene"] = scene

    milestone = SEMESTER_MILESTONES.get(game["week"])
    milestone_prefix = f"📌 **{milestone['title']}** — *{milestone['summary']}*\n\n" if (milestone and game["day"] == 1 and game["slot_idx"] == 0) else ""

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
