"""World lore, all-female cast data, café menu, locations, and 'Animals Are Cute Studies' trivia."""

from typing import Dict, List, Any

SEMESTER_WEEKS = 14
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
        # Physiological & Anthropometric Baseline
        "base_weight_kg": 60.5,
        "activity_pal": 1.375,  # Light campus strolling & stationary miniature painting
        "non_cafe_balance_kcal": 15,  # Normally maintains effortlessly unless lingering at the café
        "measurements_base_cm": {"bust": 92.0, "waist": 63.5, "hips": 95.0, "thigh": 55.5},
        # cm gained per kg of total weight gain (hourglass/curvy distribution)
        "gain_cm_per_kg": {"bust": 0.82, "waist": 0.92, "hips": 1.08, "thigh": 0.62},
        "base_cafe_visit_prob": 0.68,  # Visits constantly trying to execute 'The Bet'
        "sweet_tooth": 0.82,
        "denial_archetype": "aristocratic_blame",
        "personality_tags": ["charismatic", "vain", "spoiled", "fiercely competitive", "flirtatious", "secretly nerdy"],
        "known_secrets": {
            "bet": False,
            "heartbreaker": False,
            "lantern_dice": False,
        },
        "bio": (
            "Caldemere's undisputed social queen. Stung by your utter indifference to her charms, she accepted "
            "a private wager from Nessa Quillan to make you fall hopelessly in love with her before autumn semester ends. "
            "To corner you, she keeps camping out at your counter in The Gilded Finch—ordering rich specialty pastries "
            "while waiting for you to stop talking about baby wombats and worship her."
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
        "activity_pal": 1.36,
        "non_cafe_balance_kcal": 20,
        "measurements_base_cm": {"bust": 90.0, "waist": 66.0, "hips": 94.5, "thigh": 56.0},
        "gain_cm_per_kg": {"bust": 0.78, "waist": 0.96, "hips": 1.05, "thigh": 0.60},
        "base_cafe_visit_prob": 0.52,  # Comes to watch Delphine fail in real time, snacks like it's cinema popcorn
        "sweet_tooth": 0.85,
        "denial_archetype": "psych_rationalizer",
        "personality_tags": ["clever", "sarcastic", "observant", "playful", "loyal"],
        "known_secrets": {},
        "bio": (
            "Delphine's childhood confidante who instigated the semester wager. She treats your café shifts like "
            "front-row theater seats, ordering buttery pastries 'purely as admission price' to watch Delphine's "
            "flirtations bounce right off your airheaded skull."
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
        "activity_pal": 1.62,  # High baseline TDEE from rec sports—needs hearty café visits or rainy off-days to gain!
        "non_cafe_balance_kcal": -40,
        "measurements_base_cm": {"bust": 89.5, "waist": 65.0, "hips": 94.0, "thigh": 57.0},
        "gain_cm_per_kg": {"bust": 0.70, "waist": 0.88, "hips": 1.12, "thigh": 0.68},
        "base_cafe_visit_prob": 0.42,
        "sweet_tooth": 0.88,  # Huge post-workout appetite!
        "denial_archetype": "athlete_muscle_claim",
        "personality_tags": ["friendly", "direct", "energetic", "unpretentious", "competitive in sports"],
        "known_secrets": {},
        "bio": (
            "Refreshingly direct and completely unimpressed by campus royalty. She genuinely likes your laid-back "
            "vibe and your enthusiasm for weird animals—and because she trains hard, she assumes her metabolism is "
            "an unstoppable furnace capable of incinerating three maple scones per visit."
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
            "formal": "a obsidian-velvet slip gown with thin silver straps",
        },
        "base_weight_kg": 54.5,
        "activity_pal": 1.31,  # Very sedentary—glides gracefully from lounge to café booth to gossip
        "non_cafe_balance_kcal": 10,
        "measurements_base_cm": {"bust": 84.5, "waist": 61.0, "hips": 89.5, "thigh": 51.5},
        "gain_cm_per_kg": {"bust": 0.74, "waist": 0.94, "hips": 1.06, "thigh": 0.58},
        "base_cafe_visit_prob": 0.44,
        "sweet_tooth": 0.76,  # Secret fondness for rich dark-chocolate ganaches & cream mochas
        "denial_archetype": "european_sizing_snob",
        "personality_tags": ["observant", "witty", "calculating", "curious", "composed"],
        "known_secrets": {},
        "bio": (
            "Witnessed Delphine's bet and lingers in corner booths of The Gilded Finch sipping velvety dark-chocolate "
            "drinks while observing the drama. You keep accidentally giving her complimentary cream puffs with baby "
            "bat cocoa stencils because she wears black like a fruit bat."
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
        "role": "Bubbly Freshman & Cute-Foam-Art Enthusiast",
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
        "activity_pal": 1.40,
        "non_cafe_balance_kcal": 25,  # Freshman snacking habits!
        "measurements_base_cm": {"bust": 88.5, "waist": 63.0, "hips": 92.0, "thigh": 54.5},
        "gain_cm_per_kg": {"bust": 0.85, "waist": 0.90, "hips": 1.06, "thigh": 0.62},
        "base_cafe_visit_prob": 0.56,  # Adores your cute animal latte art and teasing her 'Big Sis'
        "sweet_tooth": 0.95,
        "denial_archetype": "dorm_dryer_shrinkage",
        "personality_tags": ["bubbly", "mischievous", "affectionate", "curious", "stubborn"],
        "known_secrets": {},
        "bio": (
            "Delphine's 19-year-old sister trying to carve out her own campus identity. She genuinely loves your "
            "chubby sea-otter latte art and sweet cream pastries—and delights in interrupting 'Big Sis' whenever "
            "Delphine tries to strike a seductive pose at the counter."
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
        "activity_pal": 1.33,  # Long hours seated reading political philosophy & preparing rebuttals
        "non_cafe_balance_kcal": -10,
        "measurements_base_cm": {"bust": 88.0, "waist": 62.0, "hips": 92.5, "thigh": 53.5},
        "gain_cm_per_kg": {"bust": 0.78, "waist": 0.91, "hips": 1.07, "thigh": 0.60},
        "base_cafe_visit_prob": 0.40,
        "sweet_tooth": 0.74,  # Justifies rich pastries as 'glucose allocation for cognitive expenditure'
        "denial_archetype": "logical_fallacy_debater",
        "personality_tags": ["brilliant", "composed", "dryly sarcastic", "perfectionist", "disciplined"],
        "known_secrets": {},
        "bio": (
            "Delphine's razor-tongued academic rival. Initially visits The Gilded Finch for quiet espresso while "
            "drafting debate briefs, only to find your earnest explanations of capybara diplomacy oddly soothing—"
            "and your heavy-cream pastries 'empirically necessary for prefrontal cortex glucose demand.'"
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
        "activity_pal": 1.30,  # Very low daily expenditure—hours motionless at telescope logs & equations
        "non_cafe_balance_kcal": 15,
        "measurements_base_cm": {"bust": 86.5, "waist": 64.0, "hips": 91.0, "thigh": 54.0},
        "gain_cm_per_kg": {"bust": 0.84, "waist": 0.95, "hips": 1.04, "thigh": 0.63},
        "base_cafe_visit_prob": 0.50,  # Loves sitting near the counter trading space facts for animal facts!
        "sweet_tooth": 0.90,  # Absentmindedly eats whatever warm pastry is set beside her notebook
        "denial_archetype": "absentminded_oversized_sweaters",
        "personality_tags": ["gentle", "introverted", "curious", "absentminded", "sincere"],
        "known_secrets": {},
        "bio": (
            "A soft-spoken astrophysics scholarship student who feels overwhelmed at elite parties but completely "
            "at home in your quiet corner of The Gilded Finch. Because she wears roomy sweaters and gets lost in "
            "equations while munching warm pastries you slide her way, she genuinely doesn't notice herself getting softer."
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
        "activity_pal": 1.46,  # Brisk walking on event days, long seated spreadsheet sessions otherwise
        "non_cafe_balance_kcal": 5,
        "measurements_base_cm": {"bust": 90.5, "waist": 65.5, "hips": 95.5, "thigh": 56.5},
        "gain_cm_per_kg": {"bust": 0.76, "waist": 0.94, "hips": 1.09, "thigh": 0.63},
        "base_cafe_visit_prob": 0.46,  # Dragged into café budget meetings by Delphine; stress-eats baked goods
        "sweet_tooth": 0.80,
        "denial_archetype": "stress_posture_excuse",
        "personality_tags": ["organized", "assertive", "dryly sarcastic", "hardworking", "practical"],
        "known_secrets": {},
        "bio": (
            "Organizes the Founders' Masquerade and Winter Charity Gala while fighting to keep Delphine from blowing "
            "the budget on imported chandeliers. Stress-eats your cinnamon brioches over her budget tablet without "
            "even looking down from her spreadsheets."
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
        "desc": "Warm amber lighting, plush leather booths, fogged windows smelling of browned butter and espresso—and you behind the counter drawing round baby animals in steamed cream while studying your ethology flashcards.",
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
        "desc": "Historic lecture theaters where major seminars meet—including your beloved elective seminar, ETHO-204: Comparative Mammalian Cuteness & Winter Fluff Adaptations.",
    },
    "ashdown_library": {
        "id": "ashdown_library",
        "name": "Ashdown Library",
        "is_cafe": False,
        "frequent_girls": ["saskia", "yselle", "leonie", "delphine"],
        "desc": "Towering oak bookshelves, quiet reading lamps, and a ground-floor study lounge where students often smuggle in Gilded Finch pastry boxes.",
    },
    "student_commons": {
        "id": "student_commons",
        "name": "Caldemere Student Commons",
        "is_cafe": False,
        "frequent_girls": ["ione", "leonie", "nessa", "elowen", "maelys"],
        "desc": "Bustling lounges, club tables, and event planning boards welcoming every student on campus.",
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
        "desc": "Caldemere's crystal-chandeliered historic mansion where Léonie and Delphine prepare the Founders' Masquerade and Winter Charity Gala.",
    },
}

CUTE_ANIMAL_FACTS: List[Dict[str, str]] = [
    {
        "animal": "Pallas's Cat (Manul)",
        "fact": "Pallas's cats put on dense autumn reserves and ultra-thick belly fur so they look twice as round, and they warm their paws by standing on their own fluffy tails!",
        "oblivious_line": "You blink earnestly over your textbook. 'Did you know Pallas's cats get super round every autumn? Our professor says spherical contours maximize thermal happiness!'",
    },
    {
        "animal": "Sea Otters",
        "fact": "Sea otters eat up to 25% of their body weight every single day to keep warm and hold paws while floating so they don't drift apart.",
        "oblivious_line": "You beam softly while wiping a milk pitcher. 'Sea otters eat a quarter of their whole weight every day! Having an extra pastry is basically responsible marine mammal behavior.'",
    },
    {
        "animal": "Alpine Marmots",
        "fact": "Alpine marmots spend all autumn sharing snacks with their best friends until their bellies jiggle when they trot across rocks.",
        "oblivious_line": "You tilt your head, completely missing the tension in the room. 'We watched a video of alpine marmots today! When they get soft around the middle, it means they're winning at autumn!'",
    },
    {
        "animal": "Harp Seal Pups",
        "fact": "Harp seal pups drink milk that is nearly 50% rich butterfat, turning them into blissful little white marshmallows in under two weeks.",
        "oblivious_line": "You slide an extra dollop of whipped breve cream across the counter. 'Seal milk is fifty percent butterfat, and baby seals have zero academic stress. I think there's a correlation.'",
    },
    {
        "animal": "Bumblebees",
        "fact": "Fuzzy bumblebees sometimes drink so much sweet flower nectar in the afternoon that they fall asleep right inside the petals with their little legs sticking out.",
        "oblivious_line": "You nod sympathetically as she stifles a full-bellied sigh. 'Bumblebees take little post-nectar naps inside flowers when they're full too. Nature really endorses second desserts.'",
    },
    {
        "animal": "Red Pandas",
        "fact": "When red pandas try to look intimidating, they stand on their hind legs and raise their front paws, which only makes them look ten times softer and more huggable.",
        "oblivious_line": "As she puffs up indignantly, you smile with pure, spacey sincerity. 'Whoa... when red pandas stand up to look scary, it actually just shows off how plush their tummies are. That's so neat.'",
    },
    {
        "animal": "Capybaras",
        "fact": "Capybaras are so calm and pleasantly plump that birds, monkeys, and ducks use them as warm living armchairs.",
        "oblivious_line": "You sketch a round oval in your margin. 'Capybaras never worry about sharp angles. Every animal in the rainforest wants to sit next to them because they look so cozy.'",
    },
    {
        "animal": "Eurasian Harvest Mice",
        "fact": "Tiny harvest mice eat sweet autumn berries until they barely squeeze into dried tulip bulbs to nap.",
        "oblivious_line": "You glance innocently at the straining seam she's tugging down. 'Harvest mice get a snug fit in their tulip beds by late October too! It keeps the draft out!'",
    },
]

SEMESTER_MILESTONES: Dict[int, Dict[str, str]] = {
    1: {
        "title": "Week 1: The Wager Begins",
        "summary": "Stung by your dreamy indifference, Delphine Vauclair makes her secret bet with Nessa—and begins visiting The Gilded Finch to corner you during your shifts.",
    },
    4: {
        "title": "Week 4: Midterm Study & Pastry Crunch",
        "summary": "Midterm exams hit Caldemere. Sleep drops, stress rises, and the girls start turning your café booths into all-day study headquarters.",
    },
    7: {
        "title": "Week 7: The Founders' Masquerade at Valecourt House",
        "summary": "Formal evening gowns tailored back in early September face the unforgiving truth of seven weeks of Gilded Finch butterfat—though nobody admits why the zippers stick!",
    },
    10: {
        "title": "Week 10: Chilly Late-Autumn & Lantern & Dice Open",
        "summary": "Crisp November winds drive everyone indoors toward hot breve lattes, while downtown's Lantern & Dice hosts its autumn tabletop championship.",
    },
    12: {
        "title": "Week 12: The 'Dear Heartbreaker' Paradox",
        "summary": "Campus gossip swirls around The Caldemere Whisper and Dear Heartbreaker, while winter coats and sweaters strain across softer silhouettes.",
    },
    14: {
        "title": "Week 14: Winter Charity Gala & End of the Wager",
        "summary": "The final week of autumn semester arrives at Valecourt House. The bet reaches its deadline—and feelings (along with couture seams) are stretched to the limit.",
    },
}
