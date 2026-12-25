"""Main Narrative & Game Master Engine powered by Anthropic Claude Sonnet 5.6 (claude-sonnet-5-6)."""

import os
from typing import Dict, Any, List, Optional, Tuple
import httpx
import streamlit as st

from rpg.data import CHARACTERS, LOCATIONS, SEMESTER_MILESTONES
from rpg.metabolism import get_character_metrics
from rpg.appearance import describe_female_character

DEFAULT_CLAUDE_MODEL = "claude-sonnet-5-6"
OPENROUTER_CLAUDE_MODEL = "anthropic/claude-sonnet-5.6"
VALID_EFFORT_LEVELS = ["low", "medium", "high", "xhigh", "max"]


def resolve_api_config(
    sidebar_key: str = "",
    sidebar_effort: str = "medium",
    sidebar_provider: str = "auto",
) -> Dict[str, Any]:
    """Resolves API key, provider (Anthropic native vs OpenRouter), model ID, and effort level."""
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
        key = os.environ.get("ANTHROPIC_API_KEY", "").strip() or os.environ.get("OPENROUTER_API_KEY", "").strip()

    effort = sidebar_effort if sidebar_effort in VALID_EFFORT_LEVELS else "medium"

    if sidebar_provider == "openrouter" or (sidebar_provider == "auto" and key.startswith("sk-or-")):
        provider = "openrouter"
        model_id = OPENROUTER_CLAUDE_MODEL
    else:
        provider = "anthropic"
        model_id = DEFAULT_CLAUDE_MODEL

    return {
        "api_key": key,
        "provider": provider,
        "model_id": model_id,
        "effort": effort,
        "enabled": bool(key),
    }


def _build_system_prompt(
    player_name: str,
    week: int,
    day: int,
    slot_name: str,
    location_id: str,
    present_ids: List[str],
    char_states: Dict[str, Dict[str, Any]],
    secrets_known: Dict[str, bool],
) -> str:
    """Builds the authoritative Caldemere RPG System Prompt grounded in live metabolic & appearance data."""
    loc = LOCATIONS[location_id]
    milestone = SEMESTER_MILESTONES.get(week, {})
    ms_line = f"Current Milestone: {milestone.get('title')} — {milestone.get('summary')}" if milestone else ""

    cast_blocks: List[str] = []
    for cid in present_ids:
        spec = CHARACTERS[cid]
        cstate = char_states[cid]
        m = get_character_metrics(cstate)
        spot = describe_female_character(cstate, location_id, week)
        cast_blocks.append(
            f"### {spec['name']} ({spec['age']}, {spec['year']} {spec['major']})\n"
            f"- Canonical Features: {spec['hair']}; {spec['eyes']}; {spec['skin']}.\n"
            f"- Personality & Speech: {', '.join(spec['personality_tags'])}. Bio: {spec['bio']}\n"
            f"- LIVE PHYSIOLOGICAL METRICS (MUST BE REFLECTED ACCURATELY):\n"
            f"  * Height: {spec['height_cm']:.0f} cm | Baseline Weight: {m['base_weight_kg']:.1f} kg -> "
            f"CURRENT WEIGHT: {m['total_weight_kg']:.1f} kg ({m['total_weight_lbs']:.1f} lbs, {m['gained_kg']:+.2f} kg / {m['gained_lbs']:+.1f} lbs delta; "
            f"Glycogen/Water: {m['glycogen_water_kg']:.2f} kg; Immediate Meal in Stomach: {cstate['current_meal_kcal']:.0f} kcal).\n"
            f"  * Current Measurements: Bust {m['bust_cm']:.1f} cm – Waist {m['waist_cm']:.1f} cm – Hips {m['hips_cm']:.1f} cm – Thigh {m['thigh_cm']:.1f} cm.\n"
            f"  * Stage: {m['stage_label']} | Current Outfit: {spot['outfit']} | Wardrobe Fit Status: {m['fit_status']}.\n"
            f"  * Affection toward {player_name}: {cstate['affection']}/100 | Flustered/Denial Level: {cstate['flustered']}/100.\n"
            f"  * Denial Archetype Cue: {spot['denial_quote']}"
        )

    secrets_rules = (
        f"- Delphine's Autumn Wager known to {player_name}? {'YES' if secrets_known.get('bet') else 'NO (keep hidden from player POV; only Nessa and Maëlys know)'}\n"
        f"- Delphine's 'Dear Heartbreaker' advice column known to {player_name}? {'YES' if secrets_known.get('heartbreaker') else 'NO (keep hidden unless naturally hinted)'}\n"
        f"- Delphine's 'Lantern & Dice' miniature wargaming hobby known to {player_name}? {'YES' if secrets_known.get('lantern_dice') else 'NO (keep hidden unless currently inside Lantern & Dice)'}"
    )

    return f"""You are the Game Master and novelist for **Caldemere Café Chronicles**, a college romantic-comedy & slice-of-life Scenario RPG set at present-day Caldemere University (all characters are adults, ages 19–22).

CORE SCENARIO RULES (MANDATORY):
1. **Strictly All-Female Cast (Zero Other Guys):** Aside from the player protagonist ({player_name}), NO male characters exist anywhere in the story, campus background, clubs, or hobby shop. Never mention Bastian, Tobin, Corin, Dorian, or any male students/staff.
2. **The Protagonist ({player_name}):** He is a quietly handsome, unassuming adult student who blends into the background, is very airheaded, not very social, and studies **"Animals Are Cute Studies"** (*ETHO-204*) while working part-time as a barista/baker at **The Gilded Finch** campus café. He is completely oblivious to Delphine's romantic pursuit, social hierarchy, and the girls' gradual weight gain (often innocently relating tight seams or second desserts to wholesome fluffy-animal winter adaptations). Respect player agency: do not invent unchosen dialogue or thoughts for {player_name} beyond executing what the player chose.
3. **Detailed Appearance & Wardrobe Fit of EVERY Present Female:** In EVERY response, vividly and tastefully describe the physical appearance, facial softness, posture, exact outfit fit/seam/button tension, and current proportions of **ALL** present female characters ({', '.join(CHARACTERS[c]['name'] for c in present_ids)}), strictly matching their LIVE PHYSIOLOGICAL METRICS below (if Stage 0 / +0 kg, describe her trim/baseline build accurately; as kg and measurements climb, describe the softer cheeks, fuller waist/hips/bust, snug waistbands, pulling buttons, or immediate post-pastry stomach fullness proportionately—never exaggerate beyond the live numbers or ignore real gains).
4. **Unintentional Weight Gain & Denial/Unawareness:** None of the girls intend to gain weight, and they either fail to notice or stubbornly deny/rationalize their softer curves (blaming dry cleaners, dorm dryers, humidity, bad booth posture, kinesiology muscle glycogen, tailoring defects, or oversized sweaters) even while lingering at {player_name}'s café eating rich cream drinks and pastries.
5. **Knowledge & Secrets Boundaries:**
{secrets_rules}

CURRENT TIME & SETTING:
- Week {week} of 14, Day {day}, Slot: {slot_name}
- Location: {loc['name']} — {loc['desc']}
{ms_line}

PRESENT FEMALE CHARACTERS & LIVE METRICS:
{chr(10).join(cast_blocks)}

STYLE GUIDELINES:
- Write polished, witty, character-authentic romantic-comedy prose (2–4 vivid paragraphs) with natural in-character dialogue.
- Do NOT output meta-commentary, JSON wrappers, or stat tables—just pure, immersive narrative prose."""


def call_claude_sonnet_5_6(
    config: Dict[str, Any],
    system_prompt: str,
    user_prompt: str,
) -> Tuple[Optional[str], Optional[str]]:
    """
    Calls Claude Sonnet 5.6 (`claude-sonnet-5-6`) with always-on adaptive thinking support.
    Uses official `anthropic` Messages API (or OpenRouter compatible endpoint) and extracts visible text blocks.
    Returns (text_output, error_message).
    """
    if not config.get("enabled"):
        return None, "No API key configured."

    api_key = config["api_key"]
    effort = config["effort"]
    provider = config["provider"]

    if provider == "anthropic":
        # Direct Anthropic Messages API call supporting Claude Sonnet 5.6 adaptive thinking + output_config.effort
        headers = {
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        }
        payload: Dict[str, Any] = {
            "model": DEFAULT_CLAUDE_MODEL,
            "max_tokens": 4096,  # Sized for adaptive thinking tokens + rich narrative prose
            "thinking": {"type": "adaptive"},
            "output_config": {"effort": effort},
            "system": system_prompt,
            "messages": [{"role": "user", "content": user_prompt}],
        }
        try:
            with httpx.Client(timeout=75.0) as client:
                resp = client.post("https://api.anthropic.com/v1/messages", headers=headers, json=payload)
                # Fallback retry without optional output_config/thinking keys if gateway prefers defaults
                if resp.status_code == 400 and ("output_config" in resp.text or "thinking" in resp.text):
                    fallback_payload = {
                        "model": DEFAULT_CLAUDE_MODEL,
                        "max_tokens": 4096,
                        "system": system_prompt,
                        "messages": [{"role": "user", "content": user_prompt}],
                    }
                    resp = client.post("https://api.anthropic.com/v1/messages", headers=headers, json=fallback_payload)

                if resp.status_code >= 400:
                    return None, f"Anthropic API error ({resp.status_code}): {resp.text[:280]}"

                data = resp.json()
                text_parts = [
                    block.get("text", "")
                    for block in data.get("content", [])
                    if block.get("type") == "text"
                ]
                final_text = "\n\n".join(p.strip() for p in text_parts if p.strip())
                return (final_text, None) if final_text else (None, "Claude Sonnet 5.6 returned empty text.")
        except Exception as exc:
            return None, f"Claude Sonnet 5.6 connection error: {exc}"

    else:
        # OpenRouter endpoint for anthropic/claude-sonnet-5.6
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://streamlit.io",
            "X-Title": "Caldemere Cafe Chronicles RPG",
        }
        payload = {
            "model": OPENROUTER_CLAUDE_MODEL,
            "max_tokens": 4096,
            "reasoning": {"effort": "high" if effort in ("high", "xhigh", "max") else effort},
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
        try:
            with httpx.Client(timeout=75.0) as client:
                resp = client.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=payload)
                if resp.status_code == 400:
                    payload.pop("reasoning", None)
                    resp = client.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=payload)
                if resp.status_code >= 400:
                    return None, f"OpenRouter API error ({resp.status_code}): {resp.text[:280]}"
                data = resp.json()
                content = data["choices"][0]["message"].get("content", "").strip()
                return (content, None) if content else (None, "OpenRouter Claude Sonnet 5.6 returned empty text.")
        except Exception as exc:
            return None, f"OpenRouter connection error: {exc}"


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
) -> Tuple[Optional[str], Optional[str]]:
    """Generates the opening scene interaction via Claude Sonnet 5.6."""
    sys_prompt = _build_system_prompt(
        player_name=player_name,
        week=week,
        day=day,
        slot_name=slot_name,
        location_id=location_id,
        present_ids=present_ids,
        char_states=char_states,
        secrets_known=secrets_known,
    )
    girl_names = ", ".join(CHARACTERS[c]["name"] for c in present_ids)
    user_prompt = (
        f"Write the opening scene for Week {week}, Day {day} ({slot_name}) at {LOCATIONS[location_id]['name']} "
        f"featuring {girl_names} approaching or interacting around {player_name} (who currently has his "
        f"'Animals Are Cute Studies' notes open to {animal_note['animal']}: {animal_note['fact']}).\n"
        f"Make sure to vividly describe the appearance, current physique/weight stage, and outfit fit of EVERY "
        f"female present ({girl_names}), weave in their personalities/motives (such as Delphine's pursuit if present), "
        f"and pause naturally for {player_name} to respond."
    )
    return call_claude_sonnet_5_6(config, sys_prompt, user_prompt)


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
    action_summary: str,
    recent_history: List[str],
) -> Tuple[Optional[str], Optional[str]]:
    """Generates the rich interaction resolution via Claude Sonnet 5.6 AFTER metabolic updates apply."""
    sys_prompt = _build_system_prompt(
        player_name=player_name,
        week=week,
        day=day,
        slot_name=slot_name,
        location_id=location_id,
        present_ids=present_ids,
        char_states=char_states,
        secrets_known=secrets_known,
    )
    girl_names = ", ".join(CHARACTERS[c]["name"] for c in present_ids)
    history_context = "\n---\n".join(recent_history[-2:]) if recent_history else "Start of semester."
    user_prompt = (
        f"Recent Scene Context:\n{history_context}\n\n"
        f"PLAYER ACTION & PHYSIOLOGICAL EVENT JUST APPLIED:\n{action_summary}\n\n"
        f"Write the resulting scene (2–4 vivid paragraphs). Describe how EVERY present female character "
        f"({girl_names}) reacts in dialogue and body language, explicitly highlighting their updated physical "
        f"appearance, how their outfit fits right now (especially any immediate fullness, snug waistbands, or "
        f"straining buttons from café treats), their unwitting/stubborn denial of gaining any weight, and how "
        f"{player_name}'s handsome, spacey, animal-loving obliviousness flusters or charms them."
    )
    return call_claude_sonnet_5_6(config, sys_prompt, user_prompt)
