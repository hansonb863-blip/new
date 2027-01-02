"""
Continuity & Narrative Cohesion Engine (v15) for Caldemere Café Chronicles:
  1. Per-Heroine Episodic Memory (`episodic_memory` & `compute_heroine_continuity_delta`)
  2. Tail-Preserving Multi-Turn Story Snippets & Anti-Echo Dialogue Guard
  3. Permanent Campaign Beat Sheet (`campaign_beat_sheet` — Rolling "Story So Far" Ledger)
  4. Smart Adaptive Thinking Effort (`auto` -> `medium` for 1–2 girl prose, `high` for 3-girl / gala / timeskip)
  5. Next-Morning Secret Hideaway Gossip & Cross-Character Callbacks (`last_night_hideaway_digest`)
"""

import random
import re
from typing import Dict, Any, List, Optional, Tuple

from rpg.data import CHARACTERS, LOCATIONS, DAYS_PER_WEEK, HEROINE_REVEALING_UNLOCK_DAYS
from rpg.canadian_calendar import get_daily_canadian_weather

SMART_EFFORT_LEVELS: List[str] = ["auto", "low", "medium", "high", "xhigh", "max"]
MAX_CAMPAIGN_BEATS: int = 18
MAX_HEROINE_MOMENTS: int = 4


def _abs_day(week: int, day: int) -> int:
    return max(1, (int(week) - 1) * DAYS_PER_WEEK + int(day))


# ==============================================================================
# 1. SMART ADAPTIVE THINKING EFFORT (AUTO -> MEDIUM / HIGH BY SCENE COMPLEXITY)
# ==============================================================================
def resolve_scene_thinking_effort(
    configured_effort: str,
    present_ids: List[str],
    location_id: str,
    week: int,
    day: int = 1,
    seed: int = 2026,
    is_timeskip: bool = False,
) -> Tuple[str, str]:
    """
    Resolves the optimal Claude Sonnet 5.6 Adaptive Thinking Effort for the current turn.
    When `configured_effort == 'auto'` (the v15 default):
      - Selects 'high' for 3-girl scenes, multi-week time skips, Valecourt formal galas,
        and multi-girl Canadian Holiday Feast days.
      - Selects 'medium' for 1-on-1 (including Delphine's nightly Velvet Mezzanine hideaway)
        and 2-girl scenes for lush sensory description with fast ~6–10s response latency.
    Returns (resolved_api_effort, human_readable_badge).
    """
    eff = (configured_effort or "auto").strip().lower()
    if eff in ("low", "medium", "high", "xhigh", "max"):
        return eff, f"{eff} (manual)"

    weather = get_daily_canadian_weather(week, day, seed)
    active_hol = weather.get("active_holiday")

    if is_timeskip:
        return "high", "auto → high (time-skip montage)"
    if len(present_ids) >= 3:
        return "high", "auto → high (3-heroine choreography)"
    if location_id in ("valecourt_house", "caldemere_grand_pavilion"):
        return "high", "auto → high (university gala / ballroom choreography)"
    if active_hol and active_hol.get("is_feast_holiday") and len(present_ids) >= 2:
        return "high", "auto → high (holiday banquet scene)"
    return "medium", "auto → medium (1–2 heroine literary prose)"


# ==============================================================================
# 2. PER-HEROINE EPISODIC MEMORY & DELTA-SINCE-LAST-SEEN TRACKER
# ==============================================================================
def init_heroine_episodic_memory(cid: str) -> Dict[str, Any]:
    """Creates a clean per-heroine episodic memory dictionary."""
    spec = CHARACTERS[cid]
    return {
        "ever_met_onscreen": False,
        "last_seen_turn": 0,
        "last_seen_week": 1,
        "last_seen_day": 1,
        "last_seen_date_str": "Sep 07",
        "last_seen_slot_name": "",
        "last_seen_location_id": "",
        "last_seen_weight_kg": round(float(spec["base_weight_kg"]), 2),
        "last_seen_bf_pct": round(float(spec["base_bf_pct"]), 1),
        "last_seen_stage": 0,
        "last_seen_rolls_badge": "",
        "last_seen_outfit_key": "",
        "last_seen_outfit_label": "",
        "last_replaced_count": 0,
        "last_broken_outfit_label": "",
        "last_broken_date_str": "",
        "last_treat_summary": "",
        "last_action_summary": "",
        "recent_moments": [],
    }


def ensure_heroine_episodic_memory(cid: str, char_state: Dict[str, Any]) -> Dict[str, Any]:
    """Upgrades legacy character states seamlessly with `episodic_memory`."""
    mem = char_state.get("episodic_memory")
    defaults = init_heroine_episodic_memory(cid)
    if not isinstance(mem, dict):
        char_state["episodic_memory"] = defaults
        return defaults
    for k, v in defaults.items():
        mem.setdefault(k, v)
    return mem


def compute_heroine_continuity_delta(
    cid: str,
    char_state: Dict[str, Any],
    spot: Dict[str, Any],
    week: int,
    day: int,
    turn_count: int,
    seed: int = 2026,
) -> Dict[str, Any]:
    """
    Computes what changed for THIS specific heroine since Leo last saw her on-screen,
    bridging multi-day gaps when solo after-close scenes or other campus visits intervened.
    """
    mem = ensure_heroine_episodic_memory(cid, char_state)
    spec = CHARACTERS[cid]
    fname = spec["name"].split()[0]
    m = spot["metrics"]
    folds_badge = spot.get("anatomy_folds", {}).get("summary_badge", "")
    rep_total = len(char_state.get("replaced_outfits", {}))
    cur_outfit_rep = spot.get("outfit_fit", {}).get("times_replaced", 0)

    if not mem.get("ever_met_onscreen"):
        return {
            "has_prior_encounter": False,
            "days_since_seen": 0,
            "turns_since_seen": 0,
            "delta_kg_since_seen": 0.0,
            "delta_bf_since_seen": 0.0,
            "stage_crossed": False,
            "prev_stage": 0,
            "new_replacements_since_seen": 0,
            "new_rolls_debuted": False,
            "summary_pill": "✨ First On-Screen Scene Together",
            "procedural_clause": "",
            "claude_block": (
                f"- **Per-Heroine Episodic Continuity:** This is {fname}'s first active on-screen scene with Leo this academic year."
            ),
            "recent_moments": list(mem.get("recent_moments", [])),
        }

    days_gap = max(0, _abs_day(week, day) - _abs_day(mem["last_seen_week"], mem["last_seen_day"]))
    turns_gap = max(0, int(turn_count) - int(mem.get("last_seen_turn", 0)))
    d_kg = round(float(m["true_weight_kg"]) - float(mem["last_seen_weight_kg"]), 2)
    d_bf = round(float(m["body_fat_pct"]) - float(mem["last_seen_bf_pct"]), 1)
    prev_stage = int(mem.get("last_seen_stage", 0))
    stage_crossed = int(m["stage"]) > prev_stage
    new_reps = max(0, rep_total - int(mem.get("last_replaced_count", 0)))
    prev_rolls = mem.get("last_seen_rolls_badge", "")
    new_rolls = bool(
        spot.get("anatomy_folds", {}).get("has_permanent_rolls")
        and folds_badge != prev_rolls
    )

    last_loc_name = LOCATIONS.get(mem.get("last_seen_location_id", ""), {}).get("name", "campus")
    last_when = f"W{mem['last_seen_week']}D{mem['last_seen_day']} ({mem.get('last_seen_date_str', '')})"

    pill_parts: List[str] = [f"Last seen { 'earlier today' if days_gap == 0 else ( 'yesterday' if days_gap == 1 else f'{days_gap}d ago' ) }"]
    if abs(d_kg) >= 0.25:
        pill_parts.append(f"{d_kg:+.1f} kg since last seen")
    if stage_crossed:
        pill_parts.append(f"Stage {prev_stage}→{m['stage']}!")
    if new_reps > 0:
        pill_parts.append(f"+{new_reps} outfit replaced")
    summary_pill = " · ".join(pill_parts)

    # Build natural procedural callback sentence when meaningful change occurred since their last encounter
    proc_bits: List[str] = []
    if days_gap >= 2 and d_kg >= 0.85:
        proc_bits.append(
            f"Since Leo last saw her {days_gap} days ago at {last_loc_name} ({last_when}), **{fname}** has put on another "
            f"**+{d_kg:.1f} kg of real permanent tissue** (now {m['true_weight_kg']:.1f} kg, {m['body_fat_pct']:.1f}% BF)"
        )
        if stage_crossed:
            proc_bits[-1] += f", crossing unmistakably into **{m['stage_label'].split('(')[0].strip()}**"
        proc_bits[-1] += "."
    elif stage_crossed and d_kg >= 0.35:
        proc_bits.append(
            f"Compared to their last encounter ({last_when}), **{fname}** has crossed into **{m['stage_label'].split('(')[0].strip()}** "
            f"({d_kg:+.2f} kg real tissue since last seen)."
        )

    if new_reps > 0 and cur_outfit_rep > 0:
        proc_bits.append(
            f"She's wearing a freshly purchased **upsized replacement #{cur_outfit_rep}** of her *{spot['outfit_label']}* after "
            f"bursting the tighter original, tugging the crisp new seams self-consciously so Leo won't notice the size jump."
        )
    elif new_rolls and days_gap >= 1 and d_kg >= 0.6:
        proc_bits.append(
            f"Even before ordering, new contours have settled in since their last talk: **{folds_badge.lower()}**."
        )

    moments_list = list(mem.get("recent_moments", []))
    moments_bullet_str = (
        "\n".join(f"    • {mm}" for mm in moments_list[-3:])
        if moments_list
        else "    • No prior logged interaction beats yet."
    )
    delta_notes: List[str] = [
        f"Last seen on {last_when} at {last_loc_name} ({days_gap} day(s) / {turns_gap} turn(s) ago).",
        f"Weight delta since Leo last saw her: {mem['last_seen_weight_kg']:.1f} kg -> {m['true_weight_kg']:.1f} kg ({d_kg:+.2f} kg permanent tissue, {d_bf:+.1f}% BF).",
    ]
    if stage_crossed:
        delta_notes.append(
            f"MILESTONE SINCE LAST SEEN: She crossed from Stage {prev_stage} into Stage {m['stage']} ({m['stage_label']}) since Leo last saw her—let her subtly react to how much fuller she feels in front of him!"
        )
    if new_reps > 0:
        delta_notes.append(
            f"NEWLY REPLACED WARDROBE SINCE LAST SEEN: She permanently retired and upsize-replaced {new_reps} broken outfit(s) since Leo last saw her (last broken: {mem.get('last_broken_outfit_label') or spot['outfit_label']})!"
        )
    if new_rolls:
        delta_notes.append(
            f"NEW ROLLS/FOLDS DEBUTED SINCE LAST SEEN: Her silhouette upgraded from '{prev_rolls or 'smooth'}' to '{folds_badge}'."
        )
    if mem.get("last_treat_summary"):
        delta_notes.append(f"Last café order with Leo: {mem['last_treat_summary']}.")

    claude_block = (
        f"- **Per-Heroine Episodic Continuity (Since Leo Last Saw {fname}):** {' '.join(delta_notes)}\n"
        f"  * Recent Personal Episodic Memories with {fname}:\n{moments_bullet_str}"
    )

    return {
        "has_prior_encounter": True,
        "days_since_seen": days_gap,
        "turns_since_seen": turns_gap,
        "delta_kg_since_seen": d_kg,
        "delta_bf_since_seen": d_bf,
        "stage_crossed": stage_crossed,
        "prev_stage": prev_stage,
        "new_replacements_since_seen": new_reps,
        "new_rolls_debuted": new_rolls,
        "summary_pill": summary_pill,
        "procedural_clause": " ".join(proc_bits),
        "claude_block": claude_block,
        "recent_moments": moments_list,
    }


def record_heroine_episodic_turn(
    cid: str,
    char_state: Dict[str, Any],
    spot: Dict[str, Any],
    week: int,
    day: int,
    slot_name: str,
    location_id: str,
    turn_count: int,
    seed: int = 2026,
    action_summary: str = "",
    treat_summary: str = "",
) -> None:
    """Snapshots a heroine's state at the end of an on-screen turn so future scenes know exact deltas."""
    mem = ensure_heroine_episodic_memory(cid, char_state)
    weather = get_daily_canadian_weather(week, day, seed)
    m = spot["metrics"]
    folds_badge = spot.get("anatomy_folds", {}).get("summary_badge", "")
    ofit = spot.get("outfit_fit", {})
    loc_short = LOCATIONS.get(location_id, {}).get("name", location_id).split("(")[0].strip()

    mem["ever_met_onscreen"] = True
    mem["last_seen_turn"] = int(turn_count)
    mem["last_seen_week"] = int(week)
    mem["last_seen_day"] = int(day)
    mem["last_seen_date_str"] = weather["month_day"]
    mem["last_seen_slot_name"] = slot_name
    mem["last_seen_location_id"] = location_id
    mem["last_seen_weight_kg"] = round(float(m["true_weight_kg"]), 2)
    mem["last_seen_bf_pct"] = round(float(m["body_fat_pct"]), 1)
    mem["last_seen_stage"] = int(m["stage"])
    mem["last_seen_rolls_badge"] = folds_badge
    mem["last_seen_outfit_key"] = spot["outfit_key"]
    mem["last_seen_outfit_label"] = spot["outfit_label"]
    mem["last_replaced_count"] = len(char_state.get("replaced_outfits", {}))

    if ofit.get("is_broken_today"):
        mem["last_broken_outfit_label"] = spot["outfit_label"]
        mem["last_broken_date_str"] = f"W{week}D{day} ({weather['month_day']})"

    if treat_summary:
        mem["last_treat_summary"] = treat_summary[:160]
    if action_summary:
        mem["last_action_summary"] = action_summary[:180]

    moment_bits = [f"W{week}D{day} ({weather['month_day']} @ {loc_short}, {m['true_weight_kg']:.1f}kg):"]
    if treat_summary:
        moment_bits.append(treat_summary[:110])
    elif action_summary:
        moment_bits.append(action_summary[:110])
    else:
        moment_bits.append(f"Wore {spot['outfit_label']}")
    if ofit.get("is_broken_today"):
        moment_bits.append(f"[BROKE {spot['outfit_label']}!]")

    moment_line = " ".join(moment_bits)
    moments = mem.setdefault("recent_moments", [])
    if not moments or moments[-1] != moment_line:
        moments.append(moment_line)
        if len(moments) > MAX_HEROINE_MOMENTS:
            del moments[:-MAX_HEROINE_MOMENTS]


# ==============================================================================
# 3. TAIL-PRESERVING TURN SNIPPETS & ANTI-ECHO DIALOGUE GUARD
# ==============================================================================
def build_tail_preserving_snippets(
    story_log: List[Dict[str, Any]],
    max_turns: int = 3,
    head_chars: int = 650,
    outcome_tail_chars: int = 1350,
) -> List[str]:
    """
    Extracts up to the last `max_turns` of story context using Head + Outcome-Tail slicing:
      - Preserves the scene header + opening setup (`head_chars`)
      - Always preserves the END (`outcome_tail_chars`) of the turn's outcome (or scene tail if no outcome yet),
        guaranteeing button pops, confessions, belly/fold habits, and spoken punchlines never get clipped off!
    """
    snippets: List[str] = []
    for entry in story_log[-max_turns:]:
        hdr = entry.get("header", "")
        scene_txt = (
            entry.get("scene_text")
            or f"{entry.get('intro', '')}\n\n{entry.get('hook', '')}".strip()
        ).strip()
        out_txt = (entry.get("outcome") or "").strip()

        if out_txt:
            s_part = scene_txt if len(scene_txt) <= head_chars else (scene_txt[:head_chars].rsplit(" ", 1)[0] + " [...]")
            o_part = (
                out_txt
                if len(out_txt) <= outcome_tail_chars
                else ("[...] " + out_txt[-outcome_tail_chars:].split(" ", 1)[-1])
            )
            combined = f"[{hdr}]\nSCENE SETUP: {s_part}\nTURN OUTCOME & ENDING BEAT: {o_part}".strip()
        else:
            if len(scene_txt) <= (head_chars + outcome_tail_chars):
                s_part = scene_txt
            else:
                h_slice = scene_txt[:head_chars].rsplit(" ", 1)[0]
                t_slice = scene_txt[-outcome_tail_chars:].split(" ", 1)[-1]
                s_part = f"{h_slice}\n[...]\n{t_slice}"
            combined = f"[{hdr}]\n{s_part}".strip()

        if combined:
            snippets.append(combined)
    return snippets


def extract_recent_anti_echo_guard(story_log: List[Dict[str, Any]], max_quotes: int = 6) -> str:
    """
    Extracts recent spoken dialogue lines from the last 2 turns so Claude Sonnet 5.6
    never echoes the same denial excuse, opening tic, or animal metaphor twice in a row.
    """
    quotes: List[str] = []
    for entry in story_log[-2:]:
        blob = f"{entry.get('scene_text') or ''}\n{entry.get('outcome') or ''}"
        found = re.findall(r'"([^"\n]{24,150})"', blob)
        for q in found:
            short_q = q.strip()
            if short_q not in quotes:
                quotes.append(short_q)
    if not quotes:
        return ""
    recent_q = quotes[-max_quotes:]
    bullets = "\n".join(f'  * "{q}"' for q in recent_q)
    return (
        "ANTI-ECHO DIALOGUE GUARD (These spoken lines appeared in the last 1–2 turns — "
        "do NOT reuse their wording, excuses, or metaphors; invent fresh phrasing!):\n"
        f"{bullets}"
    )


# ==============================================================================
# 4. PERMANENT CAMPAIGN BEAT SHEET ("STORY SO FAR" LONG-TERM LEDGER)
# ==============================================================================
def ensure_campaign_beat_sheet(game: Dict[str, Any]) -> List[Dict[str, Any]]:
    beats = game.get("campaign_beat_sheet")
    if not isinstance(beats, list):
        game["campaign_beat_sheet"] = []
        return game["campaign_beat_sheet"]
    return beats


def add_campaign_beat(
    game: Dict[str, Any],
    beat_id: str,
    week: int,
    day: int,
    icon: str,
    title: str,
    detail: str,
    priority: int = 2,
    seed: int = 2026,
) -> bool:
    """
    Appends a deduplicated canonical milestone to `game['campaign_beat_sheet']`.
    `priority=1` beats (secrets, Delphine habit escalations, first hideaway lure, major banquets)
    are protected from eviction when compacting to `MAX_CAMPAIGN_BEATS`.
    """
    beats = ensure_campaign_beat_sheet(game)
    if any(b.get("id") == beat_id for b in beats):
        return False

    weather = get_daily_canadian_weather(week, day, seed)
    beats.append(
        {
            "id": beat_id,
            "week": int(week),
            "day": int(day),
            "abs_day": _abs_day(week, day),
            "date_str": weather["month_day"],
            "icon": icon,
            "title": title,
            "detail": detail,
            "priority": int(priority),
        }
    )
    beats.sort(key=lambda b: (b.get("abs_day", 0), b.get("priority", 2)))

    if len(beats) > MAX_CAMPAIGN_BEATS:
        # Evict oldest priority >= 2 beat so priority-1 lore/habit anchors stay forever
        drop_idx = next((i for i, b in enumerate(beats[:-4]) if b.get("priority", 2) >= 2), 0)
        beats.pop(drop_idx)
    return True


def scan_and_record_campaign_beats(
    game: Dict[str, Any],
    event_hint: str = "",
) -> List[str]:
    """
    Scans live game state after actions, overnight rollovers, or time skips to automatically
    record permanent Campaign Beat Sheet milestones. Returns newly added beat titles.
    """
    ensure_campaign_beat_sheet(game)
    week = int(game.get("week", 1))
    day = int(game.get("day", 1))
    seed = int(game.get("seed", 2026))
    loc_id = game.get("location_id", "gilded_finch")
    sec = game.get("secrets_known", {})
    added_titles: List[str] = []

    def _try_add(bid: str, icon: str, title: str, detail: str, prio: int = 2) -> None:
        if add_campaign_beat(game, bid, week, day, icon, title, detail, priority=prio, seed=seed):
            added_titles.append(f"{icon} {title}")

    # 1. Secret & Hideaway milestones
    if loc_id == "vauclair_alcove" or sec.get("secret_hideaway"):
        _try_add(
            "first_velvet_mezzanine",
            "🕯️",
            "Lured Into The Vauclair Velvet Mezzanine",
            "Delphine began luring Leo upstairs alone every Monday, Wednesday, and Friday night after close in fairly revealing outfits under 'private menu-tasting' excuses.",
            prio=1,
        )
    if sec.get("lantern_dice"):
        _try_add(
            "secret_lantern_dice",
            "🎲",
            "Caught Delphine at Lantern & Dice",
            "Leo accidentally discovered Campus Queen Delphine painting and playing tabletop miniature strategy armies.",
            prio=1,
        )
    if sec.get("heartbreaker"):
        _try_add(
            "secret_heartbreaker",
            "💌",
            "Discovered 'Dear Heartbreaker'",
            "Leo spotted Delphine's secret anonymous campus romance advice column draft on her tablet.",
            prio=1,
        )
    if sec.get("bet"):
        _try_add(
            "secret_autumn_wager",
            "👑",
            "Delphine Confessed the September Wager",
            "Flustered past her breaking point, Delphine admitted Nessa's September bet hasn't been why she visits Leo for weeks.",
            prio=1,
        )

    # 2. Per-character stage, Delphine habit escalations & permanently destroyed wardrobe milestones
    from rpg.metabolism import get_character_metrics

    for cid, cstate in game.get("characters", {}).items():
        if cid not in CHARACTERS:
            continue
        spec = CHARACTERS[cid]
        fname = spec["name"]
        m = get_character_metrics(cstate)
        stage = m["stage"]

        if cid == "delphine":
            from rpg.appearance import get_delphine_stage_habit_note
            d_hab_now = get_delphine_stage_habit_note(
                cid="delphine",
                stage=stage,
                week=week,
                day=day,
                true_gain_kg=m["true_gain_kg"],
                char_state=cstate,
            )
            if d_hab_now:
                d_ph = int(d_hab_now.get("phase", 0))
                if d_ph == 0:
                    _try_add(
                        "delphine_habit_stage34",
                        "👑",
                        "Delphine's Late-Stage-2+ Breathless Belly-Rubbing Habit & Daytime Crop Tops Began",
                        f"At {m['true_weight_kg']:.1f} kg (+{m['true_gain_kg']:.1f} kg), Delphine started wearing daring daytime crop tops, acting possessive during shifts, and breathlessly guiding Leo's palms to rub her soft belly.",
                        prio=1,
                    )
                if d_ph >= 1:
                    _try_add(
                        "delphine_habit_p1_hands_arms",
                        "👑",
                        "Delphine Escalation Phase 1/3 (Late Stage 4+): Hands & Forearms Under Her Clothes",
                        f"Reaching {m['true_weight_kg']:.1f} kg (+{m['true_gain_kg']:.1f} kg), Delphine began pulling both of Leo's hands and forearms under her straining clothes against her soft belly and rolls.",
                        prio=1,
                    )
                if d_ph >= 2:
                    _try_add(
                        "delphine_habit_p2_head_embrace",
                        "💞",
                        "Delphine Escalation Phase 2/3 (Week 2+): Holding Leo's Head Into Belly / Lap / Bosom",
                        f"Two weeks into her late-Stage-4/5+ surge ({m['true_weight_kg']:.1f} kg), Delphine escalated to holding Leo's head deep into her belly, lap, and bosom—even sneaking daytime booth corners!",
                        prio=1,
                    )
                if d_ph >= 3:
                    _try_add(
                        "delphine_habit_p3_full_capture",
                        "🔥",
                        "Delphine Escalation Phase 3/3 (Week 4+): Capturing Leo Inside Her Clothes & Overlaps",
                        f"Four weeks in ({m['true_weight_kg']:.1f} kg), Delphine escalated to shoving/capturing Leo inside her clothes against her fat legs, belly, and bosom and inside her bosom-belly and belly-lap overlaps!",
                        prio=1,
                    )

        priv_days_c = int(cstate.get("private_days_with_leo", 0))
        req_rev_c = int(HEROINE_REVEALING_UNLOCK_DAYS.get(cid, 0))
        if req_rev_c > 0 and priv_days_c >= req_rev_c:
            _try_add(
                f"rev_priv_unlocked_{cid}",
                "🔓",
                f"{fname} Unlocked Her 100 Lingerie & Revealing Private Outfits ({priv_days_c} Private Days)",
                f"After {priv_days_c} 1-on-1 private days with Leo (threshold: {req_rev_c}), {fname} began wearing her 100 lingerie and fairly revealing private outfits exclusively for him.",
                prio=1,
            )

        from rpg.appearance import get_heroine_possessive_quirk
        p_quirk = get_heroine_possessive_quirk(cid, m["true_gain_kg"], stage, priv_days_c)
        if p_quirk and p_quirk["tier"] >= 2:
            _try_add(
                f"possessive_t{p_quirk['tier']}_{cid}",
                spec["emoji"],
                f"{fname}: Possessiveness Tier {p_quirk['tier']} Unlocked",
                p_quirk["badge"],
                prio=1 if p_quirk["tier"] >= 3 else 2,
            )

        for milestone_s, icon_s, label_s in [
            (3, "🍑", "Blossomed Into Full Stage-3 Curves"),
            (5, "🍰", "Reached Luxuriantly Plump Stage-5 Curves (+18+ kg)"),
            (7, "✨", "Reached Heavily Voluptuous Stage-7 Fullness (+33+ kg)"),
            (9, "👑", "Reached Ultra-Plump Stage-9 Grandeur (+50+ kg)"),
        ]:
            if stage >= milestone_s:
                _try_add(
                    f"stage_{milestone_s}_{cid}",
                    icon_s,
                    f"{fname}: {label_s}",
                    f"{fname} reached {m['true_weight_kg']:.1f} kg ({m['body_fat_pct']:.1f}% BF, +{m['true_gain_kg']:.1f} kg permanent tissue).",
                    prio=2 if milestone_s in (3, 7) else 1,
                )

        destroyed = cstate.get("destroyed_wardrobe_history", [])
        if len(destroyed) >= 1:
            first_d = destroyed[0]
            _try_add(
                f"first_broken_outfit_{cid}",
                "💥",
                f"{fname} Burst & Replaced Her First Outfit",
                f"Ruined her '{first_d['outfit_label']}' at {first_d['weight_kg']:.1f} kg (+{first_d['gain_kg']:.1f} kg) and had to permanently size up overnight.",
                prio=2,
            )
        if len(destroyed) >= 4:
            _try_add(
                f"closet_outgrown_4_{cid}",
                "🧵",
                f"{fname} Permanently Outgrew 4+ Outfits",
                f"Has now burst and permanently replaced {len(destroyed)} outfits (latest: '{destroyed[-1]['outfit_label']}' at {destroyed[-1]['weight_kg']:.1f} kg).",
                prio=2,
            )

    # 2b. Active Delphine Private VIP Invitation or Public University Event milestone
    active_ev = game.get("active_event") or game.get("current_scene", {}).get("active_event")
    if isinstance(active_ev, dict) and active_ev.get("id"):
        if active_ev.get("kind") == "ione_takeover":
            _try_add(
                f"ione_tk_{active_ev['id']}",
                "⚡",
                f"Ione's Mandatory All-Day Loft Takeover (W{week}D{day})",
                "Ione hijacked Leo's entire daytime shift 1-on-1 into her locked Cedar Sauna & Recovery Loft in a revealing recovery outfit.",
                prio=2,
            )
        elif active_ev.get("kind") == "heroine_takeover":
            tk_cid = active_ev.get("heroine_id", "")
            tk_spec = CHARACTERS.get(tk_cid, {})
            tk_first = tk_spec.get("name", tk_cid.title()).split()[0]
            tk_emoji = tk_spec.get("emoji", "🔒")
            _try_add(
                f"heroine_tk_{active_ev['id']}",
                tk_emoji,
                f"{tk_first}'s Mandatory 1-on-1 Private Takeover (W{week}D{day})",
                active_ev.get("summary", f"{tk_first} claimed Leo 1-on-1 for the entire daytime shift in her locked private spot."),
                prio=2,
            )
        elif active_ev.get("kind") == "heroine_private_invite":
            inv_cid = active_ev.get("heroine_id", "")
            inv_spec = CHARACTERS.get(inv_cid, {})
            inv_first = inv_spec.get("name", inv_cid.title()).split()[0]
            _try_add(
                f"heroine_inv_{active_ev['id']}",
                "💝",
                f"Accepted {inv_first}'s 1-on-1 Private Special-Event Invite",
                active_ev.get("summary", f"{inv_first} personally invited Leo 1-on-1 to a private milestone date."),
                prio=1,
            )
        elif active_ev.get("kind") == "delphine_private":
            _try_add(
                f"priv_inv_{active_ev['id']}",
                "💌",
                f"Accepted Delphine's Private Invite: {active_ev['short_badge'].split(':')[-1].strip()}",
                f"Delphine privately invited Leo alone to {active_ev['name']} in fancy couture under her latest 'consulting' pretext.",
                prio=1,
            )
        elif active_ev.get("kind") == "public_university":
            p_names = ", ".join(CHARACTERS[c]["name"].split()[0] for c in game.get("current_scene", {}).get("present_ids", []) if c in CHARACTERS)
            _try_add(
                f"pub_uni_{active_ev['id']}",
                "🏛️",
                f"Attended {active_ev['short_badge'].split(':')[-1].strip()}",
                f"Campus-wide university event with {p_names or 'the cast'} dressed in special-occasion & seasonal event attire.",
                prio=2,
            )

    # 3. Active Canadian Feast Holiday milestone
    weather = get_daily_canadian_weather(week, day, seed)
    hol = weather.get("active_holiday")
    if hol and hol.get("is_feast_holiday") and (event_hint in ("feast", "timeskip", "rollover") or week in (6, 8, 11, 16, 21, 27)):
        _try_add(
            f"holiday_{hol['id']}",
            "🍁",
            f"Celebrated {hol['short_badge']}",
            f"{hol['name']} brought rich seasonal specials and surging campus calorie surpluses.",
            prio=2,
        )

    return added_titles


def format_campaign_beat_sheet_for_llm(game: Dict[str, Any]) -> str:
    """Formats the permanent Campaign Beat Sheet into a compact prompt section for Claude Sonnet 5.6."""
    beats = ensure_campaign_beat_sheet(game)
    if not beats:
        return "- No major campaign milestones logged yet (opening week of the Canadian academic year)."
    lines = [
        f"  * [W{b['week']}D{b['day']} · {b['date_str']}] {b['icon']} **{b['title']}**: {b['detail']}"
        for b in beats[-MAX_CAMPAIGN_BEATS:]
    ]
    return "\n".join(lines)


# ==============================================================================
# 5. NEXT-MORNING SECRET HIDEAWAY GOSSIP & CROSS-CHARACTER CALLBACKS
# ==============================================================================
def record_hideaway_night_digest(
    game: Dict[str, Any],
    week: int,
    day: int,
    delphine_spot: Dict[str, Any],
    action_type: str = "",
    treat_label: str = "",
    kcal_added: int = 0,
) -> Dict[str, Any]:
    """
    Records what happened during tonight's After-Close Secret Hideaway (`slot_idx == 1`)
    so tomorrow morning's daytime scene (`slot_idx == 0`) can trigger cross-character gossip & callbacks!
    """
    prev = game.get("last_night_hideaway_digest")
    same_night = isinstance(prev, dict) and prev.get("week") == week and prev.get("day") == day

    m = delphine_spot["metrics"]
    ofit = delphine_spot.get("outfit_fit", {})
    hab = delphine_spot.get("delphine_habit")
    auto_habit = hab["tier"] if hab else "none"
    if action_type == "delphine_belly_habit" and auto_habit != "none":
        habit_used = auto_habit
    elif same_night and prev.get("habit_used") not in (None, "none"):
        habit_used = prev["habit_used"]
    else:
        habit_used = auto_habit

    total_kcal = (int(prev.get("kcal_eaten", 0)) if same_night else 0) + int(kcal_added)
    treats = list(prev.get("treats_eaten", [])) if same_night else []
    if treat_label and kcal_added > 60:
        treats.append(treat_label)

    digest = {
        "week": int(week),
        "day": int(day),
        "abs_day": _abs_day(week, day),
        "outfit_key": delphine_spot["outfit_key"],
        "outfit_label": delphine_spot["outfit_label"],
        "outfit_desc": delphine_spot["outfit"],
        "was_revealing": delphine_spot["outfit_key"].startswith("after_close_"),
        "broke_outfit_last_night": bool(ofit.get("is_broken_today")) or (bool(prev.get("broke_outfit_last_night")) if same_night else False),
        "replaced_overnight_labels": list(prev.get("replaced_overnight_labels", [])) if same_night else [],
        "habit_used": habit_used,
        "kcal_eaten": total_kcal,
        "treats_eaten": treats[-3:],
        "delphine_stage": int(m["stage"]),
        "delphine_weight_kg": round(float(m["true_weight_kg"]), 1),
    }
    game["last_night_hideaway_digest"] = digest
    return digest


def attach_overnight_replacements_to_hideaway_digest(
    game: Dict[str, Any],
    delphine_replaced_labels: List[str],
) -> None:
    """Attaches any outfits Delphine had to permanently replace overnight onto last night's hideaway digest."""
    dig = game.get("last_night_hideaway_digest")
    if isinstance(dig, dict) and delphine_replaced_labels:
        existing = list(dig.get("replaced_overnight_labels", []))
        for lbl in delphine_replaced_labels:
            if lbl not in existing:
                existing.append(lbl)
        dig["replaced_overnight_labels"] = existing


def build_morning_hideaway_gossip_callback(
    present_ids: List[str],
    char_states: Dict[str, Dict[str, Any]],
    spot_map: Dict[str, Dict[str, Any]],
    last_night_digest: Optional[Dict[str, Any]],
    cur_week: int,
    cur_day: int,
    slot_idx: int,
    rng: random.Random,
) -> Tuple[str, str]:
    """
    On Daytime Shift (`slot_idx == 0`) the morning after an After-Close Secret Hideaway turn,
    generates cross-character gossip & continuity callbacks tailored to who is present!
    Returns (procedural_paragraph, claude_prompt_directive).
    """
    if int(slot_idx) != 0 or not isinstance(last_night_digest, dict):
        return "", ""

    days_since = _abs_day(cur_week, cur_day) - int(last_night_digest.get("abs_day", -99))
    if days_since not in (0, 1):
        return "", ""

    hab = last_night_digest.get("habit_used", "none")
    broke = bool(last_night_digest.get("broke_outfit_last_night"))
    rep_lbls = last_night_digest.get("replaced_overnight_labels") or []
    kcal = int(last_night_digest.get("kcal_eaten", 0))
    treats = last_night_digest.get("treats_eaten") or []
    treat_str = treats[-1].split("[")[0].strip() if treats else "leftover closing-shift pastries"
    rev_lbl = last_night_digest.get("outfit_label", "her after-close outfit")

    has_delphine = "delphine" in present_ids
    has_nessa = "nessa" in present_ids
    has_elowen = "elowen" in present_ids
    has_maelys = "maelys" in present_ids

    if hab in ("stage_5_p3_full_clothes_capture", "stage_5_plus_fold_embrace"):
        habit_fact = (
            "shoved and captured Leo right inside her straining clothes—holding him pressed tight against her fat legs, "
            "heavy belly, and bosom and enveloped inside her bosom-meets-belly and belly-covers-lap overlaps"
        )
    elif hab == "stage_5_p2_head_embrace":
        habit_fact = "cradled Leo's head in both arms and held his face pressed deep into her doughy-soft belly, cushioned lap, and heavy bosom"
    elif hab == "stage_5_p1_hands_arms":
        habit_fact = "pulled both of Leo's hands and forearms under her straining clothes against her soft belly and thick waist rolls"
    elif hab == "stage_3_4_belly_play":
        habit_fact = "spent closing hour guiding Leo's warm palms to play with and knead her soft belly rolls"
    else:
        habit_fact = "lured Leo upstairs alone into her candlelit Velvet Mezzanine in a revealing outfit"
    rep_fact = (
        f" AND had to permanently retire & upsize-replace her ruined {', '.join(rep_lbls)} overnight"
        if rep_lbls
        else (" AND popped a seam/fastener on her hideaway outfit" if broke else "")
    )
    kcal_fact = f" while polishing off +{kcal:,} kcal of {treat_str}" if kcal >= 200 else ""

    claude_dir = (
        f"NEXT-MORNING SECRET HIDEAWAY CONTINUITY CALLBACK (LAST NIGHT IN THE VAUCLAIR VELVET MEZZANINE): "
        f"Just last night after close, Delphine {habit_fact} (wearing '{rev_lbl}'){kcal_fact}{rep_fact}! "
    )

    if has_delphine and has_nessa:
        d_spot = spot_map.get("delphine", {})
        rep_jab = (
            f"zeroing straight in on the brand-new upsized seams of Delphine's freshly replaced *{d_spot.get('outfit_label', 'outfit')}*"
            if (rep_lbls or d_spot.get("outfit_fit", {}).get("times_replaced", 0) > 0)
            else "catching the faint scent of mezzanine vanilla candles still clinging to Delphine's hair"
        )
        proc = (
            f"Across the counter, **Nessa** pauses mid-sip, {rep_jab} and shooting Delphine a wickedly knowing grin: "
            f"*\"Funny, Della—you vanished upstairs near the roasting loft for an awfully late 'flavor audit' last night, "
            f"and this morning you're blushing every time our favorite barista reaches for a napkin.\"* **Delphine** nearly "
            f"drops her porcelain spoon—especially when you innocently chime in to thank her for letting you test thermal "
            f"insulation upstairs after close!"
        )
        claude_dir += (
            "Have Nessa wryly tease Delphine about her late-night 'upstairs roasting-loft disappearing act' (or freshly upsized replacement seams) "
            "while oblivious Leo accidentally corroborates last night's cozy mezzanine session in front of Nessa, making Delphine stammer crimson!"
        )
        return proc, claude_dir

    if has_delphine and has_elowen:
        proc = (
            f"**Elowen** tilts her head brightly, sniffing the air beside Delphine with wide sky-blue eyes: "
            f"*\"Ooh, Big Sis, you came back to the suite super late smelling like vanilla candles and browned butter—and wait, "
            f"did you buy a brand-new bigger size of that outfit overnight?!\"* **Delphine** turns scarlet to the tips of her ears, "
            f"frantically shushing her little sister before you can mention her mezzanine settee!"
        )
        claude_dir += (
            "Have Elowen innocently blurt out that 'Big Sis' snuck back late smelling like vanilla candles and pastry butter "
            "(or point out any newly upsized replacement garment), making Delphine panic to keep her secret hideaway quiet!"
        )
        return proc, claude_dir

    if has_delphine and has_maelys:
        proc = (
            f"From her corner seat, **Maëlys** studies Delphine's flustered posture with feline amusement, murmuring softly: "
            f"*\"How curious... candlelight was still flickering behind the upper mezzanine glass an hour past closing last night, "
            f"and this morning your seams look positively tested, Della...\"* Delphine lifts her chin with burning cheeks, refusing "
            f"to admit a single detail."
        )
        claude_dir += (
            "Have Maëlys drop a quiet, velvet-voiced observation about seeing candlelight in the upper mezzanine glass long after close last night!"
        )
        return proc, claude_dir

    if has_nessa and not has_delphine:
        proc = (
            f"Spotting a trace of mezzanine vanilla-candle wax on the edge of your closing clipboard, **Nessa** props her chin "
            f"in her palm with an irrepressible grin: *\"Okay, chef, pure psychology curiosity—just how many leftover pastries did "
            f"Delphine talk herself into eating during her 'strictly academic' after-hours visit last night?\"* You earnestly "
            f"answer with a cute-animal winter-nesting parallel, making Nessa stifle a delighted laugh."
        )
        claude_dir += (
            "Even though Delphine isn't in the room right now, have Nessa playfully fish for clues from oblivious Leo about Delphine's "
            "suspiciously long after-hours visit last night!"
        )
        return proc, claude_dir

    if has_elowen and not has_delphine:
        proc = (
            f"**Elowen** leans over the glass pastry case with a bubbly giggle: *\"Hehe, Leo, did Big Sis sneak by after close "
            f"again last night? She woke up super sleepy and yelled at her closet mirror for twenty minutes this morning!\"*"
        )
        claude_dir += (
            "Have Elowen cheerfully gossip to Leo that 'Big Sis' came home late last night and argued with her tight closet mirror all morning!"
        )
        return proc, claude_dir

    if has_maelys and not has_delphine:
        proc = (
            f"**Maëlys** stirs her cup in unhurried silence, her silver-gray eyes glinting faintly: *\"You keep remarkably late "
            f"closing hours in that upper roasting loft, mon cher... small wonder certain campus royalty looks softer every week.\"*"
        )
        claude_dir += (
            "Have Maëlys subtly allude to the late-night mezzanine candlelight she noticed above the café last night."
        )
        return proc, claude_dir

    if has_delphine:
        if hab in ("stage_5_p3_full_clothes_capture", "stage_5_plus_fold_embrace"):
            habit_blush = "remembering how shamelessly she shoved and captured you inside her straining clothes against her fat legs, belly, bosom, and deep bosom-belly and belly-lap overlaps last night"
        elif hab == "stage_5_p2_head_embrace":
            habit_blush = "remembering how breathlessly she cradled and held your head pressed deep into her soft belly, wide lap, and heavy bosom last night"
        elif hab == "stage_5_p1_hands_arms":
            habit_blush = "remembering how she pulled both of your hands and forearms beneath her straining clothes against her soft belly and rolls last night"
        elif hab == "stage_3_4_belly_play":
            habit_blush = "remembering how she guided both of your warm palms over her pillowy belly rolls on the mezzanine settee last night"
        else:
            habit_blush = "remembering her daring after-close mezzanine outfit from just hours ago"
        proc = (
            f"Under bright daytime café light, **Delphine** averts her sapphire eyes with a sudden heated blush—{habit_blush}—"
            f"especially when you greet her with the exact same serene, oblivious warmth as if last night's private upstairs "
            f"session were routine barista shift-work."
        )
        claude_dir += (
            "Have Delphine blush fiercely in daylight over last night's private mezzanine intimacy while Leo greets her with 100% earnest, oblivious normalcy!"
        )
        return proc, claude_dir

    return "", ""
