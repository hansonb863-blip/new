"""Dynamic multi-stage physical appearance, clothing fit, slice-of-life micro-actions, and denial generator for all 8 girls."""

from typing import Dict, Any
from rpg.data import CHARACTERS
from rpg.metabolism import get_character_metrics


DENIAL_QUOTES: Dict[str, Dict[int, str]] = {
    "aristocratic_blame": {  # Delphine
        0: "\"Honestly, the posture in these café booths is dreadful, though naturally I still look immaculate.\"",
        1: "\"My dry cleaner clearly over-steamed this bouclé wool. One pays a fortune in Caldemere and they still shrink fine French seams!\"",
        2: "\"I am *not* filling out! High-waisted tweed is supposed to sit snugly—it's called Parisian structure, darling, look it up.\"",
        3: "\"Stop staring at my blouse buttons! The humidity in this café is warping the silk, and besides, softer lines are timelessly aristocratic!\"",
        4: "\"Whoever tailored this zipper used substandard thread! It has nothing whatsoever to do with those mascarpone tarts—I barely nibble them!\"",
        5: "\"I—it's simply winter cashmere layering and horrible lighting! A Vauclair does *not* get plump from coffee foam, that's scientifically absurd!\"",
    },
    "psych_rationalizer": {  # Nessa
        0: "\"I'm only ordering a brioche so I have props while watching Della make a fool of herself.\"",
        1: "\"Fun psychology fact: warm lighting creates an optical figure-ground illusion that makes cardigans look slightly rounder.\"",
        2: "\"Okay, these jeans were definitely tumbled on high heat. Classic confirmation bias if anyone thinks my hips look wider.\"",
        3: "\"Look, cortisol and late-autumn circadian shifts cause mild water retention. It's basic biopsychology, not your cinnamon rolls!\"",
        4: "\"I'm not getting chubby—I'm cultivating an approachable counselor presence! Why do these buttons keep popping open?!\"",
        5: "\"Fine, this booth feels narrower than it did in September, which clearly means the café renovated the tables!\"",
    },
    "athlete_muscle_claim": {  # Ione
        0: "\"Good thing I ran drills earlier—means I can demolish two scones guilt-free!\"",
        1: "\"Huh, jeans feel tight around the quads and glutes. Must've really crushed leg day this week!\"",
        2: "\"It's called a clean bulk, obviously! Kinesiology 101—glycogen supercompensation makes muscles look fuller and softer.\"",
        3: "\"Weird, my track jacket zipper's catching across my stomach... must be core hypertrophy pushing outward. Totally pure muscle.\"",
        4: "\"Okay, maybe off-season recovery mass is softer than usual, but athletes *need* energy reserves for winter intramurals!\"",
        5: "\"Don't give me that innocent look! So I'm carrying extra cushion—it's powerlifter momentum, not all those maple brioches!\"",
    },
    "european_sizing_snob": {  # Maëlys
        0: "\"Just an espresso—well, and perhaps that little bat-stenciled cream puff since you already plated it.\"",
        1: "\"American laundry detergents ruin fine rib-knit elasticity. That's the sole reason this turtleneck clings.\"",
        2: "\"How tedious. Boutique designers have clearly cut their autumn skirts narrower this season without updating the labels.\"",
        3: "\"I assure you, darling, dark monochrome fabrics merely catch shadows differently around the waist. I haven't changed a millimeter.\"",
        4: "\"This waistband clasp is defective Milanese hardware. The notion that hot chocolate could alter my silhouette is laughable.\"",
        5: "\"Say one word about how snug this velvet looks and I'll have The Caldemere Whisper preoccupied for a month. It's merely... plush couture.\"",
    },
    "dorm_dryer_shrinkage": {  # Elowen
        0: "\"Ooh, you drew a chubby baby seal on my mocha! Now I *have* to eat the tart too so he isn't lonely!\"",
        1: "\"Ugh, the freshman residence hall dryers are total monsters! My pleated skirt waistband feels half a size smaller today!\"",
        2: "\"Wait, why are my cheeks rosy and squishy in the window reflection? Must be the chilly autumn wind puffing my face up!\"",
        3: "\"Big Sis tried to say my cardigan was stretching, which is rich coming from her! Clearly campus water shrinks wool!\"",
        4: "\"Whoa—okay, maybe my tummy presses against the pleated waistband when I sit, ratify that under 'cozy studio-art posture'!\"",
        5: "\"I'm not chubby, I'm just Baroque-proportioned! We literally studied Rubens in Art History this morning!\"",
    },
    "logical_fallacy_debater": {  # Yselle
        0: "\"High-density pastries are merely efficient glucose delivery for four-hour constitutional debate prep.\"",
        1: "\"Correlation is not causation. A tighter waistcoat button indicates wool fiber contraction, not adipose accumulation.\"",
        2: "\"Premise one: the human brain consumes twenty percent of metabolic energy. Premise two: I debate daily. Conclusion: I cannot possibly gain weight.\"",
        3: "\"To suggest my trousers are straining at the hips commits the post-hoc fallacy. The tailor plainly mismeasured the inseam allowance.\"",
        4: "\"I simply unbuttoned my blazer for ergonomic diaphragm expansion during rebuttals! Any perceived softness is rhetorical framing!\"",
        5: "\"I refuse to concede this point! Even if my silhouette has acquired... substantial curvature, my calorie math was unimpeachable!\"",
    },
    "absentminded_oversized_sweaters": {  # Saskia
        0: "\"Oh! Did I finish the whole basket of chouquettes already? I was calculating orbital eccentricity...\"",
        1: "\"Hm? My skirt hook took an extra tug this morning, I think I put it on twisted in the dark.\"",
        2: "\"These oversized sweaters are supposed to drape loosely... wait, when did the hem start resting right on my hips like that?\"",
        3: "\"Oh, um, my lap feels much softer when I balance my astrophysics binder on it... maybe the sweater knit puffed up in the wash?\"",
        4: "\"Wait—how did my biggest observatory sweatshirt become form-fitting?! Did gravitational lensing bend the mirror?!\"",
        5: "\"I genuinely didn't notice! You just kept setting warm pastries next to my star charts while talking about fluffy owls, and my hand kept reaching over!\"",
    },
    "stress_posture_excuse": {  # Léonie
        0: "\"Hand me that cinnamon brioche—if I have to cut one more floral line item from Delphine's gala budget, I'll scream.\"",
        1: "\"Sitting at budget meetings for six hours makes anyone's pencil skirt feel tight around the midsection. It's lumbar posture.\"",
        2: "\"Ugh, my blazer lapels won't lie flat anymore. I must be tensing my upper back over the Valecourt catering invoices.\"",
        3: "\"This skirt vent isn't splitting—it's an athletic stride! I walk twelve thousand steps checking venues, I couldn't possibly be putting on weight!\"",
        4: "\"Why do I have to tug my blouse down every five minutes?! Stupid dry-clean-only poly-silk shrinking right before the gala!\"",
        5: "\"Do *not* compare me to a well-fed winter marmot while I'm holding a clipboard! This pencil skirt was sewn wrong at the factory!\"",
    },
}


# Bespoke slice-of-life mannerisms, eating habits, and stage-dependent physical micro-actions for EVERY girl.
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
        "micro_mid": (
            "subtly smooths her palms down her tweed hips whenever she stands and discreetly shifts her wrap sweater "
            "to disguise how tightly the waistband indents her softer middle"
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
        "micro_mid": (
            "hooks a thumb casually into her corduroy waistband to give herself an extra centimeter of breathing room after "
            "leaning forward, tugging her ribbed sweater cuffs over her wrists"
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
        "micro_mid": (
            "tugs the hem of her fitted athletic tee back down after every stretch when it creeps up to expose a soft, "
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
        "micro_mid": (
            "glides two fingers along the rib-knit seam at her waist where the dark mock-neck clings far more intimately "
            "to her rounder hips and bust than it did last month"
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
        "micro_mid": (
            "pauses mid-giggle to tug her cozy cream cable-knit sweater down over her pleated skirt waistband after noticing "
            "the tartan pleats fanning noticeably wider across her rounder hips"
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
        "micro_mid": (
            "clears her throat softly and adjusts her double-breasted waistcoat lapels when a sharp inhale pulls a small, "
            "taut gap between the buttons over her fuller bust and softened waist"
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
            "a seven-hundred-calorie pastry in ninety seconds flat without even registering she ate it"
        ),
        "micro_early": "pivots crisply on her low heels with clipboard tucked neatly against her tailored jacket",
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
    if location_id == "valecourt_house" and week in (7, 14):
        return "formal"
    if location_id == "gilded_finch":
        return "cafe"
    if location_id == "lantern_dice":
        return "casual"
    return "campus"


def get_character_micro_action(cid: str, stage: int) -> Dict[str, str]:
    """Returns character-specific slice-of-life idle, eating, and body/clothing micro-actions for her current stage."""
    sol = CHARACTER_SLICE_OF_LIFE[cid]
    if stage == 0:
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
    Generates a thorough, vivid physical, wardrobe, and slice-of-life action description + denial cue
    for a female character. Used in EVERY interaction for all present females.
    """
    cid = char_state["id"]
    spec = CHARACTERS[cid]
    metrics = get_character_metrics(char_state)
    stage = metrics["stage"]
    w_cat = get_wardrobe_category(location_id, week)
    outfit = spec["wardrobe"].get(w_cat, spec["wardrobe"]["campus"])
    sol = get_character_micro_action(cid, stage)

    if stage == 0:
        physique_prose = (
            f"At {spec['height_cm']:.0f} cm and {metrics['total_weight_kg']:.1f} kg ({metrics['total_weight_lbs']:.1f} lbs), "
            f"she retains {spec['base_build']}. Her cheekbones and jawline are cleanly defined beneath {spec['skin']}, "
            f"with current measurements of {metrics['bust_cm']:.0f}-{metrics['waist_cm']:.0f}-{metrics['hips_cm']:.0f} cm."
        )
        fit_prose = (
            f"She is wearing {outfit}, which drapes cleanly along her frame with effortless breathing room"
            + (
                ", save for a faint, warm fullness beneath her ribs from today's café treat."
                if char_state["current_meal_kcal"] > 350
                else "."
            )
        )
    elif stage == 1:
        physique_prose = (
            f"Now at {metrics['total_weight_kg']:.1f} kg ({metrics['total_weight_lbs']:.1f} lbs, +{metrics['gained_kg']:.1f} kg over her September baseline), "
            f"a subtle, velvety autumn softness has begun rounding out {spec['base_build']}. A delicate fullness warms her cheeks, "
            f"and her silhouette swells gently to {metrics['bust_cm']:.0f}-{metrics['waist_cm']:.0f}-{metrics['hips_cm']:.0f} cm—her hips and lower waist "
            f"carrying a plush, healthy smoothness that wasn't there at the start of term."
        )
        fit_prose = (
            f"Dressed in {outfit}, the fabric hugs closer than intended: the waistband sits noticeably snug against her softer middle "
            f"and pulls faintly across her fuller bust whenever she inhales or reaches for a cup."
        )
    elif stage == 2:
        physique_prose = (
            f"Tipping {metrics['total_weight_kg']:.1f} kg ({metrics['total_weight_lbs']:.1f} lbs, +{metrics['gained_kg']:.1f} kg gained), "
            f"weeks of Gilded Finch cream and pastries have given her unmistakably plush, lushly filled-out curves "
            f"({metrics['bust_cm']:.0f}-{metrics['waist_cm']:.0f}-{metrics['hips_cm']:.0f} cm). Her face has a softer, rounder glow around the jaw, "
            f"her thighs press gently together when seated, and a soft swell curves her lower belly."
        )
        fit_prose = (
            f"Her {outfit} is visibly working overtime—tiny horizontal tension pleats radiate across her hips, a subtle diamond gap peeks "
            f"between the buttons over her fuller chest, and the waistband indents a soft ridge into her plush midsection when she leans forward."
        )
    elif stage == 3:
        physique_prose = (
            f"At {metrics['total_weight_kg']:.1f} kg ({metrics['total_weight_lbs']:.1f} lbs, +{metrics['gained_kg']:.1f} kg above baseline), "
            f"her once-trim contours have blossomed into a decidedly full, rounded, top-to-bottom softness "
            f"({metrics['bust_cm']:.0f}-{metrics['waist_cm']:.0f}-{metrics['hips_cm']:.0f} cm). Her cheeks are endearingly plump when she speaks, "
            f"her upper arms and shoulders are smooth and cushioned, and her hips flare into generous, heavy curves with a distinct, soft tummy."
        )
        fit_prose = (
            f"Squeezed stubbornly into {outfit}, every seam betrays her denial: buttons strain tautly over her ample bust and soft stomach, "
            f"her hem rides higher up her fuller thighs with every step, and she unconsciously tugs at her waistband whenever she shifts in her seat."
        )
    elif stage == 4:
        physique_prose = (
            f"Weighing {metrics['total_weight_kg']:.1f} kg ({metrics['total_weight_lbs']:.1f} lbs, +{metrics['gained_kg']:.1f} kg gained), "
            f"she carries a lush, wonderfully heavy, chubby-curvy figure ({metrics['bust_cm']:.0f}-{metrics['waist_cm']:.0f}-{metrics['hips_cm']:.0f} cm). "
            f"A soft double-curve hints beneath her chin when she looks down, her waist has thickened into a plush, pillowy roll when seated, "
            f"and her hips and thighs sway with unmistakable fullness."
        )
        fit_prose = (
            f"Her {outfit} is at critical tension—the fabric stretches drum-tight across her generous rear and rounded belly, "
            f"fasteners gape noticeably at the slightest movement, and a soft crescent of warm skin or pinched under-layer threatens to peek out at her waist."
        )
    else:
        physique_prose = (
            f"Now at {metrics['total_weight_kg']:.1f} kg ({metrics['total_weight_lbs']:.1f} lbs, a dramatic +{metrics['gained_kg']:.1f} kg transformation), "
            f"she has grown openly, luxuriantly plump ({metrics['bust_cm']:.0f}-{metrics['waist_cm']:.0f}-{metrics['hips_cm']:.0f} cm). "
            f"Her cheeks are rosy and round, her bust and hips are extravagantly full, and her soft, rounded belly rests comfortably against her lap "
            f"with gentle rolls cushioning her sides—yet she still carries herself as though nothing whatsoever has changed."
        )
        fit_prose = (
            f"Wearing {outfit}, the seams and buttons are fighting a heroic losing battle against her plush proportions; every breath tests the stitching, "
            f"her collar and sleeves hug her soft arms tightly, and sitting down requires an unconscious, flustered adjustment of tight hems."
        )

    action_prose = f" Right now, she {sol['idle_habit']}, and {sol['fit_action']}."

    meal_addon = ""
    if char_state["current_meal_kcal"] >= 500:
        meal_addon = (
            f" Fresh crumbs and a dab of steamed cream linger near her lips; after +{char_state['current_meal_kcal']:.0f} kcal of rich café fare right now, "
            f"her stomach presses noticeably rounder against her {metrics['fit_status'].lower()} waistband."
        )

    header_prose = (
        f"**{spec['name']}** ({spec['age']}, {spec['major']}) catches the light with {spec['hair']} and {spec['eyes']}."
    )

    denial_line = DENIAL_QUOTES[spec["denial_archetype"]][stage]

    return {
        "id": cid,
        "name": spec["name"],
        "emoji": spec["emoji"],
        "metrics": metrics,
        "outfit": outfit,
        "micro_actions": sol,
        "full_description": f"{header_prose} {physique_prose} {fit_prose}{action_prose}{meal_addon}",
        "denial_quote": denial_line,
    }
