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
    sidebar_effort: str = "medium",
    sidebar_provider: str = "auto",
    custom_model_override: str = "",
) -> Dict[str, Any]:
    """Resolves API key, provider (Anthropic native vs OpenRouter), model ID, and effort level reliably across reruns."""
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

    effort = sidebar_effort if sidebar_effort in VALID_EFFORT_LEVELS else "medium"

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


def _build_slice_of_life_system_prompt(
    player_name: str,
    week: int,
    day: int,
    slot_name: str,
    location_id: str,
    present_ids: List[str],
    char_states: Dict[str, Dict[str, Any]],
    secrets_known: Dict[str, bool],
) -> str:
    """Builds the slice-of-life, appearance-and-action-focused System Prompt for Claude Sonnet 5.6."""
    loc = LOCATIONS[location_id]
    milestone = SEMESTER_MILESTONES.get(week, {})
    ms_line = f"- Semester Milestone: {milestone.get('title')} — {milestone.get('summary')}" if milestone else ""

    cast_blocks: List[str] = []
    for idx, cid in enumerate(present_ids, start=1):
        spec = CHARACTERS[cid]
        cstate = char_states[cid]
        m = get_character_metrics(cstate)
        spot = describe_female_character(cstate, location_id, week)
        sol = get_character_micro_action(cid, m["stage"])

        cast_blocks.append(
            f"### GIRL #{idx} IN SCENE: {spec['name']} ({spec['age']}, {spec['year']} {spec['major']})\n"
            f"- Visual Identity: {spec['hair']}; {spec['eyes']}; {spec['skin']}; baseline build: {spec['base_build']}.\n"
            f"- Personality & Voice: {', '.join(spec['personality_tags'])}. {spec['bio']}\n"
            f"- EXACT LIVE PHYSIOLOGICAL & ANTHROPOMETRIC STATE (GROUND EVERY VISUAL DETAIL IN THESE NUMBERS):\n"
            f"  * Height: {spec['height_cm']:.0f} cm | Sept Start: {m['base_weight_kg']:.1f} kg -> "
            f"NOW: {m['total_weight_kg']:.1f} kg ({m['total_weight_lbs']:.1f} lbs | Net Change: {m['gained_kg']:+.2f} kg / {m['gained_lbs']:+.1f} lbs; "
            f"Carb/Water Retention: {m['glycogen_water_kg']:.2f} kg; Immediate Café Food in Stomach Right Now: {cstate['current_meal_kcal']:.0f} kcal).\n"
            f"  * Body Measurements: Bust {m['bust_cm']:.1f} cm – Waist {m['waist_cm']:.1f} cm – Hips {m['hips_cm']:.1f} cm – Thigh {m['thigh_cm']:.1f} cm.\n"
            f"  * Physique Tier: {m['stage_label']}\n"
            f"  * Currently Wearing: {spot['outfit']} -> Fit & Seam Tension: **{m['fit_status']}**.\n"
            f"  * Signature Slice-of-Life Idle Habit: She {sol['idle_habit']}.\n"
            f"  * Signature Eating Mannerism: She {sol['eating_habit']}.\n"
            f"  * Current Body/Clothing Micro-Action: She {sol['fit_action']}.\n"
            f"  * Unintentional Weight-Gain Denial Cue: {spot['denial_quote']}\n"
            f"  * Affection toward {player_name}: {cstate['affection']}/100 | Flustered Level: {cstate['flustered']}/100."
        )

    secrets_rules = (
        f"- Delphine's September Wager known to {player_name}? {'YES' if secrets_known.get('bet') else 'NO — keep secret from player POV (only Delphine, Nessa, and Maëlys know)'}\n"
        f"- Delphine's anonymous 'Dear Heartbreaker' column known to {player_name}? {'YES' if secrets_known.get('heartbreaker') else 'NO — keep hidden unless naturally discovered'}\n"
        f"- Delphine's 'Lantern & Dice' miniature wargaming hobby known to {player_name}? {'YES' if secrets_known.get('lantern_dice') else 'NO — keep hidden outside Lantern & Dice'}"
    )

    present_names_str = ", ".join(CHARACTERS[c]["name"] for c in present_ids)

    return f"""You are the novelist and Game Master for **Caldemere Café Chronicles**, a cozy, sensory college **slice-of-life** romantic comedy set at Caldemere University (all characters are university adults aged 19–22).

MANDATORY CORE DIRECTIVES:
1. **Slow-Paced, Sensory Slice-of-Life Tone:**
   - Ground every scene in warm, everyday college & café atmosphere: espresso steam, browned butter, clinking porcelain forks, autumn light on wooden booths, textbook margins, soft fabric rustling, and casual campus chatter. Avoid rushed plot summaries or melodramatic time-skips; linger in the physical present moment.
2. **Heavy Focus on Appearance, Body Language & Outfit Physics of EVERY Girl in Scene ({present_names_str}):**
   - You MUST give rich, lingering visual and behavioral screen time to **EVERY SINGLE** female character listed in the scene ({present_names_str})—never sideline a second or third girl into a background mention!
   - For **each** present girl, vividly weave in:
     a) Her hair, eyes, facial expression/cheek softness, and exact current figure/proportions strictly faithful to her LIVE PHYSIOLOGICAL STATE (at Stage 0 / +0 kg, depict her trim/natural baseline curves honestly; as gained kg and waist/hip/bust cm climb—or right after a 600–1,200 kcal café treat—depict the plush softening of her waistline, fuller bust and hips, softer thighs pressing against booth cushions, rounder cheeks, and warm post-pastry stomach fullness).
     b) Concrete **wardrobe & micro-action details**: how her exact outfit ({', '.join(CHARACTERS[c]['name'] for c in present_ids)}'s specific sweaters, buttons, waistbands, pleats, cardigans, blazers, or skirts) drapes, hugs, indents, rides up, or strains as she sits, leans, crosses her legs, reaches for a cup, breathes, eats, or subtly tugs/adjusts her clothing.
     c) Everyday slice-of-life actions: how she studies, people-watches, stirs foam, takes bites of pastry without realizing how much she's eating, and interacts with the other girls present.
3. **Unintentional Weight Gain & Stubborn Denial / Unawareness:**
   - None of the girls are trying to gain weight. They either genuinely don't notice how effortlessly rich café calories add up or stubbornly rationalize tight seams away (blaming dry cleaners, dorm dryers, humidity, bad booth posture, kinesiology glycogen bulk, tailoring flaws, or baggy sweaters).
4. **Strictly All-Female Cast (Zero Other Guys):**
   - Aside from the player character ({player_name}), NO male characters exist anywhere—even as unnamed background patrons, professors, or shop clerks. Every background person or passing student, if any, is female.
5. **The Oblivious Protagonist ({player_name}):**
   - {player_name} is quietly handsome in a soft, unassuming way, blends into the background, is very airheaded and not very social, majors in **"Animals Are Cute Studies"** (*ETHO-204*), and works part-time baking and pulling espresso at **The Gilded Finch**. He misses romantic schemes and weight-gain embarrassment completely, innocently connecting life to adorable animal facts. Never invent major unchosen dialogue or decisions for {player_name} beyond carrying out what the player selected.
6. **Secrets & Knowledge Rules:**
{secrets_rules}

SETTING & CALENDAR:
- Week {week} of 14, Day {day} ({slot_name}) at **{loc['name']}** ({loc['desc']})
{ms_line}

PRESENT GIRLS IN THIS SCENE (SPOTLIGHT ALL {len(present_ids)} THOROUGHLY):
{chr(10).join(cast_blocks)}

OUTPUT FORMAT:
- Write 3 to 5 lush, cohesive paragraphs of pure narrative prose and natural dialogue.
- Never output JSON, markdown headings, bullet lists, stat tables, or out-of-character notes."""


def _extract_anthropic_text(content_blocks: Any) -> str:
    """Safely extracts visible text blocks while skipping adaptive 'thinking' blocks."""
    parts: List[str] = []
    if isinstance(content_blocks, list):
        for block in content_blocks:
            if isinstance(block, dict):
                if block.get("type") == "text" and block.get("text"):
                    parts.append(str(block["text"]).strip())
            else:
                b_type = getattr(block, "type", None)
                b_text = getattr(block, "text", None)
                if b_type == "text" and b_text:
                    parts.append(str(b_text).strip())
    return "\n\n".join(p for p in parts if p)


def call_claude_sonnet_5_6(
    config: Dict[str, Any],
    system_prompt: str,
    user_prompt: str,
) -> Tuple[Optional[str], Optional[str]]:
    """
    Calls Claude Sonnet 5.6 (`claude-sonnet-5-6`) reliably via the Anthropic SDK or HTTPX fallback,
    supporting always-on adaptive thinking, configurable effort, and automatic schema fallback on HTTP 400.
    """
    if not config.get("enabled"):
        return None, "No API key configured."

    api_key = config["api_key"]
    model_id = config["model_id"]
    effort = config["effort"]
    provider = config["provider"]

    if provider == "anthropic":
        headers = {
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        }
        # Attempt 1: Full Claude Sonnet 5.6 adaptive thinking + output_config.effort payload
        primary_payload: Dict[str, Any] = {
            "model": model_id,
            "max_tokens": 6000,
            "thinking": {"type": "adaptive"},
            "output_config": {"effort": effort},
            "system": system_prompt,
            "messages": [{"role": "user", "content": user_prompt}],
        }
        # Attempt 2: Clean baseline Messages API payload (adaptive thinking is already default-on in Sonnet 5.6)
        clean_payload: Dict[str, Any] = {
            "model": model_id,
            "max_tokens": 6000,
            "system": system_prompt,
            "messages": [{"role": "user", "content": user_prompt}],
        }

        try:
            with httpx.Client(timeout=95.0) as client:
                resp = client.post("https://api.anthropic.com/v1/messages", headers=headers, json=primary_payload)
                if resp.status_code == 400:
                    resp = client.post("https://api.anthropic.com/v1/messages", headers=headers, json=clean_payload)

                if resp.status_code >= 400:
                    return None, f"Anthropic API ({resp.status_code}) on `{model_id}`: {resp.text[:320]}"

                data = resp.json()
                text_out = _extract_anthropic_text(data.get("content", []))
                return (text_out, None) if text_out else (None, "Claude Sonnet 5.6 returned no visible text blocks.")
        except Exception as exc:
            return None, f"Claude Sonnet 5.6 request failed: {exc}"

    else:
        # OpenRouter endpoint for anthropic/claude-sonnet-5.6
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://streamlit.io",
            "X-Title": "Caldemere Cafe Chronicles RPG",
        }
        mapped_effort = "high" if effort in ("high", "xhigh", "max") else effort
        primary_or_payload: Dict[str, Any] = {
            "model": model_id,
            "max_tokens": 6000,
            "reasoning": {"effort": mapped_effort},
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
        try:
            with httpx.Client(timeout=95.0) as client:
                resp = client.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=primary_or_payload)
                if resp.status_code == 400:
                    primary_or_payload.pop("reasoning", None)
                    resp = client.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=primary_or_payload)

                if resp.status_code >= 400:
                    return None, f"OpenRouter API ({resp.status_code}) on `{model_id}`: {resp.text[:320]}"

                data = resp.json()
                msg = data.get("choices", [{}])[0].get("message", {})
                content = str(msg.get("content") or "").strip()
                return (content, None) if content else (None, "OpenRouter returned empty text.")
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
) -> Tuple[Optional[str], Optional[str]]:
    """Generates a complete, unified slice-of-life opening scene via Claude Sonnet 5.6."""
    sys_prompt = _build_slice_of_life_system_prompt(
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
    prior_ctx = (
        "Recent Continuity (carry subtle slice-of-life details forward without repeating):\n"
        + "\n---\n".join(recent_history[-2:])
        + "\n\n"
        if recent_history
        else ""
    )
    user_prompt = (
        f"{prior_ctx}"
        f"Write the complete slice-of-life opening scene for **Week {week}, Day {day} ({slot_name})** at "
        f"**{LOCATIONS[location_id]['name']}**.\n"
        f"- {player_name} is quietly tending his spot / reviewing his 'Animals Are Cute Studies' notebook "
        f"(currently open to **{animal_note['animal']}**: {animal_note['fact']}).\n"
        f"- Present girls in this scene: **{girl_names}**.\n"
        f"- Focus heavily on everyday slice-of-life atmosphere AND give **each** girl ({girl_names}) vivid, specific "
        f"descriptions of her physical appearance, facial softness/curves, how her outfit fits or strains as she moves, "
        f"and what small actions she is doing right now (settling into a booth, leaning on the counter, eyeing the pastry "
        f"case, tugging a snug waistband or button, chatting/teasing).\n"
        f"- End at a natural, cozy beat where they address or wait on {player_name}."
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
    opening_scene_text: str,
    action_ledger: str,
    recent_history: Optional[List[str]] = None,
) -> Tuple[Optional[str], Optional[str]]:
    """Generates the slice-of-life turn continuation from the factual physiological ledger (no canned text)."""
    sys_prompt = _build_slice_of_life_system_prompt(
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
    prior_ctx = (
        "Earlier Semester Context:\n" + "\n---\n".join(recent_history[-2:]) + "\n\n"
        if recent_history
        else ""
    )
    user_prompt = (
        f"{prior_ctx}"
        f"CURRENT SCENE OPENING THAT JUST HAPPENED:\n{opening_scene_text}\n\n"
        f"FACTUAL TURN LEDGER (WHAT {player_name.upper()} JUST DID & UPDATED PHYSIOLOGICAL / WARDROBE STATE):\n"
        f"{action_ledger}\n\n"
        f"Continue this exact slice-of-life scene in 3–5 rich, sensory paragraphs:\n"
        f"1. Show {player_name}'s action naturally without inventing extra out-of-character speeches for him.\n"
        f"2. Focus heavily on the physical appearance, eating/drinking actions, body language, and outfit fit of "
        f"**EVERY** present girl (**{girl_names}**)—describing how she savors or absentmindedly finishes any food/drink, "
        f"how her stomach, waist, hips, bust, and cheeks look and press against her clothing seams/buttons/waistband right now, "
        f"and the small unconscious adjustments she makes (shifting in the booth, smoothing a riding-up skirt, hiding a tight clasp).\n"
        f"3. Include natural, witty slice-of-life dialogue showing their unwitting unawareness or stubborn denial of any weight gain, "
        f"playing off {player_name}'s quiet, handsome, animal-obsessed obliviousness."
    )
    return call_claude_sonnet_5_6(config, sys_prompt, user_prompt)
