"""Main Slice-of-Life Narrative & Game Master Engine powered by Anthropic Claude Sonnet 5.6 (claude-sonnet-5-6)."""

import os
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple
import httpx
import streamlit as st

from rpg.data import CHARACTERS, LOCATIONS, SEMESTER_MILESTONES
from rpg.metabolism import get_character_metrics
from rpg.appearance import describe_female_character, get_character_micro_action

DEFAULT_CLAUDE_MODEL = "claude-sonnet-5-6"
FALLBACK_CLAUDE_MODEL = "claude-sonnet-5-5"
OPENROUTER_CLAUDE_MODEL = "anthropic/claude-sonnet-5.6"
VALID_EFFORT_LEVELS = ["low", "medium", "high", "xhigh", "max"]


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
    sidebar_effort: str = "low",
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

    effort = sidebar_effort if sidebar_effort in VALID_EFFORT_LEVELS else "low"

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
    player_name: str = "Leo",
) -> str:
    """Translates live weight, Body Fat %, metabolism, consumption rate, and outfit fit into literary character notes."""
    spec = CHARACTERS[cid]
    m = get_character_metrics(char_state)
    spot = describe_female_character(char_state, location_id, week)
    sol = get_character_micro_action(cid, m["stage"])
    stage = m["stage"]

    bf_note = f"{m['body_fat_pct']:.1f}% body fat ({m['delta_bf_pct']:+.1f}% from start of term)"

    stage_visual_notes = {
        0: (
            f"At her baseline autumn build ({spec['height_cm']:.0f} cm, {m['total_weight_kg']:.1f} kg, {bf_note}), "
            f"she has {spec['base_build']} with cleanly defined cheekbones. Her {spot['outfit']} drapes cleanly "
            f"and comfortably with easy breathing room."
        ),
        1: (
            f"Slightly softer than September ({m['total_weight_kg']:.1f} kg, +{m['gained_kg']:.1f} kg, {bf_note}), "
            f"a gentle warmth rounds her cheeks and softens her waist and hips. Her {spot['outfit']} sits subtly snugger "
            f"around the waistband and sweater/blouse seams when she leans or inhales."
        ),
        2: (
            f"Noticeably curvier and plushly filled out ({m['total_weight_kg']:.1f} kg, +{m['gained_kg']:.1f} kg, {bf_note}), "
            f"weeks of rich café pastries have given her rounder cheeks, fuller hips, and a soft curve at her midsection. "
            f"Her {spot['outfit']} fits decidedly snug—waistbands indent gently when seated and buttons or knit seams pull subtly."
        ),
        3: (
            f"Visibly fuller and softly rounded ({m['total_weight_kg']:.1f} kg, +{m['gained_kg']:.1f} kg gained, {bf_note}), "
            f"her silhouette carries generous autumn curves through her cheeks, arms, waist, and hips. "
            f"Her {spot['outfit']} is taut across her midsection and chest, with hems riding up slightly and waistbands "
            f"requiring frequent subtle tugs whenever she shifts in her chair."
        ),
        4: (
            f"Plush, heavy-curved, and distinctly chubby compared to early September ({m['total_weight_kg']:.1f} kg, +{m['gained_kg']:.1f} kg, {bf_note}), "
            f"with rosy round cheeks and a soft, cushioned waist that presses against her lap when seated. "
            f"Her {spot['outfit']} is straining at the buttons, zipper, and waistband, making every movement an exercise in stubborn poise."
        ),
        5: (
            f"Unmistakably plump and richly rounded ({m['total_weight_kg']:.1f} kg, +{m['gained_kg']:.1f} kg transformation, {bf_note}), "
            f"with soft, generous curves from her full cheeks down to her waist and hips. Her {spot['outfit']} is stretched "
            f"to its absolute limit at every button and seam, though she still carries herself as if nothing at all has changed."
        ),
    }[stage]

    post_pastry_note = (
        " She has just enjoyed a rich café serving moments ago, leaving a warm post-dessert fullness making her waistband feel extra snug."
        if char_state["current_meal_kcal"] >= 450
        else ""
    )

    return (
        f"### {spec['name']} (Adult University Student, {spec['year']} {spec['major']})\n"
        f"- Hair, Eyes & Complexion: {spec['hair']}; {spec['eyes']}; {spec['skin']}.\n"
        f"- Personality, Appetite & Metabolism: {', '.join(spec['personality_tags'])} "
        f"(consumption pace {m['consumption_rate']:.2f}x, metabolic speed {m['metabolic_factor']:.2f}x). {spec['bio']}\n"
        f"- Current Appearance & Outfit Fit: {stage_visual_notes}{post_pastry_note}\n"
        f"- Everyday Slice-of-Life Body Language: She {sol['idle_habit']}; when eating, she {sol['eating_habit']}; "
        f"physically right now, she {sol['fit_action']}.\n"
        f"- Playful Denial Habit (unaware or refusing to admit pastries/holiday feasts softened her figure): {spot['denial_quote']}\n"
        f"- Warmth/Fondness toward {player_name}: {char_state['affection']}/100 | Flustered/Blushing Level: {char_state['flustered']}/100."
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
    gentle_mode: bool = False,
) -> str:
    """Builds a warm, literary slice-of-life light-novel System Prompt for Claude Sonnet 5.6."""
    loc = LOCATIONS[location_id]
    milestone = SEMESTER_MILESTONES.get(week, {})
    ms_line = f"- Campus Season Note: {milestone.get('title')} — {milestone.get('summary')}" if milestone else ""
    present_names_str = ", ".join(CHARACTERS[c]["name"] for c in present_ids)

    cast_notes = "\n\n".join(
        _describe_stage_for_novelist(cid, char_states[cid], location_id, week, player_name=player_name)
        for cid in present_ids
    )

    secrets_rules = (
        f"- Delphine's autumn wager with Nessa known to {player_name}? {'Yes' if secrets_known.get('bet') else 'No (keep unspoken around him; only Delphine, Nessa, and Maëlys know)'}\n"
        f"- Delphine's anonymous 'Dear Heartbreaker' column known to {player_name}? {'Yes' if secrets_known.get('heartbreaker') else 'No (keep hidden unless naturally hinted)'}\n"
        f"- Delphine's 'Lantern & Dice' miniature strategy hobby known to {player_name}? {'Yes' if secrets_known.get('lantern_dice') else 'No (keep hidden outside Lantern & Dice)'}"
    )

    softening_focus = (
        "Pay close, affectionate visual attention to each young woman's hair, eyes, expression, current silhouette, "
        "how her autumn sweater, skirt, blazer, or cardigan drapes or fits snugly as she moves, and her humorous excuses "
        "whenever a waistband or button feels tight."
        if not gentle_mode
        else "Focus warmly on each young woman's hair, eyes, expressive gestures, autumn outfit details, cozy café habits, "
        "and lighthearted banter."
    )

    return f"""You are writing scenes for **Caldemere Café Chronicles**, an upbeat, cozy college **slice-of-life** romantic-comedy light novel set at Caldemere University (all characters are adult university women).

STORYTELLING & SCENE GUIDELINES:
1. **Unhurried Cozy Slice-of-Life Atmosphere:**
   - Write warm, sensory everyday scenes filled with espresso steam, browned-butter pastry aromas, sunlight or autumn breeze against wooden café booths, clinking porcelain forks, open study binders, and natural college banter.
2. **Rich Visual & Behavioral Focus on EVERY Woman Present ({present_names_str}):**
   - Give vivid, equal screen time to **each** character in the scene ({present_names_str}).
   - {softening_focus}
   - Show their small, natural slice-of-life actions in motion: sliding into a wooden booth, leaning on the espresso counter, absentmindedly reaching for another bite of warm pastry according to her personal eating habit, smoothing a skirt hem, tugging a snug cardigan cuff, or adjusting posture while pretending her outfit shrank at the cleaners.
3. **All-Female Campus Cast:**
   - Aside from the player character ({player_name}), only female students appear in the story or background. Do not introduce male NPCs.
4. **The Oblivious Barista Protagonist ({player_name}):**
   - {player_name} is a quietly handsome, soft-spoken, unassuming university student who majors in *"Animals Are Cute Studies"* (*ETHO-204*) and works part-time baking pastries and making foam animal latte art at **The Gilded Finch**. He is sweet-natured, very airheaded, not very social, and blissfully oblivious to both romantic schemes and why the girls get flustered over snug outfits.
5. **Continuity & Secrets:**
{secrets_rules}

CURRENT SCENE SETTING:
- Academic Year Week {week}, Day {day} ({slot_name}) — **{loc['name']}** ({loc['desc']})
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
    animal_note: Dict[str, str],
    recent_history: Optional[List[str]] = None,
    timeskip_report: Optional[Dict[str, Any]] = None,
) -> Tuple[Optional[str], Optional[str]]:
    """Generates a slice-of-life opening scene (or multi-week/monthly time-skip reunion scene) via Claude Sonnet 5.6."""
    sys_prompt = _build_slice_of_life_system_prompt(
        player_name=player_name,
        week=week,
        day=day,
        slot_name=slot_name,
        location_id=location_id,
        present_ids=present_ids,
        char_states=char_states,
        secrets_known=secrets_known,
        gentle_mode=False,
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
        gentle_mode=True,
    )
    girl_names = ", ".join(CHARACTERS[c]["name"] for c in present_ids)
    prior_ctx = (
        "Recent Continuity:\n" + "\n---\n".join(recent_history[-2:]) + "\n\n"
        if recent_history
        else ""
    )

    if timeskip_report is not None:
        days = timeskip_report["days_skipped"]
        tg_days = timeskip_report.get("thanksgiving_days_included", 0)
        rep_map = {r["id"]: r for r in timeskip_report["per_girl"]}
        skip_lines = []
        for cid in present_ids:
            r = rep_map[cid]
            tg_str = f", including {r['thanksgiving_kcal']:,} kcal across Thanksgiving feasts/pies" if r["thanksgiving_kcal"] > 0 else ""
            skip_lines.append(
                f"- {r['name']}: visited the café {r['visits_during_skip']} times ({r['pastries_during_skip']} rich servings{tg_str}); "
                f"went from {r['start_kg']:.1f} kg ({r['start_bf_pct']:.1f}% BF) to {r['end_kg']:.1f} kg ({r['end_bf_pct']:.1f}% BF, "
                f"{r['delta_kg']:+.2f} kg / {r['delta_bf_pct']:+.1f}% BF); outfit fit is now '{r['fit_status']}'."
            )
        tg_banner = (
            " This time skip spanned Caldemere's 4-day Thanksgiving Harvest Break & Banquet!"
            if tg_days > 0
            else ""
        )
        user_prompt = (
            f"{prior_ctx}"
            f"TIME SKIP JUST OCCURRED: **{days} days** have elapsed ({timeskip_report['regime_label']}).{tg_banner}\n"
            f"Changes over these {days} days for the girls currently entering **{LOCATIONS[location_id]['name']}**:\n"
            + "\n".join(skip_lines)
            + f"\n\nWrite a vivid 4–5 paragraph slice-of-life 'weeks later' scene at **{LOCATIONS[location_id]['name']}** "
            f"(Week {week}, Day {day}, {slot_name}) where {player_name} is behind his counter / study spot with his "
            f"'Animals Are Cute Studies' notebook open to **{animal_note['animal']}**:\n"
            f"1. Briefly evoke the cozy passage of those {days} days (and Thanksgiving feasts/pies if included), then zoom into the immediate moment.\n"
            f"2. Contrast how **every** present woman ({girl_names}) looks and moves now compared to before the time skip—highlighting "
            f"their noticeably softer curves, rounder cheeks, how their autumn outfits hug or pull tighter after weeks of café habits, "
            f"and their funny, stubborn denial excuses (blaming holiday dry-cleaning, laundry heat, winter layers, or muscle bulk).\n"
            f"3. End on a natural beat inviting {player_name}'s oblivious response."
        )
    else:
        user_prompt = (
            f"{prior_ctx}"
            f"Write the slice-of-life opening scene for **Week {week}, Day {day} ({slot_name})** at "
            f"**{LOCATIONS[location_id]['name']}**.\n"
            f"- {player_name} is quietly tending his spot with his 'Animals Are Cute Studies' notebook open to "
            f"**{animal_note['animal']}** ({animal_note['fact']}).\n"
            f"- Characters in this scene: **{girl_names}**.\n"
            f"- Linger on warm, everyday slice-of-life details and give **every** young woman present ({girl_names}) "
            f"rich descriptions of her physical appearance, hair, eyes, current silhouette, how her outfit fits or "
            f"pulls slightly as she moves, and her small everyday actions (settling into a booth, leaning on the "
            f"counter, eyeing the pastry display, adjusting a snug waistband or sweater hem, chatting/teasing).\n"
            f"- Pause naturally as they interact with or wait on {player_name}."
        )

    return call_claude_sonnet_5_6(config, sys_prompt, user_prompt, gentle_system_prompt=gentle_sys)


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
) -> Tuple[Optional[str], Optional[str]]:
    """Generates the slice-of-life turn continuation from the factual scene events."""
    sys_prompt = _build_slice_of_life_system_prompt(
        player_name=player_name,
        week=week,
        day=day,
        slot_name=slot_name,
        location_id=location_id,
        present_ids=present_ids,
        char_states=char_states,
        secrets_known=secrets_known,
        gentle_mode=False,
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
        gentle_mode=True,
    )
    girl_names = ", ".join(CHARACTERS[c]["name"] for c in present_ids)
    prior_ctx = (
        "Earlier Context:\n" + "\n---\n".join(recent_history[-2:]) + "\n\n"
        if recent_history
        else ""
    )

    clean_ledger = (
        action_ledger.replace("stomach now holds", "just enjoyed a café serving totaling")
        .replace("stomach fullness", "recent café serving")
    )

    user_prompt = (
        f"{prior_ctx}"
        f"OPENING SCENE JUST BEFORE THIS:\n{opening_scene_text}\n\n"
        f"WHAT HAPPENS THIS TURN:\n{clean_ledger}\n\n"
        f"Continue this slice-of-life scene in 3–5 vivid, unhurried paragraphs:\n"
        f"1. Depict {player_name}'s action naturally in his quiet, spacey, animal-loving style.\n"
        f"2. Focus heavily on the appearance, expressions, personal eating/drinking pace, body language, and "
        f"clothing fit of **every** woman present (**{girl_names}**)—showing how she enjoys any café treat, "
        f"how her current outfit drapes or hugs snugly around her waist/hips/sweater seams, and the small "
        f"unconscious adjustments she makes while sitting or leaning.\n"
        f"3. Include natural, witty dialogue reflecting their playful unawareness or humorous excuses about "
        f"snug tailoring alongside {player_name}'s earnest obliviousness."
    )
    return call_claude_sonnet_5_6(config, sys_prompt, user_prompt, gentle_system_prompt=gentle_sys)
