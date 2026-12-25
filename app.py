"""Caldemere Café Chronicles — Slice-of-Life Streamlit RPG (Time Skips, Body Fat %, Metabolism & Thanksgiving)."""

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
)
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
    ensure_game_state,
    create_new_game,
    advance_to_next_slot,
    execute_multiweek_timeskip,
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
    </style>
    """,
    unsafe_allow_html=True,
)

st.session_state.setdefault("saved_api_key", "")
st.session_state.setdefault("saved_model_override", "")

# ---------------------------------------------------------------------------
# SIDEBAR: Claude Sonnet 5.6 Config, Leo Profile, Time-Skip Simulator, Save/Load
# ---------------------------------------------------------------------------
with st.sidebar:
    st.title("🥐 Caldemere Café RPG")
    st.caption("Slice-of-Life GM: **Claude Sonnet 5.6** (`claude-sonnet-5-6`)")

    with st.expander("🤖 Claude Sonnet 5.6 Engine Settings", expanded=True):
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
            st.success(f"🟢 Live GM Active: `{llm_config['model_id']}` (effort: `{llm_config['effort']}`)")
        else:
            st.warning("🟡 No API key entered yet — running built-in slice-of-life engine until key is added.")

    game = ensure_game_state(llm_config=llm_config)
    game["player_name"] = "Leo"

    st.markdown(
        """
        <div class="protag-badge">
        <b>Leo</b> · Quietly Handsome & Unassuming<br/>
        🐾 <b>Major:</b> Animals Are Cute Studies (<i>ETHO-204</i>)<br/>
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
    with st.expander("⏭️ Multi-Week / Monthly Time Skip & Thanksgiving", expanded=True):
        st.caption(
            "Simulates every elapsed day using each girl's personal metabolism, consumption rate, "
            "Forbes Body Fat % partitioning, and 4-day Thanksgiving Feast calories."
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

        # Check whether the date range naturally crosses Week 11 Thanksgiving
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
            help="Scales each girl's personal Thanksgiving banquet & pie calories (base: 3,650–5,250 kcal/day depending on her consumption rate).",
        )
        focus_girls_sel = st.multiselect(
            "Girls Spending Extra Study/Shift Time with Leo (optional)",
            options=list(CHARACTERS.keys()),
            default=["delphine", "nessa"],
            format_func=lambda cid: f"{CHARACTERS[cid]['emoji']} {CHARACTERS[cid]['name']}",
        )

        if st.button(f"⏭️ Simulate +{skip_days} Days Now", type="primary", use_container_width=True):
            with st.spinner(f"Simulating {skip_days} days of individual metabolism, Body Fat % & café habits..."):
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

    st.divider()
    with st.expander("💾 Save / Load / New Game"):
        st.download_button(
            "⬇️ Download Save (.json)",
            data=export_save_json(game),
            file_name=f"caldemere_cafe_week{game['week']}_day{game['day']}.save.json",
            mime="application/json",
            use_container_width=True,
        )
        uploaded = st.file_uploader("Upload Save (.json)", type=["json"])
        if uploaded is not None:
            if st.button("Load Uploaded Save", use_container_width=True):
                raw = uploaded.read().decode("utf-8")
                st.session_state["rpg_state"] = import_save_json(raw)
                st.rerun()

        if st.button("🔄 Start Fresh Academic Year", use_container_width=True):
            with st.spinner("Starting new academic year..."):
                st.session_state["rpg_state"] = create_new_game(
                    player_name="Leo",
                    seed=random.randint(1000, 99999),
                    llm_config=llm_config,
                )
            st.rerun()

# ---------------------------------------------------------------------------
# MAIN TABS
# ---------------------------------------------------------------------------
tab_play, tab_dossiers, tab_mechanics, tab_log = st.tabs(
    [
        "☕ Play Slice-of-Life RPG",
        "👩‍🎓 All 8 Female Student Dossiers",
        "⚖️ Body Fat %, Metabolism & Thanksgiving Math",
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
            f"📊 +{rep['days_skipped']}-Day Time-Skip Physiological & Body Fat % Report{tg_note}",
            expanded=True,
        ):
            rep_rows = []
            for r in rep["per_girl"]:
                rep_rows.append(
                    {
                        "Student": f"{r['emoji']} {r['name']}",
                        "Before → After (kg)": f"{r['start_kg']:.1f} → {r['end_kg']:.1f} kg",
                        "Δ Weight": f"{r['delta_kg']:+.2f} kg ({r['delta_lbs']:+.1f} lbs)",
                        "Body Fat %": f"{r['start_bf_pct']:.1f}% → {r['end_bf_pct']:.1f}% ({r['delta_bf_pct']:+.1f}%)",
                        "Café Visits": r["visits_during_skip"],
                        "Servings Eaten": r["pastries_during_skip"],
                        "Thanksgiving Kcal": f"{r['thanksgiving_kcal']:,}" if r["thanksgiving_kcal"] > 0 else "0",
                        "Post-Skip Wardrobe Fit": r["fit_status"],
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
                        )
                        if claude_text:
                            scene["full_narrative"] = claude_text
                            scene["generated_by"] = llm_config["model_id"]
                            if game["story_log"]:
                                game["story_log"][-1]["scene_text"] = claude_text
                            game["last_llm_error"] = None
                        else:
                            game["last_llm_error"] = err
                    st.rerun()

        st.markdown(scene["full_narrative"])

        animal = scene["animal_note"]
        st.caption(
            f"🐾 **Open in Leo's 'Animals Are Cute Studies' Binder:** *{animal['animal']}* — {animal['fact']}"
        )

        if not game["awaiting_next_slot"]:
            st.divider()
            st.markdown("#### 🧁 Café Counter & Oblivious Slice-of-Life Actions")

            menu_options = {
                m["id"]: f"{m['name']} ({m['kcal']} base kcal | {m['carbs_g']}g C / {m['fat_g']}g F)"
                for m in CAFE_MENU
            }
            selected_menu_id = st.selectbox(
                "Select Gilded Finch Specialty on Hand (scaled by each girl's personal consumption rate):",
                options=list(menu_options.keys()),
                format_func=lambda k: menu_options[k],
            )
            extra_portion = st.checkbox(
                "🐾 Add Leo's Airheaded 'Winter Mammal Insulation' Bonus (+42% Whipped Breve Cream & Free Test-Batch Scone)",
                value=True,
            )

            c1, c2 = st.columns(2)
            action_triggered = None
            custom_text = ""

            with c1:
                if st.button("🥐 Serve Specialty & Foam Animal Art", use_container_width=True, type="primary"):
                    action_triggered = "serve_rich_treat"
                if st.button("🍵 Brew Zero-Calorie Herbal Tea & Stroll", use_container_width=True):
                    action_triggered = "light_tea_and_walk"

            with c2:
                if st.button("🦦 Share Oblivious Cute-Animal Fact", use_container_width=True):
                    action_triggered = "oblivious_animal_comment"
                if st.button("✨ Quiet, Sincere Unassuming Smile", use_container_width=True):
                    action_triggered = "sincere_moment"

            with st.form("custom_action_form", clear_on_submit=True):
                typed_action = st.text_input(
                    "Or write custom dialogue / a time skip (e.g. 'A couple weeks pass through Thanksgiving...' or 'Slide over another slice of pecan pie'):",
                    placeholder="e.g., Skip ahead a month as Leo keeps baking extra cream tarts for the counter regulars...",
                )
                submitted = st.form_submit_button("Act / Speak / Time-Skip")
                if submitted and typed_action.strip():
                    parsed_skip = parse_timeskip_from_text(typed_action)
                    if parsed_skip is not None:
                        with st.spinner(
                            f"Detected +{parsed_skip['days']}-day time skip! Simulating daily metabolism & Body Fat %..."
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
                rng = random.Random(game["seed"] + game["turn_count"] * 313)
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
                            )
                            if claude_outcome:
                                game["last_outcome_text"] = claude_outcome
                                game["last_outcome_generated_by"] = llm_config["model_id"]
                                if game["story_log"]:
                                    game["story_log"][-1]["outcome"] = claude_outcome
                                game["last_llm_error"] = None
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
                    f"Simulating metabolism & writing next slice-of-life scene with {llm_config['model_id']}..."
                    if llm_config["enabled"]
                    else "Advancing to next time slot..."
                ):
                    advance_to_next_slot(
                        game,
                        next_location_id=next_loc,
                        preferred_girl=pref_girl,
                        llm_config=llm_config,
                    )
                st.rerun()

    with col_spotlights:
        st.subheader("👗 Live Appearance, Body Fat % & Fit of Present Girls")
        st.caption(
            "Every girl present is tracked with exact weight, two-compartment Body Fat %, metabolism/consumption multipliers, and clothing tension."
        )

        for spot in scene["spotlights"]:
            m = spot["metrics"]
            delta_sign = "+" if m["gained_kg"] >= 0 else ""
            bf_sign = "+" if m["delta_bf_pct"] >= 0 else ""
            st.markdown(
                f"""
                <div class="spotlight-card">
                    <div style="font-size:1.1rem; font-weight:700;">
                        {spot['emoji']} {spot['name']} — <span style="color:#9E3F52;">{m['stage_label']}</span>
                    </div>
                    <div style="font-size:0.85rem; color:#5B4749; margin: 0.25rem 0 0.6rem 0;">
                        <b>Weight:</b> {m['total_weight_kg']:.1f} kg ({m['total_weight_lbs']:.1f} lbs | {delta_sign}{m['gained_kg']:.1f} kg) ·
                        <b>Body Fat:</b> {m['body_fat_pct']:.1f}% ({bf_sign}{m['delta_bf_pct']:.1f}% BF) ·
                        <b>Measurements:</b> {m['bust_cm']:.0f}B–{m['waist_cm']:.0f}W–{m['hips_cm']:.0f}H cm<br/>
                        <b>Metabolism:</b> {m['metabolic_factor']:.2f}x ({m['tdee']} kcal TDEE) ·
                        <b>Consumption Rate:</b> {m['consumption_rate']:.2f}x ·
                        <b>Fit:</b> {m['fit_status']}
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
    st.subheader("👩‍🎓 Caldemere Female Cast — Body Fat %, Metabolism, Consumption & Denial")
    st.caption(
        "Each girl's weight and Body Fat % evolve from her individual resting metabolism, consumption rate, café habit, and Thanksgiving feast intake."
    )

    for cid, spec in CHARACTERS.items():
        cstate = game["characters"][cid]
        spot = describe_female_character(cstate, game["location_id"], game["week"])
        m = spot["metrics"]

        with st.expander(
            f"{spec['emoji']} {spec['name']} ({spec['major']}) — {m['total_weight_kg']:.1f} kg ({m['gained_kg']:+.1f} kg) · "
            f"{m['body_fat_pct']:.1f}% BF ({m['delta_bf_pct']:+.1f}%) · {m['fit_status']}",
            expanded=(cid in ("delphine", "nessa", "elowen")),
        ):
            mc1, mc2, mc3, mc4, mc5, mc6 = st.columns(6)
            mc1.metric("Current Weight", f"{m['total_weight_kg']:.1f} kg", f"{m['gained_kg']:+.2f} kg ({m['gained_lbs']:+.1f} lbs)")
            mc2.metric("Body Fat %", f"{m['body_fat_pct']:.1f}%", f"{m['delta_bf_pct']:+.1f}% (Start {m['base_bf_pct']:.1f}%)")
            mc3.metric("Bust–Waist–Hips", f"{m['bust_cm']:.0f}–{m['waist_cm']:.0f}–{m['hips_cm']:.0f} cm")
            mc4.metric("Metabolism / TDEE", f"{m['metabolic_factor']:.2f}x", f"{m['tdee']} kcal/day")
            mc5.metric("Consumption Rate", f"{m['consumption_rate']:.2f}x", f"🦃 {m['thanksgiving_feast_kcal']:,} kcal/feast")
            mc6.metric("Café Habit", f"{cstate['cafe_habit']*100:.0f}%", f"{cstate['pastries_eaten']} servings")

            st.markdown(f"**Lore & Role:** {spec['bio']}")
            st.markdown(spot["full_description"])
            st.markdown(
                f'<div class="denial-box">🗣️ <b>Current Denial Excuse:</b> {spot["denial_quote"]}</div>',
                unsafe_allow_html=True,
            )

# ===========================================================================
# TAB 3: BODY FAT %, METABOLISM & THANKSGIVING MECHANICS
# ===========================================================================
with tab_mechanics:
    st.subheader("⚖️ Two-Compartment Body Fat %, Individual Metabolism & Thanksgiving Mechanics")
    st.markdown(
        """
        Every student's trajectory is computed day-by-day across single turns and multi-week / 1-month time skips:
        - **Individual Metabolism ($\\text{BMR} \\times \\text{Metabolic Factor} \\times \\text{PAL} + \\text{NEAT}$):** Blends Mifflin-St Jeor and Katch-McArdle lean-mass BMR ($21.6\\text{ kcal/kg}$ Lean Mass + $4.5\\text{ kcal/kg}$ gained Fat Mass) scaled by each girl's personal metabolic speed (`0.92x` thrifty stargazer **Saskia** up to `1.08x` athletic **Ione**) and personal fidgeting NEAT burn (`5%–13%`) plus `10%` Thermic Effect of Food.
        - **Individual Consumption Rate & Satiety Displacement:** Scales every café pastry, study-booth refill, and holiday plate (`0.94x` slow ganache-savoring **Maëlys** up to `1.26x` sweet-tooth **Elowen** and `1.36x` post-practice **Ione**), while liquid cream & pastry calories only displace `15%–25%` of regular meals.
        - **Thanksgiving Feast Calories (Week 11 Break or Holiday Time Skips):** Simulates a 4-day Thanksgiving banquet & pie weekend using each girl's personal feast intake (`3,650` to `5,250+ kcal` on Thanksgiving Thursday plus `78%–86%` leftover & pecan-pie days Friday–Sunday while campus workouts pause).
        - **Forbes / Hall Body Fat Percentage (`BF%`) Partitioning:** Net surplus splits dynamically between pure Adipose Fat ($9,400\\text{ kcal/kg}$) and supporting Lean Tissue ($1,800\\text{ kcal/kg}$), tracking exact **Fat Mass**, **Lean Mass**, and **Body Fat %** ($\\text{BF\\%} = \\text{Fat Mass} / \\text{Total Weight}$).
        """
    )

    chart_col1, chart_col2 = st.columns([0.5, 0.5])
    with chart_col1:
        unit_choice = st.radio("Weight Chart Unit:", ["Kilograms (kg)", "Pounds (lbs)"], horizontal=True)
    with chart_col2:
        metric_view = st.radio("Trajectory View:", ["Both Weight & Body Fat %", "Body Fat % Only", "Weight Only"], horizontal=True)

    factor = 1.0 if "kg" in unit_choice else 2.20462
    unit_str = "kg" if factor == 1.0 else "lbs"

    history_rows = []
    for cid, cstate in game["characters"].items():
        cname = CHARACTERS[cid]["name"]
        wh = cstate["weight_history"]
        bfh = cstate.get("bf_history", [CHARACTERS[cid]["base_bf_pct"]] * len(wh))
        for day_idx, w_kg in enumerate(wh):
            bf_val = bfh[min(day_idx, len(bfh) - 1)]
            history_rows.append(
                {
                    "Day": day_idx,
                    "Character": cname,
                    "Weight": round(w_kg * factor, 2),
                    "BodyFatPct": round(bf_val, 2),
                }
            )
    df_hist = pd.DataFrame(history_rows)

    if metric_view in ("Both Weight & Body Fat %", "Weight Only"):
        w_chart = (
            alt.Chart(df_hist)
            .mark_line(point=len(df_hist) <= 240, strokeWidth=2.4)
            .encode(
                x=alt.X("Day:Q", title="Elapsed Academic Days"),
                y=alt.Y("Weight:Q", title=f"Body Weight ({unit_str})", scale=alt.Scale(zero=False)),
                color=alt.Color("Character:N", title="Student"),
                tooltip=["Character", "Day", "Weight", "BodyFatPct"],
            )
            .properties(height=340, title=f"Body Weight Trajectory ({unit_str})")
        )
        st.altair_chart(w_chart, use_container_width=True)

    if metric_view in ("Both Weight & Body Fat %", "Body Fat % Only"):
        bf_chart = (
            alt.Chart(df_hist)
            .mark_line(point=len(df_hist) <= 240, strokeWidth=2.4)
            .encode(
                x=alt.X("Day:Q", title="Elapsed Academic Days"),
                y=alt.Y("BodyFatPct:Q", title="Body Fat Percentage (%)", scale=alt.Scale(zero=False)),
                color=alt.Color("Character:N", title="Student"),
                tooltip=["Character", "Day", "BodyFatPct", "Weight"],
            )
            .properties(height=340, title="Body Fat Percentage (BF%) Trajectory")
        )
        st.altair_chart(bf_chart, use_container_width=True)

    rows = []
    for cid, spec in CHARACTERS.items():
        cstate = game["characters"][cid]
        m = get_character_metrics(cstate)
        rows.append(
            {
                "Student": spec["name"],
                "Start (kg)": m["base_weight_kg"],
                "Current (kg)": m["total_weight_kg"],
                "Current (lbs)": m["total_weight_lbs"],
                "Start BF%": f"{m['base_bf_pct']:.1f}%",
                "Current BF%": f"{m['body_fat_pct']:.1f}% ({m['delta_bf_pct']:+.1f}%)",
                "Fat Mass (kg)": m["fat_mass_kg"],
                "Lean Mass (kg)": m["lean_mass_kg"],
                "Metabolism": f"{m['metabolic_factor']:.2f}x",
                "Consumption": f"{m['consumption_rate']:.2f}x",
                "Thanksgiving Base": f"{m['thanksgiving_feast_kcal']:,} kcal",
                "Total TG Kcal": f"{cstate['thanksgiving_kcal_total']:,}",
                "TDEE (kcal)": m["tdee"],
                "Café Visits": cstate["cafe_visits"],
                "Wardrobe Fit": m["fit_status"],
            }
        )
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

# ===========================================================================
# TAB 4: STORY CHRONICLE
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
