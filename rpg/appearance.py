"""
Dynamic multi-stage physical appearance, Body Fat %, diversified 10-outfit Canadian seasonal/holiday wardrobes,
multi-posture engine (6 character-authentic postures per heroine), highlighted Wardrobe Malfunction system (Tiers 0–4),
distinct heroine speech profiles (1–2 signature denial quotes + ~82% live improvisation),
post-feast satiety hangover vs. heavy-weight appetite cues,
and explicit visual distinction between TEMPORARY STOMACH BLOAT vs. ACTUAL PERMANENT WEIGHT GAIN.
"""

from typing import Dict, Any, Tuple, List
from rpg.data import CHARACTERS
from rpg.canadian_calendar import get_daily_canadian_weather
from rpg.metabolism import get_character_metrics
from rpg.heroine_speech import HEROINE_SPEECH_PROFILES, generate_heroine_denial_quote


WARDROBE_LABELS: Dict[str, str] = {
    "campus": "🍁 Early-Autumn Campus Look",
    "campus_alt": "🍂 Crisp Sweater-Weather Campus Look",
    "campus_winter": "❄️ Deep Canadian Winter Parka & Wool Look",
    "cafe": "☕ Signature Café Outfit",
    "cafe_alt": "🥐 Alternate Cozy Café Look",
    "winter_carnival": "⛸️ Winterlude Rink & Sugar-Shack Gear",
    "holiday_festive": "🎄 Canadian Holiday & Harvest Knitwear",
    "casual": "🎲 Casual Weekend / Lounge Look",
    "formal": "🎭 Autumn/Spring Formal Evening Gown",
    "formal_winter": "✨ Winter Velvet & Satin Gala Gown",
}


def _detect_garment_fasteners(outfit: str) -> Dict[str, str]:
    """Extracts concrete fasteners, waistbands, and cover-up props from any of the 80 outfits."""
    low = outfit.lower()

    if "pearl" in low and "button" in low:
        top_fastener = "delicate pearl blouse buttons"
    elif "toggle" in low:
        top_fastener = "horn duffle-coat toggles and inner knit buttons"
    elif "double-breasted" in low or "waistcoat" in low:
        top_fastener = "structured double-breasted waistcoat buttons"
    elif "cardigan" in low:
        top_fastener = "front cardigan buttons"
    elif "wrap" in low or "sash" in low or "belted" in low or "belt" in low or "cinched" in low:
        top_fastener = "cinched waist sash and bodice wrap"
    elif "quarter-zip" in low or "zip" in low or "parka" in low or "puffer" in low or "jacket" in low:
        top_fastener = "front jacket zipper slider"
    elif "corset" in low or "gown" in low or "bodice" in low or "sheath" in low:
        top_fastener = "tailored bodice side-zipper and bust seams"
    else:
        top_fastener = "ribbed knit hem and chest seams"

    if "pleated" in low or "tartan" in low or "plaid" in low:
        bottom_fastener = "pleated skirt side-hook and zipper"
    elif "pencil skirt" in low or "bouclé skirt" in low or "midi-skirt" in low or "a-line skirt" in low or "velvet skirt" in low or "corduroy skirt" in low or "mini-skirt" in low or "skirt" in low:
        bottom_fastener = "high-waisted skirt button and back seam"
    elif "jeans" in low or "denim" in low or "trousers" in low or "slacks" in low or "breeches" in low:
        bottom_fastener = "tailored trouser clasp and fly button"
    elif "leggings" in low or "joggers" in low or "sweatpants" in low:
        bottom_fastener = "high-rise stretch waistband seam"
    elif "gown" in low or "dress" in low:
        bottom_fastener = "fitted waist-to-hip dress seam"
    else:
        bottom_fastener = "tailored waistband"

    return {
        "top_fastener": top_fastener,
        "bottom_fastener": bottom_fastener,
    }


CHARACTER_POSTURES: Dict[str, List[Dict[str, str]]] = {
    "delphine": [
        {
            "id": "counter_perch",
            "label": "Perched Regally on High Espresso Stool",
            "stress_zone": "waist",
            "prose": (
                "perches side-angled on the polished counter stool with one manicured hand resting along the brass edge, "
                "sweeping her champagne-blonde hair over one shoulder while keeping her chin tilted at an aristocratic angle"
            ),
        },
        {
            "id": "forward_lean",
            "label": "Leaning Across Counter Toward Leo",
            "stress_zone": "bust",
            "prose": (
                "leans both elbows lightly onto the marble pastry counter to monopolize Leo's eye line, framing her face "
                "gracefully with one wrist as she pretends to inspect the espresso menu"
            ),
        },
        {
            "id": "booth_lounge",
            "label": "Seated in Velvet Window Booth",
            "stress_zone": "hips",
            "prose": (
                "settles deep into a sunlit velvet corner booth with her leather planner angled neatly beside her porcelain saucer, "
                "trying to sit tall without letting the wooden table edge press against her middle"
            ),
        },
        {
            "id": "standing_poise",
            "label": "Standing Couture Runway Pose",
            "stress_zone": "zipper",
            "prose": (
                "stands beside the glass pastry display with one hip subtly shifted and her fingers hooked around her designer "
                "strap, projecting effortless Paris-salon composure"
            ),
        },
        {
            "id": "side_cross",
            "label": "Crossed-Ankle Café Table Pose",
            "stress_zone": "hips",
            "prose": (
                "crosses her ankles delicately beneath the small bistro chair while smoothing her hair back behind one ear, "
                "holding her shoulders back with practiced poise"
            ),
        },
        {
            "id": "outdoor_winter",
            "label": "Brisk Canadian Frost & Scarf Tuck",
            "stress_zone": "midriff",
            "prose": (
                "wraps both gloved hands around a steaming takeaway cup against the crisp Canadian air, tucking her cashmere "
                "scarf ends artfully down her front with rosy-cheeked dignity"
            ),
        },
    ],
    "nessa": [
        {
            "id": "booth_lounge",
            "label": "Cozy Slouch in Sunlit Corner Booth",
            "stress_zone": "waist",
            "prose": (
                "slouches comfortably into her favorite wooden corner booth with her psychology reader propped against the sugar "
                "jar, resting her chin in her palm with a slow, knowing grin"
            ),
        },
        {
            "id": "side_cross",
            "label": "One Boot Tucked Under Knee on Bench",
            "stress_zone": "hips",
            "prose": (
                "folds one leg cozily beneath her on the cushioned bench seat, cradling a warm ceramic mug against her ribs "
                "while people-watching with amused amber eyes"
            ),
        },
        {
            "id": "forward_lean",
            "label": "Arms Folded on Table Teasing Pose",
            "stress_zone": "bust",
            "prose": (
                "leans forward over her open psych notebook with both forearms folded on the tabletop, raising an eyebrow in "
                "delighted spectator mode"
            ),
        },
        {
            "id": "counter_perch",
            "label": "Swiveling Lazily on Counter Stool",
            "stress_zone": "waist",
            "prose": (
                "swivels half-turned on a wooden counter stool with one elbow hooked lazily over the backrest, dangling her "
                "spoon over a foam-topped mug"
            ),
        },
        {
            "id": "standing_poise",
            "label": "Leaning Shoulder Against Bookcase / Pillar",
            "stress_zone": "zipper",
            "prose": (
                "leans one shoulder casually against the carved timber post beside the pastry case, tucking her free thumb "
                "toward her pocket with laid-back warmth"
            ),
        },
        {
            "id": "outdoor_winter",
            "label": "Huddled Warmly by Frosty Rink / Quad",
            "stress_zone": "midriff",
            "prose": (
                "rocks back on her winter boots with her shoulders hunched cozily into her knit scarf, grinning through a plume "
                "of frosty breath as she warms her palms on her cup"
            ),
        },
    ],
    "ione": [
        {
            "id": "forward_lean",
            "label": "Both Forearms on Espresso Bar",
            "stress_zone": "bust",
            "prose": (
                "rolls her shoulders back with loose, post-workout energy, resting both forearms right on the espresso bar "
                "and drumming her sneakers happily against the brass footrest"
            ),
        },
        {
            "id": "standing_poise",
            "label": "Overhead Post-Practice Stretch",
            "stress_zone": "midriff",
            "prose": (
                "laces her fingers overhead in an unselfconscious athlete's stretch right beside the counter, rising onto the "
                "balls of her feet with a bright, hearty exhale"
            ),
        },
        {
            "id": "counter_perch",
            "label": "Straddling Counter Stool Backward-Relaxed",
            "stress_zone": "hips",
            "prose": (
                "drops cheerfully onto a counter stool with her knees set comfortably apart for balance and her gym bag resting "
                "against the stool rungs"
            ),
        },
        {
            "id": "booth_lounge",
            "label": "Sprawled Contentedly After Refuel",
            "stress_zone": "waist",
            "prose": (
                "leans all the way back against the padded booth cushion with one arm draped along the top rail, radiating "
                "warm, well-fed athletic contentment"
            ),
        },
        {
            "id": "side_cross",
            "label": "Hands-on-Hips Sideline Stance",
            "stress_zone": "zipper",
            "prose": (
                "plants both hands cheerfully on her hips while scanning the bakery trays like a post-game recovery buffet, "
                "her high burgundy-red hair catching the light"
            ),
        },
        {
            "id": "outdoor_winter",
            "label": "Rosy-Cheeked Rink / Snow Stance",
            "stress_zone": "zipper",
            "prose": (
                "shifts weight briskly from boot to boot in the crisp Canadian chill, clapping her mittens together with "
                "unbothered winter-athlete enthusiasm"
            ),
        },
    ],
    "maelys": [
        {
            "id": "side_cross",
            "label": "Feline Window-Table Leg Cross",
            "stress_zone": "hips",
            "prose": (
                "sits upright at a window table with feline stillness, one leg crossed smoothly over the other as she turns "
                "a minimalist silver ring around her finger and studies reflections in the glass"
            ),
        },
        {
            "id": "standing_poise",
            "label": "Poised Gallery-Observer Stance",
            "stress_zone": "zipper",
            "prose": (
                "stands half-turned near the frosted windowpane with one arm folded lightly across her waist and her chin "
                "resting near her knuckles, missing nothing in the room"
            ),
        },
        {
            "id": "booth_lounge",
            "label": "Velvet Corner Chair Shadow Perch",
            "stress_zone": "waist",
            "prose": (
                "settles silently into a low velvet armchair in the quietest corner, keeping her structured designer handbag "
                "positioned neatly across her lap"
            ),
        },
        {
            "id": "forward_lean",
            "label": "Chin-on-Interlaced-Fingers Gaze",
            "stress_zone": "bust",
            "prose": (
                "rests both elbows narrowly on the dark marble tabletop with her chin poised atop interlaced fingers, holding "
                "a cool, unreadable half-smile"
            ),
        },
        {
            "id": "counter_perch",
            "label": "Sleek Sideways Bar-Stool Silhouette",
            "stress_zone": "hips",
            "prose": (
                "glides onto the end counter stool at a composed forty-five-degree angle, tucking her raven bob behind one ear "
                "before lifting her demitasse spoon"
            ),
        },
        {
            "id": "outdoor_winter",
            "label": "Belted Wool Coat Under Falling Snow",
            "stress_zone": "midriff",
            "prose": (
                "stands beneath the lantern light with her dark coat collar turned up against the Canadian frost, exhaling "
                "a slow ribbon of silver vapor into the cold air"
            ),
        },
    ],
    "elowen": [
        {
            "id": "counter_perch",
            "label": "Swinging Legs Cheerfully on High Stool",
            "stress_zone": "waist",
            "prose": (
                "swings her legs cheerfully from a tall counter stool, snapping phone photos of Leo's foam animal art from "
                "three angles while her satin hair ribbon bobs"
            ),
        },
        {
            "id": "forward_lean",
            "label": "Tiptoeing Against Glass Pastry Display",
            "stress_zone": "midriff",
            "prose": (
                "rises eagerly onto her tiptoes right beside the warm glass pastry case, pressing her fingertips lightly to "
                "the counter ledge as her sky-blue eyes sparkle over the fresh trays"
            ),
        },
        {
            "id": "booth_lounge",
            "label": "Cozy Sketchbook Booth Nest",
            "stress_zone": "hips",
            "prose": (
                "tucks herself into a warm booth surrounded by colored pencils and her oversized Art History sketchbook, "
                "happily wiggling her shoulders at the first sweet bite"
            ),
        },
        {
            "id": "standing_poise",
            "label": "Hands Clasped Behind Back Twirl",
            "stress_zone": "bust",
            "prose": (
                "clasps her hands brightly behind her back and rocks from heel to toe in front of the counter, beaming up "
                "with unabashed little-sister sunshine"
            ),
        },
        {
            "id": "side_cross",
            "label": "Knees-Together Polite Café Perch",
            "stress_zone": "hips",
            "prose": (
                "sits with her knees pressed neatly together and both palms cupping her warm saucer, giggling behind her "
                "fingers whenever whipped cream dots her nose"
            ),
        },
        {
            "id": "outdoor_winter",
            "label": "Pom-Pom Earmuffs & Mitten Wave",
            "stress_zone": "zipper",
            "prose": (
                "bounces lightly in the crunchy Canadian snow with rosy pink cheeks, holding a hot pastry bag against her "
                "chest with both mittens so it stays toasty"
            ),
        },
    ],
    "yselle": [
        {
            "id": "booth_lounge",
            "label": "Ruler-Straight Ninety-Degree Study Posture",
            "stress_zone": "waist",
            "prose": (
                "arranges her fountain pen, color-coded debate index cards, and porcelain saucer at precise ninety-degree "
                "angles, sitting with ruler-straight posture as her waist-length silver hair pools neatly behind her chair"
            ),
        },
        {
            "id": "standing_poise",
            "label": "Lectern-Poised Hands Clasped Stance",
            "stress_zone": "bust",
            "prose": (
                "stands with immaculate parliamentary posture beside her table, hands clasped symmetrically at her waist "
                "and her chin level as though delivering a closing constitutional rebuttal"
            ),
        },
        {
            "id": "side_cross",
            "label": "Composed Academic Leg-Cross",
            "stress_zone": "hips",
            "prose": (
                "sits back half an inch in the wooden chair with one ankle crossed precisely behind the other, balancing her "
                "annotated philosophy volume upright against her lap"
            ),
        },
        {
            "id": "forward_lean",
            "label": "Steepled Fingers Analytical Lean",
            "stress_zone": "bust",
            "prose": (
                "leans forward fifteen degrees over her legal pad with her fingertips steepled beneath her chin, her piercing "
                "violet eyes studying the pastry plate like primary evidence"
            ),
        },
        {
            "id": "counter_perch",
            "label": "Upright Espresso-Bar Perch",
            "stress_zone": "zipper",
            "prose": (
                "sits arrow-straight on the edge of a counter stool without touching any backrest, lifting her teacup with "
                "measured, unhurried precision"
            ),
        },
        {
            "id": "outdoor_winter",
            "label": "Austere Greatcoat Against Canadian Wind",
            "stress_zone": "midriff",
            "prose": (
                "walks with unhurried, disciplined poise despite the frosty Canadian gusts, pinning her silver hair inside "
                "her wool scarf with one gloved hand while holding her leather briefcase with the other"
            ),
        },
    ],
    "saskia": [
        {
            "id": "booth_lounge",
            "label": "Curled in Lamp-Lit Star-Chart Armchair",
            "stress_zone": "hips",
            "prose": (
                "curls up deep in the quietest lamp-lit armchair nook with star charts spread across the side table, nudging "
                "her thin-framed reading glasses up her nose while her midnight-blue side braid rests over her shoulder"
            ),
        },
        {
            "id": "forward_lean",
            "label": "Hunched Over Orbital Equations",
            "stress_zone": "waist",
            "prose": (
                "leans low over her astrophysics graphing notebook with a pencil in one hand and her other sleeve-covered hand "
                "reaching blindly toward the nearest warm pastry saucer"
            ),
        },
        {
            "id": "standing_poise",
            "label": "Hugging Astrophysics Binder to Chest",
            "stress_zone": "bust",
            "prose": (
                "stands shyly half a step back from the counter rush, hugging her thick astrophysics binder against her front "
                "while peeking warmly over her glasses"
            ),
        },
        {
            "id": "counter_perch",
            "label": "Tucked-Sleeves Quiet Counter Stool",
            "stress_zone": "waist",
            "prose": (
                "perches quietly on the cornermost stool with her sweater sleeves pulled halfway over her palms and her boots "
                "hooked timidly on the top rung"
            ),
        },
        {
            "id": "side_cross",
            "label": "Daydreaming Window-Gaze Pose",
            "stress_zone": "hips",
            "prose": (
                "turns sideways in her cushioned seat to watch twilight or snow drift past the window, absentmindedly twirling "
                "the tip of her dark-blue braid around one finger"
            ),
        },
        {
            "id": "outdoor_winter",
            "label": "Stargazer Bundled in Oversized Scarf",
            "stress_zone": "zipper",
            "prose": (
                "tilts her chin up toward the clear Canadian sky with half her lower face buried cozily in a thick knitted "
                "scarf, cradling a hot mocha against her ribs like a portable heater"
            ),
        },
    ],
    "leonie": [
        {
            "id": "standing_poise",
            "label": "Brisk Tablet-in-Palm Director Stance",
            "stress_zone": "bust",
            "prose": (
                "balances her glowing event-planning tablet on one palm while scrolling venue budgets at high speed, her dark "
                "emerald ponytail flicking briskly whenever she checks the wall clock"
            ),
        },
        {
            "id": "counter_perch",
            "label": "Rapid-Fire Espresso Counter Check-In",
            "stress_zone": "waist",
            "prose": (
                "slides decisively onto the nearest counter stool with her stylus tucked behind one ear, setting her spreadsheet "
                "binder beside her saucer for a 'strictly five-minute' refuel"
            ),
        },
        {
            "id": "forward_lean",
            "label": "Leaning Over Budget Spreadsheets",
            "stress_zone": "bust",
            "prose": (
                "plants one palm firmly on the tabletop as she leans over three color-coded gala floorplans, taking distracted, "
                "stress-fueled bites of warm pastry with her other hand"
            ),
        },
        {
            "id": "side_cross",
            "label": "Crossed-Leg Executive Briefing Pose",
            "stress_zone": "hips",
            "prose": (
                "sits briskly upright in a structured chair with her legs crossed at the knee and her clipboard resting across "
                "her lap like an executive shield"
            ),
        },
        {
            "id": "booth_lounge",
            "label": "Rare Unwinding Exhale in Back Booth",
            "stress_zone": "waist",
            "prose": (
                "sinks back against the wooden booth bench with a long, overworked exhale the moment the warm bakery aroma "
                "hits her, letting her shoulders finally drop half an inch"
            ),
        },
        {
            "id": "outdoor_winter",
            "label": "Power-Striding Across Snowy Campus",
            "stress_zone": "zipper",
            "prose": (
                "marches briskly out of the frosty Canadian wind with her clipboard tucked tightly under one arm and a hot "
                "cup in the other, brushing snowflakes from her lapels without breaking tempo"
            ),
        },
    ],
}


def select_character_outfit(
    cid: str,
    location_id: str,
    week: int,
    day: int = 1,
    seed: int = 2026,
    override: str = "auto",
) -> Tuple[str, str, str]:
    """
    Selects one of each character's 10 diversified outfits based on Canadian daily weather,
    active statutory/campus holiday, venue, and day—or honors an explicit player UI override.
    Returns (outfit_key, outfit_label, outfit_description).
    """
    spec = CHARACTERS[cid]
    wardrobe = spec["wardrobe"]

    if override and override != "auto" and override in wardrobe:
        return override, WARDROBE_LABELS.get(override, override.title()), wardrobe[override]

    weather = get_daily_canadian_weather(week, day, seed)
    high_c = weather["high_c"]
    feels_c = weather["feels_like_c"]
    holiday = weather.get("active_holiday")
    hol_hint = holiday.get("wardrobe_hint") if holiday else None
    char_rot = (int(week) + int(day) + sum(ord(ch) for ch in cid)) % 2

    if location_id == "valecourt_house" and (week in (7, 11, 14, 32) or hol_hint in ("formal", "formal_winter")):
        key = "formal_winter" if (high_c <= 4 or hol_hint == "formal_winter" or 13 <= week <= 25) else "formal"
    elif location_id in ("campus_ice_rink", "cabane_a_sucre"):
        key = "winter_carnival" if high_c <= 9 else "holiday_festive"
    elif location_id == "holiday_hearth_lounge":
        key = "holiday_festive"
    elif location_id == "lantern_dice":
        key = "casual"
    elif hol_hint in ("holiday_festive", "winter_carnival", "formal", "formal_winter") and hol_hint in wardrobe:
        if hol_hint in ("formal", "formal_winter") and location_id != "valecourt_house":
            key = "holiday_festive"
        else:
            key = hol_hint
    elif location_id == "maple_harvest_market":
        if high_c <= 0:
            key = "winter_carnival"
        elif holiday:
            key = "holiday_festive"
        else:
            key = "cafe_alt" if char_rot == 1 else "campus_alt"
    elif location_id == "gilded_finch":
        if feels_c <= -16 and char_rot == 1:
            key = "campus_winter"
        else:
            key = "cafe_alt" if char_rot == 1 else "cafe"
    else:
        if high_c <= 2:
            key = "campus_winter"
        else:
            key = "campus_alt" if char_rot == 1 else "campus"

    if key not in wardrobe:
        key = "campus"
    return key, WARDROBE_LABELS.get(key, key.title()), wardrobe[key]


def select_character_posture(
    cid: str,
    char_state: Dict[str, Any],
    location_id: str,
    week: int,
    day: int = 1,
    slot_idx: int = 1,
    seed: int = 2026,
    override: str = "auto",
) -> Dict[str, str]:
    """
    Selects a dynamic, context-sensitive posture from the heroine's 6 distinct postures,
    rotating naturally by venue, daily Canadian weather, slot, and turn—or honoring manual UI override.
    """
    postures = CHARACTER_POSTURES[cid]
    by_id = {p["id"]: p for p in postures}

    if override and override != "auto" and override in by_id:
        return dict(by_id[override])

    weather = get_daily_canadian_weather(week, day, seed)
    d_step = int(char_state.get("dialogue_step", 0))

    if location_id in ("campus_ice_rink", "cabane_a_sucre", "maple_harvest_market") or (
        location_id == "founders_quad" and weather["high_c"] <= 4
    ):
        outdoor_pool = ["outdoor_winter", "standing_poise", "forward_lean"]
        pick_id = outdoor_pool[(week + day + slot_idx + d_step + ord(cid[0])) % len(outdoor_pool)]
        return dict(by_id.get(pick_id, postures[0]))

    if location_id in ("gilded_finch", "holiday_hearth_lounge", "lantern_dice"):
        indoor_pool = ["counter_perch", "booth_lounge", "forward_lean", "side_cross", "standing_poise"]
    else:
        indoor_pool = ["standing_poise", "side_cross", "booth_lounge", "forward_lean", "outdoor_winter"]

    idx = (int(week) * 5 + int(day) * 3 + int(slot_idx) * 2 + d_step + sum(ord(c) for c in cid)) % len(indoor_pool)
    pick_id = indoor_pool[idx]
    return dict(by_id.get(pick_id, postures[0]))


def evaluate_wardrobe_malfunction(
    cid: str,
    outfit: str,
    outfit_key: str,
    metrics: Dict[str, Any],
    posture: Dict[str, str],
) -> Dict[str, Any]:
    """
    Computes a structured 0–4 Wardrobe Malfunction Alert tailored to:
      1. Exact garment fasteners in the active outfit (80-outfit aware)
      2. Active posture stress zone (bust, waist, hips, midriff, zipper)
      3. Bloat-Only vs. 24/7 Permanent Gain vs. Permanent Gain + Active Feast Bloat.
    """
    spec = CHARACTERS[cid]
    fname = spec["name"].split()[0]
    stage = metrics["stage"]
    bvg = metrics["bloat_vs_gain_state"]
    bloat_cm = metrics["bloat_waist_cm"]
    fill_pct = metrics["stomach_fill_pct"]
    zone = posture.get("stress_zone", "waist")
    fasteners = _detect_garment_fasteners(outfit)
    top_f = fasteners["top_fastener"]
    bot_f = fasteners["bottom_fastener"]

    cover_prop = {
        "delphine": "her structured leather planner and cashmere cuff",
        "nessa": "her open psychology binder",
        "ione": "her slung Caldemere athletics bag",
        "maelys": "her structured designer handbag",
        "elowen": "her oversized Art History sketchbook",
        "yselle": "her color-coded constitutional brief folder",
        "saskia": "her thick astrophysics star-chart binder",
        "leonie": "her glowing event-planning tablet",
    }[cid]

    if bvg == "baseline_clean":
        severity = 0
    elif bvg == "bloat_only":
        if fill_pct >= 112 or bloat_cm >= 6.0:
            severity = 3
        elif fill_pct >= 75 or bloat_cm >= 3.2:
            severity = 2
        else:
            severity = 1
    else:
        if stage >= 5 or (stage >= 4 and (fill_pct >= 90 or bloat_cm >= 3.5)) or (stage >= 3 and fill_pct >= 120):
            severity = 4
        elif stage == 4 or (stage == 3 and bloat_cm >= 1.5) or (stage == 2 and fill_pct >= 105):
            severity = 3
        elif stage in (2, 3):
            severity = 2
        else:
            severity = 1 if bloat_cm < 3.0 else 2

    if severity == 0:
        return {
            "severity": 0,
            "tier_badge": "🟢 Fit Check: Tailored Ease (No Malfunction)",
            "css_class": "malfunction-tier-0",
            "cause_tag": "Unbloated Baseline",
            "headline": "Zero seam strain — clean, comfortable drape in this posture",
            "detail": (
                f"In her *{posture['label'].lower()}* pose, {fname}'s {top_f} and {bot_f} lie flat and unstrained "
                f"with effortless breathing room."
            ),
            "inline_prose": "",
        }

    if bvg == "bloat_only":
        cause_tag = "🎈 Bloat-Only Waistband Malfunction (Trim Everywhere Else)"
        if severity == 1:
            detail = (
                f"Her face, shoulders, and hips stay completely trim, yet her *{posture['label'].lower()}* posture presses "
                f"+{bloat_cm:.1f} cm of warm post-treat tummy fullness against her {bot_f}, forcing a discreet two-finger ease."
            )
            inline = f"discreetly eases her {bot_f} half an inch over her warm, temporarily rounded tummy"
        elif severity == 2:
            detail = (
                f"**Temporary Food-Baby Pinch:** While her hips and sleeves remain completely loose, +{bloat_cm:.1f} cm of "
                f"fresh stomach bloat makes her {bot_f} bite snugly into her middle and pulls a taut horizontal crease across "
                f"her lower {top_f} whenever she shifts in this pose!"
            )
            inline = (
                f"quietly unfastens the lowest fastener of her {top_f} under the table as her temporarily bloated tummy "
                f"strains her {bot_f}"
            )
        else:
            detail = (
                f"**Over-Limit Feast Waistband Pop (Bloat-Only!):** Stuffed to **{fill_pct:.0f}% capacity**, her taut, dome-round "
                f"food baby overwhelms her {bot_f}—forcing the top hook/button open beneath {cover_prop} even though her "
                f"arms, cheeks, and hips haven't gained permanent fat yet!"
            )
            inline = (
                f"hastily shields her lap with {cover_prop} after her stuffed post-feast belly pops the top clasp of her "
                f"{bot_f} wide open"
            )
        badge = (
            "🟡 Minor Waistband Pinch (Bloat-Only)"
            if severity == 1
            else ("🟠 Active Button/Waistband Strain (Bloat-Only)" if severity == 2 else "🔴 Popped Waistband Clasp! (Over-Limit Bloat)")
        )
        return {
            "severity": severity,
            "tier_badge": badge,
            "css_class": f"malfunction-tier-{severity}",
            "cause_tag": cause_tag,
            "headline": f"Posture stresses {bot_f} over +{bloat_cm:.1f} cm temporary stomach fullness",
            "detail": detail,
            "inline_prose": inline,
        }

    is_stacked = bvg == "gain_plus_bloat"
    cause_tag = (
        "🔥 Permanent Curves + Active Feast Bloat Malfunction"
        if is_stacked
        else "👗 24/7 Permanent-Curve Wardrobe Malfunction (Zero Active Bloat!)"
    )

    if severity == 1:
        detail = (
            f"Even with +{metrics['true_gain_kg']:.1f} kg of real tissue softening her frame, her *{posture['label'].lower()}* "
            f"pose pulls a subtle, permanent snugness across her {bot_f} and {top_f} that never vanished overnight."
        )
        inline = f"subtly tugs at her {top_f} where lasting new softness fills out the seam"
        badge = "🟡 Subtle Seam Tug (Permanent Softness)"

    elif severity == 2:
        if zone in ("bust", "midriff"):
            detail = (
                f"**Gapping Fasteners & Riding Hem:** In her *{posture['label'].lower()}* posture, her permanently fuller "
                f"{metrics['bust_cm']:.0f} cm bust and softened waist pull a visible diamond peek-gap between her {top_f} "
                f"while the hem keeps creeping upward!"
            )
            inline = f"tugs her riding-up hem down while a telltale diamond gap peeks open between her {top_f}"
        else:
            detail = (
                f"**Drum-Tight Hip & Waistband Pinch:** Sitting at **{metrics['fit_status'].lower()}**, her *{posture['label'].lower()}* "
                f"angle stretches her {bot_f} drum-tight across her {metrics['hips_cm']:.0f} cm hips and indents her plush middle."
            )
            inline = f"smooths her palms self-consciously over her drum-tight hips as her {bot_f} indents her softened waist"
        badge = "🟠 Wardrobe Malfunction: Gapping Buttons & Riding Hem"

    elif severity == 3:
        if zone == "zipper":
            detail = (
                f"**Snagged Zipper & Refusing Lapels:** Standing in her *{posture['label'].lower()}* pose, the slider on her "
                f"{top_f} snags stubbornly halfway up her plush {metrics['waist_cm']:.0f} cm midsection and fuller chest, "
                f"while her {bot_f} hugs every heavy curve with zero slack left!"
            )
            inline = (
                f"pauses crimson-faced when her {top_f} snags halfway up her plush curves, leaving it 'casually' half-open "
                f"while her {bot_f} strains tight"
            )
        elif zone in ("bust", "midriff"):
            detail = (
                f"**Straining Bodice Gap & Exposed Soft Waist Roll:** Leaning in her *{posture['label'].lower()}* pose makes "
                f"her {top_f} pull tautly apart into open diamond gaps across her {metrics['bust_cm']:.0f} cm bust and exposes "
                f"a warm crescent of soft plush tummy above her pinching {bot_f}!"
            )
            inline = (
                f"angles {cover_prop} across her chest and middle as her {top_f} gap visibly open and a soft roll of plush "
                f"waist peeks past her riding-up hem"
            )
        else:
            detail = (
                f"**Secretly Unhooked Waistband Under Cover:** Her *{posture['label'].lower()}* pose puts too much pressure "
                f"on her **{metrics['hips_cm']:.0f} cm hips** and **{metrics['waist_cm']:.1f} cm waist**—forcing her to secretly "
                f"unhook the top clasp of her {bot_f} behind {cover_prop} before the thread gives out!"
            )
            inline = (
                f"uses {cover_prop} as strategic cover while secretly unhooking the straining top clasp of her {bot_f} "
                f"over her plush lap"
            )
        badge = "🔴 Active Wardrobe Malfunction: Snagged Zip / Unhooked Clasp!"

    else:
        heavy_desc = (
            f"sumptuously massive {metrics['true_weight_kg']:.1f} kg (+{metrics['true_gain_kg']:.1f} kg)"
            if stage >= 9
            else (
                f"lavishly heavy {metrics['true_weight_kg']:.1f} kg (+{metrics['true_gain_kg']:.1f} kg)"
                if stage >= 7
                else f"luxuriantly plump {metrics['true_weight_kg']:.1f} kg (+{metrics['true_gain_kg']:.1f} kg)"
            )
        )
        stack_phrase = (
            f"stacking +{metrics['total_bloat_kg']:.2f} kg of fresh treat fullness ({fill_pct:.0f}% stomach fill) right onto "
            f"her {heavy_desc} permanent curves"
            if is_stacked
            else f"even on a 100% settled, unbloated stomach at a {heavy_desc}"
        )
        gap_extent = "nearly half a foot" if stage >= 8 else ("several wide inches" if stage >= 6 else "several inches")
        split_extent = "over an inch" if stage >= 8 else "half an inch"
        if zone in ("bust", "midriff"):
            detail = (
                f"**CRITICAL BUTTON POP & MIDRIFF PEEK:** While *{posture['label'].lower()}* ({stack_phrase}), the strained "
                f"center fastener of her {top_f} finally pops clean loose with a tiny *ping*—exposing a plush crescent of soft "
                f"underlayer and pillowy tummy rolls as she scrambles to press {cover_prop} over her front!"
            )
            inline = (
                f"freezes with burning cheeks as a strained fastener on her {top_f} pops loose with a tiny *ping*, hurriedly "
                f"clutching {cover_prop} against her plush front to hide the gap"
            )
        elif zone == "zipper":
            detail = (
                f"**CRITICAL SIDE-SEAM & ZIPPER FAILURE:** In her *{posture['label'].lower()}* stance ({stack_phrase}), her "
                f"{top_f} refuses to close by {gap_extent} across her {metrics['bust_cm']:.0f} cm chest and an ominous *rrrip* "
                f"of stretched lining thread at her {metrics['hips_cm']:.0f} cm hip forces an emergency coat/scarf cover-up!"
            )
            inline = (
                f"winces at a tiny *rrrip* of inner lining stitches along her {bot_f} while her {top_f} refuses to close by "
                f"{gap_extent}, draping {cover_prop} defensively at her hip"
            )
        else:
            detail = (
                f"**CRITICAL WAISTBAND HOOK POP & SEAM SPLIT:** Shifting into *{posture['label'].lower()}* ({stack_phrase}) "
                f"pushes her {metrics['hips_cm']:.0f} cm hips and {metrics['waist_cm']:.1f} cm soft belly past her garment's "
                f"breaking point—popping the top hook of her {bot_f} and splitting {split_extent} of side-lining stitching "
                f"beneath {cover_prop}!"
            )
            inline = (
                f"lets out a tiny, mortified gasp as the top hook of her {bot_f} gives way against her soft, heavy lap and "
                f"her {top_f} strain for dear life behind {cover_prop}"
            )
        badge = (
            "🚨 ULTRA-HEAVY WARDROBE OVERLOAD (+50+ kg): Multiple Popped Fasteners!"
            if stage >= 9
            else "🚨 CRITICAL WARDROBE MALFUNCTION: Popped Button / Split Seam!"
        )

    return {
        "severity": severity,
        "tier_badge": badge,
        "css_class": f"malfunction-tier-{severity}",
        "cause_tag": cause_tag,
        "headline": f"{posture['label']} stresses {top_f} & {bot_f}",
        "detail": detail,
        "inline_prose": inline,
    }


CHARACTER_SLICE_OF_LIFE: Dict[str, Dict[str, Any]] = {
    "delphine": {
        "idle_habit": (
            "drapes one manicured hand along the counter edge, sweeping her long champagne-blonde hair over one shoulder "
            "while angling her chin to catch the warm café pendant light"
        ),
        "eating_habit": (
            "breaks off what she swears will be 'just one polite sliver' with a tiny pastry fork, only for her eyelids to flutter "
            "at the brown-butter richness until she absentmindedly clears the entire porcelain plate"
        ),
        "micro_early": "gracefully perches on the high wooden stool, crossing her ankles with practiced poise",
        "micro_bloat_only": (
            "slips two manicured fingers discreetly beneath her waistband or sweater tie to ease it half an inch looser "
            "over her warm, temporarily full stomach while keeping her trim shoulders poised"
        ),
        "micro_mid": (
            "subtly smooths her palms down her permanently fuller tweed hips whenever she stands and shifts her wrap sweater "
            "to disguise how snugly the waistband indents her softened middle"
        ),
        "micro_late": (
            "takes a careful breath before sitting so her straining pearl blouse buttons hold together, tugging her riding-up "
            "skirt hem down over her plush thighs while maintaining a regal, chin-up expression"
        ),
    },
    "nessa": {
        "idle_habit": (
            "slouches comfortably into a sunlit wooden corner booth with her psychology reader propped against the napkin dispenser, "
            "resting her chin in her palm with a slow, knowing grin"
        ),
        "eating_habit": (
            "dunks torn pieces of warm brioche straight into her steamed cream foam like cinema popcorn while people-watching"
        ),
        "micro_early": "tucks one ankle boot beneath her knee on the cushioned bench with effortless, cozy ease",
        "micro_bloat_only": (
            "lets out a contented, full-bellied sigh and slips the bottom button of her cardigan free over her warm, round post-brioche "
            "tummy swell while her jeans still sit comfortably loose across her hips and thighs"
        ),
        "micro_mid": (
            "hooks a thumb casually into her corduroy waistband to give herself an extra centimeter of breathing room over her "
            "permanently softer middle, tugging her ribbed sweater cuffs over her wrists"
        ),
        "micro_late": (
            "uses her open psychology binder on her lap as strategic cover while secretly popping the top button of her tight "
            "skirt under the table, sighing with cozy relief as her plush belly settles against the ribbed knit"
        ),
    },
    "ione": {
        "idle_habit": (
            "rolls her shoulders back with loose, post-workout energy, resting both forearms right on the espresso bar and "
            "drumming her sneakers happily against the footrest"
        ),
        "eating_habit": (
            "takes unabashed, hearty bites of warm pastry between big gulps of sweet breve latte, licking salted caramel "
            "from her thumb with a bright, unbothered grin"
        ),
        "micro_early": "leans into the counter with easy athletic balance, her jacket hanging unzipped and relaxed",
        "micro_bloat_only": (
            "pats her taut, round post-scone food baby under her fitted white tee with an amused laugh while her toned shoulders "
            "and athletic jeans remain completely relaxed through the hips"
        ),
        "micro_mid": (
            "tugs the hem of her fitted athletic tee back down after every stretch when it creeps up to expose a permanently soft, "
            "smooth curve around her waist"
        ),
        "micro_late": (
            "tries to zip her Caldemere track jacket halfway up, pauses when the slider snags snugly against her plush stomach "
            "and fuller chest, and casually leaves it open as if she just felt warm"
        ),
    },
    "maelys": {
        "idle_habit": (
            "sits upright at a window table with feline stillness, turning a silver ring around her finger while observing "
            "every reflection in the café glass with cool gray eyes"
        ),
        "eating_habit": (
            "uses a demitasse spoon to scoop thick whipped cream and dark chocolate ganache in slow, velvety mouthfuls "
            "while pretending she barely touches sweets"
        ),
        "micro_early": "crosses one slender leg smoothly over the other without disturbing a single fold of dark fabric",
        "micro_bloat_only": (
            "exhales a silent, measured breath and shifts her high-waisted waistband a millimeter higher where rich dark ganache "
            "has warmed and slightly rounded her otherwise flat stomach"
        ),
        "micro_mid": (
            "glides two fingers along the rib-knit seam at her waist where the dark mock-neck clings far more intimately "
            "to her permanently rounder hips and bust than it did last month"
        ),
        "micro_late": (
            "shifts slowly in the wooden chair as her tailored waistband pinches her plush midsection, angling her designer "
            "handbag onto her lap to mask how drum-tight the dark fabric stretches across her hips"
        ),
    },
    "elowen": {
        "idle_habit": (
            "swings her legs cheerfully from a counter stool, snapping phone photos of the foam animal art from three angles "
            "while her satin hair ribbon bobs with every animated gesture"
        ),
        "eating_habit": (
            "happily spoons extra whipped cream straight onto her pastries, getting a tiny smudge of vanilla foam on the tip "
            "of her nose before giggling and asking what test-batch treat came out of the oven next"
        ),
        "micro_early": "bounces lightly on her toes beside the pastry display case, her pleated skirt swishing freely",
        "micro_bloat_only": (
            "thoughtfully twiddles and unfastens the bottom button of her cardigan over her warm, tart-filled tummy "
            "while her pleated skirt still swishes easily around her petite hips"
        ),
        "micro_mid": (
            "pauses mid-giggle to tug her cozy cream cable-knit sweater down over her pleated skirt waistband after noticing "
            "the tartan pleats fanning noticeably wider across her permanently rounder hips"
        ),
        "micro_late": (
            "presses both hands to her rosy, fuller cheeks when she laughs, shifting on the stool as her knee-high socks "
            "indent her soft calves and her snug tartan waistband hugs a distinctly plump little tummy"
        ),
    },
    "yselle": {
        "idle_habit": (
            "arranges her fountain pen, color-coded debate index cards, and saucer at precise ninety-degree angles, sitting "
            "with ruler-straight posture as her waist-length silver hair pools neatly behind her chair"
        ),
        "eating_habit": (
            "cuts custard puffs and tarts into geometric quarters, eating every single piece methodically without breaking eye "
            "contact with her constitutional brief—and unconsciously reaching for a second plate when it's empty"
        ),
        "micro_early": "folds her hands neatly over her tailored waistcoat without a crease out of place",
        "micro_bloat_only": (
            "maintains immaculate posture even as the lowest button of her plum waistcoat pulls subtly over a warm, temporary "
            "post-chouquette fullness while her slender shoulders and skirt remain crisp"
        ),
        "micro_mid": (
            "clears her throat softly and adjusts her double-breasted waistcoat lapels when a sharp inhale pulls a small, "
            "taut gap between the buttons over her fuller bust and permanently softened waist"
        ),
        "micro_late": (
            "quietly unfastens the bottom button of her structured blazer before sitting so it won't pull visibly across "
            "her rounded stomach, smoothing her tight skirt down her fuller thighs with austere dignity"
        ),
    },
    "saskia": {
        "idle_habit": (
            "curls up in the quietest lamp-lit nook beside the counter with star charts spread across the table, nudging her "
            "thin-framed glasses up her nose while her midnight-blue side braid rests over her shoulder"
        ),
        "eating_habit": (
            "reaches blindly with her left hand toward whatever warm pastry plate is near her elbow while scribbling equations "
            "with her right, blinking in shy surprise whenever her fingers touch an empty crumb-dusted saucer"
        ),
        "micro_early": "pulls her oversized sweater sleeves halfway over her hands in a shy, cozy cocoon",
        "micro_bloat_only": (
            "blinks down shyly and rests one sleeve-covered palm over her warm, round post-mocha tummy beneath her loose cardigan, "
            "her petite frame otherwise completely unchanged"
        ),
        "micro_mid": (
            "rests her heavy astrophysics binder comfortably against a noticeably softer, rounder lap, blinking vaguely "
            "at how her once-baggy cardigan now drapes snugly across her fuller chest and hips"
        ),
        "micro_late": (
            "tugs distractedly at the front of her constellation cardigan when the buttons strain over her plump tummy, "
            "her soft cheeks flushing warm pink as she shifts her cushioned hips deeper into the armchair"
        ),
    },
    "leonie": {
        "idle_habit": (
            "balances her event-planning tablet on one palm while scrolling venue budgets at high speed, her dark emerald "
            "ponytail flicking briskly whenever she checks the wall clock"
        ),
        "eating_habit": (
            "takes distracted, stress-fueled bites of warm cinnamon brioche while muttering about floral invoices, finishing "
            "a high-calorie pastry in ninety seconds flat without even registering she ate it"
        ),
        "micro_early": "pivots crisply on her low heels with clipboard tucked neatly against her tailored jacket",
        "micro_bloat_only": (
            "lets out a quick breath and shifts her high-waisted trouser waistband where a hastily eaten brioche and breve "
            "sit warmly heavy in her stomach while her tailored blazer shoulders stay crisp"
        ),
        "micro_mid": (
            "exhales a sharp sigh and tugs her tucked silk blouse back down where it keeps riding out of the snug waistband "
            "of her high-waisted pencil skirt"
        ),
        "micro_late": (
            "holds her tablet strategically over her midsection as her structured jacket lapels refuse to meet across her "
            "fuller bust and her pencil skirt hugs every heavy curve of her hips with zero slack left"
        ),
    },
}


def get_wardrobe_category(location_id: str, week: int, day: int = 1, seed: int = 2026, cid: str = "delphine") -> str:
    """Chooses which diversified outfit key a character wears in the current location/week/day."""
    key, _, _ = select_character_outfit(cid, location_id, week, day=day, seed=seed, override="auto")
    return key


def get_character_micro_action(cid: str, stage: int, bloat_level: int = 0) -> Dict[str, str]:
    """Returns character-specific idle, eating, and clothing micro-actions distinguishing bloat-only vs. permanent stages."""
    sol = CHARACTER_SLICE_OF_LIFE[cid]
    if stage == 0:
        fit_action = sol["micro_bloat_only"] if bloat_level >= 1 else sol["micro_early"]
    elif stage in (1, 2):
        fit_action = sol["micro_mid"]
    else:
        fit_action = sol["micro_late"]
    return {
        "idle_habit": sol["idle_habit"],
        "eating_habit": sol["eating_habit"],
        "fit_action": fit_action,
    }


def describe_female_character(
    char_state: Dict[str, Any],
    location_id: str,
    week: int,
    day: int = 1,
    slot_idx: int = 1,
    seed: int = 2026,
    wardrobe_override: str = "auto",
    posture_override: str = "auto",
) -> Dict[str, Any]:
    """
    Generates physical, Body Fat %, diversified 10-outfit wardrobe, dynamic posture (6 per girl),
    highlighted Wardrobe Malfunction (Tiers 0–4), and speech-pattern-authentic denial line.
    """
    cid = char_state["id"]
    spec = CHARACTERS[cid]
    metrics = get_character_metrics(char_state)
    stage = metrics["stage"]
    bloat_lvl = metrics["bloat_level"]
    bvg = metrics["bloat_vs_gain_state"]

    outfit_key, outfit_label, outfit = select_character_outfit(
        cid=cid,
        location_id=location_id,
        week=week,
        day=day,
        seed=seed,
        override=wardrobe_override,
    )
    posture = select_character_posture(
        cid=cid,
        char_state=char_state,
        location_id=location_id,
        week=week,
        day=day,
        slot_idx=slot_idx,
        seed=seed,
        override=posture_override,
    )
    malfunction = evaluate_wardrobe_malfunction(
        cid=cid,
        outfit=outfit,
        outfit_key=outfit_key,
        metrics=metrics,
        posture=posture,
    )
    base_sol = get_character_micro_action(cid, stage, bloat_lvl)
    live_fit_action = malfunction["inline_prose"] if malfunction["inline_prose"] else base_sol["fit_action"]
    sol = {
        "idle_habit": posture["prose"],
        "eating_habit": base_sol["eating_habit"],
        "fit_action": live_fit_action,
    }

    bf_str = f"{metrics['body_fat_pct']:.1f}% body fat"
    bf_delta_str = f"{metrics['delta_bf_pct']:+.1f}% BF"
    header_prose = (
        f"**{spec['name']}** ({spec['age']}, {spec['major']}) catches the light with {spec['hair']} and {spec['eyes']}."
    )

    hang_note = ""
    if metrics.get("satiety_hangover", 0.0) >= 0.52 and metrics["stomach_bloat_kg"] < 0.08:
        hang_note = f" *(Post-feast satiety hangover: only {metrics['appetite_readiness_pct']}% hungry after pushing past her limit!)*"
    elif metrics.get("satiety_hangover", 0.0) >= 0.16 and metrics["stomach_bloat_kg"] < 0.08:
        hang_note = f" *(Lingering post-feast fullness: appetite reduced to {metrics['appetite_readiness_pct']}%.)*"

    if bvg == "baseline_clean":
        faded_note = (
            f" *(+{metrics['last_bloat_faded_kg']:.2f} kg of earlier meal bloat has digested away"
            + (
                f", leaving +{metrics['last_bloat_converted_kg']:.2f} kg as real tissue)*"
                if metrics["last_bloat_converted_kg"] >= 0.02
                else " cleanly back to flat)*"
            )
            if metrics["last_bloat_faded_kg"] >= 0.12
            else ""
        )
        physique_prose = (
            f"At a true baseline weight of {metrics['true_weight_kg']:.1f} kg ({metrics['true_weight_lbs']:.1f} lbs, {bf_str}), "
            f"she retains {spec['base_build']}—her cheekbones, arms, and "
            f"{metrics['bust_cm']:.0f}-{metrics['resting_waist_cm']:.0f}-{metrics['hips_cm']:.0f} cm resting proportions "
            f"completely unchanged beneath {spec['skin']}."
        )
        fit_prose = (
            f"Wearing {outfit}, the fabric drapes cleanly with effortless breathing room and a flat, unbloated "
            f"{metrics['waist_cm']:.1f} cm waist.{faded_note}{hang_note}"
        )

    elif bvg == "bloat_only":
        physique_prose = (
            f"At a true baseline weight of {metrics['true_weight_kg']:.1f} kg ({metrics['true_weight_lbs']:.1f} lbs, {bf_str}), "
            f"she retains {spec['base_build']}—her cheekbones, arms, and "
            f"{metrics['bust_cm']:.0f}-{metrics['resting_waist_cm']:.0f}-{metrics['hips_cm']:.0f} cm resting proportions "
            f"completely unchanged beneath {spec['skin']}."
        )
        cap_clause = (
            f" — packing her stomach to **{metrics['stomach_bloat_kg']:.2f} / {metrics['stomach_capacity_kg']:.2f} kg "
            f"({metrics['stomach_fill_pct']:.0f}% capacity)**"
            if metrics["stomach_fill_pct"] >= 95.0
            else f" ({metrics['stomach_fill_pct']:.0f}% of her {metrics['stomach_capacity_kg']:.2f} kg stomach capacity)"
        )
        conv_clause = (
            f", set to synthesize **~+{metrics['pending_tissue_kg']:.2f} kg** of lasting curves as those calories digest"
            if metrics.get("pending_tissue_kg", 0.0) >= 0.05
            else " while only net surplus calories convert into lasting tissue"
        )
        bloat_detail = (
            f"+{metrics['stomach_bloat_kg']:.2f} kg of digesting food/drink (~{char_state['current_meal_kcal']:.0f} kcal in her stomach{cap_clause}) "
            f"and +{metrics['glycogen_water_kg']:.2f} kg of carb water"
            if metrics["stomach_bloat_kg"] >= 0.05
            else f"+{metrics['glycogen_water_kg']:.2f} kg of lingering holiday/carb water puffiness on an empty stomach (draining away over the next few hours)"
        )
        fit_prose = (
            f"**Temporary Bloat Only:** Although she hasn't gained real body fat yet, {bloat_detail} has temporarily "
            f"distended her waist from {metrics['resting_waist_cm']:.1f} cm out to **{metrics['waist_cm']:.1f} cm "
            f"(+{metrics['bloat_waist_cm']:.1f} cm bloat)**. Wearing {outfit}, it still fits her trim hips and shoulders cleanly, "
            f"yet feels {metrics['fit_status'].lower()} right across her warm, rounded post-pastry tummy—most of that physical volume "
            f"will fade away as water/digestion{conv_clause}."
        )

    else:
        gain_pattern = spec.get("gain_pattern_prose", "")
        gain_sentence = (
            f" {gain_pattern[0].upper()}{gain_pattern[1:]}."
            if gain_pattern
            else ""
        )
        thigh_note = f" ({metrics['thigh_cm']:.0f} cm thighs)"
        if stage <= 1:
            physique_prose = (
                f"At a permanent tissue weight of {metrics['true_weight_kg']:.1f} kg ({metrics['true_weight_lbs']:.1f} lbs, "
                f"+{metrics['true_gain_kg']:.1f} kg real tissue | {bf_str}, {bf_delta_str}), a subtle, lasting seasonal softness has "
                f"rounded her cheeks, hips, and {metrics['bust_cm']:.0f}-{metrics['resting_waist_cm']:.0f}-{metrics['hips_cm']:.0f} cm "
                f"empty-stomach silhouette{thigh_note}.{gain_sentence}"
            )
        elif stage == 2:
            physique_prose = (
                f"Tipping a permanent {metrics['true_weight_kg']:.1f} kg ({metrics['true_weight_lbs']:.1f} lbs, "
                f"+{metrics['true_gain_kg']:.1f} kg real tissue | {bf_str}, {bf_delta_str}), weeks of Gilded Finch surpluses have "
                f"given her permanently rounder cheeks, fuller thighs, and lush "
                f"{metrics['bust_cm']:.0f}-{metrics['resting_waist_cm']:.0f}-{metrics['hips_cm']:.0f} cm resting curves{thigh_note} that stay "
                f"with her even first thing in the morning.{gain_sentence}"
            )
        elif stage == 3:
            physique_prose = (
                f"At {metrics['true_weight_kg']:.1f} kg of true permanent mass ({metrics['true_weight_lbs']:.1f} lbs, "
                f"+{metrics['true_gain_kg']:.1f} kg real tissue | {bf_str}, {bf_delta_str}), her frame has blossomed into "
                f"top-to-bottom softness ({metrics['bust_cm']:.0f}-{metrics['resting_waist_cm']:.0f}-{metrics['hips_cm']:.0f} cm resting{thigh_note})—plump "
                f"cheeks, cushioned upper arms, generous hips, and a permanent soft tummy.{gain_sentence}"
            )
        elif stage == 4:
            physique_prose = (
                f"Carrying {metrics['true_weight_kg']:.1f} kg of permanent chubby-curvy fullness ({metrics['true_weight_lbs']:.1f} lbs, "
                f"+{metrics['true_gain_kg']:.1f} kg real tissue | {bf_str}, {bf_delta_str}), her resting proportions stand at "
                f"{metrics['bust_cm']:.0f}-{metrics['resting_waist_cm']:.0f}-{metrics['hips_cm']:.0f} cm{thigh_note} with a soft double-curve under "
                f"her chin and pillowy waist rolls even before breakfast.{gain_sentence}"
            )
        elif stage == 5:
            physique_prose = (
                f"Now at a luxuriantly plump {metrics['true_weight_kg']:.1f} kg of permanent tissue ({metrics['true_weight_lbs']:.1f} lbs, "
                f"+{metrics['true_gain_kg']:.1f} kg real tissue | {bf_str}, {bf_delta_str}), her "
                f"{metrics['bust_cm']:.0f}-{metrics['resting_waist_cm']:.0f}-{metrics['hips_cm']:.0f} cm curves{thigh_note}, rosy round cheeks, "
                f"and soft rounded belly rest permanently against her lap 24/7.{gain_sentence}"
            )
        elif stage == 6:
            physique_prose = (
                f"Swelling to a deeply plump {metrics['true_weight_kg']:.1f} kg of permanent mass ({metrics['true_weight_lbs']:.1f} lbs, "
                f"+{metrics['true_gain_kg']:.1f} kg real tissue | {bf_str}, {bf_delta_str}), cushioned double-tiered waist rolls, "
                f"dimpled upper arms, wide {metrics['hips_cm']:.0f} cm hips, and a heavy, rounded belly fill out her "
                f"{metrics['bust_cm']:.0f}-{metrics['resting_waist_cm']:.0f}-{metrics['hips_cm']:.0f} cm silhouette{thigh_note} around the clock.{gain_sentence}"
            )
        elif stage == 7:
            physique_prose = (
                f"Weighing a heavily voluptuous {metrics['true_weight_kg']:.1f} kg of real permanent tissue ({metrics['true_weight_lbs']:.1f} lbs, "
                f"+{metrics['true_gain_kg']:.1f} kg real tissue | {bf_str}, {bf_delta_str}), her doughy-soft "
                f"{metrics['bust_cm']:.0f}-{metrics['resting_waist_cm']:.0f}-{metrics['hips_cm']:.0f} cm figure{thigh_note} sways warmly with every step—"
                f"full round cheeks framing a permanent soft under-chin curve while her plush belly drapes heavily across her lap.{gain_sentence}"
            )
        elif stage == 8:
            physique_prose = (
                f"Carrying a lavishly heavy, pillowy-round {metrics['true_weight_kg']:.1f} kg of permanent curves ({metrics['true_weight_lbs']:.1f} lbs, "
                f"+{metrics['true_gain_kg']:.1f} kg real tissue | {bf_str}, {bf_delta_str}), her expansive "
                f"{metrics['bust_cm']:.0f}-{metrics['resting_waist_cm']:.0f}-{metrics['hips_cm']:.0f} cm frame{thigh_note} features deeply cushioned shoulders, "
                f"thick plush thighs brushing together, and a broad, soft apron of permanent belly fullness even on an empty morning stomach.{gain_sentence}"
            )
        else:
            physique_prose = (
                f"At a sumptuously massive, ultra-plump {metrics['true_weight_kg']:.1f} kg of permanent tissue ({metrics['true_weight_lbs']:.1f} lbs, "
                f"+{metrics['true_gain_kg']:.1f} kg real tissue | {bf_str}, {bf_delta_str} — over +50 kg of lasting indulgence!), her "
                f"breathtakingly wide {metrics['bust_cm']:.0f}-{metrics['resting_waist_cm']:.0f}-{metrics['hips_cm']:.0f} cm curves{thigh_note}, "
                f"plush rosy cheeks, heavy bust, and deep, pillowy belly rolls dominate every booth and counter stool 24/7.{gain_sentence}"
            )

        if bvg == "actual_gain_unbloated":
            fit_prose = (
                f"**100% Permanent Curves (Zero Active Bloat):** Even on a settled, unbloated stomach (+{metrics['bloat_waist_cm']:.1f} cm bloat), "
                f"her {outfit} sits at **{metrics['resting_fit_status'].lower()}** across her fuller hips, chest, and "
                f"{metrics['resting_waist_cm']:.1f} cm waist—proving it isn't temporary coffee fullness anymore.{hang_note}"
            )
        else:
            cap_note = (
                f" (~{char_state['current_meal_kcal']:.0f} kcal filling her stomach to **{metrics['stomach_bloat_kg']:.2f} / "
                f"{metrics['stomach_capacity_kg']:.2f} kg [{metrics['stomach_fill_pct']:.0f}% capacity]**"
                + (
                    f", converting **~+{metrics['pending_tissue_kg']:.2f} kg** into real tissue as it digests)"
                    if metrics.get("pending_tissue_kg", 0.0) >= 0.05
                    else ")"
                )
                if metrics["stomach_bloat_kg"] >= 0.05
                else ""
            )
            fit_prose = (
                f"**Permanent Gain + Active Bloat:** On top of {outfit} already sitting at *{metrics['resting_fit_status'].lower()}* "
                f"on an empty stomach, +{metrics['total_bloat_kg']:.2f} kg of fresh treat bloat{cap_note} pushes her waist from "
                f"{metrics['resting_waist_cm']:.1f} cm out to **{metrics['waist_cm']:.1f} cm (+{metrics['bloat_waist_cm']:.1f} cm)**, "
                f"escalating her waistband to **{metrics['fit_status'].lower()}**!"
            )

    denial_line, denial_mode = generate_heroine_denial_quote(
        cid=cid,
        char_state=char_state,
        metrics=metrics,
        outfit=outfit,
        location_id=location_id,
        week=week,
    )
    voice_profile = HEROINE_SPEECH_PROFILES[cid]
    action_prose = f" Right now ({posture['label']}), she {posture['prose']}, and {live_fit_action}."

    return {
        "id": cid,
        "name": spec["name"],
        "emoji": spec["emoji"],
        "metrics": metrics,
        "outfit_key": outfit_key,
        "outfit_label": outfit_label,
        "outfit": outfit,
        "posture": posture,
        "wardrobe_malfunction": malfunction,
        "micro_actions": sol,
        "voice_short": voice_profile["voice_short"],
        "denial_mode": denial_mode,
        "full_description": f"{header_prose} {physique_prose} {fit_prose}{action_prose}",
        "denial_quote": denial_line,
    }
