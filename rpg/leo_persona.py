"""
Diversified Leo speech engine, vocal cadences, heroine-specific oblivious banter,
and an expanded 56-species 'Animals Are Cute Studies' (ETHO-204) fun-fact & foam-art library.
"""

import random
from typing import Dict, List, Any, Optional


def _entry(
    animal_id: str,
    animal: str,
    category: str,
    foam_art: str,
    fact: str,
    lines: List[str],
) -> Dict[str, Any]:
    return {
        "id": animal_id,
        "animal": animal,
        "category": category,
        "foam_art": foam_art,
        "fact": fact,
        "oblivious_lines": lines,
        "oblivious_line": lines[0],  # Backward-compatible primary key
    }


# ---------------------------------------------------------------------------
# 56 REAL CUTE-ANIMAL SPECIES, FUN FACTS, FOAM ART & 168 OBLIVIOUS LEO LINES
# ---------------------------------------------------------------------------
CUTE_ANIMAL_FACTS: List[Dict[str, Any]] = [
    _entry(
        "pallas_cat",
        "Pallas's Cat (Manul)",
        "winter_fluff",
        "a grumpy-cute spherical Pallas's cat with cocoa ear-tufts sitting on its own foam tail",
        "Pallas's cats pack on dense autumn reserves and the thickest, longest belly fur of any feline so they look twice as round, and they warm their toe-beans by standing directly on their own fluffy tails.",
        [
            "Leo blinks earnestly over his textbook. \"Did you know Pallas's cats get almost perfectly spherical every autumn? Our professor says round contours minimize heat loss and maximize winter contentment.\"",
            "Leo taps his pencil against a lopsided circle in his binder. \"When a manul steps onto its own fluffy tail to keep its paws toasty, biologists call that peak cold-weather engineering. Honestly, extra pastry layers feel pretty similar.\"",
            "Leo squints happily at the steamed milk pitcher. \"People think Pallas's cats look grumpy, but actually their low round ears are just built for hiding behind rocks while looking extra plush.\"",
        ],
    ),
    _entry(
        "sea_otter",
        "Sea Otters",
        "snack_sharing",
        "two chubby foam sea otters floating on whipped cream while holding tiny cocoa paws",
        "Sea otters eat up to 25% of their entire body weight every single day to fuel their internal warmth, keep a favorite rock in a loose underarm pocket, and hold paws while floating so they never drift apart.",
        [
            "Leo beams softly while wiping a milk pitcher. \"Sea otters eat a quarter of their whole body weight every day just to stay warm! Having a second pastry is basically responsible marine mammal behavior.\"",
            "Leo nudges a warm plate closer with quiet sincerity. \"Otters have a special loose pocket of skin under one arm just for storing snacks and their favorite pebble. Honestly, cardigan pockets are underrated.\"",
            "Leo dots two tiny cocoa noses side by side on the foam. \"When the current gets choppy, sea otters raft together and hold paws while they nap. Good company keeps everybody anchored.\"",
        ],
    ),
    _entry(
        "alpine_marmot",
        "Alpine Marmots",
        "winter_fluff",
        "a roly-poly alpine marmot holding a tiny cinnamon-stick biscuit between both paws",
        "Alpine marmots spend late summer and autumn sharing meadows with their closest family friends until their bellies visibly jiggle when they trot across flat sun-warmed boulders.",
        [
            "Leo tilts his head, completely missing the tension at the counter. \"We watched forty minutes of alpine marmots in ETHO-204 today! When their tummies sway as they trot, it means they're officially ready for first snow.\"",
            "Leo smiles dreamily while dusting powdered sugar. \"Marmots rub noses to say good morning and then spend six straight hours grazing side by side. Zero rushing, zero stress, maximum roundness.\"",
            "Leo glances innocently from his notes. \"Our textbook says the chubbiest marmot in the burrow acts like a warm living hot-water bottle for all its roommates all winter long.\"",
        ],
    ),
    _entry(
        "harp_seal_pup",
        "Harp Seal Pups",
        "round_proportions",
        "a marshmallow-white foam baby seal with three tiny vanilla-bean whisker dots on each cheek",
        "Harp seal pups drink mother's milk that is nearly 50% rich butterfat, gaining over two kilograms a day until they resemble blissful, whiskered white snow-marshmallows.",
        [
            "Leo slides an extra swirl of heavy breve cream across the wood. \"Harp seal milk is fifty percent butterfat, and baby seals have zero academic stress. I really think there's a scientific correlation.\"",
            "Leo leans on his forearms with pure, spacey admiration. \"Once harp seal pups get nice and round, they just lie on the snow blinking in the sunshine like little toasted marshmallows with whiskers.\"",
            "Leo checks the whipped-cream canister thoughtfully. \"A baby seal never worries about sharp angles. Being soft and insulated is literally their number-one survival superpower.\"",
        ],
    ),
    _entry(
        "fuzzy_bumblebee",
        "Fuzzy Bumblebees",
        "post_meal_nap",
        "a plump striped honey-foam bumblebee snoozing inside a swirled cream rosette",
        "Plump bumblebees sometimes drink so much sweet afternoon flower nectar that they get drowsy and fall fast asleep right inside the blossoms with their fuzzy back legs sticking out.",
        [
            "Leo nods sympathetically as she stifles a full-bellied sigh. \"Bumblebees take little post-nectar naps inside flowers when their tummies get full too. Nature really endorses resting after something sweet.\"",
            "Leo drizzles wildflower honey in a slow spiral. \"Sometimes two sleepy bumblebees hold each other's tiny feet while napping inside a hollyhock petal. That was my favorite slide all week.\"",
            "Leo watches a sunbeam on the counter. \"Aerodynamically, people used to joke bumblebees look too round for their tiny wings—but they vibrate their flight muscles to stay warm and fly just fine anyway.\"",
        ],
    ),
    _entry(
        "red_panda",
        "Red Pandas",
        "protective_fluff",
        "a standing red panda with cinnamon-sugar ear tufts and tiny raised marshmallow paws",
        "When red pandas try to look intimidating, they stand up on their hind legs and raise both front paws high—which inadvertently shows off their plush dark bellies and makes them ten times more huggable.",
        [
            "As she draws herself up indignantly, Leo smiles with pure, spacey sincerity. \"Whoa... when red pandas stand up tall to look fierce, it actually just shows off how plush they are. That's so neat.\"",
            "Leo dusts cinnamon stripes onto a brioche glaze. \"Red pandas evolved a special sixth 'false thumb' on their wrists strictly so they can hold bamboo snacks more comfortably while sitting down.\"",
            "Leo rests his chin on his wrist. \"In cold weather, red pandas curl their striped tails right over their faces like a giant fuzzy croissant pillow.\"",
        ],
    ),
    _entry(
        "capybara",
        "Capybaras",
        "cozy_nesting",
        "a serene round capybara soaking in caramel foam with a tiny candied orange dot balanced on its head",
        "Capybaras radiate such unbothered, pleasantly plump serenity that ducks, turtles, yellow-headed caracaras, and squirrel monkeys routinely use them as warm living armchairs.",
        [
            "Leo sketches a smooth oval in his margin. \"Capybaras never worry about posture or social hierarchies. Every animal by the river wants to sit next to them just because they're warm and peaceful.\"",
            "Leo sets down a steaming cup at an unhurried pace. \"In Japan during winter, capybaras sit shoulder-to-shoulder in yuzu hot springs with their eyes half-closed for hours. That's basically what a good café booth should feel like.\"",
            "Leo blinks calmly. \"When a capybara is really content, it makes gentle little clicking purrs almost like percolating espresso.\"",
        ],
    ),
    _entry(
        "harvest_mouse",
        "Eurasian Harvest Mice",
        "cozy_nesting",
        "a thimble-sized foam harvest mouse tucked snugly inside a hollow cocoa-dusted choux puff",
        "Tiny Eurasian harvest mice weigh barely as much as a coin, weave spherical grass nests the size of tennis balls, and feast on autumn berries until they barely squeeze inside tulip petals to nap.",
        [
            "Leo glances innocently at the snug seam she just tugged down. \"Harvest mice get a super cozy, snug fit inside flower petals by late autumn too! It keeps every bit of the chilly draft out.\"",
            "Leo holds his thumb and index finger an inch apart in quiet awe. \"A harvest mouse uses its tail like a fifth hand to steady itself while leaning into dandelions for pollen snacks.\"",
            "Leo smiles down at the pastry tray. \"They weave round little grass spheres suspended mid-air in wheat fields so the wind rocks them to sleep after dinner.\"",
        ],
    ),
    _entry(
        "shima_enaga",
        "Shima Enaga (Hokkaido Snow-Fairy Tit)",
        "winter_fluff",
        "a perfectly spherical snow-white milk-foam bird with three tiny dark-chocolate specks for eyes and beak",
        "Native to snowy Hokkaido, Shima Enaga birds fluff their pure-white chest feathers to trap pockets of warm air until their bodies turn into completely round, neckless little mochi balls with tails.",
        [
            "Leo holds up a margin doodle that is literally a circle with tiny wings. \"Look—when temperature drops in Hokkaido, Shima Enaga birds puff up until their necks vanish and they turn into flying daifuku mochi!\"",
            "Leo taps the milk steamer thoughtfully. \"Nine Shima Enaga birds will line up pressed tightly together on one snowy branch like sweet dumplings on a skewer so the middle ones stay extra toasty.\"",
            "Leo beams softly. \"In biology, turning spherical is the universal sign that an animal knows how to take care of itself in cold weather.\"",
        ],
    ),
    _entry(
        "quokka",
        "Quokkas",
        "cheek_pouches",
        "a grinning round-cheeked foam quokka holding a tiny mint-leaf garnish",
        "Rottnest Island quokkas look perpetually delighted because of their plump jaw muscles, chew succulent leaves softly for hours, and actually store reserve energy right in their sturdy little tails.",
        [
            "Leo watches her take another absentminded bite and smiles warmly. \"Quokkas always look like they're smiling widest right when their cheeks are full of fresh leaves. Honestly, eating good food makes every mammal photogenic.\"",
            "Leo flips an index card over. \"Did you know quokkas store extra emergency calories in their tails for lean weeks? Nature always plans ahead with backup reserves.\"",
            "Leo leans across the wood counter with zero guile. \"Quokkas have zero fear of visitors because their island doesn't have predators—they just hop up hoping you'll hang out quietly beside them.\"",
        ],
    ),
    _entry(
        "wombat",
        "Bare-Nosed Wombats",
        "round_proportions",
        "a barrel-shaped cocoa-foam wombat trotting solidly on four stubby little marshmallow legs",
        "Wombats are sturdy, barrel-shaped Australian burrowers with backward-facing pouches, reinforced cartilage rumps, and the unique digestive talent of producing neat cube-shaped droppings they stack like building blocks.",
        [
            "Leo pats a round loaf of brioche dough affectionately. \"Wombats are built like low, velvety little ottomans—pure cozy density. Nothing knocks a wombat off balance.\"",
            "Leo looks up from ETHO-204 Chapter 6 with shining eyes. \"Wombats take up to two weeks to digest a rich meal slowly, which lets them extract every single calorie out of tough grasses. Super efficient!\"",
            "Leo chuckles softly to himself. \"During bushstorms, wombats let echidnas and wallabies shelter inside their deep cool burrows. They're basically reluctant café hosts.\"",
        ],
    ),
    _entry(
        "ezo_momonga",
        "Siberian Dwarf Flying Squirrels (Ezo Momonga)",
        "cozy_nesting",
        "a wide-eyed puffball squirrel with outstretched pancake-like whipped-cream gliding folds",
        "Tiny Ezo Momonga flying squirrels have huge obsidian berry-eyes on silver-cream puffball bodies and cuddle up to ten squirrels deep inside cedar hollows during snowy months.",
        [
            "Leo cups both palms into a tiny sphere. \"An Ezo Momonga is basically ninety percent big dark eyes and soft winter fluff—when it tucks its gliding membrane in, it fits right inside a teacup!\"",
            "Leo pours steamed half-and-half gently. \"Instead of hibernating alone, dwarf flying squirrels pile into communal tree-hollow sleepovers so nobody ever gets cold toes.\"",
            "Leo points at the frosted windowpane. \"When they glide from pine to birch for snacks, they look like warm little silver pancakes floating through the snow.\"",
        ],
    ),
    _entry(
        "chinchilla",
        "Andean Chinchillas",
        "winter_fluff",
        "a velvety gray-cocoa puff chinchilla rolled in fine powdered sugar like a beignet",
        "Chinchillas grow 60 to 80 ultra-fine hairs from every single hair follicle—so impossibly plush that water cannot dry properly in their coat, so they bathe by rolling joyfully in fine volcanic dust.",
        [
            "Leo sifts powdered sugar over a tray of chouquettes. \"Watching powdered sugar land on pastry puffs always reminds me of chinchillas doing happy barrel-rolls in volcanic dust baths.\"",
            "Leo blinks thoughtfully. \"Human hair grows one strand per follicle, right? Chinchillas grow up to eighty! If you gently poke a chinchilla's side, your finger disappears into pure cloud.\"",
            "Leo smiles quietly. \"At high altitude in the Andes, chinchillas wedge themselves snugly into narrow rock crevices after snacking—a tight fit actually makes them feel secure.\"",
        ],
    ),
    _entry(
        "golden_hamster",
        "Syrian Golden Hamsters",
        "cheek_pouches",
        "a chubby-cheeked golden caramel-foam hamster clutching two whole toasted hazelnuts",
        "A hamster's dry, expandable cheek pouches reach all the way back to its shoulder blades and hips, allowing it to carry up to 20% of its total body weight in snacks back to bed in a single trip.",
        [
            "Leo slides a takeaway pastry box across the counter just in case. \"Hamsters can carry twenty percent of their whole body weight in snacks right in their cheeks so they can eat comfortably in bed later. I respect that level of planning.\"",
            "Leo watches someone hide a blush behind a napkin and nods approvingly. \"When hamsters find top-tier seeds, their cheeks puff out twice as wide as their ears. It's the happiest silhouette in nature.\"",
            "Leo organizes wooden stir-sticks neatly. \"Wild golden hamsters build a separate underground pantry room right next to their sleeping nest so midnight snacks require zero commuting.\"",
        ],
    ),
    _entry(
        "emperor_penguin_chick",
        "Emperor Penguin Chicks",
        "happy_waddle",
        "a pear-shaped silver-gray foam penguin chick waddling with tiny flipper wings held out",
        "Fluffy gray Emperor penguin chicks look like overstuffed pear-shaped down pillows, ride atop their parents' warm feet, and wobble together into giant round 'crèche' huddles after fish feedings.",
        [
            "Leo smiles warmly as someone shifts in a snug winter coat. \"Emperor penguin chicks have a pear-shaped little tummy pouch of down feathers that hangs right over their ankles to keep their feet warm!\"",
            "Leo sets a hot mug onto a coaster. \"After penguin chicks eat a huge meal of silverfish, they get so top-heavy and sleepy they waddle straight into the middle of the group hug and snooze standing up.\"",
            "Leo tilts his head earnestly. \"In Antarctica, having extra blubber and thick down isn't a flaw—it's literally passing thermal physics with honors.\"",
        ],
    ),
    _entry(
        "hazel_dormouse",
        "Hazel Dormice",
        "post_meal_nap",
        "a curled golden-brioche dormouse asleep in a circle with its fluffy tail tucked over its nose",
        "Tiny golden hazel dormice nearly double their summer body weight on autumn hazelnuts, blackberries, and sweet honeysuckle—then curl into tight balls and snore softly with tiny whistling breaths.",
        [
            "Leo gazes fondly at a tray of crescent rolls. \"Hazel dormice double their weight on hazelnuts and berries every autumn, then curl up looking exactly like glazed butter croissants and snore softly.\"",
            "Leo whispers as if trying not to wake the espresso machine. \"Even the word *dormouse* comes from sleeping! Eating sweet nuts until you're twice as soft and taking a four-month nap sounds pretty peaceful.\"",
            "Leo marks a star in his notebook. \"You can tell a hazelnut was opened by a dormouse because it carves a neat, smooth little circle around the shell—very polite table manners.\"",
        ],
    ),
    _entry(
        "arctic_fox",
        "Arctic Foxes",
        "winter_fluff",
        "a curled white-chocolate foam fox wrapping a giant plush tail around its tiny nose",
        "Arctic foxes turn snow-white in late autumn, increase their coat density by 200%, grow fur right onto the bottoms of their paws like built-in fuzzy slippers, and use their massive tails as nose-mufflers.",
        [
            "Leo glances toward the brisk campus breeze outside. \"Arctic foxes grow fuzzy fur right onto the soles of their paws before winter—built-in house slippers—and put on fifty percent extra fat insulation before December.\"",
            "Leo curls a whipped-cream swirl cleanly around the rim. \"When an Arctic fox curls up after dinner, its tail wraps completely around its middle and nose like a bespoke cashmere scarf.\"",
            "Leo blinks with earnest reassurance. \"Biologists found Arctic foxes don't even start shivering until minus seventy degrees Celsius! Good autumn meals really pay off.\"",
        ],
    ),
    _entry(
        "beluga_whale",
        "Beluga Whales",
        "round_proportions",
        "a smiling cream-white beluga whale with a round squishy foam forehead dome",
        "Called 'canaries of the sea' for their joyful chirps and whistles, beluga whales carry up to 40% of their weight as warm insulating blubber and have soft, squishy foreheads ('melons') that jiggle when they express emotion.",
        [
            "Leo gently taps the soft dome of a cream puff. \"Beluga whales have a super soft, squishy forehead cushion called a melon that visibly changes shape and wiggles whenever they chirp happily to their friends!\"",
            "Leo beams with zero self-awareness. \"Up to forty percent of a beluga whale is pure warm winter insulation, and everyone agrees they have the friendliest smile in the entire ocean.\"",
            "Leo refills the milk frother. \"Belugas blow underwater bubble rings strictly for fun and bump them gently with their noses. No ulterior motives at all.\"",
        ],
    ),
    _entry(
        "southern_viscacha",
        "Mountain Viscachas",
        "post_meal_nap",
        "a half-asleep round foam rabbit-chinchilla perched contentedly on a cocoa-dusted biscuit rock",
        "Andean mountain viscachas look like round, perpetually sleepy crossbreeds between chinchillas and long-eared rabbits, spending sunny mornings lined up along warm boulders with eyes blissfully shut.",
        [
            "Leo props his chin on one palm. \"Have you ever seen a mountain viscacha? It looks like a plush round rabbit that hit snooze five times and decided sunbathing on a warm stone beat every item on its schedule.\"",
            "Leo chuckles quietly. \"Even when photographers walk up close, viscachas keep their eyes ninety percent closed like sage old professors enjoying warm tea.\"",
            "Leo slides a cushioned stool a little closer. \"Viscachas always pick the sunniest ledge on the cliff to sit shoulder-to-shoulder after breakfast. Finding a good sunny booth is real instinct.\"",
        ],
    ),
    _entry(
        "american_pika",
        "Alpine Pikas",
        "snack_sharing",
        "a spherical ear-rounded 'potato rabbit' carrying a tiny sprig of lavender and mint",
        "Round, tailless alpine pikas ('whistling potato rabbits') don't hibernate; instead they make up to 14,000 foraging trips each autumn to cure fragrant wildflower 'haypiles' inside cozy rock pantries for winter tea-time.",
        [
            "Leo looks sympathetically at a stack of study binders. \"Pikas make fourteen thousand little trips every autumn stacking wildflowers into neat pantry piles so they can snack indoors all winter without going out in the snow!\"",
            "Leo sketches two tiny round ears on a circle. \"When a pika sits still on a cool rock, it pulls its paws underneath until it becomes a literal furry Russet potato that goes *'eep!'*\"",
            "Leo sets a small bonus biscuit beside the saucer. \"Pikas select specific tart flowers that preserve the rest of their winter pantry naturally. They're basically tiny alpine pastry chefs.\"",
        ],
    ),
    _entry(
        "honduran_white_bat",
        "Honduran White Bats",
        "cozy_nesting",
        "three tiny marshmallow-white puff bats snuggled side-by-side under a green matcha-dusted leaf",
        "Tiny Honduran white bats look like thumb-sized cotton balls with bright golden leaf-noses and ears; they neatly fold giant green heliconia leaves into waterproof tents and snuggle in a tight fuzzy row eating figs.",
        [
            "Leo lines up three tiny pearl-sugar chouquettes touching sides in a neat row. \"Look—Honduran white bats snip the veins of a big tropical leaf so it folds into a cozy green tent, then six of them squeeze side-by-side like little cotton puffs!\"",
            "Leo smiles softly. \"People think bats are spooky, yet Honduran white bats exclusively eat sweet ripe figs and cuddle together under emerald sunlight filtering through their leaf roof.\"",
            "Leo dusts white chocolate curls carefully. \"When a whole cluster of white bats breathes together under their leaf tent, they look like one single vibrating marshmallow.\"",
        ],
    ),
    _entry(
        "desert_rain_frog",
        "Desert Rain Frogs",
        "round_proportions",
        "a spherical cocoa-and-sugar-dusted round frog puff looking adorably indignant",
        "Namib desert rain frogs have impossibly round, short-limbed bodies coated in fine sand grains like powdered sugar on mochi, and their fierce defensive warning call sounds exactly like a tiny squeaky bath toy.",
        [
            "When someone lets out an indignant huff, Leo brightens in pure recognition. \"Oh! Have you heard a desert rain frog's war cry? It puffs up as round as a plum and makes the tiniest *meep* like a rubber ducky!\"",
            "Leo rolls a ball of choux pastry gently in coarse pearl sugar. \"Desert rain frogs have sticky bellies so fine white sand clings to them like powdered sugar on fresh doughnut holes.\"",
            "Leo nods solemnly. \"Being completely spherical actually reduces surface-area moisture loss in dry weather. Geometry is always on the side of round animals.\"",
        ],
    ),
    _entry(
        "gentoo_penguin",
        "Gentoo Penguins",
        "shy_sweetheart",
        "a dapper foam penguin earnestly holding out a single shiny chocolate espresso-bean 'pebble'",
        "Gentoo penguins spend hours inspecting rocky shorelines to find the single smoothest, prettiest pebble on the entire beach, then waddle over and bow earnestly to place it at the feet of someone they care about.",
        [
            "Leo carefully picks the warmest, golden-brownest pastry from the very center of the baking sheet and sets it in front of her without fanfare. \"Gentoo penguins spend all afternoon searching for the smoothest pebble to hand over. I figured center-tray brioche counts.\"",
            "Leo rubs a flour smudge off his cuff, completely missing her sudden blush. \"If the other penguin accepts the pebble, they put it right into their nest rim together. Very practical interior design.\"",
            "Leo blinks down at an espresso bean. \"Sometimes sneaky penguins try to pilfer a neighbor's nice pebble, so keeping an eye on your best scone is totally valid.\"",
        ],
    ),
    _entry(
        "rusty_spotted_cat",
        "Rusty-Spotted Cats",
        "shy_sweetheart",
        "a miniature fawn-colored foam kitten curled entirely inside a demitasse spoon",
        "Weighing barely one kilogram fully grown—about half a bag of pastry flour—the rusty-spotted cat of Sri Lanka and India is the smallest wildcat on Earth, light enough to nap comfortably on a single dry giant leaf.",
        [
            "Leo glances at a one-kilogram bag of cake flour on the prep counter in wonder. \"A fully grown adult rusty-spotted cat weighs almost the exact same as one bag of pastry flour—and still thinks it's a mighty jungle leopard!\"",
            "Leo sketches tiny spots with a fine pen. \"Even when they're adults with cat responsibilities, their voices stay tiny high-pitched kitten chirps forever.\"",
            "Leo smiles gently. \"They're super shy and nocturnal, so they spend all afternoon curled inside hollow logs waiting for things to quiet down. Honestly, very relatable.\"",
        ],
    ),
    _entry(
        "sand_cat",
        "Sahara Sand Cats",
        "shy_sweetheart",
        "a broad-cheeked kitten-faced foam cat leaving zero pawprints across cinnamon foam",
        "Desert sand cats keep wide, plush kitten-like faces for their entire adult lives and grow thick velvety fur over their paw pads so they neither burn their toes nor leave a single footprint behind.",
        [
            "Leo watches someone glide quietly into a seat and smiles warmly. \"Sand cats have dense velvet fur covering their paw pads so they walk without making a sound or even leaving footprints!\"",
            "Leo points at his textbook margin. \"Because their cheeks stay broad and fluffy with wide-set ears, biologists say adult sand cats have permanent neoteny—they look like round six-month-old kittens forever.\"",
            "Leo steams milk quietly. \"They get almost one hundred percent of the hydration they need right from their meals, though I still think hot chocolate beats desert beetles.\"",
        ],
    ),
    _entry(
        "koala",
        "Koalas",
        "post_meal_nap",
        "a round-eared silver-foam koala hugging the rim of the ceramic mug handle",
        "Koalas eat up to a full kilogram of eucalyptus leaves a day and then sleep up to 20 hours wedged snugly into tree forks, hugging cool smooth bark against their bellies in warm weather.",
        [
            "Leo watches someone lean back heavily into the café corner after finishing a tart. \"Koalas eat a massive meal and then sleep twenty hours wedged snugly into a comfortable tree fork to let everything digest peacefully. Peak efficiency.\"",
            "Leo polishes a ceramic mug handle. \"Did you know koalas have sturdy cushioned padding built right into their bottoms so sitting on hard wooden branches for hours still feels like an upholstered booth?\"",
            "Leo blinks slowly. \"Even adult koalas have fingerprints almost identical to humans—mostly used for holding onto snacks and good napping spots.\"",
        ],
    ),
    _entry(
        "fennec_fox",
        "Fennec Foxes",
        "cozy_nesting",
        "a tiny cream-colored fox face with oversized wafer-cookie ears and closed smiling eyes",
        "Pint-sized fennec foxes weigh less than a textbook, radiate excess heat through oversized six-inch ears, line their deep burrows with soft feathers and plant down, and actually purr like domestic cats when content.",
        [
            "Leo listens to the soft hum of the espresso grinder. \"Fennec foxes are the only foxes that actually purr like happy housecats when they're curled up somewhere safe and warm!\"",
            "Leo tucks two triangular almond tuiles onto a mousse cup like giant ears. \"Their ears are half as tall as their whole bodies, so when ten fennec foxes nap together in one feather-lined burrow, it's mostly ears and fluffy tails.\"",
            "Leo smiles shyly. \"They stay with the same family group their whole lives and take turns grooming each other's foreheads after dinner.\"",
        ],
    ),
    _entry(
        "dumbo_octopus",
        "Dumbo Octopuses",
        "happy_waddle",
        "a round dome-shaped berry-cream octopus with two cute ear-like side fins",
        "Deep-sea Dumbo octopuses gently flap two rounded ear-like fins protruding above their wide eyes, drifting unhurriedly over the seafloor like floating plush toys without an ink sac or an ounce of aggression.",
        [
            "Leo waves one hand in a slow, dreamy flutter. \"Dumbo octopuses don't even bother carrying an ink sac because nothing down there stresses them out—they just flap two little ear-fins and bob along gently.\"",
            "Leo pipes a round dome of vanilla chantilly cream. \"When a Dumbo octopus rests on the ocean floor, it wraps its webbed arms neatly around itself like a pleated bell skirt!\"",
            "Leo nods contentedly. \"Moving slowly conserves energy in cold environments. Honestly, rushing across campus feels overrated compared to Dumbo-octopus pacing.\"",
        ],
    ),
    _entry(
        "sugar_glider",
        "Sugar Gliders",
        "snack_sharing",
        "a tiny wide-eyed foam sugar glider hugging a drizzle of golden maple sap",
        "Named for their wholehearted devotion to sweet acacia gum, eucalyptus sap, and flower nectar, pocket-sized sugar gliders chirp like tiny puppies and sleep curled up seven-to-a-nest in leaf-lined hollows.",
        [
            "Leo adds an extra spoonful of maple glaze with reverent focus. \"Sugar gliders literally got their scientific common name because they love sweet sap and nectar more than almost anything on Earth. Having a sweet tooth is totally natural taxonomy!\"",
            "Leo taps his apron pocket gently. \"When sugar gliders feel safe with someone, they climb right into a warm shirt pocket and fall asleep purring and clicking softly.\"",
            "Leo beams. \"In chilly weather they go into cozy group torpor—basically an afternoon group cuddle that saves everyone's calories.\"",
        ],
    ),
    _entry(
        "pangolin",
        "Tree & Ground Pangolins",
        "shy_sweetheart",
        "a polite little foam pangolin standing on hind legs with front paws clasped bashfully together",
        "Pangolins walk exclusively on their hind legs using their heavy tails for balance while clasping both front paws together directly over their chests—looking exactly like shy Victorian guests about to ask a polite question.",
        [
            "Leo clasps his own flour-dusted hands briefly in front of his apron to demonstrate. \"Pangolins walk around on two legs holding their front paws politely together like they're working up the courage to ask if there's any cinnamon brioche left!\"",
            "Leo smiles warmly. \"If a social situation gets overwhelming, a pangolin simply curls into a neat, armored artichoke sphere until everyone calms down. Honestly, genius boundary-setting.\"",
            "Leo sketches overlapping little scales in his binder margin. \"Baby pangolins ride everywhere clinging flat onto the base of their mom's tail like tiny backpack commuters.\"",
        ],
    ),
    _entry(
        "atlantic_puffin",
        "Atlantic Puffins ('Sea Parrots')",
        "snack_sharing",
        "a tuxedo-patterned foam puffin holding a neat crosswise row of tiny candied orange strips",
        "Nicknamed 'clowns of the sea' for their bright orange beaks and earnest expressions, puffins have special backward-pointing spines on the roofs of their mouths allowing them to hold over a dozen fish neatly crosswise at once—their record is 62!",
        [
            "Leo balances three pastry tongs in one hand effortlessly. \"An Atlantic puffin once carried sixty-two little sand eels lined up neatly crosswise in its beak all at once! Carrying extra snacks back to the table is peak avian skill.\"",
            "Leo looks up earnestly. \"Baby puffins are officially called *pufflings*! They stay inside cozy turf burrows eating nonstop until they're too round and fluffy to squeeze out without rolling toward the sea.\"",
            "Leo smiles gently. \"Puffins return to the exact same grassy burrow every year and tap beaks together—biologists call it 'billing'—just to say *I'm glad you're back.*\"",
        ],
    ),
    _entry(
        "eurasian_red_squirrel",
        "Eurasian Red Squirrels",
        "winter_fluff",
        "a russet cinnamon-dusted squirrel with tall winter ear-tufts hugging an acorn cookie",
        "Every autumn, Eurasian red squirrels sprout dramatic inch-long ginger ear-tufts, thicken their coats into plush winter pelts, and line spherical moss-and-twig 'dreys' with soft thistle down and feathers.",
        [
            "Leo watches a maple leaf drift past the café glass. \"Eurasian red squirrels grow glorious fuzzy ear-tufts only in autumn and winter—like putting on seasonal earmuffs right when hazelnut season peaks!\"",
            "Leo grins sheepishly. \"Squirrels pretend to bury decoy nuts when they think somebody's watching so nobody steals their real dessert stash. Very clever snack security.\"",
            "Leo sets down a toasted hazelnut breve. \"Even the ones they forget to dig up turn into whole new oak and hazelnut groves next spring. Forgetting where you left snacks helps the ecosystem.\"",
        ],
    ),
    _entry(
        "dik_dik",
        "Kirk's Dik-Diks",
        "shy_sweetheart",
        "a miniature fawn-foam antelope with giant liquid dark-chocolate eyes and a tiny tuft crown",
        "Standing barely over twelve inches at the shoulder, miniature dik-dik antelopes have enormous glistening doe-eyes ringed in white, tiny plush crests on their heads, and stay devoted to one quiet partner in their shady thicket for life.",
        [
            "Leo measures barely a foot above the counter surface with one palm. \"A full-grown dik-dik antelope is scarcely taller than a tall travel thermos, with giant doe eyes and a soft little plush tuft right between its ears!\"",
            "Leo lowers his voice gently. \"When dik-diks get startled by loud noises, they dart into quiet bushes making a soft little *'zik-zik'* whistle through their noses. Big campus mixers would definitely scare them too.\"",
            "Leo smiles over the espresso bar. \"They mark the edges of their favorite quiet garden path and spend years peacefully snacking on the best blossoms together.\"",
        ],
    ),
    _entry(
        "manatee",
        "West Indian Manatees",
        "round_proportions",
        "a blissfully round gray-vanilla 'sea potato' floating upright beside a tiny sugar-leaf garnish",
        "Affectionately dubbed gentle 'sea potatoes' by marine researchers, manatees graze unhurriedly for up to eight hours a day, swim at a leisurely three miles per hour, and cluster around warm winter springs like spa regulars.",
        [
            "Leo stirs steamed milk in slow, hypnotic circles. \"Manatees graze peacefully for seven or eight hours every day and cruise at three miles an hour. Nobody has ever seen a manatee stressed about a deadline.\"",
            "Leo nods with sincere admiration. \"Despite looking so wonderfully round and buoyant, manatees actually have very little fat—they're mostly gentle, barrel-chested grazing tummy! Wait—that's literally temporary meal fullness!\"",
            "Leo sets a warm mug down carefully. \"As soon as water drops below twenty degrees Celsius, hundreds of manatees gather at warm natural springs just to float together in comfort.\"",
        ],
    ),
    _entry(
        "european_hedgehog",
        "European Hedgehogs",
        "winter_fluff",
        "a round dome of whipped cocoa cream dotted with soft toasted-almond slivers and a tiny berry nose",
        "Autumn hedgehogs must pack on hefty golden-brown fat pads before November frost so they can roll into snug, self-heating spheres inside deep oak-leaf nests until spring.",
        [
            "Leo pipes tiny chocolate peaks onto a round choux puff. \"Wildlife rescues actually weigh hedgehogs every October to make sure they're chubby enough! Under six hundred grams is too thin for a cozy winter nap.\"",
            "Leo listens to the rustle of dry leaves outside. \"Baby hedgehogs are called *hoglets*, and their little quills stay soft underneath until after they're born—nature is super considerate.\"",
            "Leo smiles earnestly. \"When a hedgehog smells a totally new sweet flavor it loves, it makes frothy little excitement bubbles and anoints its own sides so it smells delicious all afternoon.\"",
        ],
    ),
    _entry(
        "chevrotain",
        "Silver-Backed Chevrotains (Mouse-Deer)",
        "shy_sweetheart",
        "a teacup-sized round-bodied mouse-deer tiptoeing on tiny pencil-thin chocolate hooves",
        "The world's smallest hoofed mammals, mouse-deer combine plump little apple-shaped bodies with delicate pencil-thin legs, tiptoeing silently through forest clearings on the very tips of their miniature hooves.",
        [
            "Leo sketches an apple with four tiny stick legs and floppy ears. \"A chevrotain—a mouse-deer—is literally built like a warm furry apple walking on tiptoe hooves through quiet woods!\"",
            "Leo smiles with quiet kinship. \"For thirty years scientists thought the silver-backed chevrotain had vanished, when really it was just introverted and minding its own business snacking on fallen figs off the main trails.\"",
            "Leo slides a napkin over softly. \"Tiptoeing away from noisy crowds to eat sweet fruit in peace is peak chevrotain wisdom.\"",
        ],
    ),
    _entry(
        "ringed_seal",
        "Ringed Seal Pups",
        "cozy_nesting",
        "a round silver-ringed foam seal peeking happily out of a powdered-sugar igloo dome",
        "Ringed seals carve hidden dome-shaped 'snow lairs' beneath thick drifts over sea ice, giving their fluffy white pups a private, windproof snow-igloo nursery kept dozens of degrees warmer than the blizzard outside.",
        [
            "Leo shapes a dome of whipped chantilly over hot cocoa. \"Ringed seals build secret little snow-dome rooms under snowdrifts so their chubby white pups stay completely shielded from chilly wind—basically an Arctic booth nook!\"",
            "Leo blinks warmly at the fogged café window. \"Once a seal pup fills out inside its snow cave, it has a permanent spotted velvet coat patterned with pale rings like latte art ripples.\"",
            "Leo nods thoughtfully. \"Good insulation plus a draft-free nook solves ninety percent of winter problems.\"",
        ],
    ),
    _entry(
        "kiwi_bird",
        "Little Spotted Kiwis",
        "round_proportions",
        "a pear-shaped fuzzy cinnamon-foam kiwi bird with a long slender vanilla-bean beak",
        "Flightless New Zealand kiwis gave up wings entirely in favor of fuzzy hair-like feathers, heavy marrow-filled bones, cat-like whiskers at the base of their beaks, and a comforting pear-shaped silhouette.",
        [
            "Leo admires a plump pear tart in the display case. \"Kiwis evolved on islands without ground predators, so they basically decided flying was exhausting and became round, fuzzy pear-shaped walkers with whiskers instead!\"",
            "Leo taps his temple gently. \"Kiwis are the only birds on Earth with nostrils right at the very tip of their beaks—they sniff out good food in the dark like little feathered truffle hounds.\"",
            "Leo beams sincerely. \"Their feathers feel just like soft warm hair rather than stiff quills. Everything about a kiwi was designed for coziness over aerodynamics.\"",
        ],
    ),
    _entry(
        "pygmy_hippo",
        "Pygmy Hippos",
        "round_proportions",
        "a glossy chocolate-ganache baby pygmy hippo with tiny round ears flicking mid-wiggle",
        "Only one-tenth the weight of common river hippos, West African pygmy hippos are shy, glossy, round-bellied forest introverts who avoid big noisy herds in favor of solo fern snacks and quiet afternoon naps.",
        [
            "Leo glazes an éclair until it shines like dark satin. \"Unlike big river hippos that argue in huge noisy crowds, pygmy hippos are total introverts—they live quietly in mossy forests eating ferns and taking solo mud-spa naps!\"",
            "Leo wiggles two fingers slightly. \"When a baby pygmy hippo finishes drinking milk, its tiny round ears spin in full three-hundred-sixty-degree helicopter flutters out of pure satisfaction.\"",
            "Leo nods approvingly as someone settles deeper into her seat. \"Round, glossy, moisturized, and avoiding campus drama—pygmy hippos really figured life out.\"",
        ],
    ),
    _entry(
        "bushbaby_galago",
        "Mohol Bushbabies (Galagos)",
        "shy_sweetheart",
        "a saucer-eyed foam bushbaby peeking shyly over a curled cinnamon wafer leaf",
        "Palm-sized nocturnal bushbabies have enormous amber night-vision eyes, bounce up to two meters straight into the air like furry springs, and neatly fold their delicate ears down like paper origami before sleeping in groups.",
        [
            "Leo looks affectionately toward late-night reading notes on the table. \"Bushbabies are tiny nocturnal scholars with giant golden eyes—and before they curl up to sleep at dawn, they literally fold their ears flat like neat origami so nothing crinkles them!\"",
            "Leo mimics folding two tiny corners gently. \"Up to seven bushbabies sleep tangled together in one leafy tree hollow after spending all night snacking on sweet acacia gum.\"",
            "Leo smiles warmly. \"Even when they jump six feet straight up, they land completely silently on little padded fingertips.\"",
        ],
    ),
    _entry(
        "spotted_garden_eel",
        "Spotted Garden Eels",
        "shy_sweetheart",
        "three tiny polka-dotted cream-swirl eels peeking halfway up out of crushed cocoa sand",
        "Polka-dotted garden eels live in sunny sandy reef meadows, poking their upper halves out like swaying question marks to catch drifting snacks—and sinking shyly flush into their burrows in unison whenever anyone swims too close.",
        [
            "Leo pipes three curved little question-marks of cream side by side. \"Spotted garden eels never even leave their cozy burrows to eat—they just lean halfway out in the warm current, catch passing snacks, and duck right back down if things get awkward!\"",
            "Leo chuckles softly. \"Whole colonies of hundreds of little polka-dotted eels sway in the exact same direction while dining together without ever invading each other's personal bubble.\"",
            "Leo blinks happily. \"Staying tucked in your favorite spot while snacks drift straight to you is basically the dream setup.\"",
        ],
    ),
    _entry(
        "prairie_dog",
        "Black-Tailed Prairie Dogs",
        "snack_sharing",
        "two chubby tan-foam prairie dogs standing upright touching noses in a tiny 'boop'",
        "Round-tummied prairie dogs excavate multi-room underground towns complete with dedicated grass-lined bedrooms, listening alcoves, and dry food pantries—and greet family members with unmistakable nose-to-nose 'greet-kisses.'",
        [
            "Leo smiles brightly as two friends banter across the counter. \"Prairie dogs verify they're friends by touching front teeth and noses in little greeting kisses—and then they immediately go sit side-by-side nibbling sweet clover!\"",
            "Leo taps a diagram of burrow chambers. \"They engineer separate downstairs bedrooms, flood-proof nurseries, and snack pantries, plus they throw both front paws straight into the air doing 'jump-yip' stadium waves when the coast is clear.\"",
            "Leo glances fondly at a warm scone basket. \"By late October, prairie dogs get wonderfully pear-shaped so they can drowse through cold snaps with their best friends.\"",
        ],
    ),
    _entry(
        "woolly_bear",
        "Isabella Woolly Bear Caterpillars",
        "winter_fluff",
        "a fuzzy cinnamon-and-dark-cocoa banded puff ring curled peacefully on a saucer edge",
        "Fuzzy rust-and-black banded woolly bear caterpillars bustle across autumn footpaths looking for cozy bark crevices, curl into plush little doughnuts, and produce natural sweet cryoprotectant syrup to slumber safely through winter freezes.",
        [
            "Leo sprinkles alternating bands of cocoa and cinnamon sugar across foam. \"Every October on campus paths you see little cinnamon-and-black woolly bears hurrying toward leaf piles! Folklore says a wider middle band means a milder, cozier winter.\"",
            "Leo cups his hands gently. \"If you accidentally startle a woolly bear, it curls into the softest little fuzzy doughnut ring until it feels safe again.\"",
            "Leo nods in genuine wonder. \"They synthesize natural sugar alcohols right inside their cells so frost never hurts them—being extra sweet inside is literally winter armor.\"",
        ],
    ),
    _entry(
        "bearded_reedling",
        "Bearded Reedlings (Bearded Tits)",
        "round_proportions",
        "a perfectly round apricot-tinted foam bird doing a tiny two-reed split over caramel",
        "Plump, cinnamon-apricot bearded reedlings are tiny wetland puffball birds famous among wildlife photographers for gripping two separate reed stems at once—casually performing full gymnastic splits while feasting on fluffy reed seeds.",
        [
            "Leo turns his binder around to show a hilarious little sketch of a completely round bird doing the splits between two vertical lines. \"Bearded reedlings look like spherical apricot macarons with tails, yet they casually hold full splits between two reeds so they don't drop a single seed!\"",
            "Leo beams with pure admiration. \"Proof that being round and fluffy takes zero points away from flexibility and balance!\"",
            "Leo adds an apricot-glaze dot. \"All winter they switch their whole diet from insects over to soft, starchy reed seeds—even their stomach lining adapts specifically for winter carbs!\"",
        ],
    ),
    _entry(
        "axolotl",
        "Axolotls",
        "shy_sweetheart",
        "a pastel-pink strawberry-foam axolotl with feathery gill tufts and a tiny serene smile",
        "Axolotls exhibit lifelong neoteny—retaining their feathery external gill crowns, pudgy little hands, and upturned juvenile smile throughout adulthood rather than ever undergoing stressful metamorphosis onto dry land.",
        [
            "Leo pipes six tiny pink-cream gill fronds around a smiling foam face. \"Most amphibians go through stressful metamorphosis and leave the water, whereas axolotls looked at adulthood on dry land and decided to keep their baby gills and stay cozy underwater forever!\"",
            "Leo blinks serenely. \"Plus an axolotl's mouth naturally curves upward into a calm little smile twenty-four hours a day, especially right after vacuuming up dinner in one big *bloop*.\"",
            "Leo sets a strawberry cream tart down gently. \"Staying soft, unhurried, and true to your cozy habitat is honestly inspiring biology.\"",
        ],
    ),
    _entry(
        "klipspringer",
        "Klipspringers",
        "cozy_nesting",
        "a compact round-backed foam antelope poised neatly on tiny chocolate ballet-pointe hooves",
        "Tiny cliff-dwelling klipspringers stand permanently on the blunt tips of cylindrical hooves no wider than a dime, wear thick hollow-haired coats filled with insulating air pockets like bubble-wrap puffers, and never stray more than a few meters from their lifelong partner.",
        [
            "Leo glances down at low heels or ankle boots with innocent appreciation. \"Klipspringer antelopes literally walk on the very tips of dime-sized hooves like ballet dancers—and their coats are made of hollow air-filled hairs like built-in down puffer jackets!\"",
            "Leo smiles warmly. \"If a klipspringer lands hard on granite, that springy air-cushioned coat absorbs the shock completely. Plushness is great structural engineering.\"",
            "Leo wipes down the espresso wand. \"One klipspringer always keeps gentle watch on a sunny boulder while the other eats sweet blossoms undisturbed, then they trade spots fairly.\"",
        ],
    ),
    _entry(
        "silky_anteater",
        "Pygmy Silky Anteaters",
        "cozy_nesting",
        "a golden-caramel cotton-wisp puff curled around a cinnamon stick like a sleepy croissant",
        "No larger than a human hand and weighing under 400 grams, golden-furred silky anteaters spend their days curled into glistening butter-colored puffs high in silk-cotton trees where they blend invisibly into fluffy seed pods.",
        [
            "Leo holds up a warm golden butter croissant next to his open textbook photo—and they look uncannily alike. \"Look! When a pygmy silky anteater curls up to nap on a branch, it looks *identical* to a fresh golden butter croissant or a fluffy silk-cotton pod!\"",
            "Leo whispers delightedly. \"Their fur is as soft as spun silk so predators looking up think they're just round golden blossoms catching afternoon sun.\"",
            "Leo sets the croissant onto a warm porcelain plate. \"They never climb down to the noisy forest floor at all—they just travel branch-to-branch overhead living the quiet tree-canopy life.\"",
        ],
    ),
    _entry(
        "pom_pom_crab",
        "Pom-Pom Crabs (Boxer Crabs)",
        "protective_fluff",
        "a tiny biscuit-colored crab waving two fluffy white whipped-cream pom-poms",
        "Thumbnail-sized polka-dotted pom-pom crabs carefully carry a tiny living sea anemone in each front claw like miniature cheerleader pom-poms, waving them in little rhythmic figure-eights and sharing mopped-up food tidbits with both.",
        [
            "Leo pipes two tiny fluffy dollops of chantilly cream on either side of a caramel wafer. \"Pom-pom crabs carry a miniature sea anemone in each claw everywhere they walk—like tiny polite cheerleaders—and use them to mop up delicious snack crumbs!\"",
            "Leo chuckles with quiet delight. \"If a pom-pom crab ever loses one of its little anemones, it gently splits the remaining one in half until it regrows a matching pair so neither claw feels lonely.\"",
            "Leo slides an extra fork across the table. \"Sharing snacks with the tiny companions you carry around is top-tier mutualism.\"",
        ],
    ),
    _entry(
        "arctic_hare",
        "Arctic Hares ('Snow-Bun Spheres')",
        "winter_fluff",
        "a completely round white-chocolate cream sphere with two tiny folded-back marshmallow ears",
        "Despite having long runner's legs when sprinting, resting Arctic hares tuck all four paws inward and lay their black-tipped ears flat along their backs until they transform into windproof, perfectly spherical white 'snow-loaves.'",
        [
            "Leo points excitedly at two photos side by side in his binder. \"This is my favorite plot twist in mammalogy: running, an Arctic hare looks all legs—then the second it sits down to rest, *poof*, it tucks into a hundred-percent round snow-bun sphere!\"",
            "Leo beams across the counter. \"Whole groups of fifty Arctic hares sit together on snowy hillsides looking like trays of proofed white dinner rolls warming in the sun.\"",
            "Leo nods earnestly as someone pulls her cardigan sleeves over her hands. \"Tucking extremities inward cuts heat loss by almost a third. Cozy loaf posture is real science.\"",
        ],
    ),
    _entry(
        "southern_pudu",
        "Southern Pudús",
        "shy_sweetheart",
        "a toaster-sized chestnut-foam deer with white milk-foam fawn spots bouncing near a berry",
        "The world's smallest true deer, the Chilean southern pudú stands scarcely over a foot tall, barks softly when surprised, and actually climbs onto fallen slanted tree trunks just to reach ripe wild berries and plum blossoms.",
        [
            "Leo sets three fresh raspberries atop a mascarpone tart. \"Southern pudús are tiny forest deer barely taller than our toaster oven, and they love sweet berries so much they'll balance up slanted tree trunks on little hooves just to reach fruit!\"",
            "Leo smiles softly. \"When a baby pudú gets excited, it zooms in little low zigzags around mossy ferns and then hides behind a single fallen log.\"",
            "Leo shakes his head in fond awe. \"Tiny, round-hipped, shy around crowds, and endlessly motivated by fresh fruit—honestly our café mascot runner-up.\"",
        ],
    ),
    _entry(
        "sea_bunny",
        "Jorunna Parva ('Fluffy Sea Bunnies')",
        "round_proportions",
        "a petite snowy-white meringue puff dotted with tiny dark cocoa flecks and two plush bunny-ear plumes",
        "Measuring scarcely an inch long on Indo-Pacific reefs, *Jorunna parva* sea slugs look exactly like tiny plush white bunnies covered in soft velvety caryophyllidia rods, complete with two black-speckled sensory 'ears' and a fluffy tail rosette.",
        [
            "Leo delicately places two tiny dark-chocolate ear plumes onto a white cream dollop. \"Even ocean invertebrates decided bunny proportions were peak design—*Jorunna parva* sea slugs look like miniature velvet snow-bunnies crawling unhurriedly across coral!\"",
            "Leo peers closely at his foam sculpture with his tongue slightly out. \"Those two cute little bunny ears on top are actually rhinophores—chemical sensors that let them smell good snacks drifting through the water!\"",
            "Leo looks up with a serene grin. \"Convergent evolution keeps arriving at soft, round, and bunny-eared. You really can't argue with millions of years of data.\"",
        ],
    ),
    _entry(
        "japanese_dormouse",
        "Japanese Forest Dormice (Yamane)",
        "post_meal_nap",
        "a tiny cinnamon-striped foam dormouse sleeping upside-down under a biscuit twig",
        "Endemic to quiet Japanese mountain forests, miniature *Glirulus japonicus* dormice feast on sweet nectar and ripe persimmons while trotting upside-down underneath slender branches before curling into mossy spheres for winter.",
        [
            "Leo balances a cinnamon stick across the mug rim. \"Japanese dormice trot smoothly upside-down underneath tree branches looking for sweet persimmon juice and flower nectar, then curl into round little moss balls all winter!\"",
            "Leo smiles warmly. \"When they wake up slightly drowsy from torpor, they stretch all four tiny paws out first before reaching straight for honey-sweet fruit.\"",
            "Leo nods reassuringly. \"Autumn appetite spikes are completely hardwired in temperate forest mammals—fighting it would just confuse your hypothalamus!\"",
        ],
    ),
    _entry(
        "baikal_seal",
        "Baikal Seals (Nerpas)",
        "round_proportions",
        "an ultra-round silver-cream freshwater seal blinking enormous dark liquid eyes",
        "Living exclusively in freshwater Lake Baikal, nerpa seals are the roundest, widest-eyed pinnipeds on Earth—carrying extra buoyancy fat because freshwater provides less lift than ocean saltwater.",
        [
            "Leo taps his textbook diagram with genuine scientific awe. \"Freshwater gives less buoyancy than salty ocean water, right? So Lake Baikal nerpa seals evolved extra-thick, super-spherical blubber cushions so they float effortlessly like giant silver balloons with puppy eyes!\"",
            "Leo beams brightly while sliding over a rich breve latte. \"When a Baikal seal hauls out onto a sunny rock, it rolls slightly side-to-side like a waterbed and slaps its tummy happily with one flipper!\"",
            "Leo tilts his head. \"Honestly, extra roundness helping you float calmly through deep water sounds like a metaphor too, probably.\"",
        ],
    ),
    _entry(
        "black_footed_cat",
        "Black-Footed Cats",
        "shy_sweetheart",
        "a fierce-eyed miniature spotted foam kitten no bigger than a saucer",
        "Africa's tiniest wildcat stands barely eight inches high and weighs less than two loaves of brioche, curls inside cozy abandoned springhare burrows during daylight heat, and has an adorable round apple-head despite total feline confidence.",
        [
            "Leo chuckles fondly at a sharp glare across the counter. \"Have you seen Africa's black-footed cat? It's smaller than a plush pillow with the roundest little cheeks, yet it glares at wildlife cameras with total CEO confidence!\"",
            "Leo sets down a warm saucer. \"Instead of digging their own burrows from scratch, black-footed cats move into spacious pre-dug burrows and sleep snugly out of the midday sun.\"",
            "Leo smiles with zero sense of danger. \"Something being small, soft, and super fierce at the exact same time is peak animal charm.\"",
        ],
    ),
    _entry(
        "inca_tern",
        "Inca Terns",
        "happy_waddle",
        "a slate-gray cocoa foam seabird sporting two dramatic curled white-cream mustache twirls",
        "Sleek slate-gray Inca terns along Peru's coast grow spectacular, snow-white curled feather mustaches sweeping outward beneath both cheeks—and the longer, fluffier, and better-kept the mustache curls, the healthier and better-fed the bird.",
        [
            "Leo pipes two glorious little white-cream curls onto either side of a dark-chocolate truffle. \"Inca terns grow fancy curled white feather mustaches right under their cheeks, and biologists proved bigger curls mean they've been eating exceptionally well!\"",
            "Leo wipes a tiny milk-foam trace off his own thumb thoughtfully. \"Wait—so getting a little steamed-cream foam on your upper lip is technically a display of thriving foraging fitness.\"",
            "Leo nods proudly at his mocha garnish. \"Plus they court each other by offering silvery anchovies with dramatic little head bows.\"",
        ],
    ),
    _entry(
        "snow_leopard_tail",
        "Snow Leopards (Tail-Carriers)",
        "protective_fluff",
        "a pale silver-spotted foam snow leopard gently holding the tip of its own giant fluffy tail in its mouth",
        "Shy high-altitude snow leopards grow plush, meter-long tails as thick as wool bolsters and frequently walk around holding the fluffy tip of their own tail gently inside their mouths—keeping both their noses warm and their tails clean of snow.",
        [
            "Leo smiles with soft, dreamy delight. \"Snow leopards look so dignified from far away, yet cameras catch them all the time walking around gently carrying their own giant fluffy tails right in their mouths like comfort blankets!\"",
            "Leo wraps a warm paper sleeve neatly around a cup. \"That tail also stores reserve winter fat and wraps right across their nose during mountain winds.\"",
            "Leo looks up warmly. \"Even the most regal creatures on Earth need something soft to hold onto when nobody's looking.\"",
        ],
    ),
    _entry(
        "binturong",
        "Binturongs ('Popcorn Bearcats')",
        "snack_sharing",
        "a shaggy dark-cocoa foam bearcat curled beside a tiny caramelized popcorn puff",
        "Shaggy Southeast Asian binturongs live in trees eating ripe figs and naturally smell exactly like warm, freshly buttered movie-theater popcorn because of an aroma compound (2-AP) in their scent glands.",
        [
            "Leo inhales the warm butter aroma rising from the oven with shining eyes. \"Did you know binturongs—fluffy tree bearcats—naturally smell *identical* to warm buttered popcorn? Smelling like a bakery is peak rainforest evolution.\"",
            "Leo pipes a shaggy cocoa tail curl onto steamed cream. \"Binturongs use their plush prehensile tails like an extra arm to hang securely while eating sweet figs with both hands.\"",
            "Leo smiles dreamily. \"When a binturong feels completely relaxed around friends, it makes happy little chuckling purrs.\"",
        ],
    ),
    _entry(
        "scottish_highland_calf",
        "Fluffy Scottish Highland Calves ('Wee Coos')",
        "winter_fluff",
        "a caramel-ginger foam calf with sweeping fluffy bangs hiding both chocolate-dot eyes",
        "Baby Scottish Highland calves grow double-layered ginger plush coats and sweeping forelock bangs ("
        "dossans) instead of thick heavy fat layers, staying toasty in snowy glens like walking teddy bears.",
        [
            "Leo brushes his own stray bangs out of his eyes with a grin. \"Baby Highland calves have such thick, fluffy ginger bangs hanging over their eyes that farmers call it a *dossan*—it keeps winter sleet right off their eyelashes!\"",
            "Leo pats a golden brioche loaf fondly. \"Eight fluffy Highland calves huddling together in heather basically look like a basket of warm cinnamon rolls.\"",
            "Leo nods earnestly. \"Double-layered winter fluff means cold wind never even reaches skin level.\"",
        ],
    ),
    _entry(
        "bumblebee_bat",
        "Kitti's Hog-Nosed Bats ('Bumblebee Bats')",
        "shy_sweetheart",
        "a jellybean-sized cocoa foam bat with a tiny pink strawberry-glaze button nose",
        "Weighing just two grams—lighter than a single penny or a macaron shell—Kitti's hog-nosed bumblebee bat is the world's smallest mammal, roosting quietly in limestone caves in peaceful, spaced-out little clusters.",
        [
            "Leo holds up a single whole roasted coffee bean in quiet wonder. \"A full-grown bumblebee bat weighs barely more than ten coffee beans! It's literally a warm, flying jellybean with little ears!\"",
            "Leo whispers softly. \"They only fly out for twenty minutes at dusk and twenty minutes at dawn to grab a quick snack, then spend the other twenty-three hours resting indoors. Total introvert schedule.\"",
            "Leo dots a tiny pink sugar nose onto chocolate foam. \"Even at two grams, they still stay warm mammal temperature all day.\"",
        ],
    ),
    _entry(
        "japanese_snow_monkey",
        "Japanese Snow Monkeys (Jigokudani Macaques)",
        "cozy_nesting",
        "a rosy-cheeked foam snow monkey soaking up to its chin in steamed milk with snow-sugar on its head",
        "During heavy Nagano snowfalls, fluffy Japanese macaques trek straight to natural volcanic hot springs, sinking up to their chins in 40-degree mineral water with snow piling atop their heads while their cheeks flush rosy pink.",
        [
            "Leo watches the rosy warmth return to chilly cheeks inside the café. \"Snow monkeys in Nagano sit up to their chins in steaming hot springs with snow piling right on their heads until they look half-asleep and super rosy!\"",
            "Leo pours velvety hot white mocha carefully. \"Scientists actually measured their stress hormones before and after hot-spring soaks—cortisol drops twenty percent just from sitting somewhere warm with friends.\"",
            "Leo smiles warmly. \"Sometimes the younger monkeys roll real snowballs strictly for fun while the elders drowse in the steam.\"",
        ],
    ),
    _entry(
        "pygmy_marmoset",
        "Finger-Hugging Pygmy Marmosets",
        "snack_sharing",
        "a thumb-sized golden-lion foam monkey clinging happily around a cinnamon stick",
        "The world's tiniest monkeys measure barely five inches tall excluding their striped tails, wrap all four limbs snugly around branches (or caregivers' fingers), and tap special little wells in tree bark to sip sweet sap all afternoon.",
        [
            "Leo holds up his index finger thoughtfully. \"A baby pygmy marmoset can hug all four paws comfortably around one human finger like a warm little furry ring—and their favorite food on Earth is sweet tree syrup!\"",
            "Leo drizzles amber maple syrup over a scone. \"They patiently check their favorite sap wells every morning like regulars visiting an espresso bar.\"",
            "Leo chuckles softly. \"And they chatter in ultrasonic trills so quiet that loud predators can't even eavesdrop on their table talk.\"",
        ],
    ),
    _entry(
        "corsac_fox",
        "Steppe Corsac Foxes",
        "winter_fluff",
        "a round-faced silver-gold steppe fox squinting contentedly with plush cheek ruffs",
        "Central Asian corsac foxes grow luxuriously thick silver-buff winter cheek ruffs and calm, half-lidded expressions; lacking enthusiasm for digging in frozen soil, they happily move into roomy marmot burrows for winter shelter.",
        [
            "Leo sketches a very round, squinting fox face in his margin. \"Corsac foxes get such thick plush winter cheek fur on the snowy steppe that their faces turn into soft little triangles with sleepy eyes!\"",
            "Leo smiles at someone claiming a pre-warmed corner booth. \"Instead of digging exhausting new dens from scratch, corsac foxes politely borrow roomy marmot burrows whenever blizzards roll in. Work smarter, stay warmer.\"",
            "Leo slides a warm mug closer. \"Even their tiny paws stay muffled in fur against cold stone.\"",
        ],
    ),
    _entry(
        "elephant_shrew_sengi",
        "Round-Eared Sengis (Elephant Shrews)",
        "happy_waddle",
        "a spherical fawn-foam sengi wiggling a tiny curved chocolate-straw trunk nose",
        "Tiny round-bodied African sengis look like plush ping-pong balls on slender stilt legs with flexible, wiggling miniature elephant trunks, and they meticulously sweep tiny obstacle-free highways through fallen leaves to their favorite snack spots.",
        [
            "Leo sweeps two stray pastry crumbs off the counter with neat precision. \"Round-eared sengis spend hours every afternoon sweeping little miniature footpaths totally clear of twigs so nothing slows down their snack runs!\"",
            "Leo wiggles his pencil tip slightly. \"They have a tiny flexible miniature trunk nose that twists left and right sniffing out sweet berries and ants—on a body shaped like a round kiwi fruit!\"",
            "Leo beams sincerely. \"Keeping a clean, direct path between your desk and snacks is validated by field biology.\"",
        ],
    ),
    _entry(
        "valais_blacknose_lamb",
        "Valais Blacknose Lambs",
        "winter_fluff",
        "a cloud-like whipped-cream lamb with a dark-cocoa heart face and knee-patch boots",
        "Swiss Valais Blacknose lambs look like walking cumulus clouds of crimped ivory fleece with pitch-black velvet faces, black ear tips, and matching black 'knee-sock' patches—so friendly they trot right up to hikers for chin scratches.",
        [
            "Leo pipes a cloud of ivory chantilly cream around a dark chocolate truffle center. \"Valais Blacknose lambs from the Swiss Alps have pitch-black velvet faces hidden inside such massive white fleece curls you can't even spot where their eyes stop!\"",
            "Leo glances warmly at knee-high socks or winter knits. \"They even grow matching black wool patches right on their knees like built-in winter knee socks!\"",
            "Leo smiles peacefully. \"Swiss shepherds say they follow familiar people around alpine meadows strictly for company and afternoon treats.\"",
        ],
    ),

]


# ---------------------------------------------------------------------------
# 10 ROTATING LEO VOCAL CADENCES & CONVERSATIONAL DELIVERY MODES
# ---------------------------------------------------------------------------
LEO_SPEECH_CADENCES: List[Dict[str, str]] = [
    {
        "id": "margin_doodle_muser",
        "label": "Margin-Doodle Muser",
        "mannerism": "spins his flour-dusted ETHO-204 binder 180 degrees across the wood to point with a pencil eraser at a surprisingly adorable, round hand-drawn animal doodle",
        "claude_directive": (
            "Have Leo physically turn his open 'Animals Are Cute Studies' binder around to show a round little pencil doodle, "
            "speaking in gentle, wondering half-sentences that connect the doodle to cozy comfort without noticing anyone's embarrassment."
        ),
    },
    {
        "id": "precision_foam_sculptor",
        "label": "Toothpick Foam-Sculptor",
        "mannerism": "leans low over a ceramic mug with intense, quiet concentration—tongue barely peeking at the corner of his mouth—as he dots tiny cocoa whiskers with a wooden toothpick before looking up",
        "claude_directive": (
            "Have Leo speak softly mid-craft while sculpting tiny chubby foam ears or cocoa whiskers with a toothpick, "
            "treating foam-animal roundness like serious fine art before looking up with serene, unguarded warmth."
        ),
    },
    {
        "id": "dawn_bakers_logic",
        "label": "Dawn-Shift Baker's Logic",
        "mannerism": "brushes a dusting of pastry flour off his forearm and compares warm dough proofing, butter lamination, and pillow-soft crumb rise to happy autumn critters",
        "claude_directive": (
            "Color Leo's dialogue with cozy baker metaphors—comparing proofing brioche dough, warm browned butter, and soft pastry rise "
            "to how woodland animals puff up happily in cool seasons, completely missing any double meaning about waistlines."
        ),
    },
    {
        "id": "literal_comfort_solver",
        "label": "Literal-Minded Comfort Solver",
        "mannerism": "takes her flustered excuse, sarcastic remark, or complaint about 'shrinking fabric / humid air' at 100% earnest face value and immediately offers a sweet, practical comfort fix",
        "claude_directive": (
            "Have Leo take the girls' excuses (laundry heat, bad tailoring, sodium air, debate glucose) 100% literally and earnestly—nodding "
            "with genuine sympathy about campus dryers or stiff buttons while offering a warm cushion, napkin, or extra pastry to help."
        ),
    },
    {
        "id": "pebble_giver_deadpan",
        "label": "Pebble-Giver Deadpan Sincerity",
        "mannerism": "aligns brown-sugar packets neatly by shade and drops an accidentally heart-melting, unadorned compliment with zero awareness of how romantic it sounds",
        "claude_directive": (
            "Give Leo quiet, deadpan 'penguin-pebble' sincerity: he casually says something disarmingly sweet about how calm or bright the café feels "
            "whenever they stop by—or saves them the best center-tray pastry—then immediately pivots back to cute-animal trivia, oblivious to their blushes."
        ),
    },
    {
        "id": "flashcard_pop_quiz",
        "label": "Flashcard Pop-Quiz Enthusiast",
        "mannerism": "fishes a slightly crumpled, vanilla-scented index card out of his apron pocket and asks an earnest cute-animal trivia guess out of the blue",
        "claude_directive": (
            "Have Leo pull a hand-lettered ETHO-204 index card from his apron pocket and ask the girls an earnest, low-stakes guessing question "
            "about a cute animal's snacking or napping habits, beaming genuinely regardless of what they answer."
        ),
    },
    {
        "id": "quiet_barista_haven",
        "label": "Soft-Spoken Corner Introvert",
        "mannerism": "speaks a calm half-octave quieter than normal campus chatter while warming porcelain cups with hot water so the espresso stays cozy longer",
        "claude_directive": (
            "Emphasize Leo's gentle introversion: keep his sentences unhurried, soft-spoken, and observant of small cozy details "
            "(pre-warming porcelain mugs, watching steam curl, appreciating quiet one-on-one or small-group calm away from loud lecture halls)."
        ),
    },
    {
        "id": "protective_nest_host",
        "label": "Protective Cozy Nest-Builder",
        "mannerism": "notices a stifled sigh, shifted waistband, or loosened button and innocently assumes she must be chilly or tired from studying, sliding over a warmer mug sleeve",
        "claude_directive": (
            "When a character shifts her tight skirt, eases a button, or sighs from post-pastry fullness, have Leo notice the motion "
            "but misinterpret it with pure kindness as study fatigue or an autumn draft—offering a warmer spot or soothing refill."
        ),
    },
    {
        "id": "sleepy_afternoon_daydreamer",
        "label": "Sleepy Afternoon Daydreamer",
        "mannerism": "blinks slowly with a tiny smudge of cinnamon on his wrist, trailing off mid-sentence into a peaceful tangent about how smart animals nap after big lunches",
        "claude_directive": (
            "Give Leo a slightly sleepy, dreamy afternoon rhythm (from baking at 5:30 AM)—trailing off softly before sharing "
            "an affectionate observation about post-meal animal naps and unhurried comfort."
        ),
    },
    {
        "id": "nature_doc_narrator",
        "label": "Gentle Field-Note Observer",
        "mannerism": "glances out the paned glass at campus squirrels or steamed-milk swirls and narrates tiny happy details like a whisper-quiet nature documentary",
        "claude_directive": (
            "Have Leo briefly point out a tiny real-time detail—a plump campus squirrel outside the window, how whipped cream settles like snowdrifts, "
            "or how berries glaze—weaving an effortless cute-animal parallel into everyday café rhythm."
        ),
    },
]


# ---------------------------------------------------------------------------
# HEROINE-SPECIFIC OBLIVIOUS LEO BANTER (21 TAILORED LINES ACROSS ALL 7 GIRLS)
# ---------------------------------------------------------------------------
LEO_GIRL_SPECIFIC_BANTER: Dict[str, List[str]] = {
    "delphine": [
        "Leo looks straight past Delphine's practiced salon pose to admire her pearl cuff. \"Whoa, Delphine, that sheen looks just like a baby harp seal's winter coat under sunbeams. Super classy thermal reflection.\"",
        "\"You always sit up so straight at the counter, Delphine,\" Leo murmurs warmly while sliding her a tiny extra saucer of whipped mascarpone. \"Like an Inca tern guarding the best sunny ledge. Do you want a softer booth pillow for your back?\"",
        "When Delphine haughtily blames dry-cleaning humidity on her snug bouclé seam, Leo nods with solemn sympathy. \"Wool comes from sheep, and sheep fluff out in damp autumn air too. Here—warm brown-butter tart helps counteract fabric stress.\"",
    ],
    "nessa": [
        "Leo sets an extra warm cinnamon-dusted napkin beside Nessa's open psychology reader. \"Prairie dogs always station their smartest lookout at the sunniest corner of the meadow with plenty of clover snacks. Your booth has the exact same energy.\"",
        "\"Psychology and animal behavior overlap a ton,\" Leo tells Nessa brightly. \"In ETHO-204 we learned mammals bond twice as fast when they share rich carbs without making loud noises. That's probably why your booth feels so relaxing.\"",
        "As Nessa discreetly shifts her high-rise jeans waistband half an inch, Leo beams innocently. \"Golden hamsters always loosen their posture right before settling in for quality observation shifts.\"",
    ],
    "ione": [
        "Leo eyes Ione's post-workout appetite with genuine ethological respect. \"Sea otters burn calories so fast swimming that if they don't eat huge rich meals all afternoon, they actually get chilly. Honestly, I baked extra scones hoping you'd swing by.\"",
        "\"Kinesiology sounds awesome,\" Leo says earnestly, topping Ione's mug with a round foam bearded reedling doing the splits. \"Bearded reedlings are completely spherical little puff-birds and they can hold full splits between two marsh reeds while snacking!\"",
        "When Ione claims her snug track jacket is purely 'core glycogen supercompensation,' Leo nods happily. \"Right! Like alpine marmots before November! Muscle, fluff, winter fuel—nature counts all of it as winning.\"",
    ],
    "maelys": [
        "Leo lowers his voice automatically at Maëlys's window table, matching her quiet stillness with an unassuming smile. \"Sand cats walk so softly on velvet-furred paws they don't even leave footprints. I always notice you never rattle your saucer either—so I saved you the darkest cocoa bat puff.\"",
        "\"You observe the whole room without moving a muscle, Maëlys,\" Leo says softly, zero judgment in his warm eyes. \"Just like a Pallas's cat tucked behind a warm stone. Do you want me to warm up a second ganache cup before the draft picks up?\"",
        "When Maëlys dryly blames 'tedious European knit sizing' for her snug waistband, Leo tilts his head earnestly. \"Chinchillas love narrow, cozy rock crevices way better than wide-open spaces anyway. Snug tailoring seems pretty comforting.\"",
    ],
    "elowen": [
        "Leo crouches slightly behind the counter so Elowen's phone camera catches the best angle on the foam whiskers. \"Wait—let me add two tiny sesame-seed toe-beans on the left flipper! Baby Baikal seals always wave one flipper after lunch!\"",
        "\"Art History must have tons of round animals in Renaissance margins,\" Leo says happily as Elowen unfastens her stiff bottom cardigan button. \"Dormice in medieval manuscripts always look twice as plump in October panels!\"",
        "When Elowen blames the dorm dryers for shrinking her pleated skirt, Leo nods without a shred of doubt. \"High-heat tumble settings are basically artificial summer drought. Have a strawberry cream puff while your cardigan button relaxes.\"",
    ],
    "yselle": [
        "Leo aligns Yselle's porcelain saucer at a respectful ninety-degree angle beside her color-coded index cards. \"Pikas organize their winter wildflower pantries by stem type and nutritional density too. Seeing neat stacks honestly calms my brain right down.\"",
        "\"Our ethology reading says foraging mammals make much sounder decisions when blood glucose stays steady,\" Leo remarks earnestly, placing a warm pearl-sugar chouquette beside Yselle's fountain pen. \"So pastry cream is basically peer-reviewed debate prep.\"",
        "As Yselle stiffly argues that her straining plum waistcoat button is merely 'wool fiber contraction,' Leo blinks admiringly. \"Whoa, that sounded so logical. Emperor penguins rely on dense down compression to hold warmth during long speeches—well, penguin calls—too.\"",
    ],
    "leonie": [
        "Seeing Léonie scrolling event budgets at breakneck speed, Leo quietly sets a warm maple-glazed brioche and pre-buttered napkin right within blind reach of her free hand. \"Alpine pikas make fourteen thousand trips before winter banquets too, Léonie. Even pikas pause on sunny rocks to snack.\"",
        "\"You keep the whole campus running without anyone thanking you enough,\" Leo says with quiet, disarming sincerity, sculpting a tiny clipboard-holding foam wombat on her breve. \"Wombats share their sturdy burrows with the whole forest during storms. Please eat this while it's still warm.\"",
        "When Léonie groans that sitting over spreadsheets made her pencil skirt tight, Leo nods understandingly. \"Koalas evolved extra plush seating cushions specifically for long stationary shifts! Sitting comfortably takes real biological support.\"",
    ],
}


# ---------------------------------------------------------------------------
# DIVERSIFIED ACTION & SCENE SPEECH POOLS FOR LEO
# ---------------------------------------------------------------------------
LEO_SERVE_EXTRA_SPEECH: List[str] = [
    "With spacey, wholehearted care, you set down freshly made **{item_name}** alongside an extra tall cloud of heavy breve cream and a warm test-batch scone—murmuring earnestly that *{animal}* research proves extra autumn reserves keep stress hormones down.",
    "Brushing a dusting of flour off your wrist, you slide over **{item_name}** paired with a bonus golden scone from the center of the baking sheet, explaining softly, *\"Gentoo penguins always bring over the roundest pebble they can find, and center-tray scones stay warmest.\"*",
    "Tongue peeking slightly in concentration, you finish sculpting **{foam_art}** atop an extra-rich **{item_name}** with a complimentary butter scone on the side: *\"I accidentally whipped too much heavy cream while reviewing {animal} flashcards—wasting butterfat before winter feels anti-science.\"*",
    "You warm the porcelain plates first so nothing cools too fast, setting out **{item_name}** crowned with extra vanilla-bean breve cream and a flaky bonus pastry while musing dreamily, *\"Did you know {animal} never rush a warm afternoon meal? Take your time.\"*",
    "Beaming with quiet, introverted pride, you present **{item_name}** heaped with extra whipped cream and a fresh-out-of-the-oven scone: *\"Our ETHO-204 professor says cozy seasonal calories go straight toward thermal happiness. Plus this batch rose super round.\"*",
    "You carefully tuck an extra-generous swirl of heavy cream onto **{item_name}** and plate a warm bonus scone beside it, whispering earnestly, *\"Campus wind sounded chilly against the glass earlier—{animal} always pack on a little extra cushion when the breeze shifts.\"*",
    "Flipping a vanilla-smudged flashcard into your apron pocket, you serve **{item_name}** with double breve cream and a warm complimentary pastry: *\"I was practicing {foam_art} and wanted to make sure the proportions looked satisfyingly plush.\"*",
    "With zero awareness of anyone's waistline worries, you happily set down **{item_name}** overflowing with velvety cream alongside a warm house scone: *\"Honestly, watching people enjoy warm butter pastry makes the café feel as peaceful as a capybara hot spring.\"*",
    "You crouch slightly to check the wobble on **{item_name}**, satisfied by how generously the extra breve cream crowns the cup beside a golden bonus scone: *\"In pastry baking and {animal} biology, rounder domes always mean the proofing went right.\"*",
    "Sliding a soft napkin and an extra-loaded **{item_name}** (+ warm test-batch scone) across the wood, you smile quietly: *\"Loud lecture halls drain my battery fast, so thank you for testing my extra-rich batch with me.\"*",
]

LEO_SERVE_STANDARD_SPEECH: List[str] = [
    "Leaning low with a wooden toothpick, you put the finishing whisker dots on **{foam_art}** atop freshly prepared **{item_name}**, looking up with a soft, unassuming smile: *\"I tried matching the roundness from our {animal} slide today.\"*",
    "You set down warm, fragrant **{item_name}** decorated with **{foam_art}**, murmuring peacefully, *\"Take it while the browned butter's still warm—{animal} always seek out the coziest sun-spot right after foraging.\"*",
    "Wiping a tiny splash of steamed milk off your thumb, you present **{item_name}** topped with **{foam_art}** that wobbles gently on the cream: *\"Look how round the cheeks turned out on the foam! Almost true to {animal} scale.\"*",
    "With quiet, unhurried barista focus, you slide **{item_name}** and **{foam_art}** onto coasters aligned neatly within easy reach: *\"Whenever the oven timer dings, the whole room smells warm enough for a dormouse nap.\"*",
    "You turn the mug three degrees so **{foam_art}** faces upright on **{item_name}**, blinking earnestly: *\"I made sure not to skimp on the steamed cream—sharp angles don't suit {animal} foam art at all.\"*",
    "Smiling softly to yourself, you deliver **{item_name}** crowned with **{foam_art}**: *\"Funny how steamed whole milk naturally settles into soft little snow-bun curves if you pour it slow enough.\"*",
    "Setting **{item_name}** down gently so **{foam_art}** doesn't ripple, you add a tiny warm smile: *\"No rush at all—I'm just organizing sugar packets and reading up on {animal} habitats anyway.\"*",
    "You offer **{item_name}** finished with **{foam_art}**, nodding with sincere baker's satisfaction: *\"The crust laminated into twenty-seven little layers today—almost as dense as winter underfur!\"*",
]

LEO_TEA_AND_WALK_SPEECH: List[str] = [
    "You steep fragrant chamomile-and-lemon-balm cups (+15 kcal) in pre-warmed mugs and stroll unhurriedly along the maple-lined campus path, pausing every thirty steps to point out plump campus squirrels hiding acorns and sharing *{animal}* fun facts.",
    "Brewing soothing zero-surplus lemon-balm tea (+15 kcal), you offer to walk a slow loop in the fresh outdoor air—earnestly explaining that *{animal}* take gentle post-meal rambles to let cozy fullness settle before afternoon naps.",
    "You pour delicate herbal infusions (+15 kcal) with a sprig of fresh mint and wander quietly beneath the stone archways together, speaking softly about how *{animal}* navigate quiet trails far away from noisy crowds.",
    "Steeping light golden chamomile (+15 kcal) without a drop of heavy cream, you take a peaceful breather outside The Gilded Finch—pointing up at round puffed-up songbirds on the branches that remind you of *{animal}*.",
    "You pack warm herbal tea (+15 kcal) in paper sleeves for an easy, unhurried campus walk, chatting dreamily about *{animal}* foraging maps while any heavy post-pastry stomach fullness gently settles.",
    "Brewing calming lemon-balm tea (+15 kcal), you match your stride to a relaxed three-mile-per-hour 'manatee stroll' across the quad while sharing an affectionate tangent from your *{animal}* seminar notes.",
    "You steep light herbal tea (+15 kcal) to soothe full stomachs and step out into the crisp breeze, earnestly narrating how *{animal}* fluff their coats against autumn air as you walk side by side.",
]

LEO_SINCERE_MOMENT_SPEECH: List[str] = [
    "Setting your *{animal}* flashcards flat on the wood, you rub a flour smudge off the back of your neck with a quiet, unguarded smile—admitting softly that big campus crowds overwhelm you, so having familiar faces linger around your counter genuinely makes your whole week.",
    "You pause mid-sketch over your *{animal}* notes and look up with calm, disarming warmth: *\"I'm really bad at loud parties or small talk... but when you're sitting here, the quiet feels nice instead of lonely. I'm always glad when the door chime is you.\"*",
    "Aligning two warm porcelain coasters side by side, you speak with zero guile and complete penguin-pebble sincerity: *\"In ETHO-204 they talk about 'safe foraging company'—where animals finally drop their guard and relax. That's honestly how my shifts feel lately.\"*",
    "You brush a stray lock of hair back with a shy, quiet grin that makes you look unexpectedly handsome under the amber pendant lamp: *\"People usually hurry right past the counter once they grab caffeine. Having someone stay long enough to hear about {animal}... I really look forward to it.\"*",
    "Folding a fresh warm bakery napkin neatly, you look over with soft, earnest eyes: *\"I know I ramble about round woodland critters way too much. Thanks for never making me feel weird about it—this corner feels ten times warmer whenever you stop by.\"*",
    "You rest both forearms quietly on the counter edge, offering an unhurried, genuine smile: *\"I bake the morning test batches at five-thirty thinking about which flavors you'll actually enjoy most. That's probably my favorite part of the day.\"*",
    "Tucking your pencil behind one ear, you tilt your head with gentle, open fondness: *\"Sea otters pick familiar company so they don't drift off in choppy water. Campus gets pretty chaotic, so... I'm really glad you keep anchoring at my counter.\"*",
    "With quiet, soft-spoken sincerity—completely oblivious to how fast you just made someone's pulse jump—you say warmly, *\"You always look happiest right when you stop worrying about campus stuff and just relax here. Stay as long as you like, okay?\"*",
]

LEO_SCENE_OPENING_VIGNETTES: Dict[str, List[str]] = {
    "cafe": [
        "Afternoon light filters through the amber glass of **{loc_name}**, catching motes of cinnamon sugar and warm espresso steam. Behind the counter, you (**{player_name}**) wipe down a copper pitcher in a flour-dusted apron, your *Animals Are Cute Studies* (*ETHO-204*) binder open to a round margin doodle of **{animal}** ({foam_art} already sketched beside it)—quietly handsome, unassuming, and blissfully lost in your own cozy world.",
        "The scent of caramelized brown butter and freshly pulled espresso drifts into every corner of **{loc_name}**. Behind the bar, you (**{player_name}**) carefully practice piping **{foam_art}** onto a test cup while murmuring **{animal}** flashcards under your breath, radiating a peaceful, introverted calm that couldn't be further from campus social politics.",
        "Golden pendant lamps warm the polished wood counter of **{loc_name}** as trays of proofed brioche cool behind you. With a faint smudge of pastry flour on your sleeve and your *ETHO-204* textbook propped open to **{animal}**, you (**{player_name}**) neatly organize raw sugar packets by color—quietly handsome and 100% oblivious to how often eyes drift toward your counter.",
        "Rain-washed autumn daylight gleams across the fogged front windows of **{loc_name}**, sealing in the cozy bakery warmth of vanilla bean and toasted hazelnuts. Behind the espresso machine, you (**{player_name}**) add tiny penciled whiskers to a sketch of **{animal}** in your seminar margin while waiting gently for the afternoon rush to settle.",
    ],
    "lantern_dice": [
        "The tiny brass bell above **{loc_name}** chimes softly as you (**{player_name}**) wander down quiet aisles of acrylic paint pots and felt-topped gaming tables, earnestly searching for round woodland badger or **{animal}** figurines to use as visual scale props for your next *Animals Are Cute Studies* presentation.",
        "Inside **{loc_name}**, warm desk lamps illuminate rows of miniature terrain trees and polyhedral dice trays. Holding your *ETHO-204* binder open to **{animal}** and carrying a small white Gilded Finch pastry box from your earlier shift, you (**{player_name}**) inspect tiny sculpted critters with quiet delight.",
    ],
    "valecourt_formal": [
        "Warm crystal-chandelier light spills across the marble ballroom of **{loc_name}** during **{event_name}**. Stationed quietly behind the Gilded Finch artisan pastry and spiced-pie table in a neat rolled-sleeve dress shirt—with hand-lettered **{animal}** flashcards still peeking out of your breast pocket—you (**{player_name}**) carefully arrange miniature pastries as guests drift toward the aroma of browned butter.",
        "String-quartet music hums softly beneath the high ceilings of **{loc_name}** for **{event_name}**. Away from the crowded dance floor, you (**{player_name}**) tend the Gilded Finch dessert display with serene, unassuming poise, shaping whipped chantilly rosettes to resemble **{foam_art}** whenever the room gets too loud.",
    ],
    "after_close_hideaway": [
        "Once the brass **CLOSED** sign flips against the front glass downstairs, Delphine produces a private brass key and lures you (**{player_name}**) up the hidden cedar staircase into **{loc_name}**—insisting she needs an 'urgent private after-hours tasting audit.' Surrounded by warm fairy lights, deep plum velvet cushions, and vanilla candle glow, you happily set out a warm tray of leftover closing-shift pastries beside your open **{animal}** flashcards ({foam_art} already piped on a warm mug), completely oblivious to why she locked the mezzanine door behind you.",
        "Every daytime student has cleared out for the night when Delphine intercepts you (**{player_name}**) by the back roasting loft and ushers you upstairs into **{loc_name}**, claiming the acoustics up here are 'infinitely superior for reviewing flavor profiles.' Settling peacefully behind her private mezzanine espresso bar in your rolled-sleeve shirt, you line up warm closing-hour bakery treats and sketch **{animal}** ({foam_art})—100% blind to her calculated one-on-one wager ambush.",
        "Candlelight and low amber fairy bulbs shimmer across the deep velvet settee of **{loc_name}** after closing hours. Having let Delphine coax you upstairs alone with a whole warm box of tonight's leftover test-batch pastries, you (**{player_name}**) steam a velvety practice pitcher of **{foam_art}** while murmuring **{animal}** winter-insulation facts—never suspecting for a second that this entire secret parlor exists solely to make you fall for her.",
    ],
    "campus": [
        "Crisp campus breeze drifts across **{loc_name}**. {loc_desc} Tucked onto a quiet corner bench away from noisy foot traffic, you (**{player_name}**) sit with your *Animals Are Cute Studies* binder open to **{animal}** and a still-warm Gilded Finch bakery box of leftover test-batch pastries resting beside you.",
        "Slanted afternoon sun warms the stone paths of **{loc_name}**. {loc_desc} With a thermos of steamed breve milk, a small tin of test-batch cookies, and a fresh margin sketch of **{animal}** open across your lap, you (**{player_name}**) enjoy a quiet breather between *ETHO-204* lectures.",
        "Autumn leaves rustle softly across **{loc_name}**. {loc_desc} Leaning back peacefully on a sheltered bench, you (**{player_name}**) flip through index cards on **{animal}**—so softly absorbed in round-mammal trivia that you barely notice footsteps slowing down right in front of you.",
    ],
}


# ---------------------------------------------------------------------------
# NON-REPEATING SHUFFLE-DECK HELPERS FOR GAME STATE
# ---------------------------------------------------------------------------
def ensure_leo_speech_memory(game_or_dict: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    """Ensures a clean, JSON-serializable non-repeating memory dict exists inside game state."""
    if game_or_dict is None:
        return {"used_animal_ids": [], "used_lines": {}, "last_cadence_id": ""}
    if "used_animal_ids" in game_or_dict and "used_lines" in game_or_dict:
        game_or_dict.setdefault("last_cadence_id", "")
        return game_or_dict
    mem = game_or_dict.setdefault("leo_speech_memory", {})
    mem.setdefault("used_animal_ids", [])
    mem.setdefault("used_lines", {})
    mem.setdefault("last_cadence_id", "")
    return mem


def match_animal_from_text(text: str) -> Optional[str]:
    """If custom player dialogue names an animal species in our 56-species library, returns its ID."""
    lowered = text.lower()
    if not lowered.strip():
        return None
    for entry in CUTE_ANIMAL_FACTS:
        aid_words = entry["id"].replace("_", " ")
        base_name = entry["animal"].split("(")[0].strip().lower().rstrip("s")
        if aid_words in lowered or (len(base_name) >= 4 and base_name in lowered):
            return entry["id"]
    return None


def draw_fresh_animal_note(
    rng: random.Random,
    speech_memory: Optional[Dict[str, Any]] = None,
    preferred_category: str = "",
    preferred_id: str = "",
) -> Dict[str, Any]:
    """
    Draws a cute-animal entry from the 56-species deck without repeating until all 56 have cycled,
    and rotates among its 3 distinct oblivious dialogue lines.
    """
    mem = ensure_leo_speech_memory(speech_memory)
    used_ids: List[str] = mem["used_animal_ids"]

    if preferred_id:
        exact = next((a for a in CUTE_ANIMAL_FACTS if a["id"] == preferred_id), None)
        if exact is not None:
            chosen = dict(exact)
            if chosen["id"] not in used_ids:
                used_ids.append(chosen["id"])
            lines = chosen.get("oblivious_lines") or [chosen["oblivious_line"]]
            chosen["oblivious_line"] = rng.choice(lines)
            return chosen

    available = [a for a in CUTE_ANIMAL_FACTS if a["id"] not in used_ids]
    if not available:
        keep_tail = used_ids[-4:] if len(used_ids) > 4 else []
        used_ids.clear()
        used_ids.extend(keep_tail)
        available = [a for a in CUTE_ANIMAL_FACTS if a["id"] not in used_ids]

    if preferred_category:
        cat_matches = [a for a in available if a.get("category") == preferred_category]
        if cat_matches:
            available = cat_matches

    picked = dict(rng.choice(available))
    used_ids.append(picked["id"])

    used_lines_map: Dict[str, List[int]] = mem["used_lines"]
    line_key = f"animal_line_{picked['id']}"
    seen_idxs = used_lines_map.setdefault(line_key, [])
    lines = picked.get("oblivious_lines") or [picked["oblivious_line"]]
    candidate_idxs = [i for i in range(len(lines)) if i not in seen_idxs]
    if not candidate_idxs:
        seen_idxs.clear()
        candidate_idxs = list(range(len(lines)))
    chosen_idx = rng.choice(candidate_idxs)
    seen_idxs.append(chosen_idx)
    picked["oblivious_line"] = lines[chosen_idx]
    return picked


def draw_companion_animal_facts(
    rng: random.Random,
    exclude_ids: List[str],
    k: int = 2,
) -> List[Dict[str, Any]]:
    """Draws k additional non-overlapping cute-animal facts so Claude Sonnet 5.6 has rich variety."""
    pool = [a for a in CUTE_ANIMAL_FACTS if a["id"] not in set(exclude_ids)]
    if len(pool) <= k:
        return [dict(a) for a in pool]
    return [dict(a) for a in rng.sample(pool, k=k)]


def draw_leo_cadence(
    rng: random.Random,
    speech_memory: Optional[Dict[str, Any]] = None,
) -> Dict[str, str]:
    """Selects a fresh Leo vocal cadence / mannerism mode without back-to-back repeats."""
    mem = ensure_leo_speech_memory(speech_memory)
    used_lines_map: Dict[str, List[int]] = mem["used_lines"]
    seen = used_lines_map.setdefault("cadences", [])
    candidates = [i for i in range(len(LEO_SPEECH_CADENCES)) if i not in seen]
    if not candidates:
        last_one = seen[-1:] if seen else []
        seen.clear()
        seen.extend(last_one)
        candidates = [i for i in range(len(LEO_SPEECH_CADENCES)) if i not in seen]
    idx = rng.choice(candidates)
    seen.append(idx)
    cadence = LEO_SPEECH_CADENCES[idx]
    mem["last_cadence_id"] = cadence["id"]
    return cadence


def draw_from_speech_pool(
    pool_key: str,
    items: List[str],
    rng: random.Random,
    speech_memory: Optional[Dict[str, Any]] = None,
) -> str:
    """Draws a template string from a named Leo speech pool without repeating until all templates cycle."""
    mem = ensure_leo_speech_memory(speech_memory)
    used_lines_map: Dict[str, List[int]] = mem["used_lines"]
    seen = used_lines_map.setdefault(pool_key, [])
    candidates = [i for i in range(len(items)) if i not in seen]
    if not candidates:
        last_one = seen[-1:] if seen else []
        seen.clear()
        seen.extend(last_one)
        candidates = [i for i in range(len(items)) if i not in seen] or [0]
    idx = rng.choice(candidates)
    seen.append(idx)
    return items[idx]


def pick_girl_tailored_leo_remark(
    present_ids: List[str],
    rng: random.Random,
    speech_memory: Optional[Dict[str, Any]] = None,
) -> Optional[str]:
    """Returns a non-repeating heroine-tailored oblivious Leo remark for one of the girls in the scene."""
    valid_ids = [cid for cid in present_ids if cid in LEO_GIRL_SPECIFIC_BANTER]
    if not valid_ids:
        return None
    target_cid = rng.choice(valid_ids)
    pool = LEO_GIRL_SPECIFIC_BANTER[target_cid]
    return draw_from_speech_pool(f"girl_banter_{target_cid}", pool, rng, speech_memory)


# ---------------------------------------------------------------------------
# DESCRIPTIVE SLICE-OF-LIFE INTERACTION & LEO'S UNFAILING SOFTNESS OBSERVATIONS
# ---------------------------------------------------------------------------
HEROINE_SOL_TEXTURE_PROFILES: Dict[str, Dict[str, Any]] = {
    "delphine": {
        "soft_zones_early": "the smooth curve of her hourglass waist and the warm lower swell just beneath her navel",
        "soft_zones_mid": "her plush hourglass waist, softened upper arms, round cheeks, and generous couture-filling hips and thighs",
        "soft_zones_heavy": "her pillowy waist rolls, velvety double-curved cheeks, thick plush thighs, and the heavy, doughy-soft belly resting warmly over her lap beneath her full bosom",
        "slice_of_life_beats": {
            "feed": [
                "A flaky crescent of browned-butter pastry lands right on Delphine's collarbone as she savors another slow, velvet-eyed bite; leaning across the wood with a warm linen napkin, you gently brush a stray crumb from the edge of her saucer while watching the cushion beneath her settle deeper under her weight.",
                "Steam from her porcelain cup curls up past Delphine's long champagne-blonde waves as her shoulders drop half an inch out of their practiced salon poise, her knees pressing softly together while she reaches for one more glazed bite.",
                "Between quiet sips of velvety espresso foam, Delphine shifts her weight on the seat to find a more forgiving angle for her seams—her polished manicure lingering against her middle as the rich bakery warmth coaxes an unguarded, cozy sigh out of her.",
            ],
            "massage": [
                "Candlelight and warm espresso-bar air wrap around the two of you as Delphine holds her breath, her champagne-blonde hair spilling across her shoulders while your flour-warmed palms settle directly over her midsection in slow, unhurried clockwise circles.",
                "Up close, the faint scent of vanilla pastry cream and expensive Parisian perfume rises together as your warm thumbs trace gentle, steady arcs across Delphine's waist and tummy, feeling her tense posture melt inch by inch into the cushions.",
            ],
            "walk": [
                "Walking step-for-step beside you with both hands wrapped around her warm paper tea sleeve, Delphine lets her brisk campus-queen stride slow to your unhurried pace as crisp Canadian air brushes rose-pink color across her cheeks.",
                "As the two of you wander past quiet lamplit windows sipping fragrant herbal tea, every gentle step makes the fabric of Delphine's outfit move in a noticeably softer, fuller rhythm along her hips and waist.",
            ],
            "general": [
                "Lingering close enough to the counter that the amber pendant lamp catches gold highlights in her champagne-blonde hair, Delphine rests one forearm near your open *ETHO-204* binder while the quiet clink of porcelain fills the pause between classes.",
                "In the unhurried hush of the room, Delphine shifts closer on her seat, pretending to inspect your margin doodles while soaking in the warm brown-butter air and your calm, undivided company.",
            ],
        },
    },
    "nessa": {
        "soft_zones_early": "her relaxed natural waist and the warm, yielding curve of her lower tummy above her hip crests",
        "soft_zones_mid": "her squeezable flank love-handles, dimpling cheeks, cushioned upper arms, and cozy booth-filling hips and thighs",
        "soft_zones_heavy": "her deep, pillowy waist and flank rolls, plump rosy cheeks, wide plush hips, and heavy, doughy-soft belly settling comfortably over her lap",
        "slice_of_life_beats": {
            "feed": [
                "Propping one elbow beside her dog-eared psychology reader, Nessa dunks a warm corner of pastry straight through the thick cream foam, her amber eyes crinkling with contented amusement as she sinks deeper into the cushioned seat.",
                "A tiny smear of sweet glaze catches at the corner of Nessa's smile as she exhales a slow, cozy breath, hooking one ankle comfortably beneath the seat while every rich bite visibly melts away the last trace of lecture-hall tension.",
                "Between warm mouthfuls, Nessa leans sideways against the backrest with lazy café-regular familiarity, rubbing her thumb along the rim of her ceramic mug as her waistband hugs noticeably snugger around her middle.",
            ],
            "massage": [
                "Nessa props her head back against the cushion trying to keep her usual wry, teasing smirk—only for her breath to catch into a soft, involuntary hum the second your warm, steady palms press gently into the plush give of her tummy and sides.",
                "With her psychology binder pushed aside and the smell of cinnamon hanging in the warm air, your slow circular strokes sink smoothly into Nessa's waist and lower belly, coaxing all the tight post-meal pressure out of her posture.",
            ],
            "walk": [
                "Strolling side-by-side at an easy, unhurried pace with her herbal tea warming her palms, Nessa bumps your shoulder lightly whenever you point out a plump campus critter, her wavy chestnut hair swaying softly around her cheeks.",
                "As the fresh air cools the rim of her tea cup and her post-meal fullness settles comfortably down, Nessa walks close beside you with a relaxed sway that leaves every curve of her waist and hips unmistakable beneath her clothes.",
            ],
            "general": [
                "Resting her chin lazily in one palm beside the sugar jar, Nessa watches you work with warm, crinkling amber eyes, tapping a quiet rhythm against her mug in no hurry whatsoever to head back to campus.",
                "Sunlight catches the warm chestnut waves framing Nessa's face as she leans half an inch closer across the table to peek upside-down at your animal flashcards.",
            ],
        },
    },
    "ione": {
        "soft_zones_early": "her smoothing athletic midsection where crisp ab lines are giving way to warm, yielding tummy softness",
        "soft_zones_mid": "her cushioned waist, thick plush thighs and glutes pressing warmly together, and softer, rounder cheeks and shoulders",
        "soft_zones_heavy": "her broad, pillowy ex-athlete belly rolls, plush love-handles, dimpled arms, and lush, deeply cushioned thighs and hips",
        "slice_of_life_beats": {
            "feed": [
                "Bringing post-practice warmth right up to your table, Ione takes big, unpretentious bites of warm pastry and licks a drop of maple-butter glaze off her thumb with a bright grin, rolling her shoulders back as her seat creaks softly under her.",
                "Ione wraps both hands around her steaming mug between hearty mouthfuls, swinging one sneaker lightly against the footrest while a happy, well-fed flush spreads from her lightly tanned cheeks down to her collarbone.",
                "Setting down an empty fork only to eye the next warm piece you slide over, Ione exhales a deep, satisfied sigh that presses her belly and thighs noticeably firmer against every seam of her outfit.",
            ],
            "massage": [
                "Usually all kinetic motion, Ione goes unexpectedly still as your espresso-warmed palms settle over her midsection—letting out a low, blissed-out breath as your slow clockwise circles knead gently through the warm fullness of her stomach.",
                "Leaning back on her elbows so you can reach comfortably, Ione flushes under her sun-kissed tan as your thumbs trace smoothly from the center of her warm belly out toward her softened sides.",
            ],
            "walk": [
                "Matching her normally brisk athlete's stride down to your gentle three-mile-an-hour ramble, Ione sips her warm herbal tea beside you, breathing in the crisp Canadian air as her post-feast tightness eases into comfortable warmth.",
                "Walking close enough that her sleeve brushes yours along the quiet path, Ione stretches one arm lightly overhead between sips of tea—pulling her fabric taut across her softened midsection and fuller thighs.",
            ],
            "general": [
                "Resting both forearms comfortably near your notebook with tousled burgundy-red hair framing her bright emerald grin, Ione leans in close enough that you can feel the healthy post-gym warmth radiating off her.",
                "Drumming a cheerful beat on the wood beside her coaster, Ione cranes her neck happily to watch you dot tiny cocoa whiskers onto steamed milk foam.",
            ],
        },
    },
    "maelys": {
        "soft_zones_early": "her once-razor-trim lower abdomen and the smooth, newly cushioned flare of her pear-shaped hips",
        "soft_zones_mid": "her lushly widened pear hips, thick touching thighs pressing softly together, rounded lower tummy, and softer porcelain cheeks",
        "soft_zones_heavy": "her sweeping, plushly cushioned pear hips and heavy thighs, soft horizontal waist rolls, and doughy lower-belly fold resting warmly over her lap",
        "slice_of_life_beats": {
            "feed": [
                "With feline unhurried grace, Maëlys lifts each velvety spoonful of cream and pastry to her lips in near-total silence—only the soft, contented flutter of her dark lashes betraying how thoroughly she's indulging as her hips fill the cushion.",
                "Tucking a lock of her sleek raven bob behind one ear, Maëlys savors the rich sweetness bite by slow bite, shifting her crossed legs smoothly as the fabric clings more intimately around her thighs and lower waist.",
                "In the quiet corner glow, Maëlys sets her small fork down with a delicate porcelain clink and lets out a barely audible, velvet sigh of fullness, smoothing two pale fingers along the taut fabric at her hip.",
            ],
            "massage": [
                "In the hush of the warm room, Maëlys's cool silver-gray eyes widen a fraction before half-closing like a contented cat's as your warm, unhurried palms glide in gentle clockwise circles over her soft lower tummy and waist.",
                "Holding your wrist lightly at first as if to preserve her aloofness, Maëlys soon lets her grip soften completely, melting back into the seat cushions beneath the steady, soothing warmth of your hands.",
            ],
            "walk": [
                "Gliding silently beside you with her warm herbal tea cradled between both pale hands, Maëlys matches your quiet, crowd-free pace—her dark bob catching the breeze while her plush lower hips and thighs sway softly with every step.",
                "Away from campus noise, Maëlys sips her mint-scented infusion in peaceful companionship, noticing right alongside you how snugly her clothes continue hugging her hips and waist even as her stomach settles.",
            ],
            "general": [
                "Turning a thin silver ring slowly around her finger in the window light, Maëlys sits closer to your station than she ever does to anyone else on campus, letting the scent of espresso and vanilla drift between you.",
                "Without rattling her saucer once, Maëlys leans subtly across the polished wood, her cool gray gaze softening as she watches your pencil sketch round woodland critters.",
            ],
        },
    },
    "elowen": {
        "soft_zones_early": "her petite midriff beneath her full bust and the sweet, newly rounded little pooch below her navel",
        "soft_zones_mid": "her round cherub tummy, lush cardigan-straining bust, plump rosy cheeks, and soft thighs indenting her legwear",
        "soft_zones_heavy": "her pillowy-round cherub belly resting over her lap, ultra-plush top-curvy bust, chubby dimpled cheeks, and soft stacked waist rolls",
        "slice_of_life_beats": {
            "feed": [
                "Swinging her feet happily beneath the seat, Elowen spoons an extra dollop of whipped cream onto her pastry and gets a tiny fleck of vanilla right on the tip of her nose—giggling brightly as you reach over with a warm napkin to dab it off.",
                "Elowen's pastel hair ribbon bobs as she takes another ecstatic, rosy-cheeked bite, cradling the warm plate with both hands while her petite frame settles noticeably heavier and cozier into the cushion.",
                "Pausing only to snap a quick phone photo of your foam animal art, Elowen polishes off the rich crumbs and lets out a dreamy little 'mmph!' of pure sugar bliss as her tummy presses softly into her waistband.",
            ],
            "massage": [
                "Squeaking a tiny pink-cheeked 'eep!' at first touch, Elowen quickly goes putty-soft against the cushion as your warm, flour-dusted palms trace gentle, rhythmic circles across her round little tummy.",
                "Resting both small hands lightly over the backs of your wrists while her satin ribbon slips over one shoulder, Elowen lets out a sleepy, blissful sigh as your circular massage eases every bit of tight post-tart pressure.",
            ],
            "walk": [
                "Trotting happily beside you with both hands wrapped around her warm herbal tea cup, Elowen points out cloud shapes and chirps questions about your *ETHO-204* notes while her rosy cheeks glow in the fresh air.",
                "As her post-pastry tummy tightness settles gently during your slow walk together, Elowen bounces lightly beside your elbow—every petite, top-curvy contour of her bust, waist, and soft thighs hugging her outfit snugly.",
            ],
            "general": [
                "Leaning eagerly beside your prep space with her oversized sketchbook resting by her knee, Elowen beams up at you with sparkling sky-blue eyes while inhaling the sweet scent of cinnamon and warm milk.",
                "Twirling the end of a strawberry-blonde curl around one finger, Elowen watches your toothpick foam art with breathless studio-major admiration.",
            ],
        },
    },
    "yselle": {
        "soft_zones_early": "her long aristocratic waist where crisp tailored lines are softening into a smooth, yielding curve",
        "soft_zones_mid": "her waistcoat-straining bust, softened midsection, fuller porcelain cheeks, and wide, regal skirt-filling hips and thighs",
        "soft_zones_heavy": "her lushly cushioned regal hips and thick thighs, soft horizontal torso rolls, heavy bust, and doughy-soft belly draping over her lap",
        "slice_of_life_beats": {
            "feed": [
                "Aligning her pastry fork at ninety degrees before slicing off a neat geometric quarter, Yselle closes her violet eyes for one unguarded second as the warm brown-butter cream melts on her tongue—then immediately reaches for the next piece.",
                "Even while attempting to maintain ruler-straight Debate President posture, Yselle exhales a slow, velvet breath between rich bites, shifting her hips subtly on the seat as her tailored seams pull tighter around her.",
                "A tiny flake of pearl sugar clings to Yselle's lower lip while she reads over her fountain-pen notes, her composed expression softening visibly in the warm bakery glow as you slide a fresh warm napkin within easy reach.",
            ],
            "massage": [
                "Clearing her throat in a valiant attempt to treat it like a strictly clinical digestive procedure, Yselle flushes vivid rose across her porcelain cheekbones the instant your warm palms begin slow, soothing circles over her belly.",
                "Her ruler-straight spine finally yields against the cushion with a soft, trembling exhale as your steady, flour-warmed hands knead gently across the warm fullness and soft waist beneath her clothes.",
            ],
            "walk": [
                "Walking beside you with her silver-white hair streaming smoothly down her back and a warm cup of herbal tea held primly in both hands, Yselle lets her brisk parliamentary stride slow into a peaceful campus stroll.",
                "As the calming herbal infusion settles her stomach in the crisp air, Yselle glances down once at how snugly her outfit continues hugging her hips and bust with zero bloat excuse left to cite.",
            ],
            "general": [
                "Laying her fountain pen neatly parallel to her saucer, Yselle lingers by your quiet corner long after finishing her constitutional outline, visibly unwound by the gentle clink of cups and your soft-spoken calm.",
                "Sunlight catches Yselle's ruler-straight silver hair as she tilts her head slightly, listening to your earnest ethology musings with far warmer violet eyes than anyone at Debate Society ever sees.",
            ],
        },
    },
    "leonie": {
        "soft_zones_early": "her overworked waist and lower tummy where crisp executive tailoring now meets a warm, yielding cushion",
        "soft_zones_mid": "her cushioned midsection and squeezable flank love-handles, blazer-straining bust, rounder cheeks, and plush hips",
        "soft_zones_heavy": "her deep, pillowy torso and flank rolls, heavy bust meeting her upper belly, plump cheeks, and wide plush hips filling every inch of her seat",
        "slice_of_life_beats": {
            "feed": [
                "Setting her glowing event-planning tablet face-down for the first time all afternoon, Léonie takes a deep bite of warm pastry and lets her shoulders drop two full inches with a long, grateful sigh.",
                "Her high emerald ponytail sways as she reaches absentmindedly for another rich piece between quiet breaths, her brisk coordinator tension melting into cozy bakery warmth as the cushion gives softly beneath her hips.",
                "Brushing pastry flakes off her fingertips while you top off her warm cup, Léonie leans back for five peaceful minutes off the clock—her waistband and bodice hugging noticeably fuller around her middle.",
            ],
            "massage": [
                "Checking the clock once out of pure habit before surrendering with a crimson blush, Léonie leans back and melts completely as your warm, steady palms trace slow clockwise circles across her tight, full midsection.",
                "All the coiled deadline stress leaves Léonie's posture in one long, shaky exhale as your warm thumbs knead gently across her tummy and softened sides, leaving her rosy-cheeked and drowsily comfortable.",
            ],
            "walk": [
                "Tucking her schedule tablet away to hold a warm paper cup of herbal tea with both hands, Léonie slows her rapid coordinator power-walk down to your peaceful stroll along the quiet walkway.",
                "As her hasty post-meal fullness settles gently with each unhurried step beside you, the crisp fabric of Léonie's outfit still clings closely around her softened waist, flanks, and fuller hips.",
            ],
            "general": [
                "Pausing beside your counter where nobody is chasing her about gala invoices, Léonie exhales a quiet breath of relief as the aroma of vanilla and roasted espresso wraps around her.",
                "Resting one hip lightly against the stool edge with her dark-emerald ponytail over one shoulder, Léonie watches you organize sugar packets with an unguarded, fond half-smile.",
            ],
        },
    },
}


def build_descriptive_slice_of_life_interaction(
    cid: str,
    spot: Dict[str, Any],
    action_kind: str,
    animal_note: Dict[str, Any],
    rng: random.Random,
    speech_memory: Optional[Dict[str, Any]] = None,
    player_name: str = "Leo",
) -> Tuple[str, str]:
    """
    Builds a rich, tactile slice-of-life interaction beat AND ensures Leo ALWAYS notices
    when she is getting softer and ALWAYS mentions it out loud in warm, descriptive spoken dialogue.

    Returns:
      (narrative_prose_paragraph, ledger_summary_line)
    """
    prof = HEROINE_SOL_TEXTURE_PROFILES.get(cid, HEROINE_SOL_TEXTURE_PROFILES["delphine"])
    first_name = spot.get("name", cid.title()).split()[0]
    m = spot["metrics"]
    malf = spot["wardrobe_malfunction"]
    folds = spot.get("anatomy_folds", {})
    outfit_desc = spot["outfit"]
    stage = int(m.get("stage", 0))
    gain_kg = float(m.get("true_gain_kg", 0.0))
    bloat_cm = float(m.get("bloat_waist_cm", 0.0))
    bvg = str(m.get("bloat_vs_gain_state", "baseline_clean"))
    animal_str = animal_note.get("animal", "winter mammals")

    if action_kind in ("serve_rich_treat", "serve_to_capacity", "serve_over_capacity"):
        beat_cat = "feed"
    elif action_kind in ("massage_belly", "delphine_belly_habit"):
        beat_cat = "massage"
    elif action_kind == "light_tea_and_walk":
        beat_cat = "walk"
    else:
        beat_cat = "general"

    sol_beat = draw_from_speech_pool(
        f"sol_beat_{cid}_{beat_cat}",
        prof["slice_of_life_beats"][beat_cat],
        rng,
        speech_memory,
    )

    if stage >= 5 or gain_kg >= 18.0:
        zone_desc = prof["soft_zones_heavy"]
    elif stage >= 2 or gain_kg >= 4.5:
        zone_desc = prof["soft_zones_mid"]
    else:
        zone_desc = prof["soft_zones_early"]

    # Tactile/visual cue of what Leo notices right now in this interaction
    if beat_cat == "massage":
        if gain_kg >= 18.0:
            notice_prose = (
                f"Even as the tight post-meal pressure eases beneath your warm palms, your fingers sink knuckle-deep into "
                f"the unmistakable, pillowy-thick plushness of {zone_desc}—feeling how luxuriantly doughy and yielding her "
                f"curves have grown underneath {outfit_desc}."
            )
        elif gain_kg >= 8.0:
            notice_prose = (
                f"Right under your warm, circular strokes, you immediately feel how even as temporary meal tightness melts away, "
                f"there is a deep, plush cushion across {zone_desc}—yielding beneath your palms like warm, double-proofed brioche dough."
            )
        elif gain_kg >= 1.8:
            notice_prose = (
                f"As your warm palms glide slowly across her middle, you immediately notice how much smoother and more yielding "
                f"{zone_desc} feel under your fingers compared to before—any sharp muscle edge replaced by a gentle, squeezable layer of real softness."
            )
        elif bloat_cm >= 0.6:
            notice_prose = (
                f"Under your warm circular strokes, you immediately notice how her usually flat stomach has rounded out into a warm, "
                f"yielding post-pastry cushion beneath {outfit_desc}, softening smoothly under the heel of your palm as she exhales."
            )
        else:
            notice_prose = (
                f"Even at her trim baseline, your warm hands immediately feel the subtle, velvety give of her relaxed tummy and waist "
                f"softening comfortably beneath your palms as all the campus stiffness melts out of her."
            )
    elif beat_cat == "walk":
        if gain_kg >= 18.0:
            notice_prose = (
                f"Glancing over with warm, unhurried attention as you walk together, you can't help noticing that even as her stomach "
                f"settles comfortably, {zone_desc} sway with plush, heavy softness inside her snug {outfit_desc} with every gentle step."
            )
        elif gain_kg >= 8.0:
            notice_prose = (
                f"Walking right beside her as the herbal tea settles her post-meal fullness, your eyes catch how {zone_desc} keep "
                f"filling out her {outfit_desc} with genuine, round, lasting softness that doesn't walk off at all."
            )
        elif gain_kg >= 1.8:
            notice_prose = (
                f"Even as the fresh air and warm tea settle her stomach down, you notice right away in the daylight how {zone_desc} "
                f"hold a visibly gentler, rounder, un-toned curve inside her {outfit_desc} than they used to."
            )
        else:
            notice_prose = (
                f"Walking side by side as her warm tea settles in, you notice the gentle, cozy softening around her waist and relaxed "
                f"posture whenever she lingers away from campus stress with you."
            )
    else:
        if gain_kg >= 18.0:
            notice_prose = (
                f"Watching her from just across arm's reach, your gaze lingers warmly on how {zone_desc} press and pillow softly against "
                f"every seam of {outfit_desc} ({folds.get('summary_badge', 'plush rolls')}), her cheeks dimpling rounder with every breath."
            )
        elif gain_kg >= 8.0:
            notice_prose = (
                f"Up close in the warm light, you immediately notice how {zone_desc} have grown unmistakably fuller and plusher—her "
                f"{outfit_desc} hugging a soft, squeezable curve at her waist and hips while her cheeks look noticeably rounder."
            )
        elif gain_kg >= 1.8:
            notice_prose = (
                f"Leaning close with your usual quiet attentiveness, you notice right away how {zone_desc} are smoothing out and filling "
                f"her {outfit_desc} with a cozy, unmistakable new softness that wasn't there a couple weeks ago."
            )
        elif bloat_cm >= 0.6 or bvg == "bloat_only":
            notice_prose = (
                f"Looking over with earnest baker's attentiveness, you immediately spot how her warm, treat-filled tummy is pressing a "
                f"soft, rounded little curve right against {outfit_desc}, easing out her waist into a cozy post-pastry cushion."
            )
        else:
            notice_prose = (
                f"Looking closely at her across the warm counter light, you notice even the subtle, early softening of her cheeks and "
                f"waistline as rich café treats begin coaxing her trim frame toward cozier curves."
            )

    # Leo's direct spoken mention — ALWAYS spoken out loud, warm, earnest, and richly descriptive
    if gain_kg >= 18.0:
        spoken_pool = [
            f"\"Whoa, {first_name}... you're getting so wonderfully soft lately,\" you murmur with completely earnest, glowing admiration, gesturing gently toward the plush give of her waist and cheeks in her snug outfit. \"Even when you just shift on the cushion, your cheeks, your arms, and the soft rolls around your waist press into the fabric like warm, double-proofed sweet brioche—just like {animal_str} at peak cozy winter plushness. It looks super comfortable on you.\"",
            f"\"I keep noticing every time you stop by, {first_name}—you've gotten way softer and rounder all over,\" you say warmly, zero judgment and pure baker's awe in your voice as you look at how deeply her curves fill out her clothes. \"Look how snugly your seams hug your hips and how pillowy your tummy settles over your lap now, like whipped mascarpone cream. Honestly, that's textbook cozy mammal thriving.\"",
            f"\"You really are getting softer every single week, {first_name},\" you tell her with an affectionate, unguarded smile, nodding toward her rosy full cheeks and cushioned waist rolls. \"Your waist and thighs have that warm, doughy-soft cushion where the cloth indents right in, kind of like {animal_str} curled up for December. You look ten times cozier and happier like this.\"",
        ]
    elif gain_kg >= 8.0:
        spoken_pool = [
            f"\"Hey, {first_name}, have you noticed how much softer you're getting lately?\" you ask with gentle, disarming sincerity, nodding toward the snug pull of her outfit across her waist and hips. \"Your cheeks are noticeably rounder when you smile, and your waist and hips have this super plush, velvety cushion pressing against your seams now—just like {animal_str} building up warm autumn reserves. It really suits you.\"",
            f"\"You're getting noticeably softer all over, {first_name},\" you say warmly, resting your chin on your wrist with pure earnestness as you take in her fuller silhouette. \"Even before a big meal, your upper arms, thighs, and lower tummy fill out your clothes so softly—like sweet cream dough right when it finishes rising. You look really healthy and cozy.\"",
            f"\"I noticed right when you sat down today, {first_name}—your waist and sides have gotten way softer and squishier than last month,\" you mention affectionately, completely oblivious to how brightly you're making her blush. \"The way your waistband indents into that soft curve on your hips reminds me of {animal_str} fluffing out for cold weather. My baking is definitely sticking with you in the best way.\"",
        ]
    elif gain_kg >= 3.6:
        spoken_pool = [
            f"\"Oh—{first_name}, you're definitely getting softer lately,\" you say with a warm, observant smile, glancing gently from her smoother jawline down to the snug contour at her waist. \"All those sharp campus edges around your middle smoothed right out, and you've got the cutest soft little lower-tummy curve and fuller hips filling out your clothes now—just like {animal_str} settling into autumn snack season.\"",
            f"\"I can really tell you're getting softer week by week, {first_name},\" you remark earnestly while setting a warm napkin beside her hand. \"Look how gently your waist curves out below your ribs now, and how much more snugly your outfit hugs your hips and thighs without any loose slack. It has that warm, proofed-pastry softness to it.\"",
            f"\"You know, {first_name}, your cheeks and your waist look noticeably softer today than they did a little while back,\" you mention with quiet, genuine fondness. \"There's a really cozy, yielding little cushion right below your waist seam now—kind of like {animal_str} right when they start storing up sweet seasonal calories.\"",
        ]
    elif gain_kg >= 1.2:
        spoken_pool = [
            f"\"Hey, {first_name}, I think you're starting to get noticeably softer around the middle,\" you say with quiet, earnest warmth, looking attentively at the smooth, un-toned drape of her waist. \"Those sharp, tense lines at your waist have smoothed into a much gentler, softer curve inside your outfit—just like {animal_str} relaxing once good foraging starts.\"",
            f"\"You're getting a little softer lately, {first_name}—I noticed it right away when you shifted on the seat,\" you tell her with an unassuming, fond smile. \"Your waist and hips fill out the fabric more smoothly now, with a really gentle, warm give instead of looking all taut and stressed from classes.\"",
        ]
    elif bloat_cm >= 0.6:
        spoken_pool = [
            f"\"Whoa, look how soft and round your tummy got after eating, {first_name},\" you say with completely earnest baker's pride, glancing affectionately at the warm, yielding swell pressing against her waistband. \"Your stomach went from all taut to this super cozy, soft little pastry cushion right under your top—just like {animal_str} right after a rich afternoon feast. If you keep enjoying batches like this, that softness is going to stick around for sure.\"",
            f"\"I can always tell when a batch turned out rich enough because your middle gets visibly softer and rounder right away, {first_name},\" you murmur warmly, nodding toward how snugly her waistband hugs her warm post-treat tummy. \"It has such a gentle, warm give to it now—exact same post-snack roundness {animal_str} get before an afternoon nap.\"",
        ]
    else:
        spoken_pool = [
            f"\"You always look like you're starting to soften up the second you sit down with warm pastries here, {first_name},\" you say with quiet, observant warmth, smiling at her relaxed cheeks and gentle waist contour. \"Even the faintest extra softness in your cheeks and around your waist makes you look ten times cozier—just like {animal_str} trading winter stress for warm shelter. Keep letting me bake for you and you'll be even softer soon.\"",
            f"\"I noticed right away how much softer your cheeks and waist look once you're warmed up here, {first_name},\" you mention earnestly, leaning on your forearms with an affectionate smile. \"Every rich scone and breve adds a tiny bit more of that warm, proofed-dough softness—{animal_str} would totally approve.\"",
        ]

    leo_softness_quote = draw_from_speech_pool(
        f"leo_soft_mention_{cid}_s{min(stage, 6)}_{beat_cat}",
        spoken_pool,
        rng,
        speech_memory,
    )

    full_para = f"{sol_beat} {notice_prose} *{leo_softness_quote}*"
    ledger_note = (
        f"Slice-of-Life & Softness Observation ({first_name}): {player_name} explicitly noticed her getting softer "
        f"({zone_desc}; +{gain_kg:.2f} kg permanent, +{bloat_cm:.1f} cm bloat, {malf['tier_badge']}) and mentioned it out loud: {leo_softness_quote}"
    )
    return full_para, ledger_note
