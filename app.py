"""Caldemere Café Chronicles — Slice-of-Life Streamlit RPG (Trainable Consumption Limits, Post-Feast Hangover & Heavy-Weight Adaptation)."""

import random
import pandas as pd
import altair as alt
import streamlit as st

from rpg.data import (
    CHARACTERS,
    CAFE_MENU,
    LOCATIONS,
    SLOTS_PER_DAY,
    SEMESTER_WEEKS,
    AUTUMN_BET_DEADLINE_WEEK,
    THANKSGIVING_WEEK,
    SEMESTER_MILESTONES,
    CUTE_ANIMAL_FACTS,
)
from rpg.leo_persona import ensure_leo_speech_memory
from rpg.metabolism import (
    TIMESKIP_REGIMES,
    get_character_metrics,
    parse_timeskip_from_text,
)
from rpg.appearance import describe_female_character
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
    page_title="Caldemere Café Chronicles — Claude Sonnet 5.6 Slice-of-Life RPG",
    page_icon="🥐",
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
        margin-bottom: 0.9rem;
    }
    .bvg-pill {
        display: inline-block;
        background-color: #EAD8CE;
        color: #4A2C31;
        font-size: 0.80rem;
        font-weight: 600;
        padding: 0.2rem 0.55rem;
        border-radius: 0.35rem;
        margin-top: 0.3rem;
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

st.session_state.setdefault("saved_api_key", "")
st.session_state.setdefault("saved_model_override", "")
st.session_state.setdefault("autosave_enabled", True)
st.session_state.setdefault("autoload_autosave", True)
st.session_state.setdefault("last_autosave_info", "Ready")
st.session_state.setdefault("save_toast_msg", "")

# ---------------------------------------------------------------------------
# SIDEBAR: Claude Sonnet 5.6 Config, Leo Profile, Save & Auto-Save, Time-Skip
# ---------------------------------------------------------------------------
with st.sidebar:
    st.title("🥐 Caldemere Café RPG")
    st.caption("Slice-of-Life GM: **Claude Sonnet 5.6** (`claude-sonnet-5-6`)")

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
            "Adaptive Thinking Effort",
            options=VALID_EFFORT_LEVELS,
            value="low",
            help="Claude Sonnet 5.6 runs always-on adaptive thinking; 'low' gives fast responses and maximum visible prose headroom.",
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
    if llm_config["enabled"]:
        st.success(f"🟢 Live GM: `{llm_config['model_id']}` (`{llm_config['effort']}`)")
    else:
        st.warning("🟡 Offline Engine (add `ANTHROPIC_API_KEY` for live Sonnet 5.6)")

    game = ensure_game_state(llm_config=llm_config)
    game["player_name"] = "Leo"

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

    slot_name = SLOTS_PER_DAY[game["slot_idx"]]
    total_days_elapsed = (game["week"] - 1) * 7 + game["day"]
    term_tag = "Autumn Term" if game["week"] <= AUTUMN_BET_DEADLINE_WEEK else ("Winter Intermission" if game["week"] <= 18 else "Spring Term")
    st.subheader(f"🗓️ Week {game['week']} ({term_tag}) · Day {game['day']}")
    st.write(f"**Current Slot:** {slot_name} · *🦃 Thanksgiving: Week {THANKSGIVING_WEEK}*")
    st.write(f"**Location:** {LOCATIONS[game['location_id']]['name']}")
    st.progress(min(1.0, total_days_elapsed / (SEMESTER_WEEKS * 7)))

    if game["week"] in SEMESTER_MILESTONES:
        ms = SEMESTER_MILESTONES[game["week"]]
        st.info(f"**{ms['title']}**\n\n{ms['summary']}")

    st.divider()
    with st.expander("💾 Save Slots & Auto-Save Manager", expanded=True):
        st.session_state["autosave_enabled"] = st.toggle(
            "⚡ Automatic Save After Every Action & Skip",
            value=st.session_state["autosave_enabled"],
            help="Automatically saves progress to disk on every interaction, time-slot advance, rewrite, and time skip—and auto-resumes if you refresh the browser.",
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
                placeholder="e.g., Pre-Thanksgiving Week 10",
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

        if st.button("🔄 Start Fresh Academic Year", use_container_width=True):
            with st.spinner("Starting new academic year..."):
                st.session_state["rpg_state"] = create_new_game(
                    player_name="Leo",
                    seed=random.randint(1000, 99999),
                    llm_config=llm_config,
                )
            st.session_state["save_toast_msg"] = "Started new academic year!"
            st.rerun()

    st.divider()
    with st.expander("⏭️ Multi-Week / Monthly Time Skip & Thanksgiving", expanded=False):
        st.caption(
            "Simulates every elapsed day: stomach bloat clears overnight while true calorie surpluses convert into permanent fat/lean tissue & Body Fat %."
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
        crosses_week_11 = (total_days_elapsed <= THANKSGIVING_WEEK * 7) and (end_total_day >= (THANKSGIVING_WEEK - 1) * 7 + 4)
        include_tg = st.checkbox(
            "🦃 Include 4-Day Thanksgiving Harvest Feast",
            value=crosses_week_11,
            help="Automatically checked when skipping across Week 11, or check manually to include a 4-day holiday banquet & pie weekend!",
        )
        tg_scale = st.slider(
            "Thanksgiving Feast Richness Multiplier",
            min_value=0.75,
            max_value=1.50,
            value=1.00,
            step=0.05,
        )
        focus_girls_sel = st.multiselect(
            "Girls Spending Extra Study/Shift Time with Leo (optional)",
            options=list(CHARACTERS.keys()),
            default=["delphine", "nessa"],
            format_func=lambda cid: f"{CHARACTERS[cid]['emoji']} {CHARACTERS[cid]['name']}",
        )

        if st.button(f"⏭️ Simulate +{skip_days} Days Now", type="primary", use_container_width=True):
            with st.spinner(f"Simulating {skip_days} days of permanent tissue gain vs. transient bloat..."):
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
        + ("Unlocked! (Delphine paints & plays strategy armies)" if (sec["lantern_dice"] or spoiler_peek) else "❓ Unknown to Leo")
    )

# ---------------------------------------------------------------------------
# MAIN TABS
# ---------------------------------------------------------------------------
tab_play, tab_dossiers, tab_animals, tab_mechanics, tab_log = st.tabs(
    [
        "☕ Play Slice-of-Life RPG",
        "👩‍🎓 All 8 Female Student Dossiers",
        f"🐾 Leo's ETHO-204 Cute-Animal Binder ({len(CUTE_ANIMAL_FACTS)} Species)",
        "⚖️ Bloat vs. Actual Gain & Body Fat %",
        "📖 Story Chronicle",
    ]
)

# ===========================================================================
# TAB 1: PLAY SLICE-OF-LIFE RPG
# ===========================================================================
with tab_play:
    scene = game["current_scene"]
    present_ids = scene["present_ids"]

    if game.get("last_llm_error"):
        st.error(f"Claude Sonnet 5.6 API Note (used built-in slice-of-life fallback): {game['last_llm_error']}")

    if game.get("last_timeskip_report"):
        rep = game["last_timeskip_report"]
        tg_note = (
            f" · 🦃 Included **{rep['thanksgiving_days_included']} Thanksgiving Feast Days**"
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
                        "Thanksgiving Kcal": f"{r['thanksgiving_kcal']:,}" if r["thanksgiving_kcal"] > 0 else "0",
                        "Empty-Stomach Wardrobe Fit": r["fit_status"],
                    }
                )
            st.dataframe(pd.DataFrame(rep_rows), use_container_width=True, hide_index=True)

    if game["daily_metabolism_notes"]:
        for note in game["daily_metabolism_notes"]:
            st.warning(f"👗 **Wardrobe Denial Update:** {note}")

    col_story, col_spotlights = st.columns([1.18, 1.0], gap="large")

    with col_story:
        hdr_col, regen_col = st.columns([0.68, 0.32])
        with hdr_col:
            st.subheader(f"📜 Week {game['week']}, Day {game['day']} — {SLOTS_PER_DAY[game['slot_idx']]}")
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
                        )
                        if claude_text:
                            scene["full_narrative"] = claude_text
                            scene["generated_by"] = llm_config["model_id"]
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
            st.markdown("#### 🧁 Café Counter & Oblivious Slice-of-Life Actions")

            menu_options = {
                m["id"]: f"{m['name']} ({m['kcal']} kcal · ~{m.get('serving_mass_kg', 0.25):.2f} kg | {m['carbs_g']}g C / {m['fat_g']}g F)"
                for m in CAFE_MENU
            }
            m_col, q_col = st.columns([0.76, 0.24])
            with m_col:
                selected_menu_id = st.selectbox(
                    "Select Gilded Finch Specialty on Hand (trains comfortable limit up to a cap; pushing past triggers next-morning satiety hangover unless blunted by heavy weight):",
                    options=list(menu_options.keys()),
                    format_func=lambda k: menu_options[k],
                )
            with q_col:
                serve_quantity = st.number_input(
                    "Servings (organic ±)",
                    min_value=1,
                    max_value=25,
                    value=1,
                    step=1,
                    help="Set a multi-item batch (e.g. 5–12 tarts) — physically caps at her single-meal push ceiling if she taps out!",
                )
            extra_portion = st.checkbox(
                "🐾 Add Leo's Airheaded 'Winter Mammal Insulation' Bonus (+Extra Whipped Breve Cream & Test-Batch Swirls)",
                value=True,
            )

            c1, c2 = st.columns(2)
            action_triggered = None
            custom_text = ""
            serve_btn_label = (
                f"🥐 Serve {serve_quantity}× Specialty & Foam Art"
                if serve_quantity > 1
                else "🥐 Serve Specialty & Custom Foam Animal"
            )

            with c1:
                if st.button(serve_btn_label, use_container_width=True, type="primary"):
                    action_triggered = "serve_rich_treat"
                if st.button("🍽️ Fill to Comfortable Limit", use_container_width=True):
                    action_triggered = "serve_to_capacity"
                if st.button("🦃 Push Past Limit (Thanksgiving-Style Feast!)", use_container_width=True):
                    action_triggered = "serve_over_capacity"
                if st.button("🍵 Brew Herbal Tea & Walk (Settle Bloat & Hangover)", use_container_width=True):
                    action_triggered = "light_tea_and_walk"

            with c2:
                if st.button(f"🦦 Share '{animal['animal'].split('(')[0].strip()}' Fun Fact", use_container_width=True):
                    action_triggered = "oblivious_animal_comment"
                if st.button("🐾 Make Girl-Specific Cute-Animal Parallel", use_container_width=True):
                    action_triggered = "heroine_animal_parallel"
                if st.button("✨ Quiet, Sincere Penguin-Pebble Smile", use_container_width=True):
                    action_triggered = "sincere_moment"

            with st.form("custom_action_form", clear_on_submit=True):
                typed_action = st.text_input(
                    "Or write custom RP (supports quantities like '5 strawberry tarts', 'push past her limit', animal facts, or 'Skip 2 weeks'):",
                    placeholder="e.g., Slide over five strawberry tarts, 'push past their consumption limit', or 'A couple weeks pass...'",
                )
                submitted = st.form_submit_button("Act / Speak / Time-Skip")
                if submitted and typed_action.strip():
                    parsed_skip = parse_timeskip_from_text(typed_action)
                    if parsed_skip is not None:
                        with st.spinner(
                            f"Detected +{parsed_skip['days']}-day time skip! Simulating daily permanent gain vs. bloat..."
                        ):
                            execute_multiweek_timeskip(
                                game=game,
                                days_to_skip=parsed_skip["days"],
                                regime_key="generous_barista" if extra_portion else "normal_shifts",
                                next_location_id=game["location_id"],
                                focus_girls=present_ids,
                                include_thanksgiving_feast=parsed_skip["include_thanksgiving"],
                                thanksgiving_kcal_scale=1.0,
                                llm_config=llm_config,
                            )
                        st.rerun()
                    else:
                        action_triggered = "custom"
                        custom_text = typed_action.strip()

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
                )
                for fid in fed_ids:
                    if fid not in game["fed_at_cafe_today"]:
                        game["fed_at_cafe_today"].append(fid)

                outcome_text = procedural_outcome
                outcome_model = "Built-in Slice-of-Life Engine"

                if llm_config["enabled"]:
                    prior_hist = _recent_story_snippets(game["story_log"][:-1])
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
                        )
                        if claude_outcome:
                            outcome_text = claude_outcome
                            outcome_model = llm_config["model_id"]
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
                            )
                            if claude_outcome:
                                game["last_outcome_text"] = claude_outcome
                                game["last_outcome_generated_by"] = llm_config["model_id"]
                                if game["story_log"]:
                                    game["story_log"][-1]["outcome"] = claude_outcome
                                game["last_llm_error"] = None
                                trigger_autosave(game, reason="Outcome rewritten with Sonnet 5.6")
                            else:
                                game["last_llm_error"] = err
                        st.rerun()

            st.markdown(game["last_outcome_text"])

            st.divider()
            st.markdown("#### 🚶 Advance to Next Time Slot")
            next_slot_idx = (game["slot_idx"] + 1) % len(SLOTS_PER_DAY)
            next_slot_label = SLOTS_PER_DAY[next_slot_idx]

            default_loc = "gilded_finch" if next_slot_idx == 1 else "founders_quad"
            if game["week"] in (7, 11, 14, 32) and next_slot_idx == 2:
                default_loc = "valecourt_house"

            loc_keys = list(LOCATIONS.keys())
            next_loc = st.selectbox(
                f"Where will Leo be for **{next_slot_label}**?",
                options=loc_keys,
                index=loc_keys.index(default_loc),
                format_func=lambda lid: f"{LOCATIONS[lid]['name']}"
                + (" ☕ [Leo's Shift — High Pastry Traffic]" if LOCATIONS[lid]["is_cafe"] else ""),
            )

            girl_opts = ["auto"] + list(CHARACTERS.keys())
            pref_girl = st.selectbox(
                "Focus encounter on a particular girl (optional):",
                options=girl_opts,
                format_func=lambda gid: "🎲 Natural Campus Schedule (1–3 Girls)"
                if gid == "auto"
                else f"{CHARACTERS[gid]['emoji']} {CHARACTERS[gid]['name']}",
            )

            if st.button(f"➡️ Continue to {next_slot_label}", type="primary", use_container_width=True):
                with st.spinner(
                    f"Digesting stomach bloat, rotating Leo's flashcards & writing next scene with {llm_config['model_id']}..."
                    if llm_config["enabled"]
                    else "Advancing to next time slot & auto-saving..."
                ):
                    advance_to_next_slot(
                        game,
                        next_location_id=next_loc,
                        preferred_girl=pref_girl,
                        llm_config=llm_config,
                    )
                st.rerun()

    with col_spotlights:
        st.subheader("👗 Live Appearance: Permanent Gain vs. Active Bloat")
        st.caption(
            "Tracks permanent adipose/lean weight & Body Fat %, temporary bloat, trainable consumption limits, and post-feast satiety hangover."
        )

        for spot in scene["spotlights"]:
            m = spot["metrics"]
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
                f"<b>Consumption Limit:</b> {m['stomach_bloat_kg']:.2f} / {m['stomach_capacity_kg']:.2f} kg "
                f"(<b>{m['stomach_fill_pct']:.0f}%</b> · Push ceiling <b>{m['max_push_capacity_kg']:.2f} kg</b> [{m['max_push_pct']}%] · "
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
            st.markdown(
                f"""
                <div class="spotlight-card">
                    <div style="font-size:1.08rem; font-weight:700;">
                        {spot['emoji']} {spot['name']} — <span style="color:#9E3F52;">{m['stage_label']}</span>
                    </div>
                    <div class="bvg-pill">{m['bloat_vs_gain_badge']}</div>
                    <div style="font-size:0.84rem; color:#5B4749; margin: 0.45rem 0 0.5rem 0; line-height:1.45;">
                        <b>True Permanent Weight:</b> {m['true_weight_kg']:.1f} kg ({m['true_weight_lbs']:.1f} lbs | {true_sign}{m['true_gain_kg']:.2f} kg real tissue) ·
                        <b>Body Fat:</b> {m['body_fat_pct']:.1f}% ({bf_sign}{m['delta_bf_pct']:.1f}%)<br/>
                        <b>Temporary Bloat:</b> +{m['total_bloat_kg']:.2f} kg ({m['stomach_bloat_kg']:.2f} kg stomach + {m['glycogen_water_kg']:.2f} kg water · <i>{m['bloat_label']}</i>) ·
                        <b>Scale Total:</b> {m['total_weight_kg']:.1f} kg<br/>
                        <b>Intraday Digestion:</b> {m['hourly_stomach_rate_pct']:.1f}%/hr ({m['digestion_delta_pct']:+.1f}%/hr from {m['base_hourly_stomach_rate_pct']:.1f}% · ~{m['slot_digestion_pct']:.0f}%/slot, t½ {m['gastric_half_life_hrs']:.1f}h)<br/>
                        {stomach_fill_line}{pending_conv_line}{appetite_line}{digestion_line}<br/>
                        <b>Measurements:</b> {m['bust_cm']:.0f}B – {waist_disp} – {m['hips_cm']:.0f}H cm<br/>
                        <b>Resting Outfit Fit:</b> {m['resting_fit_status']} · <b>Live Waistband Fit:</b> {m['fit_status']}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.markdown(spot["full_description"])
            st.markdown(
                f'<div class="denial-box">🗣️ <b>Unaware / In Denial:</b> {spot["denial_quote"]}</div>',
                unsafe_allow_html=True,
            )
            st.write("")

# ===========================================================================
# TAB 2: ALL 8 FEMALE STUDENT DOSSIERS
# ===========================================================================
with tab_dossiers:
    st.subheader("👩‍🎓 Caldemere Female Cast — Permanent Tissue Gain, Consumption Limits & Appetite")
    st.caption(
        "Check any student's empty-stomach permanent curves, bounded trainable consumption limit, single-meal push ceiling, and post-feast satiety hangover."
    )

    for cid, spec in CHARACTERS.items():
        cstate = game["characters"][cid]
        spot = describe_female_character(cstate, game["location_id"], game["week"])
        m = spot["metrics"]

        with st.expander(
            f"{spec['emoji']} {spec['name']} — True: {m['true_weight_kg']:.1f} kg ({m['true_gain_kg']:+.2f} kg) · "
            f"Limit: {m['stomach_capacity_kg']:.2f} kg (Push {m['max_push_capacity_kg']:.2f} kg) · {m['appetite_status_label']}",
            expanded=(cid in ("delphine", "nessa", "elowen")),
        ):
            mc1, mc2, mc3, mc4, mc5, mc6 = st.columns(6)
            mc1.metric("True Permanent Weight", f"{m['true_weight_kg']:.1f} kg", f"{m['true_gain_kg']:+.2f} kg real tissue")
            mc2.metric("Temporary Bloat", f"+{m['total_bloat_kg']:.2f} kg", f"+{m['bloat_waist_cm']:.1f} cm waist | Scale {m['total_weight_kg']:.1f} kg")
            mc3.metric("True Body Fat %", f"{m['body_fat_pct']:.1f}%", f"{m['delta_bf_pct']:+.1f}% (Start {m['base_bf_pct']:.1f}%)")
            mc4.metric("Resting vs Live Waist", f"{m['resting_waist_cm']:.0f} → {m['waist_cm']:.0f} cm", f"{m['bust_cm']:.0f}B / {m['hips_cm']:.0f}H cm")
            mc5.metric(
                "Limit & Push Ceiling",
                f"{m['stomach_capacity_kg']:.2f} / {m['max_push_capacity_kg']:.2f} kg",
                f"Stretch {m['stretch_trained_pct']}% trained (+{m['gastric_stretch_kg']:.2f}/{m['trainable_stretch_cap_kg']:.2f} kg)",
            )
            mc6.metric(
                "Appetite & Resistance",
                f"{m['appetite_readiness_pct']}% Ready",
                f"Heavy-Wt Resistance: {m['heavy_resistance_pct']}%",
            )

            conv_summary = (
                f" · **Digesting → Real Curves:** `~{m['current_meal_kcal']:,} kcal → ~+{m['pending_tissue_kg']:.2f} kg`"
                if m.get("pending_tissue_kg", 0.0) >= 0.03
                else ""
            )
            st.markdown(
                f"**Status:** `{m['bloat_vs_gain_badge']}` · **Appetite:** `{m['appetite_status_label']}` · "
                f"**Digestion:** *{m['digestion_label']}* (`{m['hourly_stomach_rate_pct']:.1f}%/hr`, t½ `{m['gastric_half_life_hrs']:.1f}h`){conv_summary} · "
                f"**Fit:** `{m['resting_fit_status']}` (empty) → `{m['fit_status']}` (live) · **Lore:** {spec['bio']}"
            )
            st.markdown(spot["full_description"])
            st.markdown(
                f'<div class="denial-box">🗣️ <b>Current Denial Excuse:</b> {spot["denial_quote"]}</div>',
                unsafe_allow_html=True,
            )

# ===========================================================================
# TAB 3: LEO'S ETHO-204 CUTE-ANIMAL COMPENDIUM & SPEECH REPERTOIRE
# ===========================================================================
with tab_animals:
    st.subheader(f"🐾 Leo's 'Animals Are Cute Studies' (ETHO-204) Binder — {len(CUTE_ANIMAL_FACTS)} Species")
    st.caption(
        "Browse Leo's full non-repeating flashcard deck, custom Gilded Finch foam-art designs, and multiple oblivious dialogue lines per species."
    )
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
# TAB 4: BLOAT VS. ACTUAL GAIN, CONSUMPTION LIMITS & THANKSGIVING MECHANICS
# ===========================================================================
with tab_mechanics:
    st.subheader("⚖️ Physiological Separation: Bloat vs. Gain, Trainable Consumption Limits & Post-Feast Hangover")
    st.markdown(
        """
        The engine models **temporary bloat**, **bounded trainable consumption limits**, **Thanksgiving-style next-morning satiety hangover**, **heavy-weight satiety resistance**, and **actual permanent weight gain**:
        - **1. Bounded Trainable Consumption Limit & Pushable Meal Ceiling:** Each student starts with a personal comfortable meal limit (`0.74–1.05 kg`) that **trains up to a bounded anatomical stretch cap** (`0% → 100% trained`) as she eats full or over-limit meals. In any single indulgent meal, she **can push past** her comfortable limit up to her physical push ceiling (`~148%–176%`), tapping out and leaving any excess food behind once she hits that wall.
        - **2. Post-Feast Satiety Hangover (*"Thanksgiving Next-Morning Effect"*):** Pushing past her comfortable limit triggers a **Post-Feast Satiety Hangover** that carries into the next slot and **next morning** (even after her physical stomach empties overnight!)—leaving her either unhungry (barely taking a polite nibble) or eating significantly less until her appetite recovers.
        - **3. Heavy-Weight Satiety Resistance:** As permanent real tissue weight climbs into **fairly heavy Stage-5 weights** (`+28 to +45+ kg` real tissue / `~90–115+ kg`), leptin/satiety resistance ramps up to **`~85%–94%`**, **almost completely eliminating** the post-feast next-morning appetite hangover!
        - **4. How Bloats Fade & Convert:** ~85–90% of physical food/water bloat fades across daytime slots and overnight while net surplus calories above $\\text{TDEE}$ convert via Forbes/Hall partitioning ($9,400\\text{ kcal/kg}$ Adipose Fat, $1,800\\text{ kcal/kg}$ Lean Mass) into **permanent 24/7 curves**.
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
                x=alt.X("Day:Q", title="Elapsed Academic Days"),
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
                x=alt.X("Day:Q", title="Elapsed Academic Days"),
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
        m = get_character_metrics(cstate)
        rows.append(
            {
                "Student": spec["name"],
                "Limit / Max Push (kg)": f"{m['stomach_capacity_kg']:.2f} / {m['max_push_capacity_kg']:.2f}",
                "Trained Stretch": f"{m['stretch_trained_pct']}% (+{m['gastric_stretch_kg']:.2f}/{m['trainable_stretch_cap_kg']:.2f} kg)",
                "Appetite Ready": f"{m['appetite_readiness_pct']}%",
                "Heavy-Wt Hangover Res.": f"{m['heavy_resistance_pct']}%",
                "True Tissue (kg)": f"{m['true_weight_kg']:.1f} ({m['true_gain_kg']:+.2f})",
                "Active Bloat (kg)": f"+{m['total_bloat_kg']:.2f}",
                "True BF%": f"{m['body_fat_pct']:.1f}% ({m['delta_bf_pct']:+.1f}%)",
                "Waist (Rest→Live)": f"{m['resting_waist_cm']:.1f} → {m['waist_cm']:.1f} cm",
                "Empty→Live Fit": f"{m['resting_fit_status']} → {m['fit_status']}",
            }
        )
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

# ===========================================================================
# TAB 5: STORY CHRONICLE
# ===========================================================================
with tab_log:
    st.subheader("📖 Academic Year Story Chronicle")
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
