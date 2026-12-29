"""
Canadian Academic Year Calendar, Official & Campus Canadian Holidays,
Daily Dynamic Weather Tracker (updating every in-game day across 6 Canadian seasons),
and Seasonal / Holiday Event Food & Wardrobe Routing for Caldemere University.
"""

from datetime import date, timedelta
import hashlib
from typing import Dict, Any, List, Optional

# Full 52-week Canadian year starting on the Monday of Labour Day Welcome Week (Sept 7 -> Sept 5).
ACADEMIC_START_DATE = date(2026, 9, 7)

CANADIAN_SEASONS: Dict[str, Dict[str, Any]] = {
    "early_autumn": {
        "key": "early_autumn",
        "label": "🍁 Crisp Early Canadian Autumn",
        "temp_high_range": (13, 22),
        "temp_low_range": (4, 12),
        "default_wardrobe_season": "autumn",
    },
    "late_autumn": {
        "key": "late_autumn",
        "label": "🍂 Frosty Late Autumn & Early Flurries",
        "temp_high_range": (-1, 10),
        "temp_low_range": (-8, 2),
        "default_wardrobe_season": "late_autumn",
    },
    "deep_winter": {
        "key": "deep_winter",
        "label": "❄️ Deep Canadian Winter",
        "temp_high_range": (-18, -3),
        "temp_low_range": (-28, -11),
        "default_wardrobe_season": "winter",
    },
    "late_winter": {
        "key": "late_winter",
        "label": "⛸️ Late-Winter Freeze & Chinook Swings",
        "temp_high_range": (-12, 4),
        "temp_low_range": (-22, -6),
        "default_wardrobe_season": "winter",
    },
    "maple_thaw": {
        "key": "maple_thaw",
        "label": "🥞 March Maple-Sap Run & Sugar-Shack Thaw",
        "temp_high_range": (-2, 9),
        "temp_low_range": (-10, 0),
        "default_wardrobe_season": "maple_thaw",
    },
    "early_spring": {
        "key": "early_spring",
        "label": "🌷 Crisp Canadian Spring Melt",
        "temp_high_range": (6, 17),
        "temp_low_range": (-2, 7),
        "default_wardrobe_season": "spring",
    },
    "late_spring": {
        "key": "late_spring",
        "label": "🌿 Warm Canadian Late-Spring Blossom",
        "temp_high_range": (15, 24),
        "temp_low_range": (6, 14),
        "default_wardrobe_season": "spring",
    },
    "canadian_summer": {
        "key": "canadian_summer",
        "label": "☀️ Golden Canadian Summer & Patio Season",
        "temp_high_range": (21, 30),
        "temp_low_range": (13, 20),
        "default_wardrobe_season": "summer",
    },
    "late_summer": {
        "key": "late_summer",
        "label": "🌅 Warm Late-August Harvest & Terrace Breeze",
        "temp_high_range": (17, 27),
        "temp_low_range": (9, 16),
        "default_wardrobe_season": "summer",
    },
}


# Canadian Statutory, Civic & Campus Holidays mapped across the full 52-week year (Sept 7 -> Sept 5)
CANADIAN_HOLIDAYS: List[Dict[str, Any]] = [
    {
        "id": "labour_day_welcome",
        "name": "🍁 Labour Day & Caldemere Frosh Welcome Market",
        "short_badge": "🍁 Labour Day Welcome",
        "weeks_days": [(1, 1), (1, 2)],
        "is_feast_holiday": False,
        "feast_scale": 1.0,
        "featured_location": "maple_harvest_market",
        "featured_foods": ["otter_mocha", "butter_tart_flight"],
        "wardrobe_hint": "campus",
        "summary": "Canadian Labour Day kicks off autumn term with maple-cider stalls and warm bakery samples across campus.",
    },
    {
        "id": "truth_and_reconciliation",
        "name": "🧡 National Day for Truth and Reconciliation",
        "short_badge": "🧡 Sept 30 Commemoration",
        "weeks_days": [(4, 3)],
        "is_feast_holiday": False,
        "feast_scale": 1.0,
        "featured_location": "founders_quad",
        "featured_foods": ["herbal_tea", "red_panda_brioche"],
        "wardrobe_hint": "campus",
        "summary": "Classes pause on September 30 for quiet campus reflection, autumn walks under golden maples, and warm tea.",
    },
    {
        "id": "canadian_thanksgiving",
        "name": "🦃 Canadian Thanksgiving Long Weekend & Harvest Feast",
        "short_badge": "🦃 Canadian Thanksgiving (Oct)",
        "weeks_days": [(6, 5), (6, 6), (6, 7), (7, 1)],
        "is_feast_holiday": True,
        "feast_scale": 1.05,
        "featured_location": "maple_harvest_market",
        "featured_foods": ["butter_tart_flight", "turkey_cranberry_brioche", "pumpkin_pecan_pie"],
        "wardrobe_hint": "holiday_festive",
        "summary": "Canada's October Thanksgiving weekend! Four days of roast-turkey banquets, pecan butter tarts, cranberry stuffing brioches, and spiced pumpkin pie.",
    },
    {
        "id": "founders_masquerade",
        "name": "🎭 Autumn Founders' Masquerade at Valecourt House",
        "short_badge": "🎭 Founders' Masquerade",
        "weeks_days": [(7, 5), (7, 6)],
        "is_feast_holiday": False,
        "feast_scale": 1.0,
        "featured_location": "valecourt_house",
        "featured_foods": ["capybara_tart", "pallas_cat_puff"],
        "wardrobe_hint": "formal",
        "summary": "Formal evening gowns tailored back in September face post-Thanksgiving curves under Valecourt House chandeliers.",
    },
    {
        "id": "halloween_night",
        "name": "🎃 Canadian Campus Halloween & Spiced Nanaimo Night",
        "short_badge": "🎃 Halloween (Oct 31)",
        "weeks_days": [(8, 5), (8, 6)],
        "is_feast_holiday": True,
        "feast_scale": 0.85,
        "featured_location": "gilded_finch",
        "featured_foods": ["nanaimo_bar_stack", "pumpkin_pecan_pie", "otter_mocha"],
        "wardrobe_hint": "holiday_festive",
        "summary": "Frosty October 31 lantern light, costume accessories, and towers of double-custard Nanaimo bars and pumpkin pie.",
    },
    {
        "id": "remembrance_day",
        "name": "🌺 Remembrance Day (November 11)",
        "short_badge": "🌺 Remembrance Day",
        "weeks_days": [(10, 3)],
        "is_feast_holiday": False,
        "feast_scale": 1.0,
        "featured_location": "founders_quad",
        "featured_foods": ["wombat_breve", "herbal_tea"],
        "wardrobe_hint": "campus_winter",
        "summary": "Red poppies pinned to wool coats during the 11:00 AM quad ceremony, followed by quiet steaming mugs indoors.",
    },
    {
        "id": "grey_cup_harvest_bowl",
        "name": "🏆 Late-November Grey Cup & Campus Poutine Tailgate",
        "short_badge": "🏆 Grey Cup Weekend",
        "weeks_days": [(11, 5), (11, 6), (11, 7)],
        "is_feast_holiday": True,
        "feast_scale": 0.92,
        "featured_location": "student_commons",
        "featured_foods": ["quebec_poutine_bowl", "butter_tart_flight", "wombat_breve"],
        "wardrobe_hint": "winter_carnival",
        "summary": "Chilly late-November championship watch parties fueled by squeaky cheese-curd poutine bowls and maple butter tarts.",
    },
    {
        "id": "winter_charity_gala",
        "name": "✨ Winter Charity Gala & Autumn Wager Finale",
        "short_badge": "✨ Winter Charity Gala",
        "weeks_days": [(14, 5), (14, 6), (14, 7)],
        "is_feast_holiday": False,
        "feast_scale": 1.0,
        "featured_location": "valecourt_house",
        "featured_foods": ["pallas_cat_puff", "boxing_day_yule_eggnog"],
        "wardrobe_hint": "formal_winter",
        "summary": "Snowflakes swirl outside Valecourt House as winter velvet and satin gowns face a full term of Gilded Finch indulgence.",
    },
    {
        "id": "christmas_and_boxing_day",
        "name": "🎄 Christmas Day & Canadian Boxing Day Feast Break",
        "short_badge": "🎄 Christmas & Boxing Day",
        "weeks_days": [(16, 4), (16, 5), (16, 6), (16, 7)],
        "is_feast_holiday": True,
        "feast_scale": 1.12,
        "featured_location": "holiday_hearth_lounge",
        "featured_foods": ["boxing_day_yule_eggnog", "nanaimo_bar_stack", "turkey_cranberry_brioche"],
        "wardrobe_hint": "holiday_festive",
        "summary": "Garland firesides, spiced eggnog Bûche de Noël, shortbread tins, and cozy Canadian Boxing Day lounge feasts!",
    },
    {
        "id": "new_years_polar_skate",
        "name": "🎆 New Year's Eve & Polar Rink Hot-Cocoa Night",
        "short_badge": "🎆 New Year's Skate",
        "weeks_days": [(17, 4), (17, 5)],
        "is_feast_holiday": True,
        "feast_scale": 0.90,
        "featured_location": "campus_ice_rink",
        "featured_foods": ["winterlude_beavertail", "otter_mocha"],
        "wardrobe_hint": "winter_carnival",
        "summary": "Lantern-lit skating under crisp January stars with cinnamon-sugar BeaverTails and whipped white mochas.",
    },
    {
        "id": "winterlude_carnival",
        "name": "❄️⛸️ Caldemere Winterlude & Ice-Rink Carnival",
        "short_badge": "⛸️ Winterlude Carnival",
        "weeks_days": [(21, 5), (21, 6), (21, 7)],
        "is_feast_holiday": True,
        "feast_scale": 0.95,
        "featured_location": "campus_ice_rink",
        "featured_foods": ["winterlude_beavertail", "quebec_poutine_bowl", "otter_mocha"],
        "wardrobe_hint": "winter_carnival",
        "summary": "Ice sculptures, outdoor skating loops, fried BeaverTail pastries, and loaded cheese-curd poutine at the rink chalet.",
    },
    {
        "id": "valentines_and_family_day",
        "name": "💝🍁 Valentine's Truffle Eve & Canadian Family Day Long Weekend",
        "short_badge": "🍁 Family Day Weekend (Feb)",
        "weeks_days": [(23, 6), (23, 7), (24, 1)],
        "is_feast_holiday": True,
        "feast_scale": 0.94,
        "featured_location": "holiday_hearth_lounge",
        "featured_foods": ["pallas_cat_puff", "nanaimo_bar_stack", "winterlude_beavertail"],
        "wardrobe_hint": "holiday_festive",
        "summary": "February's Canadian Family Day three-day break brings cocoa truffles, rink outings, and fireside pastry boxes.",
    },
    {
        "id": "cabane_a_sucre_festival",
        "name": "🥞🍁 March Maple Sugar-Shack Festival (Cabane à Sucre)",
        "short_badge": "🥞 Cabane à Sucre Week",
        "weeks_days": [(27, 5), (27, 6), (27, 7), (28, 1)],
        "is_feast_holiday": True,
        "feast_scale": 1.04,
        "featured_location": "cabane_a_sucre",
        "featured_foods": ["cabane_maple_taffy_pie", "butter_tart_flight", "red_panda_brioche"],
        "wardrobe_hint": "winter_carnival",
        "summary": "The spring maple sap is running! Hot maple taffy rolled on clean snow, Quebec tarte au sucre, and maple-butter brioche.",
    },
    {
        "id": "easter_long_weekend",
        "name": "🌷 Good Friday & Easter Monday Spring Brioche Weekend",
        "short_badge": "🌷 Easter Long Weekend",
        "weeks_days": [(30, 5), (30, 6), (30, 7), (31, 1)],
        "is_feast_holiday": True,
        "feast_scale": 0.92,
        "featured_location": "maple_harvest_market",
        "featured_foods": ["easter_hot_cross_cream", "capybara_tart"],
        "wardrobe_hint": "holiday_festive",
        "summary": "Four-day Canadian Easter break featuring warm maple-glazed hot cross brioche buns and clotted cream.",
    },
    {
        "id": "spring_garden_finale",
        "name": "🌸 Spring Term Conservatory Garden Reception",
        "short_badge": "🌸 Spring Garden Reception",
        "weeks_days": [(32, 5), (32, 6), (32, 7)],
        "is_feast_holiday": False,
        "feast_scale": 1.0,
        "featured_location": "valecourt_house",
        "featured_foods": ["easter_hot_cross_cream", "capybara_tart"],
        "wardrobe_hint": "formal",
        "summary": "Cherry blossoms and warm April sunshine usher in Caldemere's spring-to-summer courtyard season.",
    },
    {
        "id": "victoria_day_weekend",
        "name": "🎆🍁 Victoria Day ('May Two-Four') Long Weekend & Patio Opener",
        "short_badge": "🍁 Victoria Day Weekend",
        "weeks_days": [(37, 6), (37, 7), (38, 1)],
        "is_feast_holiday": True,
        "feast_scale": 0.96,
        "featured_location": "maple_harvest_market",
        "featured_foods": ["butter_tart_flight", "capybara_tart", "otter_mocha"],
        "wardrobe_hint": "holiday_festive",
        "summary": "Canada's May long weekend opens outdoor café terraces with fireworks, butter tarts, and cream pastries.",
    },
    {
        "id": "canada_day_festival",
        "name": "🇨🇦🎆 Canada Day (July 1) Summer Banquet & Fireworks Night",
        "short_badge": "🇨🇦 Canada Day (July 1)",
        "weeks_days": [(43, 4), (43, 5), (43, 6), (43, 7)],
        "is_feast_holiday": True,
        "feast_scale": 1.06,
        "featured_location": "maple_harvest_market",
        "featured_foods": ["butter_tart_flight", "nanaimo_bar_stack", "quebec_poutine_bowl"],
        "wardrobe_hint": "holiday_festive",
        "summary": "Four days of July 1st Canadian summer festivities featuring maple butter tarts, Nanaimo bars, poutine, and fireworks.",
    },
    {
        "id": "august_civic_holiday",
        "name": "☀️🥧 Canadian August Civic Holiday Midsummer Feast",
        "short_badge": "☀️ August Civic Holiday",
        "weeks_days": [(47, 6), (47, 7), (48, 1)],
        "is_feast_holiday": True,
        "feast_scale": 0.95,
        "featured_location": "founders_quad",
        "featured_foods": ["capybara_tart", "pallas_cat_puff", "wombat_breve"],
        "wardrobe_hint": "holiday_festive",
        "summary": "Warm midsummer long-weekend picnics across Founder's Quad with chilled breves and berry-cream pastries.",
    },
    {
        "id": "full_year_summer_finale",
        "name": "🌅✨ Full 52-Week Year Late-Summer Gala Finale",
        "short_badge": "🌅 52-Week Year Finale",
        "weeks_days": [(52, 5), (52, 6), (52, 7)],
        "is_feast_holiday": True,
        "feast_scale": 1.05,
        "featured_location": "valecourt_house",
        "featured_foods": ["capybara_tart", "butter_tart_flight", "pallas_cat_puff"],
        "wardrobe_hint": "formal",
        "summary": "Golden late-August and early-September evenings celebrate a full 52-week Canadian year of romance and indulgence.",
    },
]


_WEATHER_PATTERNS: Dict[str, List[Dict[str, Any]]] = {
    "early_autumn": [
        {"icon": "☀️", "name": "Crisp Golden-Maple Sunshine", "temp_shift": 3, "wind": (9, 18), "precip": "Dry rustling maple leaves", "craving_mod": 0.00, "pal_mod": 0.03},
        {"icon": "🌤️", "name": "Breezy Autumn Blue Sky", "temp_shift": 0, "wind": (14, 26), "precip": "Clear crisp air", "craving_mod": 0.02, "pal_mod": 0.02},
        {"icon": "🌥️", "name": "Cool Sweater-Weather Overcast", "temp_shift": -2, "wind": (12, 22), "precip": "Damp autumn mist", "craving_mod": 0.05, "pal_mod": -0.01},
        {"icon": "🌧️", "name": "Chilly October Rain Showers", "temp_shift": -4, "wind": (18, 32), "precip": "6–12 mm cold rain", "craving_mod": 0.09, "pal_mod": -0.04},
    ],
    "late_autumn": [
        {"icon": "🌫️", "name": "Silver Morning Frost & Woodsmoke", "temp_shift": -1, "wind": (10, 20), "precip": "Heavy frost on quad grass", "craving_mod": 0.06, "pal_mod": 0.00},
        {"icon": "🌨️", "name": "First Wet November Snow Flurries", "temp_shift": -4, "wind": (20, 35), "precip": "2–5 cm wet flurries", "craving_mod": 0.11, "pal_mod": -0.05},
        {"icon": "🌧️", "name": "Biting Freezing Drizzle", "temp_shift": -3, "wind": (22, 38), "precip": "Icy glaze on stone paths", "craving_mod": 0.12, "pal_mod": -0.06},
        {"icon": "⛅", "name": "Brisk Sun & Sharp North Wind", "temp_shift": 2, "wind": (16, 28), "precip": "Crisp dry air", "craving_mod": 0.05, "pal_mod": 0.01},
    ],
    "deep_winter": [
        {"icon": "❄️", "name": "Heavy Canadian Snowfall", "temp_shift": -2, "wind": (22, 40), "precip": "14–22 cm fresh powder", "craving_mod": 0.16, "pal_mod": -0.08},
        {"icon": "🥶", "name": "Crisp Arctic Cold Snap & Hoarfrost", "temp_shift": -7, "wind": (18, 34), "precip": "Sparkling diamond dust", "craving_mod": 0.18, "pal_mod": -0.09},
        {"icon": "🌨️", "name": "Blowing Drifts & Café Window Frost", "temp_shift": -4, "wind": (28, 46), "precip": "8–12 cm drifting snow", "craving_mod": 0.15, "pal_mod": -0.07},
        {"icon": "☀️", "name": "Dazzling Bluebird Snow-Glare Sun", "temp_shift": 3, "wind": (8, 16), "precip": "Packed squeaky snowbanks", "craving_mod": 0.08, "pal_mod": -0.01},
    ],
    "late_winter": [
        {"icon": "🌬️", "name": "Warm Chinook Arch & Sudden Thaw", "temp_shift": 7, "wind": (24, 42), "precip": "Dripping eaves & soft snow", "craving_mod": 0.05, "pal_mod": 0.02},
        {"icon": "⛸️", "name": "Crisp Skating-Rink Sunshine", "temp_shift": 1, "wind": (10, 19), "precip": "Fast smooth outdoor ice", "craving_mod": 0.09, "pal_mod": 0.02},
        {"icon": "🌨️", "name": "February Blizzard Squall", "temp_shift": -5, "wind": (30, 48), "precip": "15 cm blowing snow", "craving_mod": 0.16, "pal_mod": -0.08},
        {"icon": "🌥️", "name": "Frosty Flurry Overcast", "temp_shift": -2, "wind": (14, 25), "precip": "Light 3 cm powder", "craving_mod": 0.11, "pal_mod": -0.04},
    ],
    "maple_thaw": [
        {"icon": "🥞", "name": "Sunny Days & Freezing Nights (Ideal Sap Run!)", "temp_shift": 3, "wind": (10, 18), "precip": "Maple sap flowing fast", "craving_mod": 0.08, "pal_mod": 0.02},
        {"icon": "🌨️", "name": "Fresh Sugar-Snow Dusting", "temp_shift": -3, "wind": (15, 28), "precip": "4 cm clean taffy-snow", "craving_mod": 0.10, "pal_mod": -0.02},
        {"icon": "🌦️", "name": "Mild March Thaw & Puddles", "temp_shift": 4, "wind": (14, 24), "precip": "Melting snowbanks", "craving_mod": 0.04, "pal_mod": 0.01},
    ],
    "early_spring": [
        {"icon": "🌷", "name": "Mild Spring Sun & Terrace Breeze", "temp_shift": 3, "wind": (10, 18), "precip": "Crocuses along quad walks", "craving_mod": 0.00, "pal_mod": 0.04},
        {"icon": "🌦️", "name": "April Spring Showers", "temp_shift": -1, "wind": (16, 26), "precip": "5–9 mm warm rain", "craving_mod": 0.05, "pal_mod": -0.02},
        {"icon": "🌤️", "name": "Crisp Morning Frost & Bright Afternoon", "temp_shift": 1, "wind": (11, 20), "precip": "Clear spring sky", "craving_mod": 0.01, "pal_mod": 0.03},
    ],
    "late_spring": [
        {"icon": "🌿", "name": "Warm Lilac-Breeze Sunshine", "temp_shift": 2, "wind": (9, 17), "precip": "Blooming campus lilacs", "craving_mod": 0.01, "pal_mod": 0.04},
        {"icon": "🌦️", "name": "Passing May Sun-Shower", "temp_shift": -2, "wind": (14, 24), "precip": "4–8 mm warm rain", "craving_mod": 0.04, "pal_mod": -0.01},
        {"icon": "☀️", "name": "Golden Courtyard Patio Afternoon", "temp_shift": 3, "wind": (8, 15), "precip": "Clear blue sky", "craving_mod": 0.02, "pal_mod": 0.03},
    ],
    "canadian_summer": [
        {"icon": "☀️", "name": "Golden Canadian Summer Sunshine", "temp_shift": 2, "wind": (8, 16), "precip": "Warm dry patio air", "craving_mod": 0.02, "pal_mod": 0.02},
        {"icon": "🌤️", "name": "Warm Lakeside Breeze & Iced-Latte Weather", "temp_shift": 0, "wind": (11, 20), "precip": "Bright summer clouds", "craving_mod": 0.03, "pal_mod": 0.03},
        {"icon": "⛈️", "name": "Humid Afternoon Summer Sun-Shower", "temp_shift": -2, "wind": (16, 28), "precip": "Brief warm summer rain", "craving_mod": 0.06, "pal_mod": -0.03},
    ],
    "late_summer": [
        {"icon": "🌅", "name": "Warm Late-August Harvest Sun", "temp_shift": 2, "wind": (9, 17), "precip": "Golden late-summer light", "craving_mod": 0.03, "pal_mod": 0.03},
        {"icon": "🌤️", "name": "Breezy Terrace Evening & Cool Dusk", "temp_shift": -1, "wind": (12, 22), "precip": "Crisp evening breeze", "craving_mod": 0.04, "pal_mod": 0.02},
        {"icon": "🌦️", "name": "Late-Summer Café Rain Shower", "temp_shift": -3, "wind": (15, 25), "precip": "5–10 mm warm rain", "craving_mod": 0.06, "pal_mod": -0.02},
    ],
}


def get_calendar_date(week: int, day: int) -> date:
    """Converts (week 1..52, day 1..7) into a concrete Canadian calendar date."""
    offset_days = max(0, (int(week) - 1) * 7 + (int(day) - 1))
    return ACADEMIC_START_DATE + timedelta(days=offset_days)


def get_season_for_week(week: int) -> Dict[str, Any]:
    """Maps week (1..52) into one of 9 Canadian seasonal regimes across the full year."""
    w = int(week)
    if w <= 7:
        return CANADIAN_SEASONS["early_autumn"]
    elif w <= 12:
        return CANADIAN_SEASONS["late_autumn"]
    elif w <= 20:
        return CANADIAN_SEASONS["deep_winter"]
    elif w <= 25:
        return CANADIAN_SEASONS["late_winter"]
    elif w <= 28:
        return CANADIAN_SEASONS["maple_thaw"]
    elif w <= 34:
        return CANADIAN_SEASONS["early_spring"]
    elif w <= 39:
        return CANADIAN_SEASONS["late_spring"]
    elif w <= 48:
        return CANADIAN_SEASONS["canadian_summer"]
    else:
        return CANADIAN_SEASONS["late_summer"]


def get_active_canadian_holiday(week: int, day: int) -> Optional[Dict[str, Any]]:
    """Returns active Canadian statutory/campus holiday dict if (week, day) falls on a holiday, else None."""
    target = (int(week), int(day))
    for hol in CANADIAN_HOLIDAYS:
        if target in hol["weeks_days"]:
            return dict(hol)
    return None


def get_upcoming_canadian_holiday(week: int, day: int) -> Optional[Dict[str, Any]]:
    """Finds the next upcoming Canadian holiday within the academic year and days remaining until it starts."""
    cur_abs = (int(week) - 1) * 7 + int(day)
    best: Optional[Dict[str, Any]] = None
    best_delta = 999
    for hol in CANADIAN_HOLIDAYS:
        first_w, first_d = hol["weeks_days"][0]
        hol_abs = (first_w - 1) * 7 + first_d
        delta = hol_abs - cur_abs
        if 0 < delta < best_delta:
            best_delta = delta
            best = dict(hol)
            best["days_until"] = delta
            best["start_date_str"] = get_calendar_date(first_w, first_d).strftime("%b %d")
    return best


def get_daily_canadian_weather(week: int, day: int, seed: int = 2026) -> Dict[str, Any]:
    """
    Computes deterministic, daily-updating Canadian weather for (week, day, seed).
    Updates automatically every new day with realistic highs/lows, windchill, snow/rain,
    wardrobe layering cues, and cozy café craving / walking PAL modifiers.
    """
    cal_date = get_calendar_date(week, day)
    season = get_season_for_week(week)
    s_key = season["key"]
    patterns = _WEATHER_PATTERNS[s_key]

    digest = hashlib.sha256(f"weather|{seed}|w{week}|d{day}".encode("utf-8")).hexdigest()
    h_int = int(digest[:12], 16)

    pat = patterns[h_int % len(patterns)]
    hi_lo, hi_hi = season["temp_high_range"]
    lo_lo, lo_hi = season["temp_low_range"]

    base_high = hi_lo + ((h_int // 7) % max(1, (hi_hi - hi_lo + 1)))
    high_c = base_high + pat["temp_shift"]
    low_c = min(high_c - 4, lo_lo + ((h_int // 19) % max(1, (lo_hi - lo_lo + 1))) + (pat["temp_shift"] // 2))

    w_lo, w_hi = pat["wind"]
    wind_kmh = w_lo + ((h_int // 31) % max(1, (w_hi - w_lo + 1)))

    if high_c <= 10 and wind_kmh >= 5:
        v_pow = wind_kmh ** 0.16
        feels_c = round(13.12 + 0.6215 * high_c - 11.37 * v_pow + 0.3965 * high_c * v_pow)
    else:
        feels_c = high_c

    holiday = get_active_canadian_holiday(week, day)
    upcoming = get_upcoming_canadian_holiday(week, day)

    if feels_c <= -15:
        layer_cue = "Biting sub-zero windchill drives everyone into heavy winter coats, scarves, and fleece-lined layers—and straight toward hot breve lattes."
    elif feels_c <= 0:
        layer_cue = "Freezing Canadian air calls for wool coats, knitwear, and cozy booths beside fogged café windows."
    elif feels_c <= 11:
        layer_cue = "Crisp sweater-and-trench weather sets gold and crimson leaves swirling across campus paths."
    else:
        layer_cue = "Mild sun warms the stone walkways, letting lighter cardigans, blouses, and pleated skirts catch the breeze."

    return {
        "date_iso": cal_date.isoformat(),
        "date_pretty": cal_date.strftime("%A, %b %d"),
        "month_day": cal_date.strftime("%b %d"),
        "weekday": cal_date.strftime("%A"),
        "season_key": s_key,
        "season_label": season["label"],
        "icon": pat["icon"],
        "condition": pat["name"],
        "high_c": int(high_c),
        "low_c": int(low_c),
        "feels_like_c": int(feels_c),
        "wind_kmh": int(wind_kmh),
        "precip_note": pat["precip"],
        "craving_mod": float(pat["craving_mod"]),
        "pal_mod": float(pat["pal_mod"]),
        "layer_cue": layer_cue,
        "active_holiday": holiday,
        "upcoming_holiday": upcoming,
    }
