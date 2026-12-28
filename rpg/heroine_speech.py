"""
Distinct speech-pattern blueprints, 1–2 signature denial catchphrases per heroine,
and dynamic context-aware dialogue improvisation for all 8 female students at Caldemere University.

Design Rule:
  - Every heroine has an unmistakable vocal/grammatical fingerprint (sentence rhythm, contractions,
    punctuation cadence, lexical tics, how she addresses Leo, and how her voice shifts when flustered).
  - Each heroine has ONLY 2 canonical signature denial quotes (used sparingly ~18% of turns as iconic
    character callbacks, never back-to-back).
  - The remaining ~82% of denial lines and scene reactions are freshly IMPROVISED from live scene state
    (her actual current garment seam/button/waistband, the specific pastry/drink she ate or her empty
    morning stomach, her exact bloat-vs-permanent-gain state, and Leo's active cute-animal tangent).
"""

import hashlib
import random
from typing import Dict, Any, List, Tuple


HEROINE_SPEECH_PROFILES: Dict[str, Dict[str, Any]] = {
    "delphine": {
        "voice_short": "Couture Drawl & Tsundere Stammer",
        "voice_label": "Polished Upper-Crust Drawl & Flustered Couture Tsundere",
        "cadence_rules": (
            "Speaks in elevated, poised, rhetorically polished sentences with italic vocal emphasis "
            "(*not*, *merely*, *supposed*) and zero casual college slang—until Leo's earnestness or a tight seam "
            "cracks her composure into breathless em-dash stammers ('I—that is completely beside the point!')."
        ),
        "verbal_tics": (
            "Opens with 'Honestly,', 'Naturally,', 'Be serious,', 'One would think,'; blames ateliers, "
            "dry-cleaning steam, café humidity, or French sizing; NEVER uses tomboy slang or bubbly 'ooh/eep' chirps."
        ),
        "addresses_leo": "'Leo' with haughty familiarity (or 'you impossible boy' when flustered; 'darling' only when affecting cool superiority)",
        "flustered_shift": "Chin lifts higher while her smooth drawl fractures into rapid defensive clauses and sudden em-dash cutoffs.",
        "signature_denial_quotes": [
            "\"Honestly, wrap cuts are *supposed* to be eased half an inch after steamed whole milk—it is elementary tailoring, Leo, not an appetite.\"",
            "\"My dry cleaner clearly over-pressed this wool again; a Vauclair does *not* put on weight from espresso foam—stop tilting your head at me like that!\"",
        ],
    },
    "nessa": {
        "voice_short": "Wry Booth-Side Psych Tease",
        "voice_label": "Wry Play-by-Play Commentator & Laid-Back Psych Tease",
        "cadence_rules": (
            "Warm, relaxed, dryly amused conversational rhythm; speaks like she's giving laid-back booth-side "
            "color commentary on a rom-com, mixing casual college contractions with ironic Psychology-101 jargon."
        ),
        "verbal_tics": (
            "Opens with 'Okay, wait—', 'See, clinically speaking,', 'Hold on,', 'Fun psych note:'; "
            "drops wry parenthetical asides and playful rhetorical questions; NEVER sounds stiff, formal, or shy."
        ),
        "addresses_leo": "'chef', 'Leo', or 'my favorite barista'",
        "flustered_shift": "Laughs mid-sentence and pivots into over-clever psychological rationalizations when her own waistband pinches.",
        "signature_denial_quotes": [
            "\"See, clinically speaking, warm booth lighting plus a mug of breve creates a classic figure-ground illusion right around the waistband.\"",
            "\"Okay, either campus laundry cranked the dryers to volcanic, or somebody quietly rebuilt these café booths two inches narrower over the weekend.\"",
        ],
    },
    "ione": {
        "voice_short": "Punchy Tomboy Locker-Room Grin",
        "voice_label": "Fast Subject-Dropping Tomboy & Kinetic Athlete Banter",
        "cadence_rules": (
            "Brisk, upbeat, contractions-heavy, punchy clauses that frequently drop leading pronouns "
            "('Totally crushed drills,' 'Hits like a brick,' 'Zero chance'); completely unpretentious and direct."
        ),
        "verbal_tics": (
            "Uses 'Man,', 'Huh,', 'Zero chance,', 'Totally,', plus casual kinesiology/training lingo "
            "('drills', 'glycogen', 'leg day', 'core', 'fueling up'); NEVER uses French words, fancy fashion terms, or flowery speech."
        ),
        "addresses_leo": "'Leo', 'man', or 'ace'",
        "flustered_shift": "Grins wider, rubs the back of her neck, and doubles down on bold athletic/muscle-recovery excuses.",
        "signature_denial_quotes": [
            "\"Man, pastry-and-breve combo hits like a brick—totally just a post-drill food baby though, gonna torch it right off at morning track.\"",
            "\"Zero chance that's pastry softness, man—Kinesiology 101, glycogen supercompensation pulls extra water straight into your quads and core!\"",
        ],
    },
    "maelys": {
        "voice_short": "Hushed Velvet Continental Wit",
        "voice_label": "Low Velvet Purr & Minimalist Continental Understatement",
        "cadence_rules": (
            "Unhurried, quiet, razor-sleek sentences punctuated by lingering ellipses ('...') and dry understatement; "
            "virtually NEVER uses exclamation marks unless genuinely startled out of her feline composure."
        ),
        "verbal_tics": (
            "Uses soft sensory and continental phrasing ('How tedious...', 'A touch indulgent...', 'mon cher', "
            "'atelier', 'micro-foam', 'shadows'); lets pauses carry half the subtext; NEVER sounds loud, bubbly, or hurried."
        ),
        "addresses_leo": "a soft, deliberate 'Leo' or 'mon cher'",
        "flustered_shift": "Voice drops even quieter and smoother while her excuses grow suspiciously specific about European fabric cuts.",
        "signature_denial_quotes": [
            "\"How tedious... American baristas aerate far too much micro-foam into whole milk. One feels it at the waist for an hour.\"",
            "\"Boutique ateliers have grown dreadfully stingy with their hip seams this autumn, mon cher... dark wool simply catches dramatic shadows.\"",
        ],
    },
    "elowen": {
        "voice_short": "Bubbly Run-On Art-Major Chirp",
        "voice_label": "Breathless Run-On Exclamation & Playful Art-History Chirp",
        "cadence_rules": (
            "Bouncy, musical, enthusiastic run-on clauses chained together with '—and ooh!', 'wait, look!', "
            "playful sound words, and bright exclamation marks full of affectionate younger-sister mischief."
        ),
        "verbal_tics": (
            "Starts with 'Ooh!', 'Eep—', 'Wait, wait!', 'Ugh,'; uses playful hyperbole ('total monsters', 'super cozy') "
            "and Art History nods ('Rubens', 'cherub', 'Baroque', 'studio lighting'); calls Delphine 'Big Sis'."
        ),
        "addresses_leo": "a bright, cheerful 'Leo!'",
        "flustered_shift": "Giggles nervously, talks twice as fast in adorable run-on tangents, and blames dorm laundry machines or Renaissance proportions.",
        "signature_denial_quotes": [
            "\"Ooh, that's just my post-tart breathing button—everybody pops the bottom cardigan button after hot mocha, it flattens right back out by morning!\"",
            "\"Eep—residence-hall dryers are total fabric-eating monsters, Leo! We literally studied Rubens in Art History anyway, cozy curves are classical!\"",
        ],
    },
    "yselle": {
        "voice_short": "Zero-Contraction Oxford Debater",
        "voice_label": "Crisp Zero-Contraction Debate Rebuttal & Formal Precision",
        "cadence_rules": (
            "Strictly formal, Latinate academic diction with ZERO contractions ('I am not', 'It does not', "
            "'That is empirically unfounded'); structured like cross-examination premises and logical conclusions."
        ),
        "verbal_tics": (
            "Uses 'On the contrary,', 'Premise one:', 'Correlation is not causation,', 'Empirically,', 'Ergo,'; "
            "NEVER uses slang, contractions, or casual fillers—making pastry crumbs on her lip twice as comedic."
        ),
        "addresses_leo": "formal 'Leo' (occasionally 'Mr. Barista' when defending her dignity)",
        "flustered_shift": "Clears her throat sharply and deploys absurdly over-engineered philosophical syllogisms to refute a tight button.",
        "signature_denial_quotes": [
            "\"Correlation is not causation, Leo. Transient gastric volume from steamed cream has zero empirical bearing on my baseline physique.\"",
            "\"To infer adipose gain from a snug morning waistcoat commits a textbook post-hoc fallacy; the campus tailor manifestly mismeasured the seam allowance.\"",
        ],
    },
    "saskia": {
        "voice_short": "Shy Trailing Ellipses & Star Nerd",
        "voice_label": "Hushed Trailing Ellipses, Gentle Stammers & Starry Tangents",
        "cadence_rules": (
            "Soft, hesitant, trailing sentences full of '...' pauses, gentle self-corrections ('Oh... um,', 'I—I think maybe...'), "
            "which abruptly brighten into earnest astrophysics metaphors whenever she forgets to be self-conscious."
        ),
        "verbal_tics": (
            "Uses 'Oh... um,', 'Wait...', 'Huh...?', 'Maybe...'; drifts into physics/astronomy analogies "
            "('thermal expansion', 'orbital drag', 'gravitational lensing', 'equilibrium'); NEVER sounds snarky or loud."
        ),
        "addresses_leo": "a soft, shy 'um, Leo...' or 'Leo'",
        "flustered_shift": "Hides behind her sleeves, whispers in trailing ellipses, and wonders aloud if sweater yarn shrinks in night humidity.",
        "signature_denial_quotes": [
            "\"Oh... um, did I really finish the whole saucer already...? No wonder my stomach feels so round and warm under my cardigan...\"",
            "\"Um... wait... why is my biggest observatory sweater sitting snug before I have even had breakfast...? Did... did the knit shrink in the damp air...?\"",
        ],
    },
    "leonie": {
        "voice_short": "Brisk Clipboard Bullet-Tempo",
        "voice_label": "Rapid-Fire Multitasking Bullet-Speech & Harried Executive Sighs",
        "cadence_rules": (
            "Clipped, brisk, deadline-driven sentences delivered at 1.5x walking speed as if checking items off "
            "a venue clipboard; practical, no-nonsense, punctuated by overworked sighs and quick time-checks."
        ),
        "verbal_tics": (
            "Opens with 'Right—', 'Bottom line:', 'Ugh,', 'Whew,', 'Look, between the florist and the dean,'; "
            "blames desk posture, vendor sodium, or dry-clean poly-silk; NEVER dawdles in flowery prose."
        ),
        "addresses_leo": "a brisk 'Leo' or 'lifesaver'",
        "flustered_shift": "Checks her watch or tablet screen faster, snaps a brisk practical excuse, and immediately takes another stress-bite.",
        "signature_denial_quotes": [
            "\"Whew—inhaling a brioche in ninety seconds between catering emails always sits heavy for an afternoon. Five brisk laps across the quad and it's gone.\"",
            "\"Ugh, bottom line: three-hour budget meetings ruin your posture and catering espresso is packed with sodium bloat. That is *all* this waistband is doing.\"",
        ],
    },
}


def extract_live_garment_focus(outfit: str, bvg_state: str) -> str:
    """Extracts a concrete garment piece/fastener from the heroine's active outfit string for live improvisation."""
    low = outfit.lower()
    if "ruby-velvet camisole slip" in low or "slip dress" in low:
        return "this ruby-velvet slip dress and chain straps"
    if "chantilly-lace" in low and "bustier" in low:
        return "this sheer Chantilly-lace bustier and satin micro-mini"
    if "cropped ivory angora wrap" in low or "velvet lounge shorts" in low:
        return "this cropped angora wrap tie and velvet shorts"
    if "sapphire-silk plunge halter" in low:
        return "this plunging sapphire-silk halter dress"
    if "rose-champagne bodycon" in low or "keyhole" in low:
        return "this off-shoulder keyhole bodycon knit"
    if "satin robe" in low or "peignoir" in low or "bralette-and-tap-short" in low:
        return "this silk-sashed satin robe and cranberry bralette"
    if "rain" in low or "storm-trench" in low or "waterproof" in low:
        return "this belted rain trench" if "bloat" not in bvg_state else "this rain-jacket waist belt"
    if "pinafore" in low or "milkmaid" in low or "sundress" in low or "skater skirt" in low:
        return "this fitted bodice and skirt waist"
    if "pajama" in low or "lounge" in low or "kimono" in low:
        return "this cozy lounge waistband"
    if "bouclé skirt" in low or "pearl buttons" in low:
        return "this bouclé waistband" if "bloat" in bvg_state else "these pearl blouse buttons and bouclé seams"
    if "cashmere wrap" in low or "tweed" in low:
        return "this cashmere wrap tie" if "bloat" in bvg_state else "this high-waisted tweed skirt"
    if "mermaid gown" in low:
        return "this sapphire silk bodice seam"
    if "cinnamon knit cardigan" in low or "high-rise jeans" in low:
        return "this lower cardigan button" if "bloat" in bvg_state else "these high-rise jeans"
    if "autumn-amber sweater" in low or "corduroy" in low:
        return "this corduroy waistband" if "bloat" in bvg_state else "this ribbed amber knit and corduroy hip seam"
    if "cocktail dress" in low:
        return "this burgundy satin bodice"
    if "athletic jacket" in low or "white tee" in low:
        return "this fitted white tee" if "bloat" in bvg_state else "this track jacket zipper and mid-rise denim"
    if "heather-gray athletic top" in low:
        return "this stretchy athletic top" if "bloat" in bvg_state else "these fitted jeans around the quads"
    if "halter dress" in low:
        return "this emerald halter seam"
    if "charcoal-black turtleneck" in low or "slate pencil skirt" in low:
        return "this slate pencil-skirt waistband" if "bloat" in bvg_state else "this charcoal turtleneck and slate hip seam"
    if "mock-neck" in low or "culottes" in low:
        return "this tailored wool waistband" if "bloat" in bvg_state else "this black rib-knit mock-neck"
    if "velvet slip" in low:
        return "this obsidian velvet bias cut"
    if "pastel rose cardigan" in low or "navy pleated skirt" in low:
        return "this pastel rose cardigan" if "bloat" in bvg_state else "this pleated skirt waistband and blouse placket"
    if "cable-knit sweater" in low or "tartan" in low:
        return "this tartan skirt buckle" if "bloat" in bvg_state else "these tartan pleats and cable-knit hem"
    if "chiffon party dress" in low:
        return "this blush-chiffon ribbon waist"
    if "plum waistcoat" in low or "midi-skirt" in low:
        return "this lower waistcoat button" if "bloat" in bvg_state else "this double-breasted waistcoat and wool skirt"
    if "herringbone blazer" in low or "charcoal trousers" in low:
        return "this trouser waistband clasp" if "bloat" in bvg_state else "this herringbone blazer button and tailored trousers"
    if "column gown" in low:
        return "this amethyst silk waist seam"
    if "constellation-patterned cardigan" in low:
        return "this constellation cardigan" if "bloat" in bvg_state else "these constellation cardigan buttons"
    if "oatmeal-knit sweater" in low:
        return "this oatmeal sweater hem" if "bloat" in bvg_state else "this ankle-skirt hook and roomy oatmeal knit"
    if "observatory sweatshirt" in low:
        return "this observatory sweatshirt"
    if "olive jacket" in low or "fitted trousers" in low:
        return "this trouser waistband" if "bloat" in bvg_state else "this tailored olive jacket and trouser seam"
    if "slate blazer" in low or "pencil skirt" in low:
        return "this high-waisted pencil skirt" if "bloat" in bvg_state else "these slate blazer lapels and pencil-skirt seam"
    if "duffle" in low or "toggle" in low:
        return "these wooden coat toggles"
    if "parka" in low or "puffer" in low or "ski" in low:
        return "this insulated winter zipper" if "bloat" in bvg_state else "this belted winter parka and thermal seams"
    if "fair isle" in low or "nordic" in low or "holiday" in low or "star-knit" in low:
        return "this festive holiday knit hem" if "bloat" in bvg_state else "this holiday sweater and skirt waist"
    if "velvet" in low or "corset" in low or "sheath" in low or "gown" in low:
        return "this fitted winter-velvet bodice seam"
    if "hockey" in low or "flannel" in low or "shacket" in low:
        return "this winter layer waistband"
    if "trench" in low or "greatcoat" in low or "wrap coat" in low:
        return "this belted winter wool coat"
    return "this waistband"


def extract_live_treat_focus(char_state: Dict[str, Any], bvg_state: str) -> str:
    """Extracts a natural conversational name for what she most recently ate/drank (or empty stomach note)."""
    orders: List[str] = char_state.get("last_order_names") or []
    raw_last = orders[-1].lower() if orders else ""
    if "butter tart" in raw_last:
        return "those gooey maple-pecan butter tarts"
    if "turkey" in raw_last or "cranberry" in raw_last:
        return "that Thanksgiving roast-turkey and brie brioche"
    if "nanaimo" in raw_last:
        return "that double-custard Nanaimo bar stack"
    if "beavertail" in raw_last:
        return "that hot cinnamon-maple BeaverTail"
    if "poutine" in raw_last or "curd" in raw_last:
        return "that loaded Quebec cheese-curd poutine bowl"
    if "eggnog" in raw_last or "bûche" in raw_last or "buche" in raw_last:
        return "that spiced eggnog breve and Bûche de Noël"
    if "cabane" in raw_last or "taffy" in raw_last or "sucre" in raw_last:
        return "that sugar-shack maple pie and snow taffy"
    if "hot cross" in raw_last:
        return "those warm maple hot-cross brioches"
    if "mocha" in raw_last:
        return "that whipped white mocha"
    if "tart" in raw_last or "caramel" in raw_last or "mascarpone" in raw_last:
        return "that salted-caramel tart"
    if "brioche" in raw_last or "cinnamon" in raw_last:
        return "that warm maple brioche"
    if "breve" in raw_last or "hazelnut" in raw_last:
        return "that rich honey-hazelnut breve"
    if "chouquette" in raw_last or "puff" in raw_last or "custard" in raw_last:
        return "those vanilla custard puffs"
    if "pie" in raw_last or "pecan" in raw_last:
        return "that maple-pecan pie slice"
    if "chamomile" in raw_last or "tea" in raw_last:
        return "that cup of herbal tea"
    if "bloat" in bvg_state:
        return "all that steamed cream and pastry"
    return "yesterday's café stop"


# Girl-specific compositional improvisation banks:
# Every bank strictly enforces that girl's unique grammar, contractions, rhythm, and vocabulary!
_IMPROV_BANKS: Dict[str, Dict[str, List[str]]] = {
    "delphine": {
        "openers": [
            "Be serious, Leo—",
            "Honestly, you impossible boy,",
            "Naturally,",
            "If you must know,",
            "Oh, please—",
            "Do stop blinking at me like an earnest owl;",
            "One would think it obvious:",
        ],
        "baseline_clean": [
            "{garment} sits *precisely* as Paris couture ought to, even if these wooden café stools have positively medieval ergonomics.",
            "I only lingered at your counter because the lighting near the espresso bar flatters my hair—*not* because I wanted another look at your ridiculous foam critters.",
            "one polite visit does not constitute a 'habit,' Leo, though you may set down a fresh napkin just in case the pastry tray comes out warm.",
            "{garment} drapes cleanly because I possess actual self-discipline, unlike half this campus camping around your pastry case.",
        ],
        "bloat_only": [
            "easing {garment} a tiny fraction after {treat} is basic French dining etiquette—steamed cream expands temporarily and vanishes by morning.",
            "{treat} was ridiculously rich, and you clearly over-whipped the milk foam; of *course* {garment} feels a touch snug across my stomach for an hour!",
            "anyone's waist feels warm right after {treat}—it is *merely* afternoon café fullness, and my hips have not budged a single millimeter.",
            "you practically ambushed me with {treat}, so if {garment} pulls slightly when I inhale, that is entirely on your heavy-handed pouring!",
            "humid espresso steam makes fine fabric cling right around the middle after {treat}—it will be completely flat again by tomorrow's lecture.",
            "I—I simply shifted {garment} for posture! A rich serving of {treat} sits warmly for an afternoon and means *nothing* permanent.",
        ],
        "actual_gain_unbloated": [
            "the campus dry cleaner obviously over-steamed {garment} again—how else could it sit this snug when I have *not* had a single crumb yet today?!",
            "autumn humidity warps fine seams overnight; {garment} pulling across my hips on an empty stomach has *nothing* to do with last week's pastries!",
            "whoever tailored {garment} cut the allowance scandalously narrow—water retention from espresso foam can *obviously* linger for two weeks!",
            "I have not even ordered {treat} yet and {garment} is already hugging like couture body-paint... clearly European wool contracts in brisk air!",
            "stop looking so serene back there! If {garment} feels tighter before breakfast, blame dreadful dorm-district water hardness shrinking the lining!",
        ],
        "gain_plus_bloat": [
            "between {treat} sitting so heavy right now and my dry cleaner shrinking {garment} all month, it is a miracle these seams behave at all!",
            "{garment} was *already* over-pressed by the cleaners this morning, and your absurdly generous portion of {treat} certainly did not help the buttons!",
            "I—I merely shifted {garment} so I could breathe properly after {treat}! Lingering holiday water bloat plus damp café air would test *any* seam!",
            "if {garment} is pulling right now, ninety percent of it is {treat} and the other ten percent is defective boutique thread—do *not* dare smile like that!",
        ],
    },
    "nessa": {
        "openers": [
            "Okay, wait—",
            "Hold on, chef,",
            "See, from a purely behavioral angle,",
            "Fun observational note, Leo:",
            "All right, full disclosure—",
            "Ten out of ten on the baking, zero out of ten on this booth geometry:",
            "Quick psych check, my favorite barista:",
        ],
        "baseline_clean": [
            "I'm strictly here for front-row people-watching and warm espresso aromas—{garment} still has plenty of breathing room.",
            "consider me an impartial research observer in {garment}, though if a warm test-batch crumb drifts over here I won't file an ethics complaint.",
            "sitting back in {garment} watching you talk about chubby animals while everyone else overthinks midterms is peak campus entertainment.",
            "zero wardrobe tension in {garment} today, chef—just soaking up the café ambiance before my afternoon seminar.",
        ],
        "bloat_only": [
            "unfastening {garment} a notch after {treat} doesn't count as outgrowing anything—that's literally ninety percent warm milk and puff pastry settling.",
            "{treat} sits like a cozy little brick for an hour or two; {garment} is still loose everywhere else, so this tummy swell is strictly temporary physics.",
            "my psych textbook calls this 'acute post-bakery contentment'—{garment} only feels snug across the middle because I just demolished {treat}.",
            "give it till tonight and this post-pastry belly vanishes clean away, even if {garment} is staging a tiny protest right after {treat}.",
            "when you hand someone {treat} fresh out of the kitchen, chef, a temporarily tight waistband on {garment} is basically an occupational hazard.",
            "don't mind the little food-baby sigh—{treat} temporarily maxed out {garment}, zero permanent damage done.",
        ],
        "actual_gain_unbloated": [
            "why is {garment} hugging my hips like this when my stomach's completely empty?! Campus laundry heat settings are getting out of hand.",
            "I haven't even ordered {treat} yet today and {garment} is already snug around the thighs—pretty sure late-semester cortisol retains water for weeks.",
            "okay, awkward data point: you can't technically blame 'afternoon coffee bloat' at nine in the morning when {garment} pinches before breakfast.",
            "either {garment} shrank a full size on the spin cycle, or sitting in wooden booths creates permanent fabric memory around the hips.",
            "don't mind me tugging at {garment} on an empty stomach, Leo—I'm just testing a hypothesis about cold-weather denim contraction.",
        ],
        "gain_plus_bloat": [
            "stacking {treat} right on top of {garment} *already* shrinking in the wash this morning was bold strategic risk-taking on my part.",
            "whew—{garment} was snug enough before I walked in, and adding {treat} just turned this booth into a very cozy stress-test.",
            "okay, half of why {garment} is pulling right now is {treat}, and we're officially filing the other half under 'mysterious autumn dryer shrinkage.'",
            "if I keep leaning my binder over {garment} after {treat}, nobody can prove this isn't just lingering November sodium and warm lighting.",
        ],
    },
    "ione": {
        "openers": [
            "Man,",
            "Huh—wild,",
            "Zero stress, Leo—",
            "Gotta hand it to you, ace,",
            "Hah, whoa—",
            "Real talk, man,",
            "Easy call—",
        ],
        "baseline_clean": [
            "fresh off drills and {garment} fits easy as ever—ready for whatever you've got cooling on that counter.",
            "legs feel springy, shoulders feel loose in {garment}, and this place smells ten times better than the kinesiology lab.",
            "nothing beats warming up at the bar after conditioning; {garment} still moves clean with zero pinch.",
            "metabolism's humming right along today, man—{garment} fits like a glove.",
        ],
        "bloat_only": [
            "{treat} went down way too easy! Puffed my stomach right out against {garment}, totally just a post-meal food baby though.",
            "pats the belly, laughs it off—{garment} is still super loose through the hips, just stuffed full of {treat} for the next couple hours!",
            "heavy refueling session! {treat} always pushes {garment} snug across the abs right after eating, burns clean off by morning.",
            "zero chance that's real weight, ace—just a solid kilo of {treat} and carb water sitting warm under {garment} right now.",
            "had {treat} way too fast after practice, so {garment} feels drum-tight across my tummy—give my digestion four hours and I'm flat again.",
            "solid carb-load! {treat} gave me a round little food baby under {garment}, nothing a quick cooldown jog won't settle.",
        ],
        "actual_gain_unbloated": [
            "weird—haven't even eaten yet today and {garment} already grips tight around the glutes and waist... must've seriously leveled up lower-body mass!",
            "stomach's totally empty right now, so {garment} feeling this snug has gotta be deep core hypertrophy from heavy sprint sets.",
            "huh, {garment} used to have way more slack before lunch—guess cold-weather muscle glycogen keeps everything looking extra full 24/7!",
            "no food baby to blame this morning and {garment} still catches across my hips... chalking that straight up to winter training bulk!",
            "man, campus washers must've torched the spandex in {garment}—why else would it hug this tight before my first bite?!",
        ],
        "gain_plus_bloat": [
            "okay, {garment} was already hugging my quads pretty snug from 'leg-day gains,' and demolishing {treat} just maxed out the waistband!",
            "double whammy, man—off-season recovery bulk underneath *plus* a massive food baby from {treat} testing every stitch of {garment}!",
            "leaving {garment} eased open a bit after {treat}—pure athletic fuel storage plus post-meal fullness, nothing morning drills won't handle!",
            "whew, {treat} stacked right onto my winter bulk has {garment} hanging on tight—good thing athletes need extra thermal reserves, right, Leo?",
        ],
    },
    "maelys": {
        "openers": [
            "How curious...",
            "Mmm... honestly, mon cher,",
            "How very tedious...",
            "Do not read too much into it, Leo...",
            "A minor observation...",
            "Quite indulgent, really...",
            "Between just the two of us...",
        ],
        "baseline_clean": [
            "{garment} falls without a single broken line today... one appreciates a quiet corner table where nothing feels rushed.",
            "dark tailoring rewards composure, Leo... {garment} sits clean and unbothered while the rest of the café bustles.",
            "I came solely for the window light and a quiet sip... {garment} remains effortlessly sleek.",
            "not a crease out of place on {garment}... though your little cocoa-dusted foam creatures are dangerously disarming.",
        ],
        "bloat_only": [
            "{treat} was heavier than it looked... {garment} only presses at the waist because rich cream lingers for an afternoon.",
            "shifting {garment} a millimeter higher after {treat} is hardly a confession, mon cher... steamed milk simply occupies temporary space.",
            "my silhouette hasn't changed a whisper... {treat} merely leaves a warm, fleeting roundness beneath {garment} until evening.",
            "you make {treat} far too velvety to leave half-finished... small wonder {garment} feels subtly snug across my stomach right now.",
            "give it a few quiet hours and this post-pastry warmth fades completely... {garment} still glides cleanly over my hips.",
            "such dense ganache in {treat}... {garment} always sits a touch intimate across the waist right after whole steamed milk.",
        ],
        "actual_gain_unbloated": [
            "I haven't touched a single crumb since waking, yet {garment} clings across my hips... boutique sizing has grown absurdly inconsistent.",
            "how tiresome... {garment} felt noticeably narrower this morning on an empty stomach. American dry cleaners have zero respect for wool.",
            "one cannot blame afternoon ganache before breakfast, I suppose... clearly {garment} contracted in the November damp.",
            "dark monochrome knitwear plays tricks with café shadows, Leo... that is the *only* reason {garment} looks fuller before my first espresso.",
            "this clasp on {garment} was stiff at eight a.m. ... Milanese hardware is never engineered for New England humidity.",
        ],
        "gain_plus_bloat": [
            "between {garment} mysteriously tightening in my wardrobe all month and {treat} warming my stomach now... the seam allowance is rather tested.",
            "a bold choice finishing {treat} when {garment} was already cut so unforgivingly snug this morning... say nothing, mon cher.",
            "I am merely resting my handbag near {garment} for symmetry... {treat} plus damp wool would make any pencil seam feel intimate.",
            "rich cocoa sodium on top of capricious European tailoring... {garment} has every excuse to sit a touch taut this afternoon.",
        ],
    },
    "elowen": {
        "openers": [
            "Ooh, wait, look—",
            "Eep, don't mind that, Leo!",
            "Hehe, okay so—",
            "Whoa, hold on—",
            "Ugh, silly outfit—",
            "Ooh, speaking of super round cute things—",
            "Wait, wait, listen—",
        ],
        "baseline_clean": [
            "{garment} still swishes super free and breezy today—which obviously means there's room to photograph one of your foam animals!",
            "zero tight buttons on {garment} right now, Leo! My Art History portfolio weighs way more than I do this morning!",
            "bouncing over here in {garment} put me in the best mood—what cute little critter are you sculpting in steamed milk next?!",
            "everything fits cozy and easy today, and Big Sis can't even scold me for sneaking by the pastry counter between slides!",
        ],
        "bloat_only": [
            "my tummy puffed right up like a warm bread roll from {treat}—good thing {garment} only feels tight at the bottom button till tomorrow!",
            "unbuttoning {garment} a tiny bit after {treat} is totally normal—my skirt still swishes super loose around my hips, it's hundred-percent a food baby!",
            "{treat} was *so* yummy my stomach went completely round under {garment}—watch, it'll all whoosh away overnight like magic!",
            "eep, {garment} is pulling right over my tart-belly from {treat}, which just proves your whipped cream is extra fluffy today, Leo!",
            "if {garment} looks a teensy bit stretched over my tummy right now, blame {treat} and zero regrets—temporary pastry fullness doesn't count!",
            "look how round {treat} made my tummy under {garment}—hehe, good thing afternoon mocha bloat flattens right back out by morning!",
        ],
        "actual_gain_unbloated": [
            "wait, how is {garment} already super snug around my hips and tummy when I haven't even ordered breakfast yet?! Dorm dryers are evil!",
            "Big Sis looked at {garment} this morning and raised an eyebrow—like chilly autumn wind doesn't make wool cardigans shrink in the closet!",
            "ugh, my tummy wasn't even bloated when I woke up and {garment} still pinched! Clearly residence-hall water shrinks pleats two sizes!",
            "why are my cheeks rosy and soft in the mirror *before* eating {treat}?! Let's officially call {garment} 'Renaissance studio tailoring'!",
            "no fair, {garment} used to spin loose on an empty stomach—either the laundry room cooked my clothes or Art History lectures make you softer!",
        ],
        "gain_plus_bloat": [
            "whoa—{garment} was *already* dorm-dryer snug when I got dressed, and adding {treat} on top gave me the roundest little tummy ever!",
            "eep, buttons hold on! Between {garment} shrinking all semester and {treat} filling me right up to the brim, I'm basically a cozy Baroque cherub!",
            "okay so *maybe* {garment} stayed tight from last week AND I still finished {treat} anyway—how am I supposed to say no to foam animals, Leo?!",
            "tugging {garment} down after {treat} is high-level art preservation—half dorm-dryer shrinkage, half delicious warm pastry belly!",
        ],
    },
    "yselle": {
        "openers": [
            "On the contrary, Leo,",
            "Let us establish the facts:",
            "Empirically speaking,",
            "I must correct a potential misconception:",
            "From a strictly analytical standpoint,",
            "Premise one:",
            "For the record,",
        ],
        "baseline_clean": [
            "{garment} exhibits textbook structural symmetry today; orderly attire promotes rigorous constitutional analysis.",
            "my schedule permits precisely twenty minutes for espresso, and {garment} remains crisply tailored without a millimeter of deviation.",
            "there is zero sartorial variance in {garment} this session—though your ethological margin sketches remain strangely compelling.",
            "{garment} fits to exact specification, demonstrating the value of disciplined daily equilibrium.",
        ],
        "bloat_only": [
            "the slight tension across {garment} following {treat} represents transient gastric volume; mass conservation dictates most of that water clears overnight.",
            "unfastening one lower clasp on {garment} after {treat} is ergonomic prudence, Leo—my baseline body composition remains completely unaltered.",
            "steamed dairy and pastry carbohydrate in {treat} temporarily distend the abdomen beneath {garment}; it is physics, not permanent tissue.",
            "do not conflate immediate post-prandial fullness from {treat} with adipose accumulation—{garment} remains entirely crisp across the shoulders and hips.",
            "{garment} pulls momentarily across the midsection solely because {treat} possesses unusually high specific volume.",
            "a temporary two-centimeter waist excursion beneath {garment} after {treat} is fluid mechanics, not metabolic surplus.",
        ],
        "actual_gain_unbloated": [
            "I have consumed zero kilocalories this morning, yet {garment} resists buttoning cleanly; ergo, dry-cleaning heat induced wool fiber contraction.",
            "to claim {garment} sits tight across my hips on an empty stomach due to café pastries ignores obvious barometric humidity effects on tailored seams.",
            "correlation is not causation: a snug waistband on {garment} prior to breakfast proves tailor measurement error, not lasting weight gain.",
            "hydration equilibrium fluctuates across multi-week exam cycles, which fully accounts for {garment} pulling before I have ordered a single sip.",
            "I merely eased {garment} for optimal diaphragm projection before debate rounds; empty-stomach seam tension proves defective thread tension.",
        ],
        "gain_plus_bloat": [
            "combining pre-existing tailor shrinkage in {garment} with the immediate gastric volume of {treat} produces predictable mechanical tension—nothing more.",
            "yes, {garment} was unexpectedly snug upon waking AND {treat} has further taxed the lower button; both variables remain wholly manageable, Leo.",
            "prefrontal glucose demand required {treat}, and if {garment} strains across my midsection, blame compounded textile contraction plus carbohydrate hydration.",
            "I refuse to concede sartorial defeat merely because {treat} added acute fullness atop {garment} already suffering from autumn wool shrinkage.",
        ],
    },
    "saskia": {
        "openers": [
            "Oh... um,",
            "Wait... um, Leo...",
            "Huh...? Oh, goodness...",
            "I—I think maybe...",
            "Um... funny thing...",
            "Oh, dear...",
            "Um... pardon me...",
        ],
        "baseline_clean": [
            "{garment} still hangs nice and roomy over my wrists today... it makes crunching orbital tables feel like hiding in a warm blanket...",
            "I barely noticed anything besides the brown-butter smell... {garment} feels light and cozy in this little lamp nook...",
            "um... everything fits nice and loose in {garment} right now... thank you for never minding when I spread star charts everywhere, Leo...",
            "{garment} is still oversized enough to curl right up in while I check my problem set...",
        ],
        "bloat_only": [
            "my tummy feels so warm and round under {garment} all of a sudden... I was reading equations and {treat} just... disappeared...",
            "um... {garment} only pulls right across my middle because {treat} sat so heavy... the sleeves and shoulders still feel totally normal, I think...",
            "resting my hand here just feels cozy... {treat} gave me such a full little stomach under {garment}, though it usually flattens out while I sleep...",
            "oh... did I drink all of {treat} without looking up...? No wonder {garment} feels snugger around my waist than it did an hour ago...",
            "it is just temporary thermal and fluid volume from {treat} pressing against {garment}... like a tiny local gravity well right in my lap...",
            "um... {garment} feels a tiny bit tight over my stomach after {treat}... good thing temporary mocha fullness fades by morning...",
        ],
        "actual_gain_unbloated": [
            "I have not even eaten anything yet today and {garment} is already hugging my hips and chest... did... did the yarn shrink in the misty night walk...?",
            "um... {garment} used to hang super baggy in the morning, Leo... how does afternoon pastry fullness stay around your lap *after* you wake up...?",
            "wait... my stomach is completely settled right now, so why are the buttons on {garment} pulling like little binary stars under tension...?",
            "maybe sleeping curled up in observatory chairs shrinks {garment}...? Because it felt awfully snug before breakfast too...",
            "oh... I reached for my roomiest outfit today and even {garment} sits softly snug everywhere... surely damp library air puffs wool fibers up...?",
        ],
        "gain_plus_bloat": [
            "{garment} was *already* mysteriously snug when I got dressed this morning... and absentmindedly finishing {treat} just made the front buttons pull even tighter...",
            "oh, um... my binder barely hides how round {garment} looks right now... half of it is {treat}, and the other half... um... must be damp cardigan wool...?",
            "I thought {garment} felt cozy-tight before I walked in, and then {treat} smelled so good that now my whole middle feels softly stuffed...",
            "um, Leo... can carbohydrate water retention last all month *and* stack right on top of {treat}...? Asking for {garment}...",
        ],
    },
    "leonie": {
        "openers": [
            "Right—quick note:",
            "Ugh, listen, Leo—",
            "Whew, okay, bottom line:",
            "Between three vendor calls and the dean,",
            "Look, lifesaver—",
            "Two-second breather:",
            "On the record—",
        ],
        "baseline_clean": [
            "{garment} still moves sharp and clean on venue walk-throughs—hand me an espresso before the floral committee finds me.",
            "schedule's brutal, tailoring on {garment} is crisp, and your counter is the only calm five square feet on this entire campus.",
            "no seam issues on {garment} today—clocking twelve thousand steps across the quad keeps everything right on spec.",
            "clipboard's balanced, {garment} fits clean, and I have precisely four minutes before facilities calls back.",
        ],
        "bloat_only": [
            "ate {treat} way too fast over budget spreadsheets and now {garment} feels tight across my stomach—one brisk lap to Valecourt House and it'll settle.",
            "whew, {treat} sits warm and heavy right under {garment} when you bolt it down standing up—strictly temporary afternoon bloat, shoulders still fit crisp.",
            "shifting {garment} half an inch is just practical posture management after {treat}; temporary meal volume clears right off once I'm moving.",
            "caffeine plus {treat} at full speed always puffs my waist out against {garment} for a couple hours—zero actual impact on my measurements.",
            "lifesaver on {treat}, seriously, even if {garment} is pinching my middle while it digests!",
            "bolted {treat} between two catering calls—no shock {garment} feels snug across the tummy till tonight.",
        ],
        "actual_gain_unbloated": [
            "why on earth is {garment} pinching my hips at nine a.m. before I've even *had* a stress-pastry?! Cheap dry-clean-only lining always shrinks!",
            "stomach's completely empty and {garment} still won't lie flat—sitting hunched over gala invoices clearly locks up your lower-back posture!",
            "ugh, {garment} had an extra inch of slack last month even after lunch, and now it's tight *before* breakfast. Blaming campus catering sodium.",
            "zero food in me yet today and {garment} is testing every seam—whoever pressed this batch at the cleaners used boiling steam!",
            "holding my tablet here is just ergonomic, Leo—if {garment} hugs tighter on an empty stomach, that's chronic event-planning cortisol water!",
        ],
        "gain_plus_bloat": [
            "bad combo: {garment} already shrank at the cleaners this week, and inhaling {treat} over vendor emails just pushed this waistband to maximum capacity!",
            "ugh, {garment} was tight enough walking out the dorm door—stacking {treat} on top means this clipboard stays parked right in front of my waist!",
            "bottom line, Leo: fifty percent acute fullness from {treat}, fifty percent dry-cleaning shrinkage on {garment}, zero percent permanent brioche weight!",
            "whew—buttons on {garment} were already working overtime before lunch, and {treat} just turned my afternoon walkthrough into a seam-endurance test!",
        ],
    },
}


def _stable_dialogue_seed(
    cid: str,
    char_state: Dict[str, Any],
    location_id: str,
    week: int,
    extra_salt: str = "",
) -> int:
    """
    Produces a deterministic integer seed for the current character moment so Streamlit UI reruns
    never flicker mid-turn, while every treat, walk, slot advance, or time skip yields a fresh line!
    """
    step = int(char_state.get("dialogue_step", 0))
    key = (
        f"{cid}|w{week}|loc={location_id}|step={step}|"
        f"v={char_state.get('cafe_visits', 0)}|p={char_state.get('pastries_eaten', 0)}|"
        f"sf={round(float(char_state.get('stomach_food_kg', 0.0)), 2)}|"
        f"gw={round(float(char_state.get('glycogen_water_kg', 0.0)), 2)}|"
        f"tg={round(float(char_state.get('tissue_gain_kg', 0.0)), 2)}|"
        f"af={char_state.get('affection', 0)}|fl={char_state.get('flustered', 0)}|{extra_salt}"
    )
    digest = hashlib.sha256(key.encode("utf-8")).hexdigest()
    return int(digest[:12], 16)


def _is_signature_callback_step(cid: str, step: int, bvg: str, seed_val: int) -> bool:
    """
    Fires ~18% of non-baseline turns (roughly 1 in 5-6 steps) and NEVER on consecutive steps (step & step-1),
    guaranteeing each heroine uses her 1-2 signature denial quotes sparingly while improvising the rest.
    """
    if bvg == "baseline_clean":
        return False
    cid_offset = sum(ord(ch) for ch in cid) % 6
    # Deterministic modulo-6 cadence (1 in 6 = 16.7%, never adjacent!) with slight hash jitter on non-adjacent slot
    slot_mod = (step + cid_offset) % 6
    if slot_mod == 2:
        return True
    if slot_mod == 5 and (seed_val % 10 == 0):
        return True
    return False


def generate_heroine_denial_quote(
    cid: str,
    char_state: Dict[str, Any],
    metrics: Dict[str, Any],
    outfit: str,
    location_id: str,
    week: int,
) -> Tuple[str, str]:
    """
    Returns (quote_string, mode_label) following the core rule:
      - ~18% of non-baseline turns (never consecutive): uses 1 of her 2 canonical signature denial quotes.
      - ~82% of turns (and 100% when baseline_clean): dynamically improvises a fresh, speech-pattern-authentic
        line referencing her live garment piece, recent treat / empty stomach, and bloat-vs-gain state.
    """
    profile = HEROINE_SPEECH_PROFILES[cid]
    bank = _IMPROV_BANKS[cid]
    bvg = metrics["bloat_vs_gain_state"]
    stage = metrics["stage"]
    step = int(char_state.get("dialogue_step", 0))

    seed_val = _stable_dialogue_seed(cid, char_state, location_id, week, extra_salt="spotlight")
    local_rng = random.Random(seed_val)

    if _is_signature_callback_step(cid, step, bvg, seed_val):
        sig_quotes = profile["signature_denial_quotes"]
        if bvg == "bloat_only":
            picked_sig = sig_quotes[0]
        elif bvg == "actual_gain_unbloated":
            picked_sig = sig_quotes[1]
        else:
            picked_sig = sig_quotes[1 if stage >= 2 else (step % len(sig_quotes))]
        return picked_sig, "Signature Catchphrase"

    garment = extract_live_garment_focus(outfit, bvg)
    treat_State_hint = "yesterday's café stop" if bvg == "actual_gain_unbloated" else extract_live_treat_focus(char_state, bvg)
    openers = bank["openers"]
    bodies = bank[bvg]
    # Step-indexed rotation with hash offset prevents consecutive-step repeats!
    opener = openers[(step + (seed_val % len(openers))) % len(openers)]
    body_tpl = bodies[(step * 2 + ((seed_val // 17) % len(bodies))) % len(bodies)]
    body = body_tpl.format(garment=garment, treat=treat_State_hint)
    return f"\"{opener} {body}\"", "Improvised"


def improvise_heroine_turn_reaction(
    cid: str,
    char_state: Dict[str, Any],
    metrics: Dict[str, Any],
    outfit: str,
    location_id: str,
    week: int,
    action_kind: str,
    animal_name: str = "round winter critter",
) -> str:
    """
    Generates a separate, non-duplicating improvised spoken line for offline/fallback narrative turns,
    strictly in each heroine's distinct speech cadence (never duplicating the spotlight box quote!).
    """
    bvg = metrics["bloat_vs_gain_state"]
    garment = extract_live_garment_focus(outfit, bvg)
    treat = "yesterday's café stop" if bvg == "actual_gain_unbloated" else extract_live_treat_focus(char_state, bvg)
    short_animal = animal_name.split("(")[0].strip().lower()
    step = int(char_state.get("dialogue_step", 0))
    seed_val = _stable_dialogue_seed(cid, char_state, location_id, week, extra_salt=f"turn_{action_kind}_{short_animal}")
    rng = random.Random(seed_val)

    if action_kind == "delphine_belly_habit" and cid == "delphine":
        if metrics["stage"] >= 5:
            stage5_lines = [
                f'"I—do *not* pull your hands back yet, Leo! Your fingers were freezing from the espresso bar, and holding you right inside {garment} where my chest meets my stomach is *strictly* emergency thermal conservation—stop comparing it to an emperor penguin brood pouch!"',
                f'"H-honestly, you impossible boy, keep your hands right there under the overlap over my lap! If {garment} happens to trap ten times more warmth than a winter blanket, that simply proves a Vauclair excels at... at ambient hospitality!"',
                f'"Be quiet and hold still inside {garment}! Whether I press your hands right into the crease beneath my bust or under how softly my stomach drapes across my lap is *entirely* my prerogative in my private mezzanine—do *not* dare mention harp seals right now!"',
            ]
            return rng.choice(stage5_lines)
        else:
            stage34_lines = [
                f'"I—I am *only* having you press and knead my stomach so you can verify for yourself that it is warm brioche proofing and *not* permanent weight, Leo! Why are your hands so warm—do *not* stop until I finish my hypothesis!"',
                f'"Honestly, stop staring and keep your palms right there on my middle! You lecture endlessly about soft winter marmots, so checking how plush {garment} feels after close is practically *your* ETHO-204 lab credit!"',
                f'"Th-that roll over my waist only squishes like that because you over-whipped the heavy cream tonight! Keep rubbing gently—purely to help it settle, obviously, you infuriatingly sweet idiot!"',
            ]
            return rng.choice(stage34_lines)

    if action_kind in ("oblivious_animal_comment", "heroine_animal_parallel"):
        animal_reactions: Dict[str, List[str]] = {
            "delphine": [
                f"\"I—excuse me?! Are you seriously comparing me to a {short_animal} while {garment} is *merely* suffering from café humidity, Leo?!\"",
                f"\"Honestly, only *you* could stare straight at a woman in custom tailoring and start lecturing on a {short_animal}—hand me another napkin at once!\"",
            ],
            "nessa": [
                f"\"Wait, hold on, chef—did you just pivot from {garment} straight into a dissertation on a {short_animal}? Never change, Leo.\"",
                f"\"Okay, ten points for the {short_animal} trivia, zero points for making me laugh hard enough to test {garment} right after {treat}.\"",
            ],
            "ione": [
                f"\"Hah! Calling a {short_animal} 'peak winter athletic build' is elite logic, man—makes me feel zero guilt about {treat} under {garment}!\"",
                f"\"Man, if a {short_animal} packs on extra fuel for cold weather, guess {garment} sitting a little snug just means I'm crushing nature's playbook!\"",
            ],
            "maelys": [
                f"\"A {short_animal}, mon cher...? How disarmingly tactless... good thing {garment} is merely reacting to over-steamed milk and shadows.\"",
                f"\"Only you could murmur facts about a {short_animal} while sliding rich sweets across the table, Leo... {garment} will forgive you eventually.\"",
            ],
            "elowen": [
                f"\"Ooh, a {short_animal}!! Wait—you didn't think of that because {garment} looks extra round after {treat}, right, Leo?! Eep, draw one on my foam next!\"",
                f"\"Hehe, if a {short_animal} gets super round and fluffy on purpose, then popping {garment} loose a notch is basically biology homework!\"",
            ],
            "yselle": [
                f"\"Your analogy to a {short_animal} lacks taxonomic rigor, Leo; any perceived tension in {garment} is strictly transient hydration variance.\"",
                f"\"I fail to see what a {short_animal} has to do with human tailoring, though your earnestness is... empirically difficult to rebuke.\"",
            ],
            "saskia": [
                f"\"Oh... um, a {short_animal} really gets that round before winter...? Wait... you were not looking at {garment} when you thought of that, were you, Leo...?\"",
                f"\"Um... a {short_animal} sounds awfully cozy... almost makes me forget {garment} feels a tiny bit snugger after {treat}...\"",
            ],
            "leonie": [
                f"\"Right—if you compare me to a {short_animal} while I'm juggling six gala spreadsheets and {garment} is pinching, I'm confiscating another brioche, Leo.\"",
                f"\"Whew, I wish my event committee was half as low-maintenance as a {short_animal}—never mind {garment}, keep that espresso coming!\"",
            ],
        }
        return rng.choice(animal_reactions[cid])

    bank = _IMPROV_BANKS[cid]
    openers = bank["openers"]
    bodies = bank[bvg]
    # Derive directly from spotlight_seed + non-zero modular shift so narrative and spotlight box can NEVER collide!
    spot_seed = _stable_dialogue_seed(cid, char_state, location_id, week, extra_salt="spotlight")
    opener = openers[(step + (spot_seed % len(openers)) + 3) % len(openers)]
    body = bodies[(step * 2 + ((spot_seed // 17) % len(bodies)) + 1) % len(bodies)].format(garment=garment, treat=treat)
    return f"\"{opener} {body}\""


def build_claude_heroine_voice_directive(
    cid: str,
    char_state: Dict[str, Any],
    metrics: Dict[str, Any],
    outfit: str,
    location_id: str,
    week: int,
    slot_name: str = "Afternoon Café Shift",
    player_name: str = "Leo",
) -> str:
    """
    Builds the per-character Speech Pattern + Improvised-vs-Signature Denial directive for Claude Sonnet 5.6.
    ~82% of turns enforce 100% FRESH IMPROVISATION (withholding canned quotes so Claude never parrots stock lines);
    ~18% of turns unlock 1 of her 2 canonical signature denial quotes as an optional callback motif.
    """
    profile = HEROINE_SPEECH_PROFILES[cid]
    bvg = metrics["bloat_vs_gain_state"]
    stage = metrics["stage"]
    step = int(char_state.get("dialogue_step", 0))
    garment = extract_live_garment_focus(outfit, bvg)
    treat = "nothing yet today (empty stomach)" if bvg == "actual_gain_unbloated" else extract_live_treat_focus(char_state, bvg)

    seed_val = _stable_dialogue_seed(cid, char_state, location_id, week, extra_salt=f"claude_{slot_name}")
    callback_turn = _is_signature_callback_step(cid, step, bvg, seed_val)

    if callback_turn:
        sigs = profile["signature_denial_quotes"]
        chosen_sig = sigs[0] if bvg == "bloat_only" else (sigs[1] if bvg == "actual_gain_unbloated" else sigs[min(1, stage)])
        denial_instruction = (
            f"SIGNATURE CATCHPHRASE CALLBACK TURN (~1-in-5 motif): You may naturally weave or riff on one of her 2 trademark "
            f"denial lines ({chosen_sig}), THEN improvise the rest of her dialogue freshly around {garment} and {treat}."
        )
    else:
        if bvg == "baseline_clean":
            situation = f"her comfortable, unbloated fit in {garment} during {slot_name} (no snugness to deny yet—let her banter naturally)"
        elif bvg == "bloat_only":
            situation = (
                f"her temporary post-treat tummy fullness (+{metrics['bloat_waist_cm']:.1f} cm waist bloat from {treat}) "
                f"making ONLY {garment} feel snug right now while her face, shoulders, and hips remain completely unchanged"
            )
        elif bvg == "actual_gain_unbloated":
            situation = (
                f"the comedic irony that her stomach is completely empty/unbloated during {slot_name}, yet {garment} STILL sits at "
                f"'{metrics['resting_fit_status']}' across her permanently fuller +{metrics['true_gain_kg']:.1f} kg hips, chest, and waist"
            )
        else:
            situation = (
                f"her double bind: +{metrics['true_gain_kg']:.1f} kg of real permanent curves already testing {garment} *plus* "
                f"+{metrics['bloat_waist_cm']:.1f} cm of immediate belly fullness from {treat} pushing her to '{metrics['fit_status']}'"
            )

        denial_instruction = (
            f"100% FRESH IMPROVISATION TURN (DO NOT USE STOCK CATCHPHRASES): Improvise brand-new, unscripted spoken dialogue and "
            f"an on-the-spot excuse strictly in her distinct speech pattern below, reacting organically to {situation} and "
            f"{player_name}'s cute-animal remark without repeating lines from prior turns!"
        )

    return (
        f"- **Distinct Speech Pattern ({profile['voice_label']}):** {profile['cadence_rules']}\n"
        f"- **Lexical Tics & Contrast Guardrails:** {profile['verbal_tics']} | Addresses {player_name} as: {profile['addresses_leo']}.\n"
        f"- **When Flustered or Full:** {profile['flustered_shift']}\n"
        f"- **Denial & Dialogue Improvisation Directive:** {denial_instruction}"
    )
