"""World lore, all-female cast metabolic/consumption profiles, Thanksgiving feasts, café menu, and trivia."""

from typing import Dict, List, Any

SEMESTER_WEEKS = 32          # Full 32-week academic year so multi-week / 1-month time skips never hit an artificial cap
AUTUMN_BET_DEADLINE_WEEK = 14
THANKSGIVING_WEEK = 11       # Late-November 4-day Thanksgiving Break & Autumn Harvest Feast (Week 11, Days 4-7)
DAYS_PER_WEEK = 7
SLOTS_PER_DAY = ["Morning Lecture", "Afternoon Café Shift", "Evening Campus & Town"]

# All 8 female characters from Caldemere University (all male NPCs excluded per scenario design).
CHARACTERS: Dict[str, Dict[str, Any]] = {
    "delphine": {
        "id": "delphine",
        "name": "Delphine Vauclair",
        "nickname": "Della / The Campus Queen",
        "age": 21,
        "height_cm": 170.0,
        "year": "Third-year",
        "major": "Business Administration (Minor in Communications)",
        "role": "Unofficial Campus Queen & Secret Challenger of the Bet",
        "emoji": "👑",
        "hair": "long, silky champagne-blonde hair cascading down to her lower back",
        "eyes": "brilliant sapphire-blue eyes",
        "skin": "porcelain-fair skin with a polished, luminous glow",
        "base_build": "an elegant, voluptuous hourglass figure with graceful, aristocratic posture",
        "wardrobe": {
            "campus": "a custom-tailored cream bouclé skirt, silk ivory blouse with pearl buttons, and a cinched designer trench coat",
            "cafe": "a fitted cashmere wrap sweater, high-waisted tweed mini-skirt, and delicate gold jewelry",
            "casual": "an oversized vintage slate hoodie, soft relaxed jeans, and minimal makeup",
            "formal": "a couture sapphire-silk mermaid gown tailored precisely to every millimeter of her frame",
        },
        # Physiological, Body Fat %, Metabolic & Consumption Baseline
        "base_weight_kg": 60.5,
        "base_bf_pct": 24.2,              # Baseline hourglass body fat %
        "metabolic_rate_factor": 0.99,    # Normal-slightly pampered resting metabolic efficiency
        "neat_adaptation_rate": 0.08,     # Low fidgeting; poised & stationary at counter or painting miniatures
        "activity_pal": 1.375,
        "consumption_rate": 1.14,         # Intends 'one dainty bite' but finishes rich plates + orders extras to linger near Leo
        "satiety_displacement": 0.19,     # Rich pastries barely reduce her upscale dinners
        "thanksgiving_feast_kcal": 4350,  # Lavish Vauclair family multi-course Thanksgiving banquet + French pastry table
        "non_cafe_balance_kcal": 15,
        "measurements_base_cm": {"bust": 92.0, "waist": 63.5, "hips": 95.0, "thigh": 55.5},
        "gain_cm_per_kg": {"bust": 0.82, "waist": 0.92, "hips": 1.08, "thigh": 0.62},
        "base_cafe_visit_prob": 0.68,
        "sweet_tooth": 0.84,
        "denial_archetype": "aristocratic_blame",
        "personality_tags": ["charismatic", "vain", "spoiled", "fiercely competitive", "flirtatious", "secretly nerdy"],
        "known_secrets": {
            "bet": False,
            "heartbreaker": False,
            "lantern_dice": False,
        },
        "bio": (
            "Caldemere's undisputed social queen. Stung by Leo's utter indifference to her charms, she accepted "
            "a private wager from Nessa Quillan to make him fall hopelessly in love with her before autumn semester ends. "
            "To corner him, she keeps camping out at his counter in The Gilded Finch—ordering rich specialty pastries "
            "while waiting for him to stop talking about baby wombats and worship her."
        ),
    },
    "nessa": {
        "id": "nessa",
        "name": "Nessa Quillan",
        "nickname": "Delphine's Best Friend & Wager Instigator",
        "age": 21,
        "height_cm": 165.0,
        "year": "Third-year",
        "major": "Psychology",
        "role": "Childhood Best Friend & Mischievous Spectator",
        "emoji": "🦊",
        "hair": "shoulder-length, wavy chestnut-brown hair framing a mischievous grin",
        "eyes": "expressive warm amber eyes",
        "skin": "fair skin with warm undertones",
        "base_build": "an attractive, softly curvy build with relaxed, confident poise",
        "wardrobe": {
            "campus": "a soft cinnamon knit cardigan buttoned over a fitted camisole, dark high-rise jeans, and suede ankle boots",
            "cafe": "a ribbed autumn-amber sweater, casual A-line corduroy skirt, and ankle boots",
            "casual": "a plush fleece pullover and stretchy lounge leggings",
            "formal": "a warm burgundy satin cocktail dress with a draped sweetheart bodice",
        },
        "base_weight_kg": 59.0,
        "base_bf_pct": 25.4,
        "metabolic_rate_factor": 0.98,
        "neat_adaptation_rate": 0.09,
        "activity_pal": 1.36,
        "consumption_rate": 1.15,         # Cozy booth grazer—eats brioches like cinema popcorn while spectating Delphine
        "satiety_displacement": 0.20,
        "thanksgiving_feast_kcal": 4450,  # Loves holiday seconds, stuffing, and pecan pie slices while gossiping
        "non_cafe_balance_kcal": 20,
        "measurements_base_cm": {"bust": 90.0, "waist": 66.0, "hips": 94.5, "thigh": 56.0},
        "gain_cm_per_kg": {"bust": 0.78, "waist": 0.96, "hips": 1.05, "thigh": 0.60},
        "base_cafe_visit_prob": 0.54,
        "sweet_tooth": 0.86,
        "denial_archetype": "psych_rationalizer",
        "personality_tags": ["clever", "sarcastic", "observant", "playful", "loyal"],
        "known_secrets": {},
        "bio": (
            "Delphine's childhood confidante who instigated the semester wager. She treats Leo's café shifts like "
            "front-row theater seats, ordering buttery pastries 'purely as admission price' to watch Delphine's "
            "flirtations bounce right off his airheaded skull."
        ),
    },
    "ione": {
        "id": "ione",
        "name": "Ione Mercer",
        "nickname": "Kinesiology Ace",
        "age": 21,
        "height_cm": 168.0,
        "year": "Third-year",
        "major": "Kinesiology",
        "role": "Athletic Straight-Shooter & Unintentional Rival",
        "emoji": "⚡",
        "hair": "short, tousled dark burgundy-red hair",
        "eyes": "bright emerald-green eyes",
        "skin": "lightly tanned, sun-kissed skin",
        "base_build": "a fit, toned athletic hourglass figure with an easygoing, lively stride",
        "wardrobe": {
            "campus": "a zip-up Caldemere athletic jacket over a fitted white tee, comfortable mid-rise jeans, and broken-in sneakers",
            "cafe": "a form-fitting heather-gray athletic top, stretchy track jacket, and fitted denim",
            "casual": "a soft cotton tank top and drawstring athletic shorts",
            "formal": "a sleek emerald halter dress that highlights her shoulders and curves",
        },
        "base_weight_kg": 61.5,
        "base_bf_pct": 20.5,              # Athletic low-20s female body fat baseline
        "metabolic_rate_factor": 1.08,    # Fast athletic resting metabolism from high lean muscle mass
        "neat_adaptation_rate": 0.13,
        "activity_pal": 1.62,
        "consumption_rate": 1.36,         # Huge post-workout appetite—demolishes double portions without blinking!
        "satiety_displacement": 0.18,
        "thanksgiving_feast_kcal": 5250,  # Massive 'athlete recovery' Thanksgiving plates + three slices of pie while training pauses!
        "non_cafe_balance_kcal": -35,
        "measurements_base_cm": {"bust": 89.5, "waist": 65.0, "hips": 94.0, "thigh": 57.0},
        "gain_cm_per_kg": {"bust": 0.70, "waist": 0.88, "hips": 1.12, "thigh": 0.68},
        "base_cafe_visit_prob": 0.44,
        "sweet_tooth": 0.88,
        "denial_archetype": "athlete_muscle_claim",
        "personality_tags": ["friendly", "direct", "energetic", "unpretentious", "competitive in sports"],
        "known_secrets": {},
        "bio": (
            "Refreshingly direct and completely unimpressed by campus royalty. Because she trains hard, she assumes "
            "her metabolism is an unstoppable furnace capable of incinerating double maple scones and massive holiday feasts."
        ),
    },
    "maelys": {
        "id": "maelys",
        "name": "Maëlys Corven",
        "nickname": "Velvet-Voiced Observer",
        "age": 21,
        "height_cm": 167.0,
        "year": "Third-year",
        "major": "Media and Communications",
        "role": "Social Opportunist & Witness to the Wager",
        "emoji": "🐈‍⬛",
        "hair": "sleek, chin-length raven-black hair tucked behind one ear",
        "eyes": "cool silver-gray eyes",
        "skin": "pale, porcelain-smooth skin",
        "base_build": "a slender, poised feminine figure with catlike composure",
        "wardrobe": {
            "campus": "a fitted charcoal-black turtleneck, high-waisted slate pencil skirt, designer handbag, and minimalist silver rings",
            "cafe": "a sleek black rib-knit mock-neck top, tailored wool culottes, and silver drop earrings",
            "casual": "a dark silk blouse and tailored cigarette trousers",
            "formal": "an obsidian-velvet slip gown with thin silver straps",
        },
        "base_weight_kg": 54.5,
        "base_bf_pct": 21.8,
        "metabolic_rate_factor": 0.93,    # Thrifty, slow sedentary metabolism—calories stick very easily
        "neat_adaptation_rate": 0.06,     # Feline stillness; almost zero fidgeting burn
        "activity_pal": 1.30,
        "consumption_rate": 0.94,         # Eats slower, smaller-looking portions, but prefers ultra-dense dark ganache & cream
        "satiety_displacement": 0.23,
        "thanksgiving_feast_kcal": 3650,  # Wine, rich sauces, brie tarts, and chocolate silk pie at society receptions
        "non_cafe_balance_kcal": 10,
        "measurements_base_cm": {"bust": 84.5, "waist": 61.0, "hips": 89.5, "thigh": 51.5},
        "gain_cm_per_kg": {"bust": 0.74, "waist": 0.94, "hips": 1.06, "thigh": 0.58},
        "base_cafe_visit_prob": 0.45,
        "sweet_tooth": 0.78,
        "denial_archetype": "european_sizing_snob",
        "personality_tags": ["observant", "witty", "calculating", "curious", "composed"],
        "known_secrets": {},
        "bio": (
            "Witnessed Delphine's bet and lingers motionless in corner booths sipping velvety dark-chocolate "
            "drinks while Leo keeps sliding her complimentary cream puffs dusted with cocoa fruit-bats."
        ),
    },
    "elowen": {
        "id": "elowen",
        "name": "Elowen Vauclair",
        "nickname": "Delphine's Mischievous Little Sister",
        "age": 19,
        "height_cm": 163.0,
        "year": "First-year",
        "major": "Art History",
        "role": "Bubbly Art-History Student & Cute-Foam-Art Enthusiast",
        "emoji": "🍓",
        "hair": "long, softly curled strawberry-blonde hair tied with a satin ribbon",
        "eyes": "bright sky-blue eyes sparkling with mischief",
        "skin": "fair skin with naturally rosy cheeks",
        "base_build": "a petite, naturally curvy figure brimming with bouncy energy",
        "wardrobe": {
            "campus": "a pastel rose cardigan over a collared blouse, navy pleated skirt, satin hair ribbon, and ankle boots",
            "cafe": "a cozy cream cable-knit sweater, tartan pleated skirt, and knee-high socks",
            "casual": "a strawberry-pink sweatshirt and soft denim skirt",
            "formal": "a tiered blush-chiffon party dress with ribbon-tied sleeves",
        },
        "base_weight_kg": 55.0,
        "base_bf_pct": 24.8,
        "metabolic_rate_factor": 0.97,    # Petite frame = lower absolute daily calorie ceiling!
        "neat_adaptation_rate": 0.12,
        "activity_pal": 1.39,
        "consumption_rate": 1.26,         # High sweet-tooth consumption—orders extra whipped cream & bonus tarts constantly
        "satiety_displacement": 0.16,
        "thanksgiving_feast_kcal": 4650,  # Raids the Vauclair Thanksgiving dessert table with zero restraint!
        "non_cafe_balance_kcal": 25,
        "measurements_base_cm": {"bust": 88.5, "waist": 63.0, "hips": 92.0, "thigh": 54.5},
        "gain_cm_per_kg": {"bust": 0.85, "waist": 0.90, "hips": 1.06, "thigh": 0.62},
        "base_cafe_visit_prob": 0.58,
        "sweet_tooth": 0.95,
        "denial_archetype": "dorm_dryer_shrinkage",
        "personality_tags": ["bubbly", "mischievous", "affectionate", "curious", "stubborn"],
        "known_secrets": {},
        "bio": (
            "Delphine's younger sister who adores Leo's chubby sea-otter latte art and sweet cream pastries—"
            "and delights in teasing 'Big Sis' while blaming residence-hall dryers for her snug tartan skirts."
        ),
    },
    "yselle": {
        "id": "yselle",
        "name": "Yselle Marceau",
        "nickname": "Debate Society President",
        "age": 22,
        "height_cm": 172.0,
        "year": "Fourth-year",
        "major": "Political Science (Minor in Philosophy)",
        "role": "Aristocratic Debate President & Academic Rival",
        "emoji": "⚖️",
        "hair": "waist-length, ruler-straight silver-white hair",
        "eyes": "cool, piercing violet eyes",
        "skin": "porcelain-pale skin",
        "base_build": "a tall, slender hourglass figure held with razor-sharp aristocratic posture",
        "wardrobe": {
            "campus": "a structured dark-academia herringbone blazer, high-collared ivory blouse, and tailored charcoal trousers",
            "cafe": "a double-breasted plum waistcoat over a crisp poplin shirt and fitted wool midi-skirt",
            "casual": "a fine-knit merino turtleneck and pressed dark slacks",
            "formal": "a regal amethyst silk column gown with a high formal neckline",
        },
        "base_weight_kg": 58.5,
        "base_bf_pct": 22.2,
        "metabolic_rate_factor": 1.01,
        "neat_adaptation_rate": 0.08,
        "activity_pal": 1.33,
        "consumption_rate": 0.98,         # Methodical eater until late-night debate prep triggers 'cognitive glucose' refills
        "satiety_displacement": 0.25,
        "thanksgiving_feast_kcal": 3850,  # Formal Marceau family Thanksgiving dinner with multiple puff-pastry courses
        "non_cafe_balance_kcal": -10,
        "measurements_base_cm": {"bust": 88.0, "waist": 62.0, "hips": 92.5, "thigh": 53.5},
        "gain_cm_per_kg": {"bust": 0.78, "waist": 0.91, "hips": 1.07, "thigh": 0.60},
        "base_cafe_visit_prob": 0.42,
        "sweet_tooth": 0.75,
        "denial_archetype": "logical_fallacy_debater",
        "personality_tags": ["brilliant", "composed", "dryly sarcastic", "perfectionist", "disciplined"],
        "known_secrets": {},
        "bio": (
            "Delphine's razor-tongued academic rival who visits The Gilded Finch for quiet espresso while "
            "rationalizing heavy-cream chouquettes as 'empirically required prefrontal cortex glucose.'"
        ),
    },
    "saskia": {
        "id": "saskia",
        "name": "Saskia Bellant",
        "nickname": "Stargazing Scholarship Student",
        "age": 20,
        "height_cm": 160.0,
        "year": "Second-year",
        "major": "Astrophysics",
        "role": "Shy Astrophysicist & Kindred Nerd Spirit",
        "emoji": "🔭",
        "hair": "long midnight-blue hair woven into a loose, slightly messy side braid",
        "eyes": "warm golden-amber eyes behind thin-framed reading glasses",
        "skin": "soft fair skin that blushes easily",
        "base_build": "a soft, petite figure with gentle natural curves",
        "wardrobe": {
            "campus": "an oversized oatmeal-knit sweater, ankle-length pleated skirt, and an overstuffed canvas backpack",
            "cafe": "a baggy constellation-patterned cardigan over a soft cotton dress and practical flats",
            "casual": "a giant faded observatory sweatshirt and cozy flannel pants",
            "formal": "a modest midnight-blue velvet dress dusted with tiny silver star embroidery",
        },
        "base_weight_kg": 53.5,
        "base_bf_pct": 25.8,
        "metabolic_rate_factor": 0.92,    # Petite + very slow, sedentary stargazer metabolism
        "neat_adaptation_rate": 0.05,     # Sits completely still for hours over telescope equations
        "activity_pal": 1.29,
        "consumption_rate": 1.22,         # Absentminded autopilot grazer—finishes whole pastry baskets without looking down!
        "satiety_displacement": 0.15,
        "thanksgiving_feast_kcal": 4550,  # Stays on campus / cozy home cooking + entire Gilded Finch holiday pie boxes with Leo!
        "non_cafe_balance_kcal": 15,
        "measurements_base_cm": {"bust": 86.5, "waist": 64.0, "hips": 91.0, "thigh": 54.0},
        "gain_cm_per_kg": {"bust": 0.84, "waist": 0.95, "hips": 1.04, "thigh": 0.63},
        "base_cafe_visit_prob": 0.52,
        "sweet_tooth": 0.91,
        "denial_archetype": "absentminded_oversized_sweaters",
        "personality_tags": ["gentle", "introverted", "curious", "absentminded", "sincere"],
        "known_secrets": {},
        "bio": (
            "A soft-spoken astrophysics scholarship student who gets lost in equations while absentmindedly eating "
            "every warm pastry Leo slides beside her star charts—hidden even from herself under roomy sweaters."
        ),
    },
    "leonie": {
        "id": "leonie",
        "name": "Léonie Serrat",
        "nickname": "Campus Events Coordinator",
        "age": 21,
        "height_cm": 169.0,
        "year": "Third-year",
        "major": "Business Administration",
        "role": "Overworked Student Events Coordinator",
        "emoji": "📋",
        "hair": "long, dark emerald-green hair pulled into a brisk high ponytail",
        "eyes": "sharp, no-nonsense amber eyes",
        "skin": "lightly tanned skin",
        "base_build": "a shapely, athletic figure carried with brisk executive efficiency",
        "wardrobe": {
            "campus": "a structured slate blazer, crisp fitted blouse, high-waisted pencil skirt, and practical low heels",
            "cafe": "a tailored olive jacket over a tucked silk-blend shirt and fitted trousers, tablet tucked under one arm",
            "casual": "a neat V-neck sweater and dark straight-leg jeans",
            "formal": "a structured forest-green satin evening gown with a tailored waist seam",
        },
        "base_weight_kg": 61.0,
        "base_bf_pct": 22.8,
        "metabolic_rate_factor": 1.03,
        "neat_adaptation_rate": 0.12,
        "activity_pal": 1.46,
        "consumption_rate": 1.18,         # Fast stress-eater—inhales cinnamon brioches while auditing event budgets
        "satiety_displacement": 0.21,
        "thanksgiving_feast_kcal": 4400,  # Coordinates the Campus Harvest Banquet AND stress-samples every caterer dessert tray!
        "non_cafe_balance_kcal": 5,
        "measurements_base_cm": {"bust": 90.5, "waist": 65.5, "hips": 95.5, "thigh": 56.5},
        "gain_cm_per_kg": {"bust": 0.76, "waist": 0.94, "hips": 1.09, "thigh": 0.63},
        "base_cafe_visit_prob": 0.48,
        "sweet_tooth": 0.81,
        "denial_archetype": "stress_posture_excuse",
        "personality_tags": ["organized", "assertive", "dryly sarcastic", "hardworking", "practical"],
        "known_secrets": {},
        "bio": (
            "Organizes the Founders' Masquerade, Campus Thanksgiving Harvest Banquet, and Winter Charity Gala while "
            "stress-eating Leo's cinnamon brioches over her budget tablet without looking down."
        ),
    },
}

CAFE_MENU: List[Dict[str, Any]] = [
    {
        "id": "otter_mocha",
        "name": "Sea-Otter Hand-Holding White Mocha (with Whipped Heavy Cream)",
        "kcal": 640,
        "carbs_g": 74,
        "fat_g": 34,
        "protein_g": 10,
        "craving_boost": 0.04,
        "desc": "Rich velvety white chocolate, whole steamed milk, and a tall swirl of vanilla bean heavy cream topped with two tiny cocoa-dusted foam otters.",
    },
    {
        "id": "capybara_tart",
        "name": "Capybara Hot-Spring Salted Caramel Mascarpone Tart",
        "kcal": 780,
        "carbs_g": 82,
        "fat_g": 46,
        "protein_g": 9,
        "craving_boost": 0.05,
        "desc": "Buttery shortcrust pastry brimming with whipped mascarpone, warm salted caramel, and a round biscuit capybara resting on top.",
    },
    {
        "id": "red_panda_brioche",
        "name": "Red-Panda Cinnamon Maple Brown-Butter Brioche",
        "kcal": 710,
        "carbs_g": 88,
        "fat_g": 35,
        "protein_g": 11,
        "craving_boost": 0.05,
        "desc": "Pillow-soft laminated brioche glazed in maple cream cheese frosting with striped cinnamon-sugar ears.",
    },
    {
        "id": "wombat_breve",
        "name": "Chubby Wombat Honey-Hazelnut Breve Latte",
        "kcal": 590,
        "carbs_g": 52,
        "fat_g": 39,
        "protein_g": 9,
        "craving_boost": 0.04,
        "desc": "Espresso pulled into steamed half-and-half with roasted hazelnut praline syrup and wildflower honey.",
    },
    {
        "id": "pallas_cat_puff",
        "name": "Pallas's-Cat Double-Cream Custard Chouquette Box",
        "kcal": 860,
        "carbs_g": 91,
        "fat_g": 51,
        "protein_g": 12,
        "craving_boost": 0.06,
        "desc": "Three round, pearl-sugar choux puffs overfilled with Madagascar vanilla pastry cream—'roundest wildcat in Asia' edition.",
    },
    {
        "id": "pumpkin_pecan_pie",
        "name": "Chipmunk-Cheek Thanksgiving Maple Pecan & Mascarpone Pie Slice",
        "kcal": 980,
        "carbs_g": 96,
        "fat_g": 58,
        "protein_g": 11,
        "craving_boost": 0.07,
        "desc": "Seasonal holiday special: toasted bourbon-maple pecans, brown-butter custard filling, and a mountain of cinnamon chantilly cream.",
    },
    {
        "id": "herbal_tea",
        "name": "Plain Chamomile & Lemon Balm Infusion (Zero-Surplus)",
        "kcal": 15,
        "carbs_g": 3,
        "fat_g": 0,
        "protein_g": 0,
        "craving_boost": -0.01,
        "desc": "Fragrant herbal tea with a tiny slice of lemon. Practically zero calories—proving weight gain isn't automatic unless the pastries come out!",
    },
]

LOCATIONS: Dict[str, Dict[str, Any]] = {
    "gilded_finch": {
        "id": "gilded_finch",
        "name": "The Gilded Finch (Campus Café)",
        "is_cafe": True,
        "frequent_girls": ["delphine", "nessa", "elowen", "saskia", "maelys", "leonie", "ione", "yselle"],
        "desc": "Warm amber lighting, plush leather booths, fogged windows smelling of browned butter and espresso—and Leo behind the counter drawing round baby animals in steamed cream while studying his ethology flashcards.",
    },
    "founders_quad": {
        "id": "founders_quad",
        "name": "The Founders' Quadrangle",
        "is_cafe": False,
        "frequent_girls": ["delphine", "nessa", "elowen", "ione", "maelys"],
        "desc": "Gothic stone archways, golden autumn maples, and the central clock tower where students cross between classes.",
    },
    "marlowe_hall": {
        "id": "marlowe_hall",
        "name": "Marlowe Academic Hall ('Animals Are Cute Studies' Wing)",
        "is_cafe": False,
        "frequent_girls": ["yselle", "delphine", "saskia", "elowen"],
        "desc": "Historic lecture theaters where major seminars meet—including Leo's beloved seminar, ETHO-204: Comparative Mammalian Cuteness & Winter Fluff Adaptations.",
    },
    "ashdown_library": {
        "id": "ashdown_library",
        "name": "Ashdown Library",
        "is_cafe": False,
        "frequent_girls": ["saskia", "yselle", "leonie", "delphine"],
        "desc": "Towering oak bookshelves, quiet reading lamps, and a ground-floor study lounge where students smuggle in Gilded Finch pastry boxes.",
    },
    "student_commons": {
        "id": "student_commons",
        "name": "Caldemere Student Commons",
        "is_cafe": False,
        "frequent_girls": ["ione", "leonie", "nessa", "elowen", "maelys"],
        "desc": "Bustling lounges, club tables, and seasonal banquet boards welcoming every student on campus.",
    },
    "lantern_dice": {
        "id": "lantern_dice",
        "name": "Lantern & Dice (Downtown Hobby Shop)",
        "is_cafe": False,
        "frequent_girls": ["delphine"],
        "desc": "A quiet downtown side-street shop lined with fantasy miniature boxes, paint racks, and felt-topped strategy tables.",
    },
    "valecourt_house": {
        "id": "valecourt_house",
        "name": "Valecourt House",
        "is_cafe": False,
        "frequent_girls": ["leonie", "delphine", "nessa", "maelys", "yselle"],
        "desc": "Caldemere's crystal-chandeliered historic mansion hosting the Founders' Masquerade, Thanksgiving Harvest Reception, and Winter Charity Gala.",
    },
}

CUTE_ANIMAL_FACTS: List[Dict[str, str]] = [
    {
        "animal": "Pallas's Cat (Manul)",
        "fact": "Pallas's cats put on dense autumn reserves and ultra-thick belly fur so they look twice as round, and they warm their paws by standing on their own fluffy tails!",
        "oblivious_line": "Leo blinks earnestly over his textbook. 'Did you know Pallas's cats get super round every autumn? Our professor says spherical contours maximize thermal happiness!'",
    },
    {
        "animal": "Sea Otters",
        "fact": "Sea otters eat up to 25% of their body weight every single day to keep warm and hold paws while floating so they don't drift apart.",
        "oblivious_line": "Leo beams softly while wiping a milk pitcher. 'Sea otters eat a quarter of their whole weight every day! Having an extra pastry is basically responsible marine mammal behavior.'",
    },
    {
        "animal": "Alpine Marmots",
        "fact": "Alpine marmots spend all autumn sharing snacks with their best friends until their bellies jiggle when they trot across rocks.",
        "oblivious_line": "Leo tilts his head, completely missing the tension in the room. 'We watched a video of alpine marmots today! When they get soft around the middle, it means they're winning at autumn!'",
    },
    {
        "animal": "Harp Seal Pups",
        "fact": "Harp seal pups drink milk that is nearly 50% rich butterfat, turning them into blissful little white marshmallows in under two weeks.",
        "oblivious_line": "Leo slides an extra dollop of whipped breve cream across the counter. 'Seal milk is fifty percent butterfat, and baby seals have zero academic stress. I think there's a correlation.'",
    },
    {
        "animal": "Bumblebees",
        "fact": "Fuzzy bumblebees sometimes drink so much sweet flower nectar in the afternoon that they fall asleep right inside the petals with their little legs sticking out.",
        "oblivious_line": "Leo nods sympathetically as she stifles a full-bellied sigh. 'Bumblebees take little post-nectar naps inside flowers when they're full too. Nature really endorses second desserts.'",
    },
    {
        "animal": "Red Pandas",
        "fact": "When red pandas try to look intimidating, they stand on their hind legs and raise their front paws, which only makes them look ten times softer and more huggable.",
        "oblivious_line": "As she puffs up indignantly, Leo smiles with pure, spacey sincerity. 'Whoa... when red pandas stand up to look scary, it actually just shows off how plush their tummies are. That's so neat.'",
    },
    {
        "animal": "Capybaras",
        "fact": "Capybaras are so calm and pleasantly plump that birds, monkeys, and ducks use them as warm living armchairs.",
        "oblivious_line": "Leo sketches a round oval in his margin. 'Capybaras never worry about sharp angles. Every animal in the rainforest wants to sit next to them because they look so cozy.'",
    },
    {
        "animal": "Eurasian Harvest Mice",
        "fact": "Tiny harvest mice eat sweet autumn berries until they barely squeeze into dried tulip bulbs to nap.",
        "oblivious_line": "Leo glances innocently at the straining seam she's tugging down. 'Harvest mice get a snug fit in their tulip beds by late November too! It keeps the draft out!'",
    },
]

SEMESTER_MILESTONES: Dict[int, Dict[str, str]] = {
    1: {
        "title": "Week 1: The Wager Begins",
        "summary": "Stung by Leo's dreamy indifference, Delphine makes her secret bet with Nessa—and begins visiting The Gilded Finch to corner him during shifts.",
    },
    4: {
        "title": "Week 4: Midterm Study & Pastry Crunch",
        "summary": "Midterm exams hit Caldemere. Sleep drops, stress rises, and the girls turn Leo's café booths into all-day pastry-fueled study headquarters.",
    },
    7: {
        "title": "Week 7: The Founders' Masquerade at Valecourt House",
        "summary": "Formal evening gowns tailored back in early September face seven weeks of Gilded Finch butterfat—though nobody admits why the zippers stick!",
    },
    10: {
        "title": "Week 10: Pre-Holiday Chill & Lantern & Dice Open",
        "summary": "Crisp November winds drive everyone indoors toward hot breve lattes while downtown's Lantern & Dice hosts its tabletop championship.",
    },
    11: {
        "title": "Week 11: Thanksgiving Break & Caldemere Harvest Feast",
        "summary": "Four days of extravagant multi-course Thanksgiving dinners, butter-basted banquets, leftovers, and spiced maple-pecan pies send daily calories soaring!",
    },
    12: {
        "title": "Week 12: Post-Thanksgiving Seam Denial & 'Dear Heartbreaker'",
        "summary": "Everyone returns from Thanksgiving swearing their skirts and blazers 'shrunk in cold November air' while campus gossip swirls.",
    },
    14: {
        "title": "Week 14: Winter Charity Gala & Autumn Wager Deadline",
        "summary": "The autumn semester finale arrives at Valecourt House—stretching both couture seams and Delphine's guarded heart to the limit.",
    },
    18: {
        "title": "Week 18: Snowbound Winter Intermission at The Gilded Finch",
        "summary": "Heavy New England snow keeps cozy regulars snowed in around Leo's espresso bar with hot white mochas and warm brioche.",
    },
    24: {
        "title": "Week 24: Spring Midterm Retreat",
        "summary": "Spring wardrobes come out of closets for the first time since September—triggering campus-wide disbelief over 'defective spring tailoring.'",
    },
    32: {
        "title": "Week 32: Academic Year Grand Garden Finale",
        "summary": "The end-of-year Founders' Garden Reception caps off a full academic year of cozy slice-of-life memories and curves.",
    },
}
