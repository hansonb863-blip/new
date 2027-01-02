"""
Caldemere Café Chronicles — Slice-of-Life Streamlit RPG
Featuring Live Daily Canadian Weather & Statutory/Campus Holiday Tracker, Canadian Event Foods & Places,
391 Categorized Outfits (50–81 per Heroine across 7 Heroines), 42 Side-Angled Dynamic Postures (6 per Heroine),
Highlighted Wardrobe Malfunction Alerts (Tiers 0–4), and Trainable Consumption Limits.
"""

import importlib
import json
import os
import random
import re
import sys
import threading
import pandas as pd
import altair as alt
import streamlit as st
import streamlit.components.v1 as components

# Ensure the repository root is always pinned in sys.path on Streamlit Community Cloud
_APP_ROOT = os.path.dirname(os.path.abspath(__file__))
if _APP_ROOT and _APP_ROOT not in sys.path:
    sys.path.insert(0, _APP_ROOT)

# Thread-safe hot-reload guard: prevents concurrent Streamlit script-runner threads from
# popping 'rpg' from sys.modules mid-import inside Python 3.12/3.13 importlib._load_unlocked
_RPG_SCHEMA_TAG = "canadian_venice_qwen3pro_v45"
_RPG_RELOAD_LOCK = sys.__dict__.setdefault("_caldemere_rpg_reload_lock", threading.RLock())
with _RPG_RELOAD_LOCK:
    if getattr(sys.modules.get("rpg"), "_schema_tag", None) != _RPG_SCHEMA_TAG:
        for _m in [
            "rpg.leo_persona",
            "rpg.canadian_calendar",
            "rpg.data",
            "rpg.events",
            "rpg.continuity",
            "rpg.heroine_speech",
            "rpg.metabolism",
            "rpg.appearance",
            "rpg.narrative",
            "rpg.llm",
            "rpg.state",
            "rpg",
        ]:
            sys.modules.pop(_m, None)
        importlib.invalidate_caches()
        _rpg_pkg = importlib.import_module("rpg")
        _rpg_pkg._schema_tag = _RPG_SCHEMA_TAG

    from rpg.data import (
        CHARACTERS,
        CAFE_MENU,
        LOCATIONS,
        PRIVATE_LOCKED_LOCATION_IDS,
        SLOTS_PER_DAY,
        AFTER_CLOSE_SLOT_IDX,
        SEMESTER_WEEKS,
        AUTUMN_BET_DEADLINE_WEEK,
        THANKSGIVING_WEEK,
        SEMESTER_MILESTONES,
        CUTE_ANIMAL_FACTS,
        HEROINE_REVEALING_UNLOCK_DAYS,
        is_delphine_hideaway_day,
    )
    from rpg.canadian_calendar import (
        CANADIAN_HOLIDAYS,
        get_calendar_date,
        get_daily_canadian_weather,
    )
    from rpg.leo_persona import ensure_leo_speech_memory
    from rpg.events import (
        DELPHINE_PRIVATE_INVITES,
        PUBLIC_UNIVERSITY_EVENTS,
        HEROINE_PRIVATE_TAKEOVER_SPECS,
        get_outfit_category_info,
        group_wardrobe_by_category,
        get_active_day_event,
        get_next_upcoming_special_event,
        get_ione_takeover_event,
        get_mandatory_takeover_event,
        scan_and_queue_heroine_milestone_invites,
    )
    from rpg.continuity import (
        resolve_scene_thinking_effort,
        extract_recent_anti_echo_guard,
        ensure_campaign_beat_sheet,
        scan_and_record_campaign_beats,
        format_campaign_beat_sheet_for_llm,
        ensure_heroine_episodic_memory,
    )
    from rpg.metabolism import (
        TIMESKIP_REGIMES,
        get_character_metrics,
        parse_timeskip_from_text,
    )
    from rpg.appearance import (
        WARDROBE_LABELS,
        UNDERWEAR_LABELS,
        CHARACTER_POSTURES,
        VENICE_FLUX3_DEFAULT_NEGATIVE_PROMPT,
        get_delphine_stage_habit_note,
        describe_female_character,
    )
    from rpg.narrative import resolve_player_choice
    from rpg.llm import (
        DEFAULT_CLAUDE_MODEL,
        VALID_EFFORT_LEVELS,
        resolve_api_config,
        generate_scene_opening_with_claude,
        generate_turn_outcome_with_claude,
    )
    from rpg.state import (
        AUTOSAVE_FILENAME,
        AUTOSAVE_PREV_FILENAME,
        STANDARD_SLOTS,
        ensure_game_state,
        create_new_game,
        advance_to_next_slot,
        execute_multiweek_timeskip,
        refresh_scene_spotlights,
        trigger_autosave,
        save_to_slot,
        list_saved_games,
        load_saved_file,
        delete_saved_file,
        flip_leo_flashcard,
        export_save_json,
        import_save_json,
        _recent_story_snippets,
    )

st.set_page_config(
    page_title="Caldemere Café Chronicles — Canadian Seasons, Postures & Wardrobe Malfunctions",
    page_icon="🍁",
    layout="wide",
)

st.markdown(
    """
    <style>
    .spotlight-card {
        background-color: #F7EFE8;
        border-left: 4px solid #B85D6F;
        padding: 1rem 1.2rem;
        border-radius: 0.5rem;
        margin-bottom: 0.55rem;
    }
    .bvg-pill {
        display: inline-block;
        background-color: #EAD8CE;
        color: #4A2C31;
        font-size: 0.79rem;
        font-weight: 600;
        padding: 0.18rem 0.55rem;
        border-radius: 0.35rem;
        margin-top: 0.28rem;
        margin-right: 0.35rem;
    }
    .posture-pill {
        display: inline-block;
        background-color: #E3ECF5;
        color: #1F3A56;
        font-size: 0.79rem;
        font-weight: 600;
        padding: 0.18rem 0.55rem;
        border-radius: 0.35rem;
        margin-top: 0.28rem;
        margin-right: 0.35rem;
    }
    .outfit-pill {
        display: inline-block;
        background-color: #EFE6F7;
        color: #3E2358;
        font-size: 0.79rem;
        font-weight: 600;
        padding: 0.18rem 0.55rem;
        border-radius: 0.35rem;
        margin-top: 0.28rem;
        margin-right: 0.35rem;
    }
    .underwear-pill {
        display: inline-block;
        background-color: #FCE6EE;
        color: #6E1D3B;
        font-size: 0.78rem;
        font-weight: 600;
        padding: 0.18rem 0.55rem;
        border-radius: 0.35rem;
        margin-top: 0.28rem;
        margin-right: 0.35rem;
    }
    .continuity-pill {
        display: inline-block;
        background-color: #E5F3F2;
        color: #154B48;
        font-size: 0.78rem;
        font-weight: 600;
        padding: 0.18rem 0.55rem;
        border-radius: 0.35rem;
        margin-top: 0.28rem;
        margin-right: 0.35rem;
    }
    .folds-pill {
        display: inline-block;
        background-color: #FFF2E2;
        color: #6B360C;
        font-size: 0.78rem;
        font-weight: 600;
        padding: 0.18rem 0.55rem;
        border-radius: 0.35rem;
        margin-top: 0.28rem;
        margin-right: 0.35rem;
    }
    .habit-box {
        background: linear-gradient(90deg, #FBF0F5 0%, #FFF7FA 100%);
        border-left: 4px solid #9E2A5B;
        padding: 0.6rem 0.9rem;
        border-radius: 0.42rem;
        margin: 0.45rem 0;
        font-size: 0.85rem;
        color: #4A1229;
    }
    .malfunction-tier-0 {
        background-color: #ECF6EE;
        border-left: 4px solid #3C8D53;
        padding: 0.55rem 0.85rem;
        border-radius: 0.4rem;
        margin: 0.45rem 0 0.55rem 0;
        font-size: 0.85rem;
        color: #1E4629;
    }
    .malfunction-tier-1 {
        background-color: #FFF8E6;
        border-left: 4px solid #D49B27;
        padding: 0.55rem 0.85rem;
        border-radius: 0.4rem;
        margin: 0.45rem 0 0.55rem 0;
        font-size: 0.85rem;
        color: #573E09;
    }
    .malfunction-tier-2 {
        background-color: #FFF0E3;
        border-left: 4px solid #E06D2B;
        padding: 0.6rem 0.9rem;
        border-radius: 0.4rem;
        margin: 0.45rem 0 0.55rem 0;
        font-size: 0.86rem;
        color: #5A2609;
    }
    .malfunction-tier-3 {
        background-color: #FDE8EC;
        border-left: 5px solid #C92A49;
        padding: 0.65rem 0.95rem;
        border-radius: 0.42rem;
        margin: 0.45rem 0 0.55rem 0;
        font-size: 0.87rem;
        color: #591020;
    }
    .malfunction-tier-4 {
        background: linear-gradient(90deg, #FDE2EA 0%, #FFF0F4 100%);
        border: 1.5px solid #B8143A;
        border-left: 6px solid #9E0B2E;
        padding: 0.7rem 1.0rem;
        border-radius: 0.45rem;
        margin: 0.45rem 0 0.6rem 0;
        font-size: 0.88rem;
        color: #4D0719;
    }
    .weather-tracker-card {
        background: linear-gradient(135deg, #F2F6FA 0%, #FDF6EF 100%);
        border-left: 5px solid #B8332A;
        border-top: 1px solid #E2D6CB;
        border-right: 1px solid #E2D6CB;
        border-bottom: 1px solid #E2D6CB;
        padding: 0.75rem 1.05rem;
        border-radius: 0.5rem;
        margin-bottom: 0.85rem;
        color: #2B2625;
        font-size: 0.88rem;
    }
    .holiday-active-pill {
        display: inline-block;
        background-color: #B8332A;
        color: #FFFFFF;
        font-weight: 700;
        font-size: 0.80rem;
        padding: 0.18rem 0.6rem;
        border-radius: 0.35rem;
        margin-top: 0.25rem;
    }
    .denial-box {
        background-color: #FFFDFB;
        border: 1px dashed #C98A96;
        padding: 0.65rem 0.9rem;
        border-radius: 0.4rem;
        margin-top: 0.55rem;
        font-style: italic;
        color: #4A3337;
    }
    .protag-badge {
        background-color: #EFE4D8;
        padding: 0.6rem 0.85rem;
        border-radius: 0.45rem;
        font-size: 0.9rem;
        margin-bottom: 0.75rem;
    }
    .leo-binder-card {
        background-color: #F6F1E7;
        border-left: 4px solid #8A6D46;
        padding: 0.75rem 1.0rem;
        border-radius: 0.45rem;
        margin: 0.65rem 0;
        font-size: 0.90rem;
        color: #3D3122;
    }
    .autosave-banner {
        background-color: #EBF3EC;
        border-left: 3px solid #4C8B5C;
        padding: 0.4rem 0.65rem;
        border-radius: 0.35rem;
        font-size: 0.80rem;
        color: #24482D;
        margin-bottom: 0.55rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def _md_bold_to_html(text: str) -> str:
    """Converts simple **bold** and *italic* markers for clean inline HTML callout boxes."""
    out = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    out = re.sub(r"\*(.+?)\*", r"<i>\1</i>", out)
    return out


def _render_malfunction_box(malf: dict) -> None:
    """Renders the color-coded Highlighted Wardrobe Malfunction banner inside a spotlight card."""
    detail_html = _md_bold_to_html(malf["detail"])
    st.markdown(
        f"""
        <div class="{malf['css_class']}">
            <div style="font-weight:700; font-size:0.90rem;">
                {malf['tier_badge']} · <span style="font-weight:600; opacity:0.9;">{malf['cause_tag']}</span>
            </div>
            <div style="margin-top:0.22rem; line-height:1.42;">{detail_html}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_qwen3_pro_copy_expander(
    first_nm: str,
    band_lbl: str,
    fit_mode_lbl: str,
    budget_lbl: str,
    posture_lbl: str,
    outfit_lbl: str,
    rep_lbl: str,
    folds_lbl: str,
    unified_txt: str,
    neg_txt: str,
    progress_lbl: str = "",
    expanded: bool = True,
) -> None:
    """Renders true 1-Click Clipboard Copy buttons + code blocks calibrated for Venice AI Qwen Image 3 Pro."""
    with st.expander(
        f"🎨 1-Click Copy Venice AI — Qwen Image 3 Pro Prompt — {first_nm} ({band_lbl} · {fit_mode_lbl})",
        expanded=expanded,
    ):
        main_js = json.dumps(unified_txt).replace("</", "<\\/")
        neg_js = json.dumps(neg_txt).replace("</", "<\\/")
        components.html(
            f"""
            <div style="display:flex; gap:8px; flex-wrap:wrap; align-items:center; font-family:system-ui,-apple-system,sans-serif; margin:0; padding:2px 0;">
                <button id="btnMain" style="cursor:pointer; background:#8E2B40; color:#FFFFFF; border:none; border-radius:6px; padding:7px 13px; font-size:12.5px; font-weight:600; box-shadow:0 1px 2px rgba(0,0,0,0.12);">
                    📋 1-Click Copy Main Prompt (Qwen Image 3 Pro)
                </button>
                <button id="btnNeg" style="cursor:pointer; background:#3E3336; color:#FFFFFF; border:none; border-radius:6px; padding:7px 13px; font-size:12.5px; font-weight:600; box-shadow:0 1px 2px rgba(0,0,0,0.12);">
                    🚫 1-Click Copy Negative Prompt
                </button>
            </div>
            <script>
            function copyTextWithFallback(txt, btn, defaultLabel) {{
                const finish = () => {{
                    btn.textContent = '✅ Copied to Clipboard!';
                    const prevBg = btn.style.background;
                    btn.style.background = '#2E7D47';
                    setTimeout(() => {{ btn.textContent = defaultLabel; btn.style.background = prevBg; }}, 1700);
                }};
                if (navigator.clipboard && navigator.clipboard.writeText) {{
                    navigator.clipboard.writeText(txt).then(finish).catch(() => fallbackCopy(txt, finish));
                }} else {{
                    fallbackCopy(txt, finish);
                }}
            }}
            function fallbackCopy(txt, cb) {{
                const ta = document.createElement('textarea');
                ta.value = txt;
                ta.style.position = 'fixed';
                ta.style.opacity = '0';
                document.body.appendChild(ta);
                ta.focus();
                ta.select();
                try {{ document.execCommand('copy'); cb(); }} catch (e) {{}}
                document.body.removeChild(ta);
            }}
            const bMain = document.getElementById('btnMain');
            const bNeg = document.getElementById('btnNeg');
            bMain.addEventListener('click', () => copyTextWithFallback({main_js}, bMain, '📋 1-Click Copy Main Prompt (Qwen Image 3 Pro)'));
            bNeg.addEventListener('click', () => copyTextWithFallback({neg_js}, bNeg, '🚫 1-Click Copy Negative Prompt'));
            </script>
            """,
            height=44,
        )
        if progress_lbl:
            st.caption(f"📏 **Gradual Body-Weight Progression:** {progress_lbl}")
        st.caption(
            f"✨ **1. Main Prompt (`Qwen Image 3 Pro`):** `{band_lbl}` · `{fit_mode_lbl}` · `{budget_lbl}` · "
            f"`{posture_lbl}` · `{outfit_lbl}` ({rep_lbl}) · `{folds_lbl}`"
        )
        st.code(unified_txt, language=None)
        st.caption(
            "🚫 **2. Dynamic Stage-Aware Negative Prompt (Venice AI Settings → `Negative Prompt`):** "
            "*(Exact `Qwen Image 3 Pro` Settings: Model **`Qwen Image 3 Pro`** · Aspect **`3:4`** · Resolution **`2K`** [sharpest 2D linework & seams] or `1K` · "
            "**Style `None`** · **Enhance Prompt `OFF`** [keeps exact stage proportions & malfunction details intact] · **Safe Mode `OFF`**)*"
        )
        st.code(neg_txt, language=None)


st.session_state.setdefault("saved_api_key", "")
st.session_state.setdefault("saved_model_override", "")
st.session_state.setdefault("autosave_enabled", True)
st.session_state.setdefault("autoload_autosave", True)
st.session_state.setdefault("last_autosave_info", "Ready")
st.session_state.setdefault("save_toast_msg", "")

# ---------------------------------------------------------------------------
# SIDEBAR: Claude Sonnet 5.6 Config, Live Canadian Weather & Holiday Tracker
# ---------------------------------------------------------------------------
with st.sidebar:
    st.title("🍁 Caldemere Café RPG")
    st.caption("Canadian Seasons · Postures & Malfunctions · **Claude Sonnet 5.6**")

    if st.session_state["save_toast_msg"]:
        st.toast(st.session_state["save_toast_msg"], icon="💾")
        st.session_state["save_toast_msg"] = ""

    with st.expander("🤖 Claude Sonnet 5.6 Engine Settings", expanded=False):
        api_key_input = st.text_input(
            "Anthropic (or OpenRouter) API Key",
            value=st.session_state["saved_api_key"],
            type="password",
            placeholder="sk-ant-... (or set in .env / Streamlit Secrets)",
            help="Automatically checks Streamlit Secrets, environment variables, and local .env, or paste here.",
        )
        if api_key_input != st.session_state["saved_api_key"]:
            st.session_state["saved_api_key"] = api_key_input

        provider_choice = st.selectbox(
            "API Endpoint",
            options=["auto", "anthropic", "openrouter"],
            format_func=lambda p: {
                "auto": "Auto-Detect (claude-sonnet-5-6)",
                "anthropic": "Anthropic Direct (claude-sonnet-5-6)",
                "openrouter": "OpenRouter (anthropic/claude-sonnet-5.6)",
            }[p],
        )
        effort_choice = st.select_slider(
            "Adaptive Thinking Effort (Prose & Continuity)",
            options=VALID_EFFORT_LEVELS,
            value="auto",
            format_func=lambda e: {
                "auto": "auto (Smart: medium / high)",
                "low": "low (Fastest)",
                "medium": "medium (Best 1–2 Girl Prose)",
                "high": "high (3-Girl / Gala / Skip)",
                "xhigh": "xhigh",
                "max": "max",
            }.get(e, e),
            help="Smart 'auto' uses 'medium' on 1–2 heroine scenes for lush sensory prose & sharp voice contrast, and steps up to 'high' automatically on 3-girl scenes, Valecourt galas, and multi-week time skips!",
        )
        model_override = st.text_input(
            "Model ID Override (optional)",
            value=st.session_state["saved_model_override"],
            placeholder="Leave blank for claude-sonnet-5-6",
        )
        if model_override != st.session_state["saved_model_override"]:
            st.session_state["saved_model_override"] = model_override

    llm_config = resolve_api_config(
        sidebar_key=st.session_state["saved_api_key"],
        sidebar_effort=effort_choice,
        sidebar_provider=provider_choice,
        custom_model_override=st.session_state["saved_model_override"],
    )
    game = ensure_game_state(llm_config=llm_config)
    _, live_eff_badge = resolve_scene_thinking_effort(
        configured_effort=llm_config["effort"],
        present_ids=game.get("current_scene", {}).get("present_ids", ["delphine"]),
        location_id=game.get("location_id", "gilded_finch"),
        week=game.get("week", 1),
        day=game.get("day", 1),
        seed=game.get("seed", 2026),
        is_timeskip=bool(game.get("current_scene", {}).get("timeskip_report")),
    )
    if llm_config["enabled"]:
        st.success(f"🟢 Live GM: `{llm_config['model_id']}` (`{live_eff_badge}`)")
    else:
        st.warning(f"🟡 Offline Engine · Smart Effort ready (`{live_eff_badge}`)")
    game["player_name"] = "Leo"
    weather = game.get("daily_weather") or get_daily_canadian_weather(game["week"], game["day"], game["seed"])
    active_hol = weather.get("active_holiday")
    upcoming_hol = weather.get("upcoming_holiday")
    today_spec_ev = get_active_day_event(game["week"], game["day"])
    upcoming_spec_ev = get_next_upcoming_special_event(game["week"], game["day"])

    if st.session_state["autosave_enabled"]:
        st.markdown(
            f'<div class="autosave-banner">⚡ <b>Auto-Save ON:</b> {st.session_state["last_autosave_info"]}</div>',
            unsafe_allow_html=True,
        )

    qs_col1, qs_col2 = st.columns(2)
    with qs_col1:
        if st.button("💾 Quick Save", use_container_width=True, help="Saves immediately to Quick Save slot"):
            meta = save_to_slot(game, "quicksave", custom_label="Quick Save")
            st.session_state["save_toast_msg"] = f"Saved Quick Save ({meta['saved_at']})"
            st.rerun()
    with qs_col2:
        saved_entries = list_saved_games()
        has_prev_auto = any(e["filename"] == AUTOSAVE_PREV_FILENAME for e in saved_entries)
        if st.button(
            "⏪ Undo Turn",
            use_container_width=True,
            disabled=not has_prev_auto,
            help="Restores the previous turn's auto-save checkpoint",
        ):
            st.session_state["rpg_state"] = load_saved_file(AUTOSAVE_PREV_FILENAME)
            st.session_state["save_toast_msg"] = "Restored previous turn auto-save!"
            st.rerun()

    used_count = len(ensure_leo_speech_memory(game).get("used_animal_ids", []))
    st.markdown(
        f"""
        <div class="protag-badge">
        <b>Leo</b> · Quietly Handsome & Unassuming<br/>
        🐾 <b>Major:</b> Animals Are Cute Studies (<i>ETHO-204</i> · {len(CUTE_ANIMAL_FACTS)} Flashcards, {used_count} studied)<br/>
        ☕ <b>Part-Time Job:</b> Barista & Baker at <i>The Gilded Finch</i><br/>
        💭 <b>Traits:</b> Very Airheaded · Introverted · 100% Oblivious
        </div>
        """,
        unsafe_allow_html=True,
    )

    slot_name = SLOTS_PER_DAY[min(game["slot_idx"], len(SLOTS_PER_DAY) - 1)]
    total_days_elapsed = (game["week"] - 1) * 7 + game["day"]
    term_tag = (
        "Fall Term"
        if game["week"] <= AUTUMN_BET_DEADLINE_WEEK
        else ("Winter Term" if game["week"] <= 26 else ("Spring Melt" if game["week"] <= 38 else "Summer Term"))
    )
    st.subheader(f"🍁 {weather['date_pretty']} (W{game['week']}D{game['day']} · {term_tag})")

    hol_sidebar_html = (
        f'<div class="holiday-active-pill">🎉 TODAY: {active_hol["short_badge"]}</div><br/>'
        f'<span style="font-size:0.80rem;">{active_hol["summary"]}</span>'
        if active_hol
        else (
            f'<span style="font-size:0.80rem; color:#6D3B2E;">⏭️ <b>Next Canadian Holiday:</b> '
            f'{upcoming_hol["short_badge"]} in <b>{upcoming_hol["days_until"]}d</b> ({upcoming_hol["start_date_str"]})</span>'
            if upcoming_hol
            else ""
        )
    )
    craving_pct = int(round(weather["craving_mod"] * 100))
    st.markdown(
        f"""
        <div class="weather-tracker-card">
            <b>{weather['season_label']}</b><br/>
            {weather['icon']} <b>{weather['condition']}</b><br/>
            🌡️ <b>High {weather['high_c']}°C / Low {weather['low_c']}°C</b> · Feels Like <b>{weather['feels_like_c']}°C</b><br/>
            💨 Wind {weather['wind_kmh']} km/h · <i>{weather['precip_note']}</i><br/>
            🥐 Pastry Craving: <b>{craving_pct:+d}%</b> · Walking PAL: <b>{weather['pal_mod']:+.2f}</b><br/>
            {hol_sidebar_html}
            {f'<br/><span style="font-size:0.80rem; color:#7A1F4A;">🎟️ <b>TODAY:</b> {today_spec_ev["short_badge"]}</span>' if today_spec_ev else (f'<br/><span style="font-size:0.79rem; color:#3D305E;">🎟️ <b>Next Event:</b> {upcoming_spec_ev["short_badge"]} in <b>{upcoming_spec_ev["days_until"]}d</b> ({upcoming_spec_ev["date_str"]})</span>' if upcoming_spec_ev else "")}
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.write(f"**Current Slot:** {slot_name}")
    st.write(f"**Venue:** {LOCATIONS[game['location_id']]['name']}")
    st.progress(min(1.0, total_days_elapsed / (SEMESTER_WEEKS * 7)))

    if game["week"] in SEMESTER_MILESTONES:
        ms = SEMESTER_MILESTONES[game["week"]]
        st.info(f"**{ms['title']}**\n\n{ms['summary']}")

    st.divider()
    with st.expander("💾 Save Slots & Auto-Save Manager", expanded=False):
        st.session_state["autosave_enabled"] = st.toggle(
            "⚡ Automatic Save After Every Action & Skip",
            value=st.session_state["autosave_enabled"],
        )

        slot_options = {
            "slot_1": "Slot 1",
            "slot_2": "Slot 2",
            "slot_3": "Slot 3",
            "custom": "Custom Named Save...",
        }
        chosen_slot = st.selectbox(
            "Manual Save Target",
            options=list(slot_options.keys()),
            format_func=lambda k: slot_options[k],
        )
        custom_slot_label = ""
        if chosen_slot == "custom":
            custom_slot_label = st.text_input(
                "Custom Save Name",
                placeholder="e.g., Canadian Thanksgiving Week 6",
                max_chars=36,
            )

        if st.button("💾 Save to Slot Now", type="primary", use_container_width=True):
            target_key = custom_slot_label if (chosen_slot == "custom" and custom_slot_label.strip()) else (
                chosen_slot if chosen_slot != "custom" else "custom_save"
            )
            label_to_use = custom_slot_label.strip() if chosen_slot == "custom" else STANDARD_SLOTS.get(chosen_slot, "Manual Save")
            meta = save_to_slot(game, target_key, custom_label=label_to_use)
            st.session_state["save_toast_msg"] = f"Saved '{meta['label']}' (W{meta['week']}D{meta['day']})"
            st.rerun()

        saved_entries = list_saved_games()
        if saved_entries:
            st.markdown("**📂 Saved Checkpoints & Slots:**")
            sel_file = st.selectbox(
                "Select Save to Load or Delete",
                options=[e["filename"] for e in saved_entries],
                format_func=lambda fn: next(
                    (
                        f"{e['label']} — W{e['week']}D{e['day']} (Turn {e['turn_count']}) · {e['saved_at'][5:16]}"
                        for e in saved_entries
                        if e["filename"] == fn
                    ),
                    fn,
                ),
            )
            picked_entry = next((e for e in saved_entries if e["filename"] == sel_file), None)
            if picked_entry and picked_entry["cast_preview"]:
                st.caption(f"👗 *{picked_entry['cast_preview']}*")

            ld_col, del_col = st.columns(2)
            with ld_col:
                if st.button("📂 Load Selected", use_container_width=True):
                    st.session_state["rpg_state"] = load_saved_file(sel_file)
                    st.session_state["save_toast_msg"] = f"Loaded {picked_entry['label'] if picked_entry else sel_file}!"
                    st.rerun()
            with del_col:
                if st.button("🗑️ Delete", use_container_width=True):
                    delete_saved_file(sel_file)
                    st.session_state["save_toast_msg"] = "Deleted save slot."
                    st.rerun()

        st.divider()
        st.caption("🌐 **Portable Backup (.json File)**")
        st.download_button(
            "⬇️ Export Save File (.json)",
            data=export_save_json(game),
            file_name=f"caldemere_cafe_week{game['week']}_day{game['day']}_turn{game['turn_count']}.save.json",
            mime="application/json",
            use_container_width=True,
        )
        uploaded = st.file_uploader("Import Save File (.json)", type=["json"])
        if uploaded is not None:
            if st.button("⬆️ Load Imported .json", use_container_width=True):
                raw = uploaded.read().decode("utf-8")
                loaded_game = import_save_json(raw)
                st.session_state["rpg_state"] = loaded_game
                trigger_autosave(loaded_game, reason="Imported JSON save")
                st.session_state["save_toast_msg"] = "Imported JSON save!"
                st.rerun()

        if st.button("🔄 Start Fresh Canadian Academic Year", use_container_width=True):
            with st.spinner("Starting new Canadian academic year..."):
                st.session_state["rpg_state"] = create_new_game(
                    player_name="Leo",
                    seed=random.randint(1000, 99999),
                    llm_config=llm_config,
                )
            st.session_state["save_toast_msg"] = "Started new Canadian academic year!"
            st.rerun()

    st.divider()
    with st.expander("⏭️ Multi-Week Time Skip & Canadian Holiday Feasts", expanded=False):
        st.caption(
            "Simulates every elapsed Canadian day with daily weather shifts, seasonal holidays (Oct Thanksgiving, Boxing Day, Winterlude, Cabane à Sucre), and permanent tissue vs. bloat."
        )
        preset_map = {
            "1_week": ("1 Week (7 Days)", 7),
            "2_weeks": ("Couple Weeks (14 Days)", 14),
            "3_weeks": ("3 Weeks (21 Days)", 21),
            "1_month": ("1 Full Month (30 Days)", 30),
            "custom": ("Custom Days (3–60 Days)", 14),
        }
        skip_preset = st.selectbox(
            "Time-Skip Span",
            options=list(preset_map.keys()),
            index=1,
            format_func=lambda k: preset_map[k][0],
        )
        if skip_preset == "custom":
            skip_days = st.slider("Days to Simulate", min_value=3, max_value=60, value=18)
        else:
            skip_days = preset_map[skip_preset][1]

        skip_regime = st.selectbox(
            "Café Routine During Time Skip",
            options=list(TIMESKIP_REGIMES.keys()),
            index=0,
            format_func=lambda rk: TIMESKIP_REGIMES[rk]["label"],
        )

        end_total_day = total_days_elapsed + skip_days
        crosses_oct_tg = (total_days_elapsed <= THANKSGIVING_WEEK * 7) and (end_total_day >= (THANKSGIVING_WEEK - 1) * 7 + 5)
        include_tg = st.checkbox(
            "🦃 Guarantee 4-Day Canadian Holiday Feast Bandwidth",
            value=crosses_oct_tg,
            help="Canadian calendar feast days (Oct Thanksgiving W6, Halloween W8, Grey Cup W11, Christmas/Boxing Day W16, Winterlude W21, Family Day W24, Cabane à Sucre W27, Easter W30) trigger automatically—check this to also force a 4-day banquet during any non-holiday span!",
        )
        tg_scale = st.slider(
            "Holiday Feast Richness Multiplier",
            min_value=0.75,
            max_value=1.50,
            value=1.00,
            step=0.05,
        )
        focus_girls_sel = st.multiselect(
            "Girls Spending Extra Study/Shift Time with Leo (optional — leave blank for equal random visits)",
            options=list(CHARACTERS.keys()),
            default=[],
            format_func=lambda cid: f"{CHARACTERS[cid]['emoji']} {CHARACTERS[cid]['name']}",
        )

        if st.button(f"⏭️ Simulate +{skip_days} Canadian Days Now", type="primary", use_container_width=True):
            with st.spinner(f"Simulating {skip_days} Canadian days, weather shifts & permanent tissue gain..."):
                execute_multiweek_timeskip(
                    game=game,
                    days_to_skip=skip_days,
                    regime_key=skip_regime,
                    next_location_id="gilded_finch",
                    focus_girls=focus_girls_sel,
                    include_thanksgiving_feast=include_tg,
                    thanksgiving_kcal_scale=tg_scale,
                    llm_config=llm_config,
                )
            st.rerun()

    st.divider()
    st.subheader("🔍 Secrets Discovered")
    spoiler_peek = st.checkbox("Peek at Undiscovered Lore Secrets", value=False)
    sec = game["secrets_known"]
    st.write(
        "• **The Semester Wager:** "
        + ("Unlocked! (Delphine's prideful bet with Nessa)" if (sec["bet"] or spoiler_peek) else "❓ Unknown to Leo")
    )
    st.write(
        "• **Dear Heartbreaker Column:** "
        + ("Unlocked! (Delphine is the anonymous writer)" if (sec["heartbreaker"] or spoiler_peek) else "❓ Unknown to Leo")
    )
    st.write(
        "• **Lantern & Dice Tabletop Nerd:** "
        + ("Unlocked! (Delphine paints & plays strategy armies)" if (sec.get("lantern_dice") or spoiler_peek) else "❓ Unknown to Leo")
    )
    st.write(
        "• **The Vauclair Velvet Mezzanine:** "
        + ("Unlocked! (Delphine's secret after-close hideaway)" if (sec.get("secret_hideaway") or spoiler_peek) else "❓ Locked Upstairs Parlor")
    )

# ---------------------------------------------------------------------------
# MAIN TABS
# ---------------------------------------------------------------------------
_TOTAL_CAST_OUTFITS = sum(len(s["wardrobe"]) for s in CHARACTERS.values())
_TOTAL_CAST_UNDERWEAR = sum(len(s.get("underwear_wardrobe", {})) for s in CHARACTERS.values())

tab_play, tab_dossiers, tab_calendar, tab_animals, tab_mechanics, tab_log = st.tabs(
    [
        "☕ Play Slice-of-Life RPG",
        f"👩‍🎓 All {len(CHARACTERS)} Female Dossiers ({_TOTAL_CAST_OUTFITS} Categorized Outfits, {_TOTAL_CAST_UNDERWEAR} Underwear Sets & Folds)",
        "🍁 Events, Private Invites, Holidays & Menu",
        f"🐾 Leo's ETHO-204 Cute-Animal Binder ({len(CUTE_ANIMAL_FACTS)} Species)",
        "⚖️ Bloat vs. Gain & Body Fat %",
        "📖 Story Chronicle & Beat Sheet",
    ]
)

# ===========================================================================
# TAB 1: PLAY SLICE-OF-LIFE RPG
# ===========================================================================
with tab_play:
    scene = game["current_scene"]
    present_ids = scene["present_ids"]

    # Top-of-Screen Live Daily Canadian Weather & Holiday Tracker Banner
    hol_banner_right = (
        f'<span class="holiday-active-pill">🎉 ACTIVE CANADIAN HOLIDAY: {active_hol["name"]}</span> '
        f'<span style="font-size:0.84rem;">— <i>{active_hol["summary"]}</i></span>'
        if active_hol
        else (
            f'<span style="font-size:0.84rem; color:#6D3B2E;">⏭️ <b>Next Canadian Holiday:</b> '
            f'<b>{upcoming_hol["name"]}</b> in <b>{upcoming_hol["days_until"]} day(s)</b> ({upcoming_hol["start_date_str"]})</span>'
            if upcoming_hol
            else ""
        )
    )
    st.markdown(
        f"""
        <div class="weather-tracker-card">
            <div style="display:flex; justify-content:space-between; flex-wrap:wrap; gap:0.45rem; align-items:center;">
                <div>
                    <b>🍁 Live Daily Canadian Weather & Season Tracker:</b>
                    <b>{weather['date_pretty']}</b> (Week {game['week']}, Day {game['day']}) · <b>{weather['season_label']}</b>
                </div>
                <div>
                    {weather['icon']} <b>{weather['condition']}</b> ·
                    🌡️ <b>High {weather['high_c']}°C / Low {weather['low_c']}°C</b> (Feels Like <b>{weather['feels_like_c']}°C</b>, Wind {weather['wind_kmh']} km/h · <i>{weather['precip_note']}</i>)
                </div>
            </div>
            <div style="margin-top:0.3rem; font-size:0.84rem; color:#4A3D3B;">
                🧣 <i>{weather['layer_cue']}</i> (Daily Café Craving Modifier: <b>{int(round(weather['craving_mod']*100)):+d}%</b> · Outdoor Walking PAL: <b>{weather['pal_mod']:+.2f}</b>)<br/>
                {hol_banner_right}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    active_ev = game.get("active_event")
    if isinstance(active_ev, dict):
        _hideaway_today_tag = (
            "Delphine's After-Close Hideaway Runs Tonight (Mon/Wed/Fri)"
            if is_delphine_hideaway_day(game["day"])
            else "No After-Close Hideaway Tonight (Mon/Wed/Fri Only)"
        )
        if active_ev.get("kind") in ("ione_takeover", "heroine_takeover"):
            st.warning(
                f"**{active_ev['name']} (Mandatory 1-on-1 Daytime Special Day — Leo Has Zero Choice! · {_hideaway_today_tag})**\n\n"
                f"*{active_ev.get('invite_excuse', active_ev['summary'])}*"
            )
        elif active_ev.get("kind") == "heroine_private_invite":
            st.info(
                f"**{active_ev['name']} (Milestone 1-on-1 Private Special-Event Invitation · {_hideaway_today_tag})**\n\n"
                f"*{active_ev.get('invite_excuse', active_ev['summary'])}*"
            )
        elif active_ev.get("kind") == "delphine_private":
            st.info(
                f"**{active_ev['name']} (1-on-1 Exclusive Private Invitation — 100% Delphine · {_hideaway_today_tag})**\n\n"
                f"*{active_ev.get('invite_excuse', active_ev['summary'])}*"
            )
        else:
            st.success(
                f"**{active_ev['name']} (Public Caldemere University Event — All {len(CHARACTERS)} Heroines Eligible · Delphine 100% Guaranteed!)** — "
                f"{active_ev['summary']}"
            )

    if game.get("last_llm_error"):
        st.error(f"Claude Sonnet 5.6 API Note (used built-in slice-of-life fallback): {game['last_llm_error']}")

    if game.get("last_timeskip_report"):
        rep = game["last_timeskip_report"]
        tg_note = (
            f" · 🍁 Included **{rep['thanksgiving_days_included']} Canadian Holiday Feast Days**"
            if rep["thanksgiving_days_included"] > 0
            else ""
        )
        with st.expander(
            f"📊 +{rep['days_skipped']}-Day Time-Skip Report (Permanent Gain vs. Residual Bloat){tg_note}",
            expanded=True,
        ):
            rep_rows = []
            for r in rep["per_girl"]:
                rep_rows.append(
                    {
                        "Student": f"{r['emoji']} {r['name']}",
                        "True Tissue (Before → After)": f"{r['start_kg']:.1f} → {r['end_kg']:.1f} kg",
                        "Permanent Δ Gain": f"{r['delta_kg']:+.2f} kg ({r['delta_lbs']:+.1f} lbs)",
                        "Residual Water Bloat": f"+{r['bloat_kg']:.2f} kg",
                        "Body Fat %": f"{r['start_bf_pct']:.1f}% → {r['end_bf_pct']:.1f}% ({r['delta_bf_pct']:+.1f}%)",
                        "Café Visits": r["visits_during_skip"],
                        "Holiday Feast Kcal": f"{r['thanksgiving_kcal']:,}" if r["thanksgiving_kcal"] > 0 else "0",
                        "Empty-Stomach Wardrobe Fit": r["fit_status"],
                    }
                )
            st.dataframe(pd.DataFrame(rep_rows), use_container_width=True, hide_index=True)

    if game["daily_metabolism_notes"]:
        for note in game["daily_metabolism_notes"]:
            st.warning(f"👗 **Wardrobe Denial Update:** {note}")
    if game.get("new_campaign_beats"):
        st.info("📌 **Campaign Beat Sheet Updated:** " + " · ".join(game["new_campaign_beats"]))

    col_story, col_spotlights = st.columns([1.14, 1.04], gap="large")

    with col_story:
        hdr_col, regen_col = st.columns([0.68, 0.32])
        with hdr_col:
            st.subheader(f"📜 {weather['month_day']} (W{game['week']}D{game['day']}) — {SLOTS_PER_DAY[game['slot_idx']]}")
            model_badge = scene.get(
                "generated_by",
                f"Built-in Slice-of-Life Engine (connect API key for live {DEFAULT_CLAUDE_MODEL})",
            )
            st.caption(f"📍 **{LOCATIONS[game['location_id']]['name']}** · Narrative: `{model_badge}`")
        with regen_col:
            if llm_config["enabled"] and not game["awaiting_next_slot"]:
                if st.button("✨ Rewrite Scene (Sonnet 5.6)", use_container_width=True):
                    with st.spinner(f"Claude Sonnet 5.6 (`{llm_config['model_id']}`) is rewriting scene..."):
                        prior_hist = _recent_story_snippets(game["story_log"][:-1])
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
                            timeskip_report=scene.get("timeskip_report"),
                            leo_cadence=scene.get("leo_cadence"),
                            slot_idx=game["slot_idx"],
                            seed=game["seed"],
                            wardrobe_overrides=game.get("wardrobe_overrides"),
                            posture_overrides=game.get("posture_overrides"),
                            underwear_overrides=game.get("underwear_overrides"),
                            turn_count=game["turn_count"],
                            campaign_beats_text=format_campaign_beat_sheet_for_llm(game),
                            anti_echo_guard=extract_recent_anti_echo_guard(game["story_log"][:-1]),
                            morning_gossip_directive=scene.get("morning_gossip_directive", ""),
                            active_event=active_ev,
                        )
                        if claude_text:
                            scene["full_narrative"] = claude_text
                            eff_tag = llm_config.get("_last_effort_badge", llm_config.get("effort", "auto"))
                            scene["generated_by"] = f"{llm_config['model_id']} [{eff_tag}]"
                            if game["story_log"]:
                                game["story_log"][-1]["scene_text"] = claude_text
                            game["last_llm_error"] = None
                            trigger_autosave(game, reason="Scene rewritten with Sonnet 5.6")
                        else:
                            game["last_llm_error"] = err
                    st.rerun()

        st.markdown(scene["full_narrative"])

        animal = scene["animal_note"]
        cadence_info = scene.get("leo_cadence", {})
        foam_str = animal.get("foam_art", "a round foam critter")
        cad_label = cadence_info.get("label", "Earnest Flashcard Muser")

        st.markdown(
            f"""
            <div class="leo-binder-card">
                🐾 <b>Open in Leo's <i>ETHO-204</i> Binder:</b> <b>{animal['animal']}</b> · <i>Speech Mode: {cad_label}</i><br/>
                📖 <b>Fun Fact:</b> {animal['fact']}<br/>
                ☕ <b>Today's Foam / Pastry Doodle:</b> <i>{foam_str}</i>
            </div>
            """,
            unsafe_allow_html=True,
        )

        fc_col1, fc_col2 = st.columns([0.42, 0.58])
        with fc_col1:
            if st.button("🎲 Flip Flashcard (New Animal & Cadence)", use_container_width=True):
                picked = flip_leo_flashcard(game)
                trigger_autosave(game, reason=f"Flipped flashcard to {picked['animal']}")
                st.rerun()
        with fc_col2:
            animal_picker_opts = [""] + [a["id"] for a in CUTE_ANIMAL_FACTS]
            animal_lookup = {a["id"]: a["animal"] for a in CUTE_ANIMAL_FACTS}
            chosen_aid = st.selectbox(
                "Or jump to a specific cute animal:",
                options=animal_picker_opts,
                index=0,
                label_visibility="collapsed",
                format_func=lambda aid: f"🔍 Pick from all {len(CUTE_ANIMAL_FACTS)} cute animals..." if not aid else f"🐾 {animal_lookup[aid]}",
            )
            if chosen_aid and chosen_aid != animal.get("id"):
                picked = flip_leo_flashcard(game, preferred_id=chosen_aid)
                trigger_autosave(game, reason=f"Selected flashcard {picked['animal']}")
                st.rerun()

        if not game["awaiting_next_slot"]:
            st.divider()
            st.markdown("#### 🧁 Gilded Finch & Canadian Holiday Event Specialties")

            ev_featured_ids = set(active_ev.get("featured_foods", [])) if isinstance(active_ev, dict) else set()
            hol_featured_ids = (set(active_hol.get("featured_foods", [])) if active_hol else set()) | ev_featured_ids
            season_key = weather["season_key"]

            def _menu_sort_key(item: dict) -> tuple:
                is_hol_pick = 0 if item["id"] in hol_featured_ids else 1
                is_season_event = 0 if (item.get("is_event_special") and season_key in item.get("featured_seasons", [])) else 1
                return (is_hol_pick, is_season_event)

            sorted_menu = [m_item for m_item in sorted(CAFE_MENU, key=_menu_sort_key) if m_item["kcal"] > 100]
            if not sorted_menu:
                sorted_menu = sorted(CAFE_MENU, key=_menu_sort_key)
            menu_options = {}
            for m_item in sorted_menu:
                if m_item["id"] in hol_featured_ids:
                    prefix = "🎉 [TODAY'S HOLIDAY SPECIAL] "
                elif m_item.get("is_event_special") and season_key in m_item.get("featured_seasons", []):
                    prefix = f"{m_item.get('event_badge', '🍁 Seasonal')} · "
                else:
                    prefix = ""
                menu_options[m_item["id"]] = (
                    f"{prefix}{m_item['name']} ({m_item['kcal']} kcal · ~{m_item.get('serving_mass_kg', 0.25):.2f} kg)"
                )
            menu_key_list = list(menu_options.keys())

            present_metrics = {cid: get_character_metrics(game["characters"][cid]) for cid in present_ids}
            ready_100_ids = [
                cid
                for cid in present_ids
                if present_metrics[cid].get("is_at_full_appetite", present_metrics[cid]["appetite_readiness_pct"] >= 100)
            ]
            below_100_ids = [cid for cid in present_ids if cid not in ready_100_ids]

            action_triggered = None
            custom_text = ""
            per_girl_choices_payload = None
            serve_quantity = 1
            selected_menu_id = menu_key_list[0]
            extra_portion = True

            if ready_100_ids and not below_100_ids:
                st.caption(
                    "✅ **100% Appetite Ready:** Everyone present is at **100% Appetite**, so by default she will eat her chosen specialty all the way to her max limit!"
                )
                selected_menu_id = st.selectbox(
                    "Select House Pastry, Drink, or Canadian Event Special (today's holiday/seasonal foods float to the top!):",
                    options=menu_key_list,
                    format_func=lambda k: menu_options[k],
                )
                extra_portion = st.checkbox(
                    "🐾 Add Leo's Airheaded 'Winter Mammal Insulation' Bonus (+Extra Whipped Breve Cream & Test-Batch Swirls)",
                    value=True,
                )
                if st.button("🥐 Serve Specialty — Eat to Max Limit (100% Appetite)", use_container_width=True, type="primary"):
                    action_triggered = "serve_over_capacity"

                if len(present_ids) > 1:
                    with st.expander("🎯 Or Pick Individual Max-Feast Specialties Per Girl", expanded=False):
                        per_girl_100_labels = {
                            "serve_over_capacity": "🥐 Eat Specialty to Max Limit (100%)",
                            "no_action": "⏸️ No Action (Skip)",
                        }
                        draft_per_girl = {}
                        for pg_cid in present_ids:
                            pg_spec = CHARACTERS[pg_cid]
                            pg_c1, pg_c2 = st.columns([0.42, 0.58])
                            with pg_c1:
                                pg_act = st.selectbox(
                                    f"{pg_spec['emoji']} {pg_spec['name']} — Action",
                                    options=list(per_girl_100_labels.keys()),
                                    format_func=lambda k: per_girl_100_labels[k],
                                    key=f"pg_act100_{game['turn_count']}_{pg_cid}",
                                )
                            with pg_c2:
                                pg_food = st.selectbox(
                                    f"{pg_spec['name']} — Specialty",
                                    options=menu_key_list,
                                    format_func=lambda k: menu_options[k],
                                    key=f"pg_food100_{game['turn_count']}_{pg_cid}",
                                )
                            draft_per_girl[pg_cid] = {
                                "choice_type": pg_act,
                                "menu_item_id": pg_food,
                                "serve_quantity": 1.0,
                                "extra_portion": extra_portion,
                            }
                        if st.button("🎯 Apply Individual Max-Feast Choices", use_container_width=True):
                            if any(cfg["choice_type"] != "no_action" for cfg in draft_per_girl.values()):
                                action_triggered = "per_girl_custom"
                                per_girl_choices_payload = draft_per_girl
                            else:
                                st.warning("Keep at least one present girl active to serve.")

            elif below_100_ids and not ready_100_ids:
                selected_menu_id = "herbal_tea"
                extra_portion = False
                status_bits = [
                    f"**{CHARACTERS[cid]['name']}** ({present_metrics[cid]['appetite_readiness_pct']}% Appetite)"
                    for cid in below_100_ids
                ]
                st.info(
                    f"🍵 **Below 100% Appetite:** {', '.join(status_bits)} isn't back at 100% appetite yet. "
                    "Choose to either take a walk with warm herbal tea or massage her belly so her fullness and satiety hangover settle!"
                )
                rc1, rc2 = st.columns(2)
                with rc1:
                    if st.button("🍵 Walk & Give Herbal Tea", use_container_width=True, type="primary"):
                        action_triggered = "light_tea_and_walk"
                with rc2:
                    if st.button("💆 Massage Belly", use_container_width=True, type="primary"):
                        action_triggered = "massage_belly"

                if len(present_ids) > 1:
                    with st.expander("🎯 Or Choose Tea & Walk vs. Belly Massage Individually Per Girl", expanded=False):
                        relief_labels = {
                            "light_tea_and_walk": "🍵 Walk & Give Herbal Tea",
                            "massage_belly": "💆 Massage Belly",
                            "no_action": "⏸️ No Action (Skip)",
                        }
                        draft_per_girl = {}
                        for pg_cid in present_ids:
                            pg_spec = CHARACTERS[pg_cid]
                            pg_pct = present_metrics[pg_cid]["appetite_readiness_pct"]
                            pg_act = st.selectbox(
                                f"{pg_spec['emoji']} {pg_spec['name']} ({pg_pct}% Appetite) — Relief Option",
                                options=list(relief_labels.keys()),
                                format_func=lambda k: relief_labels[k],
                                key=f"pg_rel_{game['turn_count']}_{pg_cid}",
                            )
                            draft_per_girl[pg_cid] = {
                                "choice_type": pg_act,
                                "menu_item_id": "herbal_tea",
                                "serve_quantity": 1.0,
                                "extra_portion": False,
                            }
                        if st.button("🎯 Apply Individual Relief Choices", use_container_width=True):
                            if any(cfg["choice_type"] != "no_action" for cfg in draft_per_girl.values()):
                                action_triggered = "per_girl_custom"
                                per_girl_choices_payload = draft_per_girl
                            else:
                                st.warning("Select Tea & Walk or Belly Massage for at least one girl.")

            else:
                # Mixed multi-girl scene: 100% girls eat to max; <100% girls get Tea & Walk or Belly Massage
                st.info(
                    "🧁 **Mixed Appetite Group:** Girls at **100% Appetite** eat their chosen specialty to their max limit by default, "
                    "while girls **below 100% Appetite** can either walk with herbal tea or receive a belly massage."
                )
                extra_portion = st.checkbox(
                    "🐾 Add Leo's Airheaded 'Winter Mammal Insulation' Bonus (+Extra Whipped Breve Cream & Test-Batch Swirls)",
                    value=True,
                )
                draft_per_girl = {}
                for pg_cid in present_ids:
                    pg_spec = CHARACTERS[pg_cid]
                    pg_pct = present_metrics[pg_cid]["appetite_readiness_pct"]
                    if pg_cid in ready_100_ids:
                        pg_c1, pg_c2 = st.columns([0.44, 0.56])
                        opt_100 = {
                            "serve_over_capacity": "🥐 Eat Specialty to Max Limit (100% Appetite)",
                            "no_action": "⏸️ No Action (Skip)",
                        }
                        with pg_c1:
                            pg_act = st.selectbox(
                                f"{pg_spec['emoji']} {pg_spec['name']} (100% Appetite)",
                                options=list(opt_100.keys()),
                                format_func=lambda k: opt_100[k],
                                key=f"pg_mix_act_{game['turn_count']}_{pg_cid}",
                            )
                        with pg_c2:
                            pg_food = st.selectbox(
                                f"{pg_spec['name']} — Max-Feast Specialty",
                                options=menu_key_list,
                                format_func=lambda k: menu_options[k],
                                key=f"pg_mix_food_{game['turn_count']}_{pg_cid}",
                            )
                        draft_per_girl[pg_cid] = {
                            "choice_type": pg_act,
                            "menu_item_id": pg_food,
                            "serve_quantity": 1.0,
                            "extra_portion": extra_portion,
                        }
                    else:
                        opt_rel = {
                            "light_tea_and_walk": "🍵 Walk & Give Herbal Tea",
                            "massage_belly": "💆 Massage Belly",
                            "no_action": "⏸️ No Action (Skip)",
                        }
                        pg_act = st.selectbox(
                            f"{pg_spec['emoji']} {pg_spec['name']} ({pg_pct}% Appetite — Below 100%)",
                            options=list(opt_rel.keys()),
                            format_func=lambda k: opt_rel[k],
                            key=f"pg_mix_rel_{game['turn_count']}_{pg_cid}",
                        )
                        draft_per_girl[pg_cid] = {
                            "choice_type": pg_act,
                            "menu_item_id": "herbal_tea",
                            "serve_quantity": 1.0,
                            "extra_portion": False,
                        }
                if st.button("✨ Confirm Turn Actions for Present Girls", use_container_width=True, type="primary"):
                    if any(cfg["choice_type"] != "no_action" for cfg in draft_per_girl.values()):
                        action_triggered = "per_girl_custom"
                        per_girl_choices_payload = draft_per_girl
                    else:
                        st.warning("Keep at least one action selected above.")

            if action_triggered:
                rng = random.Random(game["seed"] + game["turn_count"] * 313 + random.randint(1, 999))
                mem = ensure_leo_speech_memory(game)
                procedural_outcome, action_ledger, updated_spots, fed_ids = resolve_player_choice(
                    choice_type=action_triggered,
                    player_name="Leo",
                    location_id=game["location_id"],
                    week=game["week"],
                    present_ids=present_ids,
                    char_states=game["characters"],
                    menu_item_id=selected_menu_id,
                    extra_portion=extra_portion,
                    secrets_known=game["secrets_known"],
                    rng=rng,
                    custom_text=custom_text,
                    speech_memory=mem,
                    active_animal_note=scene["animal_note"],
                    serve_quantity=float(serve_quantity),
                    day=game["day"],
                    slot_idx=game["slot_idx"],
                    seed=game["seed"],
                    wardrobe_overrides=game.get("wardrobe_overrides"),
                    posture_overrides=game.get("posture_overrides"),
                    underwear_overrides=game.get("underwear_overrides"),
                    turn_count=game["turn_count"],
                    game_ref=game,
                    active_event=active_ev,
                    per_girl_choices=per_girl_choices_payload,
                )
                for fid in fed_ids:
                    if fid not in game["fed_at_cafe_today"]:
                        game["fed_at_cafe_today"].append(fid)
                scan_and_queue_heroine_milestone_invites(game)
                game["new_campaign_beats"] = scan_and_record_campaign_beats(game, event_hint="action")

                outcome_text = procedural_outcome
                outcome_model = "Built-in Slice-of-Life Engine"

                if llm_config["enabled"]:
                    prior_hist = _recent_story_snippets(game["story_log"][:-1])
                    anti_echo = extract_recent_anti_echo_guard(game["story_log"][:-1])
                    beats_txt = format_campaign_beat_sheet_for_llm(game)
                    with st.spinner(
                        f"Claude Sonnet 5.6 (`{llm_config['model_id']}`) is writing slice-of-life continuation..."
                    ):
                        claude_outcome, err = generate_turn_outcome_with_claude(
                            config=llm_config,
                            player_name="Leo",
                            location_id=game["location_id"],
                            week=game["week"],
                            day=game["day"],
                            slot_name=SLOTS_PER_DAY[game["slot_idx"]],
                            present_ids=present_ids,
                            char_states=game["characters"],
                            secrets_known=game["secrets_known"],
                            opening_scene_text=scene["full_narrative"],
                            action_ledger=action_ledger,
                            recent_history=prior_hist,
                            animal_note=scene["animal_note"],
                            leo_cadence=scene.get("leo_cadence"),
                            slot_idx=game["slot_idx"],
                            seed=game["seed"],
                            wardrobe_overrides=game.get("wardrobe_overrides"),
                            posture_overrides=game.get("posture_overrides"),
                            underwear_overrides=game.get("underwear_overrides"),
                            turn_count=game["turn_count"],
                            campaign_beats_text=beats_txt,
                            anti_echo_guard=anti_echo,
                            morning_gossip_directive=scene.get("morning_gossip_directive", ""),
                            active_event=active_ev,
                        )
                        if claude_outcome:
                            outcome_text = claude_outcome
                            eff_tag = llm_config.get("_last_effort_badge", llm_config.get("effort", "auto"))
                            outcome_model = f"{llm_config['model_id']} [{eff_tag}]"
                            game["last_llm_error"] = None
                        else:
                            game["last_llm_error"] = err

                game["last_outcome_text"] = outcome_text
                game["last_action_ledger"] = action_ledger
                game["last_outcome_generated_by"] = outcome_model
                game["current_scene"]["spotlights"] = updated_spots
                game["awaiting_next_slot"] = True
                if game["story_log"]:
                    game["story_log"][-1]["outcome"] = outcome_text
                    game["story_log"][-1]["spotlights"] = updated_spots
                trigger_autosave(game, reason=f"Turn {game['turn_count']} action resolved")
                st.rerun()

        else:
            st.divider()
            out_hdr, out_regen = st.columns([0.68, 0.32])
            with out_hdr:
                st.markdown("#### 💬 Slice-of-Life Scene Continuation")
                if game.get("last_outcome_generated_by"):
                    st.caption(f"Narrated by: `{game['last_outcome_generated_by']}`")
            with out_regen:
                if llm_config["enabled"] and game.get("last_action_ledger"):
                    if st.button("🔄 Rewrite Outcome (Sonnet 5.6)", use_container_width=True):
                        prior_hist = _recent_story_snippets(game["story_log"][:-1])
                        with st.spinner(f"Claude Sonnet 5.6 (`{llm_config['model_id']}`) is rewriting outcome..."):
                            claude_outcome, err = generate_turn_outcome_with_claude(
                                config=llm_config,
                                player_name="Leo",
                                location_id=game["location_id"],
                                week=game["week"],
                                day=game["day"],
                                slot_name=SLOTS_PER_DAY[game["slot_idx"]],
                                present_ids=present_ids,
                                char_states=game["characters"],
                                secrets_known=game["secrets_known"],
                                opening_scene_text=scene["full_narrative"],
                                action_ledger=game["last_action_ledger"],
                                recent_history=prior_hist,
                                animal_note=scene["animal_note"],
                                leo_cadence=scene.get("leo_cadence"),
                                slot_idx=game["slot_idx"],
                                seed=game["seed"],
                                wardrobe_overrides=game.get("wardrobe_overrides"),
                                posture_overrides=game.get("posture_overrides"),
                                underwear_overrides=game.get("underwear_overrides"),
                                turn_count=game["turn_count"],
                                campaign_beats_text=format_campaign_beat_sheet_for_llm(game),
                                anti_echo_guard=extract_recent_anti_echo_guard(game["story_log"][:-1]),
                                morning_gossip_directive=scene.get("morning_gossip_directive", ""),
                                active_event=active_ev,
                            )
                            if claude_outcome:
                                game["last_outcome_text"] = claude_outcome
                                eff_tag = llm_config.get("_last_effort_badge", llm_config.get("effort", "auto"))
                                game["last_outcome_generated_by"] = f"{llm_config['model_id']} [{eff_tag}]"
                                if game["story_log"]:
                                    game["story_log"][-1]["outcome"] = claude_outcome
                                game["last_llm_error"] = None
                                trigger_autosave(game, reason="Outcome rewritten with Sonnet 5.6")
                            else:
                                game["last_llm_error"] = err
                        st.rerun()

            st.markdown(game["last_outcome_text"])

            st.divider()
            st.markdown("#### 🚶 Day & After-Hours Advance (Delphine's Secret Hideaway: Mon / Wed / Fri Only)")
            has_hideaway_tonight = (game["slot_idx"] == 0) and is_delphine_hideaway_day(game["day"])
            next_slot_idx = AFTER_CLOSE_SLOT_IDX if has_hideaway_tonight else 0
            next_slot_label = SLOTS_PER_DAY[next_slot_idx]

            probe_week = game["week"]
            probe_day = game["day"]
            if next_slot_idx == 0:
                probe_day += 1
                if probe_day > 7:
                    probe_day = 1
                    probe_week = min(SEMESTER_WEEKS, probe_week + 1)
            next_weather = get_daily_canadian_weather(probe_week, probe_day, game["seed"])
            next_hol = next_weather.get("active_holiday")

            if next_slot_idx == AFTER_CLOSE_SLOT_IDX:
                default_loc = "vauclair_alcove"
            elif next_hol and next_hol.get("featured_location") in LOCATIONS:
                default_loc = next_hol["featured_location"]
            elif probe_week in (7, 14, 32) and probe_day in (5, 6):
                default_loc = "valecourt_house"
            elif next_weather["season_key"] in ("deep_winter", "late_winter") and next_weather["high_c"] >= -10 and probe_day in (6, 7):
                default_loc = "campus_ice_rink"
            elif next_weather["season_key"] == "maple_thaw" and probe_day in (6, 7):
                default_loc = "cabane_a_sucre"
            else:
                default_loc = "gilded_finch"

            chosen_event_id = "auto"
            if next_slot_idx == AFTER_CLOSE_SLOT_IDX:
                next_loc = "vauclair_alcove"
                chosen_event_id = "none"
                st.info(
                    f"🕯️ **Next Destination ({next_weather['weekday']} After Hours):** {LOCATIONS['vauclair_alcove']['name']} — "
                    f"*Delphine is a 100% guaranteed 1-on-1 encounter after close on Monday, Wednesday, and Friday nights (wearing her lingerie-like revealing outfits 100% of those nights!).*"
                )
                pref_girl = "delphine"
            else:
                sched_ev_next = get_active_day_event(probe_week, probe_day)
                next_up_ev = get_next_upcoming_special_event(probe_week, probe_day)
                valid_pending_invs = [iv for iv in game.get("pending_heroine_invites", []) if iv.get("heroine_id") in CHARACTERS]
                probe_hideaway_clause = (
                    "Delphine's Mon/Wed/Fri after-close hideaway still runs that evening!"
                    if is_delphine_hideaway_day(probe_day)
                    else "no after-close hideaway that evening (Mon/Wed/Fri only)"
                )

                if sched_ev_next and sched_ev_next.get("kind") == "delphine_private":
                    st.info(
                        f"💌 **Specific-Day Private VIP Invitation ({next_weather['date_pretty']} · W{probe_week}D{probe_day} — 100% Delphine Encounter):** "
                        f"**{sched_ev_next['name']}**\n\n*{sched_ev_next['invite_excuse']}*"
                    )
                    rsvp_choice = st.radio(
                        f"RSVP for **{next_weather['month_day']}**:",
                        options=["attend", "decline"],
                        index=0,
                        format_func=lambda r: (
                            f"💌 Accept Delphine's Scheduled Private Invitation — {LOCATIONS[sched_ev_next['location_id']]['name']} (1-on-1 Fancy Couture)"
                            if r == "attend"
                            else "☕ Politely Decline & Work Regular Daytime Campus / Café Shift Instead"
                        ),
                    )
                    if rsvp_choice == "attend":
                        chosen_event_id = sched_ev_next["id"]
                        next_loc = sched_ev_next["location_id"]
                        pref_girl = "delphine"
                    else:
                        chosen_event_id = "none"
                        loc_keys = [k for k in LOCATIONS.keys() if k not in PRIVATE_LOCKED_LOCATION_IDS]
                        next_loc = st.selectbox(
                            f"Where will Leo be for **{next_slot_label}**?",
                            options=loc_keys,
                            index=loc_keys.index("gilded_finch"),
                            format_func=lambda lid: LOCATIONS[lid]["name"],
                        )
                        pref_girl = "auto"

                elif sched_ev_next and sched_ev_next.get("kind") == "public_university":
                    st.success(
                        f"🏛️ **Specific-Day Public University Event ({next_weather['date_pretty']} · W{probe_week}D{probe_day}):** "
                        f"**{sched_ev_next['name']}** — *{sched_ev_next['summary']}* *(All {len(CHARACTERS)} Heroines Eligible · Delphine 100% Guaranteed!)*"
                    )
                    pub_rsvp = st.radio(
                        f"Schedule for **{next_weather['month_day']}**:",
                        options=["attend", "skip"],
                        index=0,
                        format_func=lambda r: (
                            f"🏛️ Attend {sched_ev_next['name']} @ {LOCATIONS[sched_ev_next['location_id']]['name']} (Delphine 100% + 2 Attendees)"
                            if r == "attend"
                            else "☕ Skip Event & Work Quiet Campus / Café Shift Instead"
                        ),
                    )
                    if pub_rsvp == "attend":
                        chosen_event_id = sched_ev_next["id"]
                        next_loc = sched_ev_next["location_id"]
                        girl_opts = ["auto"] + [gid for gid in CHARACTERS.keys() if gid != "delphine"]
                        pref_girl = st.selectbox(
                            "Delphine is 100% guaranteed! Optionally spot one additional girl (or draw 2 purely at random across the other 6 girls):",
                            options=girl_opts,
                            format_func=lambda gid: "👑 Delphine (100% Guaranteed) + 🎲 2 Equal-Random Girls from the Other 6"
                            if gid == "auto"
                            else f"👑 Delphine (100%) + {CHARACTERS[gid]['emoji']} Guarantee {CHARACTERS[gid]['name']} + 1 Random Attendee",
                        )
                    else:
                        chosen_event_id = "none"
                        loc_keys = [k for k in LOCATIONS.keys() if k not in PRIVATE_LOCKED_LOCATION_IDS]
                        next_loc = st.selectbox(
                            f"Where will Leo be for **{next_slot_label}**?",
                            options=loc_keys,
                            index=loc_keys.index("gilded_finch"),
                            format_func=lambda lid: LOCATIONS[lid]["name"],
                        )
                        pref_girl = "auto"

                elif valid_pending_invs:
                    next_inv = valid_pending_invs[0]
                    inv_cid = next_inv["heroine_id"]
                    inv_spec = CHARACTERS[inv_cid]
                    inv_loc = HEROINE_PRIVATE_TAKEOVER_SPECS[inv_cid]["location_id"]
                    inv_pdays = int(game["characters"][inv_cid].get("private_days_with_leo", 0)) + 1
                    inv_req = int(HEROINE_REVEALING_UNLOCK_DAYS.get(inv_cid, 0))
                    if inv_cid == "ione" or inv_req == 0:
                        rev_note = f"1-on-1 in one of {inv_spec['name'].split()[0]}'s **30 private recovery-loft outfits** (Private Day #{inv_pdays})"
                    elif inv_pdays >= inv_req:
                        rev_note = f"1-on-1 in one of {inv_spec['name'].split()[0]}'s **20 fairly revealing private outfits** ({inv_pdays} private days ≥ {inv_req}!)"
                    else:
                        rev_note = f"1-on-1 private date ({inv_pdays}/{inv_req} private days toward unlocking her 20 revealing private outfits)"
                    st.info(
                        f"💝 **Milestone 1-on-1 Private Special-Event Invitation ({next_weather['date_pretty']} · W{probe_week}D{probe_day}):** "
                        f"**{next_inv['title']}**\n\n*{next_inv['invite_excuse']}*"
                    )
                    inv_rsvp = st.radio(
                        f"RSVP to **{inv_spec['name']}'s** Private Special Event for **{next_weather['month_day']}**:",
                        options=["accept", "decline"],
                        index=0,
                        format_func=lambda r: (
                            f"💝 Accept {inv_spec['name'].split()[0]}'s Private Special-Event Invitation — {LOCATIONS[inv_loc]['name']} ({rev_note})"
                            if r == "accept"
                            else "☕ Politely Decline Invitation & Follow Today's Scheduled Special Day"
                        ),
                    )
                    if inv_rsvp == "accept":
                        chosen_event_id = f"milestone_invite:{next_inv['invite_uid']}"
                        next_loc = inv_loc
                        pref_girl = inv_cid
                    else:
                        chosen_event_id = f"decline_milestone_invite:{next_inv['invite_uid']}"
                        fb_tk = get_mandatory_takeover_event(probe_week, probe_day, game["seed"], char_states=game["characters"])
                        if fb_tk:
                            next_loc = fb_tk["location_id"]
                            pref_girl = fb_tk.get("heroine_id", "ione")
                        else:
                            loc_keys = [k for k in LOCATIONS.keys() if k not in PRIVATE_LOCKED_LOCATION_IDS]
                            next_loc = st.selectbox(
                                f"Where will Leo be for **{next_slot_label}**?",
                                options=loc_keys,
                                index=loc_keys.index("gilded_finch"),
                                format_func=lambda lid: LOCATIONS[lid]["name"],
                            )
                            pref_girl = "auto"

                elif get_mandatory_takeover_event(probe_week, probe_day, game["seed"], char_states=game["characters"]) is not None:
                    mand_tk_next = get_mandatory_takeover_event(probe_week, probe_day, game["seed"], char_states=game["characters"])
                    tk_cid = mand_tk_next.get("heroine_id", "ione")
                    tk_spec = CHARACTERS.get(tk_cid, CHARACTERS["ione"])
                    tk_first = tk_spec["name"].split()[0]
                    chosen_event_id = mand_tk_next["id"]
                    next_loc = mand_tk_next["location_id"]
                    pref_girl = tk_cid
                    next_pdays = int(game["characters"][tk_cid].get("private_days_with_leo", 0)) + 1
                    req_pdays = int(HEROINE_REVEALING_UNLOCK_DAYS.get(tk_cid, 0))
                    attire_note = (
                        f"wearing one of her **20 fairly revealing private outfits** (Private Day #{next_pdays} ≥ {req_pdays} min!)"
                        if (req_pdays > 0 and next_pdays >= req_pdays)
                        else (
                            f"cozy private loungewear (Private Day #{next_pdays}/{req_pdays} before her 20 revealing private outfits unlock)"
                            if req_pdays > 0
                            else "in one of her 30 private recovery-loft outfits"
                        )
                    )
                    st.warning(
                        f"{tk_spec['emoji']} **MANDATORY {tk_first.upper()} 1-ON-1 SPECIAL DAY ({next_weather['date_pretty']} · W{probe_week}D{probe_day} — Equal 6-Girl Daily Rotation):** "
                        f"**{mand_tk_next['name']}**\n\n*{mand_tk_next['invite_excuse']}*\n\n"
                        f"🔒 **Destination Locked:** {LOCATIONS[next_loc]['name']} *(1-on-1 with {tk_spec['name']} {attire_note} — {probe_hideaway_clause})*"
                    )

                else:
                    chosen_event_id = "none"
                    if default_loc in PRIVATE_LOCKED_LOCATION_IDS:
                        default_loc = "gilded_finch"
                    if next_up_ev:
                        st.caption(
                            f"🎟️ *Next scheduled special event on calendar: **{next_up_ev['short_badge']}** on **{next_up_ev['date_str']}**.*"
                        )
                    loc_keys = [k for k in LOCATIONS.keys() if k not in PRIVATE_LOCKED_LOCATION_IDS]
                    next_loc = st.selectbox(
                        f"Where will Leo be for **{next_slot_label} ({next_weather['month_day']})**?",
                        options=loc_keys,
                        index=loc_keys.index(default_loc) if default_loc in loc_keys else 0,
                        format_func=lambda lid: f"{LOCATIONS[lid]['name']}"
                        + (
                            " 🎉 [Event Ballroom / Venue]"
                            if (LOCATIONS[lid].get("is_event_venue") and LOCATIONS[lid]["is_cafe"])
                            else (" ☕ [Leo's Café Shift]" if LOCATIONS[lid]["is_cafe"] else "")
                        ),
                    )
                    girl_opts = ["auto"] + [gid for gid in CHARACTERS.keys() if gid != "delphine"]
                    pref_girl = st.selectbox(
                        "Focus daytime encounter on a particular girl (optional):",
                        options=girl_opts,
                        format_func=lambda gid: "🎲 Equal Random Daytime Girls (Same Rate Across All 6 Non-Delphine Girls)"
                        if gid == "auto"
                        else f"{CHARACTERS[gid]['emoji']} {CHARACTERS[gid]['name']}",
                    )

            if st.button(f"➡️ Continue to {next_slot_label}", type="primary", use_container_width=True):
                with st.spinner(
                    f"Updating Canadian weather, digesting bloat & writing next scene with {llm_config['model_id']}..."
                    if llm_config["enabled"]
                    else "Advancing to next time slot & updating daily Canadian weather..."
                ):
                    advance_to_next_slot(
                        game,
                        next_location_id=next_loc,
                        preferred_girl=pref_girl,
                        llm_config=llm_config,
                        selected_event_id=chosen_event_id,
                    )
                st.rerun()

    with col_spotlights:
        st.subheader("👗 Live Appearance: Curves, Rolls/Folds, Underwear & Persistent Breaks")
        st.caption(
            "Displays build-specific rolls/folds/muffin-tops/love-handles, categorized outfits & private looks, underwear sets with persistent break & replacement tracking, side/three-quarter non-leaning postures, and a 1-click copy Venice AI Qwen Image 3 Pro image & dynamic negative prompt."
        )

        if any("qwen3_pro_v3" not in s.get("flux_prompt_bundle", {}) for s in scene.get("spotlights", [])):
            refresh_scene_spotlights(game)
            scene = game["current_scene"]

        w_overrides = game.setdefault("wardrobe_overrides", {})
        p_overrides = game.setdefault("posture_overrides", {})
        u_overrides = game.setdefault("underwear_overrides", {})

        for spot in scene["spotlights"]:
            cid = spot["id"]
            spec_c = CHARACTERS[cid]
            cstate_c = game["characters"][cid]
            m = spot["metrics"]
            posture = spot["posture"]
            malf = spot["wardrobe_malfunction"]
            ofit = spot.get("outfit_fit", {})
            ufit = spot.get("underwear_fit", {})
            folds = spot.get("anatomy_folds", m.get("anatomy_folds", {}))
            d_hab = spot.get("delphine_habit")

            true_sign = "+" if m["true_gain_kg"] >= 0 else ""
            bf_sign = "+" if m["delta_bf_pct"] >= 0 else ""
            waist_disp = (
                f"{m['resting_waist_cm']:.0f}W → <b>{m['waist_cm']:.0f}W cm (+{m['bloat_waist_cm']:.1f} cm bloat)</b>"
                if m["bloat_waist_cm"] >= 0.5
                else f"{m['resting_waist_cm']:.0f}W cm (unbloated)"
            )
            digestion_line = (
                f"<br/><b>Recent Digestion:</b> -{m['last_bloat_faded_kg']:.2f} kg temporary bloat faded · "
                f"+{m['last_bloat_converted_kg']:.2f} kg converted to real tissue"
                if (m.get("last_bloat_faded_kg", 0.0) >= 0.08 or m.get("last_bloat_converted_kg", 0.0) >= 0.02)
                else ""
            )
            stomach_fill_line = (
                f"<b>Consumption Limit ({m['build_archetype']}):</b> {m['stomach_bloat_kg']:.2f} / {m['stomach_capacity_kg']:.2f} kg "
                f"(Base {m['base_stomach_capacity_kg']:.2f} → Max Trained {m['max_trained_comfortable_cap_kg']:.2f} kg · <b>{m['stomach_fill_pct']:.0f}%</b> · "
                f"Push ceiling <b>{m['max_push_capacity_kg']:.2f} kg</b> [{m['max_push_pct']}%] · "
                f"Stretch <b>{m['stretch_trained_pct']}%</b> trained)"
            )
            appetite_line = (
                f"<br/><b>Appetite & Feast Hangover:</b> {m['appetite_status_label']} · "
                f"<b>Heavy-Weight Hangover Resistance:</b> {m['heavy_resistance_pct']}%"
            )
            pending_conv_line = (
                f" · <b>Digesting → Tissue:</b> ~{m['current_meal_kcal']:,} kcal → <b>~+{m['pending_tissue_kg']:.2f} kg</b> real curves"
                if m.get("pending_tissue_kg", 0.0) >= 0.03
                else ""
            )
            rep_pill_txt = (
                "💥 Broken All Day (Replaced Tonight!)"
                if ofit.get("is_broken_today")
                else malf.get("replacement_badge", "🏷️ Original Tailoring")
            )
            pdays_disp = int(m.get("private_days_with_leo", 0))
            req_pdays_disp = int(m.get("revealing_private_unlock_days", 0))
            if req_pdays_disp > 0:
                rev_outfits_html = (
                    " · <b>20 Revealing Private Outfits:</b> 🔓 <b>Unlocked!</b>"
                    if m.get("revealing_private_unlocked")
                    else f" · <b>20 Revealing Private Outfits:</b> 🔒 Locked ({pdays_disp}/{req_pdays_disp} private days)"
                )
            else:
                rev_outfits_html = ""
            st.markdown(
                f"""
                <div class="spotlight-card">
                    <div style="font-size:1.08rem; font-weight:700;">
                        {spot['emoji']} {spot['name']} — <span style="color:#9E3F52;">{m['stage_label']}</span>
                    </div>
                    <div>
                        <span class="bvg-pill">{m['bloat_vs_gain_badge']}</span>
                        <span class="posture-pill">🧍 {posture['label']}</span>
                        <span class="outfit-pill">👗 [{spot.get('outfit_category', {}).get('short', 'Outfit')}] {spot['outfit_label']} · {rep_pill_txt}</span>
                        <span class="underwear-pill">🎀 {spot['underwear_label']} · {ufit.get('status_badge', 'Smooth Fit')}</span>
                        <span class="folds-pill">🍑 {folds.get('summary_badge', 'Smooth Silhouette')}</span>
                        <span class="continuity-pill">🕒 {spot.get('continuity_delta', {}).get('summary_pill', 'Active Scene')}</span>
                    </div>
                    <div style="font-size:0.84rem; color:#5B4749; margin: 0.45rem 0 0.3rem 0; line-height:1.45;">
                        <b>Build & Regional Gain Rate:</b> {m['build_archetype']} → <i>{m['gain_focus_short']}</i><br/>
                        <b>Rolls, Folds, Love-Handles & Muffin-Top:</b> {folds.get('summary_badge', 'None yet')}<br/>
                        <b>True Permanent Weight:</b> {m['true_weight_kg']:.1f} kg ({m['true_weight_lbs']:.1f} lbs | {true_sign}{m['true_gain_kg']:.2f} kg real tissue) ·
                        <b>Body Fat:</b> {m['body_fat_pct']:.1f}% ({bf_sign}{m['delta_bf_pct']:.1f}%)<br/>
                        <b>Temporary Bloat:</b> +{m['total_bloat_kg']:.2f} kg ({m['stomach_bloat_kg']:.2f} kg stomach + {m['glycogen_water_kg']:.2f} kg water · <i>{m['bloat_label']}</i>) ·
                        <b>Scale Total:</b> {m['total_weight_kg']:.1f} kg<br/>
                        <b>Intraday Digestion:</b> {m['hourly_stomach_rate_pct']:.1f}%/hr ({m['digestion_delta_pct']:+.1f}%/hr from {m['base_hourly_stomach_rate_pct']:.1f}% · ~{m['slot_digestion_pct']:.0f}%/slot, t½ {m['gastric_half_life_hrs']:.1f}h)<br/>
                        {stomach_fill_line}{pending_conv_line}{appetite_line}{digestion_line}<br/>
                        <b>Measurements:</b> {m['bust_cm']:.0f}B – {waist_disp} – {m['hips_cm']:.0f}H cm (Thigh {m['thigh_cm']:.0f} cm)<br/>
                        <b>Outer Outfit:</b> <i>{spot['outfit']}</i><br/>
                        <b>Active Underwear ({ufit.get('status_badge', '')}):</b> <i>{spot['underwear']}</i><br/>
                        <b>Resting Outfit Fit:</b> {m['resting_fit_status']} · <b>Live Waistband Fit:</b> {m['fit_status']}<br/>
                        <b>1-on-1 Private Days with Leo:</b> {pdays_disp} days{rev_outfits_html}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            _render_malfunction_box(malf)

            if d_hab:
                st.markdown(
                    f'<div class="habit-box">{_md_bold_to_html(d_hab["spotlight_prose"])}</div>',
                    unsafe_allow_html=True,
                )
            if spot.get("possessive_quirk"):
                st.markdown(
                    f'<div class="habit-box">{_md_bold_to_html(spot["possessive_quirk"]["spotlight_prose"])}</div>',
                    unsafe_allow_html=True,
                )

            is_priv_ctx_now = bool(
                (active_ev and active_ev.get("kind") in ("heroine_takeover", "heroine_private_invite") and active_ev.get("heroine_id") == cid)
                or (LOCATIONS.get(game["location_id"], {}).get("is_private_takeover") and cid in LOCATIONS.get(game["location_id"], {}).get("frequent_girls", []))
            )
            avail_w_keys = [
                wk for wk in spec_c["wardrobe"].keys()
                if not (cid in HEROINE_REVEALING_UNLOCK_DAYS and wk.startswith(f"{cid}_private_") and not (m.get("revealing_private_unlocked") and is_priv_ctx_now))
            ]
            n_outfits = len(avail_w_keys)
            n_undies = len(spec_c.get("underwear_wardrobe", {}))
            with st.expander(
                f"🎛️ Switch {spot['name'].split()[0]}'s Posture (6), Outfit ({n_outfits}) or Underwear ({n_undies})",
                expanded=False,
            ):
                sw_col1, sw_col2, sw_col3 = st.columns(3)
                posture_list = CHARACTER_POSTURES[cid]
                p_opts = ["auto"] + [p["id"] for p in posture_list]
                p_labels = {"auto": "🔄 Auto Posture"}
                for p_entry in posture_list:
                    p_labels[p_entry["id"]] = f"🧍 {p_entry['label']}"
                cur_p_ov = p_overrides.get(cid, "auto")

                with sw_col1:
                    new_p_ov = st.selectbox(
                        "Posture (6)",
                        options=p_opts,
                        index=p_opts.index(cur_p_ov) if cur_p_ov in p_opts else 0,
                        format_func=lambda k, pl=p_labels: pl.get(k, k),
                        key=f"play_posture_{cid}",
                    )

                w_keys = ["auto"] + avail_w_keys
                cur_w_ov = w_overrides.get(cid, "auto")
                b_map = cstate_c.get("broken_outfits_today", {})
                r_map = cstate_c.get("replaced_outfits", {})

                def _fmt_w_opt(k: str, bm=b_map, rm=r_map) -> str:
                    if k == "auto":
                        return "🔄 Auto (Daily / Event / Holiday / Hideaway)"
                    cat_short = get_outfit_category_info(k)["short"]
                    base_lbl = f"[{cat_short}] {WARDROBE_LABELS.get(k, k)}"
                    if k in bm:
                        return f"💥 [BROKEN TODAY] {base_lbl}"
                    if k in rm:
                        return f"🧵 [Replaced ×{rm[k]['times_replaced']}] {base_lbl}"
                    return base_lbl

                with sw_col2:
                    new_w_ov = st.selectbox(
                        f"Outfit ({n_outfits} Looks)",
                        options=w_keys,
                        index=w_keys.index(cur_w_ov) if cur_w_ov in w_keys else 0,
                        format_func=_fmt_w_opt,
                        key=f"play_wardrobe_{cid}",
                    )

                u_keys = ["auto"] + list(spec_c.get("underwear_wardrobe", {}).keys())
                cur_u_ov = u_overrides.get(cid, "auto")
                with sw_col3:
                    new_u_ov = st.selectbox(
                        f"Underwear ({n_undies} Sets)",
                        options=u_keys,
                        index=u_keys.index(cur_u_ov) if cur_u_ov in u_keys else 0,
                        format_func=lambda k, bu=cstate_c.get("broken_underwear_today", {}), ru=cstate_c.get("replaced_underwear", {}): (
                            "🔄 Auto Daily Set"
                            if k == "auto"
                            else (
                                f"💥 [BROKEN TODAY] {UNDERWEAR_LABELS.get(k, k)}"
                                if k in bu
                                else (
                                    f"🧵 [Replaced ×{ru[k]['times_replaced']}] {UNDERWEAR_LABELS.get(k, k)}"
                                    if k in ru
                                    else UNDERWEAR_LABELS.get(k, k)
                                )
                            )
                        ),
                        key=f"play_underwear_{cid}",
                    )

                if new_p_ov != cur_p_ov or new_w_ov != cur_w_ov or new_u_ov != cur_u_ov:
                    p_overrides[cid] = new_p_ov
                    w_overrides[cid] = new_w_ov
                    u_overrides[cid] = new_u_ov
                    refresh_scene_spotlights(game)
                    trigger_autosave(game, reason=f"Updated {spot['name'].split()[0]} posture/outfit/underwear")
                    st.rerun()

            st.markdown(spot["full_description"])
            if spot.get("visual_prompt"):
                f_bundle = spot.get("flux_prompt_bundle", {})
                _render_qwen3_pro_copy_expander(
                    first_nm=spot["name"].split()[0],
                    band_lbl=f_bundle.get("flux_band_label", m["stage_label"]),
                    fit_mode_lbl=f_bundle.get("flux_fit_mode_badge", malf["tier_badge"]),
                    budget_lbl=f_bundle.get("flux_budget_badge", "Qwen Image 3 Pro"),
                    posture_lbl=posture["label"],
                    outfit_lbl=spot["outfit_label"],
                    rep_lbl=rep_pill_txt,
                    folds_lbl=folds.get("summary_badge", "Smooth"),
                    unified_txt=f_bundle.get("flux_unified_prompt", spot["visual_prompt"]),
                    neg_txt=f_bundle.get("flux_negative_prompt", VENICE_FLUX3_DEFAULT_NEGATIVE_PROMPT),
                    progress_lbl=f_bundle.get("flux_progress_summary", ""),
                    expanded=True,
                )
            st.markdown(
                f'<div class="denial-box">🗣️ <b>Unaware / In Denial:</b> {spot["denial_quote"]}</div>',
                unsafe_allow_html=True,
            )
            st.write("")

# ===========================================================================
# TAB 2: ALL 7 FEMALE STUDENT DOSSIERS (CATEGORIZED OUTFITS, UNDERWEAR SETS & FOLDS)
# ===========================================================================
with tab_dossiers:
    st.subheader(f"👩‍🎓 Caldemere Female Cast ({len(CHARACTERS)} Heroines) — {_TOTAL_CAST_OUTFITS} Categorized Outfits (Daily · Special Occasion/Fancy · Holiday/Seasonal · Secret Hideaway), {_TOTAL_CAST_UNDERWEAR} Underwear Sets & Folds")
    st.caption(
        "Inspect each student's permanent curves, build-specific muffin-tops/love-handles/rolls/folds, multiple underwear pairs, and permanently replaced broken outfits."
    )

    w_overrides = game.setdefault("wardrobe_overrides", {})
    p_overrides = game.setdefault("posture_overrides", {})
    u_overrides = game.setdefault("underwear_overrides", {})

    for cid, spec in CHARACTERS.items():
        cstate = game["characters"][cid]
        spot = describe_female_character(
            cstate,
            game["location_id"],
            game["week"],
            day=game["day"],
            slot_idx=game["slot_idx"],
            seed=game["seed"],
            wardrobe_override=w_overrides.get(cid, "auto"),
            posture_override=p_overrides.get(cid, "auto"),
            underwear_override=u_overrides.get(cid, "auto"),
            persist_break=False,
            active_event=game.get("active_event"),
        )
        m = spot["metrics"]
        malf = spot["wardrobe_malfunction"]
        folds = spot["anatomy_folds"]
        n_out = len(spec["wardrobe"])
        n_und = len(spec.get("underwear_wardrobe", {}))

        with st.expander(
            f"{spec['emoji']} {spec['name']} — True: {m['true_weight_kg']:.1f} kg ({m['true_gain_kg']:+.2f} kg) · "
            f"{folds['summary_badge']} · {malf['tier_badge']}",
            expanded=(cid in ("delphine", "nessa", "elowen")),
        ):
            st.caption(
                f"**Build & Gain Signature:** {m['build_archetype']} — *{m['gain_focus_short']}* | "
                f"**Broken Outfits Today:** {len(cstate.get('broken_outfits_today', {}))} · "
                f"**Replaced Outfits:** {len(cstate.get('replaced_outfits', {}))}/{n_out} · "
                f"**Broken Underwear Today:** {len(cstate.get('broken_underwear_today', {}))} · "
                f"**Replaced Underwear:** {len(cstate.get('replaced_underwear', {}))}/{n_und}"
            )
            mc1, mc2, mc3, mc4, mc5, mc6 = st.columns(6)
            mc1.metric("True Permanent Weight", f"{m['true_weight_kg']:.1f} kg", f"{m['true_gain_kg']:+.2f} kg real tissue")
            mc2.metric("Temporary Bloat", f"+{m['total_bloat_kg']:.2f} kg", f"+{m['bloat_waist_cm']:.1f} cm waist | Scale {m['total_weight_kg']:.1f} kg")
            mc3.metric("True Body Fat %", f"{m['body_fat_pct']:.1f}%", f"{m['delta_bf_pct']:+.1f}% (Start {m['base_bf_pct']:.1f}%)")
            mc4.metric("Resting vs Live Waist", f"{m['resting_waist_cm']:.0f} → {m['waist_cm']:.0f} cm", f"{m['bust_cm']:.0f}B / {m['hips_cm']:.0f}H / {m['thigh_cm']:.0f}T cm")
            mc5.metric(
                "Limit & Push Ceiling",
                f"{m['stomach_capacity_kg']:.2f} / {m['max_push_capacity_kg']:.2f} kg",
                f"{m['max_push_pct']}% push · {m['stretch_trained_pct']}% trained",
            )
            mc6.metric(
                "Appetite & Resistance",
                f"{m['appetite_readiness_pct']}% Ready",
                f"Heavy-Wt Resistance: {m['heavy_resistance_pct']}%",
            )

            dc1, dc2, dc3 = st.columns(3)
            posture_list = CHARACTER_POSTURES[cid]
            p_opts = ["auto"] + [p["id"] for p in posture_list]
            cur_p = p_overrides.get(cid, "auto")
            with dc1:
                sel_p = st.selectbox(
                    f"{spec['name'].split()[0]}'s Posture (6)",
                    options=p_opts,
                    index=p_opts.index(cur_p) if cur_p in p_opts else 0,
                    format_func=lambda k, pl={p["id"]: p["label"] for p in posture_list}, sp=spot: (
                        f"🔄 Auto ({sp['posture']['label']})" if k == "auto" else f"🧍 {pl.get(k, k)}"
                    ),
                    key=f"dos_posture_{cid}",
                )
            is_priv_dos = bool(
                (active_ev and active_ev.get("kind") in ("heroine_takeover", "heroine_private_invite") and active_ev.get("heroine_id") == cid)
                or (LOCATIONS.get(game["location_id"], {}).get("is_private_takeover") and cid in LOCATIONS.get(game["location_id"], {}).get("frequent_girls", []))
            )
            dos_avail_w = [
                wk for wk in spec["wardrobe"].keys()
                if not (cid in HEROINE_REVEALING_UNLOCK_DAYS and wk.startswith(f"{cid}_private_") and not (m.get("revealing_private_unlocked") and is_priv_dos))
            ]
            w_keys = ["auto"] + dos_avail_w
            cur_w = w_overrides.get(cid, "auto")
            bm_d = cstate.get("broken_outfits_today", {})
            rm_d = cstate.get("replaced_outfits", {})
            with dc2:
                sel_w = st.selectbox(
                    f"{spec['name'].split()[0]}'s Outfit ({len(dos_avail_w)} Available / {n_out} Total)",
                    options=w_keys,
                    index=w_keys.index(cur_w) if cur_w in w_keys else 0,
                    format_func=lambda k, sp=spot, bm=bm_d, rm=rm_d: (
                        f"🔄 Auto ([{sp.get('outfit_category', {}).get('short', 'Outfit')}] {sp['outfit_label']})"
                        if k == "auto"
                        else (
                            f"💥 [BROKEN TODAY] [{get_outfit_category_info(k)['short']}] {WARDROBE_LABELS.get(k, k)}"
                            if k in bm
                            else (
                                f"🧵 [Replaced ×{rm[k]['times_replaced']}] [{get_outfit_category_info(k)['short']}] {WARDROBE_LABELS.get(k, k)}"
                                if k in rm
                                else f"[{get_outfit_category_info(k)['short']}] {WARDROBE_LABELS.get(k, k)}"
                            )
                        )
                    ),
                    key=f"dos_wardrobe_{cid}",
                )
            u_keys = ["auto"] + list(spec.get("underwear_wardrobe", {}).keys())
            cur_u = u_overrides.get(cid, "auto")
            with dc3:
                sel_u = st.selectbox(
                    f"{spec['name'].split()[0]}'s Underwear ({n_und} Sets)",
                    options=u_keys,
                    index=u_keys.index(cur_u) if cur_u in u_keys else 0,
                    format_func=lambda k, sp=spot: (
                        f"🔄 Auto ({sp['underwear_label']})" if k == "auto" else UNDERWEAR_LABELS.get(k, k)
                    ),
                    key=f"dos_underwear_{cid}",
                )
            if sel_p != cur_p or sel_w != cur_w or sel_u != cur_u:
                p_overrides[cid] = sel_p
                w_overrides[cid] = sel_w
                u_overrides[cid] = sel_u
                refresh_scene_spotlights(game)
                trigger_autosave(game, reason=f"Updated {spec['name'].split()[0]} dossier posture/outfit/underwear")
                st.rerun()

            _render_malfunction_box(malf)
            if spot.get("delphine_habit"):
                st.markdown(
                    f'<div class="habit-box">{_md_bold_to_html(spot["delphine_habit"]["spotlight_prose"])}</div>',
                    unsafe_allow_html=True,
                )
            if spot.get("possessive_quirk"):
                st.markdown(
                    f'<div class="habit-box">{_md_bold_to_html(spot["possessive_quirk"]["spotlight_prose"])}</div>',
                    unsafe_allow_html=True,
                )
            if m.get("revealing_private_unlock_days", 0) > 0:
                st.caption(
                    f"🔒 **1-on-1 Private Days with Leo:** **{m['private_days_with_leo']}** · "
                    + (
                        f"🔓 **20 Fairly Revealing Private Outfits UNLOCKED** (threshold: {m['revealing_private_unlock_days']} private days)"
                        if m.get("revealing_private_unlocked")
                        else f"🔒 **20 Fairly Revealing Private Outfits Locked** ({m['private_days_with_leo']}/{m['revealing_private_unlock_days']} private days needed)"
                    )
                )
            st.markdown(
                f"**Active Posture:** `{spot['posture']['label']}` · **Outfit (`{spot['outfit_label']}` — {malf['replacement_badge']}):** *{spot['outfit']}*\n\n"
                f"**Active Underwear (`{spot['underwear_label']}` — {spot['underwear_fit']['status_badge']}):** *{spot['underwear']}* · "
                f"**Build-Specific Rolls & Folds:** `{folds['summary_badge']}`"
            )
            st.markdown(spot["full_description"])
            if spot.get("visual_prompt"):
                f_bundle_d = spot.get("flux_prompt_bundle", {})
                _render_qwen3_pro_copy_expander(
                    first_nm=spec["name"].split()[0],
                    band_lbl=f_bundle_d.get("flux_band_label", m["stage_label"]),
                    fit_mode_lbl=f_bundle_d.get("flux_fit_mode_badge", malf["tier_badge"]),
                    budget_lbl=f_bundle_d.get("flux_budget_badge", "Qwen Image 3 Pro"),
                    posture_lbl=spot["posture"]["label"],
                    outfit_lbl=spot["outfit_label"],
                    rep_lbl=malf["replacement_badge"],
                    folds_lbl=folds.get("summary_badge", "Smooth"),
                    unified_txt=f_bundle_d.get("flux_unified_prompt", spot["visual_prompt"]),
                    neg_txt=f_bundle_d.get("flux_negative_prompt", VENICE_FLUX3_DEFAULT_NEGATIVE_PROMPT),
                    progress_lbl=f_bundle_d.get("flux_progress_summary", ""),
                    expanded=False,
                )
            st.markdown(
                f'<div class="denial-box">🗣️ <b>Current Denial Excuse:</b> {spot["denial_quote"]}</div>',
                unsafe_allow_html=True,
            )

            ep_mem = ensure_heroine_episodic_memory(cid, cstate)
            if ep_mem.get("ever_met_onscreen"):
                last_loc_lbl = LOCATIONS.get(ep_mem.get("last_seen_location_id", ""), {}).get("name", "Campus")
                st.caption(
                    f"🕒 **Episodic Continuity:** Last seen with Leo on **W{ep_mem['last_seen_week']}D{ep_mem['last_seen_day']} "
                    f"({ep_mem.get('last_seen_date_str', '')})** at *{last_loc_lbl}* weighing **{ep_mem['last_seen_weight_kg']:.1f} kg** "
                    f"(Δ since then: **{m['true_weight_kg'] - ep_mem['last_seen_weight_kg']:+.2f} kg**)."
                )
            with st.expander(f"👚 View All {n_out} Outfits, {n_und} Underwear Sets, Episodic Memories & Destroyed Wardrobe"):
                if ep_mem.get("recent_moments"):
                    st.markdown("**🕒 Recent Personal Episodic Memories with Leo:**")
                    for rm_line in ep_mem["recent_moments"]:
                        st.markdown(f"- {rm_line}")
                    st.write("")
                for cat_grp in group_wardrobe_by_category(spec["wardrobe"]):
                    st.markdown(f"**{cat_grp['label']} ({len(cat_grp['items'])} Looks):**")
                    for wk, wdesc in cat_grp["items"]:
                        status_tag = (
                            " — 💥 **BROKEN FOR TODAY (Queued for Overnight Replacement)**"
                            if wk in bm_d
                            else (
                                f" — 🧵 **Permanently Replaced ×{rm_d[wk]['times_replaced']}** (Allowance +{rm_d[wk]['allowance_kg']:.1f} kg)"
                                if wk in rm_d
                                else " — 🏷️ *Original Tailoring*"
                            )
                        )
                        st.markdown(f"- **{WARDROBE_LABELS.get(wk, wk)}:** {wdesc}{status_tag}")
                    st.write("")
                st.markdown(f"\n**Underwear Drawer ({n_und} Distinct Sets):**")
                for uk, udesc in spec.get("underwear_wardrobe", {}).items():
                    st.markdown(f"- **{UNDERWEAR_LABELS.get(uk, uk)}:** {udesc}")
                if cstate.get("destroyed_wardrobe_history"):
                    st.markdown("\n**💥 Permanently Retired & Replaced Outfits Chronicle:**")
                    for h in cstate["destroyed_wardrobe_history"][-8:]:
                        st.markdown(
                            f"- **W{h['week']}D{h['day']}:** *{h['outfit_label']}* burst at **{h['weight_kg']:.1f} kg (+{h['gain_kg']:.1f} kg)** "
                            f"→ permanently retired for upsized replacement #{h['times_replaced']} ({h['reason']})"
                        )

# ===========================================================================
# TAB 3: CANADIAN HOLIDAYS, 7-DAY FORECAST & EVENT MENU / VENUES
# ===========================================================================
with tab_calendar:
    st.subheader("🍁 Canadian Academic Year Holidays, 7-Day Campus Forecast & Event Foods")
    st.caption(
        "Follows the Canadian academic calendar from Labour Day week (Sept 7) through October Thanksgiving, Boxing Day, Winterlude, Family Day, Cabane à Sucre, and Easter."
    )

    st.markdown("#### 🌤️ Rolling 7-Day Caldemere Canadian Weather Forecast (Updates Daily)")
    forecast_rows = []
    fw, fd = game["week"], game["day"]
    for step in range(7):
        dw = get_daily_canadian_weather(fw, fd, game["seed"])
        hol_cell = dw["active_holiday"]["short_badge"] if dw.get("active_holiday") else "—"
        forecast_rows.append(
            {
                "Day": "📍 TODAY" if step == 0 else f"+{step}d",
                "Canadian Date": f"{dw['date_pretty']} (W{fw}D{fd})",
                "Season": dw["season_label"],
                "Forecast": f"{dw['icon']} {dw['condition']}",
                "High / Low": f"{dw['high_c']}°C / {dw['low_c']}°C",
                "Feels Like": f"{dw['feels_like_c']}°C",
                "Snow / Rain": dw["precip_note"],
                "Craving / PAL": f"{int(round(dw['craving_mod']*100)):+d}% / {dw['pal_mod']:+.2f}",
                "Canadian Holiday": hol_cell,
            }
        )
        fd += 1
        if fd > 7:
            fd = 1
            fw = min(SEMESTER_WEEKS, fw + 1)
    st.dataframe(pd.DataFrame(forecast_rows), use_container_width=True, hide_index=True)

    st.markdown("#### 💌 Delphine's 12 Specific-Day Private VIP Invitations (Including 4 Holiday Dinner Dates!) (Fixed Calendar Dates · 1-on-1 Couture)")
    priv_rows = []
    for pev in DELPHINE_PRIVATE_INVITES:
        pw0, pd0 = pev["weeks_days"][0]
        priv_rows.append(
            {
                "Private Invitation": pev["name"],
                "Specific Calendar Day": f"{get_calendar_date(pw0, pd0).strftime('%a, %b %d')} (Week {pw0}, Day {pd0})",
                "Exclusive Venue": LOCATIONS.get(pev["location_id"], {}).get("name", pev["location_id"]),
                "Delphine's Couture": WARDROBE_LABELS.get(pev["outfit_pool"][0], pev["outfit_pool"][0]),
                "Delphine's 'Professional' Excuse": pev["invite_excuse"],
            }
        )
    st.dataframe(pd.DataFrame(priv_rows), use_container_width=True, hide_index=True)

    st.markdown(f"#### 🏛️ All 12 Specific-Day Public University Events (Fixed Calendar Dates · All {len(CHARACTERS)} Girls Eligible · Delphine 100% Guaranteed!)")
    pub_rows = []
    for uev in PUBLIC_UNIVERSITY_EVENTS:
        uw0, ud0 = uev["weeks_days"][0]
        pub_rows.append(
            {
                "Public University Event": uev["name"],
                "Specific Calendar Day": f"{get_calendar_date(uw0, ud0).strftime('%a, %b %d')} (Week {uw0}, Day {ud0})",
                "Venue (Delphine 100% + 2 Random)": LOCATIONS.get(uev["location_id"], {}).get("name", uev["location_id"]),
                "Dress Code Category": "✨ Special Occasion & Fancy" if uev["wardrobe_category"] == "special_occasion" else "🍁 Holiday & Seasonal",
                "Event Highlights": uev["summary"],
            }
        )
    st.dataframe(pd.DataFrame(pub_rows), use_container_width=True, hide_index=True)

    st.markdown(f"#### 🎉 All {len(CANADIAN_HOLIDAYS)} Canadian Statutory & Campus Holidays Across the {SEMESTER_WEEKS}-Week Year")
    menu_name_map = {m["id"]: m["name"] for m in CAFE_MENU}
    hol_rows = []
    for hol in CANADIAN_HOLIDAYS:
        w0, d0 = hol["weeks_days"][0]
        w1, d1 = hol["weeks_days"][-1]
        d_start = get_calendar_date(w0, d0).strftime("%b %d")
        d_end = get_calendar_date(w1, d1).strftime("%b %d")
        date_span = d_start if (w0, d0) == (w1, d1) else f"{d_start} – {d_end}"
        venue_name = LOCATIONS.get(hol["featured_location"], {}).get("name", hol["featured_location"])
        foods_str = ", ".join(menu_name_map.get(fid, fid).split("(")[0].strip() for fid in hol["featured_foods"])
        hol_rows.append(
            {
                "Holiday": hol["name"],
                "Dates": f"{date_span} (Week {w0})",
                "Feast Boost": f"{hol['feast_scale']:.2f}× Banquet" if hol["is_feast_holiday"] else "Campus Event",
                "Featured Event Place": venue_name,
                "Signature Event Foods": foods_str,
            }
        )
    st.dataframe(pd.DataFrame(hol_rows), use_container_width=True, hide_index=True)

    st.markdown("#### 🥧 Complete 15-Item Gilded Finch & Canadian Event Food Menu")
    food_rows = [
        {
            "Specialty / Event Food": m_item["name"],
            "Event Badge": m_item.get("event_badge", "Signature"),
            "Calories": f"{m_item['kcal']} kcal",
            "Bolus Mass": f"{m_item.get('serving_mass_kg', 0.25):.2f} kg",
            "Macros": f"{m_item['carbs_g']}g C / {m_item['fat_g']}g F / {m_item.get('protein_g', 8)}g P",
        }
        for m_item in CAFE_MENU
    ]
    st.dataframe(pd.DataFrame(food_rows), use_container_width=True, hide_index=True)

# ===========================================================================
# TAB 4: LEO'S ETHO-204 CUTE-ANIMAL COMPENDIUM
# ===========================================================================
with tab_animals:
    st.subheader(f"🐾 Leo's 'Animals Are Cute Studies' (ETHO-204) Binder — {len(CUTE_ANIMAL_FACTS)} Species")
    cat_filter = st.selectbox(
        "Filter by Ethology Seminar Theme:",
        options=[
            "all",
            "winter_fluff",
            "round_proportions",
            "snack_sharing",
            "post_meal_nap",
            "cozy_nesting",
            "cheek_pouches",
            "shy_sweetheart",
            "happy_waddle",
            "protective_fluff",
        ],
        format_func=lambda c: "🌟 All Seminar Themes" if c == "all" else c.replace("_", " ").title(),
    )
    filtered_animals = [
        a for a in CUTE_ANIMAL_FACTS if (cat_filter == "all" or a.get("category") == cat_filter)
    ]
    for idx, entry in enumerate(filtered_animals, start=1):
        with st.expander(f"#{idx}. {entry['animal']} — ☕ Foam Art: {entry.get('foam_art', '')}"):
            st.markdown(f"**Real Ethology Fun Fact:** {entry['fact']}")
            st.markdown("**Leo's Varied Oblivious Lines for This Species:**")
            for line in entry.get("oblivious_lines", [entry["oblivious_line"]]):
                st.markdown(f"- *{line}*")
            if st.button(f"📌 Open '{entry['animal']}' in Leo's Active Binder", key=f"pin_{entry['id']}"):
                flip_leo_flashcard(game, preferred_id=entry["id"])
                trigger_autosave(game, reason=f"Pinned {entry['animal']} flashcard")
                st.rerun()

# ===========================================================================
# TAB 5: BLOAT VS. ACTUAL GAIN, CONSUMPTION LIMITS & TRAJECTORY CHARTS
# ===========================================================================
with tab_mechanics:
    st.subheader("⚖️ Physiological Separation: Bloat vs. Gain, Consumption Limits & Canadian Weather Effects")
    st.markdown(
        """
        - **1. Dynamic Postures & Highlighted Wardrobe Malfunctions (Tiers 0–4):** Each heroine rotates across **6 distinct postures** (`bust`, `waist`, `hips`, `midriff`, and `zipper` stress zones) and **10 seasonal/holiday outfits**. Malfunctions explicitly separate **Bloat-Only Waistband Pinch/Pops** from **24/7 Permanent-Curve Button Gaps, Snagged Zippers & Split Seams**.
        - **2. Bounded Trainable Consumption Limit & Post-Feast Hangover:** Comfortable capacity (`0.74–1.05 kg`) trains up to a bounded cap (`0% → 100%`) and can be pushed past (`~148%–176%`) for a single feast—triggering a **Canadian-Thanksgiving-style next-morning appetite hangover** until heavy Stage-5 permanent weight (`up to 94%` resistance) almost completely eliminates it.
        - **3. Daily Canadian Weather & Holiday Coupling:** Sub-zero windchills and snowstorms naturally increase cozy hot-drink/pastry cravings while lowering outdoor walking $\\text{PAL}$, whereas crisp sunny spring/autumn days boost walking $\\text{PAL}$.
        """
    )

    chart_col1, chart_col2 = st.columns([0.45, 0.55])
    with chart_col1:
        unit_choice = st.radio("Weight Chart Unit:", ["Kilograms (kg)", "Pounds (lbs)"], horizontal=True)
    with chart_col2:
        metric_view = st.radio(
            "Trajectory View:",
            [
                "True Permanent Weight vs. Morning Scale Weight",
                "Both True Weight & Body Fat %",
                "Body Fat % Only",
            ],
            horizontal=True,
        )

    factor = 1.0 if "kg" in unit_choice else 2.20462
    unit_str = "kg" if factor == 1.0 else "lbs"

    history_rows = []
    for cid, cstate in game["characters"].items():
        cname = CHARACTERS[cid]["name"]
        twh = cstate.get("true_weight_history", cstate["weight_history"])
        swh = cstate["weight_history"]
        bfh = cstate.get("bf_history", [CHARACTERS[cid]["base_bf_pct"]] * len(twh))
        for day_idx, tw_kg in enumerate(twh):
            sw_kg = swh[min(day_idx, len(swh) - 1)]
            bf_val = bfh[min(day_idx, len(bfh) - 1)]
            history_rows.append(
                {
                    "Day": day_idx,
                    "Character": cname,
                    "TrueWeight": round(tw_kg * factor, 2),
                    "ScaleWeight": round(sw_kg * factor, 2),
                    "BodyFatPct": round(bf_val, 2),
                }
            )
    df_hist = pd.DataFrame(history_rows)

    if metric_view in ("True Permanent Weight vs. Morning Scale Weight", "Both True Weight & Body Fat %"):
        w_chart = (
            alt.Chart(df_hist)
            .mark_line(point=len(df_hist) <= 240, strokeWidth=2.4)
            .encode(
                x=alt.X("Day:Q", title="Elapsed Canadian Academic Days"),
                y=alt.Y("TrueWeight:Q", title=f"True Permanent Weight ({unit_str})", scale=alt.Scale(zero=False)),
                color=alt.Color("Character:N", title="Student"),
                tooltip=["Character", "Day", "TrueWeight", "ScaleWeight", "BodyFatPct"],
            )
            .properties(height=340, title=f"True Permanent Tissue Weight Trajectory ({unit_str})")
        )
        st.altair_chart(w_chart, use_container_width=True)

    if metric_view in ("Both True Weight & Body Fat %", "Body Fat % Only"):
        bf_chart = (
            alt.Chart(df_hist)
            .mark_line(point=len(df_hist) <= 240, strokeWidth=2.4)
            .encode(
                x=alt.X("Day:Q", title="Elapsed Canadian Academic Days"),
                y=alt.Y("BodyFatPct:Q", title="True Body Fat Percentage (%)", scale=alt.Scale(zero=False)),
                color=alt.Color("Character:N", title="Student"),
                tooltip=["Character", "Day", "BodyFatPct", "TrueWeight"],
            )
            .properties(height=340, title="True Body Fat Percentage (BF%) Trajectory")
        )
        st.altair_chart(bf_chart, use_container_width=True)

    rows = []
    for cid, spec in CHARACTERS.items():
        cstate = game["characters"][cid]
        spot = describe_female_character(
            cstate,
            game["location_id"],
            game["week"],
            day=game["day"],
            slot_idx=game["slot_idx"],
            seed=game["seed"],
        )
        m = spot["metrics"]
        rows.append(
            {
                "Student": spec["name"],
                "Active Outfit": spot["outfit_label"],
                "Active Posture": spot["posture"]["label"],
                "Malfunction Alert": spot["wardrobe_malfunction"]["tier_badge"],
                "Limit / Max Push (kg)": f"{m['stomach_capacity_kg']:.2f} / {m['max_push_capacity_kg']:.2f}",
                "True Tissue (kg)": f"{m['true_weight_kg']:.1f} ({m['true_gain_kg']:+.2f})",
                "Active Bloat (kg)": f"+{m['total_bloat_kg']:.2f}",
                "True BF%": f"{m['body_fat_pct']:.1f}% ({m['delta_bf_pct']:+.1f}%)",
                "Waist (Rest→Live)": f"{m['resting_waist_cm']:.1f} → {m['waist_cm']:.1f} cm",
            }
        )
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

# ===========================================================================
# TAB 6: STORY CHRONICLE
# ===========================================================================
with tab_log:
    st.subheader("📖 Campaign Beat Sheet ('Story So Far') & Turn-by-Turn Chronicle")

    beats = ensure_campaign_beat_sheet(game)
    with st.expander(f"📌 Permanent Campaign Beat Sheet ({len(beats)} Continuity Milestones Logged)", expanded=True):
        if beats:
            for b in beats:
                st.markdown(
                    f"- **W{b['week']}D{b['day']} ({b['date_str']})** · {b['icon']} **{b['title']}** — {b['detail']}"
                )
        else:
            st.caption("Milestones automatically populate here as secrets unlock, outfits burst, holiday banquets hit, and Delphine's hideaway habits escalate!")

    dig = game.get("last_night_hideaway_digest")
    if isinstance(dig, dict):
        rep_note = (
            f" · 💥 Permanently Replaced Overnight: **{', '.join(dig['replaced_overnight_labels'])}**"
            if dig.get("replaced_overnight_labels")
            else ""
        )
        st.info(
            f"🕯️ **Most Recent Velvet Mezzanine Hideaway Night (W{dig['week']}D{dig['day']}):** "
            f"Delphine ({dig['delphine_weight_kg']:.1f} kg, Stage {dig['delphine_stage']}) wore *{dig['outfit_label']}*, "
            f"habit=`{dig['habit_used']}`, ate **+{dig.get('kcal_eaten', 0):,} kcal** after close{rep_note} — "
            f"active for next-morning campus gossip callbacks!"
        )

    for entry in reversed(game["story_log"]):
        with st.container(border=True):
            st.markdown(f"### Turn {entry['turn']} — {entry['header']}")
            scene_body = entry.get("scene_text") or (
                f"{entry.get('intro', '')}\n\n{entry.get('hook', '')}".strip()
            )
            st.markdown(scene_body)
            if entry.get("outcome"):
                st.divider()
                st.markdown(entry["outcome"])
