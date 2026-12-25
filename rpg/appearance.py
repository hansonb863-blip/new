"""
Dynamic multi-stage physical appearance, Body Fat %, clothing fit, slice-of-life micro-actions,
and explicit visual distinction between TEMPORARY STOMACH BLOAT vs. ACTUAL PERMANENT WEIGHT GAIN.
"""

from typing import Dict, Any
from rpg.data import CHARACTERS
from rpg.metabolism import get_character_metrics


DENIAL_QUOTES: Dict[str, Dict[int, str]] = {
    "aristocratic_blame": {  # Delphine
        0: "\"Honestly, the posture in these café booths is dreadful, though naturally I still look immaculate.\"",
        1: "\"My dry cleaner clearly over-steamed this bouclé wool—or else espresso foam causes absurd afternoon bloating!\"",
        2: "\"I am *not* filling out permanently! High-waisted tweed is supposed to sit snugly, and steamed milk always puffs one up temporarily!\"",
        3: "\"Stop staring at my blouse buttons! It's merely lingering holiday water retention—and humid café air warping the silk!\"",
        4: "\"Whoever tailored this zipper used substandard thread! Even if it's morning and I haven't eaten yet, water bloat can obviously last three weeks!\"",
        5: "\"I—it's simply winter cashmere layering and horrible lighting! A Vauclair does *not* put on permanent weight from coffee foam!\"",
    },
    "psych_rationalizer": {  # Nessa
        0: "\"I'm only ordering a brioche so I have props while watching Della make a fool of herself.\"",
        1: "\"Fun psychology fact: warm lighting and a full cup of steamed milk create a temporary figure-ground illusion at the waist.\"",
        2: "\"Okay, these jeans were tumbled on high heat—and half of this snugness is literally just temporary pastry bloat anyway.\"",
        3: "\"Look, cortisol and late-November sodium cause prolonged water retention! Never mind that it's tight around my thighs too!\"",
        4: "\"I'm not getting chubby—I'm cultivating an approachable counselor presence! Why is this waistband tight BEFORE breakfast?!\"",
        5: "\"Fine, this booth feels narrower even on an empty stomach, which clearly means the café renovated the tables!\"",
    },
    "athlete_muscle_claim": {  # Ione
        0: "\"Good thing I ran drills earlier—means I can demolish two scones and sleep off the food baby by morning!\"",
        1: "\"Huh, jeans feel tight around the quads and glutes even before lunch. Must've really crushed leg day this month!\"",
        2: "\"It's called glycogen supercompensation, obviously! Kinesiology 101—intramuscular water makes everything look softer and fuller.\"",
        3: "\"Weird, my track jacket zipper's catching across my stomach before I've even eaten today... must be deep core hypertrophy!\"",
        4: "\"Okay, maybe off-season recovery mass doesn't flatten out overnight anymore, but athletes *need* winter reserves!\"",
        5: "\"Don't give me that innocent look, Leo! So it stayed on permanently—it's powerlifter momentum, not all those maple brioches!\"",
    },
    "european_sizing_snob": {  # Maëlys
        0: "\"Just an espresso—well, and perhaps that little bat-stenciled cream puff since you already plated it.\"",
        1: "\"Whole steamed milk causes tedious temporary fullness, and American detergents ruin fine rib-knit elasticity.\"",
        2: "\"How tiresome. Boutique designers have clearly cut their autumn skirts narrower across the hips this season.\"",
        3: "\"I assure you, darling, dark monochrome fabrics merely catch shadows—and café cocoa is notoriously high in sodium retention.\"",
        4: "\"This clasp is defective Milanese hardware. How could one still be 'bloated' at nine in the morning before ordering anything?!\"",
        5: "\"Say one word about how snug this velvet looks and I'll have The Caldemere Whisper preoccupied for a month. It's plush couture.\"",
    },
    "dorm_dryer_shrinkage": {  # Elowen
        0: "\"Ooh, my tummy's super full from that mocha and seal tart! Good thing food babies vanish by tomorrow morning!\"",
        1: "\"Ugh, the residence hall dryers are total monsters! My pleated skirt feels snug even *before* my afternoon pastry!\"",
        2: "\"Wait, why are my cheeks rosy and squishy in the morning mirror too? Must be chilly November wind puffing my face up!\"",
        3: "\"Big Sis tried to say you don't get 'pastry bloat' in your hips and cardigan sleeves! Clearly campus water shrinks wool!\"",
        4: "\"Whoa—okay, maybe my tummy stays soft and round even when I wake up hungry now, ratify that under 'cozy studio-art curves'!\"",
        5: "\"I'm not chubby, I'm just permanently Baroque-proportioned! We literally studied Rubens in Art History last week!\"",
    },
    "logical_fallacy_debater": {  # Yselle
        0: "\"A temporary post-meal gastric volume increase is transient physics, wholly distinct from adipose storage.\"",
        1: "\"Correlation is not causation. A tighter morning waistcoat button indicates wool contraction, not permanent fat gain.\"",
        2: "\"Premise one: carbohydrate glycogen binds three parts water. Conclusion: any perceived hip fullness is merely hydration variance.\"",
        3: "\"To suggest my trousers strain at nine a.m. due to actual weight gain commits a hasty generalization. The tailor mismeasured.\"",
        4: "\"I simply unbuttoned my blazer for diaphragm expansion! Temporary bloat can empirically persist across fiscal quarters!\"",
        5: "\"I refuse to concede this point! Even if this curvature no longer recedes overnight, my calorie math was unimpeachable!\"",
    },
    "absentminded_oversized_sweaters": {  # Saskia
        0: "\"Oh! Did I finish the whole basket of chouquettes? No wonder my stomach feels so warm and full right now...\"",
        1: "\"Hm? My skirt hook was snug when I got dressed this morning too... maybe I slept funny and retained water?\"",
        2: "\"These oversized sweaters used to hang loose before lunch... wait, when did my hips and lap get this soft permanently?\"",
        3: "\"Oh, um, I haven't even ordered a pastry yet today and my cardigan buttons are already pulling... did the knit shrink?\"",
        4: "\"Wait—how did my biggest observatory sweatshirt become form-fitting on an empty stomach?! Gravitational lensing?!\"",
        5: "\"I genuinely thought it was just cozy afternoon pastry fullness until none of my winter skirts zipped up this morning!\"",
    },
    "stress_posture_excuse": {  # Léonie
        0: "\"Whew, eating that brioche in ninety seconds gave me a bit of a full stomach—nothing a brisk venue walk won't settle.\"",
        1: "\"Sitting at budget meetings makes anyone's pencil skirt feel tight—plus catering coffee has way too much sodium bloat.\"",
        2: "\"Ugh, my blazer lapels won't lie flat even first thing in the morning. I must be tensing my upper back over invoices.\"",
        3: "\"This skirt vent isn't splitting from real weight—it's just stubborn post-banquet water retention... around my hips?!\"",
        4: "\"Why is this waistband pinching BEFORE I've even had my stress-brioche?! Stupid dry-clean-only poly-silk shrinking!\"",
        5: "\"Do *not* compare me to a well-fed winter marmot while I'm holding a clipboard! This pencil skirt was sewn wrong!\"",
    },
}


# Special acute-bloat-only denial lines when a girl is still Stage 0 (trim) but stuffed/bloated right after eating!
BLOAT_ONLY_QUOTES: Dict[str, str] = {
    "aristocratic_blame": "\"Wrap styles are *meant* to be eased half an inch after steamed whole milk, darling—it's elementary tailoring, not gluttony.\"",
    "psych_rationalizer": "\"Whew, okay, rich brioche plus a whole mug of breve definitely sits heavy for an hour—good thing temporary fullness isn't real weight.\"",
    "athlete_muscle_claim": "\"Man, that pastry-and-breve combo hits like a brick! Totally just a post-meal food baby though—I'll burn it right off by tomorrow.\"",
    "european_sizing_snob": "\"American baristas steam far too much air into whole milk; it creates the most inconvenient temporary waist pressure.\"",
    "dorm_dryer_shrinkage": "\"That's just my 'post-tart breathing button'! Everyone unbuttons the bottom of their cardigan after hot chocolate, it flattens right out by morning!\"",
    "logical_fallacy_debater": "\"Transient gastric distension from steamed cream has zero bearing on baseline body composition. It will equilibrate overnight.\"",
    "absentminded_oversized_sweaters": "\"Oh... my stomach feels awfully round and warm under my sweater all of a sudden. Did I really drink that whole white mocha already?\"",
    "stress_posture_excuse": "\"Ugh, drinking a heavy breve too fast while reading spreadsheets always makes my waistband feel tight for the afternoon.\"",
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
            "leans back into the booth cushion with a contented, full-bellied sigh, subtly shifting her corduroy waistband "
            "where today's warm brioche and cream press out beneath her sweater"
        ),
        "micro_mid": (
            "hooks a thumb casually into her corduroy waistband after realizing it hugs her permanently wider hips and softer "
            "waist even before her first pastry bite"
        ),
        "micro_late": (
            "uses her open psychology binder on her lap as strategic cover while secretly popping the top button of her tight "
            "skirt under the table, sighing with cozy relief as her soft belly settles against the ribbed knit"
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
            "pats her taut, food-filled stomach cheerfully under her fitted tee after demolishing a double order, completely "
            "confident the temporary fullness will vanish by morning drills"
        ),
        "micro_mid": (
            "tugs the hem of her fitted athletic tee back down after every stretch when it creeps up over a layer of real, "
            "lasting softness coating her waist and hips"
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
            "sits a touch straighter so her dark rib-knit top doesn't betray the slight, warm curve of a freshly finished "
            "ganache mocha sitting in her otherwise slender midsection"
        ),
        "micro_mid": (
            "glides two fingers along the rib-knit seam at her waist where the dark mock-neck clings permanently to her "
            "rounder hips and bust even on an empty stomach"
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
        "micro_early": "bounces lightly on her toes beside the pastry display case, her pleated tartan skirt swishing freely",
        "micro_bloat_only": (
            "thoughtfully twiddles and unfastens the bottom button of her cardigan over her warm, tart-filled tummy while "
            "her pleated skirt still swishes easily around her petite hips"
        ),
        "micro_mid": (
            "pauses mid-giggle to tug her cozy cable-knit sweater down after realizing her tartan pleats fan noticeably wider "
            "across her permanently rounder hips even first thing in the morning"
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
            "draws a measured breath as a rich serving of custard puffs creates a temporary snugness behind her lower "
            "waistcoat button while her tall frame remains otherwise trim"
        ),
        "micro_mid": (
            "clears her throat softly and adjusts her double-breasted waistcoat lapels when a sharp inhale pulls a taut gap "
            "over her permanently fuller bust and softened waist"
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
            "presses a surprised palm over her oversized sweater where a whole basket of warm pastries has left a round, "
            "sleepy food-baby fullness beneath the roomy knit"
        ),
        "micro_mid": (
            "rests her heavy astrophysics binder against a permanently softer, rounder lap, blinking vaguely at how her "
            "once-baggy cardigan now hugs her fuller chest and hips even before she orders anything"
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
            "exhales and subtly shifts her high-waisted trouser waistband where a hastily eaten brioche and breve sit heavy "
            "in her stomach, though her blazer and hips remain sleek"
        ),
        "micro_mid": (
            "tugs her tucked silk blouse back down where it keeps riding out of a pencil skirt that now hugs her permanently "
            "fuller hips and waist from morning till night"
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
    """
    Returns character-specific slice-of-life idle, eating, and body/clothing micro-actions,
    distinguishing Stage 0 + Temporary Bloat from true permanent Stage 1..5 weight gain!
    """
    sol = CHARACTER_SLICE_OF_LIFE[cid]
    if stage == 0 and bloat_level >= 1:
        fit_action = sol["micro_bloat_only"]
    elif stage == 0:
        fit_action = sol["micro_early"]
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
    """
    Generates a thorough physical, Body Fat %, wardrobe, and bloat-vs-actual-gain description + denial cue
    for a female character. Used in EVERY interaction for all present females.
    """
    cid = char_state["id"]
    spec = CHARACTERS[cid]
    metrics = get_character_metrics(char_state)
    stage = metrics["stage"]
    bloat_lvl = metrics["bloat_level"]
    bvg_state = metrics["bloat_vs_gain_state"]
    w_cat = get_wardrobe_category(location_id, week)
    outfit = spec["wardrobe"].get(w_cat, spec["wardrobe"]["campus"])
    sol = get_character_micro_action(cid, stage, bloat_lvl)

    bf_str = f"{metrics['body_fat_pct']:.1f}% body fat"
    bf_delta_str = f"{metrics['delta_bf_pct']:+.1f}% BF"

    # 1. Permanent True-Tissue Physique Prose (strictly driven by permanent fat/lean mass, never temporary bloat!)
    if stage == 0:
        physique_prose = (
            f"At a true baseline weight of {metrics['true_weight_kg']:.1f} kg ({metrics['true_weight_lbs']:.1f} lbs, {bf_str}), "
            f"she retains {spec['base_build']}—her cheekbones, arms, and {metrics['bust_cm']:.0f}-{metrics['resting_waist_cm']:.0f}-{metrics['hips_cm']:.0f} cm "
            f"resting proportions completely unchanged beneath {spec['skin']}."
        )
    elif stage == 1:
        physique_prose = (
            f"At a true permanent weight of {metrics['true_weight_kg']:.1f} kg ({metrics['true_weight_lbs']:.1f} lbs, "
            f"+{metrics['true_gain_kg']:.1f} kg real tissue | {bf_str}, {bf_delta_str}), genuine autumn softness has permanently "
            f"rounded out {spec['base_build']}: her cheeks carry a warm fullness and her empty-stomach curves hold steady at "
            f"{metrics['bust_cm']:.0f}-{metrics['resting_waist_cm']:.0f}-{metrics['hips_cm']:.0f} cm."
        )
    elif stage == 2:
        physique_prose = (
            f"Carrying {metrics['true_weight_kg']:.1f} kg of real, lasting body mass (+{metrics['true_gain_kg']:.1f} kg true gain | "
            f"{bf_str}, {bf_delta_str}), weeks of Gilded Finch surpluses have sculpted unmistakably plush, permanent curves "
            f"({metrics['bust_cm']:.0f}-{metrics['resting_waist_cm']:.0f}-{metrics['hips_cm']:.0f} cm resting)—softer around the jaw, "
            f"fuller through the bust and thighs, with a permanent gentle belly swell even before her first meal of the day."
        )
    elif stage == 3:
        physique_prose = (
            f"At {metrics['true_weight_kg']:.1f} kg of permanent tissue (+{metrics['true_gain_kg']:.1f} kg real gain | {bf_str}, {bf_delta_str}), "
            f"her figure has blossomed into an undeniable, top-to-bottom softness ({metrics['bust_cm']:.0f}-{metrics['resting_waist_cm']:.0f}-{metrics['hips_cm']:.0f} cm resting): "
            f"endearingly plump cheeks, cushioned shoulders and upper arms, generous heavy hips, and a lasting soft tummy that never recedes overnight."
        )
    elif stage == 4:
        physique_prose = (
            f"With a true empty-stomach weight of {metrics['true_weight_kg']:.1f} kg (+{metrics['true_gain_kg']:.1f} kg real adipose/lean gain | "
            f"{bf_str}, {bf_delta_str}), she possesses a lush, heavy, chubby-curvy figure ({metrics['bust_cm']:.0f}-{metrics['resting_waist_cm']:.0f}-{metrics['hips_cm']:.0f} cm resting), "
            f"complete with a soft chin curve, pillowy waist roll when seated, and full, swaying hips."
        )
    else:
        physique_prose = (
            f"Now at a true permanent {metrics['true_weight_kg']:.1f} kg (+{metrics['true_gain_kg']:.1f} kg transformation | {bf_str}, {bf_delta_str}), "
            f"she is openly, luxuriantly plump ({metrics['bust_cm']:.0f}-{metrics['resting_waist_cm']:.0f}-{metrics['hips_cm']:.0f} cm resting), "
            f"with rosy round cheeks, extravagantly full hips and bust, and a soft rounded belly resting against her lap even on an empty morning stomach."
        )

    # 2. Bloat vs. Actual Gain Wardrobe & Midsection Contrast Prose
    if bvg_state == "baseline_clean":
        bloat_and_fit_prose = (
            f"Wearing {outfit}, the fabric drapes cleanly with effortless breathing room and a flat, unbloated "
            f"{metrics['waist_cm']:.1f} cm waist."
        )
    elif bvg_state == "bloat_only":
        bloat_and_fit_prose = (
            f"**Temporary Bloat Only:** Although she hasn't gained real body fat yet, +{metrics['total_bloat_kg']:.2f} kg of fresh café "
            f"food/drink and glycogen water ({char_state['current_meal_kcal']:.0f} kcal in her stomach) has temporarily distended her waist "
            f"from {metrics['resting_waist_cm']:.1f} cm out to **{metrics['waist_cm']:.1f} cm (+{metrics['bloat_waist_cm']:.1f} cm bloat)**. "
            f"Her {outfit} still fits her trim hips and shoulders cleanly, yet feels {metrics['fit_status'].lower()} right across her "
            f"warm, rounded post-pastry tummy—a temporary food baby that will flatten back out overnight."
        )
    elif bvg_state == "actual_gain_unbloated":
        bloat_and_fit_prose = (
            f"**Actual Permanent Gain (Zero Active Bloat):** Her stomach is completely settled and unbloated right now "
            f"(+{metrics['total_bloat_kg']:.2f} kg bloat), yet her {outfit} STILL exhibits **{metrics['resting_fit_status'].lower()}** "
            f"across her permanently fuller hips, thighs, chest, and {metrics['resting_waist_cm']:.1f} cm waist—proving beyond doubt "
            f"that this is real, lasting adipose softness rather than 'temporary café bloat.'"
        )
    else:  # actual_gain_plus_bloat
        bloat_and_fit_prose = (
            f"**Permanent Gain + Active Bloat Stacked:** On top of her real +{metrics['true_gain_kg']:.1f} kg curves (which already leave "
            f"her {outfit} at {metrics['resting_fit_status'].lower()} on an empty stomach), +{metrics['total_bloat_kg']:.2f} kg of fresh "
            f"pastry fullness & carb-water bloat pushes her waist an extra **+{metrics['bloat_waist_cm']:.1f} cm** (from {metrics['resting_waist_cm']:.1f} "
            f"to **{metrics['waist_cm']:.1f} cm**), escalating her waistband to **{metrics['fit_status'].lower()}**!"
        )

    action_prose = f" Right now, she {sol['idle_habit']}, and {sol['fit_action']}."
    header_prose = (
        f"**{spec['name']}** ({spec['age']}, {spec['major']}) catches the light with {spec['hair']} and {spec['eyes']}."
    )

    if bvg_state == "bloat_only":
        denial_line = BLOAT_ONLY_QUOTES[spec["denial_archetype"]]
    else:
        denial_line = DENIAL_QUOTES[spec["denial_archetype"]][stage]

    return {
        "id": cid,
        "name": spec["name"],
        "emoji": spec["emoji"],
        "metrics": metrics,
        "outfit": outfit,
        "micro_actions": sol,
        "full_description": f"{header_prose} {physique_prose} {bloat_and_fit_prose}{action_prose}",
        "denial_quote": denial_line,
    }
