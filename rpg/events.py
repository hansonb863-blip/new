"""
Special Events & Categorized 166-Outfit Wardrobe Engine (v17) for Caldemere Café Chronicles:
  1. Explicit 3-Tier Wardrobe Categorization for EVERY Heroine (+ Delphine's 4th Secret Hideaway Tier):
       - Daily Outfits (8 per heroine)
       - Special Occasion & Fancy Outfits (7 per heroine — including 5 brand-new bespoke Fancy Couture looks each!)
       - Holiday & Canadian Seasonal Outfits (5 per heroine)
       - Private Secret Hideaway Outfits (6 for Delphine)
  2. Delphine's Private VIP Invitation Special Events (8 exclusive 1-on-1 high-society invitations for Leo)
  3. Public University Events Open to ALL 8 Girls (12 all-cast campus balls, concerts, auctions & seasonal festivals)
"""

import functools
import hashlib
import random
from typing import Dict, Any, FrozenSet, List, Optional, Tuple
from rpg.data import CHARACTERS, DAYS_PER_WEEK, SEMESTER_WEEKS, HEROINE_REVEALING_UNLOCK_DAYS

# ==============================================================================
# 1. EXPLICIT WARDROBE CATEGORIES (DAILY / SPECIAL OCCASION / HOLIDAY & SEASONAL)
# ==============================================================================
WARDROBE_CATEGORIES: List[Dict[str, Any]] = [
    {
        "id": "daily",
        "label": "☕ Daily Campus & Café Outfits",
        "short": "Daily",
        "badge_icon": "☕",
        "keys": [
            "campus",
            "campus_alt",
            "study_library",
            "cafe",
            "cafe_alt",
            "cafe_weekend",
            "casual",
            "lounge_evening",
            "daily_1",
            "daily_2",
            "daily_3",
            "daily_4",
            "daily_5",
            "daily_6",
            "daily_7",
            "daily_8",
            "daily_9",
            "daily_10",
            "daily_11",
            "daily_12",
            "daily_13",
            "daily_14",
            "daily_15",
            "daily_16",
            "daily_17",
            "daily_18",
            "delphine_crop_1",
            "delphine_crop_2",
            "delphine_crop_3",
            "delphine_crop_4",
            "delphine_crop_5",
            "delphine_crop_6",
            "delphine_crop_7",
            "delphine_crop_8",
            "delphine_crop_9",
            "delphine_crop_10",
        ],
    },
    {
        "id": "special_occasion",
        "label": "✨ Special Occasion & Fancy Outfits",
        "short": "Special Occasion",
        "badge_icon": "✨",
        "keys": [
            "formal",
            "formal_winter",
            "fancy_masquerade_gown",
            "fancy_cocktail_soiree",
            "fancy_opera_symphony",
            "fancy_charity_banquet",
            "fancy_garden_gala",
        ],
    },
    {
        "id": "holiday_seasonal",
        "label": "🍁 Holiday & Canadian Seasonal Outfits",
        "short": "Holiday & Seasonal",
        "badge_icon": "🍁",
        "keys": [
            "campus_winter",
            "campus_spring",
            "rainy_day",
            "winter_carnival",
            "holiday_festive",
        ],
    },
    {
        "id": "private_hideaway",
        "label": "🕯️ Delphine's Secret Hideaway Outfits",
        "short": "Secret Hideaway",
        "badge_icon": "🕯️",
        "keys": [
            "after_close_velvet_slip",
            "after_close_lace_bustier",
            "after_close_cropped_wrap",
            "after_close_silk_halter",
            "after_close_offshoulder_knit",
            "after_close_satin_peignoir",
            "after_close_emerald_corset_mini",
            "after_close_chiffon_babydoll",
            "after_close_gold_chain_bandeau",
            "after_close_sheer_mesh_bodysuit",
            "after_close_crimson_kimono_lounge",
            "after_close_midnight_velvet_bustier_dress",
            "after_close_rose_silk_cowl_mini",
            "after_close_black_lace_corset_romper",
            "after_close_wine_satin_wrap_bralette",
            "after_close_champagne_mesh_cutout_dress",
            "after_close_sapphire_chiffon_slip_set",
            "after_close_pearl_halter_chain_mini",
            "after_close_burgundy_velvet_corset_shorts",
            "after_close_ivory_silk_camisole_slit",
            "after_close_obsidian_sheer_cardigan_mini",
            *[f"after_close_{i}" for i in range(22, 42)],
        ],
    },
    {
        "id": "ione_private_loft",
        "label": "⚡ Ione's Private Sauna & Recovery Loft Outfits",
        "short": "Ione Private Loft",
        "badge_icon": "⚡",
        "keys": [f"ione_private_{i}" for i in range(1, 31)],
    },
    {
        "id": "heroine_private_takeover",
        "label": "🔒 Revealing Private 1-on-1 Outfits (Unlocks After Girl's Min Private Days)",
        "short": "Revealing Private",
        "badge_icon": "🔒",
        "keys": [
            f"{cid}_private_{idx}"
            for cid in ("nessa", "maelys", "elowen", "yselle", "saskia", "leonie")
            for idx in range(1, 21)
        ],
    },
]

_KEY_TO_CATEGORY: Dict[str, Dict[str, Any]] = {}
for _cat in WARDROBE_CATEGORIES:
    for _k in _cat["keys"]:
        _KEY_TO_CATEGORY[_k] = _cat


def get_outfit_category_info(outfit_key: str) -> Dict[str, Any]:
    """Returns category metadata ('daily', 'special_occasion', 'holiday_seasonal', or 'private_hideaway')."""
    if outfit_key in _KEY_TO_CATEGORY:
        return _KEY_TO_CATEGORY[outfit_key]
    if outfit_key.startswith("ione_private_"):
        return WARDROBE_CATEGORIES[4]
    if "_private_" in outfit_key:
        return WARDROBE_CATEGORIES[5]
    if outfit_key.startswith("after_close_"):
        return WARDROBE_CATEGORIES[3]
    if outfit_key.startswith("fancy_") or outfit_key.startswith("formal"):
        return WARDROBE_CATEGORIES[1]
    return WARDROBE_CATEGORIES[0]


def group_wardrobe_by_category(wardrobe: Dict[str, str]) -> List[Dict[str, Any]]:
    """Groups a heroine's wardrobe dictionary cleanly into Daily, Special Occasion/Fancy, Holiday/Seasonal (& Hideaway)."""
    grouped: List[Dict[str, Any]] = []
    seen = set()
    for cat in WARDROBE_CATEGORIES:
        items = [(k, wardrobe[k]) for k in cat["keys"] if k in wardrobe]
        for k, _ in items:
            seen.add(k)
        if items:
            grouped.append(
                {
                    "id": cat["id"],
                    "label": cat["label"],
                    "short": cat["short"],
                    "items": items,
                }
            )
    leftovers = [(k, v) for k, v in wardrobe.items() if k not in seen]
    if leftovers and grouped:
        grouped[0]["items"].extend(leftovers)
    return grouped


# ==============================================================================
# 2. DELPHINE'S PRIVATE VIP INVITATION SPECIAL EVENTS (1-ON-1 EXCLUSIVE DATES)
# ==============================================================================
DELPHINE_PRIVATE_INVITES: List[Dict[str, Any]] = [
    {
        "id": "invite_rooftop_champagne",
        "kind": "delphine_private",
        "name": "💌🥂 Private Vauclair Penthouse Champagne & Pastry Tasting",
        "short_badge": "💌 Delphine Private Invite: Penthouse Tasting",
        "weeks_days": [(2, 7)],
        "location_id": "vauclair_vip_suite",
        "wardrobe_category": "special_occasion",
        "outfit_pool": ["fancy_cocktail_soiree", "formal"],
        "featured_foods": ["red_panda_brioche", "butter_tart_flight", "champagne_truffle_tier"],
        "feast_scale": 1.28,
        "invite_excuse": (
            "A cream-and-gold embossed card slipped beneath Leo's ETHO-204 binder: 'My family's caterer needs an "
            "unbiased barista palate on our private penthouse terrace tonight. Strictly professional menu auditing—do not be late.'"
        ),
        "summary": "Delphine privately invites Leo alone to the candlelit Vauclair Penthouse Salon in a sculpted cocktail dress over tiers of warm French pastries.",
        "scene_intro": (
            "Holding the heavy gold-embossed invitation card Delphine slipped under your *Animals Are Cute Studies* binder, "
            "you ride the private brass elevator up to **The Vauclair Penthouse Salon**—where **Delphine Vauclair** awaits "
            "completely alone beside a candlelit silver tier of warm pastries, insisting breathlessly that she only invited "
            "you to 'audit pastry-glaze ratios' while dressed to absolute couture perfection."
        ),
        "claude_directive": (
            "ACTIVE DELPHINE PRIVATE VIP INVITATION ('Private Vauclair Penthouse Champagne & Pastry Tasting'): Delphine privately "
            "invited Leo completely alone (1-on-1) under a transparent 'barista menu-consulting' excuse, wearing her fancy cocktail "
            "couture! Play up the contrast between her breathless romantic anticipation (and straining luxury seams) vs. Leo's earnest, "
            "100% oblivious cute-animal & baking observations."
        ),
    },
    {
        "id": "invite_autumn_symphony_box",
        "kind": "delphine_private",
        "name": "💌🎻 Private Velvet Box at the Caldemere Autumn Symphony",
        "short_badge": "💌 Delphine Private Invite: VIP Symphony Box",
        "weeks_days": [(5, 6)],
        "location_id": "vauclair_vip_suite",
        "wardrobe_category": "special_occasion",
        "outfit_pool": ["fancy_opera_symphony", "fancy_cocktail_soiree"],
        "featured_foods": ["champagne_truffle_tier", "wombat_breve", "butter_tart_flight"],
        "feast_scale": 1.25,
        "invite_excuse": (
            "'Elowen mysteriously came down with an art-studio headache and I refuse to let our private front-tier velvet "
            "opera box sit half-empty. Put on a clean collar and meet me at seven—intermission truffles are already paid for.'"
        ),
        "summary": "Alone together behind red velvet curtains in the Vauclair family's private symphony box with intermission praline towers.",
        "scene_intro": (
            "Behind the crimson velvet curtains of the private Vauclair balcony box overlooking the orchestra hall, **Delphine Vauclair** "
            "fusses over an extravagant silver tray of intermission pralines and pastries—claiming Elowen 'suddenly couldn't make it' "
            "while angling her chair inches from yours in radiant opera couture."
        ),
        "claude_directive": (
            "ACTIVE DELPHINE PRIVATE VIP INVITATION ('Private Velvet Box at the Caldemere Autumn Symphony'): Delphine lured Leo alone "
            "into her family's curtained VIP opera box wearing her fancy opera/symphony gown, plying him (and herself!) with intermission "
            "truffles and pastries while Leo whispers earnest fun facts about songbirds and winter mammals."
        ),
    },
    {
        "id": "invite_masquerade_balcony",
        "kind": "delphine_private",
        "name": "💌🎭 Private Midnight Masquerade Balcony Encore",
        "short_badge": "💌 Delphine Private Invite: Midnight Masquerade Balcony",
        "weeks_days": [(7, 7)],
        "location_id": "valecourt_house",
        "wardrobe_category": "special_occasion",
        "outfit_pool": ["fancy_masquerade_gown", "formal"],
        "featured_foods": ["butter_tart_flight", "turkey_cranberry_brioche", "nanaimo_bar_stack"],
        "feast_scale": 1.32,
        "invite_excuse": (
            "'The main ballroom crowd was intolerably loud, and someone left three untouched dessert tiers on the private upper "
            "conservatory balcony. Help me catalogue the leftover catering before midnight.'"
        ),
        "summary": "Delphine slips Leo a private key to Valecourt House's lantern-lit upper balcony in her boned masquerade ballgown.",
        "scene_intro": (
            "Guided by the brass balcony key Delphine pressed into your palm, you step out onto Valecourt House's private lantern-lit "
            "upper conservatory—where **Delphine Vauclair** stands alone beside an untouched silver banquet cart in her breathtaking "
            "masquerade ballgown, her gilded mask tilted up and her cheeks glowing pink in the crisp October night."
        ),
        "claude_directive": (
            "ACTIVE DELPHINE PRIVATE VIP INVITATION ('Private Midnight Masquerade Balcony Encore'): Delphine privately invited Leo up "
            "to Valecourt House's locked upper balcony after the masquerade in her boned masquerade gown over leftover banquet tiers!"
        ),
    },
    {
        "id": "invite_chocolatier_vault",
        "kind": "delphine_private",
        "name": "💌🍫 Old-Quarter Master Chocolatier Private Vault Tasting",
        "short_badge": "💌 Delphine Private Invite: Chocolatier Vault",
        "weeks_days": [(10, 6)],
        "location_id": "vauclair_vip_suite",
        "wardrobe_category": "special_occasion",
        "outfit_pool": ["fancy_cocktail_soiree", "fancy_opera_symphony"],
        "featured_foods": ["champagne_truffle_tier", "nanaimo_bar_stack", "boxing_day_yule_eggnog"],
        "feast_scale": 1.30,
        "invite_excuse": (
            "'I reserved the Old-Quarter Chocolatier's private tasting vault to inspect potential Gilded Finch winter suppliers. "
            "Naturally I require my lead espresso technician present for pairing notes.'"
        ),
        "summary": "A candlelit after-hours private tasting room overflowing with warm hazelnut ganache, truffles, and velvet couture.",
        "scene_intro": (
            "Inside a warm, cocoa-scented private tasting salon reserved exclusively under the Vauclair name, **Delphine Vauclair** "
            "gestures regally toward flight after flight of warm hazelnut-praline truffles and hot ganache cups—pretending this "
            "intimate table-for-two is 'strictly a winter vendor audit.'"
        ),
        "claude_directive": (
            "ACTIVE DELPHINE PRIVATE VIP INVITATION ('Master Chocolatier Private Vault Tasting'): 1-on-1 private chocolate & pastry "
            "flight where Delphine's fancy cocktail/opera seams strain steadily as she samples rich ganache alongside oblivious Leo."
        ),
    },
    {
        "id": "invite_blacktie_tasting",
        "kind": "delphine_private",
        "name": "💌💎 Vauclair Foundation Private Black-Tie Tasting Dinner",
        "short_badge": "💌 Delphine Private Invite: Black-Tie Tasting",
        "weeks_days": [(13, 6)],
        "location_id": "vauclair_vip_suite",
        "wardrobe_category": "special_occasion",
        "outfit_pool": ["fancy_charity_banquet", "formal_winter"],
        "featured_foods": ["boxing_day_yule_eggnog", "boxing_day_yule_eggnog", "butter_tart_flight"],
        "feast_scale": 1.36,
        "invite_excuse": (
            "'The Foundation's executive chef insists on a full dress-rehearsal dessert tasting before next week's Charity Gala. "
            "Yes, black-tie couture is mandatory even for a two-person tasting—stop asking silly questions and try the Bûche de Noël!'"
        ),
        "summary": "A five-course private black-tie tasting for two where Delphine's couture banquet gown faces months of permanent curves.",
        "scene_intro": (
            "Beneath a private crystal chandelier set for just two guests, **Delphine Vauclair** sits resplendent in full black-tie "
            "charity-banquet couture—blushing furiously as she claims a formal dress rehearsal was 'standard hospitality protocol' "
            "while silver domes lift off decadent dessert courses."
        ),
        "claude_directive": (
            "ACTIVE DELPHINE PRIVATE VIP INVITATION ('Vauclair Foundation Private Black-Tie Tasting Dinner'): Delphine dressed in her "
            "fancy black-tie charity banquet gown just for a private 1-on-1 tasting dinner with Leo!"
        ),
    },
    {
        "id": "invite_winter_sleigh_chalet",
        "kind": "delphine_private",
        "name": "💌❄️ Private Winter Sleigh Ride & Fireside Fondue Suite",
        "short_badge": "💌 Delphine Private Invite: Sleigh & Fondue Suite",
        "weeks_days": [(19, 6)],
        "location_id": "vauclair_vip_suite",
        "wardrobe_category": "special_occasion",
        "outfit_pool": ["formal_winter", "fancy_opera_symphony"],
        "featured_foods": ["champagne_truffle_tier", "winterlude_beavertail", "boxing_day_yule_eggnog"],
        "feast_scale": 1.34,
        "invite_excuse": (
            "'The Laurentian Ridge Lodge accidentally double-booked a private horse-drawn sleigh and fireside fondue suite under "
            "my account, and cancelling would be bad manners. Bring your thickest scarf—we leave at dusk.'"
        ),
        "summary": "Fur throws, sleigh bells in crisp Canadian January snow, and a private fireside chocolate-and-brioche fondue suite for two.",
        "scene_intro": (
            "Fresh from a lantern-lit sleigh ride through powder snow where she huddled suspiciously close beneath the faux-ermine throw, "
            "**Delphine Vauclair** welcomes you into a private fireside chalet salon where bubbling pots of dark-chocolate and maple "
            "fondue await beside platters of warm brioche."
        ),
        "claude_directive": (
            "ACTIVE DELPHINE PRIVATE VIP INVITATION ('Private Winter Sleigh Ride & Fireside Fondue Suite'): 1-on-1 winter romance ambush "
            "in winter formal/opera couture with hot chocolate-maple fondue while Leo talks excitedly about Arctic foxes and snowshoe hares!"
        ),
    },
    {
        "id": "invite_valentine_penthouse",
        "kind": "delphine_private",
        "name": "💌💝 Private Valentine's Eve Velvet Salon & Truffle Tower",
        "short_badge": "💌 Delphine Private Invite: Valentine's Eve Salon",
        "weeks_days": [(23, 5)],
        "location_id": "vauclair_vip_suite",
        "wardrobe_category": "special_occasion",
        "outfit_pool": ["fancy_opera_symphony", "fancy_charity_banquet", "fancy_cocktail_soiree"],
        "featured_foods": ["champagne_truffle_tier", "wombat_breve", "cabane_maple_taffy_pie"],
        "feast_scale": 1.38,
        "invite_excuse": (
            "'Do NOT get the wrong idea about tomorrow's date on the calendar, Leo! I simply need someone calm to help dispose "
            "of forty artisan Valentine's truffles my admirers sent before Elowen raids them all!'"
        ),
        "summary": "Candlelight, roses Delphine claims 'came with the room,' and a dangerous mountain of artisan Valentine's truffles for two.",
        "scene_intro": (
            "Surrounded by suspiciously romantic candlelit roses she swears 'the penthouse florist delivered by mistake,' **Delphine Vauclair** "
            "sits in her most breathtaking evening couture beside a three-tier tower of ruby-ganache Valentine's truffles and warm pastries "
            "meant strictly for the two of you."
        ),
        "claude_directive": (
            "ACTIVE DELPHINE PRIVATE VIP INVITATION ('Private Valentine's Eve Velvet Salon'): Peak tsundere romantic-comedy tension! "
            "Delphine invited Leo alone on Valentine's Eve in glamorous couture while denying it's a Valentine's date, as Leo innocently "
            "compares courtship gifts to gentoo penguin pebbles and sea otters holding paws."
        ),
    },
    {
        "id": "invite_orchid_glasshouse_tea",
        "kind": "delphine_private",
        "name": "💌🌸 Private Botanical Glasshouse Twilight High Tea",
        "short_badge": "💌 Delphine Private Invite: Glasshouse High Tea",
        "weeks_days": [(29, 6)],
        "location_id": "vauclair_vip_suite",
        "wardrobe_category": "special_occasion",
        "outfit_pool": ["fancy_garden_gala", "fancy_cocktail_soiree"],
        "featured_foods": ["conservatory_high_tea_stand", "easter_hot_cross_cream", "butter_tart_flight"],
        "feast_scale": 1.30,
        "invite_excuse": (
            "'The botanical conservatory grants private golden-hour keys to major donors, and I needed someone quiet who appreciates "
            "pollination biology—not a date! Oh, and the clotted-cream scone stand is already waiting.'"
        ),
        "summary": "Warm orchid-scented twilight inside a locked Victorian glasshouse with clotted-cream scones, éclairs, and spring couture.",
        "scene_intro": (
            "Under the warm glass dome of the private orchid conservatory at golden hour, **Delphine Vauclair** smooths her pastel "
            "garden-gala couture beside a linen-draped high-tea table stacked with clotted-cream scones, maple éclairs, and porcelain teacups."
        ),
        "claude_directive": (
            "ACTIVE DELPHINE PRIVATE VIP INVITATION ('Private Botanical Glasshouse Twilight High Tea'): 1-on-1 twilight conservatory "
            "high tea in Delphine's fancy spring garden gala dress, testing every seam across clotted-cream scones and éclairs!"
        ),
    },
    {
        "id": "invite_thanksgiving_dinner",
        "kind": "delphine_private",
        "name": "💌🦃 Delphine's Private Candlelit Thanksgiving Dinner for Two",
        "short_badge": "💌 Delphine Private Holiday Date: Thanksgiving Dinner",
        "weeks_days": [(6, 7)],
        "location_id": "vauclair_vip_suite",
        "wardrobe_category": "special_occasion",
        "outfit_pool": ["fancy_cocktail_soiree", "holiday_festive", "formal"],
        "featured_foods": ["turkey_cranberry_brioche", "butter_tart_flight", "maple_pecan_cronut"],
        "feast_scale": 1.40,
        "invite_excuse": (
            "'I specifically cleared the penthouse dining room for just the two of us tonight, Leo—candlelight, roast turkey, "
            "maple-pecan pie, and a table set strictly for two. Yes, it is a private Thanksgiving dinner date. Wear a nice shirt.'"
        ),
        "summary": "Delphine invites Leo privately to a candlelit Thanksgiving dinner for two, dropping unmistakable romantic date hints that Leo earnestly misreads as 'cozy harvest hospitality.'",
        "scene_intro": (
            "Stepping into the candlelit Vauclair Penthouse Dining Room, you find **Delphine Vauclair** waiting beside a roast-turkey "
            "feast set exclusively for two—crimson velvet glowing in the taper light, rose petals tucked beside the gravy boat, and "
            "her voice dropping to a breathless hush as she tells you explicitly that she cleared her entire Thanksgiving evening "
            "so the two of you could have a proper romantic dinner date. You immediately beam and tell her the table setup reminds "
            "you of how North American beavers build cozy autumn food-caches for winter."
        ),
        "claude_directive": (
            "ACTIVE DELPHINE PRIVATE HOLIDAY DATE ('Delphine's Private Candlelit Thanksgiving Dinner for Two'): Delphine invited Leo "
            "privately 1-on-1 for Thanksgiving dinner and is dropping VERY EXPLICIT, unmistakable romantic date hints—literally calling "
            "it a Thanksgiving date for two, pouring sparkling cider by candlelight, resting her hand over his, and asking what he's "
            "most thankful for while gazing meaningfully into his eyes. LEO REMAINS HILARIOUSLY, EARNESTLY OBLIVIOUS—interpreting "
            "every explicit date cue as heartwarming café-regular camaraderie, comparing the candlelit table for two to a beaver's "
            "winter pantry, and cheerfully saying he's most thankful for campus squirrels' nut-caching habits and her 'world-class "
            "pastry-tasting friendship.'"
        ),
    },
    {
        "id": "invite_christmas_dinner",
        "kind": "delphine_private",
        "name": "💌🎄 Delphine's Private Christmas Dinner & Mistletoe Hearth Date",
        "short_badge": "💌 Delphine Private Holiday Date: Christmas Dinner",
        "weeks_days": [(16, 5)],
        "location_id": "vauclair_vip_suite",
        "wardrobe_category": "special_occasion",
        "outfit_pool": ["formal_winter", "holiday_festive", "fancy_charity_banquet"],
        "featured_foods": ["boxing_day_yule_eggnog", "champagne_truffle_tier", "butter_tart_flight"],
        "feast_scale": 1.42,
        "invite_excuse": (
            "'Christmas dinner at my penthouse, just you and me by the fireplace, Leo—I even hung fresh mistletoe over the sofa. "
            "Please do not pretend you don't know what a private candlelit Christmas date means!'"
        ),
        "summary": "A private Christmas feast for two under literal mistletoe where Delphine spells out that they are on a Christmas date—and Leo excitedly lectures on mistletoe botany.",
        "scene_intro": (
            "Beside a crackling hearth and a towering golden tree in the Vauclair Penthouse, **Delphine Vauclair** welcomes you alone "
            "to an extravagant Christmas dinner for two—pointing unmistakably up at the sprig of fresh mistletoe tied with crimson silk "
            "right above your shared velvet sofa and declaring, cheeks burning, that inviting one man over on Christmas night by "
            "candlelight is *explicitly a romantic Christmas date*. Your eyes light up as you identify the mistletoe as *Viscum album* "
            "and compliment her on supporting winter cedar waxwings."
        ),
        "claude_directive": (
            "ACTIVE DELPHINE PRIVATE HOLIDAY DATE ('Delphine's Private Christmas Dinner & Mistletoe Hearth Date'): Delphine invited Leo "
            "privately 1-on-1 for Christmas dinner and drops VERY EXPLICIT romantic date cues—hanging mistletoe directly above them, "
            "giving him a hand-wrapped cashmere scarf, and literally telling him 'Leo, this is a Christmas date!' LEO REMAINS "
            "HILARIOUSLY, EARNESTLY OBLIVIOUS—enthusiastically identifying mistletoe as a hemiparasitic winter berry plant loved by "
            "cedar waxwings, thanking her for the 'elite seasonal barista mentorship dinner,' and sharing fun facts about how reindeer "
            "noses warm freezing Arctic air while serving her another slice of Bûche de Noël."
        ),
    },
    {
        "id": "invite_new_years_dinner",
        "kind": "delphine_private",
        "name": "💌🎆 Delphine's Private New Year's Eve Midnight Countdown Dinner",
        "short_badge": "💌 Delphine Private Holiday Date: New Year's Eve Dinner",
        "weeks_days": [(17, 4)],
        "location_id": "vauclair_vip_suite",
        "wardrobe_category": "special_occasion",
        "outfit_pool": ["fancy_opera_symphony", "formal_winter", "fancy_cocktail_soiree"],
        "featured_foods": ["champagne_truffle_tier", "winterlude_beavertail", "boxing_day_yule_eggnog"],
        "feast_scale": 1.38,
        "invite_excuse": (
            "'Ring in the New Year privately with me on the heated penthouse terrace, Leo—two champagne flutes, midnight fireworks, "
            "and a countdown meant strictly for a couple on a New Year's Eve date. You know what happens at midnight, yes?'"
        ),
        "summary": "A glittering private New Year's Eve dinner for two where Delphine hints heavily at a midnight kiss—and Leo earnestly toasts to hibernating marmots.",
        "scene_intro": (
            "Above the snow-dusted spires of Caldemere on the heated Vauclair Penthouse terrace, **Delphine Vauclair** clinks her "
            "crystal flute against yours over a private New Year's Eve dinner for two—leaning close as the clock nears midnight "
            "to remind you explicitly what two people on a romantic New Year's Eve date are supposed to do when the countdown hits "
            "zero. You gasp in delighted realization and uncap a thermos of spiced maple cocoa to toast the campus marmots' winter "
            "hibernation cycle."
        ),
        "claude_directive": (
            "ACTIVE DELPHINE PRIVATE HOLIDAY DATE ('Delphine's Private New Year's Eve Midnight Countdown Dinner'): Delphine invited Leo "
            "privately 1-on-1 for New Year's Eve dinner and drops VERY EXPLICIT romantic date hints—calling it their New Year's Eve "
            "date, leaning close during the midnight countdown, and hinting unmistakably at a midnight kiss. LEO REMAINS HILARIOUSLY, "
            "EARNESTLY OBLIVIOUS—assuming the big midnight tradition she meant is making a wildlife-conservation resolution and toasting "
            "to hibernating Vancouver Island marmots with spiced cocoa, calling her his 'absolute favorite café regular of the year.'"
        ),
    },
    {
        "id": "invite_valentines_dinner",
        "kind": "delphine_private",
        "name": "💌🌹 Delphine's Private Candlelit Valentine's Day Dinner Date",
        "short_badge": "💌 Delphine Private Holiday Date: Valentine's Dinner",
        "weeks_days": [(23, 6)],
        "location_id": "vauclair_vip_suite",
        "wardrobe_category": "special_occasion",
        "outfit_pool": ["fancy_charity_banquet", "fancy_opera_symphony", "formal"],
        "featured_foods": ["champagne_truffle_tier", "wombat_breve", "cabane_maple_taffy_pie"],
        "feast_scale": 1.44,
        "invite_excuse": (
            "'Stop overthinking and read the gold-foil card, Leo: Valentine's Day Dinner Date — Delphine & Leo, Table for Two. "
            "Roses, candlelight, private string quartet, chocolate-ganache tasting menu. I am taking you on a Valentine's date!'"
        ),
        "summary": "Delphine drops all pretense on Valentine's Day with printed 'Our Valentine's Date' menu cards and roses—yet Leo earnestly admires the 'festive February hospitality theme.'",
        "scene_intro": (
            "Beneath a canopy of crimson roses and flickering tapers in the Vauclair Penthouse, **Delphine Vauclair** slides a "
            "gold-embossed menu card reading *Delphine & Leo — Our Valentine's Day Dinner Date* straight across the linen tablecloth, "
            "telling you point-blank with blazing cheeks that there is no 'vendor audit' tonight—this is a real romantic Valentine's "
            "date for two. You beam warmly at the heart-shaped card, marveling at how the scalloped border looks just like a sea "
            "otter's favorite clam-cracking pebble and thanking her for the 'most thoughtful February friend-mentor dinner ever.'"
        ),
        "claude_directive": (
            "ACTIVE DELPHINE PRIVATE HOLIDAY DATE ('Delphine's Private Candlelit Valentine's Day Dinner Date'): Delphine drops ALL "
            "pretense on Valentine's Day itself—printed menu cards reading 'Delphine & Leo — Our Valentine's Date', red roses, "
            "candlelight, and telling Leo point-blank 'We are on a romantic Valentine's date, Leo!' LEO REMAINS HILARIOUSLY, "
            "EARNESTLY OBLIVIOUS—praising the 'top-tier February café-partner appreciation theme,' comparing the heart-shaped place "
            "card to a gentoo penguin's courtship pebble without realizing it applies to them, and sweetly offering her another "
            "ruby-ganache truffle."
        ),
    },
]


# ==============================================================================
# 3. PUBLIC UNIVERSITY EVENTS (OPEN TO ALL 8 HEROINES IN FANCY / SEASONAL ATTIRE!)
# ==============================================================================
PUBLIC_UNIVERSITY_EVENTS: List[Dict[str, Any]] = [
    {
        "id": "uni_chancellor_welcome_soiree",
        "kind": "public_university",
        "name": "🏛️🥂 Chancellor's Autumn Welcome Cocktail & Dessert Soirée",
        "short_badge": "🏛️ Public Uni Event: Chancellor's Cocktail Soirée",
        "weeks_days": [(2, 5)],
        "location_id": "caldemere_grand_pavilion",
        "wardrobe_category": "special_occasion",
        "outfit_pool": ["fancy_cocktail_soiree", "formal"],
        "featured_foods": ["butter_tart_flight", "red_panda_brioche", "wombat_breve"],
        "feast_scale": 1.22,
        "summary": "All-university cocktail reception at the Grand Ballroom where students dress in fancy cocktail attire around The Gilded Finch's catering bar.",
        "scene_intro": (
            "String quartets echo beneath the vaulted glass of **Caldemere Grand Ballroom & Chancellor's Conservatory** for the "
            "**Chancellor's Autumn Welcome Cocktail Soirée**! Stationed behind The Gilded Finch's silver espresso-and-pastry catering "
            "bar with your *ETHO-204* flashcards tucked beside the napkin stack, you watch students from every faculty arrive in "
            "dazzling cocktail attire."
        ),
        "claude_directive": (
            "ACTIVE PUBLIC UNIVERSITY EVENT ('Chancellor's Autumn Welcome Cocktail & Dessert Soirée' — Open to ALL campus heroines!): "
            "Show every heroine present dressed up in her fancy cocktail/evening attire around Leo's catering bar, juggling formal "
            "university poise with irresistible trays of warm Gilded Finch pastries!"
        ),
    },
    {
        "id": "uni_symphony_gala_night",
        "kind": "public_university",
        "name": "🏛️🎻 Caldemere Performing Arts & Symphony Opening Gala",
        "short_badge": "🏛️ Public Uni Event: Symphony Opening Gala",
        "weeks_days": [(3, 6)],
        "location_id": "caldemere_grand_pavilion",
        "wardrobe_category": "special_occasion",
        "outfit_pool": ["fancy_opera_symphony", "fancy_cocktail_soiree"],
        "featured_foods": ["champagne_truffle_tier", "wombat_breve", "nanaimo_bar_stack"],
        "feast_scale": 1.24,
        "summary": "Formal campus symphony premiere with a lavish intermission pastry-and-truffle promenade open to every faculty.",
        "scene_intro": (
            "Chandeliers glitter across the marble foyer of **Caldemere Grand Ballroom** during intermission at the **University Symphony "
            "Opening Gala**, where your pop-up espresso and artisan truffle counter draws formally dressed students straight out of the auditorium."
        ),
        "claude_directive": (
            "ACTIVE PUBLIC UNIVERSITY EVENT ('Caldemere Performing Arts & Symphony Opening Gala'): Every heroine present wears her "
            "fancy symphony/opera ensemble during the lavish intermission dessert reception!"
        ),
    },
    {
        "id": "uni_autumn_harvest_high_tea",
        "kind": "public_university",
        "name": "🏛️🍁 All-Faculty Autumn Maple & Scholarship High-Tea Showcase",
        "short_badge": "🏛️ Public Uni Event: Autumn Maple High Tea",
        "weeks_days": [(5, 4)],
        "location_id": "maple_harvest_market",
        "wardrobe_category": "holiday_seasonal",
        "outfit_pool": ["holiday_festive", "fancy_garden_gala", "cafe_weekend"],
        "featured_foods": ["red_panda_brioche", "butter_tart_flight", "turkey_cranberry_brioche"],
        "feast_scale": 1.25,
        "summary": "Open-air crimson-maple pavilion showcase featuring tiered Canadian butter tarts, scones, and festive autumn fashion.",
        "scene_intro": (
            "Whitelinen canopies line the **Caldemere Maple Harvest Market** for the **All-Faculty Autumn High-Tea Showcase**, "
            "filling the crisp October air with hot spiced cider, maple butter tarts, and lively campus chatter around your serving station."
        ),
        "claude_directive": (
            "ACTIVE PUBLIC UNIVERSITY EVENT ('All-Faculty Autumn Maple & Scholarship High-Tea Showcase'): Festive Canadian autumn "
            "high-tea gathering open to every student on campus!"
        ),
    },
    {
        "id": "uni_founders_masquerade_ball",
        "kind": "public_university",
        "name": "🏛️🎭 All-University Founders' Autumn Masquerade Ball",
        "short_badge": "🏛️ Public Uni Event: Founders' Masquerade Ball",
        "weeks_days": [(7, 6)],
        "location_id": "valecourt_house",
        "wardrobe_category": "special_occasion",
        "outfit_pool": ["fancy_masquerade_gown", "formal"],
        "featured_foods": ["butter_tart_flight", "nanaimo_bar_stack", "turkey_cranberry_brioche"],
        "feast_scale": 1.32,
        "summary": "Every Caldemere student is invited to don filigree masks and corseted masquerade gowns right after Thanksgiving week!",
        "scene_intro": (
            "Candelabras and orchestral waltzes fill **Valecourt House** for the **All-University Founders' Masquerade Ball**—where "
            "students from across all faculties arrive in ornate masks and corseted masquerade ballgowns that suddenly feel much "
            "snugger after last week's Canadian Thanksgiving feasts!"
        ),
        "claude_directive": (
            "ACTIVE PUBLIC UNIVERSITY EVENT ('All-University Founders' Autumn Masquerade Ball'): Every heroine present wears her "
            "bespoke corseted masquerade ballgown (`fancy_masquerade_gown`) and filigree mask—testing post-Thanksgiving zippers and waist seams!"
        ),
    },
    {
        "id": "uni_starlight_charity_auction",
        "kind": "public_university",
        "name": "🏛️💎 Ashdown Starlight Rare-Book & Pastry Charity Banquet",
        "short_badge": "🏛️ Public Uni Event: Starlight Charity Banquet",
        "weeks_days": [(9, 6)],
        "location_id": "caldemere_grand_pavilion",
        "wardrobe_category": "special_occasion",
        "outfit_pool": ["fancy_charity_banquet", "fancy_opera_symphony"],
        "featured_foods": ["nanaimo_bar_stack", "butter_tart_flight", "wombat_breve"],
        "feast_scale": 1.28,
        "summary": "Black-tie university charity auction where Gilded Finch dessert hampers and gourmet tasting platters headline the banquet.",
        "scene_intro": (
            "Fairy-lit starlight banners drape **Caldemere Grand Ballroom** for the **Ashdown Starlight Charity Banquet**, where "
            "black-tie gowns shimmer around silent-auction tables and your overflowing Gilded Finch dessert buffet."
        ),
        "claude_directive": (
            "ACTIVE PUBLIC UNIVERSITY EVENT ('Ashdown Starlight Charity Banquet'): Formal black-tie university charity dinner open to "
            "all 8 heroines in their `fancy_charity_banquet` / `fancy_opera_symphony` couture!"
        ),
    },
    {
        "id": "uni_silver_frost_formal",
        "kind": "public_university",
        "name": "🏛️❄️ Silver-Frost End-of-Term Formal Banquet",
        "short_badge": "🏛️ Public Uni Event: Silver-Frost Formal Banquet",
        "weeks_days": [(12, 6)],
        "location_id": "caldemere_grand_pavilion",
        "wardrobe_category": "special_occasion",
        "outfit_pool": ["fancy_charity_banquet", "formal_winter", "fancy_cocktail_soiree"],
        "featured_foods": ["boxing_day_yule_eggnog", "boxing_day_yule_eggnog", "butter_tart_flight"],
        "feast_scale": 1.30,
        "summary": "A glamorous pre-finals candlelit university banquet celebrating the first deep Canadian snowfall with winter velvet couture.",
        "scene_intro": (
            "Snowflakes swirl past the tall conservatory glass of **Caldemere Grand Ballroom** during the **Silver-Frost End-of-Term "
            "Formal Banquet**, drawing satin- and velvet-gowned students straight to the warmth of your espresso and roast-banquet dessert bar."
        ),
        "claude_directive": (
            "ACTIVE PUBLIC UNIVERSITY EVENT ('Silver-Frost End-of-Term Formal Banquet'): All-campus winter formal banquet where every "
            "heroine present wears luxurious winter formal or charity-banquet couture!"
        ),
    },
    {
        "id": "uni_winter_charity_ball",
        "kind": "public_university",
        "name": "🏛️✨ All-Campus Winter Charity Gala & Champagne Ball",
        "short_badge": "🏛️ Public Uni Event: Winter Charity Gala",
        "weeks_days": [(14, 6)],
        "location_id": "valecourt_house",
        "wardrobe_category": "special_occasion",
        "outfit_pool": ["formal_winter", "fancy_charity_banquet", "fancy_opera_symphony"],
        "featured_foods": ["boxing_day_yule_eggnog", "boxing_day_yule_eggnog", "champagne_truffle_tier"],
        "feast_scale": 1.36,
        "summary": "Caldemere's flagship December black-tie ball at Valecourt House—open to every student on campus!",
        "scene_intro": (
            "Crystal chandeliers blaze inside **Valecourt House** for the **All-Campus Winter Charity Gala**, where students from "
            "every department gather in floor-length winter velvet and duchesse-satin gowns around your festive Bûche de Noël and eggnog-breve bar."
        ),
        "claude_directive": (
            "ACTIVE PUBLIC UNIVERSITY EVENT ('All-Campus Winter Charity Gala'): Flagship December black-tie university ball open to all "
            "8 heroines in winter velvet and black-tie banquet gowns!"
        ),
    },
    {
        "id": "uni_crystal_velvet_mixer",
        "kind": "public_university",
        "name": "🏛️🥂 Winter-Term Crystal & Velvet Cocktail Soirée",
        "short_badge": "🏛️ Public Uni Event: Crystal & Velvet Soirée",
        "weeks_days": [(18, 6)],
        "location_id": "holiday_hearth_lounge",
        "wardrobe_category": "special_occasion",
        "outfit_pool": ["fancy_cocktail_soiree", "formal_winter"],
        "featured_foods": ["boxing_day_yule_eggnog", "nanaimo_bar_stack", "winterlude_beavertail"],
        "feast_scale": 1.25,
        "summary": "Fireside January formal cocktail night welcoming students back from holiday feasts that mysteriously shrank everyone's dresses.",
        "scene_intro": (
            "A roaring stone hearth warms the **Fireside Hearth Lounge** for the **Winter-Term Crystal & Velvet Cocktail Soirée**, "
            "where returning students tug discreetly at cocktail dresses that fit noticeably looser before Christmas and Boxing Day!"
        ),
        "claude_directive": (
            "ACTIVE PUBLIC UNIVERSITY EVENT ('Winter-Term Crystal & Velvet Cocktail Soirée'): Post-holiday January cocktail event where "
            "every heroine blames dry-cleaning or sub-zero Canadian humidity for her tight cocktail dress!"
        ),
    },
    {
        "id": "uni_midwinter_masquerade_symphony",
        "kind": "public_university",
        "name": "🏛️🎭 Mid-Winter Starlight Masquerade & Dessert Symphony",
        "short_badge": "🏛️ Public Uni Event: Mid-Winter Masquerade",
        "weeks_days": [(20, 6)],
        "location_id": "caldemere_grand_pavilion",
        "wardrobe_category": "special_occasion",
        "outfit_pool": ["fancy_masquerade_gown", "fancy_opera_symphony"],
        "featured_foods": ["champagne_truffle_tier", "boxing_day_yule_eggnog", "wombat_breve"],
        "feast_scale": 1.30,
        "summary": "Candlelit February masquerade concert and chocolate-fountain reception open to the entire student body.",
        "scene_intro": (
            "Hundreds of floating candles illuminate **Caldemere Grand Ballroom** for the **Mid-Winter Starlight Masquerade & Dessert "
            "Symphony**, pairing live chamber strings and silk masquerade gowns with your warm Gilded Finch pastry towers."
        ),
        "claude_directive": (
            "ACTIVE PUBLIC UNIVERSITY EVENT ('Mid-Winter Starlight Masquerade & Dessert Symphony'): All-cast masquerade & symphony "
            "evening featuring `fancy_masquerade_gown` and `fancy_opera_symphony` couture!"
        ),
    },
    {
        "id": "uni_winterlude_bonfire_fest",
        "kind": "public_university",
        "name": "🏛️⛸️ All-Campus Winterlude Ice-Sculpture & BeaverTail Festival",
        "short_badge": "🏛️ Public Uni Event: Winterlude Campus Festival",
        "weeks_days": [(21, 6)],
        "location_id": "campus_ice_rink",
        "wardrobe_category": "holiday_seasonal",
        "outfit_pool": ["winter_carnival", "holiday_festive", "campus_winter"],
        "featured_foods": ["winterlude_beavertail", "quebec_poutine_bowl", "wombat_breve"],
        "feast_scale": 1.30,
        "summary": "Campus-wide outdoor Canadian skating carnival with glowing ice sculptures, poutine bowls, and piping-hot cinnamon BeaverTails.",
        "scene_intro": (
            "Bonfires crackle beside glittering ice-owl sculptures along the **Caldemere Skating Loop & Rink Chalet** for the "
            "**All-Campus Winterlude Festival**, sending rosy-cheeked students in cozy Canadian winter knitwear straight to your hot "
            "BeaverTail and espresso window!"
        ),
        "claude_directive": (
            "ACTIVE PUBLIC UNIVERSITY EVENT ('All-Campus Winterlude Ice-Sculpture & BeaverTail Festival'): Cozy outdoor Canadian "
            "seasonal carnival open to all 8 heroines in their `winter_carnival` and `holiday_festive` outfits!"
        ),
    },
    {
        "id": "uni_sweethearts_dessert_ball",
        "kind": "public_university",
        "name": "🏛️💝 Caldemere Sweethearts & Crimson-Velvet Formal Ball",
        "short_badge": "🏛️ Public Uni Event: Sweethearts Formal Ball",
        "weeks_days": [(25, 6)],
        "location_id": "caldemere_grand_pavilion",
        "wardrobe_category": "special_occasion",
        "outfit_pool": ["fancy_cocktail_soiree", "fancy_charity_banquet", "fancy_opera_symphony"],
        "featured_foods": ["champagne_truffle_tier", "cabane_maple_taffy_pie", "wombat_breve"],
        "feast_scale": 1.32,
        "summary": "Late-February campus formal ball celebrating friendship, secret crushes, and decadent chocolate-raspberry dessert tiers.",
        "scene_intro": (
            "Rose-gold ribbons and warm string lights glow overhead in **Caldemere Grand Ballroom** for the **Caldemere Sweethearts "
            "Formal Ball**, where gorgeously dressed students linger suspiciously long around your artisan truffle and espresso bar."
        ),
        "claude_directive": (
            "ACTIVE PUBLIC UNIVERSITY EVENT ('Caldemere Sweethearts Formal Ball'): Romantic-comedy all-campus formal ball where every "
            "heroine present shines in fancy couture while vying subtly for oblivious Leo's attention!"
        ),
    },
    {
        "id": "uni_spring_conservatory_gala",
        "kind": "public_university",
        "name": "🏛️🌸 Chancellor's Spring Conservatory & Garden Honours Gala",
        "short_badge": "🏛️ Public Uni Event: Spring Conservatory Gala",
        "weeks_days": [(32, 6)],
        "location_id": "caldemere_grand_pavilion",
        "wardrobe_category": "special_occasion",
        "outfit_pool": ["fancy_garden_gala", "formal"],
        "featured_foods": ["conservatory_high_tea_stand", "easter_hot_cross_cream", "butter_tart_flight"],
        "feast_scale": 1.30,
        "summary": "Sunlit blossom-filled conservatory gala where every heroine debuts her spring garden-gala couture!",
        "scene_intro": (
            "Blooming cherry branches and warm spring sunlight fill **Caldemere Grand Ballroom & Chancellor's Conservatory** for the "
            "**Spring Conservatory & Garden Honours Gala**, bringing students from across campus out in pastel silk and taffeta gala dresses."
        ),
        "claude_directive": (
            "ACTIVE PUBLIC UNIVERSITY EVENT ('Chancellor's Spring Conservatory & Garden Honours Gala'): All-8-cast spring gala where "
            "every heroine wears her `fancy_garden_gala` or spring formal couture—testing seams after a full Canadian winter of pastries!"
        ),
    },
]

ALL_SPECIAL_EVENTS_BY_ID: Dict[str, Dict[str, Any]] = {
    ev["id"]: ev for ev in (DELPHINE_PRIVATE_INVITES + PUBLIC_UNIVERSITY_EVENTS)
}


def get_scheduled_events_for_day(week: int, day: int) -> Dict[str, Optional[Dict[str, Any]]]:
    """Returns the scheduled Public University Event or Delphine Private VIP Invite pinned to `(week, day)`."""
    pair = (int(week), int(day))
    pub = next((ev for ev in PUBLIC_UNIVERSITY_EVENTS if pair in ev["weeks_days"]), None)
    priv = next((ev for ev in DELPHINE_PRIVATE_INVITES if pair in ev["weeks_days"]), None)
    return {
        "public_event": pub,
        "delphine_invite": priv,
    }


def get_active_day_event(week: int, day: int) -> Optional[Dict[str, Any]]:
    """Returns the single specific Private Invite or Public University Event scheduled for `(week, day)`, or None."""
    sched = get_scheduled_events_for_day(week, day)
    return sched["delphine_invite"] or sched["public_event"]


def resolve_event_for_day(week: int, day: int, selected_event_id: str = "auto") -> Optional[Dict[str, Any]]:
    """
    Enforces strict specific-day event scheduling:
    An event ONLY activates on its exact scheduled `(week, day)` (unless declined/skipped via `selected_event_id == 'none'`).
    """
    if selected_event_id == "none":
        return None
    sched_ev = get_active_day_event(week, day)
    if sched_ev is None:
        return None
    if selected_event_id in ("auto", "", None, sched_ev["id"]):
        return sched_ev
    return None


def get_next_upcoming_special_event(week: int, day: int) -> Optional[Dict[str, Any]]:
    """Finds the next upcoming specific-day Private Invite or Public University Event after `(week, day)`."""
    from rpg.canadian_calendar import get_calendar_date
    cur_abs = (int(week) - 1) * 7 + int(day)
    best: Optional[Tuple[int, int, int, Dict[str, Any]]] = None
    for ev_item in (DELPHINE_PRIVATE_INVITES + PUBLIC_UNIVERSITY_EVENTS):
        for w_ev, d_ev in ev_item["weeks_days"]:
            ev_abs = (int(w_ev) - 1) * 7 + int(d_ev)
            diff = ev_abs - cur_abs
            if diff > 0:
                if best is None or diff < best[0]:
                    best = (diff, w_ev, d_ev, ev_item)
    if best is None:
        return None
    diff_d, bw, bd, bev = best
    dt_str = get_calendar_date(bw, bd).strftime("%a, %b %d")
    return {
        "days_until": diff_d,
        "week": bw,
        "day": bd,
        "date_str": f"{dt_str} (W{bw}D{bd})",
        "event": bev,
        "short_badge": bev["short_badge"],
        "name": bev["name"],
        "kind": bev["kind"],
    }


def resolve_event_by_id(event_id: Optional[str]) -> Optional[Dict[str, Any]]:
    if not event_id:
        return None
    return ALL_SPECIAL_EVENTS_BY_ID.get(event_id)


# ==============================================================================
# 4. IONE'S MANDATORY RANDOM DAYTIME TAKEOVER DAYS (NO CHOICE FOR LEO! 1-ON-1)
# ==============================================================================
IONE_TAKEOVER_EXCUSES: List[str] = [
    (
        "'Pack up your pastry box and your cute-animal binder, Leo—I already cleared your shift with the café manager! "
        "My Kinesiology recovery loft is booked under my keycard all day and I need a dedicated refuel partner. Nope, zero excuses—let's move!'"
    ),
    (
        "'Don't even bother tying your café apron, Leo! I pulled athlete seniority, locked the top-floor cedar sauna & "
        "hydro-recovery lounge for just the two of us today, and brought a whole tray of maple scones. You're spending the entire day with me!'"
    ),
    (
        "'Hey! Hands off the public espresso machine—you're officially drafted for an all-day 1-on-1 Kinesiology carb-loading "
        "and sauna recovery session up in my private loft! You get zero say in this, barista boy—grab the butter tarts and come on!'"
    ),
    (
        "'Surprise! I traded three varsity favors to get your daytime shift covered so nobody else can hog you at the counter today. "
        "It's just you, me, a warm cedar recovery suite, and a mountain of pastries until closing time—no backing out!'"
    ),
]


IONE_TAKEOVER_TARGET_DAYS = 119


@functools.lru_cache(maxsize=64)
def get_ione_takeover_days(seed: int = 2026) -> FrozenSet[Tuple[int, int]]:
    """
    Deterministically selects exactly 119 random non-event days across the 52-week (364-day) year
    (out of the 339 eligible days after excluding Week 1 Day 1 and the 24 fixed special-event days).
    """
    eligible: List[Tuple[int, int]] = [
        (w, d)
        for w in range(1, SEMESTER_WEEKS + 1)
        for d in range(1, DAYS_PER_WEEK + 1)
        if not (w == 1 and d == 1) and get_active_day_event(w, d) is None
    ]
    ranked = sorted(
        eligible,
        key=lambda wd: hashlib.sha256(
            f"ione_takeover_52w_v28|{int(seed)}|w{wd[0]}|d{wd[1]}".encode("utf-8")
        ).hexdigest(),
    )
    target = min(IONE_TAKEOVER_TARGET_DAYS, len(eligible))
    return frozenset(ranked[:target])


def is_ione_takeover_day(week: int, day: int, seed: int = 2026) -> bool:
    """
    Deterministically decides whether Ione ambushes Leo on `(week, day)` and forces him to spend
    his ENTIRE daytime shift (slot_idx == 0) 1-on-1 with her in `ione_recovery_loft`
    (exactly 178 random days out of the 339 eligible non-event days across the 52-week year).
    - Never triggers on Week 1 Day 1 (opening tutorial shift).
    - Never collides with scheduled Delphine Private VIP Invites or Public University Events.
    - NEVER interferes with Delphine's After-Close Secret Hideaway (`slot_idx == 1`), which still happens every night!
    """
    w, d = int(week), int(day)
    if w == 1 and d == 1:
        return False
    if get_active_day_event(w, d) is not None:
        return False
    if 1 <= w <= SEMESTER_WEEKS and 1 <= d <= DAYS_PER_WEEK:
        return (w, d) in get_ione_takeover_days(int(seed))
    digest = hashlib.sha256(f"ione_takeover_52w_v28|{int(seed)}|w{w}|d{d}".encode("utf-8")).hexdigest()
    return (int(digest[:8], 16) % 339) < IONE_TAKEOVER_TARGET_DAYS


def get_ione_takeover_event(week: int, day: int, seed: int = 2026) -> Optional[Dict[str, Any]]:
    """Returns the mandatory `ione_takeover` active_event dictionary if `(week, day)` is an Ione Takeover Day."""
    if not is_ione_takeover_day(week, day, seed):
        return None
    idx = (int(week) * 7 + int(day) * 3 + int(seed)) % len(IONE_TAKEOVER_EXCUSES)
    excuse = IONE_TAKEOVER_EXCUSES[idx]
    outfit_pool = [f"ione_private_{i}" for i in range(1, 31)]
    return {
        "id": f"ione_takeover_w{int(week)}_d{int(day)}",
        "kind": "ione_takeover",
        "heroine_id": "ione",
        "name": "⚡🧖‍♀️ Ione's Mandatory All-Day Recovery Loft Takeover (No Escape for Leo!)",
        "short_badge": "⚡ Ione All-Day Takeover (Locked 1-on-1!)",
        "weeks_days": [(int(week), int(day))],
        "location_id": "ione_recovery_loft",
        "wardrobe_category": "ione_private_loft",
        "outfit_pool": outfit_pool,
        "featured_foods": ["maple_pecan_cronut", "butter_tart_flight", "wombat_breve", "quebec_poutine_bowl"],
        "feast_scale": 1.32,
        "invite_excuse": excuse,
        "summary": (
            "Ione ambushes Leo before his shift, gets his café hours covered behind his back, and marches him up to her "
            "keycard-locked Cedar Sauna & Kinesiology Recovery Loft in a fairly revealing sporty lounge outfit—giving Leo "
            "zero choice as she claims him 100% to herself all day (before Delphine's normal after-close hours tonight!)."
        ),
        "scene_intro": (
            "Before you can even flip the *Open* sign at The Gilded Finch, **Ione Mercer** intercepts you at the door, "
            "cheerfully announces she already got your daytime shift covered, slings your pastry carrier over one shoulder, "
            "and marches you straight up to **Ione's Private Cedar Sauna & Kinesiology Recovery Loft**—clicking the brass "
            "deadbolt shut behind the two of you! Dressed in one of her daringly cut private recovery-loft outfits with warm "
            "cedar steam curling in the golden skylight, she grins shamelessly at having monopolized your entire day while you "
            "obliviously admire the hydro-tub like an otter habitat."
        ),
        "claude_directive": (
            "ACTIVE MANDATORY IONE DAYTIME TAKEOVER ('Ione's Private Cedar Sauna & Kinesiology Recovery Loft'): Today Ione "
            "ambushed Leo and forced him (with ZERO choice, though he happily goes along!) to spend the ENTIRE daytime shift "
            "completely alone 1-on-1 with her in her locked private cedar sauna & recovery loft, wearing a fairly revealing "
            "athletic-lounge/sauna outfit! Play up Ione's bold, energetic athlete possessiveness, hearty post-workout appetite, "
            "and flustered denial when her revealing recovery outfit strains across her curves/bloat—while oblivious Leo treats "
            "the locked private spa suite like an awesome ETHO-204 mammal-thermoregulation field lab. (Delphine's after-close "
            "mezzanine still awaits tonight after closing hours!)"
        ),
    }


# ==============================================================================
# 5. RANDOM WEEKLY 1-ON-1 PRIVATE TAKEOVER DAYS FOR THE OTHER 6 HEROINES
#    (Nessa, Maëlys, Elowen, Yselle, Saskia, Léonie — scheduled AFTER Ione's 178 priority days!)
# ==============================================================================
WEEKLY_TAKEOVER_HEROINES: Tuple[str, ...] = (
    "nessa",
    "maelys",
    "elowen",
    "yselle",
    "saskia",
    "leonie",
)

HEROINE_PRIVATE_TAKEOVER_SPECS: Dict[str, Dict[str, Any]] = {
    "nessa": {
        "emoji": "🦊",
        "location_id": "nessa_psych_parlor",
        "name": "🦊🛋️ Nessa's Mandatory 1-on-1 Psychology Sunroom Takeover",
        "short_badge": "🦊 Nessa Private Takeover (1-on-1!)",
        "featured_foods": ["butter_tart_flight", "capybara_tart", "otter_mocha", "red_panda_brioche"],
        "excuses": [
            "'Hands off the espresso bar, Leo—I got your café shift covered for an all-day 1-on-1 Psychology pastry-reward study in my locked sunroom lounge! Zero backing out!'",
            "'Surprise, barista boy! My department tea parlor is reserved under my name until closing time, and you're my exclusive subject-slash-baker for the whole day!'",
        ],
        "summary": "Nessa gets Leo's shift covered and locks him into her cozy Psychology Tea Lounge & Sunroom 1-on-1 all day under 'behavioral baking research' pretexts.",
        "scene_intro": (
            "With a mischievous fox-like grin, **Nessa Quillan** waves a signed shift-swap slip in front of your nose and leads you "
            "up to **Nessa's Cozy Psychology Tea Lounge & Sunroom**—turning the brass lock behind you! Curled onto plush terracotta "
            "cushions in one of her cozy private lounge outfits beside a loaded pastry cart, she claims your undivided attention all day."
        ),
        "claude_directive": (
            "ACTIVE MANDATORY 1-ON-1 NESSA DAYTIME TAKEOVER ('Nessa's Cozy Psychology Tea Lounge & Sunroom'): Today Nessa hijacked Leo's "
            "entire daytime shift 1-on-1 in her locked sunroom lounge wearing a revealing private lounge outfit under playful 'psychology "
            "research' excuses. Highlight Nessa's teasing wit turning into flustered rationalizations as her cozy loungewear strains against "
            "her plush curves/bloat, while oblivious Leo chats happily about cute animals!"
        ),
    },
    "maelys": {
        "emoji": "🐈‍⬛",
        "location_id": "maelys_media_penthouse",
        "name": "🐈‍⬛🎬 Maëlys's Mandatory 1-on-1 Velvet Screening Suite Takeover",
        "short_badge": "🐈‍⬛ Maëlys Private Takeover (1-on-1!)",
        "featured_foods": ["nanaimo_bar_stack", "pallas_cat_puff", "capybara_tart", "wombat_breve"],
        "excuses": [
            "'Your manager already signed off, Leo—I booked the private velvet media screening suite all day and requisitioned you as my personal 1-on-1 pastry sommelier.'",
            "'Come along quietly, Leo. The soundproof editorial lounge is locked for just the two of us until evening—nobody else gets to monopolize your baking today.'",
        ],
        "summary": "Maëlys smoothly commandeers Leo's daytime shift into her soundproofed Velvet Screening & Media Suite 1-on-1 in slinky noir loungewear.",
        "scene_intro": (
            "Before you can tie your apron, **Maëlys Corven** glides up with catlike composure, informs you your shift is officially "
            "requisitioned, and escorts you into **Maëlys's Private Velvet Screening & Media Suite**—clicking the soundproof door shut! "
            "Lounging in sleek noir silk-and-velvet private attire beside a silver pastry tray, she watches you with cool silver-gray eyes."
        ),
        "claude_directive": (
            "ACTIVE MANDATORY 1-ON-1 MAËLYS DAYTIME TAKEOVER ('Maëlys's Private Velvet Screening & Media Suite'): Today Maëlys locked Leo "
            "away 1-on-1 for the entire daytime shift in her private velvet screening suite in slinky private attire. Play up her cool, "
            "velvet-voiced composure cracking into pink-cheeked denial as rich ganache pastries strain her lower-body pear curves and seams!"
        ),
    },
    "elowen": {
        "emoji": "🍓",
        "location_id": "elowen_art_atelier",
        "name": "🍓🎨 Elowen's Mandatory 1-on-1 Art-History Studio Loft Takeover",
        "short_badge": "🍓 Elowen Private Takeover (1-on-1!)",
        "featured_foods": ["pallas_cat_puff", "otter_mocha", "red_panda_brioche", "nanaimo_bar_stack"],
        "excuses": [
            "'Yay, caught you before opening! I traded favors with your café manager so you HAVE to spend all day in my locked top-floor art studio making cute foam critters just for me!'",
            "'No café counter today, Leo! My skylight art-history loft is locked for a mandatory all-day 1-on-1 cute-animal sketching and pastry marathon!'",
        ],
        "summary": "Bubbly Elowen spirits Leo away from the counter into her sunlit Art-History Studio & Loft 1-on-1 all day for private foam-art and pastries.",
        "scene_intro": (
            "Bouncing on her heels, **Elowen Vauclair** links both hands around your arm before opening time and whisks you up to "
            "**Elowen's Sunlit Top-Floor Art-History Studio & Loft**, latching the studio bolt with a triumphant giggle! Dressed in a "
            "sweet private studio lounge outfit beside pastel canvases and an overflowing pastry bar, she beams at having you all to herself."
        ),
        "claude_directive": (
            "ACTIVE MANDATORY 1-ON-1 ELOWEN DAYTIME TAKEOVER ('Elowen's Sunlit Top-Floor Art-History Studio & Loft'): Today bubbly Elowen "
            "claimed Leo 1-on-1 for the entire daytime shift in her locked skylight art loft wearing a cute, revealing private studio outfit. "
            "Highlight her bouncy affection, sweet-cream appetite, and rosy-cheeked shock as her top-curvy bust and cherub tummy strain her smock/buttons!"
        ),
    },
    "yselle": {
        "emoji": "⚖️",
        "location_id": "yselle_debate_chambers",
        "name": "⚖️📚 Yselle's Mandatory 1-on-1 Debate President's Parlour Takeover",
        "short_badge": "⚖️ Yselle Private Takeover (1-on-1!)",
        "featured_foods": ["capybara_tart", "wombat_breve", "butter_tart_flight", "pallas_cat_puff"],
        "excuses": [
            "'By executive order of the Debate Society Presidency, Leo, your café shift has been reassigned to my locked mahogany parlor for an all-day 1-on-1 glucose and rhetoric briefing. Motion carried—move.'",
            "'Do not argue, Leo—the motion is non-debatable. I cleared your shift so you can cater my closed-door presidential study parlor alone until dusk.'",
        ],
        "summary": "Yselle briskly requisitions Leo's entire daytime shift into her key-locked Mahogany Debate President's Parlour 1-on-1.",
        "scene_intro": (
            "Standing tall at the café entrance, **Yselle Marceau** presents an official society requisition slip, informs you your daytime "
            "shift is adjourned, and escorts you into **Yselle's Locked Mahogany Debate President's Parlour**—turning the heavy brass key! "
            "Having traded her formal blazer for a surprisingly daring private silk-and-velvet parlor outfit, she tries to look purely academic."
        ),
        "claude_directive": (
            "ACTIVE MANDATORY 1-ON-1 YSELLE DAYTIME TAKEOVER ('Yselle's Locked Mahogany Debate President's Parlour'): Today aristocratic "
            "Yselle locked Leo 1-on-1 in her private mahogany parlor for the entire daytime shift in a daring private parlor outfit. "
            "Contrast her razor-sharp formal rhetoric with her scarlet embarrassment as rich tarts strain her waistcoat/seams across her regal hips and bust!"
        ),
    },
    "saskia": {
        "emoji": "🔭",
        "location_id": "saskia_observatory_dome",
        "name": "🔭✨ Saskia's Mandatory 1-on-1 Rooftop Observatory Dome Takeover",
        "short_badge": "🔭 Saskia Private Takeover (1-on-1!)",
        "featured_foods": ["otter_mocha", "red_panda_brioche", "nanaimo_bar_stack", "butter_tart_flight"],
        "excuses": [
            "'Um—Leo! I saved up three weeks of work-study favors to get your café shift covered... the rooftop observatory dome is keycard-locked for just the two of us all day! Please come up!'",
            "'N-nobody else is allowed in the observatory dome today—I booked a mandatory all-day 1-on-1 solar-charting and hot-mocha session for us!'",
        ],
        "summary": "Shy Saskia musters all her courage to get Leo's shift covered and lock them 1-on-1 inside her cozy Rooftop Observatory Dome all day.",
        "scene_intro": (
            "Blushing furiously behind her thin-framed glasses, **Saskia Bellant** tugs your sleeve before your shift and guides you up "
            "the spiral stairs into **Saskia's Private Rooftop Observatory Dome & Star-Chart Nook**, tapping her keycard to lock the hatch! "
            "Nestled among heated blankets in a cute off-shoulder constellation private lounge outfit, she beams shyly over a tray of pastries."
        ),
        "claude_directive": (
            "ACTIVE MANDATORY 1-ON-1 SASKIA DAYTIME TAKEOVER ('Saskia's Private Rooftop Observatory Dome & Star-Chart Nook'): Today shy "
            "astrophysicist Saskia locked Leo 1-on-1 in her cozy rooftop observatory dome all day wearing a cute constellation lounge outfit. "
            "Play up her sweet nerdy rapport with Leo and her stammering blush as pastries quickly round out her petite bookworm tummy and snug loungewear!"
        ),
    },
    "leonie": {
        "emoji": "📋",
        "location_id": "leonie_events_suite",
        "name": "📋🌿 Léonie's Mandatory 1-on-1 Executive Tasting Suite Takeover",
        "short_badge": "📋 Léonie Private Takeover (1-on-1!)",
        "featured_foods": ["wombat_breve", "butter_tart_flight", "quebec_poutine_bowl", "capybara_tart"],
        "excuses": [
            "'Clipboards down, Leo—I pulled Events Coordinator authority, got your café shift covered, and booked the top-floor executive tasting suite for a mandatory all-day 1-on-1 catering audit!'",
            "'Zero scheduling conflicts allowed! My executive tasting lounge is locked until evening and you're serving me fresh test batches 1-on-1 all day!'",
        ],
        "summary": "Overworked Léonie pulls coordinator rank to lock Leo 1-on-1 inside her top-floor Executive Events Suite & Tasting Lounge all day.",
        "scene_intro": (
            "Tapping her tablet briskly, **Léonie Serrat** intercepts you outside The Gilded Finch, announces your shift has been reassigned "
            "to executive quality control, and marches you into **Léonie's Locked Executive Events Suite & Tasting Lounge**—flipping the deadbolt! "
            "Relaxing out of her campus blazer in a surprisingly bold private satin-and-knit lounge look, she exhales happily beside a loaded bakery cart."
        ),
        "claude_directive": (
            "ACTIVE MANDATORY 1-ON-1 LÉONIE DAYTIME TAKEOVER ('Léonie's Locked Executive Events Suite & Tasting Lounge'): Today brisk coordinator "
            "Léonie locked Leo 1-on-1 in her private top-floor tasting suite all day in a revealing off-duty lounge outfit under 'quality audit' "
            "excuses. Highlight her bossy efficiency melting into flustered stress-grazing as pastries test her waistband and bust seams!"
        ),
    },
}


@functools.lru_cache(maxsize=64)
def get_weekly_heroine_takeover_schedule(seed: int = 2026) -> Dict[Tuple[int, int], str]:
    """
    Schedules 200 random 1-on-1 private daytime takeover days across the 52-week year for the 6 heroines
    (`nessa`, `maelys`, `elowen`, `yselle`, `saskia`, `leonie`) strictly AFTER:
      1. Week 1 Day 1 and the 24 fixed special-event days, AND
      2. Ione's 119 priority private takeover days (`get_ione_takeover_days(seed)`),
    leaving the remaining 20 open days as regular multi-heroine shifts.
    """
    ione_days = get_ione_takeover_days(int(seed))
    seed_hash = int(
        hashlib.sha256(f"weekly_heroine_takeover_119_200_v43|{int(seed)}".encode("utf-8")).hexdigest()[:16],
        16,
    )
    rng = random.Random(seed_hash)

    all_open_days: List[Tuple[int, int]] = [
        (w, d)
        for w in range(1, SEMESTER_WEEKS + 1)
        for d in range(1, DAYS_PER_WEEK + 1)
        if not (w == 1 and d == 1)
        and get_active_day_event(w, d) is None
        and (w, d) not in ione_days
    ]
    # Ione at 119 priority days + 200 days for the other 6 heroines (319 / 339 = 94.1% total 1-on-1 private days)!
    target_count = min(len(all_open_days), 200)
    selected_pairs = set(rng.sample(all_open_days, k=target_count)) if target_count > 0 else set()

    schedule: Dict[Tuple[int, int], str] = {}
    bag: List[str] = []

    for w in range(1, SEMESTER_WEEKS + 1):
        chosen_days = [d for d in range(1, DAYS_PER_WEEK + 1) if (w, d) in selected_pairs]
        used_this_week = set()
        for d_pick in chosen_days:
            if len(used_this_week) >= len(WEEKLY_TAKEOVER_HEROINES):
                used_this_week.clear()
            if not bag or all(g in used_this_week for g in bag):
                refill = list(WEEKLY_TAKEOVER_HEROINES)
                rng.shuffle(refill)
                bag.extend(refill)
            pick_idx = next((i for i, g in enumerate(bag) if g not in used_this_week), 0)
            cid = bag.pop(pick_idx)
            used_this_week.add(cid)
            schedule[(w, d_pick)] = cid

    return schedule


def _resolve_heroine_private_outfit_pool(cid: str, char_state: Optional[Dict[str, Any]] = None, is_special_invite: bool = False) -> List[str]:
    """
    Enforces each heroine's explicit minimum private-day threshold (`HEROINE_REVEALING_UNLOCK_DAYS`, 5..10 days):
    - Once `private_days_with_leo >= min_days`: returns her 20 fairly revealing private outfits (`{cid}_private_1..20`).
    - Before reaching `min_days`: returns cozy/date non-revealing attire.
    """
    priv_days = int(char_state.get("private_days_with_leo", 0)) if isinstance(char_state, dict) else 0
    min_days = int(HEROINE_REVEALING_UNLOCK_DAYS.get(cid, 5))
    if priv_days >= min_days:
        return [f"{cid}_private_{i}" for i in range(1, 21)]
    if is_special_invite:
        return ["fancy_cocktail_soiree", "lounge_evening", "cafe_weekend", "daily_6"]
    return ["lounge_evening", "cafe_weekend", "casual", "daily_1", "daily_2", "daily_6"]


def get_heroine_weekly_takeover_event(
    week: int,
    day: int,
    seed: int = 2026,
    char_state: Optional[Dict[str, Any]] = None,
) -> Optional[Dict[str, Any]]:
    """Returns the mandatory 1-on-1 `heroine_takeover` event dict if `(week, day)` belongs to one of the 6 heroines."""
    w, d = int(week), int(day)
    if is_ione_takeover_day(w, d, seed):
        return None
    cid = get_weekly_heroine_takeover_schedule(int(seed)).get((w, d))
    if not cid or cid not in HEROINE_PRIVATE_TAKEOVER_SPECS:
        return None
    spec = HEROINE_PRIVATE_TAKEOVER_SPECS[cid]
    excuses = spec["excuses"]
    excuse = excuses[(w * 7 + d * 3 + int(seed)) % len(excuses)]
    priv_days = int(char_state.get("private_days_with_leo", 0)) if isinstance(char_state, dict) else 0
    min_days = int(HEROINE_REVEALING_UNLOCK_DAYS.get(cid, 5))
    unlocked = priv_days >= min_days
    outfit_pool = _resolve_heroine_private_outfit_pool(cid, char_state, is_special_invite=False)
    wardrobe_note = (
        f"Having now spent {priv_days}+ private 1-on-1 days with Leo (meeting her {min_days}-day threshold!), she boldly wears one of her 20 fairly revealing private outfits!"
        if unlocked
        else f"At {priv_days}/{min_days} private days before her revealing private wardrobe unlocks, she wears cozy off-duty loungewear."
    )
    return {
        "id": f"{cid}_takeover_w{w}_d{d}",
        "kind": "heroine_takeover",
        "heroine_id": cid,
        "name": spec["name"],
        "short_badge": spec["short_badge"],
        "weeks_days": [(w, d)],
        "location_id": spec["location_id"],
        "wardrobe_category": "heroine_private_takeover" if unlocked else "daily",
        "outfit_pool": outfit_pool,
        "featured_foods": list(spec["featured_foods"]),
        "feast_scale": 1.25,
        "invite_excuse": excuse,
        "summary": spec["summary"],
        "scene_intro": spec["scene_intro"],
        "claude_directive": f"{spec['claude_directive']} {wardrobe_note}",
    }


def get_mandatory_takeover_event(
    week: int,
    day: int,
    seed: int = 2026,
    char_states: Optional[Dict[str, Dict[str, Any]]] = None,
) -> Optional[Dict[str, Any]]:
    """
    Unified mandatory daytime 1-on-1 takeover resolver:
      1. Priority #1: Ione's 178 random private recovery-loft days (`ione_takeover`).
      2. Priority #2: Weekly random 1-on-1 private takeover day for Nessa, Maëlys, Elowen, Yselle, Saskia, or Léonie (`heroine_takeover`).
    """
    ione_ev = get_ione_takeover_event(week, day, seed)
    if ione_ev is not None:
        return ione_ev
    cid = get_weekly_heroine_takeover_schedule(int(seed)).get((int(week), int(day)))
    cstate = char_states.get(cid) if (cid and isinstance(char_states, dict)) else None
    return get_heroine_weekly_takeover_event(week, day, seed, char_state=cstate)


# ==============================================================================
# 6. DYNAMIC MILESTONE-TRIGGERED 1-ON-1 PRIVATE SPECIAL EVENT INVITATIONS
#    (Triggered whenever Nessa, Maëlys, Elowen, Yselle, Saskia, or Léonie crosses
#     her private-day unlock/anniversary thresholds OR permanent weight milestones!)
# ==============================================================================
HEROINE_MILESTONE_INVITE_THEMES: Dict[str, Dict[str, str]] = {
    "nessa": {
        "venue_title": "Candlelit Psychology Sunroom Private Tasting Date",
        "invite_card": "A warm cinnamon-scented card tucked into Leo's apron pocket: 'Hypothesis confirmed, barista boy—I want you all to myself today for a private multi-course sunroom tasting. Come upstairs alone.'",
        "event_intro": "Waiting behind the locked French doors of **Nessa's Cozy Psychology Tea Lounge & Sunroom** with warm amber fairy lights and a multi-tier pastry spread for two, **Nessa Quillan** greets you with a unusually flustered, possessive smile.",
    },
    "maelys": {
        "venue_title": "Private Noir-Velvet Screening & Truffle Soirée for Two",
        "invite_card": "A sleek matte-black envelope sealed in silver wax on Leo's binder: 'Private 1-on-1 screening & ganache service in my locked media suite today. No other guests permitted—do not keep me waiting.'",
        "event_intro": "Inside the candlelit hush of **Maëlys's Private Velvet Screening & Media Suite**, **Maëlys Corven** clicks the door lock behind you and gestures to a plush chaise for two beside towers of dark-ganache pastries.",
    },
    "elowen": {
        "venue_title": "Private Skylight Art-Loft Sweetheart Tea & Foam-Art Date",
        "invite_card": "A pastel-pink hand-doodled card covered in tiny otters: 'Secret 1-on-1 VIP studio party in my top-floor art loft today!! Just you, me, and a mountain of cream puffs—nobody else allowed!'",
        "event_intro": "Up in **Elowen's Sunlit Top-Floor Art-History Studio & Loft**, **Elowen Vauclair** latches the door with a glowing blush—having decorated her velvet posing settee with fairy lights and trays of sweet cream pastries just for the two of you.",
    },
    "yselle": {
        "venue_title": "Closed-Door Presidential Parlour Private Banquet for Two",
        "invite_card": "An ivory heavy-stock summons stamped with the Debate Presidency seal: 'You are hereby invited—exclusively and 1-on-1—to a private presidential pastry banquet in my locked mahogany parlor today.'",
        "event_intro": "Behind the locked oak doors of **Yselle's Locked Mahogany Debate President's Parlour**, **Yselle Marceau** tries and fails to hide her scarlet blush beside a candlelit silver tea-and-mascarpone banquet set strictly for two.",
    },
    "saskia": {
        "venue_title": "Private Starlight Observatory Dome Cocoa & Pastry Date",
        "invite_card": "A constellation-stamped note slipped shyly under Leo's mug: 'I reserved the rooftop observatory dome for a private 1-on-1 stargazing pastry date just for us... please come alone!'",
        "event_intro": "Beneath the warm fairy-lit copper curve of **Saskia's Private Rooftop Observatory Dome & Star-Chart Nook**, **Saskia Bellant** locks the hatch with trembling, happy fingers and leads you to a cozy blanket nest piled with warm brioches.",
    },
    "leonie": {
        "venue_title": "Executive Top-Floor Conservatory Private VIP Tasting Date",
        "invite_card": "A gold-bordered VIP pass clipped to Leo's schedule: 'Cleared my entire calendar AND yours for a private 1-on-1 conservatory tasting banquet in my locked executive suite. Attendance is mandatory (please)!'",
        "event_intro": "Inside **Léonie's Locked Executive Events Suite & Tasting Lounge**, **Léonie Serrat** sets her tablet face-down for once, locks the suite door, and welcomes you to a private candlelit conservatory spread for two.",
    },
}


def scan_and_queue_heroine_milestone_invites(game: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Checks Nessa, Maëlys, Elowen, Yselle, Saskia, and Léonie for newly crossed private-day
    milestones (unlocking her 10 revealing private outfits at `min_days`, plus `+4` and `+8` private days)
    AND permanent weight-gain milestones (`+4.5 kg`, `+12.5 kg`, `+25.0 kg`, `+41.0 kg`), queueing
    a dynamic 1-on-1 Private Special Event Invitation in `game['pending_heroine_invites']`.
    """
    pending = game.setdefault("pending_heroine_invites", [])
    newly_queued: List[Dict[str, Any]] = []
    char_states = game.get("characters", {})

    weight_milestones = [
        ("weight_s2", 4.5, "Plush Curves Milestone (+4.5+ kg)"),
        ("weight_s4", 12.5, "Lush Chubby Curves Milestone (+12.5+ kg)"),
        ("weight_s6", 25.0, "Deeply Plump Curves Milestone (+25+ kg)"),
        ("weight_s8", 41.0, "Lavishly Heavy Curves Milestone (+41+ kg)"),
    ]

    for cid in WEEKLY_TAKEOVER_HEROINES:
        cstate = char_states.get(cid)
        if not isinstance(cstate, dict):
            continue
        triggered = cstate.setdefault("triggered_private_milestones", [])
        priv_days = int(cstate.get("private_days_with_leo", 0))
        true_gain = max(0.0, float(cstate.get("fat_gain_kg", 0.0)) + float(cstate.get("lean_gain_kg", 0.0)))
        min_rev_days = int(HEROINE_REVEALING_UNLOCK_DAYS.get(cid, 5))
        h_name = CHARACTERS[cid]["name"]
        h_emoji = CHARACTERS[cid]["emoji"]
        theme = HEROINE_MILESTONE_INVITE_THEMES[cid]

        priv_milestones = [
            (
                f"priv_unlock_{min_rev_days}",
                min_rev_days,
                f"🔓 {min_rev_days} Private Days — 20 Revealing Private Outfits Debut!",
            ),
            (
                f"priv_anniv_{min_rev_days + 4}",
                min_rev_days + 4,
                f"💝 {min_rev_days + 4} Private Days — Deep Possessive Exclusivity Date!",
            ),
            (
                f"priv_anniv_{min_rev_days + 8}",
                min_rev_days + 8,
                f"🔥 {min_rev_days + 8} Private Days — Total 1-on-1 Monopoly Banquet!",
            ),
        ]

        for m_key, req_d, m_label in priv_milestones:
            if priv_days >= req_d and m_key not in triggered:
                triggered.append(m_key)
                inv_obj = {
                    "invite_uid": f"{cid}_{m_key}_w{game.get('week', 1)}d{game.get('day', 1)}",
                    "heroine_id": cid,
                    "milestone_key": m_key,
                    "milestone_label": m_label,
                    "title": f"{h_emoji}💝 {h_name}'s Private Special Event Invite: {theme['venue_title']} ({m_label})",
                    "short_badge": f"{h_emoji}💝 {h_name.split()[0]} Private Invite ({m_label.split('—')[0].strip()})",
                    "invite_excuse": theme["invite_card"],
                }
                pending.append(inv_obj)
                newly_queued.append(inv_obj)

        for w_key, req_kg, w_label in weight_milestones:
            if true_gain >= req_kg and w_key not in triggered:
                triggered.append(w_key)
                inv_obj = {
                    "invite_uid": f"{cid}_{w_key}_w{game.get('week', 1)}d{game.get('day', 1)}",
                    "heroine_id": cid,
                    "milestone_key": w_key,
                    "milestone_label": w_label,
                    "title": f"{h_emoji}💝 {h_name}'s Private Special Event Invite: {theme['venue_title']} ({w_label})",
                    "short_badge": f"{h_emoji}💝 {h_name.split()[0]} Private Invite ({w_label})",
                    "invite_excuse": theme["invite_card"],
                }
                pending.append(inv_obj)
                newly_queued.append(inv_obj)

    return newly_queued


def build_heroine_milestone_invite_event(
    invite_entry: Dict[str, Any],
    week: int,
    day: int,
    char_state: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Materializes an accepted milestone `heroine_private_invite` into a full 1-on-1 `active_event` dict."""
    cid = invite_entry["heroine_id"]
    spec = HEROINE_PRIVATE_TAKEOVER_SPECS[cid]
    theme = HEROINE_MILESTONE_INVITE_THEMES[cid]
    h_name = CHARACTERS[cid]["name"]
    priv_days = int(char_state.get("private_days_with_leo", 0)) if isinstance(char_state, dict) else 0
    min_days = int(HEROINE_REVEALING_UNLOCK_DAYS.get(cid, 5))
    unlocked = priv_days >= min_days
    outfit_pool = _resolve_heroine_private_outfit_pool(cid, char_state, is_special_invite=True)
    outfit_clause = (
        f"Having reached {priv_days} private days with Leo (threshold: {min_days}), she explicitly dressed in one of her 20 fairly revealing private outfits just for him!"
        if unlocked
        else f"At {priv_days}/{min_days} private days before unlocking her 20 revealing private outfits, she dressed in a flattering cocktail/date look."
    )
    return {
        "id": invite_entry["invite_uid"],
        "kind": "heroine_private_invite",
        "heroine_id": cid,
        "milestone_label": invite_entry["milestone_label"],
        "name": invite_entry["title"],
        "short_badge": invite_entry["short_badge"],
        "weeks_days": [(int(week), int(day))],
        "location_id": spec["location_id"],
        "wardrobe_category": "heroine_private_takeover" if unlocked else "special_occasion",
        "outfit_pool": outfit_pool,
        "featured_foods": list(spec["featured_foods"]),
        "feast_scale": 1.34,
        "invite_excuse": invite_entry["invite_excuse"],
        "summary": f"{h_name} personally invited Leo 1-on-1 to her {theme['venue_title']} ({invite_entry['milestone_label']}).",
        "scene_intro": f"{theme['event_intro']} *(Milestone Special Event: **{invite_entry['milestone_label']}**!)*",
        "claude_directive": (
            f"ACTIVE 1-ON-1 PRIVATE SPECIAL EVENT INVITATION FROM {h_name.upper()} ('{theme['venue_title']}' — {invite_entry['milestone_label']}): "
            f"{h_name} personally invited Leo completely alone (1-on-1) after reaching this milestone! {outfit_clause} "
            f"Play up her escalating romantic possessiveness, blushing pride/denial as rich banquet treats test her seams, and Leo's sweet 100% obliviousness!"
        ),
    }
