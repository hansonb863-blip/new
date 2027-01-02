"""
Main Slice-of-Life Narrative & Game Master Engine powered by Anthropic Claude Sonnet 5.6 (claude-sonnet-5-6),
grounded in the Canadian Academic Calendar & Daily Weather Tracker, Canadian Holiday Event Foods & Venues,
diversified 80-outfit wardrobes, dynamic 6-posture body language, highlighted Wardrobe Malfunctions,
contrasting heroine speech patterns, trainable consumption limits, post-feast satiety hangover,
heavy-weight satiety resistance, and TEMPORARY STOMACH BLOAT vs. ACTUAL PERMANENT WEIGHT GAIN.
"""

import os
from pathlib import Path
import random
from typing import Dict, Any, List, Optional, Tuple
import httpx
import streamlit as st

from rpg.data import CHARACTERS, LOCATIONS, SEMESTER_MILESTONES, AFTER_CLOSE_SLOT_IDX
from rpg.canadian_calendar import get_daily_canadian_weather
from rpg.leo_persona import (
    LEO_SPEECH_CADENCES,
    LEO_GIRL_SPECIFIC_BANTER,
    draw_companion_animal_facts,
)
from rpg.heroine_speech import build_claude_heroine_voice_directive
from rpg.metabolism import get_character_metrics
from rpg.appearance import describe_female_character
from rpg.continuity import (
    SMART_EFFORT_LEVELS,
    resolve_scene_thinking_effort,
    compute_heroine_continuity_delta,
)

DEFAULT_CLAUDE_MODEL = "claude-sonnet-5-6"
FALLBACK_CLAUDE_MODEL = "claude-sonnet-5-5"
OPENROUTER_CLAUDE_MODEL = "anthropic/claude-sonnet-5.6"
VALID_EFFORT_LEVELS = SMART_EFFORT_LEVELS  # ['auto', 'low', 'medium', 'high', 'xhigh', 'max']


def _read_local_dotenv() -> Dict[str, str]:
    """Reads optional .env file in project root so VS Code users can store ANTHROPIC_API_KEY in .env too."""
    env_vars: Dict[str, str] = {}
    env_path = Path(__file__).resolve().parent.parent / ".env"
    if env_path.is_file():
        try:
            for raw_line in env_path.read_text(encoding="utf-8").splitlines():
                line = raw_line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                env_vars[k.strip()] = v.strip().strip('"').strip("'")
        except Exception:
            pass
    return env_vars


def resolve_api_config(
    sidebar_key: str = "",
    sidebar_effort: str = "auto",
    sidebar_provider: str = "auto",
    custom_model_override: str = "",
) -> Dict[str, Any]:
    """Resolves API key, provider (Anthropic native vs OpenRouter), model ID, and effort level reliably."""
    dotenv_map = _read_local_dotenv()

    key = sidebar_key.strip()
    if not key:
        try:
            key = str(st.secrets.get("ANTHROPIC_API_KEY", "")).strip()
        except Exception:
            key = ""
    if not key:
        try:
            key = str(st.secrets.get("OPENROUTER_API_KEY", "")).strip()
        except Exception:
            key = ""
    if not key:
        key = (
            os.environ.get("ANTHROPIC_API_KEY", "").strip()
            or os.environ.get("OPENROUTER_API_KEY", "").strip()
            or dotenv_map.get("ANTHROPIC_API_KEY", "").strip()
            or dotenv_map.get("OPENROUTER_API_KEY", "").strip()
        )

    effort = sidebar_effort if sidebar_effort in VALID_EFFORT_LEVELS else "auto"

    if sidebar_provider == "openrouter" or (sidebar_provider == "auto" and key.startswith("sk-or-")):
        provider = "openrouter"
        default_model = OPENROUTER_CLAUDE_MODEL
    else:
        provider = "anthropic"
        default_model = DEFAULT_CLAUDE_MODEL

    model_id = custom_model_override.strip() if custom_model_override.strip() else default_model

    return {
        "api_key": key,
        "provider": provider,
        "model_id": model_id,
        "effort": effort,
        "enabled": bool(key),
    }


def _describe_stage_for_novelist(
    cid: str,
    char_state: Dict[str, Any],
    location_id: str,
    week: int,
    day: int = 1,
    slot_idx: int = 0,
    seed: int = 2026,
    slot_name: str = "Daytime Campus & Café Shift",
    player_name: str = "Leo",
    wardrobe_override: str = "auto",
    posture_override: str = "auto",
    underwear_override: str = "auto",
    turn_count: int = 1,
    active_event: Optional[Dict[str, Any]] = None,
) -> str:
    """
    Translates live Python stats, 126-outfit wardrobe, 41-set underwear underlayer, build-specific rolls/folds,
    persistent broken-today / replaced outfit status, dynamic posture, and Delphine's hideaway habits for Claude Sonnet 5.6.
    """
    spec = CHARACTERS[cid]
    spot = describe_female_character(
        char_state,
        location_id,
        week,
        day=day,
        slot_idx=slot_idx,
        seed=seed,
        wardrobe_override=wardrobe_override,
        posture_override=posture_override,
        underwear_override=underwear_override,
        persist_break=False,
        active_event=active_event,
    )
    m = spot["metrics"]
    sol = spot["micro_actions"]
    posture = spot["posture"]
    malf = spot["wardrobe_malfunction"]
    folds = spot["anatomy_folds"]
    stage = m["stage"]
    bvg = m["bloat_vs_gain_state"]
    bf_note = f"{m['body_fat_pct']:.1f}% body fat ({m['delta_bf_pct']:+.1f}% from September)"

    gain_now = m["true_gain_kg"]
    permanent_body_notes_map = {
        0: (
            f"PERMANENT PHYSIQUE (STAGE 0: BASELINE / TRACE DEFINITION LOSS [<1.8 kg] — {m['true_weight_kg']:.1f} kg, +{gain_now:.1f} kg permanent tissue, {bf_note}): "
            + (
                f"Her cheeks, jawline, arms, flat stomach, hips, and legs are still completely at her crisp baseline {spec['base_build']} with zero pooch or rolls."
                if gain_now < 0.7
                else f"At most she has lost a tiny trace of razor-sharp surface ab definition, while her stomach remains flat and trim at her {spec['base_build']} with zero pooch, love-handles, or rolls."
            )
        ),
        1: (
            f"PERMANENT PHYSIQUE (STAGE 1: LOST DEFINITION, TINY POOCH ONLY NEAR LATE END [+1.8–4.5 kg] — {m['true_weight_kg']:.1f} kg, +{gain_now:.1f} kg permanent tissue, {bf_note}): "
            + (
                f"She has lost crisp abdominal and oblique definition into a smooth, un-toned midsection, with no huge outward tells and no belly pooch or waist rolls yet."
                if gain_now < 3.6
                else f"Now at the later end of Stage 1, she has lost core definition and shows her very first subtle tell—a tiny lower-belly pooch just below the navel—with zero standing waist rolls or double chin."
            )
        ),
        2: (
            f"PERMANENT PHYSIQUE (STAGE 2: EMERGING SOFT CURVES BECOMING NOTICEABLE MORE & MORE [+4.5–8 kg] — {m['true_weight_kg']:.1f} kg, +{gain_now:.1f} kg permanent tissue, {bf_note}): "
            f"You can gradually start seeing the gain more and more—her tiny lower-belly pooch has grown into a soft lower-tummy curve, her waist taper is subtly thicker, and her hips, thighs, and bust have filled out bit by bit without heavy standing rolls."
        ),
        3: (
            f"PERMANENT PHYSIQUE (STAGE 3: FULL ROUNDED GAIN [+8–12.5 kg] — {m['true_weight_kg']:.1f} kg, +{m['true_gain_kg']:.1f} kg permanent tissue, {bf_note}): "
            f"Her overall frame is visibly soft and generously curved from cheeks and arms down to her hips and permanent soft tummy."
        ),
        4: (
            f"PERMANENT PHYSIQUE (STAGE 4: HEAVY CURVY/CHUBBY GAIN [+12.5–18 kg] — {m['true_weight_kg']:.1f} kg, +{m['true_gain_kg']:.1f} kg permanent tissue, {bf_note}): "
            f"She carries a distinctly plush, heavy-curved figure with rosy round cheeks and pillowy waist rolls even on an empty stomach."
        ),
        5: (
            f"PERMANENT PHYSIQUE (STAGE 5: LUXURIANTLY PLUMP GAIN [+18–25 kg] — {m['true_weight_kg']:.1f} kg, +{m['true_gain_kg']:.1f} kg permanent tissue, {bf_note}): "
            f"She has grown unmistakably plump all over—full cheeks, soft arms, wide hips, heavy bosom resting against her upper belly, and a rounded belly draping onto her lap 24/7."
        ),
        6: (
            f"PERMANENT PHYSIQUE (STAGE 6: DEEPLY PLUMP & CUSHION-CURVED [+25–33 kg] — {m['true_weight_kg']:.1f} kg, +{m['true_gain_kg']:.1f} kg permanent tissue, {bf_note}): "
            f"She carries cushioned double-tiered waist rolls, dimpled upper arms, wide plush hips, and a heavy lap-overlapping belly 24/7."
        ),
        7: (
            f"PERMANENT PHYSIQUE (STAGE 7: HEAVILY VOLUPTUOUS & DOUGHY-SOFT [+33–41 kg] — {m['true_weight_kg']:.1f} kg, +{m['true_gain_kg']:.1f} kg permanent tissue, {bf_note}): "
            f"Her doughy-soft, heavily voluptuous figure sways warmly with every step, with a soft under-chin curve and plush belly draping heavily across her lap."
        ),
        8: (
            f"PERMANENT PHYSIQUE (STAGE 8: LAVISHLY HEAVY & PILLOWY-ROUND [+41–50 kg] — {m['true_weight_kg']:.1f} kg, +{m['true_gain_kg']:.1f} kg permanent tissue, {bf_note}): "
            f"She has blossomed into a lavishly heavy, pillowy-round figure with thick plush thighs, cushioned shoulders, and a broad soft apron of belly fullness even before breakfast."
        ),
        9: (
            f"PERMANENT PHYSIQUE (STAGE 9: SUMPTUOUSLY MASSIVE & ULTRA-PLUMP [+50+ kg] — {m['true_weight_kg']:.1f} kg, +{m['true_gain_kg']:.1f} kg permanent tissue, {bf_note}): "
            f"Carrying over +50 kg of permanent real tissue, her breathtakingly wide curves, heavy bust, and deep pillowy belly rolls fill booths and test every seam to the limit 24/7."
        ),
    }
    permanent_body_notes = permanent_body_notes_map.get(stage, permanent_body_notes_map[9])

    cap_summary = (
        f" [Live stomach fill: {m['stomach_bloat_kg']:.2f} / {m['stomach_capacity_kg']:.2f} kg comfortable limit "
        f"({m['stomach_fill_pct']:.0f}%, max push ceiling {m['max_push_capacity_kg']:.2f} kg)"
        + (
            f"; ~{m['current_meal_kcal']:,} kcal digesting -> ~+{m['pending_tissue_kg']:.2f} kg permanent tissue converting as bloat fades]"
            if m.get("pending_tissue_kg", 0.0) >= 0.04
            else "]"
        )
        if m["stomach_bloat_kg"] >= 0.05
        else ""
    )

    if bvg == "baseline_clean":
        bloat_note = (
            f"TEMPORARY BLOAT STATUS (UNBLOATED): Her stomach is settled and flat (+0.0 cm waist bloat; 0.00 / {m['stomach_capacity_kg']:.2f} kg capacity). "
            f"Her {spot['outfit']} drapes cleanly and comfortably with easy breathing room."
        )
    elif bvg == "bloat_only":
        bloat_note = (
            f"TEMPORARY BLOAT STATUS (TEMPORARY BLOAT ONLY — NOT REAL FAT GAIN): She just ate/drank +{m['total_bloat_kg']:.2f} kg "
            f"of rich café treats (+{m['stomach_bloat_kg']:.2f} kg physical bolus + +{m['glycogen_water_kg']:.2f} kg carb water){cap_summary}, "
            f"temporarily rounding ONLY her stomach/waistline (+{m['bloat_waist_cm']:.1f} cm waist fullness). "
            f"Keep her face, arms, hips, and thighs completely trim!"
        )
    elif bvg == "actual_gain_unbloated":
        bloat_note = (
            f"TEMPORARY BLOAT STATUS (ZERO ACTIVE BLOAT — 100% REAL PERMANENT GAIN): Her stomach is completely empty/settled right now "
            f"(0.00 / {m['stomach_capacity_kg']:.2f} kg), yet her {spot['outfit']} STILL sits at '{m['resting_fit_status']}' across her "
            f"hips, thighs, chest, and waist!"
        )
    else:
        bloat_note = (
            f"TEMPORARY BLOAT STATUS (ACTIVE BLOAT STACKED ON REAL GAIN): On top of her permanent +{m['true_gain_kg']:.1f} kg curves "
            f"(which already leave {spot['outfit']} at '{m['resting_fit_status']}'), +{m['total_bloat_kg']:.2f} kg of fresh pastry/drink "
            f"fullness{cap_summary} adds +{m['bloat_waist_cm']:.1f} cm of immediate belly roundness, pushing her waistband to '{m['fit_status']}'!"
        )

    rolls_folds_note = (
        f"BUILD-SPECIFIC ROLLS, FOLDS, LOVE-HANDLES & MUFFIN-TOP ({m['gain_focus_short']}): "
        f"{folds['summary_badge']}. {folds['prose_clause'] or 'No permanent fat rolls yet.'} "
        f"(Measurements: {m['bust_cm']:.0f}B-{m['resting_waist_cm']:.0f}W-{m['hips_cm']:.0f}H-{m['thigh_cm']:.0f}T cm)."
    )
    appetite_limit_note = (
        f"BUILD-SPECIFIC CONSUMPTION LIMIT & POST-FEAST APPETITE STATE ({m['build_archetype']}): "
        f"Base limit {m['base_stomach_capacity_kg']:.2f} kg -> live comfortable limit {m['stomach_capacity_kg']:.2f} kg "
        f"([{m['stretch_trained_pct']}% trained]), single-meal push ceiling {m['max_push_capacity_kg']:.2f} kg ({m['max_push_pct']}%), "
        f"live appetite: {m['appetite_status_label']} (heavy-weight hangover resistance: {m['heavy_resistance_pct']}%)."
    )
    malfunction_note = (
        f"ACTIVE OUTFIT, UNDERWEAR SET, DYNAMIC POSTURE & PERSISTENT BROKEN/REPLACED STATUS:\n"
        f"  * Outer Outfit ({spot['outfit_label']} [{spot['outfit_category']['short']}] — {malf['replacement_badge']}): {spot['outfit']}\n"
        f"  * Active Underwear Set ({spot['underwear_label']} — {spot['underwear_fit']['status_badge']}): {spot['underwear']} ({spot['underwear_fit']['prose']})\n"
        f"  * Active Posture ({posture['label']}): She {posture['prose']}.\n"
        f"  * Wardrobe Malfunction ({malf['tier_badge']} — {malf['cause_tag']}): {malf['detail']}"
    )
    req_rev_llm = int(m.get("revealing_private_unlock_days", 0))
    if req_rev_llm > 0:
        rev_status_llm = (
            "UNLOCKED & WORN ON PRIVATE DAYS"
            if m.get("revealing_private_unlocked")
            else f"LOCKED until {req_rev_llm} private days"
        )
        rev_clause_llm = f" (10-Piece Fairly Revealing Private Wardrobe: {rev_status_llm})"
    else:
        rev_clause_llm = ""
    priv_days_line = f"\n- PRIVATE 1-ON-1 DAYS WITH {player_name.upper()}: {m.get('private_days_with_leo', 0)} days{rev_clause_llm}"
    habit_note = (
        f"\n- DELPHINE'S RAPIDLY ESCALATING LATE-STAGE-4 / STAGE-5+ HABIT WITH {player_name.upper()} "
        f"({spot['delphine_habit']['badge']}): {spot['delphine_habit']['spotlight_prose']} "
        f"(STRICT PHASE FIDELITY: Match her exact current phase—Phase 1 [Weeks 0–1]: hands & forearms only; "
        f"Phase 2 [Weeks 2–3]: holding his head into her belly/lap/bosom, including daytime corner sneaks; "
        f"Phase 3 [Week 4+]: shoving/capturing him inside her clothes against her fat legs/belly/bosom & bosom-belly or belly-lap overlaps!)"
        if spot.get("delphine_habit")
        else ""
    )
    possessive_note = (
        f"\n- ESCALATING OUT-OF-THE-ORDINARY POSSESSIVE QUIRK TOWARD {player_name.upper()}: {spot['possessive_quirk']['spotlight_prose']} "
        f"(Actively dramatize this jealous/romantic behavioral quirk in her body language, dialogue, and rivalry toward any other girls present!)"
        if spot.get("possessive_quirk")
        else ""
    )

    cont_delta = compute_heroine_continuity_delta(
        cid=cid,
        char_state=char_state,
        spot=spot,
        week=week,
        day=day,
        turn_count=turn_count,
        seed=seed,
    )
    continuity_note = cont_delta["claude_block"]

    voice_directive = build_claude_heroine_voice_directive(
        cid=cid,
        char_state=char_state,
        metrics=m,
        outfit=spot["outfit"],
        location_id=location_id,
        week=week,
        slot_name=slot_name,
        player_name=player_name,
    )

    return (
        f"### {spec['name']} (Adult University Student, {spec['year']} {spec['major']} — {m['build_archetype']})\n"
        f"- Hair, Eyes & Complexion: {spec['hair']}; {spec['eyes']}; {spec['skin']}.\n"
        f"- Personality & Metabolism: {', '.join(spec['personality_tags'])} "
        f"(consumption pace {m['consumption_rate']:.2f}x, hourly intraday digestion {m['hourly_stomach_rate_pct']:.1f}%/hr). {spec['bio']}\n"
        f"- {permanent_body_notes}\n"
        f"- {rolls_folds_note}\n"
        f"- {bloat_note}\n"
        f"- {appetite_limit_note}\n"
        f"- {malfunction_note}{priv_days_line}{habit_note}{possessive_note}\n"
        f"{continuity_note}\n"
        f"- Eating Habit: When eating, she {sol['eating_habit']}.\n"
        f"{voice_directive}\n"
        f"- Warmth/Fondness toward {player_name}: {char_state['affection']}/100 | Flustered/Blushing Level: {char_state['flustered']}/100."
    )


def _build_leo_voice_variety_packet(
    player_name: str,
    present_ids: List[str],
    primary_animal: Optional[Dict[str, Any]] = None,
    leo_cadence: Optional[Dict[str, str]] = None,
) -> str:
    """Constructs a fresh, non-repeating Leo Vocal Cadence + 3-Species Cute-Animal Trivia & Foam-Art Packet."""
    rng = random.SystemRandom()
    cadence = leo_cadence or rng.choice(LEO_SPEECH_CADENCES)
    excl = [primary_animal["id"]] if (primary_animal and "id" in primary_animal) else []
    companions = draw_companion_animal_facts(rng, exclude_ids=excl, k=2)

    animal_lines: List[str] = []
    if primary_animal:
        foam_str = primary_animal.get("foam_art", "a round foam critter")
        animal_lines.append(
            f"  * PRIMARY BINDER SPECIES: **{primary_animal['animal']}** — {primary_animal['fact']} "
            f"(Custom Foam/Pastry Art Idea: {foam_str} | Sample Leo phrasing: {primary_animal['oblivious_line']})"
        )
    for idx, comp in enumerate(companions, start=1):
        animal_lines.append(
            f"  * BONUS FRESH ANIMAL FACT #{idx}: **{comp['animal']}** — {comp['fact']} "
            f"(Foam Art Idea: {comp.get('foam_art', 'round milk foam')})"
        )

    heroine_hooks: List[str] = []
    for cid in present_ids:
        if cid in LEO_GIRL_SPECIFIC_BANTER:
            sample_hook = rng.choice(LEO_GIRL_SPECIFIC_BANTER[cid])
            heroine_hooks.append(f"  * How {player_name} talks to {CHARACTERS[cid]['name'].split()[0]}: {sample_hook}")

    return (
        f"LEO'S DYNAMIC VOICE, SPEECH CADENCE, SOFTNESS-NOTICING RULE & CUTE-ANIMAL REPERTOIRE (ROTATE FRESHLY — NEVER REPEAT STOCK CATCHPHRASES):\n"
        f"- **MANDATORY SOFTNESS-OBSERVATION RULE (EVERY INTERACTION):** {player_name} ALWAYS notices when a heroine is getting physically softer "
        f"(rounder cheeks, plush waist/love-handles yielding over waistbands, fuller hips and thighs sinking into cushions, softer arms, or doughy-soft "
        f"tummy give under his palms or against strained seams) and ALWAYS mentions her growing softness out loud in warm, affectionate, richly descriptive "
        f"spoken dialogue—comparing her plush new softness earnestly to proofed sweet brioche, whipped mascarpone, or thriving cozy winter mammals with zero judgment!\n"
        f"- **Active Conversational Cadence This Turn — {cadence['label']}:** {cadence['claude_directive']}\n"
        f"- **Physical Barista/Student Micro-Habit:** {player_name} {cadence['mannerism']}.\n"
        f"- **Anti-Repetition Speech Rule:** Vary {player_name}'s phrasing richly from turn to turn! Mix tactile slice-of-life closeness, "
        f"vivid baker/proofing comparisons about her growing softness, literal-minded comfort fixes, earnest flashcard tangents, and quiet "
        f"'penguin-pebble' sincerity while remaining romantically innocent.\n"
        f"- **Fresh ETHO-204 Cute-Animal Facts Available This Turn:**\n"
        + "\n".join(animal_lines)
        + ("\n- **Heroine-Tailored Oblivious Banter Inspiration:**\n" + "\n".join(heroine_hooks) if heroine_hooks else "")
    )


def _build_slice_of_life_system_prompt(
    player_name: str,
    week: int,
    day: int,
    slot_name: str,
    location_id: str,
    present_ids: List[str],
    char_states: Dict[str, Dict[str, Any]],
    secrets_known: Dict[str, bool],
    primary_animal: Optional[Dict[str, Any]] = None,
    leo_cadence: Optional[Dict[str, str]] = None,
    gentle_mode: bool = False,
    slot_idx: int = 1,
    seed: int = 2026,
    wardrobe_overrides: Optional[Dict[str, str]] = None,
    posture_overrides: Optional[Dict[str, str]] = None,
    underwear_overrides: Optional[Dict[str, str]] = None,
    turn_count: int = 1,
    campaign_beats_text: str = "",
    morning_gossip_directive: str = "",
    active_event: Optional[Dict[str, Any]] = None,
) -> str:
    """Builds a warm, literary Canadian slice-of-life System Prompt with weather, holidays, postures & malfunctions."""
    loc = LOCATIONS[location_id]
    weather = get_daily_canadian_weather(week, day, seed)
    active_hol = weather.get("active_holiday")
    upcoming_hol = weather.get("upcoming_holiday")
    milestone = SEMESTER_MILESTONES.get(week, {})
    ms_line = f"- Campus Week Milestone: {milestone.get('title')} — {milestone.get('summary')}" if milestone else ""
    hol_line = (
        f"- ACTIVE CANADIAN HOLIDAY TODAY: **{active_hol['name']}** — {active_hol['summary']}"
        if active_hol
        else (
            f"- Next Upcoming Canadian Holiday: {upcoming_hol['short_badge']} in {upcoming_hol['days_until']} day(s) ({upcoming_hol['start_date_str']})"
            if upcoming_hol
            else ""
        )
    )
    present_names_str = ", ".join(CHARACTERS[c]["name"] for c in present_ids)

    w_ov = wardrobe_overrides or {}
    p_ov = posture_overrides or {}
    u_ov = underwear_overrides or {}
    cast_notes = "\n\n".join(
        _describe_stage_for_novelist(
            cid,
            char_states[cid],
            location_id,
            week,
            day=day,
            slot_idx=slot_idx,
            seed=seed,
            slot_name=slot_name,
            player_name=player_name,
            wardrobe_override=w_ov.get(cid, "auto"),
            posture_override=p_ov.get(cid, "auto"),
            underwear_override=u_ov.get(cid, "auto"),
            turn_count=turn_count,
            active_event=active_event,
        )
        for cid in present_ids
    )
    leo_packet = _build_leo_voice_variety_packet(
        player_name=player_name,
        present_ids=present_ids,
        primary_animal=primary_animal,
        leo_cadence=leo_cadence,
    )

    secrets_rules = (
        f"- Delphine's autumn wager with Nessa known to {player_name}? {'Yes' if secrets_known.get('bet') else 'No (keep unspoken around him; only Delphine, Nessa, and Maëlys know)'}\n"
        f"- Delphine's anonymous 'Dear Heartbreaker' column known to {player_name}? {'Yes' if secrets_known.get('heartbreaker') else 'No (keep hidden unless naturally hinted)'}\n"
        f"- Delphine's 'Lantern & Dice' miniature strategy hobby known to {player_name}? {'Yes' if secrets_known.get('lantern_dice') else 'No (keep hidden outside Lantern & Dice)'}"
    )

    bloat_vs_gain_rule = (
        "CRITICAL REALISM RULE — CANADIAN SEASONS, POSTURES, WARDROBE MALFUNCTIONS & BLOAT VS. PERMANENT GAIN:\n"
        "   - **Canadian Season & Weather Grounding:** Ground the sensory atmosphere in today's exact Canadian date, temperature/windchill (°C), "
        "snow/rain/maple leaves, and any active Canadian holiday (October Canadian Thanksgiving, Boxing Day, Winterlude, Family Day, Cabane à Sucre, etc.).\n"
        "   - **Dynamic Postures & Highlighted Wardrobe Malfunctions:** Show each heroine in her exact `Active Posture` and highlight her specific "
        "`Wardrobe Malfunction` (gapping pearl/cardigan buttons, snagged parka/track zippers, riding-up hems exposing a soft waist roll, or secretly "
        "popped/unhooked skirt clasps hidden behind binders/tablets/handbags—while Leo remains 100% innocently oblivious!).\n"
        "   - **Temporary Bloat vs. Actual Permanent Gain:** Temporary bloat affects ONLY the stomach/waistband, whereas permanent gain softens cheeks, "
        "arms, hips, thighs, chest, AND resting waist 24/7 even on an empty morning stomach.\n"
        "   - **Consumption Limit & Post-Feast Hangover:** Honor the ledger's `consumption outcome` verbatim!"
        if not gentle_mode
        else "Focus warmly on the Canadian seasonal atmosphere, each young woman's hair, eyes, posture, outfit details, cozy café habits, and lighthearted banter."
    )

    return f"""You are writing scenes for **Caldemere Café Chronicles**, an upbeat, cozy Canadian college **slice-of-life** romantic-comedy light novel set at Caldemere University (all characters are adult university women).

STORYTELLING & SCENE GUIDELINES:
1. **Very Descriptive, Tactile Canadian Slice-of-Life Interactions (EVERY TURN):**
   - Write lush, deeply descriptive everyday slice-of-life interactions filled with sensory detail: espresso steam curling past rosy cheeks, flaky pastry crumbs on lips or collarbones, porcelain spoons clinking, velvet/wooden cushions sinking deeper beneath fuller hips, fabric stretching or indenting softly as she breathes or walks beside {player_name}, warm tea sleeves between chilly fingers, and unhurried close-quarters warmth.
2. **Rich Visual, Posture & Wardrobe-Malfunction Focus on EVERY Woman Present ({present_names_str}):**
   - Give vivid, equal screen time to **each** character in the scene ({present_names_str}).
   - {bloat_vs_gain_rule}
3. **Sharply Contrasting Speech Patterns & Improvised Denial (CRITICAL VOICE RULE):**
   - **Every heroine MUST sound unmistakably different** in grammar, rhythm, contractions, punctuation, and vocabulary.
   - Follow each character's `Denial & Dialogue Improvisation Directive` below—improvising fresh, spontaneous flustered reactions directly responding to {player_name} noticing and commenting on how much softer she is getting!
4. **All-Female Campus Cast:**
   - Aside from the player character ({player_name}), only female students appear in the story or background. Do not introduce male NPCs.
5. **The Softness-Observant, Romantically Innocent Barista Protagonist ({player_name}):**
   - {player_name} is a quietly handsome, soft-spoken, unassuming university student majoring in *"Animals Are Cute Studies"* (*ETHO-204*) and working part-time at **The Gilded Finch**. While sweet-natured and romantically oblivious to seduction plots, **he ALWAYS notices whenever a girl is getting physically softer** (whether warm post-meal tummy softness or lasting new plushness in her cheeks, waist, love-handles, arms, hips, thighs, and belly rolls) **and ALWAYS mentions it out loud in very descriptive, affectionate baker/ethology detail on every single interaction!**
6. **Long-Term Continuity, Campaign Beat Sheet & Secrets:**
{secrets_rules}
- **Campaign Beat Sheet ("Story So Far" — Honor These Established Milestones Naturally):**
{campaign_beats_text or "  * Opening week of the Canadian academic year."}
{f"- **{morning_gossip_directive}**" if morning_gossip_directive else ""}

{leo_packet}

CURRENT CANADIAN CALENDAR, LIVE WEATHER & VENUE:
- Canadian Academic Calendar: Week {week}, Day {day} — **{weather['date_pretty']}** ({weather['season_label']})
- Live Daily Weather: {weather['icon']} **{weather['condition']}** | High **{weather['high_c']}°C** / Low **{weather['low_c']}°C** (Feels Like **{weather['feels_like_c']}°C**, Wind {weather['wind_kmh']} km/h — {weather['precip_note']}). {weather['layer_cue']}
{hol_line}
{f"- ACTIVE SPECIAL EVENT TODAY: **{active_event['name']}** — {active_event['claude_directive']}" if active_event else ""}
- Time Slot & Venue: {slot_name} — **{loc['name']}** ({loc['desc']})
- Delphine's Secret After-Close Hideaway Active? {"YES — Delphine lured Leo completely ALONE after closing hours into her locked Velvet Mezzanine hideaway (zero other students present), wearing a fairly revealing outfit to win her wager—and acting out her exact active habit phase from her character block below (early Stage 3–4 belly-play, OR starting at Late Stage 4 [+16+ kg] into Stage 5+: Phase 1 [Weeks 0–1] hands & forearms -> Phase 2 [Weeks 2–3] holding his head into her belly/lap/bosom -> Phase 3 [Week 4+] shoving/capturing him inside her clothes against her fat legs/belly/bosom and bosom-belly or belly-lap overlaps) while Leo stays 100% airheaded and earnest!" if (int(slot_idx) == AFTER_CLOSE_SLOT_IDX or location_id == "vauclair_alcove") else "No (daytime campus & café shift — note that if Delphine is present and in Phase 2 or Phase 3, she also sneaks bold secluded booth/corner moments with Leo during daytime shifts!)"}
{ms_line}

CHARACTERS IN THIS SCENE:
{cast_notes}

STYLE:
- Write 3 to 5 vivid, polished paragraphs of pure narrative prose and natural dialogue (no headings, bullet lists, or meta-notes)."""


def _extract_anthropic_text(content_blocks: Any) -> str:
    """Extracts visible text blocks while skipping adaptive 'thinking' / 'redacted_thinking' blocks."""
    parts: List[str] = []
    if isinstance(content_blocks, list):
        for block in content_blocks:
            if isinstance(block, dict):
                if block.get("type") == "text" and block.get("text"):
                    parts.append(str(block["text"]).strip())
            else:
                if getattr(block, "type", None) == "text" and getattr(block, "text", None):
                    parts.append(str(getattr(block, "text")).strip())
    return "\n\n".join(p for p in parts if p)


def _post_anthropic_messages(
    client: httpx.Client,
    api_key: str,
    model_id: str,
    system_prompt: str,
    user_prompt: str,
    effort: str,
    max_tokens: int = 16384,
) -> Tuple[Optional[str], str, List[str], Optional[str]]:
    """Sends a single request to Anthropic /v1/messages with automatic schema fallback on HTTP 400."""
    headers = {
        "x-api-key": api_key,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
    }
    primary_payload: Dict[str, Any] = {
        "model": model_id,
        "max_tokens": max_tokens,
        "thinking": {"type": "adaptive"},
        "output_config": {"effort": effort},
        "system": system_prompt,
        "messages": [{"role": "user", "content": user_prompt}],
    }
    clean_payload: Dict[str, Any] = {
        "model": model_id,
        "max_tokens": max_tokens,
        "system": system_prompt,
        "messages": [{"role": "user", "content": user_prompt}],
    }

    resp = client.post("https://api.anthropic.com/v1/messages", headers=headers, json=primary_payload)
    if resp.status_code == 400:
        resp = client.post("https://api.anthropic.com/v1/messages", headers=headers, json=clean_payload)

    if resp.status_code >= 400:
        return None, "http_error", [], f"Anthropic API ({resp.status_code}) on `{model_id}`: {resp.text[:320]}"

    data = resp.json()
    stop_reason = str(data.get("stop_reason") or "unknown")
    content_list = data.get("content") or []
    block_types = [str(b.get("type")) for b in content_list if isinstance(b, dict)]
    text_out = _extract_anthropic_text(content_list)
    return (text_out if text_out else None), stop_reason, block_types, None


def call_claude_sonnet_5_6(
    config: Dict[str, Any],
    system_prompt: str,
    user_prompt: str,
    gentle_system_prompt: Optional[str] = None,
) -> Tuple[Optional[str], Optional[str]]:
    """Calls Claude Sonnet 5.6 with 16K–24K token headroom and auto-recovery on max_tokens or refusal."""
    if not config.get("enabled"):
        return None, "No API key configured."

    api_key = config["api_key"]
    model_id = config["model_id"]
    effort = config["effort"]
    provider = config["provider"]

    if provider == "anthropic":
        try:
            with httpx.Client(timeout=110.0) as client:
                text_out, stop_reason, block_types, http_err = _post_anthropic_messages(
                    client=client,
                    api_key=api_key,
                    model_id=model_id,
                    system_prompt=system_prompt,
                    user_prompt=user_prompt,
                    effort=effort,
                    max_tokens=16384,
                )
                if http_err:
                    return None, http_err
                if text_out:
                    return text_out, None

                if stop_reason == "max_tokens" or "thinking" in block_types:
                    text_out, stop_reason, block_types, http_err = _post_anthropic_messages(
                        client=client,
                        api_key=api_key,
                        model_id=model_id,
                        system_prompt=system_prompt,
                        user_prompt=user_prompt,
                        effort="low",
                        max_tokens=24576,
                    )
                    if text_out:
                        return text_out, None

                alt_sys = gentle_system_prompt or system_prompt
                text_out, stop_reason, block_types, _ = _post_anthropic_messages(
                    client=client,
                    api_key=api_key,
                    model_id=model_id,
                    system_prompt=alt_sys,
                    user_prompt=user_prompt,
                    effort="low",
                    max_tokens=16384,
                )
                if text_out:
                    return text_out, None

                if model_id == DEFAULT_CLAUDE_MODEL:
                    text_out, stop_reason2, block_types2, _ = _post_anthropic_messages(
                        client=client,
                        api_key=api_key,
                        model_id=FALLBACK_CLAUDE_MODEL,
                        system_prompt=system_prompt,
                        user_prompt=user_prompt,
                        effort="low",
                        max_tokens=16384,
                    )
                    if text_out:
                        return text_out, None
                    stop_reason = f"{stop_reason} -> fallback {stop_reason2}"
                    block_types = block_types or block_types2

                return (
                    None,
                    f"Claude returned empty visible text (stop_reason=`{stop_reason}`, blocks=`{block_types}`). "
                    f"Try setting Adaptive Thinking Effort to `low`.",
                )
        except Exception as exc:
            return None, f"Claude Sonnet 5.6 connection error: {exc}"

    else:
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://streamlit.io",
            "X-Title": "Caldemere Cafe Chronicles RPG",
        }
        mapped_effort = "high" if effort in ("high", "xhigh", "max") else effort
        or_payload: Dict[str, Any] = {
            "model": model_id,
            "max_tokens": 16384,
            "reasoning": {"effort": mapped_effort},
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
        try:
            with httpx.Client(timeout=110.0) as client:
                resp = client.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=or_payload)
                if resp.status_code == 400:
                    or_payload.pop("reasoning", None)
                    resp = client.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=or_payload)

                if resp.status_code >= 400:
                    return None, f"OpenRouter API ({resp.status_code}) on `{model_id}`: {resp.text[:320]}"

                data = resp.json()
                choice = (data.get("choices") or [{}])[0]
                msg = choice.get("message") or {}
                raw_content = msg.get("content")
                content = _extract_anthropic_text(raw_content) if isinstance(raw_content, list) else str(raw_content or "").strip()

                if not content and gentle_system_prompt:
                    or_payload["reasoning"] = {"effort": "low"}
                    or_payload["messages"][0]["content"] = gentle_system_prompt
                    resp2 = client.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=or_payload)
                    if resp2.status_code < 400:
                        msg2 = ((resp2.json().get("choices") or [{}])[0]).get("message") or {}
                        rc2 = msg2.get("content")
                        content = _extract_anthropic_text(rc2) if isinstance(rc2, list) else str(rc2 or "").strip()

                finish_reason = choice.get("finish_reason", "unknown")
                return (
                    (content, None)
                    if content
                    else (None, f"OpenRouter returned empty text (finish_reason=`{finish_reason}`).")
                )
        except Exception as exc:
            return None, f"OpenRouter request failed: {exc}"


def generate_scene_opening_with_claude(
    config: Dict[str, Any],
    player_name: str,
    location_id: str,
    week: int,
    day: int,
    slot_name: str,
    present_ids: List[str],
    char_states: Dict[str, Dict[str, Any]],
    secrets_known: Dict[str, bool],
    animal_note: Dict[str, Any],
    recent_history: Optional[List[str]] = None,
    timeskip_report: Optional[Dict[str, Any]] = None,
    leo_cadence: Optional[Dict[str, str]] = None,
    slot_idx: int = 0,
    seed: int = 2026,
    wardrobe_overrides: Optional[Dict[str, str]] = None,
    posture_overrides: Optional[Dict[str, str]] = None,
    underwear_overrides: Optional[Dict[str, str]] = None,
    turn_count: int = 1,
    campaign_beats_text: str = "",
    anti_echo_guard: str = "",
    morning_gossip_directive: str = "",
    active_event: Optional[Dict[str, Any]] = None,
) -> Tuple[Optional[str], Optional[str]]:
    """Generates a Canadian slice-of-life opening scene with daily weather, postures & wardrobe malfunctions."""
    sys_prompt = _build_slice_of_life_system_prompt(
        player_name=player_name,
        week=week,
        day=day,
        slot_name=slot_name,
        location_id=location_id,
        present_ids=present_ids,
        char_states=char_states,
        secrets_known=secrets_known,
        primary_animal=animal_note,
        leo_cadence=leo_cadence,
        gentle_mode=False,
        slot_idx=slot_idx,
        seed=seed,
        wardrobe_overrides=wardrobe_overrides,
        posture_overrides=posture_overrides,
        underwear_overrides=underwear_overrides,
        turn_count=turn_count,
        campaign_beats_text=campaign_beats_text,
        morning_gossip_directive=morning_gossip_directive,
        active_event=active_event,
    )
    gentle_sys = _build_slice_of_life_system_prompt(
        player_name=player_name,
        week=week,
        day=day,
        slot_name=slot_name,
        location_id=location_id,
        present_ids=present_ids,
        char_states=char_states,
        secrets_known=secrets_known,
        primary_animal=animal_note,
        leo_cadence=leo_cadence,
        gentle_mode=True,
        slot_idx=slot_idx,
        seed=seed,
        wardrobe_overrides=wardrobe_overrides,
        posture_overrides=posture_overrides,
        underwear_overrides=underwear_overrides,
        active_event=active_event,
    )
    weather = get_daily_canadian_weather(week, day, seed)
    active_hol = weather.get("active_holiday")
    hol_note = f" Today is **{active_hol['name']}** ({active_hol['summary']})." if active_hol else ""
    girl_names = ", ".join(CHARACTERS[c]["name"] for c in present_ids)
    prior_ctx = (
        "Recent Tail-Preserving Turn Continuity (pick up seamlessly from the ending beat below without repeating lines):\n"
        + "\n---\n".join(recent_history[-3:])
        + "\n\n"
        if recent_history
        else ""
    )
    if anti_echo_guard:
        prior_ctx += f"{anti_echo_guard}\n\n"
    foam_hint = animal_note.get("foam_art", "a round foam animal")

    if timeskip_report is not None:
        days = timeskip_report["days_skipped"]
        tg_days = timeskip_report.get("thanksgiving_days_included", 0)
        rep_map = {r["id"]: r for r in timeskip_report["per_girl"]}
        skip_lines = []
        for cid in present_ids:
            r = rep_map[cid]
            tg_str = f", including {r['thanksgiving_kcal']:,} kcal across Canadian holiday feasts" if r["thanksgiving_kcal"] > 0 else ""
            skip_lines.append(
                f"- {r['name']}: visited the café {r['visits_during_skip']} times ({r['pastries_during_skip']} rich servings{tg_str}); "
                f"PERMANENT TRUE WEIGHT went from {r['start_kg']:.1f} kg ({r['start_bf_pct']:.1f}% BF) to {r['end_kg']:.1f} kg "
                f"({r['end_bf_pct']:.1f}% BF, {r['delta_kg']:+.2f} kg permanent tissue, plus +{r['bloat_kg']:.2f} kg residual water bloat); "
                f"empty-stomach outfit fit is now '{r['fit_status']}'."
            )
        tg_banner = f" This time skip spanned {tg_days} Canadian Holiday Feast day(s)!" if tg_days > 0 else ""
        user_prompt = (
            f"{prior_ctx}"
            f"TIME SKIP JUST OCCURRED: **{days} days** have elapsed ({timeskip_report['regime_label']}), landing on "
            f"**{weather['date_pretty']}** ({weather['season_label']}, {weather['condition']} {weather['high_c']}°C / Feels Like {weather['feels_like_c']}°C).{tg_banner}{hol_note}\n"
            f"Permanent tissue vs. residual bloat changes over these {days} days for **{girl_names}**:\n"
            + "\n".join(skip_lines)
            + f"\n\nWrite a vivid 4–5 paragraph slice-of-life 'weeks later' scene at **{LOCATIONS[location_id]['name']}** "
            f"(Week {week}, Day {day}, {slot_name}) where {player_name} has his 'Animals Are Cute Studies' "
            f"notebook open to **{animal_note['animal']}** ({animal_note['fact']}) and is sculpting **{foam_hint}**:\n"
            f"1. Evoke the shifting Canadian weather/season and show each heroine in her exact diversified seasonal outfit, active posture, and highlighted wardrobe malfunction!\n"
            f"2. Give each woman present (**{girl_names}**) spoken lines in her own unmistakable speech pattern, improvising "
            f"fresh rationalizations while {player_name} shares his **{animal_note['animal']}** trivia in his active cadence."
        )
    else:
        user_prompt = (
            f"{prior_ctx}"
            f"Write the slice-of-life opening scene for **Week {week}, Day {day} ({weather['date_pretty']}, {slot_name})** at "
            f"**{LOCATIONS[location_id]['name']}** during **{weather['icon']} {weather['condition']} ({weather['high_c']}°C, Feels Like {weather['feels_like_c']}°C)**.{hol_note}\n"
            f"- {player_name} is quietly tending his spot with his 'Animals Are Cute Studies' notebook open to "
            f"**{animal_note['animal']}** ({animal_note['fact']}) and practicing **{foam_hint}**.\n"
            f"- Characters in this scene: **{girl_names}**.\n"
            f"- Give **every** young woman present ({girl_names}) deeply descriptive slice-of-life interaction beats covering her appearance, "
            f"diversified outfit, exact active posture, highlighted wardrobe malfunction, tactile cushion/fabric details, and spoken banter in her **distinct speech pattern**.\n"
            f"- Have {player_name} immediately notice how soft each heroine looks/feels right now and mention her growing softness out loud in warm, descriptive spoken dialogue alongside his cute-animal musing."
        )

    resolved_eff, eff_badge = resolve_scene_thinking_effort(
        configured_effort=config.get("effort", "auto"),
        present_ids=present_ids,
        location_id=location_id,
        week=week,
        day=day,
        seed=seed,
        is_timeskip=(timeskip_report is not None),
    )
    config["_last_resolved_effort"] = resolved_eff
    config["_last_effort_badge"] = eff_badge
    eff_cfg = dict(config, effort=resolved_eff)
    return call_claude_sonnet_5_6(eff_cfg, sys_prompt, user_prompt, gentle_system_prompt=gentle_sys)


def generate_turn_outcome_with_claude(
    config: Dict[str, Any],
    player_name: str,
    location_id: str,
    week: int,
    day: int,
    slot_name: str,
    present_ids: List[str],
    char_states: Dict[str, Dict[str, Any]],
    secrets_known: Dict[str, bool],
    opening_scene_text: str,
    action_ledger: str,
    recent_history: Optional[List[str]] = None,
    animal_note: Optional[Dict[str, Any]] = None,
    leo_cadence: Optional[Dict[str, str]] = None,
    slot_idx: int = 0,
    seed: int = 2026,
    wardrobe_overrides: Optional[Dict[str, str]] = None,
    posture_overrides: Optional[Dict[str, str]] = None,
    underwear_overrides: Optional[Dict[str, str]] = None,
    turn_count: int = 1,
    campaign_beats_text: str = "",
    anti_echo_guard: str = "",
    morning_gossip_directive: str = "",
    active_event: Optional[Dict[str, Any]] = None,
) -> Tuple[Optional[str], Optional[str]]:
    """Generates the slice-of-life turn continuation with postures, wardrobe malfunctions & improvised denial."""
    sys_prompt = _build_slice_of_life_system_prompt(
        player_name=player_name,
        week=week,
        day=day,
        slot_name=slot_name,
        location_id=location_id,
        present_ids=present_ids,
        char_states=char_states,
        secrets_known=secrets_known,
        primary_animal=animal_note,
        leo_cadence=leo_cadence,
        gentle_mode=False,
        slot_idx=slot_idx,
        seed=seed,
        wardrobe_overrides=wardrobe_overrides,
        posture_overrides=posture_overrides,
        underwear_overrides=underwear_overrides,
        turn_count=turn_count,
        campaign_beats_text=campaign_beats_text,
        morning_gossip_directive=morning_gossip_directive,
        active_event=active_event,
    )
    gentle_sys = _build_slice_of_life_system_prompt(
        player_name=player_name,
        week=week,
        day=day,
        slot_name=slot_name,
        location_id=location_id,
        present_ids=present_ids,
        char_states=char_states,
        secrets_known=secrets_known,
        primary_animal=animal_note,
        leo_cadence=leo_cadence,
        gentle_mode=True,
        slot_idx=slot_idx,
        seed=seed,
        wardrobe_overrides=wardrobe_overrides,
        posture_overrides=posture_overrides,
        underwear_overrides=underwear_overrides,
        active_event=active_event,
    )
    girl_names = ", ".join(CHARACTERS[c]["name"] for c in present_ids)
    prior_ctx = (
        "Earlier Tail-Preserving Turn Context (maintain seamless continuity without repeating spoken lines):\n"
        + "\n---\n".join(recent_history[-3:])
        + "\n\n"
        if recent_history
        else ""
    )
    if anti_echo_guard:
        prior_ctx += f"{anti_echo_guard}\n\n"

    clean_ledger = (
        action_ledger.replace("stomach now holds", "just enjoyed a café serving totaling")
        .replace("stomach fullness", "fresh post-treat fullness")
    )

    user_prompt = (
        f"{prior_ctx}"
        f"OPENING SCENE JUST BEFORE THIS:\n{opening_scene_text}\n\n"
        f"WHAT HAPPENS THIS TURN (INCLUDING CANADIAN WEATHER, LEO'S CADENCE, CONSUMPTION LIMITS, POSTURES & WARDROBE MALFUNCTIONS):\n{clean_ledger}\n\n"
        f"Continue this slice-of-life scene in 4–6 richly descriptive, unhurried paragraphs:\n"
        f"1. Write a deeply descriptive, sensory slice-of-life interaction between {player_name} and **every** woman present (**{girl_names}**), capturing close-up everyday physical details (pastry flakes, cushion sink, warm palms, fabric pull, soft movement).\n"
        f"2. Have {player_name} **explicitly notice and comment out loud in descriptive spoken dialogue** on how much physically softer she is getting (her cheeks, waist, love-handles, hips, thighs, or plush belly give against her clothes or under his hands), weaving in his active cadence and cute-animal facts.\n"
        f"3. Focus vividly on her eating/drinking/walking/massage mannerisms, exact active posture, and **highlighted wardrobe malfunction**, clearly distinguishing **immediate post-pastry stomach bloat** from **actual permanent curves**, while she reacts in her unmistakable Speech Pattern Blueprint!"
    )
    resolved_eff, eff_badge = resolve_scene_thinking_effort(
        configured_effort=config.get("effort", "auto"),
        present_ids=present_ids,
        location_id=location_id,
        week=week,
        day=day,
        seed=seed,
        is_timeskip=False,
    )
    config["_last_resolved_effort"] = resolved_eff
    config["_last_effort_badge"] = eff_badge
    eff_cfg = dict(config, effort=resolved_eff)
    return call_claude_sonnet_5_6(eff_cfg, sys_prompt, user_prompt, gentle_system_prompt=gentle_sys)
