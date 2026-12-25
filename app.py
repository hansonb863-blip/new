"""Caldemere Café Chronicles — Slice-of-Life Streamlit Scenario RPG powered by Claude Sonnet 5.6."""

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
    SEMESTER_MILESTONES,
)
from rpg.metabolism import get_character_metrics, simulate_end_of_day_metabolism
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

# Persist API settings reliably across Streamlit button reruns
st.session_state.setdefault("saved_api_key", "")
st.session_state.setdefault("saved_model_override", "")

# ---------------------------------------------------------------------------
# SIDEBAR: Claude Sonnet 5.6 Config, Protagonist Profile, Clock, Save/Load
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
            help="Claude Sonnet 5.6 runs always-on adaptive thinking; 'low' gives fast responses and reserves maximum tokens for visible slice-of-life prose.",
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
            st.warning(
                "🟡 No API key entered yet — running built-in slice-of-life engine until key is added."
            )

    game = ensure_game_state(llm_config=llm_config)

    new_name = st.text_input("Protagonist Name", value=game["player_name"], max_chars=28)
    if new_name.strip() and new_name.strip() != game["player_name"]:
        game["player_name"] = new_name.strip()

    st.markdown(
        f"""
        <div class="protag-badge">
        <b>{game['player_name']}</b> · Quietly Handsome & Unassuming<br/>
        🐾 <b>Major:</b> Animals Are Cute Studies (<i>ETHO-204</i>)<br/>
        ☕ <b>Part-Time Job:</b> Barista & Baker at <i>The Gilded Finch</i><br/>
        💭 <b>Traits:</b> Very Airheaded · Introverted · 100% Oblivious
        </div>
        """,
        unsafe_allow_html=True,
    )

    slot_name = SLOTS_PER_DAY[game["slot_idx"]]
    total_days_elapsed = (game["week"] - 1) * 7 + game["day"]
    st.subheader(f"🗓️ Week {game['week']} / {SEMESTER_WEEKS} · Day {game['day']}")
    st.write(f"**Current Slot:** {slot_name}")
    st.write(f"**Location:** {LOCATIONS[game['location_id']]['name']}")
    st.progress(min(1.0, total_days_elapsed / (SEMESTER_WEEKS * 7)))

    if game["week"] in SEMESTER_MILESTONES:
        ms = SEMESTER_MILESTONES[game["week"]]
        st.info(f"**{ms['title']}**\n\n{ms['summary']}")

    st.divider()
    st.subheader("🔍 Secrets Discovered")
    spoiler_peek = st.checkbox("Peek at Undiscovered Lore Secrets", value=False)
    sec = game["secrets_known"]
    st.write(
        "• **The Semester Wager:** "
        + ("Unlocked! (Delphine's prideful bet with Nessa)" if (sec["bet"] or spoiler_peek) else "❓ Unknown to you")
    )
    st.write(
        "• **Dear Heartbreaker Column:** "
        + ("Unlocked! (Delphine is the anonymous writer)" if (sec["heartbreaker"] or spoiler_peek) else "❓ Unknown to you")
    )
    st.write(
        "• **Lantern & Dice Tabletop Nerd:** "
        + ("Unlocked! (Delphine paints & plays strategy armies)" if (sec["lantern_dice"] or spoiler_peek) else "❓ Unknown to you")
    )

    st.divider()
    with st.expander("⏩ Quick-Simulate Routine Café Days"):
        st.caption(
            "Simulate 3 routine days where girls visit The Gilded Finch according to their café habit, "
            "then open the next slice-of-life scene with Claude Sonnet 5.6."
        )
        if st.button("Simulate +3 Autumn Days", use_container_width=True):
            rng = random.Random(game["seed"] + game["turn_count"] * 101)
            all_notes = []
            for _ in range(3):
                notes = simulate_end_of_day_metabolism(
                    all_char_states=game["characters"],
                    week=game["week"],
                    interacted_today_at_cafe=[],
                    rng=rng,
                )
                all_notes.extend(notes)
                game["day"] += 1
                if game["day"] > 7:
                    game["day"] = 1
                    game["week"] = min(SEMESTER_WEEKS, game["week"] + 1)
            with st.spinner("Advancing calendar and writing slice-of-life scene..."):
                advance_to_next_slot(game, next_location_id="gilded_finch", llm_config=llm_config)
            game["daily_metabolism_notes"] = all_notes
            st.rerun()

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

        if st.button("🔄 Start Fresh Semester", use_container_width=True):
            with st.spinner("Starting new semester..."):
                st.session_state["rpg_state"] = create_new_game(
                    player_name=game["player_name"],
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
        "⚖️ Weight-Gain & Metabolic Mechanics",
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
                            player_name=game["player_name"],
                            location_id=game["location_id"],
                            week=game["week"],
                            day=game["day"],
                            slot_name=SLOTS_PER_DAY[game["slot_idx"]],
                            present_ids=present_ids,
                            char_states=game["characters"],
                            secrets_known=game["secrets_known"],
                            animal_note=scene["animal_note"],
                            recent_history=prior_hist,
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
            f"🐾 **Open in your 'Animals Are Cute Studies' Binder:** *{animal['animal']}* — {animal['fact']}"
        )

        if not game["awaiting_next_slot"]:
            st.divider()
            st.markdown("#### 🧁 Café Counter & Oblivious Slice-of-Life Actions")

            menu_options = {
                m["id"]: f"{m['name']} ({m['kcal']} kcal | {m['carbs_g']}g C / {m['fat_g']}g F)"
                for m in CAFE_MENU
            }
            selected_menu_id = st.selectbox(
                "Select Gilded Finch Specialty on Hand:",
                options=list(menu_options.keys()),
                format_func=lambda k: menu_options[k],
            )
            extra_portion = st.checkbox(
                "🐾 Add Airheaded 'Winter Mammal Insulation' Bonus (+45% Whipped Breve Cream & Free Test-Batch Scone)",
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
                    "Or write your own oblivious slice-of-life action / dialogue:",
                    placeholder="e.g., Set a warm plate of mascarpone tarts beside their notebooks while innocently asking if the café booth got narrower...",
                )
                submitted = st.form_submit_button("Act / Speak")
                if submitted and typed_action.strip():
                    action_triggered = "custom"
                    custom_text = typed_action.strip()

            if action_triggered:
                rng = random.Random(game["seed"] + game["turn_count"] * 313)
                procedural_outcome, action_ledger, updated_spots, fed_ids = resolve_player_choice(
                    choice_type=action_triggered,
                    player_name=game["player_name"],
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
                            player_name=game["player_name"],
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
                                player_name=game["player_name"],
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
            if game["week"] in (7, 14) and next_slot_idx == 2:
                default_loc = "valecourt_house"

            loc_keys = list(LOCATIONS.keys())
            next_loc = st.selectbox(
                f"Where will you be for **{next_slot_label}**?",
                options=loc_keys,
                index=loc_keys.index(default_loc),
                format_func=lambda lid: f"{LOCATIONS[lid]['name']}"
                + (" ☕ [Your Shift — High Pastry Traffic]" if LOCATIONS[lid]["is_cafe"] else ""),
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
        st.subheader("👗 Live Appearance, Actions & Fit of Present Girls")
        st.caption(
            "Every girl present in the scene is tracked down to exact measurements, clothing tension, slice-of-life mannerisms, and denial stage."
        )

        for spot in scene["spotlights"]:
            m = spot["metrics"]
            delta_sign = "+" if m["gained_kg"] >= 0 else ""
            st.markdown(
                f"""
                <div class="spotlight-card">
                    <div style="font-size:1.1rem; font-weight:700;">
                        {spot['emoji']} {spot['name']} — <span style="color:#9E3F52;">{m['stage_label']}</span>
                    </div>
                    <div style="font-size:0.86rem; color:#5B4749; margin: 0.25rem 0 0.6rem 0;">
                        <b>Weight:</b> {m['total_weight_kg']:.1f} kg ({m['total_weight_lbs']:.1f} lbs | {delta_sign}{m['gained_kg']:.1f} kg / {delta_sign}{m['gained_lbs']:.1f} lbs) ·
                        <b>Measurements:</b> {m['bust_cm']:.0f}B – {m['waist_cm']:.0f}W – {m['hips_cm']:.0f}H cm ·
                        <b>Wardrobe Fit:</b> {m['fit_status']}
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
    st.subheader("👩‍🎓 Caldemere Female Cast — Live Appearance, Actions, Denial & Café Habits")
    st.caption(
        "All 8 female characters lead independent campus lives; only those who linger around your café counter steadily rack up caloric surpluses."
    )

    for cid, spec in CHARACTERS.items():
        cstate = game["characters"][cid]
        spot = describe_female_character(cstate, game["location_id"], game["week"])
        m = spot["metrics"]

        with st.expander(
            f"{spec['emoji']} {spec['name']} ({spec['major']}) — {m['total_weight_kg']:.1f} kg ({'+' if m['gained_kg']>=0 else ''}{m['gained_kg']:.1f} kg) · {m['fit_status']}",
            expanded=(cid in ("delphine", "nessa", "elowen")),
        ):
            mc1, mc2, mc3, mc4, mc5 = st.columns(5)
            mc1.metric("Current Weight", f"{m['total_weight_kg']:.1f} kg", f"{m['gained_kg']:+.2f} kg ({m['gained_lbs']:+.1f} lbs)")
            mc2.metric("Bust–Waist–Hips", f"{m['bust_cm']:.0f}–{m['waist_cm']:.0f}–{m['hips_cm']:.0f} cm")
            mc3.metric("Café Habit / Craving", f"{cstate['cafe_habit']*100:.0f}%", f"{cstate['pastries_eaten']} pastries eaten")
            mc4.metric("Affection", f"{cstate['affection']} / 100")
            mc5.metric("Flustered / Denial", f"{cstate['flustered']} / 100")

            st.markdown(f"**Lore & Role:** {spec['bio']}")
            st.markdown(spot["full_description"])
            st.markdown(
                f'<div class="denial-box">🗣️ <b>Current Denial Excuse:</b> {spot["denial_quote"]}</div>',
                unsafe_allow_html=True,
            )

# ===========================================================================
# TAB 3: WEIGHT-GAIN & METABOLIC MECHANICS
# ===========================================================================
with tab_mechanics:
    st.subheader("⚖️ Physiologically Accurate Weight-Gain Mechanics")
    st.markdown(
        """
        Every female student's body mass is simulated daily from real human energy-balance physiology rather than scripted guarantees:
        - **Mifflin-St Jeor Female BMR:** $\\text{BMR} = 10 \\times W_{\\text{kg}} + 6.25 \\times H_{\\text{cm}} - 5 \\times \\text{Age} - 161$ (rises dynamically by $10\\text{ kcal/day}$ per kg gained, naturally slowing gain unless café intake stays high).
        - **Individual Activity Multipliers (PAL):** Athletic **Ione Mercer** ($\\text{PAL} \\approx 1.62$) burns far more than sedentary stargazer **Saskia Bellant** ($\\text{PAL} \\approx 1.30$) or booth-lounging **Maëlys Corven** ($\\text{PAL} \\approx 1.31$). If a girl skips *The Gilded Finch*, she eats near maintenance and does **not** gain weight.
        - **Dietary Thermogenesis & $7,700\\text{ kcal/kg}$ Tissue Rule:** Liquid cream drinks and high-butterfat pastries only displace $\\sim 22\\%$ of regular meal appetite; $10\\%$ of net positive surplus is burned via Thermic Effect of Food (TEF), and the remaining net surplus converts to permanent adipose/lean mass at **$7,700\\text{ kcal/kg}$** ($\\approx 3,500\\text{ kcal/lb}$), layered with transient **glycogen + bound water** ($0.0\\text{–}1.45\\text{ kg}$) that fades on non-café days.
        """
    )

    unit_choice = st.radio("Chart Weight Unit:", ["Kilograms (kg)", "Pounds (lbs)"], horizontal=True)
    factor = 1.0 if "kg" in unit_choice else 2.20462
    unit_str = "kg" if factor == 1.0 else "lbs"

    history_rows = []
    for cid, cstate in game["characters"].items():
        cname = CHARACTERS[cid]["name"]
        for day_idx, w_kg in enumerate(cstate["weight_history"]):
            history_rows.append(
                {
                    "Day": day_idx,
                    "Character": cname,
                    "Weight": round(w_kg * factor, 2),
                }
            )
    df_hist = pd.DataFrame(history_rows)

    chart = (
        alt.Chart(df_hist)
        .mark_line(point=True, strokeWidth=2.5)
        .encode(
            x=alt.X("Day:Q", title="Elapsed Semester Days"),
            y=alt.Y("Weight:Q", title=f"Body Weight ({unit_str})", scale=alt.Scale(zero=False)),
            color=alt.Color("Character:N", title="Student"),
            tooltip=["Character", "Day", "Weight"],
        )
        .properties(height=390)
    )
    st.altair_chart(chart, use_container_width=True)

    rows = []
    for cid, spec in CHARACTERS.items():
        cstate = game["characters"][cid]
        m = get_character_metrics(cstate)
        rows.append(
            {
                "Student": spec["name"],
                "Height (cm)": int(spec["height_cm"]),
                "Start (kg)": m["base_weight_kg"],
                "Current (kg)": m["total_weight_kg"],
                "Current (lbs)": m["total_weight_lbs"],
                "True Tissue Δ (kg)": round(cstate["tissue_gain_kg"], 2),
                "Glycogen/Water (kg)": m["glycogen_water_kg"],
                "BMI": m["bmi"],
                "BMR (kcal)": m["bmr"],
                "TDEE (kcal)": m["tdee"],
                "Last Intake (kcal)": cstate["last_intake"],
                "Café Visits": cstate["cafe_visits"],
                "Wardrobe Fit": m["fit_status"],
            }
        )
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

# ===========================================================================
# TAB 4: STORY CHRONICLE
# ===========================================================================
with tab_log:
    st.subheader("📖 Autumn Semester Story Chronicle")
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
