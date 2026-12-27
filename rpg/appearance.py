"""
Dynamic multi-stage physical appearance, Body Fat %, clothing fit, slice-of-life micro-actions,
distinct heroine speech profiles (1–2 signature denial quotes + ~82% live improvisation),
post-feast satiety hangover vs. heavy-weight appetite cues,
and explicit visual distinction between TEMPORARY STOMACH BLOAT vs. ACTUAL PERMANENT WEIGHT GAIN.
"""

from typing import Dict, Any
from rpg.data import CHARACTERS
from rpg.metabolism import get_character_metrics
from rpg.heroine_speech import HEROINE_SPEECH_PROFILES, generate_heroine_denial_quote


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


def get_wardrobe_category(location_id: str, week: int) -> str:
    """Chooses which canonical outfit set a character wears in the current location/week."""
    if location_id == "valecourt_house" and week in (7, 11, 14, 32):
        return "formal"
    if location_id == "gilded_finch":
        return "cafe"
    if location_id == "lantern_dice":
        return "casual"
    return "campus"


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
) -> Dict[str, Any]:
    """Generates physical, Body Fat %, wardrobe, slice-of-life spotlight, and speech-pattern-authentic denial line."""
    cid = char_state["id"]
    spec = CHARACTERS[cid]
    metrics = get_character_metrics(char_state)
    stage = metrics["stage"]
    bloat_lvl = metrics["bloat_level"]
    bvg = metrics["bloat_vs_gain_state"]
    w_cat = get_wardrobe_category(location_id, week)
    outfit = spec["wardrobe"].get(w_cat, spec["wardrobe"]["campus"])
    sol = get_character_micro_action(cid, stage, bloat_lvl)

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
        if stage <= 1:
            physique_prose = (
                f"At a permanent tissue weight of {metrics['true_weight_kg']:.1f} kg ({metrics['true_weight_lbs']:.1f} lbs, "
                f"+{metrics['true_gain_kg']:.1f} kg real tissue | {bf_str}, {bf_delta_str}), a subtle, lasting autumn softness has "
                f"rounded her cheeks, hips, and {metrics['bust_cm']:.0f}-{metrics['resting_waist_cm']:.0f}-{metrics['hips_cm']:.0f} cm "
                f"empty-stomach silhouette."
            )
        elif stage == 2:
            physique_prose = (
                f"Tipping a permanent {metrics['true_weight_kg']:.1f} kg ({metrics['true_weight_lbs']:.1f} lbs, "
                f"+{metrics['true_gain_kg']:.1f} kg real tissue | {bf_str}, {bf_delta_str}), weeks of Gilded Finch surpluses have "
                f"given her permanently rounder cheeks, fuller thighs, and lush "
                f"{metrics['bust_cm']:.0f}-{metrics['resting_waist_cm']:.0f}-{metrics['hips_cm']:.0f} cm resting curves that stay "
                f"with her even first thing in the morning."
            )
        elif stage == 3:
            physique_prose = (
                f"At {metrics['true_weight_kg']:.1f} kg of true permanent mass ({metrics['true_weight_lbs']:.1f} lbs, "
                f"+{metrics['true_gain_kg']:.1f} kg real tissue | {bf_str}, {bf_delta_str}), her frame has blossomed into "
                f"top-to-bottom softness ({metrics['bust_cm']:.0f}-{metrics['resting_waist_cm']:.0f}-{metrics['hips_cm']:.0f} cm resting)—plump "
                f"cheeks, cushioned upper arms, generous hips, and a permanent soft tummy."
            )
        elif stage == 4:
            physique_prose = (
                f"Carrying {metrics['true_weight_kg']:.1f} kg of permanent chubby-curvy fullness ({metrics['true_weight_lbs']:.1f} lbs, "
                f"+{metrics['true_gain_kg']:.1f} kg real tissue | {bf_str}, {bf_delta_str}), her resting proportions stand at "
                f"{metrics['bust_cm']:.0f}-{metrics['resting_waist_cm']:.0f}-{metrics['hips_cm']:.0f} cm with a soft double-curve under "
                f"her chin and pillowy waist rolls even before breakfast."
            )
        else:
            physique_prose = (
                f"Now at a luxuriantly plump {metrics['true_weight_kg']:.1f} kg of permanent tissue ({metrics['true_weight_lbs']:.1f} lbs, "
                f"+{metrics['true_gain_kg']:.1f} kg real tissue | {bf_str}, {bf_delta_str}), her "
                f"{metrics['bust_cm']:.0f}-{metrics['resting_waist_cm']:.0f}-{metrics['hips_cm']:.0f} cm curves, rosy round cheeks, "
                f"and soft rounded belly rest permanently against her lap 24/7."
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
    action_prose = f" Right now, she {sol['idle_habit']}, and {sol['fit_action']}."

    return {
        "id": cid,
        "name": spec["name"],
        "emoji": spec["emoji"],
        "metrics": metrics,
        "outfit": outfit,
        "micro_actions": sol,
        "voice_short": voice_profile["voice_short"],
        "denial_mode": denial_mode,
        "full_description": f"{header_prose} {physique_prose} {fit_prose}{action_prose}",
        "denial_quote": denial_line,
    }
