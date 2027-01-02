"""
Streamlit session state management, atomic multi-slot manual saves, continuous auto-save
with previous-turn undo backup, daily-updating Canadian Weather & Holiday tracker,
per-heroine outfit & posture overrides, intraday bloat digestion, and multi-week time skips.
"""

from datetime import datetime
import json
import os
from pathlib import Path
import random
import re
import shutil
import tempfile
from typing import Dict, Any, Optional, List
import streamlit as st

from rpg.data import (
    CHARACTERS,
    LOCATIONS,
    PRIVATE_LOCKED_LOCATION_IDS,
    SLOTS_PER_DAY,
    INTRADAY_SLOT_HOURS,
    AFTER_CLOSE_SLOT_IDX,
    DAYS_PER_WEEK,
    SEMESTER_WEEKS,
    SEMESTER_MILESTONES,
    is_delphine_hideaway_day,
)
from rpg.canadian_calendar import get_daily_canadian_weather
from rpg.events import (
    get_active_day_event,
    resolve_event_for_day,
    get_ione_takeover_event,
    get_mandatory_takeover_event,
    scan_and_queue_heroine_milestone_invites,
    build_heroine_milestone_invite_event,
)
from rpg.leo_persona import (
    ensure_leo_speech_memory,
    draw_fresh_animal_note,
    draw_leo_cadence,
)
from rpg.metabolism import (
    init_character_state,
    get_character_metrics,
    decay_intraday_bloat,
    simulate_end_of_day_metabolism,
    simulate_timeskip,
    _upgrade_legacy_char_state,
)
from rpg.appearance import describe_female_character
from rpg.narrative import select_present_girls, build_scene_opening
from rpg.llm import generate_scene_opening_with_claude
from rpg.continuity import (
    compute_heroine_continuity_delta,
    record_heroine_episodic_turn,
    build_tail_preserving_snippets,
    extract_recent_anti_echo_guard,
    ensure_campaign_beat_sheet,
    scan_and_record_campaign_beats,
    format_campaign_beat_sheet_for_llm,
    record_hideaway_night_digest,
    attach_overnight_replacements_to_hideaway_digest,
)

AUTOSAVE_FILENAME = "autosave.save.json"
AUTOSAVE_PREV_FILENAME = "autosave_prev.save.json"
STANDARD_SLOTS = {
    "slot_1": "Slot 1",
    "slot_2": "Slot 2",
    "slot_3": "Slot 3",
}


def get_saves_directory() -> Path:
    """Returns a writable saves/ directory (project-local saves/ first, /tmp fallback on read-only hosts)."""
    project_saves = Path(__file__).resolve().parent.parent / "saves"
    try:
        project_saves.mkdir(parents=True, exist_ok=True)
        probe = project_saves / ".write_probe"
        probe.write_text("ok", encoding="utf-8")
        probe.unlink(missing_ok=True)
        return project_saves
    except Exception:
        fallback_saves = Path(tempfile.gettempdir()) / "caldemere_cafe_saves"
        fallback_saves.mkdir(parents=True, exist_ok=True)
        return fallback_saves


def _build_save_metadata(game: Dict[str, Any], label: str, reason: str = "") -> Dict[str, Any]:
    """Builds human-readable metadata summary embedded inside each save file."""
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    slot_label = SLOTS_PER_DAY[min(game.get("slot_idx", 0), len(SLOTS_PER_DAY) - 1)]
    loc_name = LOCATIONS.get(game.get("location_id", "gilded_finch"), {}).get("name", "Campus")

    highlights: List[str] = []
    char_map = game.get("characters", {})
    scored = []
    for cid, cstate in char_map.items():
        if cid in CHARACTERS:
            m = get_character_metrics(cstate)
            scored.append((m["true_gain_kg"], CHARACTERS[cid]["name"].split()[0], m["true_weight_kg"], m["body_fat_pct"]))
    scored.sort(reverse=True)
    for gain_kg, fname, tw, bf in scored[:3]:
        highlights.append(f"{fname} {tw:.1f}kg ({bf:.1f}% BF)")

    return {
        "label": label,
        "saved_at": now_str,
        "reason": reason,
        "week": game.get("week", 1),
        "day": game.get("day", 1),
        "slot_name": slot_label,
        "turn_count": game.get("turn_count", 1),
        "location_name": loc_name,
        "cast_preview": " · ".join(highlights),
    }


def _atomic_write_json(target_path: Path, payload: Dict[str, Any]) -> None:
    """Writes JSON atomically via a temporary sibling file so saves never corrupt on abrupt exit."""
    tmp_path = target_path.with_suffix(target_path.suffix + ".tmp")
    tmp_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    os.replace(tmp_path, target_path)


def trigger_autosave(game: Dict[str, Any], reason: str = "Turn update") -> Optional[Dict[str, Any]]:
    """Performs an automatic background save to saves/autosave.save.json with 1-click Undo backup."""
    if not st.session_state.get("autosave_enabled", True):
        return None
    try:
        saves_dir = get_saves_directory()
        auto_path = saves_dir / AUTOSAVE_FILENAME
        prev_path = saves_dir / AUTOSAVE_PREV_FILENAME

        if auto_path.is_file():
            shutil.copy2(auto_path, prev_path)

        meta = _build_save_metadata(game, label="Auto-Save", reason=reason)
        game["save_meta"] = meta
        _atomic_write_json(auto_path, game)
        st.session_state["last_autosave_info"] = f"{meta['saved_at']} ({reason})"
        return meta
    except Exception as exc:
        st.session_state["last_autosave_info"] = f"Auto-save warning: {exc}"
        return None


def save_to_slot(game: Dict[str, Any], slot_key: str, custom_label: str = "") -> Dict[str, Any]:
    """Saves current game state to a named manual slot (slot_1, slot_2, slot_3, or custom name)."""
    saves_dir = get_saves_directory()
    clean_key = re.sub(r"[^a-zA-Z0-9_-]+", "_", slot_key.strip().lower()).strip("_") or "quicksave"
    filename = clean_key if clean_key.endswith(".save.json") else f"{clean_key}.save.json"

    display_label = (
        custom_label.strip()
        or STANDARD_SLOTS.get(clean_key)
        or clean_key.replace("_", " ").title()
    )
    meta = _build_save_metadata(game, label=display_label, reason="Manual Save")
    payload = dict(game)
    payload["save_meta"] = meta
    _atomic_write_json(saves_dir / filename, payload)
    return meta


def list_saved_games() -> List[Dict[str, Any]]:
    """Lists all available save files on disk (Auto-Save, Previous Auto-Save, and Manual Slots) newest first."""
    saves_dir = get_saves_directory()
    entries: List[Dict[str, Any]] = []
    for fpath in saves_dir.glob("*.save.json"):
        try:
            raw = json.loads(fpath.read_text(encoding="utf-8"))
            meta = raw.get("save_meta") or _build_save_metadata(raw, label=fpath.stem)
            is_auto = fpath.name == AUTOSAVE_FILENAME
            is_prev = fpath.name == AUTOSAVE_PREV_FILENAME
            sort_priority = 0 if is_auto else (1 if is_prev else 2)
            label = (
                "⚡ Latest Auto-Save"
                if is_auto
                else ("⏪ Previous Turn Auto-Save (Undo)" if is_prev else meta.get("label", fpath.stem))
            )
            entries.append(
                {
                    "filename": fpath.name,
                    "slot_key": fpath.name.replace(".save.json", ""),
                    "label": label,
                    "is_autosave": is_auto,
                    "is_prev_autosave": is_prev,
                    "saved_at": meta.get("saved_at", ""),
                    "reason": meta.get("reason", ""),
                    "week": meta.get("week", raw.get("week", 1)),
                    "day": meta.get("day", raw.get("day", 1)),
                    "slot_name": meta.get("slot_name", ""),
                    "turn_count": meta.get("turn_count", raw.get("turn_count", 1)),
                    "location_name": meta.get("location_name", ""),
                    "cast_preview": meta.get("cast_preview", ""),
                    "mtime": fpath.stat().st_mtime,
                    "priority": sort_priority,
                }
            )
        except Exception:
            continue

    entries.sort(key=lambda e: (e["priority"], -e["mtime"]))
    return entries


def load_saved_file(filename: str) -> Dict[str, Any]:
    """Loads and validates a saved game from saves/<filename>."""
    saves_dir = get_saves_directory()
    fpath = saves_dir / filename
    if not fpath.is_file():
        raise FileNotFoundError(f"Save file not found: {filename}")
    return import_save_json(fpath.read_text(encoding="utf-8"))


def delete_saved_file(filename: str) -> bool:
    """Deletes a save file from disk."""
    saves_dir = get_saves_directory()
    fpath = saves_dir / filename
    if fpath.is_file():
        fpath.unlink()
        return True
    return False


def flip_leo_flashcard(game: Dict[str, Any], preferred_id: str = "") -> Dict[str, Any]:
    """Cycles Leo's open 'Animals Are Cute Studies' binder flashcard & speech cadence without repeating!"""
    mem = ensure_leo_speech_memory(game)
    rng = random.SystemRandom()
    new_animal = draw_fresh_animal_note(rng, speech_memory=mem, preferred_id=preferred_id)
    new_cadence = draw_leo_cadence(rng, speech_memory=mem)
    game["current_scene"]["animal_note"] = new_animal
    game["current_scene"]["leo_cadence"] = new_cadence
    return new_animal


def _recent_story_snippets(story_log: List[Dict[str, Any]]) -> List[str]:
    """Extracts last 3 turns with Head + Outcome-Tail slicing so ending button-pops, habits & punchlines never clip."""
    return build_tail_preserving_snippets(story_log, max_turns=3, head_chars=650, outcome_tail_chars=1350)


def _sanitize_removed_characters(game: Dict[str, Any]) -> None:
    """Purges removed legacy character IDs (such as 'saskia') from loaded saves and syncs missing cast keys."""
    chars = game.setdefault("characters", {})
    for stale_cid in [c for c in list(chars.keys()) if c not in CHARACTERS]:
        chars.pop(stale_cid, None)
    for cid in CHARACTERS:
        if cid not in chars:
            chars[cid] = init_character_state(cid)
    for ov_key in ("wardrobe_overrides", "posture_overrides", "underwear_overrides"):
        ov = game.get(ov_key)
        if isinstance(ov, dict):
            for stale_cid in [c for c in list(ov.keys()) if c not in CHARACTERS]:
                ov.pop(stale_cid, None)
    if isinstance(game.get("fed_at_cafe_today"), list):
        game["fed_at_cafe_today"] = [c for c in game["fed_at_cafe_today"] if c in CHARACTERS]
    if isinstance(game.get("pending_heroine_invites"), list):
        game["pending_heroine_invites"] = [
            iv for iv in game["pending_heroine_invites"] if iv.get("heroine_id") in CHARACTERS
        ]
    if game.get("location_id") not in LOCATIONS:
        game["location_id"] = "gilded_finch"
    active_ev = game.get("active_event")
    if isinstance(active_ev, dict) and active_ev.get("heroine_id") and active_ev.get("heroine_id") not in CHARACTERS:
        game["active_event"] = get_mandatory_takeover_event(
            int(game.get("week", 1)), int(game.get("day", 1)), int(game.get("seed", 2026)), char_states=chars
        )
    sc = game.get("current_scene")
    if isinstance(sc, dict) and isinstance(sc.get("present_ids"), list):
        valid_present = [c for c in sc["present_ids"] if c in CHARACTERS]
        if not valid_present:
            ev_now = game.get("active_event")
            if isinstance(ev_now, dict) and ev_now.get("heroine_id") in CHARACTERS:
                valid_present = [ev_now["heroine_id"]]
            else:
                valid_present = ["delphine"]
        sc["present_ids"] = valid_present


def refresh_scene_spotlights(game: Dict[str, Any]) -> None:
    """Recomputes live daily weather and refreshes active spotlights with current posture & outfit overrides."""
    _sanitize_removed_characters(game)
    seed = int(game.get("seed", 2026))
    week = int(game.get("week", 1))
    day = int(game.get("day", 1))
    slot_idx = min(max(0, int(game.get("slot_idx", 0))), len(SLOTS_PER_DAY) - 1)
    if slot_idx == AFTER_CLOSE_SLOT_IDX and not is_delphine_hideaway_day(day):
        slot_idx = 0
    game["slot_idx"] = slot_idx
    active_ev = game.get("active_event")
    loc_id = game.get("location_id", "gilded_finch")
    if slot_idx == AFTER_CLOSE_SLOT_IDX:
        loc_id = "vauclair_alcove"
        game["location_id"] = loc_id
        active_ev = None
        game["active_event"] = None
        if game.get("current_scene"):
            game["current_scene"]["present_ids"] = ["delphine"]
    elif active_ev and active_ev.get("kind") == "delphine_private":
        loc_id = active_ev.get("location_id", "vauclair_vip_suite")
        game["location_id"] = loc_id
        if game.get("current_scene"):
            game["current_scene"]["present_ids"] = ["delphine"]
    elif active_ev and active_ev.get("kind") in ("ione_takeover", "heroine_takeover", "heroine_private_invite"):
        tk_cid = active_ev.get("heroine_id", "ione")
        loc_id = active_ev.get("location_id", "ione_recovery_loft")
        game["location_id"] = loc_id
        if game.get("current_scene"):
            game["current_scene"]["present_ids"] = [tk_cid]
    elif loc_id not in LOCATIONS or loc_id in PRIVATE_LOCKED_LOCATION_IDS:
        loc_id = "gilded_finch"
        game["location_id"] = loc_id

    game["daily_weather"] = get_daily_canadian_weather(week, day, seed)
    w_ov = game.setdefault("wardrobe_overrides", {})
    p_ov = game.setdefault("posture_overrides", {})
    u_ov = game.setdefault("underwear_overrides", {})

    sc = game.get("current_scene", {})
    sc["daily_weather"] = game["daily_weather"]
    if sc.get("present_ids"):
        sc["spotlights"] = [
            describe_female_character(
                game["characters"][cid],
                loc_id,
                week,
                day=day,
                slot_idx=slot_idx,
                seed=seed,
                wardrobe_override=w_ov.get(cid, "auto"),
                posture_override=p_ov.get(cid, "auto"),
                underwear_override=u_ov.get(cid, "auto"),
                persist_break=True,
                active_event=active_ev,
            )
            for cid in sc["present_ids"]
            if cid in game["characters"]
        ]
        for s in sc["spotlights"]:
            s["continuity_delta"] = compute_heroine_continuity_delta(
                cid=s["id"],
                char_state=game["characters"][s["id"]],
                spot=s,
                week=week,
                day=day,
                turn_count=int(game.get("turn_count", 1)),
                seed=seed,
            )


def create_new_game(
    player_name: str = "Leo",
    seed: Optional[int] = None,
    llm_config: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Creates a clean initial RPG game state starting Labour Day Welcome Week in Canada."""
    player_name = "Leo"
    if seed is None:
        seed = random.SystemRandom().randint(1000, 99999)
    rng = random.Random(seed)
    char_states = {cid: init_character_state(cid) for cid in CHARACTERS}
    secrets_known = {"bet": False, "heartbreaker": False, "lantern_dice": False, "secret_hideaway": False}
    speech_memory = {"used_animal_ids": [], "used_lines": {}, "last_cadence_id": ""}

    week = 1
    day = 1
    slot_idx = 0  # Daytime Shift -> advances to Delphine's Secret Hideaway on Monday/Wednesday/Friday!
    daily_weather = get_daily_canadian_weather(week, day, seed)

    opening_ev = get_active_day_event(week, day)
    if opening_ev is None:
        opening_ev = get_mandatory_takeover_event(week, day, seed, char_states=char_states)
    if opening_ev is not None:
        tk_cid = opening_ev.get("heroine_id")
        if tk_cid in char_states:
            char_states[tk_cid]["private_days_with_leo"] = int(char_states[tk_cid].get("private_days_with_leo", 0)) + 1
            opening_ev = get_mandatory_takeover_event(week, day, seed, char_states=char_states) or opening_ev
        elif opening_ev.get("kind") == "delphine_private":
            char_states["delphine"]["private_days_with_leo"] = int(char_states["delphine"].get("private_days_with_leo", 0)) + 1
        location_id = opening_ev["location_id"]
    else:
        location_id = "gilded_finch"

    present_ids = select_present_girls(
        location_id=location_id,
        week=week,
        slot_idx=slot_idx,
        char_states=char_states,
        rng=rng,
        active_event=opening_ev,
    )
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
        speech_memory=speech_memory,
        slot_idx=slot_idx,
        seed=seed,
        turn_count=1,
        active_event=opening_ev,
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
            leo_cadence=current_scene.get("leo_cadence"),
            slot_idx=slot_idx,
            seed=seed,
            active_event=opening_ev,
        )
        if claude_text:
            current_scene["full_narrative"] = claude_text
            eff_tag = llm_config.get("_last_effort_badge", llm_config.get("effort", "auto"))
            current_scene["generated_by"] = f"{llm_config['model_id']} [{eff_tag}]"
        else:
            llm_error = err

    ev_hdr_tag = f" · {opening_ev['short_badge']}" if opening_ev else ""
    game = {
        "player_name": "Leo",
        "seed": seed,
        "turn_count": 1,
        "week": week,
        "day": day,
        "slot_idx": slot_idx,
        "location_id": location_id,
        "daily_weather": daily_weather,
        "wardrobe_overrides": {},
        "posture_overrides": {},
        "underwear_overrides": {},
        "characters": char_states,
        "secrets_known": secrets_known,
        "leo_speech_memory": speech_memory,
        "fed_at_cafe_today": [],
        "current_scene": current_scene,
        "last_timeskip_report": None,
        "awaiting_next_slot": False,
        "last_outcome_text": "",
        "last_action_ledger": "",
        "last_outcome_generated_by": "",
        "last_llm_error": llm_error,
        "daily_metabolism_notes": [],
        "campaign_beat_sheet": [],
        "new_campaign_beats": [],
        "last_night_hideaway_digest": None,
        "active_event": opening_ev,
        "pending_heroine_invites": [],
        "story_log": [
            {
                "turn": 1,
                "header": f"Week 1, Day 1 ({daily_weather['month_day']}{ev_hdr_tag}) — {SLOTS_PER_DAY[slot_idx]} @ {LOCATIONS[location_id]['name']}",
                "scene_text": current_scene["full_narrative"],
                "outcome": None,
                "spotlights": current_scene["spotlights"],
            }
        ],
    }
    for s in current_scene["spotlights"]:
        record_heroine_episodic_turn(
            cid=s["id"],
            char_state=char_states[s["id"]],
            spot=s,
            week=week,
            day=day,
            slot_name=SLOTS_PER_DAY[slot_idx],
            location_id=location_id,
            turn_count=1,
            seed=seed,
            action_summary="Opening Labour Day Welcome shift at The Gilded Finch",
        )
    scan_and_record_campaign_beats(game, event_hint="start")
    trigger_autosave(game, reason="New Canadian academic year started")
    return game


def ensure_game_state(llm_config: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Initializes st.session_state['rpg_state'], auto-resuming from latest autosave and upgrading legacy fields."""
    if "rpg_state" not in st.session_state:
        auto_file = get_saves_directory() / AUTOSAVE_FILENAME
        if st.session_state.get("autoload_autosave", True) and auto_file.is_file():
            try:
                loaded = load_saved_file(AUTOSAVE_FILENAME)
                st.session_state["rpg_state"] = loaded
                meta = loaded.get("save_meta", {})
                st.session_state["last_autosave_info"] = (
                    f"Auto-resumed ({meta.get('saved_at', 'latest checkpoint')})"
                )
            except Exception:
                st.session_state["rpg_state"] = create_new_game(llm_config=llm_config)
        else:
            st.session_state["rpg_state"] = create_new_game(llm_config=llm_config)

    game = st.session_state["rpg_state"]
    game["player_name"] = "Leo"
    mem = ensure_leo_speech_memory(game)

    for cstate in game.get("characters", {}).values():
        _upgrade_legacy_char_state(cstate)

    sc = game.get("current_scene", {})
    if "full_narrative" not in sc:
        sc["full_narrative"] = f"{sc.get('intro', '')}\n\n{sc.get('interaction_hook', '')}".strip()
    if "animal_note" not in sc or "foam_art" not in sc.get("animal_note", {}):
        sc["animal_note"] = draw_fresh_animal_note(random.SystemRandom(), speech_memory=mem)
    if "leo_cadence" not in sc:
        sc["leo_cadence"] = draw_leo_cadence(random.SystemRandom(), speech_memory=mem)

    game["slot_idx"] = min(max(0, int(game.get("slot_idx", 0))), len(SLOTS_PER_DAY) - 1)
    game.setdefault("secrets_known", {}).setdefault("secret_hideaway", False)
    game.setdefault("wardrobe_overrides", {})
    game.setdefault("posture_overrides", {})
    game.setdefault("underwear_overrides", {})
    game.setdefault("last_action_ledger", "")
    game.setdefault("last_outcome_generated_by", "")
    game.setdefault("last_timeskip_report", None)
    ensure_campaign_beat_sheet(game)
    game.setdefault("new_campaign_beats", [])
    game.setdefault("last_night_hideaway_digest", None)
    game.setdefault("active_event", None)
    game.setdefault("pending_heroine_invites", [])
    refresh_scene_spotlights(game)
    return game


def advance_to_next_slot(
    game: Dict[str, Any],
    next_location_id: str,
    preferred_girl: str = "auto",
    llm_config: Optional[Dict[str, Any]] = None,
    selected_event_id: str = "auto",
) -> None:
    """Advances time by one slot, updates daily Canadian weather on day rollover, opens next scene & auto-saves."""
    rng = random.Random(game["seed"] + game["turn_count"] * 7919)
    mem = ensure_leo_speech_memory(game)

    prev_slot_idx = min(max(0, int(game.get("slot_idx", 0))), len(SLOTS_PER_DAY) - 1)
    hrs_elapsed = INTRADAY_SLOT_HOURS.get(prev_slot_idx, 8.5)
    game["daily_metabolism_notes"] = []
    game["last_llm_error"] = None
    game["last_timeskip_report"] = None

    # Ensure outgoing turn's present girls (and hideaway night if advancing from slot 1 without action) are snapshotted
    prev_sc = game.get("current_scene", {})
    if not game.get("awaiting_next_slot") and prev_sc.get("spotlights"):
        prev_slot_lbl = SLOTS_PER_DAY[prev_slot_idx]
        for ps in prev_sc["spotlights"]:
            if ps["id"] in game["characters"]:
                record_heroine_episodic_turn(
                    cid=ps["id"],
                    char_state=game["characters"][ps["id"]],
                    spot=ps,
                    week=game["week"],
                    day=game["day"],
                    slot_name=prev_slot_lbl,
                    location_id=game.get("location_id", "gilded_finch"),
                    turn_count=game["turn_count"],
                    seed=game["seed"],
                )
        if prev_slot_idx == AFTER_CLOSE_SLOT_IDX:
            d_ps = next((ps for ps in prev_sc["spotlights"] if ps["id"] == "delphine"), None)
            if d_ps is not None:
                record_hideaway_night_digest(game, game["week"], game["day"], d_ps)

    # Delphine's Secret Hideaway ONLY runs after hours on Monday (1), Wednesday (3), and Friday (5)!
    goes_to_hideaway = (prev_slot_idx == 0) and is_delphine_hideaway_day(game["day"])
    if goes_to_hideaway:
        game["slot_idx"] = AFTER_CLOSE_SLOT_IDX
        for cstate in game["characters"].values():
            decay_intraday_bloat(
                cstate,
                overnight=False,
                hours_elapsed=hrs_elapsed,
                week=game["week"],
                day=game["day"],
            )
    else:
        d_broken_before_sleep = [
            binfo.get("outfit_label", okey)
            for okey, binfo in game["characters"]["delphine"].get("broken_outfits_today", {}).items()
        ]
        notes = simulate_end_of_day_metabolism(
            all_char_states=game["characters"],
            week=game["week"],
            day=game["day"],
            interacted_today_at_cafe=game["fed_at_cafe_today"],
            rng=rng,
        )
        if d_broken_before_sleep:
            attach_overnight_replacements_to_hideaway_digest(game, d_broken_before_sleep)
        game["daily_metabolism_notes"] = notes
        game["fed_at_cafe_today"] = []
        game["slot_idx"] = 0
        game["day"] += 1
        if game["day"] > DAYS_PER_WEEK:
            game["day"] = 1
            game["week"] = min(SEMESTER_WEEKS, game["week"] + 1)

    game["daily_weather"] = get_daily_canadian_weather(game["week"], game["day"], game["seed"])
    chosen_event: Optional[Dict[str, Any]] = None
    if game["slot_idx"] == AFTER_CLOSE_SLOT_IDX:
        next_location_id = "vauclair_alcove"
        preferred_girl = "delphine"
        chosen_event = None
    else:
        scan_and_queue_heroine_milestone_invites(game)
        pending_invs = [iv for iv in game.setdefault("pending_heroine_invites", []) if iv.get("heroine_id") in CHARACTERS]
        game["pending_heroine_invites"] = pending_invs

        # 1. Scheduled Delphine Private VIP Invites & Public University Events on their fixed calendar dates
        chosen_event = resolve_event_for_day(game["week"], game["day"], selected_event_id)

        # 2. Dynamic Milestone-Triggered 1-on-1 Private Special Event Invitations from any of the 6 non-Delphine heroines
        if chosen_event is None and pending_invs:
            if isinstance(selected_event_id, str) and selected_event_id.startswith("decline_milestone_invite:"):
                dec_uid = selected_event_id.split(":", 1)[1]
                game["pending_heroine_invites"] = [iv for iv in pending_invs if iv.get("invite_uid") != dec_uid]
            elif isinstance(selected_event_id, str) and selected_event_id.startswith("milestone_invite:"):
                acc_uid = selected_event_id.split(":", 1)[1]
                matched_iv = next((iv for iv in pending_invs if iv.get("invite_uid") == acc_uid), pending_invs[0])
                game["pending_heroine_invites"] = [iv for iv in pending_invs if iv.get("invite_uid") != matched_iv.get("invite_uid")]
                iv_cid = matched_iv["heroine_id"]
                game["characters"][iv_cid]["private_days_with_leo"] = int(game["characters"][iv_cid].get("private_days_with_leo", 0)) + 1
                chosen_event = build_heroine_milestone_invite_event(
                    matched_iv, game["week"], game["day"], char_state=game["characters"][iv_cid]
                )
            elif selected_event_id in ("auto", "", None):
                matched_iv = pending_invs.pop(0)
                iv_cid = matched_iv["heroine_id"]
                game["characters"][iv_cid]["private_days_with_leo"] = int(game["characters"][iv_cid].get("private_days_with_leo", 0)) + 1
                chosen_event = build_heroine_milestone_invite_event(
                    matched_iv, game["week"], game["day"], char_state=game["characters"][iv_cid]
                )

        # 3. Equal Daily 1-on-1 Special Day across all 6 non-Delphine heroines on every non-event day!
        if chosen_event is None and selected_event_id != "none":
            mand_tk = get_mandatory_takeover_event(
                game["week"], game["day"], game["seed"], char_states=game["characters"]
            )
            if mand_tk is not None:
                tk_cid = mand_tk.get("heroine_id", "ione")
                if tk_cid in game["characters"]:
                    game["characters"][tk_cid]["private_days_with_leo"] = (
                        int(game["characters"][tk_cid].get("private_days_with_leo", 0)) + 1
                    )
                chosen_event = get_mandatory_takeover_event(
                    game["week"], game["day"], game["seed"], char_states=game["characters"]
                ) or mand_tk
        elif chosen_event is not None and chosen_event.get("kind") == "delphine_private":
            game["characters"]["delphine"]["private_days_with_leo"] = (
                int(game["characters"]["delphine"].get("private_days_with_leo", 0)) + 1
            )

        scan_and_queue_heroine_milestone_invites(game)

        if chosen_event:
            next_location_id = chosen_event["location_id"]
            if chosen_event["kind"] == "delphine_private":
                preferred_girl = "delphine"
            elif chosen_event["kind"] in ("ione_takeover", "heroine_takeover", "heroine_private_invite"):
                preferred_girl = chosen_event.get("heroine_id", "ione")
        elif next_location_id not in LOCATIONS or next_location_id in PRIVATE_LOCKED_LOCATION_IDS:
            next_location_id = "gilded_finch"

    game["active_event"] = chosen_event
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
        active_event=chosen_event,
    )

    w_ov = game.setdefault("wardrobe_overrides", {})
    p_ov = game.setdefault("posture_overrides", {})
    u_ov = game.setdefault("underwear_overrides", {})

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
        speech_memory=mem,
        slot_idx=game["slot_idx"],
        seed=game["seed"],
        wardrobe_overrides=w_ov,
        posture_overrides=p_ov,
        underwear_overrides=u_ov,
        turn_count=game["turn_count"],
        last_night_hideaway_digest=game.get("last_night_hideaway_digest"),
        active_event=chosen_event,
    )

    if game["slot_idx"] == AFTER_CLOSE_SLOT_IDX:
        d_sc_spot = next((s for s in scene["spotlights"] if s["id"] == "delphine"), None)
        if d_sc_spot is not None:
            record_hideaway_night_digest(game, game["week"], game["day"], d_sc_spot)

    game["new_campaign_beats"] = scan_and_record_campaign_beats(game, event_hint="rollover")

    if llm_config and llm_config.get("enabled"):
        prior_hist = _recent_story_snippets(game["story_log"])
        anti_echo = extract_recent_anti_echo_guard(game["story_log"])
        beats_txt = format_campaign_beat_sheet_for_llm(game)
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
            leo_cadence=scene.get("leo_cadence"),
            slot_idx=game["slot_idx"],
            seed=game["seed"],
            wardrobe_overrides=w_ov,
            posture_overrides=p_ov,
            underwear_overrides=u_ov,
            turn_count=game["turn_count"],
            campaign_beats_text=beats_txt,
            anti_echo_guard=anti_echo,
            morning_gossip_directive=scene.get("morning_gossip_directive", ""),
            active_event=chosen_event,
        )
        if claude_text:
            scene["full_narrative"] = claude_text
            eff_tag = llm_config.get("_last_effort_badge", llm_config.get("effort", "auto"))
            scene["generated_by"] = f"{llm_config['model_id']} [{eff_tag}]"
        else:
            game["last_llm_error"] = err

    game["current_scene"] = scene

    milestone = SEMESTER_MILESTONES.get(game["week"])
    milestone_prefix = (
        f"📌 **{milestone['title']}** — *{milestone['summary']}*\n\n"
        if (milestone and game["day"] == 1 and game["slot_idx"] == 0)
        else ""
    )

    w_info = game["daily_weather"]
    hol_tag = f" · {w_info['active_holiday']['short_badge']}" if w_info.get("active_holiday") else ""
    if chosen_event:
        hol_tag += f" · {chosen_event['short_badge']}"
    game["story_log"].append(
        {
            "turn": game["turn_count"],
            "header": f"Week {game['week']}, Day {game['day']} ({w_info['month_day']}{hol_tag}) — {SLOTS_PER_DAY[game['slot_idx']]}",
            "scene_text": milestone_prefix + scene["full_narrative"],
            "outcome": None,
            "spotlights": scene["spotlights"],
        }
    )
    trigger_autosave(game, reason=f"Advanced to W{game['week']}D{game['day']} ({w_info['month_day']})")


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
    """Runs a multi-week to 1-month+ physiological time skip across the Canadian calendar and auto-saves immediately."""
    rng = random.Random(game["seed"] + game["turn_count"] * 4253 + days_to_skip)
    mem = ensure_leo_speech_memory(game)

    orig_w, orig_d = int(game["week"]), int(game["day"])
    report = simulate_timeskip(
        all_char_states=game["characters"],
        start_week=orig_w,
        start_day=orig_d,
        days_to_skip=days_to_skip,
        regime_key=regime_key,
        rng=rng,
        focus_girls=focus_girls,
        include_thanksgiving_feast=include_thanksgiving_feast,
        thanksgiving_kcal_scale=thanksgiving_kcal_scale,
    )

    # Tally 1-on-1 private takeover days elapsed during the skipped span so private-day unlocks & quirks stay accurate!
    sw, sd = orig_w, orig_d
    for _ in range(max(0, int(days_to_skip) - 1)):
        sd += 1
        if sd > DAYS_PER_WEEK:
            sd = 1
            sw = min(SEMESTER_WEEKS, sw + 1)
        fx_ev = get_active_day_event(sw, sd)
        if fx_ev and fx_ev.get("kind") == "delphine_private":
            game["characters"]["delphine"]["private_days_with_leo"] = int(game["characters"]["delphine"].get("private_days_with_leo", 0)) + 1
        elif fx_ev is None:
            tk_ev = get_mandatory_takeover_event(sw, sd, game["seed"], char_states=game["characters"])
            if tk_ev and tk_ev.get("heroine_id") in game["characters"]:
                tcid = tk_ev["heroine_id"]
                game["characters"][tcid]["private_days_with_leo"] = int(game["characters"][tcid].get("private_days_with_leo", 0)) + 1

    game["week"] = report["new_week"]
    game["day"] = report["new_day"]
    game["slot_idx"] = 0
    game["daily_weather"] = get_daily_canadian_weather(game["week"], game["day"], game["seed"])

    active_hol = game["daily_weather"].get("active_holiday")
    if next_location_id == "gilded_finch" and active_hol and active_hol.get("featured_location") in LOCATIONS:
        feat_loc = active_hol["featured_location"]
        if LOCATIONS[feat_loc]["is_cafe"]:
            next_location_id = feat_loc

    ts_pub_ev = get_active_day_event(game["week"], game["day"])
    if ts_pub_ev is None:
        ts_pub_ev = get_mandatory_takeover_event(game["week"], game["day"], game["seed"], char_states=game["characters"])
    if ts_pub_ev:
        if ts_pub_ev.get("kind") == "delphine_private":
            game["characters"]["delphine"]["private_days_with_leo"] = int(game["characters"]["delphine"].get("private_days_with_leo", 0)) + 1
        elif ts_pub_ev.get("kind") in ("ione_takeover", "heroine_takeover", "heroine_private_invite"):
            tcid = ts_pub_ev.get("heroine_id", "ione")
            if tcid in game["characters"]:
                game["characters"][tcid]["private_days_with_leo"] = int(game["characters"][tcid].get("private_days_with_leo", 0)) + 1
            if ts_pub_ev.get("kind") == "heroine_takeover":
                ts_pub_ev = get_mandatory_takeover_event(game["week"], game["day"], game["seed"], char_states=game["characters"]) or ts_pub_ev
        next_location_id = ts_pub_ev["location_id"]
    elif next_location_id in PRIVATE_LOCKED_LOCATION_IDS or next_location_id not in LOCATIONS:
        next_location_id = "gilded_finch"

    scan_and_queue_heroine_milestone_invites(game)

    game["active_event"] = ts_pub_ev
    game["location_id"] = next_location_id
    game["turn_count"] += 1
    game["fed_at_cafe_today"] = []
    game["daily_metabolism_notes"] = report["wardrobe_notes"][-4:]
    game["last_timeskip_report"] = report
    game["awaiting_next_slot"] = False
    game["last_outcome_text"] = ""
    game["last_action_ledger"] = ""
    game["last_outcome_generated_by"] = ""
    game["last_llm_error"] = None

    if ts_pub_ev and ts_pub_ev.get("kind") == "delphine_private":
        present_ids = ["delphine"]
    elif ts_pub_ev and ts_pub_ev.get("kind") in ("ione_takeover", "heroine_takeover", "heroine_private_invite"):
        present_ids = [ts_pub_ev.get("heroine_id", "ione")]
    elif ts_pub_ev and ts_pub_ev.get("kind") == "public_university":
        present_ids = select_present_girls(next_location_id, game["week"], 0, game["characters"], rng, active_event=ts_pub_ev)
    elif focus_girls:
        present_ids = [g for g in focus_girls if g in CHARACTERS][:3]
        if len(present_ids) < 2:
            extra = select_present_girls(next_location_id, game["week"], 0, game["characters"], rng)
            for eg in extra:
                if eg not in present_ids and len(present_ids) < 3:
                    present_ids.append(eg)
    else:
        sorted_gainers = sorted(report["per_girl"], key=lambda r: r["delta_kg"], reverse=True)
        present_ids = [r["id"] for r in sorted_gainers if r["id"] in CHARACTERS][:3]

    w_ov = game.setdefault("wardrobe_overrides", {})
    p_ov = game.setdefault("posture_overrides", {})
    u_ov = game.setdefault("underwear_overrides", {})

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
        speech_memory=mem,
        slot_idx=game["slot_idx"],
        seed=game["seed"],
        wardrobe_overrides=w_ov,
        posture_overrides=p_ov,
        underwear_overrides=u_ov,
        turn_count=game["turn_count"],
        active_event=ts_pub_ev,
    )
    game["last_night_hideaway_digest"] = None
    game["new_campaign_beats"] = scan_and_record_campaign_beats(game, event_hint="timeskip")

    if llm_config and llm_config.get("enabled"):
        prior_hist = _recent_story_snippets(game["story_log"])
        anti_echo = extract_recent_anti_echo_guard(game["story_log"])
        beats_txt = format_campaign_beat_sheet_for_llm(game)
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
            leo_cadence=scene.get("leo_cadence"),
            slot_idx=game["slot_idx"],
            seed=game["seed"],
            wardrobe_overrides=w_ov,
            posture_overrides=p_ov,
            underwear_overrides=u_ov,
            turn_count=game["turn_count"],
            campaign_beats_text=beats_txt,
            anti_echo_guard=anti_echo,
            active_event=ts_pub_ev,
        )
        if claude_text:
            scene["full_narrative"] = claude_text
            eff_tag = llm_config.get("_last_effort_badge", llm_config.get("effort", "auto"))
            scene["generated_by"] = f"{llm_config['model_id']} [{eff_tag}]"
        else:
            game["last_llm_error"] = err

    game["current_scene"] = scene
    tg_badge = " (+ 🍁 Canadian Holiday Feasts)" if report["thanksgiving_days_included"] > 0 else ""

    game["story_log"].append(
        {
            "turn": game["turn_count"],
            "header": f"⏭️ +{days_to_skip}-Day Time Skip{tg_badge} → Week {game['week']}, Day {game['day']} ({game['daily_weather']['month_day']})",
            "scene_text": scene["full_narrative"],
            "outcome": None,
            "spotlights": scene["spotlights"],
        }
    )
    trigger_autosave(game, reason=f"+{days_to_skip}-day time skip")
    return report


def export_save_json(game: Dict[str, Any]) -> str:
    """Serializes game state to portable JSON."""
    payload = dict(game)
    payload["save_meta"] = _build_save_metadata(game, label="Exported Save", reason="JSON Download")
    return json.dumps(payload, indent=2)


def import_save_json(raw_json: str) -> Dict[str, Any]:
    """Deserializes and validates uploaded JSON save file, upgrading legacy schemas."""
    loaded = json.loads(raw_json)
    required = {"player_name", "week", "day", "slot_idx", "characters", "current_scene"}
    if not required.issubset(loaded.keys()):
        raise ValueError("Invalid Caldemere RPG save file format.")
    _sanitize_removed_characters(loaded)
    for cstate in loaded.get("characters", {}).values():
        _upgrade_legacy_char_state(cstate)
    ensure_leo_speech_memory(loaded)
    sc = loaded.get("current_scene", {})
    if "full_narrative" not in sc:
        sc["full_narrative"] = f"{sc.get('intro', '')}\n\n{sc.get('interaction_hook', '')}".strip()
    loaded["player_name"] = "Leo"
    loaded.setdefault("last_timeskip_report", None)
    loaded["slot_idx"] = min(max(0, int(loaded.get("slot_idx", 0))), len(SLOTS_PER_DAY) - 1)
    loaded.setdefault("secrets_known", {}).setdefault("secret_hideaway", False)
    loaded.setdefault("wardrobe_overrides", {})
    loaded.setdefault("posture_overrides", {})
    loaded.setdefault("underwear_overrides", {})
    ensure_campaign_beat_sheet(loaded)
    loaded.setdefault("new_campaign_beats", [])
    loaded.setdefault("last_night_hideaway_digest", None)
    loaded.setdefault("active_event", None)
    loaded.setdefault("pending_heroine_invites", [])
    loaded["daily_weather"] = get_daily_canadian_weather(
        int(loaded.get("week", 1)),
        int(loaded.get("day", 1)),
        int(loaded.get("seed", 2026)),
    )
    return loaded
