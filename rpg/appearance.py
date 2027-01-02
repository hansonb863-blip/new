"""
Dynamic multi-stage physical appearance, Body Fat %, diversified 10-outfit Canadian seasonal/holiday wardrobes,
multi-posture engine (6 character-authentic postures per heroine), highlighted Wardrobe Malfunction system (Tiers 0–4),
distinct heroine speech profiles (1–2 signature denial quotes + ~82% live improvisation),
post-feast satiety hangover vs. heavy-weight appetite cues,
and explicit visual distinction between TEMPORARY STOMACH BLOAT vs. ACTUAL PERMANENT WEIGHT GAIN.
"""

import re
from typing import Dict, Any, Tuple, List, Optional
from rpg.data import (
    CHARACTERS,
    LOCATIONS,
    AFTER_CLOSE_SLOT_IDX,
    PRIVATE_LOCKED_LOCATION_IDS,
    HEROINE_REVEALING_UNLOCK_DAYS,
)
from rpg.events import get_outfit_category_info
from rpg.canadian_calendar import get_daily_canadian_weather, get_season_for_week
from rpg.metabolism import (
    get_character_metrics,
    get_outfit_fit_metrics,
    get_underwear_allowance_kg,
    mark_outfit_broken_today,
    mark_underwear_broken_today,
    compute_regional_folds_and_rolls,
)
from rpg.heroine_speech import HEROINE_SPEECH_PROFILES, generate_heroine_denial_quote


WARDROBE_LABELS: Dict[str, str] = {
    "campus": "🍁 Early-Autumn Campus Look",
    "campus_alt": "🍂 Crisp Sweater-Weather Campus Look",
    "campus_winter": "❄️ Deep Canadian Winter Parka & Wool Look",
    "campus_spring": "🌷 Spring Blossom & Terrace Campus Look",
    "rainy_day": "🌧️ Rainy Autumn & Chinook Trench Look",
    "study_library": "📚 Library & Seminar Layered Look",
    "cafe": "☕ Signature Café Outfit",
    "cafe_alt": "🥐 Alternate Cozy Café Look",
    "cafe_weekend": "🧁 Weekend Bakery & Brunch Outfit",
    "winter_carnival": "⛸️ Winterlude Rink & Sugar-Shack Gear",
    "holiday_festive": "🎄 Canadian Holiday & Harvest Knitwear",
    "casual": "🎲 Casual Weekend / Hobby Look",
    "lounge_evening": "🌙 Cozy Dorm & After-Hours Lounge Set",
    "daily_1": "☀️ Daily Rotation #1: Signature Streetwear / Studio Look",
    "daily_2": "☀️ Daily Rotation #2: Smart Campus & Café Look",
    "daily_3": "☀️ Daily Rotation #3: Relaxed Knit & Lounge Look",
    "daily_4": "☀️ Daily Rotation #4: Crisp Daytime Chic Look",
    "daily_5": "☀️ Daily Rotation #5: Midweek Campus Favorite",
    "daily_6": "☀️ Daily Rotation #6: Afternoon Study & Stroll Look",
    "daily_7": "☀️ Daily Rotation #7: Tailored Everyday Ensemble",
    "daily_8": "☀️ Daily Rotation #8: Layered Coffee-Run Outfit",
    "daily_9": "☀️ Daily Rotation #9: Cozy Errands & Hangout Look",
    "daily_10": "☀️ Daily Rotation #10: Classic Weekend Campus Look",
    "daily_11": "⚡ Crop & Leggings #11: Dusty-Rose Twist Crop & Yoga Leggings",
    "daily_12": "⚡ Crop & Leggings #12: Charcoal Half-Zip Crop & Wine Leggings",
    "daily_13": "⚡ Crop & Leggings #13: Oatmeal Sweetheart Crop & Flared Leggings",
    "daily_14": "⚡ Crop & Leggings #14: Pine Cross-Hem Crop & Gloss-Panel Leggings",
    "daily_15": "⚡ Crop & Leggings #15: Terracotta Thermal Crop & Espresso Leggings",
    "daily_16": "⚡ Crop & Leggings #16: Ice-Blue Open-Back Crop & V-Waist Leggings",
    "daily_17": "⚡ Crop & Leggings #17: Black Varsity Baby-Tee Crop & Olive Leggings",
    "daily_18": "⚡ Crop & Leggings #18: Plum-Berry Scoop Crop & Sculpt Leggings",
    "delphine_crop_1": "👑 Delphine Daytime Crop #1: Micro-Cropped Champagne Cashmere Tie Cardigan & Mini-Skirt",
    "delphine_crop_2": "👑 Delphine Daytime Crop #2: Single-Button Ivory Rib Baby-Tee Crop & Camel Trousers",
    "delphine_crop_3": "👑 Delphine Daytime Crop #3: Off-Shoulder Blush Angora Wrap Crop & Pleated Tweed Skirt",
    "delphine_crop_4": "👑 Delphine Daytime Crop #4: Sapphire Satin Corset Crop Cami & Cropped Bouclé Jacket",
    "delphine_crop_5": "👑 Delphine Daytime Crop #5: Deep-Scoop Cream Silk Halter Crop & Houndstooth Mini-Skirt",
    "delphine_crop_6": "👑 Delphine Daytime Crop #6: Front-Laced Burgundy Velvet Micro-Crop & Low-Rise Denim",
    "delphine_crop_7": "👑 Delphine Daytime Crop #7: Two-Button Cropped Mohair Cardigan & Bare-Midriff Mini-Skirt",
    "delphine_crop_8": "👑 Delphine Daytime Crop #8: Plunging Ivory Tie-Under-Bust Silk Crop & Satin Trousers",
    "delphine_crop_9": "👑 Delphine Daytime Crop #9: Champagne Off-Shoulder Tube Crop & Velvet Mini-Skirt",
    "delphine_crop_10": "👑 Delphine Daytime Crop #10: Espresso Cashmere Keyhole Crop Sweater & Wool Shorts",
    "formal": "🎭 Special Occasion: Signature Evening Gown",
    "formal_winter": "✨ Special Occasion: Winter Velvet & Satin Gala Gown",
    "fancy_masquerade_gown": "🎭 Fancy Couture: Corseted Masquerade Ballgown",
    "fancy_cocktail_soiree": "🥂 Fancy Couture: Sculpted Cocktail & Champagne Soirée Dress",
    "fancy_opera_symphony": "🎻 Fancy Couture: Velvet Symphony & VIP Opera Ensemble",
    "fancy_charity_banquet": "💎 Fancy Couture: Black-Tie Charity Banquet Gown",
    "fancy_garden_gala": "🌸 Fancy Couture: Spring Conservatory & Garden Gala Dress",
    "after_close_velvet_slip": "🕯️ Hideaway Lingerie #1: Sheer Ruby-Velvet & Eyelash-Lace Chemise & Garter Stockings",
    "after_close_lace_bustier": "🕯️ Hideaway Lingerie #2: Sheer Black Chantilly-Lace Garter Bustier & Silk Thigh-Highs",
    "after_close_cropped_wrap": "🕯️ Hideaway Lingerie #3: Plunging Ivory Sheer-Lace Bralette, Micro-Knickers & Sheer Shrug",
    "after_close_silk_halter": "🕯️ Hideaway Lingerie #4: Backless Sapphire-Satin Plunge Teddy & Sheer Stockings",
    "after_close_offshoulder_knit": "🕯️ Hideaway Lingerie #5: Translucent Rose-Champagne Lace Plunge Bodysuit & Garters",
    "after_close_satin_peignoir": "🕯️ Hideaway Lingerie #6: Open Pearl Chiffon Peignoir, Cranberry Push-Up & Garter Belt",
    "after_close_emerald_corset_mini": "🕯️ Hideaway Lingerie #7: Emerald Satin & Black Mesh Garter Corset & String Briefs",
    "after_close_chiffon_babydoll": "🕯️ Hideaway Lingerie #8: See-Through Plum Chiffon Plunge Babydoll & Sheer Panties",
    "after_close_gold_chain_bandeau": "🕯️ Hideaway Lingerie #9: Champagne Strappy Plunge Set, Gold Belly-Chain & Garters",
    "after_close_sheer_mesh_bodysuit": "🕯️ Hideaway Lingerie #10: Ivory-Gold Sheer Floral-Lace Plunge Teddy & Pearl Stockings",
    "after_close_crimson_kimono_lounge": "🕯️ Hideaway Lingerie #11: Sheer Crimson Organza Robe, Strappy Black Lace Bra & Garters",
    "after_close_midnight_velvet_bustier_dress": "🕯️ Hideaway Lingerie #12: Midnight-Velvet Longline Garter Bustier & Sheer Lace Briefs",
    "after_close_rose_silk_cowl_mini": "🕯️ Hideaway Lingerie #13: Whisper-Thin Rose-Gold Micro-Chemise & Ribbon-Side Panties",
    "after_close_black_lace_corset_romper": "🕯️ Hideaway Lingerie #14: Sheer Black Floral-Lace Corset Teddy & Garter Stockings",
    "after_close_wine_satin_wrap_bralette": "🕯️ Hideaway Lingerie #15: Plunging Wine-Satin Strappy Bra, Garter Belt & Thigh-Highs",
    "after_close_champagne_mesh_cutout_dress": "🕯️ Hideaway Lingerie #16: Sheer Illusion-Mesh Champagne Lace Chemise & Scalloped Briefs",
    "after_close_sapphire_chiffon_slip_set": "🕯️ Hideaway Lingerie #17: See-Through Sapphire Eyelash-Lace Babydoll & Ribbon Panties",
    "after_close_pearl_halter_chain_mini": "🕯️ Hideaway Lingerie #18: Pearl-Chain Ivory Satin Plunge Bustier & Garter Clips",
    "after_close_burgundy_velvet_corset_shorts": "🕯️ Hideaway Lingerie #19: Lace-Up Burgundy Velvet Boudoir Corset & Lace Tap-Panties",
    "after_close_ivory_silk_camisole_slit": "🕯️ Hideaway Lingerie #20: Plunging Ivory French-Lace Boudoir Cami & High-Cut Panties",
    "after_close_obsidian_sheer_cardigan_mini": "🕯️ Hideaway Lingerie #21: Open Gossamer Black Lace Robe, Emerald Plunge Bra & Garters",
    "after_close_22": "🕯️ Hideaway Lingerie #22: Pearl-Button Champagne Chantilly-Lace Boudoir Corset & Garters",
    "after_close_23": "🕯️ Hideaway Lingerie #23: Ruby-Satin Front-Clasp Eyelash-Lace Balconette & Thigh-Highs",
    "after_close_24": "🕯️ Hideaway Lingerie #24: Midnight-Sapphire Lace-Cup Silk Chemise & Lace Briefs",
    "after_close_25": "🕯️ Hideaway Lingerie #25: Ivory Organza Robe, Rose-Champagne Plunge Bustier & Ribbon Briefs",
    "after_close_26": "🕯️ Hideaway Lingerie #26: Black Velvet & Floral-Lace Gold-Clasp Plunge Teddy & Garters",
    "after_close_27": "🕯️ Hideaway Lingerie #27: Wine-Burgundy Buttoned Longline Bralette & Lace Tap Shorts",
    "after_close_28": "🕯️ Hideaway Lingerie #28: Blush-Gold Ribbon-Laced Sweetheart Corset & Pearl Garters",
    "after_close_29": "🕯️ Hideaway Lingerie #29: Deep-Plunge Emerald Silk Slip Nightdress & Black Lace Panels",
    "after_close_30": "🕯️ Hideaway Lingerie #30: Cranberry French-Lace Plunge Bra & Hooked Garter Waist-Cincher",
    "after_close_31": "🕯️ Hideaway Lingerie #31: Translucent Plum-Chiffon Pearl-Button Boudoir Nightdress",
    "after_close_32": "🕯️ Hideaway Lingerie #32: Boned Ivory Satin & Gold-Lace Plunge Torsolette & Stockings",
    "after_close_33": "🕯️ Hideaway Lingerie #33: Backless Obsidian Satin & Rose-Gold Lace Plunge Teddy",
    "after_close_34": "🕯️ Hideaway Lingerie #34: Parted Sapphire Chiffon Robe & Silver-Clasp Ivory Lace Set",
    "after_close_35": "🕯️ Hideaway Lingerie #35: Front-Zipped Garnet Velvet Boudoir Bustier & Silk Thigh-Highs",
    "after_close_36": "🕯️ Hideaway Lingerie #36: Pearl-Button Champagne Silk Plunge Cami & French-Lace Briefs",
    "after_close_37": "🕯️ Hideaway Lingerie #37: Dark-Amethyst Floral-Lace Bow-Hook Garter Corset & Briefs",
    "after_close_38": "🕯️ Hideaway Lingerie #38: Rose-Ivory Keyhole-Clasp Silk Chemise & Ribbon Briefs",
    "after_close_39": "🕯️ Hideaway Lingerie #39: Black Satin & Champagne-Lace Gold-Clip Plunge Bustier",
    "after_close_40": "🕯️ Hideaway Lingerie #40: Ruby Chiffon Tie Shrug, Black Chantilly Plunge Bra & Garters",
    "after_close_41": "🕯️ Hideaway Lingerie #41: Royal-Blue Satin & Ivory-Lace Plunge Corset Bodysuit & Pearl Stockings",
    "after_close_42": "🕯️ Hideaway Lingerie #42: Champagne Chantilly-Lace Balconette, Satin Garters & Ivory Silk Stockings",
    "after_close_43": "🕯️ Hideaway Lingerie #43: Plunging Ruby Velvet & Black Eyelash-Lace Pearl-Hook Teddy",
    "after_close_44": "🕯️ Hideaway Lingerie #44: Boned Midnight-Sapphire Silk Half-Corset & Seamed Stockings",
    "after_close_45": "🕯️ Hideaway Lingerie #45: Translucent Blush-Gold Silk-Organza French-Lace Babydoll",
    "after_close_46": "🕯️ Hideaway Lingerie #46: Open Black Chantilly Peignoir & Crimson Strappy Push-Up Garter Set",
    "after_close_47": "🕯️ Hideaway Lingerie #47: Ribbon-Laced Emerald Satin Torsolette Corset & Black Stockings",
    "after_close_48": "🕯️ Hideaway Lingerie #48: Whisper-Thin Ivory Silk Micro-Slip with Gold-Lace Plunge",
    "after_close_49": "🕯️ Hideaway Lingerie #49: Pearl-Clasp Rose-Champagne Lace Bralette & Garter Waist-Cincher",
    "after_close_50": "🕯️ Hideaway Lingerie #50: Keyhole Obsidian Satin-Lace Bodysuit Under Burgundy Chiffon Robe",
    "after_close_51": "🕯️ Hideaway Lingerie #51: Strappy Cage-Front Royal-Plum Balconette & Lace Garter Skirt",
    "after_close_52": "🕯️ Hideaway Lingerie #52: Deep-V Cranberry Eyelash-Lace Corset Cami & Satin Boyshorts",
    "after_close_53": "🕯️ Hideaway Lingerie #53: Backless Champagne Silk & Chantilly-Lace Bow Halter Teddy",
    "after_close_54": "🕯️ Hideaway Lingerie #54: Front-Hooked Sapphire Floral-Lace Longline Bustier & Stockings",
    "after_close_55": "🕯️ Hideaway Lingerie #55: Translucent Rose-Ruby Tulle Boned-Satin Push-Up Babydoll",
    "after_close_56": "🕯️ Hideaway Lingerie #56: Ivory & Gold Embroidered Tulle Balconette & Pearl Garter Set",
    "after_close_57": "🕯️ Hideaway Lingerie #57: Front-Zip Black Satin Floral-Lace Corset Bodysuit & Stockings",
    "after_close_58": "🕯️ Hideaway Lingerie #58: Low-Cut Wine-Berry Silk Gold-Chain & Black Eyelash-Lace Chemise",
    "after_close_59": "🕯️ Hideaway Lingerie #59: Parted Ivory Chiffon Negligee & Emerald Satin Plunge Garter Set",
    "after_close_60": "🕯️ Hideaway Lingerie #60: Boned Rose-Gold Underbust Corset & White Chantilly Plunge Set",
    "after_close_61": "🕯️ Hideaway Lingerie #61: Plunging Dark-Amethyst Velvet & Noir-Lace Crystal-Clasp Teddy",
    "after_close_62": "🕯️ Hideaway Lingerie #62: Strappy Gold-Hardware Crimson Satin Plunge Bra & Lace Thigh-Highs",
    "after_close_63": "🕯️ Hideaway Lingerie #63: Translucent Midnight Chiffon Silver-Ribbon Empire Babydoll",
    "after_close_64": "🕯️ Hideaway Lingerie #64: Pearl-Hooked Ivory Chantilly-Lace Bustier & Champagne Stockings",
    "after_close_65": "🕯️ Hideaway Lingerie #65: High-Slit Black Silk Boudoir Slip with Ruby Lace Plunge Cups",
    "after_close_66": "🕯️ Hideaway Lingerie #66: Front-Laced Burgundy Velvet Boudoir Corset & Black Lace Tap-Panties",
    "after_close_67": "🕯️ Hideaway Lingerie #67: Sheer Champagne Floral-Lace Diamond-Cutout Pearl-Strap Teddy",
    "after_close_68": "🕯️ Hideaway Lingerie #68: Sheer Emerald Organza Shrug & Black Satin Push-Up Garter Set",
    "after_close_69": "🕯️ Hideaway Lingerie #69: Plunging Sapphire Satin Side-Laced Halter Lingerie Bodysuit",
    "after_close_70": "🕯️ Hideaway Lingerie #70: Translucent Blush-Ivory Tulle Gold-Lace Plunge Babydoll",
    "after_close_71": "🕯️ Hideaway Lingerie #71: Crimson & Gold French Chantilly-Lace Longline Bustier & Seamed Stockings",
    "ione_private_1": "⚡ Ione Private Loft #1: Plunging Emerald Mesh Bralette & Studio Micro-Shorts",
    "ione_private_2": "⚡ Ione Private Loft #2: Deep-Scoop Micro-Crop Tank & Low-Slung Recovery Shorts",
    "ione_private_3": "⚡ Ione Private Loft #3: Sheer-Panel Plunge Zip Crop Vest & Second-Skin Shorts",
    "ione_private_4": "⚡ Ione Private Loft #4: Backless Burgundy Wrap Bralette & V-Dip Micro-Leggings",
    "ione_private_5": "⚡ Ione Private Loft #5: Low-Cut Forest Keyhole Cami & Slit Satin Track Shorts",
    "ione_private_6": "⚡ Ione Private Loft #6: Plunging Criss-Cross Bodysuit & Cropped Mesh Bolero",
    "ione_private_7": "⚡ Ione Private Loft #7: Off-Shoulder Terracotta Tube Crop & High-Waist Micro-Shorts",
    "ione_private_8": "⚡ Ione Private Loft #8: Deep-V Corset Sports Bralette & Sheer-Side Leggings",
    "ione_private_9": "⚡ Ione Private Loft #9: Under-Bust Cut Varsity Crop Jersey & Spandex Shorts",
    "ione_private_10": "⚡ Ione Private Loft #10: Plunging Sapphire Hydro-Spa Top & Sheer Sauna Wrap",
    "ione_private_11": "⚡ Ione Private Loft #11: Front-Clasp Ruby Satin Athletic Bustier & Bike Shorts",
    "ione_private_12": "⚡ Ione Private Loft #12: Gossamer White Micro-Tank & Peeking Lace Sports Bra",
    "ione_private_13": "⚡ Ione Private Loft #13: Deep-Keyhole Olive Halter Crop & Studio Micro-Shorts",
    "ione_private_14": "⚡ Ione Private Loft #14: Gold-Ring Linked Plunge Bandeau & Gloss-Black Leggings",
    "ione_private_15": "⚡ Ione Private Loft #15: Off-Shoulder Cropped Sauna Robe & Plunge Bralette Set",
    "ione_private_16": "⚡ Ione Private Loft #16: Strappy Open-Front Espresso Wrap Crop & Flared Pants",
    "ione_private_17": "⚡ Ione Private Loft #17: Plunging Wine Velvet-Trim Studio Cami & Micro-Skort",
    "ione_private_18": "⚡ Ione Private Loft #18: Sheer Mesh Bolero, Emerald Plunge Bra & V-Seam Leggings",
    "ione_private_19": "⚡ Ione Private Loft #19: Bare-Back Cream Halter Micro-Crop & Velvet-Piped Shorts",
    "ione_private_20": "⚡ Ione Private Loft #20: Loosely Knotted Pine Terry Spa Wrap & Plunge Bralette",
    "ione_private_21": "⚡ Ione Private Loft #21: Half-Zipped Emerald Mesh Crop Vest, Plunge Bra & Studio Shorts",
    "ione_private_22": "⚡ Ione Private Loft #22: Buttoned Cropped Varsity Henley Tank & Burgundy Recovery Shorts",
    "ione_private_23": "⚡ Ione Private Loft #23: Front-Zipped Hunter-Green Athletic Bustier & Compression Leggings",
    "ione_private_24": "⚡ Ione Private Loft #24: Off-Shoulder Cream Sauna Crop Pullover & Velvet-Trim Shorts",
    "ione_private_25": "⚡ Ione Private Loft #25: Plunging Wine Keyhole Sports Crop & Side-Zip Pleated Skort",
    "ione_private_26": "⚡ Ione Private Loft #26: Gold-Clasp Olive Hydro-Spa Plunge Halter & Stretch Shorts",
    "ione_private_27": "⚡ Ione Private Loft #27: Open Cropped Cedar Hoodie, Lace-Trim Emerald Plunge Bra & Bike Shorts",
    "ione_private_28": "⚡ Ione Private Loft #28: Tie-Under-Bust Terracotta Studio Crop & Low-Slung Satin Shorts",
    "ione_private_29": "⚡ Ione Private Loft #29: Deep-Scoop Sapphire Corset-Seam Sports Cami & Yoga Shorts",
    "ione_private_30": "⚡ Ione Private Loft #30: Parted Ivory Waffle Sauna Robe & Crimson Strappy Plunge Set",
    "ione_private_31": "⚡ Ione Lingerie & Loft #31: Emerald Mesh-Lace Balconette, Garter Belt & Sheer Black Thigh-Highs",
    "ione_private_32": "⚡ Ione Lingerie & Loft #32: Plunging Black & Hunter-Green Sheer Mesh Front-Zip Teddy",
    "ione_private_33": "⚡ Ione Lingerie & Loft #33: Front-Clasp Crimson Satin Sports-Corset Bra & Garter Stockings",
    "ione_private_34": "⚡ Ione Lingerie & Loft #34: Translucent Emerald Chiffon Babydoll & Strappy Lace Panties",
    "ione_private_35": "⚡ Ione Lingerie & Loft #35: Open White Mesh Micro-Bolero, Wine Lace Plunge Bra & Satin Briefs",
    "ione_private_36": "⚡ Ione Lingerie & Loft #36: Boned Sapphire Satin Athletic Bustier, Garters & Sheer Stockings",
    "ione_private_37": "⚡ Ione Lingerie & Loft #37: Pine-Green Silk Recovery Micro-Slip with Black Lace Plunge",
    "ione_private_38": "⚡ Ione Lingerie & Loft #38: Gold-Ring Dark-Olive Hydro-Spa Plunge Bralette & High-Cut Briefs",
    "ione_private_39": "⚡ Ione Lingerie & Loft #39: Keyhole Crimson Velvet & Sheer Mesh Bodysuit Under Open Spa Robe",
    "ione_private_40": "⚡ Ione Lingerie & Loft #40: Tie-Front Emerald Satin Micro-Bandeau & Sheer Black Lace Boyshorts",
    "ione_private_41": "⚡ Ione Lingerie & Loft #41: Deep-V Hunter-Green Chantilly-Lace Corset Cami & High-Cut Briefs",
    "ione_private_42": "⚡ Ione Lingerie & Loft #42: Under-Bust Micro-Crop Tee, Peeking Emerald Lace Bra & Booty Shorts",
    "ione_private_43": "⚡ Ione Lingerie & Loft #43: Strappy Cage-Front Black & Crimson Balconette Garter Set",
    "ione_private_44": "⚡ Ione Lingerie & Loft #44: Plunging Forest Satin Side-Cutout Halter Teddy",
    "ione_private_45": "⚡ Ione Lingerie & Loft #45: Single-Snap Burgundy Shrug, Sheer Ivory Lace Plunge Bra & Micro-Shorts",
    "ione_private_46": "⚡ Ione Lingerie & Loft #46: Front-Zip Matte-Black Corset Bodysuit, Emerald Lace & Stockings",
    "ione_private_47": "⚡ Ione Lingerie & Loft #47: Low-Cut Wine Satin Micro-Chemise with Black Eyelash-Lace Cups",
    "ione_private_48": "⚡ Ione Lingerie & Loft #48: Knotted Sheer Black Mesh Crop, Crimson Push-Up Bra & Lace Briefs",
    "ione_private_49": "⚡ Ione Lingerie & Loft #49: Backless Sapphire Velvet Clasp Halter Bustier & Black Tap Shorts",
    "ione_private_50": "⚡ Ione Lingerie & Loft #50: Sheer Emerald Floral-Lace Longline Plunge Set & Side-Ring Briefs",
    "ione_private_51": "⚡ Ione Lingerie & Loft #51: Parted Hunter-Green Silk Sauna Kimono & Black Lace Plunge Bustier",
    "ione_private_52": "⚡ Ione Lingerie & Loft #52: Deep-Scoop Terracotta Micro-Tank & Lace-Trimmed Hotpants",
    "ione_private_53": "⚡ Ione Lingerie & Loft #53: Lace-Up Crimson Satin Athletic Torsolette & Sheer Black Stockings",
    "ione_private_54": "⚡ Ione Lingerie & Loft #54: Sheer Black Mesh & Emerald Velvet Diamond-Cutout Bodysuit",
    "ione_private_55": "⚡ Ione Lingerie & Loft #55: Knotted Cropped Varsity Jersey, Burgundy Lace Balconette & Briefs",
    "ione_private_56": "⚡ Ione Lingerie & Loft #56: Strappy Dark-Pine Satin Plunge Bra & Sheer Mesh Garter Micro-Skirt",
    "ione_private_57": "⚡ Ione Lingerie & Loft #57: Half-Unbuttoned Ivory Micro-Henley, Hunter Lace Bra & Satin Shorts",
    "ione_private_58": "⚡ Ione Lingerie & Loft #58: Translucent Wine Chiffon Racerback Lace Babydoll & Cheeky Panties",
    "ione_private_59": "⚡ Ione Lingerie & Loft #59: Front-Clasp Emerald Plunge Bikini Top, Sheer Sarong & High-Cut Briefs",
    "ione_private_60": "⚡ Ione Lingerie & Loft #60: Front-Hooked Black Chantilly-Lace Plunge Corset & Sheer Stockings",
    "ione_private_61": "⚡ Ione Lingerie & Loft #61: Cowl-Neck Crimson Silk Micro-Cami & Sheer Lace Athletic Boyshorts",
    "ione_private_62": "⚡ Ione Lingerie & Loft #62: Sheer Ivory & Emerald Embroidered Tulle Balconette Garter Set",
    "ione_private_63": "⚡ Ione Lingerie & Loft #63: Plunging Sapphire Satin Side-Laced Halter Bodysuit",
    "ione_private_64": "⚡ Ione Lingerie & Loft #64: Parted Sheer Black Chiffon Robe & Hunter-Green Push-Up Lace Set",
    "ione_private_65": "⚡ Ione Lingerie & Loft #65: Silver-Hooked Wine Velvet-Lace Bustier & Ivory Satin Tap Shorts",
    "ione_private_66": "⚡ Ione Lingerie & Loft #66: Deep-Keyhole Emerald Velvet & Sheer Mesh Cutout Micro-Dress",
    "ione_private_67": "⚡ Ione Lingerie & Loft #67: Strappy Crimson Lace Plunge Bralette & Low-Slung Hip-Strap Shorts",
    "ione_private_68": "⚡ Ione Lingerie & Loft #68: Translucent Forest Tulle Babydoll with Boned Black Satin Cups",
    "ione_private_69": "⚡ Ione Lingerie & Loft #69: Front-Laced Charcoal & Emerald Satin Corset Vest & Lace Hotpants",
    "ione_private_70": "⚡ Ione Lingerie & Loft #70: Black & Emerald Lace Longline Plunge Bustier & Garter Stockings",
    "ione_private_71": "⚡ Ione Lingerie & Loft #71: Plunging Ruby Hydro-Silk Triangle Halter & Side-Ring Sauna Briefs",
    "ione_private_72": "⚡ Ione Lingerie & Loft #72: Sheer Black Mesh Crop Top Over Emerald Satin Demi-Bra & Lace Briefs",
    "ione_private_73": "⚡ Ione Lingerie & Loft #73: Front-Zip Ivory Satin-Lace Bustier & Hunter Velvet Micro-Shorts",
    "ione_private_74": "⚡ Ione Lingerie & Loft #74: Deep-Plunge Dark-Olive Silk & Black Chantilly-Lace Teddy",
    "ione_private_75": "⚡ Ione Lingerie & Loft #75: Parted Crimson Satin Robe Over Black Cage-Front Balconette Set",
    "ione_private_76": "⚡ Ione Lingerie & Loft #76: Gold-Clasp White Satin Plunge Bandeau, Mesh Shrug & Emerald Tap Shorts",
    "ione_private_77": "⚡ Ione Lingerie & Loft #77: Boned Wine-Berry Lace Corset Cami & Sheer Black Thigh-Highs",
    "ione_private_78": "⚡ Ione Lingerie & Loft #78: Off-Shoulder Micro-Cropped Pine Hoodie & Black Lace Push-Up Set",
    "ione_private_79": "⚡ Ione Lingerie & Loft #79: High-Cut Black & Sapphire Sheer Mesh Boned-Plunge Bodysuit",
    "ione_private_80": "⚡ Ione Lingerie & Loft #80: Emerald Silk-Satin & Black Eyelash-Lace Boudoir Corset Garter Set",
    "ione_private_81": "⚡ Ione Lingerie & Loft #81: Crimson Floral-Lace Balconette, Sporty Garters & Black Stockings",
    "ione_private_82": "⚡ Ione Lingerie & Loft #82: Plunging Hunter-Green Satin & Black Eyelash-Lace Hook Teddy",
    "ione_private_83": "⚡ Ione Lingerie & Loft #83: Boned Matte-Black Satin Half-Corset & Emerald Lace Stockings",
    "ione_private_84": "⚡ Ione Lingerie & Loft #84: Translucent Sapphire Chiffon & Black Chantilly-Lace Babydoll",
    "ione_private_85": "⚡ Ione Lingerie & Loft #85: Sheer Ivory Organza Peignoir & Wine-Red Strappy Push-Up Set",
    "ione_private_86": "⚡ Ione Lingerie & Loft #86: Lace-Up Emerald Satin Sweetheart Torsolette & Sheer Stockings",
    "ione_private_87": "⚡ Ione Lingerie & Loft #87: Whisper-Thin Ruby Silk Micro-Slip with Black Floral-Lace Plunge",
    "ione_private_88": "⚡ Ione Lingerie & Loft #88: Silver-Clasp Forest Lace Bralette & Black Satin Garter Cincher",
    "ione_private_89": "⚡ Ione Lingerie & Loft #89: Keyhole Black Satin & Emerald Lace Bodysuit Under Sheer Robe",
    "ione_private_90": "⚡ Ione Lingerie & Loft #90: Strappy Cage-Front Crimson Balconette & Mesh-Lace Garter Skirt",
    "ione_private_91": "⚡ Ione Lingerie & Loft #91: Deep-V Dark-Olive Eyelash-Lace Corset Cami & Satin Boyshorts",
    "ione_private_92": "⚡ Ione Lingerie & Loft #92: Backless Emerald Silk & Black Lace Racerback Halter Teddy",
    "ione_private_93": "⚡ Ione Lingerie & Loft #93: Front-Hooked Wine-Berry Lace Longline Bustier & Cutout Panties",
    "ione_private_94": "⚡ Ione Lingerie & Loft #94: Translucent Crimson Tulle Boned-Black Push-Up Babydoll",
    "ione_private_95": "⚡ Ione Lingerie & Loft #95: Ivory & Crimson Embroidered Tulle Balconette Garter Set",
    "ione_private_96": "⚡ Ione Lingerie & Loft #96: Front-Zip Hunter-Green Satin Black-Lace Corset Bodysuit",
    "ione_private_97": "⚡ Ione Lingerie & Loft #97: Low-Cut Sapphire Silk Silver-Ring & Black Lace Micro-Chemise",
    "ione_private_98": "⚡ Ione Lingerie & Loft #98: Parted Black Chiffon Negligee & Emerald Satin Plunge Garter Set",
    "ione_private_99": "⚡ Ione Lingerie & Loft #99: Boned Black Satin Underbust Corset & Ivory Chantilly Plunge Set",
    "ione_private_100": "⚡ Ione Lingerie & Loft #100: Plunging Wine Velvet & Sheer Black-Lace Silver-Clasp Teddy",
    "ione_private_101": "⚡ Ione Lingerie & Loft #101: Strappy Gold-Hardware Forest Satin Plunge Bra & Lace Thigh-Highs",
    "ione_private_102": "⚡ Ione Lingerie & Loft #102: Translucent Pine Chiffon Black-Ribbon Empire Babydoll",
    "ione_private_103": "⚡ Ione Lingerie & Loft #103: Silver-Hooked Ivory Chantilly-Lace Bustier & Black Stockings",
    "ione_private_104": "⚡ Ione Lingerie & Loft #104: High-Slit Matte-Black Silk Slip with Emerald Lace Plunge",
    "ione_private_105": "⚡ Ione Lingerie & Loft #105: Front-Laced Crimson Velvet Corset & Black Lace Tap-Panties",
    "ione_private_106": "⚡ Ione Lingerie & Loft #106: Sheer Hunter-Green Floral-Lace Diamond-Cutout Strappy Teddy",
    "ione_private_107": "⚡ Ione Lingerie & Loft #107: Sheer White Organza Shrug & Ruby Push-Up Balconette Garter Set",
    "ione_private_108": "⚡ Ione Lingerie & Loft #108: Plunging Emerald Satin Side-Laced Halter Lingerie Bodysuit",
    "ione_private_109": "⚡ Ione Lingerie & Loft #109: Translucent Charcoal Tulle Crimson-Lace Plunge Babydoll",
    "ione_private_110": "⚡ Ione Lingerie & Loft #110: Signature Emerald & Gold Chantilly-Lace Longline Garter Set",
    "nessa_private_1": "🦊 Nessa Revealing Private #1: Plunging Cinnamon Wrap Crop & Velvet Micro-Shorts",
    "nessa_private_2": "🦊 Nessa Revealing Private #2: Open Burgundy Cashmere Bolero, Sheer Lace Bralette & Booty Shorts",
    "nessa_private_3": "🦊 Nessa Revealing Private #3: Backless Amber Keyhole Halter & Low-Slung Satin Shorts",
    "nessa_private_4": "🦊 Nessa Revealing Private #4: Deep-V Copper Corset Cami & Slit Lounge Mini-Skirt",
    "nessa_private_5": "🦊 Nessa Revealing Private #5: Under-Bust Waffle Bolero, Strappy Plunge Bra & Micro-Shorts",
    "nessa_private_6": "🦊 Nessa Revealing Private #6: Plunging Sheer-Panel Bodysuit & Off-Shoulder Cashmere Robe",
    "nessa_private_7": "🦊 Nessa Revealing Private #7: Front-Tie Honey Satin Bandeau & High-Cut Velvet Shorts",
    "nessa_private_8": "🦊 Nessa Revealing Private #8: Low-Cut Chestnut Crisscross Halter Micro-Dress",
    "nessa_private_9": "🦊 Nessa Revealing Private #9: Sheer-Mesh Cinnamon Crop, Copper Balconette & V-Dip Leggings",
    "nessa_private_10": "🦊 Nessa Revealing Private #10: Parted Garnet Velvet Peignoir, Plunge Cami & Tap Shorts",
    "nessa_private_11": "🦊 Nessa Revealing Private #11: Pearl-Button Cinnamon Crop Cardigan, Lace Plunge Bra & Velvet Shorts",
    "nessa_private_12": "🦊 Nessa Revealing Private #12: Gold-Clasp Terracotta Satin Wrap Crop & Spiced-Plum Shorts",
    "nessa_private_13": "🦊 Nessa Revealing Private #13: Front-Zipped Amber Velvet Crop Bustier & Copper Satin Tap Shorts",
    "nessa_private_14": "🦊 Nessa Revealing Private #14: Off-Shoulder Burgundy Waffle Crop & Buttoned Denim Lounge Shorts",
    "nessa_private_15": "🦊 Nessa Revealing Private #15: Deep-Keyhole Honey Silk Halter & Side-Zip Suede Mini-Skirt",
    "nessa_private_16": "🦊 Nessa Revealing Private #16: Front-Hooked Rust Satin Plunge Corset & Flare Lounge Leggings",
    "nessa_private_17": "🦊 Nessa Revealing Private #17: Knotted Plaid Crop Shirt, Burgundy Lace Plunge Bra & Shorts",
    "nessa_private_18": "🦊 Nessa Revealing Private #18: Plunging Spiced-Berry Velvet Bodysuit & Cream Cashmere Shrug",
    "nessa_private_19": "🦊 Nessa Revealing Private #19: Tie-Front Copper Chiffon Crop & Garnet Velvet Mini-Skort",
    "nessa_private_20": "🦊 Nessa Revealing Private #20: Single-Clasp Amber Satin Lounge Cami & Lace-Hem Satin Shorts",
    "nessa_private_21": "🦊 Nessa Lingerie & Private #21: Cinnamon Sheer Floral-Lace Balconette, Garter Belt & Stockings",
    "nessa_private_22": "🦊 Nessa Lingerie & Private #22: Plunging Burgundy Ribbon-Laced Stretch-Lace Teddy",
    "nessa_private_23": "🦊 Nessa Lingerie & Private #23: Front-Hooked Copper Satin Half-Corset & Garnet Lace Stockings",
    "nessa_private_24": "🦊 Nessa Lingerie & Private #24: Translucent Honey-Amber Chiffon Plunge Babydoll & String Briefs",
    "nessa_private_25": "🦊 Nessa Lingerie & Private #25: Open Cream Cashmere Crop, Terracotta Strappy Bra & Lace Briefs",
    "nessa_private_26": "🦊 Nessa Lingerie & Private #26: Boned Spiced-Berry Velvet Bustier, Garters & Bronze Stockings",
    "nessa_private_27": "🦊 Nessa Lingerie & Private #27: Chestnut Silk Micro-Slip with Eyelash-Lace Plunge & Side Slit",
    "nessa_private_28": "🦊 Nessa Lingerie & Private #28: Front-Clasp Rust Eyelash-Lace Bralette & Oatmeal Booty Shorts",
    "nessa_private_29": "🦊 Nessa Lingerie & Private #29: Keyhole Garnet Satin-Mesh Bodysuit Under Sheer Copper Robe",
    "nessa_private_30": "🦊 Nessa Lingerie & Private #30: Ribbon-Tied Cinnamon Silk Bandeau & Sheer Burgundy Lace Sarong",
    "nessa_private_31": "🦊 Nessa Lingerie & Private #31: Deep-V Mahogany Floral-Lace Corset Cami & Cheeky Boyshorts",
    "nessa_private_32": "🦊 Nessa Lingerie & Private #32: Under-Bust Cream Pointelle Micro-Crop & Burgundy Plunge Set",
    "nessa_private_33": "🦊 Nessa Lingerie & Private #33: Copper-Ringed Espresso Lace Balconette & Garter Stocking Set",
    "nessa_private_34": "🦊 Nessa Lingerie & Private #34: Plunging Burnt-Sienna Silk Bare-Side Halter Teddy",
    "nessa_private_35": "🦊 Nessa Lingerie & Private #35: Single-Button Burgundy Bolero, Champagne Lace Bra & Micro-Shorts",
    "nessa_private_36": "🦊 Nessa Lingerie & Private #36: Front-Zip Terracotta Satin Cutout Corset Bodysuit & Stockings",
    "nessa_private_37": "🦊 Nessa Lingerie & Private #37: Low-Cut Honey-Gold Satin & French-Lace Micro-Chemise",
    "nessa_private_38": "🦊 Nessa Lingerie & Private #38: Sheer Rust Chiffon Shrug, Cinnamon Push-Up Bra & Lace Briefs",
    "nessa_private_39": "🦊 Nessa Lingerie & Private #39: Backless Spiced-Plum Gold-Clasp Bustier & Lace-Hem Shorts",
    "nessa_private_40": "🦊 Nessa Lingerie & Private #40: Sheer Dark-Cherry Lace Longline Bralette & Cutout Bikini Briefs",
    "nessa_private_41": "🦊 Nessa Lingerie & Private #41: Parted Caramel Silk Peignoir & Espresso Lace Plunge Bustier",
    "nessa_private_42": "🦊 Nessa Lingerie & Private #42: Sweetheart Copper Velvet Micro-Tank & Burgundy Lace Booty Shorts",
    "nessa_private_43": "🦊 Nessa Lingerie & Private #43: Lace-Up Cinnamon Satin Torsolette Corset & Thigh-Highs",
    "nessa_private_44": "🦊 Nessa Lingerie & Private #44: Sheer Amber Mesh & Velvet-Flock Keyhole Plunge Bodysuit",
    "nessa_private_45": "🦊 Nessa Lingerie & Private #45: Knotted Cream Silk Sleep Shirt, Garnet Lace Balconette & Briefs",
    "nessa_private_46": "🦊 Nessa Lingerie & Private #46: Strappy Cage-Front Burgundy Plunge Bra & Lace Garter Skirt",
    "nessa_private_47": "🦊 Nessa Lingerie & Private #47: Half-Unbuttoned Spiced-Chai Micro-Henley & Copper Lace Set",
    "nessa_private_48": "🦊 Nessa Lingerie & Private #48: Translucent Wine-Berry Chiffon Ribbon Babydoll & Lace Panties",
    "nessa_private_49": "🦊 Nessa Lingerie & Private #49: Gold-Ring Terracotta Satin Halter & Side-Tie Velvet Micro-Shorts",
    "nessa_private_50": "🦊 Nessa Lingerie & Private #50: Front-Hooked Espresso Chantilly-Lace Corset & Satin Thigh-Highs",
    "nessa_private_51": "🦊 Nessa Lingerie & Private #51: Cowl-Neck Copper Silk Micro-Cami & Sheer Lace Boyshorts",
    "nessa_private_52": "🦊 Nessa Lingerie & Private #52: Sheer Cinnamon Embroidered Tulle Bralette & Ribbon Briefs",
    "nessa_private_53": "🦊 Nessa Lingerie & Private #53: Side-Zipped Dark-Amber Satin Lace-Plunge Bustier Romper",
    "nessa_private_54": "🦊 Nessa Lingerie & Private #54: Sheer Burgundy Lace Bolero, Champagne Push-Up Bra & Garter Briefs",
    "nessa_private_55": "🦊 Nessa Lingerie & Private #55: Deep-Plunge Rust Velvet & Sheer-Lace Pearl-Button Teddy",
    "nessa_private_56": "🦊 Nessa Lingerie & Private #56: Off-Shoulder Honey Waffle Micro-Crop & Berry Lace Garter Set",
    "nessa_private_57": "🦊 Nessa Lingerie & Private #57: Boned Garnet Underbust Cincher & Sheer Ivory Lace Plunge Set",
    "nessa_private_58": "🦊 Nessa Lingerie & Private #58: High-Slit Caramel Silk Boudoir Slip with Copper Lace Cups",
    "nessa_private_59": "🦊 Nessa Lingerie & Private #59: Crisscross Chestnut Satin O-Ring Bralette & Velvet Hotpants",
    "nessa_private_60": "🦊 Nessa Lingerie & Private #60: Sheer Spiced-Plum Floral-Lace Diamond-Cutout Teddy",
    "nessa_private_61": "🦊 Nessa Lingerie & Private #61: Single-Clasp Terracotta Silk Micro-Wrap & Burgundy Lace Mini",
    "nessa_private_62": "🦊 Nessa Lingerie & Private #62: Champagne & Cinnamon Two-Tone Lace Balconette Garter Set",
    "nessa_private_63": "🦊 Nessa Lingerie & Private #63: Plunging Dark-Copper Satin Side-Laced Halter Bodysuit",
    "nessa_private_64": "🦊 Nessa Lingerie & Private #64: Parted Sheer Garnet Chiffon Robe & Rust Satin Plunge Set",
    "nessa_private_65": "🦊 Nessa Lingerie & Private #65: Pearl-Hooked Amber Floral-Lace Bustier & Cream Satin Tap Shorts",
    "nessa_private_66": "🦊 Nessa Lingerie & Private #66: Deep-Keyhole Mahogany Velvet & Sheer Mesh Micro-Dress",
    "nessa_private_67": "🦊 Nessa Lingerie & Private #67: Strappy Cinnamon Lace Plunge Bralette & Hip-Strap Lounge Shorts",
    "nessa_private_68": "🦊 Nessa Lingerie & Private #68: Translucent Copper-Rose Tulle Boned-Cup Babydoll & Lace Briefs",
    "nessa_private_69": "🦊 Nessa Lingerie & Private #69: Front-Laced Burgundy Velvet Corset Vest & Satin-Lace Boyshorts",
    "nessa_private_70": "🦊 Nessa Lingerie & Private #70: Garnet Chantilly-Lace Longline Bustier & Satin Garter Stockings",
    "nessa_private_71": "🦊 Nessa Lingerie & Private #71: Terracotta Eyelash-Lace Balconette, Copper Garters & Stockings",
    "nessa_private_72": "🦊 Nessa Lingerie & Private #72: Plunging Honey-Amber Satin & Floral-Lace Ribbon Teddy",
    "nessa_private_73": "🦊 Nessa Lingerie & Private #73: Boned Spiced-Cinnamon Satin Half-Corset & Cream Lace Stockings",
    "nessa_private_74": "🦊 Nessa Lingerie & Private #74: Translucent Burgundy Chiffon Copper-Lace Plunge Babydoll",
    "nessa_private_75": "🦊 Nessa Lingerie & Private #75: Sheer Caramel Organza Peignoir & Garnet Push-Up Garter Set",
    "nessa_private_76": "🦊 Nessa Lingerie & Private #76: Ribbon-Laced Dark-Cherry Satin Torsolette & Brown Stockings",
    "nessa_private_77": "🦊 Nessa Lingerie & Private #77: Whisper-Light Copper Silk Micro-Slip with Ivory Lace Plunge",
    "nessa_private_78": "🦊 Nessa Lingerie & Private #78: Pearl-Clasp Champagne-Rust Lace Bralette & Garter Cincher",
    "nessa_private_79": "🦊 Nessa Lingerie & Private #79: Keyhole Espresso Satin-Lace Bodysuit Under Cream Lace Robe",
    "nessa_private_80": "🦊 Nessa Lingerie & Private #80: Strappy Cage-Front Spiced-Plum Balconette & Lace Garter Skirt",
    "nessa_private_81": "🦊 Nessa Lingerie & Private #81: Deep-V Burnt-Sienna Eyelash-Lace Corset Cami & Boyshorts",
    "nessa_private_82": "🦊 Nessa Lingerie & Private #82: Backless Warm-Amber Silk & Floral-Lace Bow Halter Teddy",
    "nessa_private_83": "🦊 Nessa Lingerie & Private #83: Front-Hooked Mahogany Floral-Lace Longline Bustier & Stockings",
    "nessa_private_84": "🦊 Nessa Lingerie & Private #84: Translucent Spiced-Berry Tulle Copper-Cup Push-Up Babydoll",
    "nessa_private_85": "🦊 Nessa Lingerie & Private #85: Cream & Terracotta Embroidered Tulle Balconette Garter Set",
    "nessa_private_86": "🦊 Nessa Lingerie & Private #86: Front-Zip Burgundy Satin Floral-Lace Corset Bodysuit",
    "nessa_private_87": "🦊 Nessa Lingerie & Private #87: Low-Cut Chestnut Silk Brass-Ring & Eyelash-Lace Chemise",
    "nessa_private_88": "🦊 Nessa Lingerie & Private #88: Parted Ivory Chiffon Negligee & Cinnamon Satin Garter Set",
    "nessa_private_89": "🦊 Nessa Lingerie & Private #89: Boned Copper-Rose Underbust Corset & Cream Chantilly Set",
    "nessa_private_90": "🦊 Nessa Lingerie & Private #90: Plunging Garnet Velvet & Black-Lace Brass-Clasp Teddy",
    "nessa_private_91": "🦊 Nessa Lingerie & Private #91: Strappy Rust-Satin Plunge Bra & Lace-Top Thigh-Highs",
    "nessa_private_92": "🦊 Nessa Lingerie & Private #92: Translucent Honey-Gold Chiffon Burgundy-Ribbon Babydoll",
    "nessa_private_93": "🦊 Nessa Lingerie & Private #93: Pearl-Hooked Cream Chantilly-Lace Bustier & Bronze Stockings",
    "nessa_private_94": "🦊 Nessa Lingerie & Private #94: High-Slit Dark-Burgundy Silk Slip with Copper Lace Plunge",
    "nessa_private_95": "🦊 Nessa Lingerie & Private #95: Front-Laced Terracotta Velvet Corset & Cream Lace Tap-Panties",
    "nessa_private_96": "🦊 Nessa Lingerie & Private #96: Sheer Cinnamon Floral-Lace Diamond-Cutout Ribbon Teddy",
    "nessa_private_97": "🦊 Nessa Lingerie & Private #97: Sheer Copper Organza Shrug & Espresso Push-Up Garter Set",
    "nessa_private_98": "🦊 Nessa Lingerie & Private #98: Plunging Spiced-Plum Satin Side-Laced Halter Bodysuit",
    "nessa_private_99": "🦊 Nessa Lingerie & Private #99: Translucent Blush-Amber Tulle Burgundy-Lace Babydoll",
    "nessa_private_100": "🦊 Nessa Lingerie & Private #100: Burgundy & Gold Chantilly-Lace Longline Bustier & Garters",
    "maelys_private_1": "🐈‍⬛ Maëlys Revealing Private #1: Plunging Obsidian Cowl Cami, Micro-Shorts & Sheer Kimono",
    "maelys_private_2": "🐈‍⬛ Maëlys Revealing Private #2: Boned Dark-Plum Plunge Bustier & Low-Rise Slit Silk Trousers",
    "maelys_private_3": "🐈‍⬛ Maëlys Revealing Private #3: Bare-Back Charcoal Keyhole Crop & High-Slit Satin Micro-Skirt",
    "maelys_private_4": "🐈‍⬛ Maëlys Revealing Private #4: Sheer Noir-Lace Bolero, Chained Satin Bandeau & Velvet Shorts",
    "maelys_private_5": "🐈‍⬛ Maëlys Revealing Private #5: Deep-Plunge Midnight Velvet Bodysuit & Sheer Wrap Sarong",
    "maelys_private_6": "🐈‍⬛ Maëlys Revealing Private #6: Off-Shoulder Pewter Satin Side-Lace Micro-Slip Dress",
    "maelys_private_7": "🐈‍⬛ Maëlys Revealing Private #7: Front-Clasp Obsidian Corset Crop & Second-Skin Leggings",
    "maelys_private_8": "🐈‍⬛ Maëlys Revealing Private #8: Sheer Smoke-Organza Tie-Front Crop, Lace Bra & Satin Shorts",
    "maelys_private_9": "🐈‍⬛ Maëlys Revealing Private #9: Strappy Crisscross Amethyst Velvet Crop & Bias Tap Shorts",
    "maelys_private_10": "🐈‍⬛ Maëlys Revealing Private #10: Unfastened Black Silk-Velvet Robe & Ringed Plunge Bustier",
    "maelys_private_11": "🐈‍⬛ Maëlys Revealing Private #11: Knotted Charcoal Silk Shirt, Dark-Plum Lace Bra & Satin Shorts",
    "maelys_private_12": "🐈‍⬛ Maëlys Revealing Private #12: Side-Zipped Obsidian Velvet Corset Crop & Pewter Slit Mini",
    "maelys_private_13": "🐈‍⬛ Maëlys Revealing Private #13: Deep-Plunge Amethyst Silk Halter & Black Velvet Lounge Shorts",
    "maelys_private_14": "🐈‍⬛ Maëlys Revealing Private #14: Front-Hooked Noir Lace Bustier, Smoke-Chiffon Shrug & Shorts",
    "maelys_private_15": "🐈‍⬛ Maëlys Revealing Private #15: Off-Shoulder Slate-Satin Wrap Crop & Side-Zip Onyx Lounge Pants",
    "maelys_private_16": "🐈‍⬛ Maëlys Revealing Private #16: Keyhole-Clasp Midnight-Plum Velvet Bodysuit & Organza Wrap Skirt",
    "maelys_private_17": "🐈‍⬛ Maëlys Revealing Private #17: Half-Zipped Matte-Black Satin Bustier & Amethyst Velvet Tap Shorts",
    "maelys_private_18": "🐈‍⬛ Maëlys Revealing Private #18: Single-Button Noir Bolero, Silver-Chain Plunge Bra & Leggings",
    "maelys_private_19": "🐈‍⬛ Maëlys Revealing Private #19: Backless Pewter Silk Cowl-Neck Short Lounge Slip Dress",
    "maelys_private_20": "🐈‍⬛ Maëlys Revealing Private #20: Lace-Up Dark-Violet Satin Corset Cami & Black Velvet Shorts",
    "maelys_private_21": "🐈‍⬛ Maëlys Lingerie & Private #21: Obsidian Chantilly-Lace Balconette, Silver Garters & Noir Stockings",
    "maelys_private_22": "🐈‍⬛ Maëlys Lingerie & Private #22: Plunging Dark-Amethyst Silver-Ring Stretch-Lace Teddy",
    "maelys_private_23": "🐈‍⬛ Maëlys Lingerie & Private #23: Front-Hooked Matte-Black Satin Half-Corset & Seamed Stockings",
    "maelys_private_24": "🐈‍⬛ Maëlys Lingerie & Private #24: Translucent Smoke Organza & Noir Eyelash-Lace Babydoll",
    "maelys_private_25": "🐈‍⬛ Maëlys Lingerie & Private #25: Sheer Black Chiffon Bolero, Dark-Plum Strappy Bra & Satin Briefs",
    "maelys_private_26": "🐈‍⬛ Maëlys Lingerie & Private #26: Boned Midnight-Violet Velvet Bustier & Charcoal Stockings",
    "maelys_private_27": "🐈‍⬛ Maëlys Lingerie & Private #27: Obsidian Silk-Charmeuse French-Lace Plunge Micro-Slip",
    "maelys_private_28": "🐈‍⬛ Maëlys Lingerie & Private #28: Silver-Clasp Pewter Satin Plunge Bralette & Noir Lace Tap Shorts",
    "maelys_private_29": "🐈‍⬛ Maëlys Lingerie & Private #29: Keyhole Noir Velvet-Lace Bodysuit Under Amethyst Silk Peignoir",
    "maelys_private_30": "🐈‍⬛ Maëlys Lingerie & Private #30: Chain-Linked Black Satin Bandeau & Smoke-Chiffon Micro-Sarong",
    "maelys_private_31": "🐈‍⬛ Maëlys Lingerie & Private #31: Deep-V Dark-Plum Eyelash-Lace Corset Cami & Satin Briefs",
    "maelys_private_32": "🐈‍⬛ Maëlys Lingerie & Private #32: Sheer Charcoal Mesh Micro-Crop & Obsidian Lace Balconette Set",
    "maelys_private_33": "🐈‍⬛ Maëlys Lingerie & Private #33: Silver-Ringed Noir Satin-Lace Plunge Garter & Stocking Set",
    "maelys_private_34": "🐈‍⬛ Maëlys Lingerie & Private #34: Plunging Amethyst Silk Cutout Halter Teddy with Noir Lace",
    "maelys_private_35": "🐈‍⬛ Maëlys Lingerie & Private #35: Single-Clasp Black Velvet Bolero & Smoke-Lilac Lace Plunge Set",
    "maelys_private_36": "🐈‍⬛ Maëlys Lingerie & Private #36: Front-Zip Obsidian Satin Mesh-Panel Corset Bodysuit & Stockings",
    "maelys_private_37": "🐈‍⬛ Maëlys Lingerie & Private #37: Low-Cut Pewter Silk Silver-Chain Strap & Noir Lace Chemise",
    "maelys_private_38": "🐈‍⬛ Maëlys Lingerie & Private #38: Sheer Black Organza Shrug, Dark-Violet Push-Up Bra & Lace Panties",
    "maelys_private_39": "🐈‍⬛ Maëlys Lingerie & Private #39: Backless Charcoal Velvet Silver-Clasp Bustier & Satin Shorts",
    "maelys_private_40": "🐈‍⬛ Maëlys Lingerie & Private #40: Sheer Noir Floral-Lace Longline Bralette & Side-Strap Briefs",
    "maelys_private_41": "🐈‍⬛ Maëlys Lingerie & Private #41: Parted Midnight Silk Kimono & Amethyst Lace Plunge Bustier",
    "maelys_private_42": "🐈‍⬛ Maëlys Lingerie & Private #42: Sweetheart Dark-Plum Velvet Micro-Cami & Noir Lace Booty Shorts",
    "maelys_private_43": "🐈‍⬛ Maëlys Lingerie & Private #43: Ribbon-Laced Obsidian Satin Torsolette & Sheer Black Stockings",
    "maelys_private_44": "🐈‍⬛ Maëlys Lingerie & Private #44: Sheer Charcoal Tulle & Velvet-Flock Oval-Cutout Bodysuit",
    "maelys_private_45": "🐈‍⬛ Maëlys Lingerie & Private #45: Knotted Pewter Silk Shirt, Noir Lace Balconette & Cheeky Briefs",
    "maelys_private_46": "🐈‍⬛ Maëlys Lingerie & Private #46: Strappy Cage-Front Dark-Violet Plunge Bra & Lace Garter Skirt",
    "maelys_private_47": "🐈‍⬛ Maëlys Lingerie & Private #47: Half-Unbuttoned Black Silk Micro-Henley & Amethyst Lace Set",
    "maelys_private_48": "🐈‍⬛ Maëlys Lingerie & Private #48: Translucent Dark-Plum Chiffon Empire Babydoll & Eyelash Panties",
    "maelys_private_49": "🐈‍⬛ Maëlys Lingerie & Private #49: Silver-Ring Obsidian Satin Halter & Side-Tie Velvet Micro-Shorts",
    "maelys_private_50": "🐈‍⬛ Maëlys Lingerie & Private #50: Front-Hooked Noir Chantilly-Lace Corset & Cutout Satin Thigh-Highs",
    "maelys_private_51": "🐈‍⬛ Maëlys Lingerie & Private #51: Cowl-Neck Pewter Silk Micro-Cami & Sheer Black Lace Boyshorts",
    "maelys_private_52": "🐈‍⬛ Maëlys Lingerie & Private #52: Sheer Violet & Black Embroidered Tulle Balconette Garter Set",
    "maelys_private_53": "🐈‍⬛ Maëlys Lingerie & Private #53: Side-Zipped Obsidian Satin French-Lace Bustier Mini-Romper",
    "maelys_private_54": "🐈‍⬛ Maëlys Lingerie & Private #54: Sheer Black Lace Bolero, Amethyst Push-Up Bra & Garter Briefs",
    "maelys_private_55": "🐈‍⬛ Maëlys Lingerie & Private #55: Deep-Plunge Midnight-Plum Velvet & Noir-Lace Crystal Teddy",
    "maelys_private_56": "🐈‍⬛ Maëlys Lingerie & Private #56: Off-Shoulder Charcoal Silk-Cashmere Micro-Crop & Noir Garter Set",
    "maelys_private_57": "🐈‍⬛ Maëlys Lingerie & Private #57: Boned Black Satin Underbust Corset & Smoke-Lilac Lace Plunge Set",
    "maelys_private_58": "🐈‍⬛ Maëlys Lingerie & Private #58: High-Slit Amethyst Silk Boudoir Slip with Noir Lace Plunge",
    "maelys_private_59": "🐈‍⬛ Maëlys Lingerie & Private #59: Crisscross Matte-Black Satin O-Ring Bralette & Plum Hotpants",
    "maelys_private_60": "🐈‍⬛ Maëlys Lingerie & Private #60: Sheer Obsidian Floral-Lace Diamond-Cutout Ribbon Teddy",
    "maelys_private_61": "🐈‍⬛ Maëlys Lingerie & Private #61: Single-Clasp Pewter Silk Micro-Wrap & Noir Lace Mini-Skirt",
    "maelys_private_62": "🐈‍⬛ Maëlys Lingerie & Private #62: Silver & Noir Chantilly-Lace Balconette & Four-Strap Garter Set",
    "maelys_private_63": "🐈‍⬛ Maëlys Lingerie & Private #63: Plunging Dark-Violet Satin Side-Laced Halter Bodysuit",
    "maelys_private_64": "🐈‍⬛ Maëlys Lingerie & Private #64: Parted Sheer Black Organza Robe & Pewter Satin Plunge Set",
    "maelys_private_65": "🐈‍⬛ Maëlys Lingerie & Private #65: Silver-Hooked Amethyst Lace Bustier & Black Satin Tap Shorts",
    "maelys_private_66": "🐈‍⬛ Maëlys Lingerie & Private #66: Deep-Keyhole Obsidian Velvet & Chantilly-Lace Micro-Dress",
    "maelys_private_67": "🐈‍⬛ Maëlys Lingerie & Private #67: Strappy Noir Lace Plunge Bralette & Hip-Strap Silk Shorts",
    "maelys_private_68": "🐈‍⬛ Maëlys Lingerie & Private #68: Translucent Smoke-Plum Tulle Boned-Satin Babydoll & Lace Briefs",
    "maelys_private_69": "🐈‍⬛ Maëlys Lingerie & Private #69: Front-Laced Noir Velvet Corset Vest & Amethyst Lace Boyshorts",
    "maelys_private_70": "🐈‍⬛ Maëlys Lingerie & Private #70: Couture Obsidian Chantilly-Lace Longline Bustier & Seamed Stockings",
    "maelys_private_71": "🐈‍⬛ Maëlys Lingerie & Private #71: Dark-Amethyst Eyelash-Lace Balconette & Noir Stockings",
    "maelys_private_72": "🐈‍⬛ Maëlys Lingerie & Private #72: Plunging Pewter Satin & Noir French-Lace Ribbon Teddy",
    "maelys_private_73": "🐈‍⬛ Maëlys Lingerie & Private #73: Boned Obsidian Satin Half-Corset & Violet Lace Stockings",
    "maelys_private_74": "🐈‍⬛ Maëlys Lingerie & Private #74: Translucent Midnight-Plum Chiffon Noir-Lace Babydoll",
    "maelys_private_75": "🐈‍⬛ Maëlys Lingerie & Private #75: Sheer Charcoal Organza Peignoir & Amethyst Push-Up Set",
    "maelys_private_76": "🐈‍⬛ Maëlys Lingerie & Private #76: Ribbon-Laced Dark-Violet Satin Torsolette & Sheer Stockings",
    "maelys_private_77": "🐈‍⬛ Maëlys Lingerie & Private #77: Whisper-Thin Noir Silk Micro-Slip with Silver-Lace Plunge",
    "maelys_private_78": "🐈‍⬛ Maëlys Lingerie & Private #78: Crystal-Clasp Smoke-Lilac Lace Bralette & Garter Cincher",
    "maelys_private_79": "🐈‍⬛ Maëlys Lingerie & Private #79: Keyhole Obsidian Satin & Amethyst Lace Bodysuit Under Robe",
    "maelys_private_80": "🐈‍⬛ Maëlys Lingerie & Private #80: Strappy Cage-Front Pewter Balconette & Black Lace Garter Skirt",
    "maelys_private_81": "🐈‍⬛ Maëlys Lingerie & Private #81: Deep-V Noir Eyelash-Lace Crystal-Button Corset Cami",
    "maelys_private_82": "🐈‍⬛ Maëlys Lingerie & Private #82: Backless Dark-Amethyst Silk & Black Lace Bow Teddy",
    "maelys_private_83": "🐈‍⬛ Maëlys Lingerie & Private #83: Front-Hooked Charcoal Floral-Lace Longline Bustier & Stockings",
    "maelys_private_84": "🐈‍⬛ Maëlys Lingerie & Private #84: Translucent Noir Tulle Pewter-Cup Push-Up Babydoll",
    "maelys_private_85": "🐈‍⬛ Maëlys Lingerie & Private #85: Silver & Violet Embroidered Tulle Balconette Garter Set",
    "maelys_private_86": "🐈‍⬛ Maëlys Lingerie & Private #86: Front-Zip Dark-Plum Satin Noir-Lace Corset Bodysuit",
    "maelys_private_87": "🐈‍⬛ Maëlys Lingerie & Private #87: Low-Cut Charcoal Silk Silver-Chain & Noir Lace Chemise",
    "maelys_private_88": "🐈‍⬛ Maëlys Lingerie & Private #88: Parted Smoke Chiffon Negligee & Obsidian Plunge Garter Set",
    "maelys_private_89": "🐈‍⬛ Maëlys Lingerie & Private #89: Boned Dark-Violet Underbust Corset & Black Chantilly Set",
    "maelys_private_90": "🐈‍⬛ Maëlys Lingerie & Private #90: Plunging Noir Velvet & Silver-Lace Crystal-Clasp Teddy",
    "maelys_private_91": "🐈‍⬛ Maëlys Lingerie & Private #91: Strappy Silver-Hardware Amethyst Plunge Bra & Thigh-Highs",
    "maelys_private_92": "🐈‍⬛ Maëlys Lingerie & Private #92: Translucent Pewter Chiffon Velvet-Ribbon Empire Babydoll",
    "maelys_private_93": "🐈‍⬛ Maëlys Lingerie & Private #93: Silver-Hooked Noir Chantilly-Lace Bustier & Charcoal Stockings",
    "maelys_private_94": "🐈‍⬛ Maëlys Lingerie & Private #94: High-Slit Obsidian Silk Slip with Violet Lace Plunge",
    "maelys_private_95": "🐈‍⬛ Maëlys Lingerie & Private #95: Front-Laced Amethyst Velvet Corset & Noir Lace Tap-Panties",
    "maelys_private_96": "🐈‍⬛ Maëlys Lingerie & Private #96: Sheer Charcoal Floral-Lace Diamond-Cutout Silver-Ring Teddy",
    "maelys_private_97": "🐈‍⬛ Maëlys Lingerie & Private #97: Sheer Smoke Organza Shrug & Noir Push-Up Garter Set",
    "maelys_private_98": "🐈‍⬛ Maëlys Lingerie & Private #98: Plunging Obsidian Satin Side-Laced Halter Lingerie Bodysuit",
    "maelys_private_99": "🐈‍⬛ Maëlys Lingerie & Private #99: Translucent Dark-Violet Tulle Black-Lace Plunge Babydoll",
    "maelys_private_100": "🐈‍⬛ Maëlys Lingerie & Private #100: Parisian Noir & Silver Chantilly-Lace Longline Garter Set",
    "elowen_private_1": "🍓 Elowen Revealing Private #1: Single-Ribbon Pink Bolero, Plunge Lace Bra & Ruffled Micro-Shorts",
    "elowen_private_2": "🍓 Elowen Revealing Private #2: Low Off-Shoulder Blush Crop Sweater & Gingham Micro-Skort",
    "elowen_private_3": "🍓 Elowen Revealing Private #3: Plunging Pastel-Berry Velvet Babydoll Cami & Satin Tap Shorts",
    "elowen_private_4": "🍓 Elowen Revealing Private #4: Backless Cherry Halter Crop & Ribbon-Side Satin Shorts",
    "elowen_private_5": "🍓 Elowen Revealing Private #5: Deep-Scoop Sky-Blue Eyelet Corset Crop & Sheer Micro-Skirt",
    "elowen_private_6": "🍓 Elowen Revealing Private #6: Front-Knotted Rose Satin Bandeau & Pointelle Booty Shorts",
    "elowen_private_7": "🍓 Elowen Revealing Private #7: Sheer Lilac Chiffon Wrap, Strawberry Plunge Bustier & Velvet Shorts",
    "elowen_private_8": "🍓 Elowen Revealing Private #8: Keyhole Peppermint Rib Halter Bodysuit & Open Cropped Cardigan",
    "elowen_private_9": "🍓 Elowen Revealing Private #9: Low-Cut Peach Satin Lace-Trimmed Corset Mini-Romper",
    "elowen_private_10": "🍓 Elowen Revealing Private #10: Off-Shoulder Blush Silk Studio Robe & Lace Plunge Set",
    "elowen_private_11": "🍓 Elowen Revealing Private #11: Pearl-Button Strawberry Crop Cardigan, Lace Bra & Satin Shorts",
    "elowen_private_12": "🍓 Elowen Revealing Private #12: Side-Zipped Pastel-Rose Velvet Corset Crop & Eyelet Mini-Skort",
    "elowen_private_13": "🍓 Elowen Revealing Private #13: Off-Shoulder Cherry-Blossom Tie Crop & Blush Velvet Shorts",
    "elowen_private_14": "🍓 Elowen Revealing Private #14: Plunging Lilac Ribbon-Laced Cami & White Pointelle Shorts",
    "elowen_private_15": "🍓 Elowen Revealing Private #15: Front-Hooked Peach Lace Bustier, Angora Bolero & Tap Shorts",
    "elowen_private_16": "🍓 Elowen Revealing Private #16: Low-Cut Sky-Blue Pearl-Button Satin Crop & Ruffled Mini-Skirt",
    "elowen_private_17": "🍓 Elowen Revealing Private #17: Backless Berry-Pink Heart-Clasp Halter & Cream Lounge Leggings",
    "elowen_private_18": "🍓 Elowen Revealing Private #18: Half-Buttoned Mint-Rose Ribbed Crop Henley & Gingham Shorts",
    "elowen_private_19": "🍓 Elowen Revealing Private #19: Blush-Chiffon Lace-Plunge Empire Short Studio Slip Dress",
    "elowen_private_20": "🍓 Elowen Revealing Private #20: Bow-Clasp Strawberry Satin Bandeau, Lace Shrug & Velvet Shorts",
    "elowen_private_21": "🍓 Elowen Lingerie & Private #21: Strawberry Eyelet-Lace Balconette, Ruffled Garters & White Stockings",
    "elowen_private_22": "🍓 Elowen Lingerie & Private #22: Plunging Blush-Rose Ribbon-Laced Ruffled Stretch-Lace Teddy",
    "elowen_private_23": "🍓 Elowen Lingerie & Private #23: Front-Hooked Peach Satin Half-Corset & Ribbon-Top Thigh-Highs",
    "elowen_private_24": "🍓 Elowen Lingerie & Private #24: Translucent Pastel-Berry Chiffon Pearl-Plunge Babydoll",
    "elowen_private_25": "🍓 Elowen Lingerie & Private #25: Open Cream Pointelle Micro-Cardigan & Cherry Plunge Lace Set",
    "elowen_private_26": "🍓 Elowen Lingerie & Private #26: Boned Pastel-Lilac Velvet Bustier & Pink Satin Garter Stockings",
    "elowen_private_27": "🍓 Elowen Lingerie & Private #27: Rose-Petal Silk Micro-Slip with White Chantilly-Lace Plunge",
    "elowen_private_28": "🍓 Elowen Lingerie & Private #28: Heart-Clasp Sky-Blue Floral-Lace Bralette & Ruffled Booty Shorts",
    "elowen_private_29": "🍓 Elowen Lingerie & Private #29: Keyhole Strawberry Velvet-Lace Bodysuit Under Blush Organza Robe",
    "elowen_private_30": "🍓 Elowen Lingerie & Private #30: Bow-Tied Pastel-Peach Silk Bandeau & Pink Tulle Micro-Skirt",
    "elowen_private_31": "🍓 Elowen Lingerie & Private #31: Deep-V Cherry-Blossom Lace Corset Cami & Ruffled Boyshorts",
    "elowen_private_32": "🍓 Elowen Lingerie & Private #32: Sheer White Eyelet Micro-Crop & Strawberry Push-Up Satin Set",
    "elowen_private_33": "🍓 Elowen Lingerie & Private #33: Pearl-Ringed Blush Lace Balconette & Ribbon Garter Stocking Set",
    "elowen_private_34": "🍓 Elowen Lingerie & Private #34: Plunging Peppermint & Rose Silk Side-Bow Halter Teddy",
    "elowen_private_35": "🍓 Elowen Lingerie & Private #35: Single-Ribbon Angora Bolero, Berry Lace Plunge Bra & Micro-Shorts",
    "elowen_private_36": "🍓 Elowen Lingerie & Private #36: Front-Zip Pastel-Rose Pointelle Corset Bodysuit & White Stockings",
    "elowen_private_37": "🍓 Elowen Lingerie & Private #37: Low-Cut Peach Silk Bow-Strap & French-Lace Micro-Chemise",
    "elowen_private_38": "🍓 Elowen Lingerie & Private #38: Sheer Lilac Chiffon Shrug, Blush Push-Up Bra & Eyelet Briefs",
    "elowen_private_39": "🍓 Elowen Lingerie & Private #39: Backless Strawberry Velvet Heart-Clasp Bustier & Cream Shorts",
    "elowen_private_40": "🍓 Elowen Lingerie & Private #40: Sheer Pastel-Pink Floral-Lace Longline Bralette & Ribbon Briefs",
    "elowen_private_41": "🍓 Elowen Lingerie & Private #41: Parted Blush Silk Ribbon Peignoir & Berry-Lace Plunge Bustier",
    "elowen_private_42": "🍓 Elowen Lingerie & Private #42: Sweetheart Sky-Blue Velvet Micro-Cami & Gingham-Lace Booty Shorts",
    "elowen_private_43": "🍓 Elowen Lingerie & Private #43: Ribbon-Laced Strawberry Push-Up Torsolette & White Thigh-Highs",
    "elowen_private_44": "🍓 Elowen Lingerie & Private #44: Sheer Blush Tulle Heart-Flock Keyhole Plunge Bodysuit",
    "elowen_private_45": "🍓 Elowen Lingerie & Private #45: Knotted White Voile Crop Shirt, Pastel-Rose Lace Bra & Briefs",
    "elowen_private_46": "🍓 Elowen Lingerie & Private #46: Strappy Bow-Front Cherry Satin Plunge Bra & Lace Garter Skirt",
    "elowen_private_47": "🍓 Elowen Lingerie & Private #47: Half-Unbuttoned Pastel-Mint Micro-Henley & Blush Lace Set",
    "elowen_private_48": "🍓 Elowen Lingerie & Private #48: Translucent Peach-Rose Chiffon Bow Babydoll & Ruffled Panties",
    "elowen_private_49": "🍓 Elowen Lingerie & Private #49: Pearl-Ring Strawberry Satin Halter & Side-Bow Velvet Shorts",
    "elowen_private_50": "🍓 Elowen Lingerie & Private #50: Front-Hooked Blush Chantilly-Lace Corset & White Thigh-Highs",
    "elowen_private_51": "🍓 Elowen Lingerie & Private #51: Cowl-Neck Rose-Pink Silk Micro-Cami & White Eyelet Boyshorts",
    "elowen_private_52": "🍓 Elowen Lingerie & Private #52: Sheer Strawberry-Embroidered White Tulle Balconette Garter Set",
    "elowen_private_53": "🍓 Elowen Lingerie & Private #53: Side-Zipped Pastel-Lilac Satin White-Lace Bustier Romper",
    "elowen_private_54": "🍓 Elowen Lingerie & Private #54: Sheer White Lace Bolero, Cherry Push-Up Bra & Garter Briefs",
    "elowen_private_55": "🍓 Elowen Lingerie & Private #55: Deep-Plunge Berry Velvet & White-Lace Pearl-Button Teddy",
    "elowen_private_56": "🍓 Elowen Lingerie & Private #56: Off-Shoulder Blush Pointelle Micro-Crop & Strawberry Garter Set",
    "elowen_private_57": "🍓 Elowen Lingerie & Private #57: Boned Rose Satin Underbust Cincher & Sheer White Lace Plunge Set",
    "elowen_private_58": "🍓 Elowen Lingerie & Private #58: High-Slit Pastel-Peach Silk Boudoir Slip with Pink Lace Cups",
    "elowen_private_59": "🍓 Elowen Lingerie & Private #59: Crisscross Sky-Blue Satin Pearl-Ring Bralette & Ruffled Hotpants",
    "elowen_private_60": "🍓 Elowen Lingerie & Private #60: Sheer Blush-Rose Floral-Lace Heart-Cutout Bow Teddy",
    "elowen_private_61": "🍓 Elowen Lingerie & Private #61: Single-Bow Cherry Silk Micro-Wrap & White Lace Mini-Skirt",
    "elowen_private_62": "🍓 Elowen Lingerie & Private #62: Cream & Strawberry Eyelet-Lace Balconette Garter Stocking Set",
    "elowen_private_63": "🍓 Elowen Lingerie & Private #63: Plunging Pastel-Rose Satin Ribbon-Laced Halter Bodysuit",
    "elowen_private_64": "🍓 Elowen Lingerie & Private #64: Parted Sheer Blush Chiffon Robe & Lilac Satin Plunge Set",
    "elowen_private_65": "🍓 Elowen Lingerie & Private #65: Pearl-Hooked Peach Floral-Lace Bustier & Strawberry Tap Shorts",
    "elowen_private_66": "🍓 Elowen Lingerie & Private #66: Deep-Keyhole Rose Velvet & White Pointelle-Lace Micro-Dress",
    "elowen_private_67": "🍓 Elowen Lingerie & Private #67: Strappy Blush Lace Plunge Bralette & Ribbon-Hip Gingham Shorts",
    "elowen_private_68": "🍓 Elowen Lingerie & Private #68: Translucent Pastel-Lilac Tulle Push-Up Babydoll & Ruffled Briefs",
    "elowen_private_69": "🍓 Elowen Lingerie & Private #69: Front-Laced Strawberry Velvet Corset Vest & Lace-Trim Boyshorts",
    "elowen_private_70": "🍓 Elowen Lingerie & Private #70: Romantic Blush Chantilly-Lace Push-Up Bustier & Bow Garters",
    "elowen_private_71": "🍓 Elowen Lingerie & Private #71: Strawberry-Pink Chantilly-Lace Balconette & White Bow Garter Set",
    "elowen_private_72": "🍓 Elowen Lingerie & Private #72: Sheer Pastel-Peach Swiss-Dot Tulle Push-Up Babydoll & Lace Panties",
    "elowen_private_73": "🍓 Elowen Lingerie & Private #73: Rosebud White Satin Half-Corset, Blush Tap Shorts & Thigh-Highs",
    "elowen_private_74": "🍓 Elowen Lingerie & Private #74: Deep-Plunge Cherry & White Eyelet-Lace Ribbon-Laced Teddy",
    "elowen_private_75": "🍓 Elowen Lingerie & Private #75: Sheer Cream Organza Shrug, Pastel-Rose Push-Up Bra & Garters",
    "elowen_private_76": "🍓 Elowen Lingerie & Private #76: Pearl-Clasped Blush Velvet Bralette & White Lace Garter Micro-Skirt",
    "elowen_private_77": "🍓 Elowen Lingerie & Private #77: Strawberry Silk-Charmeuse Micro-Slip with Cream Chantilly-Lace Cups",
    "elowen_private_78": "🍓 Elowen Lingerie & Private #78: Front-Hooked Pastel-Lilac Lace Bustier, Bow Panties & Thigh-Highs",
    "elowen_private_79": "🍓 Elowen Lingerie & Private #79: Keyhole Rose-Pink Lace Halter Bodysuit & Sheer White Peignoir",
    "elowen_private_80": "🍓 Elowen Lingerie & Private #80: Cream Duchesse-Satin Push-Up Bra & Strawberry Ribbon Garter Set",
    "elowen_private_81": "🍓 Elowen Lingerie & Private #81: Sheer Blush Floral-Tulle Pearl-Cup Babydoll & Ribbon Panties",
    "elowen_private_82": "🍓 Elowen Lingerie & Private #82: Lace-Up Pastel-Pink Satin Torsolette & Sheer Pointelle Thigh-Highs",
    "elowen_private_83": "🍓 Elowen Lingerie & Private #83: Strappy Strawberry Cage Plunge Bra & Ruffled White Satin Boyshorts",
    "elowen_private_84": "🍓 Elowen Lingerie & Private #84: Translucent Cream Chiffon & Blush Chantilly-Lace Micro-Chemise",
    "elowen_private_85": "🍓 Elowen Lingerie & Private #85: Single-Clasp Pink Velvet Bolero & Sheer White Floral-Lace Set",
    "elowen_private_86": "🍓 Elowen Lingerie & Private #86: Plunging Peach & Cream Chantilly-Lace Heart-Cutout Teddy",
    "elowen_private_87": "🍓 Elowen Lingerie & Private #87: Front-Zip Pastel-Rose Satin Bustier Bodysuit & Sheer Stockings",
    "elowen_private_88": "🍓 Elowen Lingerie & Private #88: Off-Shoulder White Eyelet-Lace Bralette & Strawberry Garter Briefs",
    "elowen_private_89": "🍓 Elowen Lingerie & Private #89: Parted Sheer Blush Tulle Robe & Cherry-Pink Push-Up Satin Set",
    "elowen_private_90": "🍓 Elowen Lingerie & Private #90: Pearl-Ringed Cream Satin Halter, Blush Lace Garters & Stockings",
    "elowen_private_91": "🍓 Elowen Lingerie & Private #91: Boned Strawberry Velvet & White Chantilly-Lace Bustier Set",
    "elowen_private_92": "🍓 Elowen Lingerie & Private #92: Sheer Pastel-Rose Embroidered Tulle Balconette & Bow Garter Set",
    "elowen_private_93": "🍓 Elowen Lingerie & Private #93: Deep-V White Pointelle & Lace Pearl-Button Boudoir Bodysuit",
    "elowen_private_94": "🍓 Elowen Lingerie & Private #94: Tie-Front Sheer Strawberry Chiffon Top & Cream Lace Push-Up Set",
    "elowen_private_95": "🍓 Elowen Lingerie & Private #95: Side-Hooked Blush Satin Eyelash-Lace Corset Cami & Thigh-Highs",
    "elowen_private_96": "🍓 Elowen Lingerie & Private #96: Translucent Rose-Quartz Organza Push-Up Babydoll & Ribbon Briefs",
    "elowen_private_97": "🍓 Elowen Lingerie & Private #97: Cherry-Blossom Lace Halter Bralette & Sheer White Ruffle Sarong",
    "elowen_private_98": "🍓 Elowen Lingerie & Private #98: Front-Laced Cream Satin Cincher & Sheer Pink Floral-Lace Set",
    "elowen_private_99": "🍓 Elowen Lingerie & Private #99: Low-Back Pastel-Strawberry Silk & White Lace Slit Micro-Slip",
    "elowen_private_100": "🍓 Elowen Lingerie & Private #100: Couture Blush & Ivory Chantilly-Lace Push-Up Torsolette & Garters",
    "yselle_private_1": "⚖️ Yselle Revealing Private #1: Deep-Plunge Imperial-Plum Silk Wrap Crop & Velvet Micro-Shorts",
    "yselle_private_2": "⚖️ Yselle Revealing Private #2: Bare-Shoulder Navy Satin Plunge Corset Waistcoat & Slit Trousers",
    "yselle_private_3": "⚖️ Yselle Revealing Private #3: Backless Ivory Silk Keyhole Halter & Burgundy Velvet Micro-Skirt",
    "yselle_private_4": "⚖️ Yselle Revealing Private #4: Knotted Sheer-Silk Shirt, Plum Lace Balconette & Satin Tap Shorts",
    "yselle_private_5": "⚖️ Yselle Revealing Private #5: Boned Amethyst Velvet Bustier Crop & High-Cut Lounge Shorts",
    "yselle_private_6": "⚖️ Yselle Revealing Private #6: Plunging Oxblood Satin Side-Slit Halter Lounge Slip",
    "yselle_private_7": "⚖️ Yselle Revealing Private #7: Sheer Charcoal Mesh Bolero, Navy Plunge Bandeau & Micro-Shorts",
    "yselle_private_8": "⚖️ Yselle Revealing Private #8: Front-Laced Dark-Plum Corset Cami & Black Silk Leggings",
    "yselle_private_9": "⚖️ Yselle Revealing Private #9: Off-Shoulder Ivory Draped Satin Crop & Wine-Velvet Mini-Skort",
    "yselle_private_10": "⚖️ Yselle Revealing Private #10: Parted Midnight-Plum Velvet Robe & Lace-Satin Plunge Bustier",
    "yselle_private_11": "⚖️ Yselle Revealing Private #11: Gold-Button Cropped Navy Satin Plunge Waistcoat & Velvet Shorts",
    "yselle_private_12": "⚖️ Yselle Revealing Private #12: Knotted Ivory Silk Shirt, Imperial-Plum Lace Bra & Tailored Shorts",
    "yselle_private_13": "⚖️ Yselle Revealing Private #13: Side-Zipped Oxblood Velvet Bustier & Charcoal Satin Tap Shorts",
    "yselle_private_14": "⚖️ Yselle Revealing Private #14: Brass-Clasp Amethyst Wrap Crop & Side-Slit Velvet Mini-Skirt",
    "yselle_private_15": "⚖️ Yselle Revealing Private #15: Front-Hooked Navy Chantilly-Lace Corset Cami & Silk Leggings",
    "yselle_private_16": "⚖️ Yselle Revealing Private #16: Backless Ivory Satin Keyhole Halter & Buttoned Velvet Shorts",
    "yselle_private_17": "⚖️ Yselle Revealing Private #17: Single-Clasp Pinstripe Bolero, Wine Balconette & Mini-Skort",
    "yselle_private_18": "⚖️ Yselle Revealing Private #18: Half-Zipped Midnight Satin Corset Crop & Plum Velvet Shorts",
    "yselle_private_19": "⚖️ Yselle Revealing Private #19: Off-Shoulder Burgundy Lace-Plunge Short Silk Slip Dress",
    "yselle_private_20": "⚖️ Yselle Revealing Private #20: Ribbon-Laced Imperial-Violet Velvet Bustier & Ivory Silk Robe",
    "yselle_private_21": "⚖️ Yselle Lingerie & Private #21: Imperial-Plum Jacquard Balconette, Garters & Charcoal Silk Stockings",
    "yselle_private_22": "⚖️ Yselle Lingerie & Private #22: Plunging Oxford-Navy & Black Chantilly-Lace Ribbon Teddy",
    "yselle_private_23": "⚖️ Yselle Lingerie & Private #23: Front-Hooked Ivory Duchesse-Satin Half-Corset & Seamed Stockings",
    "yselle_private_24": "⚖️ Yselle Lingerie & Private #24: Translucent Dark-Amethyst Silk-Organza Plunge Babydoll",
    "yselle_private_25": "⚖️ Yselle Lingerie & Private #25: Open Pinstripe Silk Bolero, Oxblood Strappy Bra & Lace Briefs",
    "yselle_private_26": "⚖️ Yselle Lingerie & Private #26: Boned Burgundy Velvet Gold-Hook Bustier & Black Silk Stockings",
    "yselle_private_27": "⚖️ Yselle Lingerie & Private #27: Ivory Silk-Charmeuse Micro-Slip with Plum Chantilly-Lace Plunge",
    "yselle_private_28": "⚖️ Yselle Lingerie & Private #28: Brass-Clasp Midnight-Navy Satin Bralette & Black Lace Tap Shorts",
    "yselle_private_29": "⚖️ Yselle Lingerie & Private #29: Keyhole Oxblood Velvet-Lace Bodysuit Under Sheer Ivory Robe",
    "yselle_private_30": "⚖️ Yselle Lingerie & Private #30: Gold-Linked Amethyst Satin Bandeau & Sheer Plum Micro-Sarong",
    "yselle_private_31": "⚖️ Yselle Lingerie & Private #31: Deep-V Imperial-Violet Chantilly-Lace Corset Cami & Satin Briefs",
    "yselle_private_32": "⚖️ Yselle Lingerie & Private #32: Sheer Ivory Voile Micro-Crop & Navy Lace Balconette Set",
    "yselle_private_33": "⚖️ Yselle Lingerie & Private #33: Gold-Ringed Oxblood Satin-Lace Plunge Garter & Stocking Set",
    "yselle_private_34": "⚖️ Yselle Lingerie & Private #34: Plunging Midnight-Navy Silk Cutout Halter Teddy with Ivory Lace",
    "yselle_private_35": "⚖️ Yselle Lingerie & Private #35: Single-Button Burgundy Bolero, Sheer Ivory Lace Bra & Micro-Shorts",
    "yselle_private_36": "⚖️ Yselle Lingerie & Private #36: Front-Zip Imperial-Plum Satin Mesh-Panel Corset Bodysuit",
    "yselle_private_37": "⚖️ Yselle Lingerie & Private #37: Low-Cut Oxblood Silk Gold-Chain & Black Lace Micro-Chemise",
    "yselle_private_38": "⚖️ Yselle Lingerie & Private #38: Sheer Ivory Organza Shrug, Midnight Push-Up Bra & Lace Briefs",
    "yselle_private_39": "⚖️ Yselle Lingerie & Private #39: Backless Dark-Amethyst Brass-Clasp Bustier & Ivory Satin Shorts",
    "yselle_private_40": "⚖️ Yselle Lingerie & Private #40: Sheer Navy & Black Floral-Lace Longline Bralette & Satin Briefs",
    "yselle_private_41": "⚖️ Yselle Lingerie & Private #41: Parted Oxblood Silk Peignoir & Ivory Chantilly-Lace Bustier",
    "yselle_private_42": "⚖️ Yselle Lingerie & Private #42: Sweetheart Plum Velvet Micro-Waistcoat & Black Lace Booty Shorts",
    "yselle_private_43": "⚖️ Yselle Lingerie & Private #43: Lace-Up Navy Duchesse-Satin Torsolette & Charcoal Stockings",
    "yselle_private_44": "⚖️ Yselle Lingerie & Private #44: Sheer Black Tulle & Burgundy Velvet Diamond-Cutout Bodysuit",
    "yselle_private_45": "⚖️ Yselle Lingerie & Private #45: Knotted Ivory Silk Dress Shirt, Wine Lace Balconette & Briefs",
    "yselle_private_46": "⚖️ Yselle Lingerie & Private #46: Strappy Cage-Front Amethyst Plunge Bra & Lace Garter Skirt",
    "yselle_private_47": "⚖️ Yselle Lingerie & Private #47: Half-Unbuttoned Navy Silk Micro-Henley & Ivory Lace Set",
    "yselle_private_48": "⚖️ Yselle Lingerie & Private #48: Translucent Wine-Plum Chiffon Ribbon Babydoll & Lace Panties",
    "yselle_private_49": "⚖️ Yselle Lingerie & Private #49: Gold-Ring Oxblood Satin Halter & Side-Tie Navy Velvet Shorts",
    "yselle_private_50": "⚖️ Yselle Lingerie & Private #50: Front-Hooked Black & Plum Chantilly-Lace Corset & Stockings",
    "yselle_private_51": "⚖️ Yselle Lingerie & Private #51: Cowl-Neck Ivory Silk Micro-Cami & Sheer Burgundy Lace Boyshorts",
    "yselle_private_52": "⚖️ Yselle Lingerie & Private #52: Sheer Amethyst-Embroidered Black Tulle Balconette Garter Set",
    "yselle_private_53": "⚖️ Yselle Lingerie & Private #53: Side-Zipped Oxford-Navy Satin Ivory-Lace Bustier Romper",
    "yselle_private_54": "⚖️ Yselle Lingerie & Private #54: Sheer Black Lace Bolero, Imperial-Plum Push-Up Bra & Garters",
    "yselle_private_55": "⚖️ Yselle Lingerie & Private #55: Deep-Plunge Burgundy Velvet & Ivory-Lace Gold-Button Teddy",
    "yselle_private_56": "⚖️ Yselle Lingerie & Private #56: Off-Shoulder Charcoal Merino-Silk Micro-Crop & Oxblood Garter Set",
    "yselle_private_57": "⚖️ Yselle Lingerie & Private #57: Boned Navy Satin Underbust Waistcoat-Corset & Ivory Lace Set",
    "yselle_private_58": "⚖️ Yselle Lingerie & Private #58: High-Slit Imperial-Violet Silk Boudoir Slip with Black Lace Cups",
    "yselle_private_59": "⚖️ Yselle Lingerie & Private #59: Crisscross Ivory Duchesse-Satin Gold-Ring Bralette & Hotpants",
    "yselle_private_60": "⚖️ Yselle Lingerie & Private #60: Sheer Black & Amethyst Floral-Lace Keyhole-Cutout Teddy",
    "yselle_private_61": "⚖️ Yselle Lingerie & Private #61: Single-Clasp Oxblood Silk Micro-Wrap & Black Lace Mini-Skirt",
    "yselle_private_62": "⚖️ Yselle Lingerie & Private #62: Ivory & Navy Chantilly-Lace Balconette & Four-Strap Garter Set",
    "yselle_private_63": "⚖️ Yselle Lingerie & Private #63: Plunging Amethyst Satin Side-Laced Halter Bodysuit",
    "yselle_private_64": "⚖️ Yselle Lingerie & Private #64: Parted Sheer Burgundy Chiffon Robe & Ivory Satin Plunge Set",
    "yselle_private_65": "⚖️ Yselle Lingerie & Private #65: Gold-Hooked Oxford-Navy Lace Bustier & Plum Satin Tap Shorts",
    "yselle_private_66": "⚖️ Yselle Lingerie & Private #66: Deep-Keyhole Oxblood Velvet & Black Chantilly-Lace Micro-Dress",
    "yselle_private_67": "⚖️ Yselle Lingerie & Private #67: Strappy Imperial-Plum Lace Bralette & Hip-Strap Tailored Shorts",
    "yselle_private_68": "⚖️ Yselle Lingerie & Private #68: Translucent Midnight-Navy Tulle Boned-Ivory Babydoll & Briefs",
    "yselle_private_69": "⚖️ Yselle Lingerie & Private #69: Front-Laced Burgundy Velvet Corset Waistcoat & Ivory Boyshorts",
    "yselle_private_70": "⚖️ Yselle Lingerie & Private #70: Regal Imperial-Plum Chantilly-Lace Longline Bustier & Garters",
    "yselle_private_71": "⚖️ Yselle Lingerie & Private #71: Oxblood Duchesse-Satin Brass-Clasp Balconette & Garter Set",
    "yselle_private_72": "⚖️ Yselle Lingerie & Private #72: Translucent Amethyst Chiffon & Boned Black Lace Plunge Babydoll",
    "yselle_private_73": "⚖️ Yselle Lingerie & Private #73: Front-Hooked Oxford-Navy Velvet Half-Corset & Seamed Stockings",
    "yselle_private_74": "⚖️ Yselle Lingerie & Private #74: Deep-Plunge Imperial-Violet & Black French-Lace Ribbon Teddy",
    "yselle_private_75": "⚖️ Yselle Lingerie & Private #75: Sheer Charcoal Organza Shrug, Burgundy Push-Up Bra & Garters",
    "yselle_private_76": "⚖️ Yselle Lingerie & Private #76: Brass-Ringed Midnight-Navy Bralette & Black Lace Garter Skirt",
    "yselle_private_77": "⚖️ Yselle Lingerie & Private #77: Ivory Duchesse-Satin Micro-Slip with Oxblood Chantilly-Lace Cups",
    "yselle_private_78": "⚖️ Yselle Lingerie & Private #78: Front-Clasped Dark-Amethyst Floral-Lace Bustier & Sheer Stockings",
    "yselle_private_79": "⚖️ Yselle Lingerie & Private #79: Keyhole Burgundy Lace Halter Bodysuit & Ivory Voile Peignoir",
    "yselle_private_80": "⚖️ Yselle Lingerie & Private #80: Black & Plum Jacquard Push-Up Bra, Gold Garters & Seamed Stockings",
    "yselle_private_81": "⚖️ Yselle Lingerie & Private #81: Sheer Midnight-Violet Tulle Gold-Button Babydoll & Lace Briefs",
    "yselle_private_82": "⚖️ Yselle Lingerie & Private #82: Lace-Up Oxblood Duchesse-Satin Torsolette & Charcoal Stockings",
    "yselle_private_83": "⚖️ Yselle Lingerie & Private #83: Strappy Cage-Front Oxford-Navy Plunge Bra & Ivory Satin Tap Shorts",
    "yselle_private_84": "⚖️ Yselle Lingerie & Private #84: Translucent Wine-Plum Georgette & Black French-Lace Micro-Chemise",
    "yselle_private_85": "⚖️ Yselle Lingerie & Private #85: Single-Hook Black Velvet Bolero & Imperial-Plum Floral-Lace Set",
    "yselle_private_86": "⚖️ Yselle Lingerie & Private #86: Plunging Ivory & Black Chantilly-Lace Diamond-Cutout Teddy",
    "yselle_private_87": "⚖️ Yselle Lingerie & Private #87: Front-Zip Dark-Navy Satin Mesh-Panel Bustier Bodysuit & Stockings",
    "yselle_private_88": "⚖️ Yselle Lingerie & Private #88: Off-Shoulder Ivory Eyelash-Lace Bralette & Burgundy Garter Briefs",
    "yselle_private_89": "⚖️ Yselle Lingerie & Private #89: Parted Sheer Black Tulle Robe & Amethyst Satin Push-Up Set",
    "yselle_private_90": "⚖️ Yselle Lingerie & Private #90: Gold-Linked Imperial-Plum Halter, Black Lace Garters & Thigh-Highs",
    "yselle_private_91": "⚖️ Yselle Lingerie & Private #91: Boned Oxblood Velvet & Ivory Chantilly-Lace Bustier Set",
    "yselle_private_92": "⚖️ Yselle Lingerie & Private #92: Sheer Plum-Embroidered Black Tulle Balconette & Brass Garter Set",
    "yselle_private_93": "⚖️ Yselle Lingerie & Private #93: Deep-V Midnight-Navy Silk & Lace Gold-Hook Boudoir Bodysuit",
    "yselle_private_94": "⚖️ Yselle Lingerie & Private #94: Tie-Front Burgundy Organza Wrap & Ivory Chantilly-Lace Plunge Set",
    "yselle_private_95": "⚖️ Yselle Lingerie & Private #95: Side-Hooked Amethyst Satin Eyelash-Lace Corset Cami & Stockings",
    "yselle_private_96": "⚖️ Yselle Lingerie & Private #96: Translucent Charcoal Chiffon Boned-Plum Babydoll & Strappy Panties",
    "yselle_private_97": "⚖️ Yselle Lingerie & Private #97: Crisscross Oxblood Lace Halter & Sheer Black Chiffon Micro-Sarong",
    "yselle_private_98": "⚖️ Yselle Lingerie & Private #98: Front-Laced Black Duchesse-Satin Cincher & Sheer Violet Lace Set",
    "yselle_private_99": "⚖️ Yselle Lingerie & Private #99: Low-Back Ivory Silk & Imperial-Plum Chantilly-Lace Micro-Slip",
    "yselle_private_100": "⚖️ Yselle Lingerie & Private #100: Couture Imperial-Violet & Black Chantilly-Lace Boned Torsolette",
    "leonie_private_1": "📋 Léonie Revealing Private #1: Knotted Emerald Satin Blouse, Sheer Lace Plunge Bra & Micro-Shorts",
    "leonie_private_2": "📋 Léonie Revealing Private #2: Deep-V Forest-Green Off-Shoulder Wrap Crop & High-Cut Shorts",
    "leonie_private_3": "📋 Léonie Revealing Private #3: Boned Black Satin Plunge Bustier & Tight Pine-Velvet Micro-Skirt",
    "leonie_private_4": "📋 Léonie Revealing Private #4: Backless Emerald Ring-Clasp Halter Crop & Satin Lounge Pants",
    "leonie_private_5": "📋 Léonie Revealing Private #5: Open Sheer-Mesh Bolero, Forest Plunge Bralette & Tap Shorts",
    "leonie_private_6": "📋 Léonie Revealing Private #6: Plunging Pine-Silk Gold-Chain High-Slit Lounge Slip",
    "leonie_private_7": "📋 Léonie Revealing Private #7: Half-Zipped Cropped Satin Bustier & Emerald Velvet Booty Shorts",
    "leonie_private_8": "📋 Léonie Revealing Private #8: Strappy Crisscross Emerald-Ivory Crop Cami & Slit Mini-Skort",
    "leonie_private_9": "📋 Léonie Revealing Private #9: Off-Shoulder Olive Keyhole Bodysuit & Sheer Chiffon Wrap Skirt",
    "leonie_private_10": "📋 Léonie Revealing Private #10: Parted Emerald Satin Executive Robe & Black Lace Plunge Bustier",
    "leonie_private_11": "📋 Léonie Revealing Private #11: Gold-Button Cropped Forest Satin Plunge Waistcoat & Velvet Shorts",
    "leonie_private_12": "📋 Léonie Revealing Private #12: Side-Zipped Bottle-Green Velvet Corset Crop & Ivory Mini-Skort",
    "leonie_private_13": "📋 Léonie Revealing Private #13: Knotted Ivory Silk Blouse, Emerald Lace Plunge Bra & Shorts",
    "leonie_private_14": "📋 Léonie Revealing Private #14: Front-Hooked Emerald Lace Bustier, Blazer-Shrug & Tap Shorts",
    "leonie_private_15": "📋 Léonie Revealing Private #15: Gold-Buckle Malachite Silk Wrap Crop & Matte-Black Leggings",
    "leonie_private_16": "📋 Léonie Revealing Private #16: Half-Zipped Dark-Pine Satin Bustier & Buttoned Olive Shorts",
    "leonie_private_17": "📋 Léonie Revealing Private #17: Backless Emerald Collar-Halter Crop & Side-Zip Pencil Mini-Skirt",
    "leonie_private_18": "📋 Léonie Revealing Private #18: Off-Shoulder Sage-Forest Ribbed Wrap Crop & Velvet Shorts",
    "leonie_private_19": "📋 Léonie Revealing Private #19: Hunter-Green Silk & Black Chantilly-Lace Short Slip Dress",
    "leonie_private_20": "📋 Léonie Revealing Private #20: Lace-Up Dark-Emerald Satin Corset Cami & Black Satin Shorts",
    "leonie_private_21": "📋 Léonie Lingerie & Private #21: Forest-Emerald Chantilly-Lace Balconette, Garters & Thigh-Highs",
    "leonie_private_22": "📋 Léonie Lingerie & Private #22: Plunging Malachite & Black Ribbon-Laced Stretch-Lace Teddy",
    "leonie_private_23": "📋 Léonie Lingerie & Private #23: Front-Hooked Black Satin Executive Half-Corset & Emerald Stockings",
    "leonie_private_24": "📋 Léonie Lingerie & Private #24: Translucent Hunter-Green Chiffon & Black Eyelash-Lace Babydoll",
    "leonie_private_25": "📋 Léonie Lingerie & Private #25: Open Cropped Blazer-Bolero, Emerald Strappy Bra & Satin Briefs",
    "leonie_private_26": "📋 Léonie Lingerie & Private #26: Boned Bottle-Green Velvet Gold-Hook Bustier & Charcoal Stockings",
    "leonie_private_27": "📋 Léonie Lingerie & Private #27: Malachite Silk-Charmeuse Micro-Slip with Black Lace Plunge",
    "leonie_private_28": "📋 Léonie Lingerie & Private #28: Gold-Buckle Dark-Pine Satin Bralette & Black Lace Tap Shorts",
    "leonie_private_29": "📋 Léonie Lingerie & Private #29: Keyhole Emerald Velvet-Lace Bodysuit Under Ivory Silk Robe",
    "leonie_private_30": "📋 Léonie Lingerie & Private #30: Gold-Chained Black Satin Bandeau & Forest Chiffon Micro-Sarong",
    "leonie_private_31": "📋 Léonie Lingerie & Private #31: Deep-V Hunter-Green Eyelash-Lace Corset Cami & Satin Briefs",
    "leonie_private_32": "📋 Léonie Lingerie & Private #32: Sheer Ivory Silk Micro-Crop & Emerald Lace Balconette Set",
    "leonie_private_33": "📋 Léonie Lingerie & Private #33: Gold-Hardware Black & Emerald Plunge Garter & Stocking Set",
    "leonie_private_34": "📋 Léonie Lingerie & Private #34: Plunging Dark-Pine Silk Cutout Halter Teddy with Black Lace",
    "leonie_private_35": "📋 Léonie Lingerie & Private #35: Single-Clasp Black Velvet Bolero & Sheer Emerald Lace Plunge Set",
    "leonie_private_36": "📋 Léonie Lingerie & Private #36: Front-Zip Malachite Satin Mesh-Panel Corset Bodysuit & Stockings",
    "leonie_private_37": "📋 Léonie Lingerie & Private #37: Low-Cut Black Silk Gold-Ring Emerald Strap Micro-Chemise",
    "leonie_private_38": "📋 Léonie Lingerie & Private #38: Sheer Sage Organza Shrug, Hunter Push-Up Bra & Black Lace Briefs",
    "leonie_private_39": "📋 Léonie Lingerie & Private #39: Backless Dark-Emerald Collar-Halter Bustier & Black Satin Shorts",
    "leonie_private_40": "📋 Léonie Lingerie & Private #40: Sheer Forest & Black Floral-Lace Longline Bralette & Ring Briefs",
    "leonie_private_41": "📋 Léonie Lingerie & Private #41: Parted Emerald Silk Peignoir & Black Chantilly-Lace Bustier",
    "leonie_private_42": "📋 Léonie Lingerie & Private #42: Sweetheart Bottle-Green Velvet Micro-Vest & Black Lace Booty Shorts",
    "leonie_private_43": "📋 Léonie Lingerie & Private #43: Lace-Up Black Satin Emerald-Cup Torsolette & Sheer Stockings",
    "leonie_private_44": "📋 Léonie Lingerie & Private #44: Sheer Black Mesh & Malachite Velvet Diamond-Cutout Bodysuit",
    "leonie_private_45": "📋 Léonie Lingerie & Private #45: Knotted Ivory Silk Blouse, Hunter-Green Lace Balconette & Briefs",
    "leonie_private_46": "📋 Léonie Lingerie & Private #46: Strappy Cage-Front Emerald Plunge Bra & Lace Garter Skirt",
    "leonie_private_47": "📋 Léonie Lingerie & Private #47: Half-Unbuttoned Sage Silk Micro-Henley & Black Lace Set",
    "leonie_private_48": "📋 Léonie Lingerie & Private #48: Translucent Dark-Pine Chiffon Ribbon Babydoll & Lace Panties",
    "leonie_private_49": "📋 Léonie Lingerie & Private #49: Gold-Ring Malachite Satin Halter & Side-Tie Black Velvet Shorts",
    "leonie_private_50": "📋 Léonie Lingerie & Private #50: Front-Hooked Black & Emerald Chantilly-Lace Corset & Thigh-Highs",
    "leonie_private_51": "📋 Léonie Lingerie & Private #51: Cowl-Neck Ivory Silk Micro-Cami & Sheer Emerald Lace Boyshorts",
    "leonie_private_52": "📋 Léonie Lingerie & Private #52: Sheer Emerald-Embroidered Black Tulle Balconette Garter Set",
    "leonie_private_53": "📋 Léonie Lingerie & Private #53: Side-Zipped Hunter-Green Satin Black-Lace Bustier Romper",
    "leonie_private_54": "📋 Léonie Lingerie & Private #54: Sheer Black Lace Bolero, Malachite Push-Up Bra & Garter Briefs",
    "leonie_private_55": "📋 Léonie Lingerie & Private #55: Deep-Plunge Bottle-Green Velvet & Black-Lace Gold-Button Teddy",
    "leonie_private_56": "📋 Léonie Lingerie & Private #56: Off-Shoulder Slate Silk-Cashmere Micro-Crop & Emerald Garter Set",
    "leonie_private_57": "📋 Léonie Lingerie & Private #57: Boned Black Satin Underbust Cincher & Sheer Emerald Lace Set",
    "leonie_private_58": "📋 Léonie Lingerie & Private #58: High-Slit Malachite Silk Boudoir Slip with Black Lace Plunge",
    "leonie_private_59": "📋 Léonie Lingerie & Private #59: Crisscross Ivory Satin Gold-Ring Bralette & Hunter Velvet Hotpants",
    "leonie_private_60": "📋 Léonie Lingerie & Private #60: Sheer Black & Forest Floral-Lace Keyhole-Cutout Teddy",
    "leonie_private_61": "📋 Léonie Lingerie & Private #61: Single-Buckle Emerald Silk Micro-Wrap & Black Lace Mini-Skirt",
    "leonie_private_62": "📋 Léonie Lingerie & Private #62: Ivory & Emerald Chantilly-Lace Balconette & Four-Strap Garter Set",
    "leonie_private_63": "📋 Léonie Lingerie & Private #63: Plunging Dark-Pine Satin Side-Laced Halter Bodysuit",
    "leonie_private_64": "📋 Léonie Lingerie & Private #64: Parted Sheer Black Chiffon Robe & Emerald Satin Plunge Set",
    "leonie_private_65": "📋 Léonie Lingerie & Private #65: Gold-Hooked Hunter-Green Lace Bustier & Black Satin Tap Shorts",
    "leonie_private_66": "📋 Léonie Lingerie & Private #66: Deep-Keyhole Malachite Velvet & Black Chantilly-Lace Micro-Dress",
    "leonie_private_67": "📋 Léonie Lingerie & Private #67: Strappy Emerald Lace Bralette & Hip-Strap Tailored Shorts",
    "leonie_private_68": "📋 Léonie Lingerie & Private #68: Translucent Bottle-Green Tulle Boned-Black Babydoll & Briefs",
    "leonie_private_69": "📋 Léonie Lingerie & Private #69: Front-Laced Black Velvet Corset Waistcoat & Emerald Boyshorts",
    "leonie_private_70": "📋 Léonie Lingerie & Private #70: Sleek Emerald & Black Chantilly-Lace Longline Bustier & Garters",
    "leonie_private_71": "📋 Léonie Lingerie & Private #71: Malachite Duchesse-Satin Gold-Clasp Balconette & Garter Set",
    "leonie_private_72": "📋 Léonie Lingerie & Private #72: Translucent Forest Chiffon & Boned Black French-Lace Babydoll",
    "leonie_private_73": "📋 Léonie Lingerie & Private #73: Front-Hooked Bottle-Green Velvet Half-Corset & Seamed Stockings",
    "leonie_private_74": "📋 Léonie Lingerie & Private #74: Deep-Plunge Hunter-Green & Black Stretch-Lace Ribbon Teddy",
    "leonie_private_75": "📋 Léonie Lingerie & Private #75: Sheer Black Organza Shrug, Emerald Push-Up Bra & Gold Garters",
    "leonie_private_76": "📋 Léonie Lingerie & Private #76: Gold-Ringed Dark-Pine Satin Bralette & Black Lace Garter Skirt",
    "leonie_private_77": "📋 Léonie Lingerie & Private #77: Ivory Silk-Charmeuse Micro-Slip with Forest Chantilly-Lace Cups",
    "leonie_private_78": "📋 Léonie Lingerie & Private #78: Front-Clasped Malachite Floral-Lace Bustier & Sheer Thigh-Highs",
    "leonie_private_79": "📋 Léonie Lingerie & Private #79: Keyhole Hunter-Green Lace Halter Bodysuit & Sheer Black Peignoir",
    "leonie_private_80": "📋 Léonie Lingerie & Private #80: Black & Emerald Jacquard Push-Up Bra & Gold-Buckle Garter Set",
    "leonie_private_81": "📋 Léonie Lingerie & Private #81: Sheer Dark-Emerald Tulle Gold-Button Babydoll & Cheeky Briefs",
    "leonie_private_82": "📋 Léonie Lingerie & Private #82: Lace-Up Forest Duchesse-Satin Torsolette & Sheer Black Stockings",
    "leonie_private_83": "📋 Léonie Lingerie & Private #83: Strappy Cage-Front Black & Malachite Bra & Ivory Satin Tap Shorts",
    "leonie_private_84": "📋 Léonie Lingerie & Private #84: Translucent Sage-Emerald Georgette & Black French-Lace Chemise",
    "leonie_private_85": "📋 Léonie Lingerie & Private #85: Single-Clasp Emerald Velvet Bolero & Sheer Black Floral-Lace Set",
    "leonie_private_86": "📋 Léonie Lingerie & Private #86: Plunging Ivory & Emerald Chantilly-Lace Diamond-Cutout Teddy",
    "leonie_private_87": "📋 Léonie Lingerie & Private #87: Front-Zip Hunter-Green Satin Mesh-Panel Bustier Bodysuit",
    "leonie_private_88": "📋 Léonie Lingerie & Private #88: Off-Shoulder Black Eyelash-Lace Bralette & Malachite Garter Briefs",
    "leonie_private_89": "📋 Léonie Lingerie & Private #89: Parted Sheer Emerald Tulle Robe & Black Satin Push-Up Set",
    "leonie_private_90": "📋 Léonie Lingerie & Private #90: Gold-Linked Bottle-Green Halter, Black Lace Garters & Thigh-Highs",
    "leonie_private_91": "📋 Léonie Lingerie & Private #91: Boned Dark-Pine Velvet & Black Chantilly-Lace Bustier Set",
    "leonie_private_92": "📋 Léonie Lingerie & Private #92: Sheer Malachite-Embroidered Black Tulle Balconette & Garter Set",
    "leonie_private_93": "📋 Léonie Lingerie & Private #93: Deep-V Forest-Green Silk & Lace Gold-Hook Boudoir Bodysuit",
    "leonie_private_94": "📋 Léonie Lingerie & Private #94: Tie-Front Black Organza Wrap & Emerald Chantilly-Lace Plunge Set",
    "leonie_private_95": "📋 Léonie Lingerie & Private #95: Side-Hooked Malachite Satin Eyelash-Lace Corset Cami & Thigh-Highs",
    "leonie_private_96": "📋 Léonie Lingerie & Private #96: Translucent Slate-Black Chiffon Boned-Emerald Babydoll & Panties",
    "leonie_private_97": "📋 Léonie Lingerie & Private #97: Crisscross Hunter-Green Lace Halter & Sheer Black Chiffon Sarong",
    "leonie_private_98": "📋 Léonie Lingerie & Private #98: Front-Laced Black Duchesse-Satin Cincher & Sheer Emerald Lace Set",
    "leonie_private_99": "📋 Léonie Lingerie & Private #99: Low-Back Ivory Silk & Bottle-Green Chantilly-Lace Micro-Slip",
    "leonie_private_100": "📋 Léonie Lingerie & Private #100: Couture Emerald & Black Chantilly-Lace Boned Torsolette",
}

UNDERWEAR_LABELS: Dict[str, str] = {
    "daily_signature": "🎀 Everyday Signature Bra & Briefs Set",
    "cozy_cotton": "☁️ Soft Ribbed Lounge Bralette & Boyshorts",
    "romantic_lace": "🌹 Delicate Floral-Lace Plunge & Cheeky Set",
    "winter_thermal": "❄️ Cozy Pointelle / Merino Winter Underlayer Set",
    "formal_sculpt": "✨ Structured Gala Longline / Bustier Set",
    "wager_seductive": "🕯️ Secret-Hideaway Couture Strappy Lace Set",
    "ione_sauna_set": "⚡ Private Recovery-Loft Strappy Mesh Plunge Set",
}


def _detect_garment_fasteners(outfit: str) -> Dict[str, Any]:
    """Extracts exact 1-for-1 fasteners, waistbands, and midriff exposure from all 901 outfits (daytime, formal, and lingerie)."""
    low = outfit.lower()
    has_full_torso_piece = any(
        k in low
        for k in (
            "gown", "dress", "ballgown", "chemise", "babydoll", "teddy", "bodysuit",
            "torsolette", "jumpsuit", "romper", "pinafore", "sheath", "micro-slip", "boudoir slip", "lounge slip",
        )
    )
    is_cropped_top = (not has_full_torso_piece) and any(
        k in low
        for k in (
            "crop top", "cropped ", "crop sweater", "cropped-wrap", "baby tee", "racerback crop",
            "micro-crop", "crop tank", "crop vest", "crop cami", "crop jersey", "micro-top", "micro-henley",
            "micro-waistcoat", "micro-vest", "micro-wrap", "knotted high", "knotted right under", "knotted under",
        )
    )
    is_two_piece_lingerie = (not has_full_torso_piece) and any(
        k in low
        for k in (
            "balconette", "demi-bra", "push-up bra", "plunge bra", "underwire bra",
            "bralette", "bandeau", "half-corset", "underbust", "longline bustier", "plunge bustier", "push-up bustier", "sweetheart bustier",
        )
    )

    if "pearl" in low and ("hook" in low or "clasp" in low):
        top_fastener = "delicate pearl front hooks and structured underwire cups"
    elif "pearl" in low and "button" in low:
        top_fastener = "delicate pearl buttons and cropped hem" if is_cropped_top else "delicate pearl front buttons"
    elif "toggle" in low:
        top_fastener = "horn duffle-coat toggles and inner knit buttons"
    elif "front-zip" in low or "quarter-zip" in low or "half-zip" in low or "parka" in low or "puffer" in low or "track jacket" in low:
        top_fastener = "cropped front zipper slider and under-bust hem" if is_cropped_top else "single front zipper slider"
    elif "front-hook" in low or "gold-hook" in low or "pearl-hook" in low or "front hooks" in low or "hook-and-eye" in low:
        top_fastener = "front hook-and-eye clasps and structured cups"
    elif "lace-up" in low or "front-laced" in low or "ribbon-laced" in low or "ribbon lacing" in low:
        top_fastener = "front satin ribbon corset lacing and structured bodice seams"
    elif "single-clasp" in low or "brass-clasp" in low or "gold-clasp" in low or "front-clasped" in low or "front brass clasp" in low or "front gold clasp" in low:
        top_fastener = "single front metal clasp and bust seams"
    elif "blazer" in low or "coatigan" in low:
        top_fastener = "tailored blazer buttons and chest lapels"
    elif "tweed jacket" in low or "bouclé" in low:
        top_fastener = "hook-and-eye tweed jacket front clasps"
    elif "trench" in low:
        top_fastener = "double-breasted trench belt and buttons"
    elif "double-breasted" in low or "waistcoat" in low or ("vest" in low and "buttoned" in low):
        top_fastener = "structured waistcoat buttons"
    elif "tie-front" in low:
        top_fastener = "knotted tie-front ribbons and under-bust hem"
    elif "cardigan" in low:
        top_fastener = "cropped cardigan buttons and rib-knit hem" if is_cropped_top else "front cardigan buttons"
    elif "henley" in low:
        top_fastener = "buttoned henley placket and cropped hem" if is_cropped_top else "buttoned henley chest placket"
    elif "balconette" in low or "demi-bra" in low or "push-up bra" in low or "plunge bra" in low or "underwire bra" in low:
        top_fastener = "structured underwire bra cups and center front gore"
    elif "bralette" in low or "bandeau" in low:
        top_fastener = "fitted bralette cups and snug underband"
    elif "torsolette" in low or "half-corset" in low or "waist-cincher" in low:
        top_fastener = "boned corset front seams and hook clasps"
    elif "bustier" in low:
        top_fastener = "boned sweetheart bustier cups and front hooks"
    elif "teddy" in low or "bodysuit" in low:
        top_fastener = (
            "knotted shirt front and plunging bodysuit cups"
            if ("shirt" in low or "blouse" in low)
            else "plunging bodysuit bust seams and fitted torso panels"
        )
    elif "babydoll" in low or "chemise" in low:
        top_fastener = "plunging under-bust empire seam and structured cups"
    elif "micro-slip" in low or "boudoir slip" in low or "lounge slip" in low or "slip dress" in low:
        top_fastener = "plunging bias-cut bust cups and delicate shoulder straps"
    elif "peignoir" in low or "satin robe" in low or "kimono" in low or ("robe" in low and "belted" in low):
        top_fastener = "open parted robe lapels and inner plunge cups"
    elif "plunge halter" in low or "halter" in low:
        top_fastener = "low-cut halter neck strap and side bust seams"
    elif "keyhole" in low or "bodycon" in low:
        top_fastener = "deep keyhole neckline clasp and clinging bodycon chest seams"
    elif "wrap" in low or "sash" in low or "belted" in low or "cinched" in low:
        top_fastener = "cropped wrap-front tie and under-bust hem" if is_cropped_top else "cinched waist sash and bodice wrap"
    elif "overall" in low or "jumpsuit" in low or "romper" in low:
        top_fastener = "fitted bodice seams and waist closure"
    elif "milkmaid" in low or "pinafore" in low or "sundress" in low or "shirtdress" in low:
        top_fastener = "fitted bodice seams and front buttons"
    elif "corset" in low or "gown" in low or "bodice" in low or "sheath" in low:
        top_fastener = "tailored bodice side-zipper and bust seams"
    elif "button-down" in low or "oxford shirt" in low or "poplin shirt" in low or "blouse" in low:
        top_fastener = "tailored blouse front buttons"
    elif is_cropped_top:
        top_fastener = "cropped under-bust hem and chest seams"
    else:
        top_fastener = "ribbed knit hem and chest seams"

    if "garter micro-skirt" in low or "micro-garter-skirt" in low:
        bottom_fastener = "snug lace garter-skirt waistband and garter straps"
    elif "garter belt" in low or "garter straps" in low or "four-strap garter" in low:
        bottom_fastener = "fitted garter-belt waist band and matching panty elastic"
    elif "micro-sarong" in low or "sarong" in low:
        bottom_fastener = "side-tied sheer wrap sarong waist ribbon and panty elastic"
    elif "leggings" in low or "yoga pants" in low:
        bottom_fastener = "high-waist stretch leggings waistband and outer hip seam"
    elif "joggers" in low or "sweatpants" in low:
        bottom_fastener = "high-rise jogger drawstring waistband and hip seam"
    elif "skort" in low:
        bottom_fastener = "fitted skort side-zipper and waistband"
    elif ("pleated" in low and "skirt" in low) or "tartan" in low or ("plaid" in low and "skirt" in low):
        bottom_fastener = "pleated skirt side-hook and zipper"
    elif "skirt" in low:
        bottom_fastener = "fitted skirt waistband and side seam"
    elif "jeans" in low or "denim" in low:
        bottom_fastener = "denim jeans top fly button and waistband"
    elif "culottes" in low or "chinos" in low or "trousers" in low or "slacks" in low or "cigarette pants" in low or "ankle pants" in low or "breeches" in low:
        bottom_fastener = "tailored trouser clasp and fly button"
    elif "boyshorts" in low or "tap shorts" in low or "tap-short" in low or "booty shorts" in low or "hotpants" in low or "micro-shorts" in low or "bike shorts" in low or "shorts" in low:
        bottom_fastener = "snug low-rise short waistband and outer hip seam"
    elif has_full_torso_piece:
        if "slip" in low or "bodycon" in low:
            bottom_fastener = "bias-cut waist-to-hip side seam"
        elif "teddy" in low or "bodysuit" in low or "torsolette" in low:
            bottom_fastener = "high-cut bodysuit hip seams"
        elif "babydoll" in low or "chemise" in low:
            bottom_fastener = "sheer empire skirt drape and matching panty elastic"
        else:
            bottom_fastener = "fitted waist-to-hip dress seam"
    elif "panties" in low or "briefs" in low or "knickers" in low or "thong" in low:
        bottom_fastener = "delicate elastic panty side-straps and waistband"
    else:
        bottom_fastener = "tailored high-rise waistband"

    return {
        "top_fastener": top_fastener,
        "bottom_fastener": bottom_fastener,
        "is_cropped_top": is_cropped_top or is_two_piece_lingerie,
        "is_two_piece_lingerie": is_two_piece_lingerie,
    }


CHARACTER_POSTURES: Dict[str, List[Dict[str, Any]]] = {
    "delphine": [
        {
            "id": "counter_perch",
            "angle_deg": 90,
            "label": "90° Side-Profile High Espresso Stool Perch",
            "stress_zone": "waist",
            "prose": (
                "perches at an exact 90-degree perpendicular side profile across the frame on an open backless high stool "
                "with her chest and stomach facing cleanly sideways across the camera, hands resting on the seat rim beside her hips "
                "and her face turned gently toward the viewer so her full front-to-side silhouette and waistband stay completely unobstructed"
            ),
        },
        {
            "id": "forward_lean",
            "angle_deg": 45,
            "label": "45° Front-Three-Quarter Couture Stance",
            "stress_zone": "bust",
            "prose": (
                "stands free in open café floor space angled at a 45-degree front-facing three-quarter view toward the camera "
                "with her chest and stomach facing forward-sideways toward the lens, both arms relaxed slightly clear of her sides with open visible hands and "
                "her gaze directed toward the viewer with her bodice, stomach, and hem completely clear"
            ),
        },
        {
            "id": "booth_lounge",
            "angle_deg": 45,
            "label": "45° Front-Three-Quarter Velvet Bench Sit",
            "stress_zone": "hips",
            "prose": (
                "sits angled forward at a 45-degree front-three-quarter view toward the camera on the front edge of a sunlit velvet bench "
                "with her front torso and side belly contour facing toward the lens, resting both hands beside her thighs on the cushion"
            ),
        },
        {
            "id": "standing_poise",
            "angle_deg": 90,
            "label": "90° Side-Profile Paris Runway Pause",
            "stress_zone": "zipper",
            "prose": (
                "stands tall at an exact 90-degree perpendicular side profile across the open aisle with her chest and belly facing "
                "cleanly sideways across the frame, one knee softly ahead of the other and her designer strap hooked low by her hip "
                "while turning her face slightly toward the viewer"
            ),
        },
        {
            "id": "side_cross",
            "angle_deg": 60,
            "label": "60° Front-Three-Quarter Bistro Chair Pose",
            "stress_zone": "hips",
            "prose": (
                "sits angled forward at a 60-degree front-three-quarter angle toward the camera on an open bistro chair with her ankles "
                "crossed neatly to the side and her hands resting on the seat edge beside her thighs, showing her front bodice and side waist clearly"
            ),
        },
        {
            "id": "outdoor_winter",
            "angle_deg": 75,
            "label": "75° Front-Side Frosty Promenade Stance",
            "stress_zone": "midriff",
            "prose": (
                "pauses mid-stroll at a 75-degree front-side angle toward the camera on the open snowy walkway, holding her takeaway cup "
                "low at her side with her cashmere scarf draped loosely around her neck so her front coat placket and side midsection stay in plain view"
            ),
        },
    ],
    "nessa": [
        {
            "id": "booth_lounge",
            "angle_deg": 60,
            "label": "60° Front-Three-Quarter Corner Bench Sit",
            "stress_zone": "waist",
            "prose": (
                "sits angled forward at a 60-degree front-three-quarter view toward the camera on an open wooden bench, "
                "resting one hand on the cushion beside her hip and smiling knowingly toward the viewer with her front and side midsection clear"
            ),
        },
        {
            "id": "side_cross",
            "angle_deg": 90,
            "label": "90° Side-Profile Tucked-Boot Bench Pose",
            "stress_zone": "hips",
            "prose": (
                "sits at an exact 90-degree perpendicular side profile across the cushioned bench with her chest and tummy facing "
                "cleanly sideways across the frame, one boot tucked neatly under her knee and her mug set beside her hip"
            ),
        },
        {
            "id": "forward_lean",
            "angle_deg": 45,
            "label": "45° Front-Three-Quarter Teasing Stance",
            "stress_zone": "bust",
            "prose": (
                "stands free in open café space angled forward at a 45-degree front-three-quarter view toward the camera with her "
                "psychology reader held low at her side and one eyebrow raised playfully toward the viewer"
            ),
        },
        {
            "id": "counter_perch",
            "angle_deg": 90,
            "label": "90° Side-Profile Swivel Stool Perch",
            "stress_zone": "waist",
            "prose": (
                "sits at an exact 90-degree perpendicular side profile across an open backless counter stool with her chest and stomach "
                "facing sideways across the frame, one hand resting on the seat rim behind her hip and her face turned slightly toward the camera"
            ),
        },
        {
            "id": "standing_poise",
            "angle_deg": 60,
            "label": "60° Front-Three-Quarter Walk-Pause Stance",
            "stress_zone": "zipper",
            "prose": (
                "stands upright in the open café walkway angled forward at a 60-degree front-three-quarter view toward the camera, "
                "both arms hanging naturally slightly clear of her sides with open visible hands and her front torso and side belly silhouette completely clear"
            ),
        },
        {
            "id": "outdoor_winter",
            "angle_deg": 90,
            "label": "90° Side-Profile Frosty Quad Stroll Pause",
            "stress_zone": "midriff",
            "prose": (
                "stands at an exact 90-degree perpendicular side profile on the open snowy quad with her chest and belly facing cleanly "
                "across the frame, warm cup held low at her side and her face turned gently toward the viewer"
            ),
        },
    ],
    "ione": [
        {
            "id": "forward_lean",
            "angle_deg": 60,
            "label": "60° Front-Three-Quarter Post-Workout Stance",
            "stress_zone": "bust",
            "prose": (
                "stands free in open floor space angled forward at a 60-degree front-three-quarter view toward the camera with her "
                "shoulders rolled back and both arms relaxed slightly out from her sides with both hands and all fingers clearly visible in open air, smiling brightly toward the viewer"
            ),
        },
        {
            "id": "standing_poise",
            "angle_deg": 90,
            "label": "90° Side-Profile Overhead Athlete Stretch",
            "stress_zone": "midriff",
            "prose": (
                "stands at an exact 90-degree perpendicular side profile across the open aisle lacing her fingers high overhead in an "
                "athlete's stretch, keeping her chest and midsection facing cleanly across the frame so her side belly and waistband stay in clear view"
            ),
        },
        {
            "id": "counter_perch",
            "angle_deg": 90,
            "label": "90° Side-Profile Open Stool Perch",
            "stress_zone": "hips",
            "prose": (
                "sits at an exact 90-degree perpendicular side profile across an open backless counter stool with both hands bracing "
                "the seat rim beside her hips and her face turned gently toward the camera, showcasing her unobstructed side torso profile"
            ),
        },
        {
            "id": "booth_lounge",
            "angle_deg": 45,
            "label": "45° Front-Three-Quarter Refuel Bench Sit",
            "stress_zone": "waist",
            "prose": (
                "sits angled forward at a 45-degree front-three-quarter view toward the camera on an open cushioned bench, "
                "draping one arm along the seat backrest while her front chest, belly, and waistband face toward the viewer"
            ),
        },
        {
            "id": "side_cross",
            "angle_deg": 45,
            "label": "45° Front-Three-Quarter Confident Open-Arm Stance",
            "stress_zone": "zipper",
            "prose": (
                "stands free in open space angled forward at a 45-degree front-three-quarter view toward the camera with her elbows "
                "angled lightly outward and both open hands poised cleanly just clear of her outer hips in open air, grinning confidently toward the viewer"
            ),
        },
        {
            "id": "outdoor_winter",
            "angle_deg": 75,
            "label": "75° Front-Side Rink-Side Athlete Stance",
            "stress_zone": "zipper",
            "prose": (
                "stands at a 75-degree front-side angle toward the camera beside the open snowy walkway, hands relaxed at her sides "
                "with her front torso and side belly silhouette clearly visible as she grins toward the viewer"
            ),
        },
    ],
    "maelys": [
        {
            "id": "side_cross",
            "angle_deg": 90,
            "label": "90° Side-Profile Feline Chair Leg-Cross",
            "stress_zone": "hips",
            "prose": (
                "sits at an exact 90-degree perpendicular side profile across an open minimalist café chair with her chest and tummy "
                "facing cleanly sideways across the frame, one leg crossed smoothly over the other and her gaze turned coolly toward the viewer"
            ),
        },
        {
            "id": "standing_poise",
            "angle_deg": 60,
            "label": "60° Front-Three-Quarter Gallery-Observer Stance",
            "stress_zone": "zipper",
            "prose": (
                "stands free in open floor space angled forward at a 60-degree front-three-quarter view toward the camera with both arms "
                "relaxed at her sides, facing forward-sideways toward the viewer with her front placket and side waist in plain sight"
            ),
        },
        {
            "id": "booth_lounge",
            "angle_deg": 45,
            "label": "45° Front-Three-Quarter Velvet Armchair Perch",
            "stress_zone": "waist",
            "prose": (
                "sits angled forward at a 45-degree front-three-quarter view toward the camera on the front half of a low velvet armchair "
                "with her handbag set beside her hip on the cushion, keeping her front bodice and side midsection completely unobstructed"
            ),
        },
        {
            "id": "forward_lean",
            "angle_deg": 90,
            "label": "90° Side-Profile Composed Standing Pause",
            "stress_zone": "bust",
            "prose": (
                "stands tall at an exact 90-degree perpendicular side profile across the sunlit aisle with her chest and stomach facing "
                "cleanly sideways across the frame, arms hanging gracefully slightly clear of her sides with fully visible hands and her face turned slightly toward the viewer"
            ),
        },
        {
            "id": "counter_perch",
            "angle_deg": 45,
            "label": "45° Front-Three-Quarter Bar-Stool Silhouette",
            "stress_zone": "hips",
            "prose": (
                "perches angled forward at a 45-degree front-three-quarter angle toward the camera on an open backless end stool, "
                "brushing her raven bob behind her ear with one hand while her other hand rests on the stool edge beside her hip"
            ),
        },
        {
            "id": "outdoor_winter",
            "angle_deg": 75,
            "label": "75° Front-Side Belted Coat Promenade",
            "stress_zone": "midriff",
            "prose": (
                "stands at a 75-degree front-side angle toward the camera beneath the lantern-lit snowfall with both arms relaxed "
                "slightly clear of her sides and both hands completely visible in open air, keeping her front closure and side belly profile clearly visible to the viewer"
            ),
        },
    ],
    "elowen": [
        {
            "id": "counter_perch",
            "angle_deg": 90,
            "label": "90° Side-Profile Swinging-Legs Stool Perch",
            "stress_zone": "waist",
            "prose": (
                "sits at an exact 90-degree perpendicular side profile across an open tall stool swinging her legs cheerfully, "
                "chest and tummy facing cleanly sideways across the frame while she grips the stool rim beside her hips and smiles toward the camera"
            ),
        },
        {
            "id": "forward_lean",
            "angle_deg": 60,
            "label": "60° Front-Three-Quarter Tiptoe Stance",
            "stress_zone": "midriff",
            "prose": (
                "rises eagerly onto her tiptoes in open café floor space angled forward at a 60-degree front-three-quarter view toward "
                "the camera with both arms angled lightly outward from her sides and open hands visible in plain air as her sky-blue eyes beam directly at the viewer"
            ),
        },
        {
            "id": "booth_lounge",
            "angle_deg": 45,
            "label": "45° Front-Three-Quarter Open Bench Sit",
            "stress_zone": "hips",
            "prose": (
                "sits angled forward at a 45-degree front-three-quarter view toward the camera on an open warm bench with both hands resting on the bench cushion beside her thighs "
                "and her sketchbook set beside her hip, keeping her front bodice, soft tummy, and waistband completely clear"
            ),
        },
        {
            "id": "standing_poise",
            "angle_deg": 75,
            "label": "75° Front-Side Open-Arms Studio Pose",
            "stress_zone": "bust",
            "prose": (
                "stands free in open space at a 75-degree front-side angle toward the camera with both arms relaxed slightly away from her sides "
                "and all fingers clearly visible in open air, chest and stomach angled forward-sideways toward the lens as she smiles warmly at the viewer"
            ),
        },
        {
            "id": "side_cross",
            "angle_deg": 60,
            "label": "60° Front-Three-Quarter Knees-Together Sit",
            "stress_zone": "hips",
            "prose": (
                "sits angled forward at a 60-degree front-three-quarter view toward the camera on an open bistro chair with her knees "
                "pressed neatly together and her palms resting on her outer thighs, smiling toward the viewer"
            ),
        },
        {
            "id": "outdoor_winter",
            "angle_deg": 45,
            "label": "45° Front-Three-Quarter Snowy Cheerful Wave",
            "stress_zone": "zipper",
            "prose": (
                "stands at a 45-degree front-three-quarter angle toward the camera on the open snowy path with rosy pink cheeks, "
                "one arm relaxed low clear of her hip while waving cheerfully with her other open hand raised beside her shoulder clear of her torso"
            ),
        },
    ],
    "yselle": [
        {
            "id": "booth_lounge",
            "angle_deg": 90,
            "label": "90° Side-Profile Ruler-Straight Bench Posture",
            "stress_zone": "waist",
            "prose": (
                "sits at an exact 90-degree perpendicular side profile across an open wooden bench with ruler-straight posture, "
                "her chest and stomach facing cleanly sideways across the frame and her hands folded beside her hip on the seat"
            ),
        },
        {
            "id": "standing_poise",
            "angle_deg": 60,
            "label": "60° Front-Three-Quarter Parliamentary Stance",
            "stress_zone": "bust",
            "prose": (
                "stands free in open floor space angled forward at a 60-degree front-three-quarter view toward the camera with immaculate "
                "upright posture, both arms hanging straight and slightly clear of her sides with fully visible hands and her violet eyes looking directly toward the viewer"
            ),
        },
        {
            "id": "side_cross",
            "angle_deg": 45,
            "label": "45° Front-Three-Quarter Ankle-Cross Sit",
            "stress_zone": "hips",
            "prose": (
                "sits angled forward at a 45-degree front-three-quarter view toward the camera on an open wooden chair with one ankle "
                "crossed neatly behind the other and her book set beside her hip, keeping her front waistcoat and side waist unobstructed"
            ),
        },
        {
            "id": "forward_lean",
            "angle_deg": 90,
            "label": "90° Side-Profile Analytical Standing Pause",
            "stress_zone": "bust",
            "prose": (
                "stands tall at an exact 90-degree perpendicular side profile across the open aisle with her chest and stomach facing "
                "cleanly sideways across the frame, one hand resting at her side and one fingertip near her chin as she looks toward the viewer"
            ),
        },
        {
            "id": "counter_perch",
            "angle_deg": 75,
            "label": "75° Front-Side Upright Stool Perch",
            "stress_zone": "zipper",
            "prose": (
                "sits arrow-straight at a 75-degree front-side angle toward the camera on an open backless stool, holding her teacup "
                "out to the side away from her torso so her front buttons and side belly silhouette remain completely visible"
            ),
        },
        {
            "id": "outdoor_winter",
            "angle_deg": 90,
            "label": "90° Side-Profile Greatcoat Stride",
            "stress_zone": "midriff",
            "prose": (
                "pauses mid-stride at an exact 90-degree perpendicular side profile along the open snowy walkway with her chest and "
                "midsection facing cleanly across the frame, briefcase held low at her side and her face turned gently toward the camera"
            ),
        },
    ],
    "leonie": [
        {
            "id": "standing_poise",
            "angle_deg": 60,
            "label": "60° Front-Three-Quarter Executive Stance",
            "stress_zone": "bust",
            "prose": (
                "stands briskly in open floor space angled forward at a 60-degree front-three-quarter view toward the camera with her "
                "tablet held low by her outer hip and her gaze directed toward the viewer, keeping her front bodice and side waist clear"
            ),
        },
        {
            "id": "counter_perch",
            "angle_deg": 90,
            "label": "90° Side-Profile Rapid-Fire Stool Perch",
            "stress_zone": "waist",
            "prose": (
                "perches decisively at an exact 90-degree perpendicular side profile across an open backless stool with her chest and "
                "stomach facing cleanly sideways across the frame and both hands braced on the stool edge beside her hips"
            ),
        },
        {
            "id": "forward_lean",
            "angle_deg": 75,
            "label": "75° Front-Side Brisk Briefing Stance",
            "stress_zone": "bust",
            "prose": (
                "stands upright at a 75-degree front-side angle toward the camera in the open walkway with one arm relaxed slightly clear of her side "
                "and her other hand gesturing cleanly out to the side in open air, keeping both hands fully visible and her front closure and side waist unobstructed"
            ),
        },
        {
            "id": "side_cross",
            "angle_deg": 45,
            "label": "45° Front-Three-Quarter Executive Chair Sit",
            "stress_zone": "hips",
            "prose": (
                "sits briskly upright angled forward at a 45-degree front-three-quarter view toward the camera on an open structured chair "
                "with her legs crossed at the knee and her clipboard set beside her hip on the seat"
            ),
        },
        {
            "id": "booth_lounge",
            "angle_deg": 90,
            "label": "90° Side-Profile Unwinding Bench Exhale",
            "stress_zone": "waist",
            "prose": (
                "sits at an exact 90-degree perpendicular side profile across an open wooden bench with her chest and midsection facing "
                "cleanly sideways across the frame, resting her hands on the bench cushion beside her hips as she looks toward the viewer"
            ),
        },
        {
            "id": "outdoor_winter",
            "angle_deg": 60,
            "label": "60° Front-Three-Quarter Campus Power-Stride",
            "stress_zone": "zipper",
            "prose": (
                "pauses mid-stride at a 60-degree front-three-quarter angle toward the camera on the open snowy walkway with her clipboard "
                "held low at her side, keeping her front coat closure and side waist contour clearly visible"
            ),
        },
    ],
}

def _strip_leading_article(text: str) -> str:
    low = text.lower()
    if low.startswith("an "):
        return text[3:]
    if low.startswith("a "):
        return text[2:]
    return text


def select_character_outfit(
    cid: str,
    location_id: str,
    week: int,
    day: int = 1,
    seed: int = 2026,
    override: str = "auto",
    slot_idx: int = 0,
    char_state: Optional[Dict[str, Any]] = None,
    active_event: Optional[Dict[str, Any]] = None,
) -> Tuple[str, str, str]:
    """
    Selects one of each character's 30–51 diversified outfits based on Canadian daily weather,
    active statutory/campus holiday, venue, slot, and broken-today lock—or honors an explicit UI override.
    During After-Close Secret Hideaway (slot_idx == 1 or vauclair_alcove), Delphine normally (~87.5%)
    wears one of her 6 fairly revealing hideaway outfits to tilt her wager odds!
    """
    spec = CHARACTERS[cid]
    wardrobe = spec["wardrobe"]

    broken_today = char_state.get("broken_outfits_today", {}) if char_state else {}
    locked_broken = char_state.get("locked_broken_outfit_today") if char_state else None
    is_hideaway_turn = (cid == "delphine") and (int(slot_idx) == AFTER_CLOSE_SLOT_IDX or location_id == "vauclair_alcove")

    is_ione_loft_turn = (cid == "ione") and (
        location_id == "ione_recovery_loft"
        or (active_event and active_event.get("kind") == "ione_takeover")
    )
    is_heroine_private_turn = (cid not in ("ione", "delphine")) and (
        (active_event and active_event.get("kind") in ("heroine_takeover", "heroine_private_invite") and active_event.get("heroine_id") == cid)
        or (LOCATIONS.get(location_id, {}).get("is_private_takeover") and cid in LOCATIONS.get(location_id, {}).get("frequent_girls", []))
    )
    priv_days_now = int(char_state.get("private_days_with_leo", 0)) if char_state else 0
    req_priv_days = int(HEROINE_REVEALING_UNLOCK_DAYS.get(cid, 0))
    revealing_private_unlocked = (cid not in HEROINE_REVEALING_UNLOCK_DAYS) or (priv_days_now >= req_priv_days)

    if override and override != "auto" and override in wardrobe:
        # Explicitly enforce that the 6 girls' 10 revealing private outfits require reaching their private-day minimum AND private context
        if cid in HEROINE_REVEALING_UNLOCK_DAYS and override.startswith(f"{cid}_private_"):
            if revealing_private_unlocked and is_heroine_private_turn:
                return override, WARDROBE_LABELS.get(override, override.title()), wardrobe[override]
        else:
            return override, WARDROBE_LABELS.get(override, override.title()), wardrobe[override]

    # If an outfit broke earlier in this same context today, she is stuck dealing with that broken outfit!
    if locked_broken and locked_broken in wardrobe:
        if is_hideaway_turn:
            if locked_broken.startswith("after_close_"):
                return locked_broken, WARDROBE_LABELS.get(locked_broken, locked_broken.title()), wardrobe[locked_broken]
        elif is_ione_loft_turn:
            if locked_broken.startswith("ione_private_"):
                return locked_broken, WARDROBE_LABELS.get(locked_broken, locked_broken.title()), wardrobe[locked_broken]
        elif is_heroine_private_turn:
            if locked_broken.startswith(f"{cid}_private_") and revealing_private_unlocked:
                return locked_broken, WARDROBE_LABELS.get(locked_broken, locked_broken.title()), wardrobe[locked_broken]
            if not locked_broken.startswith(f"{cid}_private_") and not locked_broken.startswith("after_close_"):
                return locked_broken, WARDROBE_LABELS.get(locked_broken, locked_broken.title()), wardrobe[locked_broken]
        else:
            if (
                not locked_broken.startswith("after_close_")
                and not locked_broken.startswith("ione_private_")
                and "_private_" not in locked_broken
            ):
                return locked_broken, WARDROBE_LABELS.get(locked_broken, locked_broken.title()), wardrobe[locked_broken]

    if is_ione_loft_turn:
        ione_priv_keys = [k for k in wardrobe.keys() if k.startswith("ione_private_")]
        unbroken_ip = [ik for ik in ione_priv_keys if ik not in broken_today]
        ip_pool = unbroken_ip if unbroken_ip else ione_priv_keys
        if ip_pool:
            pick_ip = ip_pool[(int(week) * 7 + int(day) * 3 + int(seed)) % len(ip_pool)]
            return pick_ip, WARDROBE_LABELS.get(pick_ip, pick_ip.title()), wardrobe[pick_ip]

    if is_heroine_private_turn:
        if revealing_private_unlocked:
            rev_priv_keys = [k for k in wardrobe.keys() if k.startswith(f"{cid}_private_")]
            unbroken_rp = [rk for rk in rev_priv_keys if rk not in broken_today]
            rp_pool = unbroken_rp if unbroken_rp else rev_priv_keys
            if rp_pool:
                pick_rp = rp_pool[(int(week) * 7 + int(day) * 3 + sum(ord(c) for c in cid) + int(seed)) % len(rp_pool)]
                return pick_rp, WARDROBE_LABELS.get(pick_rp, pick_rp.title()), wardrobe[pick_rp]
        else:
            # Before reaching her explicit private-day minimum (5..10 days), wear cozy/date non-revealing attire
            early_pool = (
                ["fancy_cocktail_soiree", "lounge_evening", "cafe_weekend", "daily_6"]
                if (active_event and active_event.get("kind") == "heroine_private_invite")
                else ["lounge_evening", "cafe_weekend", "casual", "daily_1", "daily_2", "daily_6"]
            )
            valid_early = [ek for ek in early_pool if ek in wardrobe and ek not in broken_today] or [
                ek for ek in early_pool if ek in wardrobe
            ]
            if valid_early:
                pick_e = valid_early[(int(week) * 5 + int(day) * 3 + sum(ord(c) for c in cid)) % len(valid_early)]
                return pick_e, WARDROBE_LABELS.get(pick_e, pick_e.title()), wardrobe[pick_e]

    if is_hideaway_turn:
        revealing_keys = [k for k in wardrobe.keys() if k.startswith("after_close_")]
        # 100% of after-close hideaway nights: Delphine ALWAYS wears one of her 41 lingerie-like hideaway outfits!
        unbroken_rev = [rk for rk in revealing_keys if rk not in broken_today]
        pool = unbroken_rev if unbroken_rev else revealing_keys
        pick_key = pool[(int(week) * 7 + int(day) * 5 + int(seed)) % len(pool)]
        return pick_key, WARDROBE_LABELS.get(pick_key, pick_key.title()), wardrobe[pick_key]

    weather = get_daily_canadian_weather(week, day, seed)
    high_c = weather["high_c"]
    feels_c = weather["feels_like_c"]
    precip_low = weather.get("precip_note", "").lower()
    season_key = weather.get("season_key", "early_autumn")
    holiday = weather.get("active_holiday")
    hol_hint = holiday.get("wardrobe_hint") if holiday else None
    rot3 = (int(week) * 3 + int(day) + sum(ord(ch) for ch in cid)) % 3
    rot2 = (int(week) + int(day) + sum(ord(ch) for ch in cid)) % 2
    is_wet = any(w in precip_low for w in ("rain", "drizzle", "puddles", "mist"))

    # 1. Active Special Event (Delphine Private VIP Invite OR Public University Event)
    if active_event and isinstance(active_event.get("outfit_pool"), list):
        ev_pool = [ok for ok in active_event["outfit_pool"] if ok in wardrobe]
        if ev_pool:
            unbroken_ev = [ok for ok in ev_pool if ok not in broken_today]
            use_pool = unbroken_ev if unbroken_ev else ev_pool
            key = use_pool[(int(week) * 3 + int(day) + sum(ord(ch) for ch in cid)) % len(use_pool)]
            return key, WARDROBE_LABELS.get(key, key.title()), wardrobe[key]

    # 1b. Starting near the end of Stage 2 (+6.5+ kg), Delphine wears daring daytime crop tops on daytime shifts!
    delphine_gain_now = (
        max(0.0, float(char_state.get("fat_gain_kg", 0.0)) + float(char_state.get("lean_gain_kg", 0.0)))
        if (cid == "delphine" and isinstance(char_state, dict))
        else 0.0
    )
    if (
        cid == "delphine"
        and delphine_gain_now >= 6.5
        and location_id not in ("valecourt_house", "caldemere_grand_pavilion", "vauclair_vip_suite", "campus_ice_rink")
        and feels_c > -12
    ):
        crop_keys = [f"delphine_crop_{i}" for i in range(1, 11) if f"delphine_crop_{i}" in wardrobe] + [
            ck for ck in ("daily_1", "daily_2", "daily_3", "daily_4") if ck in wardrobe
        ]
        unbroken_crops = [ck for ck in crop_keys if ck not in broken_today] or crop_keys
        if unbroken_crops:
            pick_crop = unbroken_crops[(int(week) * 7 + int(day) * 3 + int(seed)) % len(unbroken_crops)]
            return pick_crop, WARDROBE_LABELS.get(pick_crop, pick_crop.title()), wardrobe[pick_crop]

    # 2. Special Occasion & Fancy Venues (Valecourt House, Caldemere Grand Ballroom, or Delphine VIP Suite)
    if location_id in ("valecourt_house", "caldemere_grand_pavilion", "vauclair_vip_suite"):
        if season_key in ("maple_thaw", "early_spring", "late_spring", "canadian_summer", "late_summer") and high_c >= 7:
            fancy_pool = ["fancy_garden_gala", "fancy_cocktail_soiree", "formal"]
        elif high_c <= 3 or hol_hint == "formal_winter" or 12 <= week <= 25:
            fancy_pool = ["formal_winter", "fancy_charity_banquet", "fancy_opera_symphony", "fancy_masquerade_gown"]
        elif week in (7, 20):
            fancy_pool = ["fancy_masquerade_gown", "formal", "fancy_opera_symphony"]
        else:
            fancy_pool = ["fancy_cocktail_soiree", "fancy_opera_symphony", "fancy_charity_banquet", "formal"]
        valid_fancy = [fk for fk in fancy_pool if fk in wardrobe and fk not in broken_today] or [fk for fk in fancy_pool if fk in wardrobe]
        key = valid_fancy[(int(week) * 3 + int(day) + sum(ord(ch) for ch in cid)) % len(valid_fancy)]
    elif location_id in ("campus_ice_rink", "cabane_a_sucre"):
        key = "winter_carnival" if high_c <= 9 else "holiday_festive"
    elif location_id == "holiday_hearth_lounge":
        key = "holiday_festive" if rot3 != 2 else "lounge_evening"
    elif location_id == "lantern_dice":
        key = "casual" if rot2 == 0 else "lounge_evening"
    elif hol_hint in ("holiday_festive", "winter_carnival", "formal", "formal_winter") and hol_hint in wardrobe:
        if hol_hint in ("formal", "formal_winter") and location_id != "valecourt_house":
            key = "holiday_festive"
        else:
            key = hol_hint
    elif is_wet and high_c > 0 and "rainy_day" in wardrobe and rot3 != 0:
        key = "rainy_day"
    elif location_id in ("ashdown_library", "marlowe_hall"):
        if high_c <= -4 and rot3 == 0:
            key = "campus_winter"
        else:
            lib_pool = ["study_library", "campus", "campus_alt", "daily_2", "daily_5", "daily_7", "daily_8"]
            key = lib_pool[(int(week) * 5 + int(day) + sum(ord(ch) for ch in cid)) % len(lib_pool)]
    elif location_id == "maple_harvest_market":
        if high_c <= 0:
            key = "winter_carnival"
        elif holiday:
            key = "holiday_festive"
        else:
            mkt_pool = ["cafe_alt", "campus_alt", "cafe_weekend", "daily_1", "daily_4", "daily_9", "daily_10"]
            key = mkt_pool[(int(week) * 5 + int(day) + sum(ord(ch) for ch in cid)) % len(mkt_pool)]
    elif location_id == "gilded_finch":
        if feels_c <= -16 and rot3 == 2:
            key = "campus_winter"
        elif season_key in ("early_spring", "late_spring", "canadian_summer", "late_summer") and high_c >= 11 and rot3 == 2:
            key = "campus_spring"
        else:
            cafe_pool = ["cafe", "cafe_alt", "cafe_weekend"] + [
                f"daily_{i}" for i in range(1, 19) if f"daily_{i}" in wardrobe
            ]
            key = cafe_pool[(int(week) * 7 + int(day) + sum(ord(ch) for ch in cid)) % len(cafe_pool)]
    else:
        if high_c <= 2:
            key = "campus_winter"
        elif season_key in ("early_spring", "late_spring", "canadian_summer", "late_summer") and high_c >= 8:
            spr_pool = ["campus_spring", "campus", "study_library", "daily_1", "daily_3", "daily_6", "daily_10"]
            key = spr_pool[(int(week) * 5 + int(day) + sum(ord(ch) for ch in cid)) % len(spr_pool)]
        else:
            gen_pool = ["campus", "campus_alt", "study_library"] + [
                f"daily_{i}" for i in range(1, 19) if f"daily_{i}" in wardrobe
            ]
            key = gen_pool[(int(week) * 7 + int(day) + sum(ord(ch) for ch in cid)) % len(gen_pool)]

    if key not in wardrobe:
        key = "campus"
    return key, WARDROBE_LABELS.get(key, key.title()), wardrobe[key]


def select_character_underwear(
    cid: str,
    outfit_key: str,
    week: int,
    day: int = 1,
    slot_idx: int = 0,
    seed: int = 2026,
    override: str = "auto",
    char_state: Optional[Dict[str, Any]] = None,
) -> Tuple[str, str, str]:
    """
    Selects one of each heroine's 5–6 personality-matched underwear sets based on active outfit,
    season/temperature, after-close hideaway slot, and day—or honors an explicit player UI override.
    """
    spec = CHARACTERS[cid]
    u_wardrobe = spec.get("underwear_wardrobe", {})
    if not u_wardrobe:
        return "daily_signature", "🎀 Everyday Signature Set", "a matching bra and briefs set"

    if override and override != "auto" and override in u_wardrobe:
        return override, UNDERWEAR_LABELS.get(override, override.title()), u_wardrobe[override]

    weather = get_daily_canadian_weather(week, day, seed)
    rot = (int(week) * 5 + int(day) * 3 + sum(ord(ch) for ch in cid) + int(seed)) % 4

    if cid == "delphine" and (outfit_key.startswith("after_close_") or int(slot_idx) == AFTER_CLOSE_SLOT_IDX):
        ukey = "wager_seductive" if (rot != 3 and "wager_seductive" in u_wardrobe) else "romantic_lace"
    elif cid == "ione" and outfit_key.startswith("ione_private_"):
        ukey = "ione_sauna_set" if (rot != 3 and "ione_sauna_set" in u_wardrobe) else "romantic_lace"
    elif "_private_" in outfit_key:
        ukey = "romantic_lace" if (rot != 3 and "romantic_lace" in u_wardrobe) else "daily_signature"
    elif outfit_key in ("formal", "formal_winter") or outfit_key.startswith("fancy_"):
        ukey = "formal_sculpt" if (rot != 3 or "romantic_lace" not in u_wardrobe) else "romantic_lace"
    elif outfit_key in ("casual", "lounge_evening"):
        ukey = "cozy_cotton"
    elif outfit_key in ("campus_winter", "winter_carnival") or weather["feels_like_c"] <= -6:
        ukey = "winter_thermal" if rot in (0, 1) else "daily_signature"
    else:
        cycle = ["daily_signature", "cozy_cotton", "romantic_lace", "daily_signature"]
        ukey = cycle[rot]

    if ukey not in u_wardrobe:
        ukey = next(iter(u_wardrobe.keys()))
    return ukey, UNDERWEAR_LABELS.get(ukey, ukey.title()), u_wardrobe[ukey]


def evaluate_underwear_fit(
    cid: str,
    underwear_desc: str,
    underwear_key: str,
    underwear_label: str,
    metrics: Dict[str, Any],
    anatomy_folds: Dict[str, Any],
    char_state: Optional[Dict[str, Any]] = None,
    persist_break: bool = False,
) -> Dict[str, Any]:
    """Evaluates live underband, cup, and panty-waistband fit against her build-specific rolls, love-handles & folds."""
    broken_u = char_state.get("broken_underwear_today", {}).get(underwear_key) if char_state else None
    rep_u = char_state.get("replaced_underwear", {}).get(underwear_key, {}) if char_state else {}
    u_times = int(rep_u.get("times_replaced", 0))
    u_allow = get_underwear_allowance_kg(char_state, underwear_key) if char_state else 0.0

    if broken_u:
        return {
            "is_broken_today": True,
            "times_replaced": u_times,
            "status_badge": "💥 Snapped Bra Clasp / Rolled Elastic (Stays Broken Today!)",
            "prose": broken_u["detail_core"],
        }

    u_rest = max(0.0, float(metrics["true_gain_kg"]) - u_allow)
    u_live = u_rest + (float(metrics["bloat_waist_cm"]) * 0.42)
    u_clean = _strip_leading_article(underwear_desc)

    if u_live >= 11.2 and metrics["stage"] >= 4:
        detail = (
            f"underneath, her {u_clean} finally gives out—a strained back bra hook snapping loose into her plush back rolls "
            f"while her panty waistband rolls completely down beneath her heavy belly fold"
        )
        if persist_break and char_state is not None:
            mark_underwear_broken_today(
                char_state=char_state,
                underwear_key=underwear_key,
                underwear_label=underwear_label,
                detail_core=detail,
                weight_kg=metrics["true_weight_kg"],
            )
        return {
            "is_broken_today": bool(persist_break and char_state is not None),
            "times_replaced": u_times,
            "status_badge": "🚨 Snapped Bra Hook & Buried Waistband!",
            "prose": detail,
        }
    elif u_live >= 6.8:
        fold_ref = (
            "beneath her heavy lap-draping belly fold and thick love-handles"
            if anatomy_folds.get("has_lap_belly_overlap")
            else "beneath her plush tummy roll and cushioned love-handles"
        )
        return {
            "is_broken_today": False,
            "times_replaced": u_times,
            "status_badge": "🔴 Deeply Indenting Rolls & Overflowing Cups",
            "prose": (
                f"underneath, her {u_clean} digs deeply into her soft bra-line back rolls with rich cup overflow while the brief "
                f"elastic rolls down {fold_ref}"
            ),
        }
    elif u_live >= 3.2:
        return {
            "is_broken_today": False,
            "times_replaced": u_times,
            "status_badge": "🟠 Snug Cups & Rolling Panty Elastic",
            "prose": (
                f"beneath her outer layers, her {u_clean} hugs snugly with soft cleavage swell and the brief waistband indenting "
                f"her softened hip crests"
            ),
        }
    elif u_live >= 1.35:
        return {
            "is_broken_today": False,
            "times_replaced": u_times,
            "status_badge": "🟡 Gently Snug Underband & Elastic",
            "prose": f"underneath, her {u_clean} sits warmly snug against her chest and waist",
        }
    else:
        rep_note = f" (upsized set #{u_times})" if u_times > 0 else ""
        return {
            "is_broken_today": False,
            "times_replaced": u_times,
            "status_badge": f"🟢 Smooth, Comfortable Fit{rep_note}",
            "prose": f"underneath, her {u_clean} sits smoothly and comfortably flush against her skin",
        }


def select_character_posture(
    cid: str,
    char_state: Dict[str, Any],
    location_id: str,
    week: int,
    day: int = 1,
    slot_idx: int = 0,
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

    if cid == "delphine" and (int(slot_idx) == AFTER_CLOSE_SLOT_IDX or location_id == "vauclair_alcove"):
        hideaway_pool = ["forward_lean", "booth_lounge", "counter_perch", "standing_poise"]
        pick_id = hideaway_pool[(int(week) * 3 + int(day) * 2 + d_step) % len(hideaway_pool)]
        return dict(by_id.get(pick_id, postures[0]))

    if location_id in ("campus_ice_rink", "cabane_a_sucre", "maple_harvest_market") or (
        location_id == "founders_quad" and weather["high_c"] <= 4
    ):
        outdoor_pool = ["outdoor_winter", "standing_poise", "forward_lean"]
        pick_id = outdoor_pool[(week + day + slot_idx + d_step + ord(cid[0])) % len(outdoor_pool)]
        return dict(by_id.get(pick_id, postures[0]))

    # All indoor cafés, private lofts/suites, ballrooms, libraries, and warm quad days strictly use indoor/open-floor poses (never snowy outdoor_winter!)
    indoor_pool = ["counter_perch", "booth_lounge", "forward_lean", "side_cross", "standing_poise"]

    idx = (int(week) * 5 + int(day) * 3 + int(slot_idx) * 2 + d_step + sum(ord(c) for c in cid)) % len(indoor_pool)
    pick_id = indoor_pool[idx]
    return dict(by_id.get(pick_id, postures[0]))


def evaluate_wardrobe_malfunction(
    cid: str,
    outfit: str,
    outfit_key: str,
    metrics: Dict[str, Any],
    posture: Dict[str, str],
    outfit_label: str = "",
    char_state: Optional[Dict[str, Any]] = None,
    persist_break: bool = False,
) -> Dict[str, Any]:
    """
    Computes a structured 0–4 Wardrobe Malfunction Alert tailored to:
      1. Exact garment fasteners in the active outfit (261-outfit aware)
      2. Per-outfit tailoring allowance & persistent broken-for-today state (stays broken all day -> permanently replaced overnight!)
      3. Active posture stress zone (bust, waist, hips, midriff, zipper)
      4. Bloat-Only vs. 24/7 Permanent Gain vs. Permanent Gain + Active Feast Bloat.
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

    outfit_fit = (
        get_outfit_fit_metrics(char_state, outfit_key, metrics)
        if char_state is not None
        else {
            "allowance_kg": 0.0,
            "times_replaced": 0,
            "is_broken_today": False,
            "broken_record": None,
            "resting_tension_kg": metrics["unacknowledged_kg"],
            "live_tension_kg": metrics["unacknowledged_kg"] + bloat_cm * 0.7,
        }
    )
    times_rep = outfit_fit["times_replaced"]
    rep_badge = f"🧵 Upsized Replacement #{times_rep}" if times_rep > 0 else "🏷️ Original September Tailoring"

    # 1. If this outfit ALREADY broke earlier today, it STAYS broken for the entire rest of the day!
    if outfit_fit["is_broken_today"] and outfit_fit["broken_record"]:
        brec = outfit_fit["broken_record"]
        return {
            "severity": 4,
            "is_broken_today": True,
            "times_replaced": times_rep,
            "replacement_badge": rep_badge,
            "tier_badge": f"💥 BROKEN FOR TODAY (Replaced Overnight): {brec['tier_badge_core']}",
            "css_class": "malfunction-tier-4",
            "cause_tag": f"{brec['cause_tag']} · Stays Broken Until Overnight Replacement",
            "headline": brec["headline"],
            "detail": (
                f"**STILL BROKEN FOR THE REST OF TODAY (Queued for Permanent Replacement):** {brec['detail_core']} "
                f"*(Even as meal bloat digests, the popped fastener / split seam cannot be re-closed today!)*"
            ),
            "inline_prose": brec["inline_prose"],
        }

    cover_prop = {
        "delphine": "her structured leather planner and cashmere cuff",
        "nessa": "her open psychology binder",
        "ione": "her slung Caldemere athletics bag",
        "maelys": "her structured designer handbag",
        "elowen": "her oversized Art History sketchbook",
        "yselle": "her color-coded constitutional brief folder",
        "leonie": "her glowing event-planning tablet",
    }[cid]

    live_t = outfit_fit["live_tension_kg"]
    rest_t = outfit_fit["resting_tension_kg"]

    if bvg == "baseline_clean" or (live_t < 1.35 and bloat_cm < 1.4):
        severity = 0
    elif bvg == "bloat_only":
        if fill_pct >= 134 or bloat_cm >= 6.4 or live_t >= 10.2:
            severity = 4
        elif fill_pct >= 110 or bloat_cm >= 5.0:
            severity = 3
        elif fill_pct >= 75 or bloat_cm >= 3.0:
            severity = 2
        elif bloat_cm >= 1.4 or fill_pct >= 42:
            severity = 1
        else:
            severity = 0
    else:
        # Per-outfit tension determines whether THIS garment (original vs upsized replacement) strains or breaks!
        if live_t >= 10.2 or rest_t >= 10.2 or (live_t >= 8.6 and fill_pct >= 118):
            severity = 4
        elif live_t >= 6.6 or (live_t >= 5.4 and fill_pct >= 102):
            severity = 3
        elif live_t >= 3.5:
            severity = 2
        else:
            severity = 1

    if severity == 0:
        rep_ease = f" (thanks to {rep_badge.lower()})" if times_rep > 0 else ""
        return {
            "severity": 0,
            "is_broken_today": False,
            "times_replaced": times_rep,
            "replacement_badge": rep_badge,
            "tier_badge": f"🟢 Fit Check: Tailored Ease{rep_ease}",
            "css_class": "malfunction-tier-0",
            "cause_tag": "Upsized Replacement Fit" if times_rep > 0 else "Unbloated Baseline",
            "headline": "Zero seam strain — clean, comfortable drape in this posture",
            "detail": (
                f"In her *{posture['label'].lower()}* pose, {fname}'s {top_f} and {bot_f} lie flat and unstrained "
                f"with comfortable breathing room{rep_ease}."
            ),
            "inline_prose": "",
        }

    if bvg == "bloat_only" and severity < 4:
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
                f"**Over-Limit Feast Waistband Strain (Bloat-Only!):** Stuffed to **{fill_pct:.0f}% capacity**, her taut, dome-round "
                f"food baby overwhelms her {bot_f}—forcing her to unhook the top clasp beneath {cover_prop} even though her "
                f"arms, cheeks, and hips haven't gained permanent fat yet!"
            )
            inline = (
                f"blushes furiously after unfastening the straining top clasp of her {bot_f} over her stuffed, unobstructed post-feast belly while clutching {cover_prop} down at her side"
            )
        badge = (
            "🟡 Minor Waistband Pinch (Bloat-Only)"
            if severity == 1
            else ("🟠 Active Button/Waistband Strain (Bloat-Only)" if severity == 2 else "🔴 Unhooked Waistband Clasp! (Over-Limit Bloat)")
        )
        return {
            "severity": severity,
            "is_broken_today": False,
            "times_replaced": times_rep,
            "replacement_badge": rep_badge,
            "tier_badge": badge,
            "css_class": f"malfunction-tier-{severity}",
            "cause_tag": cause_tag,
            "headline": f"Posture stresses {bot_f} over +{bloat_cm:.1f} cm temporary stomach fullness",
            "detail": detail,
            "inline_prose": inline,
        }

    if bvg == "bloat_only" and severity == 4:
        cause_tag = "💥 Over-Limit Feast Break! (Bloat Snapped Waistband Hardware)"
        detail = (
            f"**WAISTBAND CLASP SNAPPED CLEAN OFF (Over-Limit Feast!):** Stuffed to **{fill_pct:.0f}% capacity** (+{bloat_cm:.1f} cm "
            f"tummy distension), her drum-taut food baby snaps the metal hook and button thread clean off her {bot_f} with an audible "
            f"*ping*—leaving the broken waistband gaping behind {cover_prop} for the entire rest of today!"
        )
        inline = (
            f"gasps crimson-faced as her overstuffed tummy snaps the top fastener clean off her {bot_f}, leaving the broken waistband visibly gaping open while she clutches {cover_prop} at her side"
        )
        badge_core = "Snapped Waistband Clasp & Split Thread!"
        headline = f"Over-limit feast bloat snapped {bot_f} hardware"
        if persist_break and char_state is not None:
            mark_outfit_broken_today(
                char_state=char_state,
                outfit_key=outfit_key,
                outfit_label=outfit_label or WARDROBE_LABELS.get(outfit_key, outfit_key),
                headline=headline,
                detail_core=detail,
                tier_badge_core=badge_core,
                cause_tag=cause_tag,
                inline_prose=inline,
                weight_kg=metrics["true_weight_kg"],
            )
        return {
            "severity": 4,
            "is_broken_today": bool(persist_break and char_state is not None),
            "times_replaced": times_rep,
            "replacement_badge": rep_badge,
            "tier_badge": f"💥 OUTFIT BROKEN FOR TODAY: {badge_core}",
            "css_class": "malfunction-tier-4",
            "cause_tag": cause_tag,
            "headline": headline,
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
            f"With +{metrics['true_gain_kg']:.1f} kg of real tissue softening her frame ({rep_badge}), her *{posture['label'].lower()}* "
            f"pose pulls a subtle, permanent snugness across her {bot_f} and {top_f} that never vanished overnight."
        )
        inline = f"subtly tugs at her {top_f} where lasting new softness fills out the seam"
        badge = "🟡 Subtle Seam Tug (Permanent Softness)"

    elif severity == 2:
        if zone in ("bust", "midriff"):
            detail = (
                f"**Gapping Fasteners & Riding Hem:** In her *{posture['label'].lower()}* posture, her permanently fuller "
                f"{metrics['bust_cm']:.0f} cm bust and softened waist pull a visible oval peek-gap between her {top_f} "
                f"while the hem keeps creeping upward over her muffin-top!"
            )
            inline = f"tugs her riding-up hem down while a telltale oval gap peeks open between her {top_f}"
        else:
            detail = (
                f"**Drum-Tight Hip & Muffin-Top Pinch:** Sitting at **{outfit_fit['fit_status'].lower()}**, her *{posture['label'].lower()}* "
                f"angle stretches her {bot_f} drum-tight across her {metrics['hips_cm']:.0f} cm hips and squeezes her plush waist."
            )
            inline = f"smooths her palms self-consciously over her drum-tight hips as her {bot_f} indents her softened waist"
        badge = "🟠 Wardrobe Malfunction: Gapping Buttons & Muffin-Top Pinch"

    elif severity == 3:
        if zone == "zipper":
            detail = (
                f"**Snagged Zipper & Refusing Lapels:** Standing in her *{posture['label'].lower()}* pose, the slider on her "
                f"{top_f} snags stubbornly halfway up her plush {metrics['waist_cm']:.0f} cm midsection and fuller chest, "
                f"while her {bot_f} hugs every love-handle and hip curve with zero slack left!"
            )
            inline = (
                f"pauses crimson-faced when her {top_f} snags halfway up her plush curves, leaving it 'casually' half-open "
                f"while her {bot_f} strains tight"
            )
        elif zone in ("bust", "midriff"):
            detail = (
                f"**Straining Bodice Gap & Exposed Soft Waist Roll:** Leaning in her *{posture['label'].lower()}* pose makes "
                f"her {top_f} pull tautly apart into open diamond gaps across her {metrics['bust_cm']:.0f} cm bust and exposes "
                f"a warm crescent of soft plush tummy roll above her pinching {bot_f}!"
            )
            inline = (
                f"flushes crimson as her {top_f} gap visibly open in taut diamond slits and a soft crescent of plush waist roll peeks openly past her riding-up hem"
            )
        else:
            detail = (
                f"**Secretly Unhooked Waistband Under Cover:** Her *{posture['label'].lower()}* pose puts too much pressure "
                f"on her **{metrics['hips_cm']:.0f} cm hips** and **{metrics['waist_cm']:.1f} cm waist**—forcing her to secretly "
                f"unhook the top clasp of her {bot_f} behind {cover_prop} before the thread gives out!"
            )
            inline = (
                f"winces with a bright blush after unhooking the straining top clasp of her {bot_f}, leaving a taut V-gap over her plush waist and hips"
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
                f"**OUTFIT BROKEN — POPPED FASTENER & EXPOSED ROLLS:** While *{posture['label'].lower()}* ({stack_phrase}), the strained "
                f"center fastener of her {top_f} snaps clean off its thread with a sharp *ping*—exposing her soft underlayer and "
                f"pillowy tummy rolls for the rest of today as she scrambles to press {cover_prop} over her front!"
            )
            inline = (
                f"freezes with burning cheeks as a strained fastener on her {top_f} pops clean off its thread with a tiny *ping*, leaving the garment visibly broken open over her soft rolls for the rest of the day"
            )
        elif zone == "zipper":
            detail = (
                f"**OUTFIT BROKEN — BLOWN SIDE-SEAM & DERAILED ZIPPER:** In her *{posture['label'].lower()}* stance ({stack_phrase}), her "
                f"{top_f} refuses to close by {gap_extent} across her {metrics['bust_cm']:.0f} cm chest and an audible *rrrip* "
                f"splits the side seam along her {metrics['hips_cm']:.0f} cm hip—ruining this outfit permanently!"
            )
            inline = (
                f"winces at an audible *rrrip* of split side-seam stitches along her {bot_f} while her {top_f} gaps open by {gap_extent}, leaving the persistent break in plain view for the rest of today"
            )
        else:
            detail = (
                f"**OUTFIT BROKEN — SNAPPED WAISTBAND HOOK & SPLIT SEAM:** Shifting into *{posture['label'].lower()}* ({stack_phrase}) "
                f"pushes her {metrics['hips_cm']:.0f} cm hips, love-handles, and {metrics['waist_cm']:.1f} cm soft belly past the breaking point—"
                f"snapping the top hook off her {bot_f} and splitting {split_extent} of seam stitching beneath {cover_prop}!"
            )
            inline = (
                f"lets out a tiny, mortified gasp as the top hook of her {bot_f} snaps clean off and the side seam splits openly against her soft, heavy hips and belly for the rest of today"
            )
        badge_core = (
            "Multiple Blown Fasteners & Split Seams (+50+ kg)!"
            if stage >= 9
            else "Popped Fastener / Split Seam (Ruined & Replaced Overnight)!"
        )
        headline = f"{posture['label']} broke {top_f} & {bot_f}"
        if persist_break and char_state is not None:
            mark_outfit_broken_today(
                char_state=char_state,
                outfit_key=outfit_key,
                outfit_label=outfit_label or WARDROBE_LABELS.get(outfit_key, outfit_key),
                headline=headline,
                detail_core=detail,
                tier_badge_core=badge_core,
                cause_tag=cause_tag,
                inline_prose=inline,
                weight_kg=metrics["true_weight_kg"],
            )
        badge = f"💥 OUTFIT BROKEN FOR TODAY: {badge_core}"

    return {
        "severity": severity,
        "is_broken_today": bool(severity == 4 and persist_break and char_state is not None),
        "times_replaced": times_rep,
        "replacement_badge": rep_badge,
        "tier_badge": badge,
        "css_class": f"malfunction-tier-{severity}",
        "cause_tag": cause_tag,
        "headline": f"{posture['label']} stresses {top_f} & {bot_f}",
        "detail": detail,
        "inline_prose": inline,
    }


def get_delphine_stage_habit_note(
    cid: str,
    stage: int,
    slot_idx: int = 0,
    location_id: str = "gilded_finch",
    week: int = 1,
    day: int = 1,
    true_gain_kg: float = 0.0,
    char_state: Optional[Dict[str, Any]] = None,
    active_event: Optional[Dict[str, Any]] = None,
) -> Optional[Dict[str, Any]]:
    """
    Returns Delphine's progressive private & sneaking wager habit with Leo:
      - Stage 3 through early/mid Stage 4 (+8.0 to <+16.0 kg): Gentle belly-play habit (guiding his palms over her soft tummy).
      - Starting at the LATE END OF STAGE 4 (+16.0+ kg) and progressing rapidly over weeks across Stage 5+ (2 weeks per phase):
          * Phase 1 (Weeks 0–1 / Days 0–13): Starts with his HANDS AND ARMS—pulling both of Leo's hands and forearms under/onto
            her straining clothes against her doughy-soft belly, waist rolls, and plush curves (1-on-1 hideaway & private invites).
          * Phase 2 (Weeks 2–3 / Days 14–27): Escalates to HOLDING HIS HEAD directly into her BELLY / LAP / BOSOM (in her 1-on-1
            hideaway/invites PLUS sneaking bold corner/booth moments during daytime shifts!).
          * Phase 3 (Week 4+ / Days 28+): Full capture—SHOVING / CAPTURING LEO INSIDE HER CLOTHES and holding him pressed against
            her FAT LEGS / BELLY / BOSOM and/or enveloped in the OVERLAP OF HER BOSOM AND BELLY or BELLY AND LAP (both 1-on-1 and
            during shameless secluded corner/booth ambushes on daytime shifts!).
    """
    eff_gain = float(true_gain_kg)
    if eff_gain <= 0.0 and isinstance(char_state, dict):
        eff_gain = max(0.0, float(char_state.get("fat_gain_kg", 0.0)) + float(char_state.get("lean_gain_kg", 0.0)))

    # Starts near the END OF STAGE 2 (+6.5+ kg permanent gain)!
    if cid != "delphine" or eff_gain < 6.5:
        return None

    in_private = (
        int(slot_idx) == AFTER_CLOSE_SLOT_IDX
        or location_id in ("vauclair_alcove", "vauclair_vip_suite")
        or bool(active_event and active_event.get("kind") == "delphine_private")
    )
    where_phrase = "up in her Velvet Mezzanine hideaway" if (int(slot_idx) == AFTER_CLOSE_SLOT_IDX or location_id == "vauclair_alcove") else (
        "during their 1-on-1 private VIP date" if in_private else "right over her crop-top-bared waist whenever rivals look away"
    )

    # Near End of Stage 2 (+6.5 kg) through Mid Stage 4 (<16.0 kg): Breathless Belly-Rubbing Habit!
    if stage < 5 and eff_gain < 16.0:
        lbl_stage = "Late Stage 2" if stage <= 2 else f"Stage {stage}"
        return {
            "tier": "stage_3_4_belly_play",
            "phase": 0,
            "days_since_late_s4": 0,
            "daytime_sneak_active": not in_private,
            "badge": f"👑 {lbl_stage} Breathless Belly-Rubbing Habit: Guiding Leo's Palms Over Her Soft Tummy",
            "button_label": "👑 Indulge Delphine's Habit (Breathless Belly Rubbing & Kneading)",
            "spotlight_prose": (
                f"**Delphine's {lbl_stage} Breathless Belly-Rubbing Habit (+{eff_gain:.1f} kg):** Starting near the end of "
                f"Stage 2, she has fallen into the breathless daily habit {where_phrase} of catching Leo's wrists and guiding "
                f"his warm barista palms directly onto her soft, rounded tummy and waist rolls—insisting with fluttering lashes "
                f"that he rub, knead, and 'verify' her soft belly warmth under transparent excuses about proofing dough and "
                f"winter-mammal insulation!"
            ),
        }

    # Late End of Stage 4 (+16.0+ kg) & Stage 5+: Rapid 2-weeks-per-phase 3-Phase Progression!
    cur_abs_day = max(1, (int(week) - 1) * 7 + int(day))
    start_abs = char_state.get("late_s4_habit_start_abs_day") if isinstance(char_state, dict) else None
    if start_abs is None:
        start_abs = cur_abs_day
        if isinstance(char_state, dict):
            char_state["late_s4_habit_start_abs_day"] = cur_abs_day
    days_elapsed = max(0, cur_abs_day - int(start_abs))
    weeks_elapsed = days_elapsed / 7.0
    stage_prefix = "Late Stage 4" if stage == 4 else f"Stage {stage}"

    if days_elapsed < 14:
        days_to_p2 = 14 - days_elapsed
        return {
            "tier": "stage_5_p1_hands_arms",
            "phase": 1,
            "days_since_late_s4": days_elapsed,
            "daytime_sneak_active": False,
            "badge": f"👑 {stage_prefix} Rapid Escalation — Phase 1/3 (Weeks 0–1): Hands & Forearms Under Her Clothes",
            "button_label": "👑 Indulge Delphine's Phase 1 Habit (Hands & Arms Against Her Curves)",
            "spotlight_prose": (
                f"**Delphine's {stage_prefix} Rapid Escalation — Phase 1 of 3 (Hands & Arms · Day {days_elapsed + 1}/14, "
                f"Phase 2 in {days_to_p2}d):** Starting at the late end of Stage 4, her possessiveness is escalating fast! "
                f"Right now {where_phrase}, she starts with **Leo's hands and arms**—pulling both of his hands and forearms "
                f"onto and beneath her straining clothes, holding them pressed tight against her doughy-soft belly, thick "
                f"waist rolls, and warm curves under breathless 'thermal-check' excuses!"
            ),
        }
    elif days_elapsed < 28:
        days_to_p3 = 28 - days_elapsed
        venue_clause = (
            f"{where_phrase}, hands and arms are no longer enough—she cradles Leo's head in both arms and **holds his head "
            f"and face pressed deep into her pillowy-soft belly, wide cushioned lap, or heavy bosom**!"
            if in_private
            else "Unable to wait until closing hours anymore, she **sneaks Leo into secluded booth corners, high bookstack "
            "aisles, and back-counter alcoves right during daytime shifts** to cradle his head in both arms and **hold his "
            "head pressed deep into her soft belly, plush lap, or heavy bosom** whenever onlookers turn away!"
        )
        return {
            "tier": "stage_5_p2_head_embrace",
            "phase": 2,
            "days_since_late_s4": days_elapsed,
            "daytime_sneak_active": not in_private,
            "badge": f"👑 {stage_prefix} Rapid Escalation — Phase 2/3 (Weeks 2–3): Holding His Head Into Her Belly / Lap / Bosom",
            "button_label": "👑 Indulge Delphine's Phase 2 Habit (Holding His Head Into Belly/Lap/Bosom)",
            "spotlight_prose": (
                f"**Delphine's {stage_prefix} Rapid Escalation — Phase 2 of 3 (Head Into Belly / Lap / Bosom · Week {weeks_elapsed:.1f}, "
                f"Phase 3 in {days_to_p3}d):** Her rapid weekly progression has surged past hands and arms! {venue_clause}"
            ),
        }
    else:
        venue_clause = (
            f"{where_phrase}, she goes all the way—**shoving and capturing Leo right inside her straining clothes**, holding "
            f"him pressed tight against her **fat legs, heavy belly, and plush bosom**, and/or enveloping him deep inside "
            f"**the hot, velvety overlap where her bosom rests on her belly** or **the heavy overlap where her belly covers her lap**!"
            if in_private
            else "Even during **daytime shifts**, she boldly tugs Leo into high-backed booth corners and secluded alcoves "
            "whenever rivals look away—**shoving and capturing him right inside her straining coat, sweater, or dress** and "
            "holding him pressed tight against her **fat legs, heavy belly, and plush bosom**, or trapping him snugly inside "
            "**the deep overlap of her bosom and belly** and **the heavy overlap of her belly and lap**!"
        )
        return {
            "tier": "stage_5_p3_full_clothes_capture",
            "phase": 3,
            "days_since_late_s4": days_elapsed,
            "daytime_sneak_active": not in_private,
            "badge": f"👑🔥 {stage_prefix} Rapid Escalation — Phase 3/3 (Week 4+): Capturing Leo Inside Her Clothes & Overlaps",
            "button_label": "👑🔥 Indulge Delphine's Phase 3 Habit (Captured Inside Her Clothes & Overlaps)",
            "spotlight_prose": (
                f"**Delphine's {stage_prefix} Rapid Escalation — Phase 3 of 3 (Full Capture Inside Clothes & Overlaps · "
                f"Week {weeks_elapsed:.1f} since Late Stage 4):** Her rapid multi-week escalation has reached total physical "
                f"monopoly! {venue_clause}"
            ),
        }


HEROINE_POSSESSIVE_TIERS: Dict[str, List[Dict[str, Any]]] = {
    "delphine": [
        {
            "tier": 1,
            "min_gain_kg": 6.5,
            "min_private_days": 999,
            "badge": "👑 Daytime Crop-Top Possessiveness (Late Stage 2+): Claiming Leo's Counter & Guiding Belly Rubs",
            "prose": (
                "**Delphine's Daytime Crop-Top Possessiveness (Tier 1):** Starting near the end of Stage 2, Delphine refuses to "
                "cede a single inch to her rivals—flaunting daring midriff-baring crop tops or fitted couture, pulling Campus "
                "Queen rank to claim the stool right in front of Leo's espresso bar, and catching his wrist over the counter to "
                "make him brush her soft waist while smugly knowing she still owns her Monday, Wednesday, and Friday secret hideaway nights!"
            ),
        },
        {
            "tier": 2,
            "min_gain_kg": 11.5,
            "min_private_days": 999,
            "badge": "👑 Daytime Crop-Top Possessiveness (Tier 2): Dismissing Rivals & Demanding Hand-Fed Pastries",
            "prose": (
                "**Delphine's Daytime Crop-Top Possessiveness (Tier 2):** Boldly showing off her plush curves, she haughtily "
                "waves rival girls away from Leo's station, hooks her arm around his sleeve, and insists he hand-feed her warm "
                "test-batch pastries in front of everyone while counting down to her Mon/Wed/Fri mezzanine hideaway nights!"
            ),
        },
        {
            "tier": 3,
            "min_gain_kg": 17.0,
            "min_private_days": 999,
            "badge": "👑🔥 Daytime Crop-Top Monopoly (Tier 3): Corner Booth Ambushes & Total Event-Plus-Hideaway Claim",
            "prose": (
                "**Delphine's Daytime Crop-Top Possessiveness (Tier 3):** Alongside her guaranteed Mon/Wed/Fri candlelit lingerie "
                "evenings and VIP dates, she dominates every room she enters—glaring down every rival heroine, monopolizing Leo's "
                "hands and lap in secluded corners, and acting like his undisputed fiancée 24/7!"
            ),
        },
    ],
    "ione": [
        {
            "tier": 1,
            "min_gain_kg": 4.0,
            "min_private_days": 4,
            "badge": "⚡ Tier 1 Possessive Spark: Hip-Checking Rivals Off Leo's Counter",
            "prose": (
                "**Ione's Out-of-the-Ordinary Possessiveness (Tier 1):** Unusually territorial for the laid-back varsity star, "
                "she plants her elbow across the espresso pick-up mat, cheerfully hip-checks rival girls half a step aside, and "
                "insists Leo's uneven test-batch pastries are 'strictly reserved for Kinesiology carb-loading.'"
            ),
        },
        {
            "tier": 2,
            "min_gain_kg": 11.0,
            "min_private_days": 7,
            "badge": "⚡ Tier 2 Jealous Claiming: Hauling Leo Close & Mutual Hand-Feeding",
            "prose": (
                "**Ione's Out-of-the-Ordinary Possessiveness (Tier 2):** Dropping all chill athlete pretense, she hooks an arm "
                "around Leo's waist to tug him onto her bench whenever another girl flirts, hand-feeding him bites off her own "
                "fork while demanding he feed her warm scones straight from his hand!"
            ),
        },
        {
            "tier": 3,
            "min_gain_kg": 22.0,
            "min_private_days": 11,
            "badge": "⚡ Tier 3 Shameless Monopoly: Plopping Across Leo's Lap & Blocking All Rivals",
            "prose": (
                "**Ione's Out-of-the-Ordinary Possessiveness (Tier 3):** Completely shameless at her heavy, plush athlete curves, "
                "she plops her wide, cushioned hips and thighs squarely across Leo's lap in front of everyone so he physically "
                "cannot stand up to serve rivals—grinning smugly while making him hand-feed her pastry after pastry!"
            ),
        },
    ],
    "elowen": [
        {
            "tier": 1,
            "min_gain_kg": 3.5,
            "min_private_days": 3,
            "badge": "🍓 Tier 1 Possessive Spark: Tying Claiming Ribbons on Leo's Apron",
            "prose": (
                "**Elowen's Out-of-the-Ordinary Possessiveness (Tier 1):** Normally sweet and sharing, Elowen has started tying "
                "pastel satin hair-ribbons onto Leo's apron strings to 'reserve' him and puffing her rosy cheeks indignantly "
                "whenever another girl tries to order her favorite foam animal!"
            ),
        },
        {
            "tier": 2,
            "min_gain_kg": 9.5,
            "min_private_days": 5,
            "badge": "🍓 Tier 2 Jealous Claiming: Clinging Under His Arm & Demanding Spoon-Fed Cream Puffs",
            "prose": (
                "**Elowen's Out-of-the-Ordinary Possessiveness (Tier 2):** Bolder than her big sister Delphine expects, she squeezes "
                "right beneath Leo's arm in his seat, intercepts rival orders with a bubbly 'He's on his break with me!', and "
                "opens her mouth expectantly until Leo hand-feeds her cream chouquettes bite by bite."
            ),
        },
        {
            "tier": 3,
            "min_gain_kg": 19.0,
            "min_private_days": 9,
            "badge": "🍓 Tier 3 Shameless Monopoly: Curled on Leo's Lap & Glaring Down Big Sister Delphine",
            "prose": (
                "**Elowen's Out-of-the-Ordinary Possessiveness (Tier 3):** Curling her soft, top-curvy plushness directly onto "
                "Leo's lap and wrapping both arms around his neck, she flat-out refuses to slide off—even glaring back at her "
                "older sister Delphine while happily letting oblivious Leo feed her frosted brioche!"
            ),
        },
    ],
    "nessa": [
        {
            "tier": 1,
            "min_gain_kg": 4.5,
            "min_private_days": 4,
            "badge": "🦊 Tier 1 Possessive Spark: 'Psychology Buffer' Stool Confiscation",
            "prose": (
                "**Nessa's Out-of-the-Ordinary Possessiveness (Tier 1):** The former spectator has jumped into the ring—stacking "
                "her psychology textbooks across adjacent counter stools so no other girl can sit near Leo under the excuse of "
                "'controlling environmental variables.'"
            ),
        },
        {
            "tier": 2,
            "min_gain_kg": 11.5,
            "min_private_days": 6,
            "badge": "🦊 Tier 2 Jealous Claiming: Pressing Her Hips Against Leo & Hand-Feeding Brioche",
            "prose": (
                "**Nessa's Out-of-the-Ordinary Possessiveness (Tier 2):** Dropping her detached-observer act, she slides her "
                "plush hips tight against Leo in the corner booth, smoothly intercepts rival girls' small talk, and teases her "
                "fingers against his lips as they hand-feed each other warm butter tarts."
            ),
        },
        {
            "tier": 3,
            "min_gain_kg": 21.0,
            "min_private_days": 10,
            "badge": "🦊 Tier 3 Shameless Monopoly: Sprawled Across Leo's Lap & Locking Out the Cast",
            "prose": (
                "**Nessa's Out-of-the-Ordinary Possessiveness (Tier 3):** Out-monopolizing even Delphine, Nessa settles her heavy, "
                "pillowy curves right across Leo's lap in plain sight, rests her chin on his shoulder with a smug fox-grin at "
                "every rival in the room, and insists he hand-feed her every single glaze-dripping bite!"
            ),
        },
    ],
    "maelys": [
        {
            "tier": 1,
            "min_gain_kg": 4.5,
            "min_private_days": 4,
            "badge": "🐈‍⬛ Tier 1 Possessive Spark: Fake 'Closed Press Interview' Signs",
            "prose": (
                "**Maëlys's Out-of-the-Ordinary Possessiveness (Tier 1):** Dropping her cool indifference, Maëlys quietly places "
                "'Reserved — Media Interview in Progress' cards on Leo's counter corner to shoo other girls away while spraying "
                "a trace of her signature noir perfume on his recipe binder."
            ),
        },
        {
            "tier": 2,
            "min_gain_kg": 12.0,
            "min_private_days": 7,
            "badge": "🐈‍⬛ Tier 2 Jealous Claiming: Locking Wrists & Finger-Feeding Dark Ganache",
            "prose": (
                "**Maëlys's Out-of-the-Ordinary Possessiveness (Tier 2):** With catlike territorial intensity, she loops both arms "
                "around Leo's elbow whenever another heroine steps close, feeding him Nanaimo-bar ganache from her fingertips "
                "and murmured commands that he feed her next."
            ),
        },
        {
            "tier": 3,
            "min_gain_kg": 23.0,
            "min_private_days": 11,
            "badge": "🐈‍⬛ Tier 3 Shameless Monopoly: Perched on Leo's Lap Like a Territorial Black Cat",
            "prose": (
                "**Maëlys's Out-of-the-Ordinary Possessiveness (Tier 3):** Casting off every shred of aloofness, she seats her lush, "
                "heavy pear-shaped hips squarely onto Leo's lap, fixes rival girls with an icy silver-gray 'back off' stare, and "
                "purrs contentedly as oblivious Leo feeds her truffles by hand."
            ),
        },
    ],
    "leonie": [
        {
            "tier": 1,
            "min_gain_kg": 5.0,
            "min_private_days": 5,
            "badge": "📋 Tier 1 Possessive Spark: Re-Routing Café Stanchions Around Leo",
            "prose": (
                "**Léonie's Out-of-the-Ordinary Possessiveness (Tier 1):** Abusing her Events Coordinator privileges, she moves "
                "velvet queue stanchions to funnel other girls away from Leo's espresso station while penciling herself into "
                "every single break on his shift sheet!"
            ),
        },
        {
            "tier": 2,
            "min_gain_kg": 13.0,
            "min_private_days": 8,
            "badge": "📋 Tier 2 Jealous Claiming: Body-Blocking Rivals & 'Hands-Free' Hand-Feeding",
            "prose": (
                "**Léonie's Out-of-the-Ordinary Possessiveness (Tier 2):** Claiming her hands are 'too busy typing event memos,' "
                "she crowds right against Leo's side, briskly waves rival girls away as 'unscheduled walk-ins,' and blushes "
                "crimson while ordering Leo to hand-feed her warm pastries."
            ),
        },
        {
            "tier": 3,
            "min_gain_kg": 24.0,
            "min_private_days": 12,
            "badge": "📋 Tier 3 Shameless Monopoly: Pinning Leo in the Booth Under 'Executive Priority'",
            "prose": (
                "**Léonie's Out-of-the-Ordinary Possessiveness (Tier 3):** Completely abandoning professional decorum, she wedges "
                "Leo into the booth corner beneath her heavy, blazer-straining curves—or sits right across his lap with her tablet—"
                "declaring him '100% booked under executive exclusivity' while demanding hand-fed tarts!"
            ),
        },
    ],
    "yselle": [
        {
            "tier": 1,
            "min_gain_kg": 5.5,
            "min_private_days": 6,
            "badge": "⚖️ Tier 1 Possessive Spark: Ruling Rival Girls 'Out of Order' at Leo's Counter",
            "prose": (
                "**Yselle's Out-of-the-Ordinary Possessiveness (Tier 1):** Utterly out of character for the dignified Debate "
                "President, she pulls rank to rule other girls' conversations with Leo 'out of order' and monopolizes his counter "
                "under transparently invented 'constitutional nutrition briefings.'"
            ),
        },
        {
            "tier": 2,
            "min_gain_kg": 14.0,
            "min_private_days": 10,
            "badge": "⚖️ Tier 2 Jealous Claiming: Gripping His Collar & Demanding Clean-Glove Hand-Feeding",
            "prose": (
                "**Yselle's Out-of-the-Ordinary Possessiveness (Tier 2):** Insisting she 'cannot get pastry glaze on her debate "
                "manuscripts,' she tugs Leo close by his apron strap, blocks rivals with an imperious violet glare, and makes "
                "him hand-feed her mascarpone tarts while blushing to her hairline."
            ),
        },
        {
            "tier": 3,
            "min_gain_kg": 26.0,
            "min_private_days": 14,
            "badge": "⚖️ Tier 3 Shameless Monopoly: Regally Seated Across Leo's Lap Holding Court",
            "prose": (
                "**Yselle's Out-of-the-Ordinary Possessiveness (Tier 3):** Shattering her austere campus image completely, she "
                "seats her tall, lushly curved figure regally across Leo's lap as if it were the presidential throne, cross-examining "
                "any rival who dares come close while making oblivious Leo spoon-feed her dessert!"
            ),
        },
    ],
}


def get_heroine_possessive_quirk(
    cid: str,
    true_gain_kg: float,
    stage: int,
    private_days: int,
    slot_idx: int = 0,
    location_id: str = "gilded_finch",
) -> Optional[Dict[str, Any]]:
    """
    Returns each girl's escalating out-of-the-ordinary jealous/romantic possessiveness quirk
    triggered at individualized permanent weight thresholds (`true_gain_kg`) AND/OR `private_days` with Leo.
    """
    tiers = HEROINE_POSSESSIVE_TIERS.get(cid)
    if not tiers:
        return None

    matched: Optional[Dict[str, Any]] = None
    for t_spec in tiers:
        if float(true_gain_kg) >= float(t_spec["min_gain_kg"]) or int(private_days) >= int(t_spec["min_private_days"]):
            matched = t_spec
    if matched is None:
        return None

    by_weight = float(true_gain_kg) >= float(matched["min_gain_kg"])
    by_priv = int(private_days) >= int(matched["min_private_days"])
    if by_weight and by_priv:
        trigger_tag = f"+{true_gain_kg:.1f} kg & {private_days} private days"
    elif by_weight:
        trigger_tag = f"+{true_gain_kg:.1f} kg permanent gain"
    else:
        trigger_tag = f"{private_days} private days with Leo"

    return {
        "tier": matched["tier"],
        "badge": f"{matched['badge']} ({trigger_tag})",
        "trigger_tag": trigger_tag,
        "spotlight_prose": f"{matched['prose']} *(Unlocked via {trigger_tag}.)*",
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
            "quietly pops the straining top button of her tight skirt to give her plush belly room to breathe, sighing with cozy relief as the ribbed knit hugs her soft waist rolls"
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
        "micro_early": "stands in open space with easy athletic balance, her jacket hanging unzipped and relaxed",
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
            "shifts slowly on the open chair as her tailored waistband pinches deep into her plush midsection and the dark fabric stretches drum-tight across her fuller hips"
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
            "tucks her tablet down by her far hip as her structured jacket lapels refuse to meet across her fuller bust and her pencil skirt hugs every heavy curve of her hips with zero slack left"
        ),
    },
}


def get_wardrobe_category(
    location_id: str,
    week: int,
    day: int = 1,
    seed: int = 2026,
    cid: str = "delphine",
    slot_idx: int = 0,
) -> str:
    """Chooses which diversified outfit key a character wears in the current location/week/day/slot."""
    key, _, _ = select_character_outfit(cid, location_id, week, day=day, seed=seed, override="auto", slot_idx=slot_idx)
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



LOCATION_VISUAL_BACKDROPS: Dict[str, str] = {
    "gilded_finch": (
        "inside The Gilded Finch campus café — warm amber Edison-bulb lighting, dark mahogany counter, "
        "illuminated glass pastry display filled with croissants and tarts, plush leather booths, "
        "espresso steam curling in the air, and fogged café windows"
    ),
    "vauclair_alcove": (
        "inside The Vauclair Velvet Mezzanine (private after-close tasting parlor above the café) — "
        "deep plum velvet banquette cushions, flickering vanilla pillar candles, warm golden fairy-light bokeh "
        "draped along dark wood beams, crystal dessert plates, and intimate candlelit shadows"
    ),
    "vauclair_vip_suite": (
        "inside a private candlelit champagne salon — gilded mirrors, plush velvet seating, crystal glassware, "
        "soft warm chandelier glow, and rich evening shadows"
    ),
    "maple_harvest_market": (
        "at an outdoor Canadian autumn harvest market — string-lit timber bakery stalls, blazing crimson and "
        "gold maple foliage overhead, warm cider steam, and rustic wooden pastry tables"
    ),
    "campus_ice_rink": (
        "beside a lantern-lit Canadian outdoor campus skating loop — snow-dusted evergreens, glowing warm "
        "string lights, frosted wooden railings, crisp winter air, and a cozy cedar chalet glowing behind"
    ),
    "holiday_hearth_lounge": (
        "inside a grand Student Union hearth lounge — roaring stone fireplace, evergreen garlands with warm "
        "twinkle lights, deep velvet armchairs, and festive winter pastry trays"
    ),
    "cabane_a_sucre": (
        "at a rustic Quebecois cedar sugar shack (cabane à sucre) — snow-banked pine woods outside, "
        "steaming maple-sap kettles, warm lantern glow, and long pine tables laden with sugar pies"
    ),
    "founders_quad": (
        "outdoors in The Founders' Quadrangle — historic Gothic stone archways, cobblestone walkways, "
        "heritage Canadian maple trees, and soft natural daylight"
    ),
    "marlowe_hall": (
        "inside historic Marlowe Academic Hall — tiered oak lecture hall benches, tall arched windows, "
        "warm wood paneling, and soft academic daylight"
    ),
    "ashdown_library": (
        "inside Ashdown Library — towering dark-oak bookshelves, green-shaded brass reading lamps, "
        "warm study tables, and quiet golden afternoon light"
    ),
    "student_commons": (
        "inside Caldemere Student Commons — bright modern timber-and-glass student lounge, cozy booths, "
        "warm pendant lights, and lively campus backdrop"
    ),
    "lantern_dice": (
        "inside Lantern & Dice hobby shop — cozy warm pendant lighting, wooden shelves lined with painted "
        "fantasy miniature boxes, and felt-topped tabletop gaming tables"
    ),
    "valecourt_house": (
        "inside historic Valecourt House grand ballroom — crystal chandeliers casting warm golden light bokeh, "
        "arched Palladian windows, gilded moldings, polished parquet floor, and velvet banquet drapery in the background"
    ),
    "caldemere_grand_pavilion": (
        "inside the soaring glass-domed Caldemere Grand Ballroom & Botanical Conservatory — lush illuminated indoor "
        "orchids and palms, twinkling chandelier lights, arched ironwork glass ceiling, and polished marble floor"
    ),
    "ione_recovery_loft": (
        "inside Ione's private top-floor Cedar Sauna & Kinesiology Recovery Loft — warm aromatic red-cedar wood walls, "
        "softly steaming hydro-spa plunge pool in the background, plush athletic lounge daybeds, golden skylight sunbeams "
        "mixing with warm amber sconce bokeh, and a private recovery pastry-and-smoothie bar"
    ),
    "nessa_psych_parlor": (
        "inside Nessa's cozy tucked-away Psychology Tea Lounge & Sunroom — warm terracotta cushions, glowing amber reading lamps, "
        "sun-dappled indoor plants, oak bookshelves, and a private espresso-and-pastry side cart"
    ),
    "maelys_media_penthouse": (
        "inside Maëlys's private noir-velvet Screening & Media Suite — plush charcoal velvet lounge seating, moody warm sconce bokeh, "
        "framed vintage cinema posters, and a silver private pastry-and-espresso service tray"
    ),
    "elowen_art_atelier": (
        "inside Elowen's sunlit top-floor Art-History Studio & Loft — golden skylight beams, pastel oil canvases on wooden easels, "
        "a plush rose-velvet posing settee, and a private table of pastries and latte-art cups"
    ),
    "yselle_debate_chambers": (
        "inside Yselle's locked mahogany Debate President's Parlour — rich wood paneling, tufted oxblood leather chesterfield sofa, "
        "warm brass banker's lamps, and a private silver tea-and-pastry service"
    ),
    "leonie_events_suite": (
        "inside Léonie's locked top-floor Executive Events Suite & Tasting Lounge — arched conservatory windows, plush emerald velvet sofa, "
        "warm golden chandelier bokeh, and a full private bakery tasting cart"
    ),
}


# ===========================================================================
# VENICE AI — QWEN IMAGE 3 PRO NATURAL-LANGUAGE PROMPT ENGINE
# (Uncensored · 4.5K-Token / 10,000-Char Limit · Anti-Text/Anti-Photo Guard · Exact 2D Anime CG)
# ===========================================================================

VENICE_FLUX3_DEFAULT_NEGATIVE_PROMPT = (
    "photorealistic photograph, real human photo, live-action cosplay, skin pores, DSLR camera bokeh, "
    "3D CGI render, Unreal Engine, Blender 3D, semi-realistic 2.5D doll, western comic, oil painting, rough sketch, "
    "chibi, childlike proportions, character reference sheet, turnaround sheet, multiple views, split panels, "
    "infographic layout, diagram callouts, arrows, UI interface, text, letters, numbers, caption, label, "
    "watermark, logo, signature, speech bubble, bad anatomy, deformed hands, extra fingers, extra limbs, "
    "missing hands, missing fingers, disappearing hands, disappearing fingers, disappearing arms, missing arms, "
    "cut-off hands, hidden hands, hands behind back, amputated limbs, stump arms, fused fingers, "
    "hand tucked into skin, fingers sunken into skin, hand clipping into hip, hand merged into thigh or torso, "
    "skin pocket, flesh pocket, hand inside skin, arm clipping through body, "
    "skin bleeding through clothes, skin clipping through fabric, flesh-colored clothing patches, "
    "clothing merged into skin, painted-on bodypaint clothes, navel visible through opaque shirt, "
    "belly button showing through covered fabric, unexposed skin showing through shirt, accidental clothing cutouts, "
    "missing fabric patches, random holes in shirt, "
    "underwear outside clothes, underwear on top of clothing, panties over pants, panties over skirt, panties over shorts, "
    "panties outside dress, briefs worn over trousers, superhero underwear over pants, "
    "bra outside shirt, bra over shirt, bra over sweater, bra over blouse, bra over jacket, bra over dress, bra on top of clothes, "
    "lingerie worn over outer clothes, undergarments rendered outside outerwear, inverted clothing layers, "
    "external bra cups drawn over shirt or dress, panty seams drawn outside skirt or pants, garter straps outside pants or skirt, "
    "crying, tears, multiple people, crowd, from behind, back view, rear view, rear three-quarter angle, "
    "back turned, looking back over shoulder, dorsal spine view, flat 0-degree straight-on passport view, "
    "foreground table or counter blocking waist, arms crossed over stomach, blurry, low quality"
)

_QWEN3_CLEAN_PROPER_NOUNS: Tuple[Tuple[str, str], ...] = (
    ("Caldemere Psychology ", ""),
    ("Caldemere Kinesiology ", "athletic "),
    ("Caldemere's", "the campus's"),
    ("Caldemere", "varsity"),
    ("Valecourt House", "an ornate grand ballroom"),
    ("Valecourt", "heritage"),
    ("The Gilded Finch", "a warm wood-and-brass pastry cafe"),
    ("The Vauclair Velvet Mezzanine", "a private candlelit plum-velvet mezzanine lounge"),
    ("Vauclair", "velvet"),
    ("Delphine's", "a private"),
    ("Nessa's", "a cozy"),
    ("Ione's", "a private"),
    ("Maëlys's", "a private"),
    ("Elowen's", "a sunlit"),
    ("Yselle's", "a mahogany"),
    ("Léonie's", "an executive"),
    ("Leo's", "the viewer's"),
    ("Leo", "the viewer"),
    ("logo-waistband", "wide elastic-band"),
    ("athletic graphic tee", "athletic cotton tee"),
    ("graphic tee", "fitted cotton tee"),
    ("framed vintage cinema posters", "framed moody abstract art prints"),
    ("celestial star maps", "painted celestial constellation murals"),
    ("star charts", "astronomy notebooks"),
)

# Ground-truth identities matched 1-to-1 with CHARACTERS in rpg/data.py (exact age, height/stature, hair, eyes, skin)
_QWEN3_HEROINE_IDENTITY: Dict[str, str] = {
    "delphine": (
        "tall, graceful 21-year-old adult woman (170 cm / 5'7\" stature) with very long, glossy champagne-blonde hair flowing in soft waves down to her lower back, "
        "brilliant sapphire-blue anime eyes framed by long dark lashes, and luminous porcelain-fair skin"
    ),
    "nessa": (
        "21-year-old adult woman of medium height (165 cm / 5'5\" stature) with shoulder-length layered wavy warm chestnut-brown hair framing her face, "
        "expressive golden-amber anime eyes, and fair skin with warm peachy undertones"
    ),
    "ione": (
        "tall, athletic-framed 21-year-old adult woman (168 cm / 5'6\" stature) with short tousled chin-to-neck-length dark burgundy-crimson hair with sporty layered tips, "
        "bright emerald-green anime eyes, and lightly tanned sun-kissed skin"
    ),
    "maelys": (
        "poised, fine-boned 21-year-old adult woman (167 cm / 5'6\" stature) with sleek chin-length straight raven-black bobbed hair neatly tucked behind one ear, "
        "cool piercing silver-gray anime eyes, and smooth porcelain-pale skin"
    ),
    "elowen": (
        "petite 19-year-old adult woman (compact 163 cm / 5'4\" stature) with long softly curled pinkish-golden strawberry-blonde hair tied at the crown with a pastel-pink satin ribbon bow, "
        "large sparkling sky-blue anime eyes, and fair skin with rosy pink cheeks"
    ),
    "yselle": (
        "statuesque, tall 22-year-old adult woman (172 cm / 5'8\" stature with long legs and an elongated torso) with waist-length, center-parted, ruler-straight luminous silver-white hair, "
        "cool piercing violet-purple anime eyes, and porcelain-pale skin"
    ),
    "leonie": (
        "tall, briskly poised 21-year-old adult woman (169 cm / 5'6.5\" stature) with long dark emerald-green hair pulled tightly up into a crisp high ponytail cascading behind her shoulders, "
        "sharp golden-amber anime eyes, and lightly tanned skin"
    ),
}

# 18 fine-grained, slow-progression anatomical body-weight bands calibrated for Venice AI Qwen Image 3 Pro:
#   - Stage 0 (< 1.8 kg): Band 1 crisp baseline -> Band 2 at most a tiny loss of sharp surface definition (flat stomach, zero pooch).
#   - Stage 1 (1.8 - 4.5 kg): Band 3-4 lose ab/oblique definition with no huge tells -> Band 5 (3.6 - 4.5 kg) debuts a tiny lower-belly pooch.
#   - Stage 2 (4.5 - 8.0 kg): Band 6-8 gradually reveal soft curves more and more across lower tummy, waist taper, hips, and thighs.
#   - Stages 3-9 (8.0 - 50+ kg): Band 9-18 step smoothly through early chubby-curvy -> soft waist creases -> standing rolls -> plus-size plumpness.
_QWEN3_WEIGHT_BANDS: Tuple[Tuple[float, str, str, str, str], ...] = (
    (
        0.7,
        "Band 1/18 · Stage 0 Crisp Baseline (+0.0–0.7 kg)",
        "Stage 0 (Crisp Baseline): Sharp natural waist/collarbone definition completely intact; flat stomach and zero body-size change.",
        "a sleek, crisply defined jawline, slender neck, and delicate collarbone contour",
        "a trim, crisply defined baseline figure with slender upper arms, a taut flat waist and stomach with clean natural contour lines, and neat baseline curves",
    ),
    (
        1.8,
        "Band 2/18 · Late Stage 0 Trace Definition Loss (+0.7–1.8 kg)",
        "Stage 0 (Late End): Still completely trim and flat-stomached — at most a tiny trace of sharp abdominal surface definition has softened.",
        "a sleek defined jawline, slender neck, and clean collarbone line",
        "a trim baseline figure that remains slender through her arms, hips, and flat stomach, having lost only a tiny bit of razor-sharp surface definition along her lower abdomen and oblique line with zero pooch or rolls",
    ),
    (
        2.8,
        "Band 3/18 · Early Stage 1 Lost Core Definition (+1.8–2.8 kg)",
        "Early Stage 1: Crisp ab/oblique tone has smoothed out, but there are no huge tells yet — her stomach still reads nearly flat.",
        "a clean, youthful jawline and slender neck with no facial fullness",
        "a slim, healthy feminine build where crisp abdominal and oblique muscle definition has faded into a smooth, un-toned skin contour along her natural waist, without any obvious weight-gain tells, pooch, or limb thickening yet",
    ),
    (
        3.6,
        "Band 4/18 · Mid Stage 1 Smooth Un-Toned Waist (+2.8–3.6 kg)",
        "Mid Stage 1: Midsection definition is smoothly gone with a slightly gentler waist taper, still prior to any noticeable belly pooch.",
        "a clean, recognizable anime jawline with smooth natural cheeks",
        "a smooth, un-toned feminine silhouette where athletic core lines and hip-dip hollows have filled in flush and smooth with a subtly gentler inward waist taper, still reading slim-curvy with no prominent stomach projection",
    ),
    (
        4.5,
        "Band 5/18 · Late Stage 1 First Tiny Pooch (+3.6–4.5 kg)",
        "Late Stage 1: Having lost core definition, her first subtle tell finally appears — a tiny, gentle lower-belly pooch just below the navel.",
        "a clean anime jawline with the faintest healthy smoothness in her cheeks",
        "a slim-curvy feminine build with slender arms and completely lost abdominal definition, now showing her first subtle late-Stage-1 tell in side profile: a tiny, soft lower-belly pooch curving gently outward just below her navel while her upper waist stays trim",
    ),
    (
        5.7,
        "Band 6/18 · Early Stage 2 Emerging Soft Curves (+4.5–5.7 kg)",
        "Early Stage 2: Noticeably softer than slim baseline — visible rounded lower-tummy curve in profile, wider waist taper, fuller hips, and touching upper thighs.",
        "soft, gently rounded cheeks above a smooth anime jawline",
        "a visibly softer, emerging curvy-soft feminine figure noticeably fuller than a slim baseline build, with a clearly rounded soft lower-belly curve projecting forward in side profile, a wider un-toned waist taper, noticeably fuller hips, and soft upper thighs touching with no thigh gap",
    ),
    (
        6.9,
        "Band 7/18 · Mid Stage 2 Noticeably Softer Waist & Hips (+5.7–6.9 kg)",
        "Mid Stage 2: Clearly noticeable natural softness — wider softened waist, gentle lower-abdomen curve, softer upper arms, and full touching thighs.",
        "noticeably rounder, soft rosy cheeks above a smooth feminine jawline",
        "a clearly filled-out, noticeably soft-curvy feminine build where natural weight gain spreads across softly padded upper arms, a fuller bust, a visibly wider softened waist, a flat-sloped upper midriff easing into a soft lower-abdomen curve below the navel (never a protruding dome), and wider rounded hips with full thighs pressing smoothly together",
    ),
    (
        8.0,
        "Band 8/18 · Late Stage 2 Filled-Out Soft-Curvy (+6.9–8.0 kg)",
        "Late Stage 2: Distinctly filled-out soft-curvy build — wider waist, gentle hip-crest padding, soft lower-tummy layer, cushioned arms, and thick touching thighs.",
        "fuller, softly rounded rosy cheeks framing a smooth soft jawline",
        "a distinctly filled-out, soft-thick curvy build (+7 to 8 kg spread naturally over her frame) featuring softly cushioned upper arms, a fuller bust, a wider un-pinched waist with gentle hip-crest softness, a smooth flat-sloped upper stomach leading into a soft layer of lower-abdomen subcutaneous fullness (never a round ball belly), and wide rounded hips with thick touching thighs",
    ),
    (
        10.2,
        "Band 9/18 · Early Stage 3 Natural Mid-Size Soft-Curvy (+8.0–10.2 kg)",
        "Early Stage 3 (+8.0–10.2 kg / ~18–22.5 lbs): Natural mid-size thick-curvy distribution across hips, thighs, bust, arms, and wider soft waist — natural lower-tummy softness, zero pregnant-like dome.",
        "softly rounded rosy cheeks, a smooth gently filled lower jawline, and a softly cushioned neck and collarbone without sharp hollows",
        "a natural mid-size, thick-curvy soft feminine figure carrying +8 to 10.2 kg (~18 to 22 lbs) distributed evenly across her entire body rather than sticking out at the stomach: softly rounded shoulders, plump smooth upper arms and forearms, a full bust, a wider softly padded waist with gentle flank love-handles, a natural flat-sloped upper abdomen beneath her ribs transitioning into a soft, relaxed layer of lower-tummy subcutaneous fat below the navel (pliable and flat-sloped, never a spherical or pregnant-like bump), and wide curvy hips with thick soft thighs pressing smoothly together above softly filled calves",
    ),
    (
        12.5,
        "Band 10/18 · Late Stage 3 Soft Chubby-Curvy Mid-Size (+10.3–12.5 kg)",
        "Late Stage 3 (+10.3–12.5 kg / ~22.5–27.5 lbs): Cohesive soft chubby-curvy build spread across limbs, wide hips, flanks, and pliable subcutaneous tummy — zero pregnant dome.",
        "noticeably rounder rosy cheeks, a soft smooth under-jaw contour, and a plushly smoothed collarbone line",
        "a natural, cohesively soft chubby-curvy feminine figure carrying +10.3 to 12.5 kg (~23 to 27 lbs) spread evenly across limbs, hips, bust, and torso: plush rounded shoulders, thick soft upper arms and smooth forearms, a lush full bust, a wide pinchably soft waist with squeezable flank love-handles, and pliable gravity-settled subcutaneous tummy softness that stays smoothly sloped under the bust with soft lower-abdomen cushioning and a light crease when seated (never a taut round ball or pregnant-like dome), paired with broad rounded hips, thick touching thighs, and softly rounded calves",
    ),
    (
        15.2,
        "Band 11/18 · Early Stage 4 Visibly Chubby (+12.5–15.2 kg)",
        "Early Stage 4: Visibly chubby silhouette with rounder cheeks, cushioned arms, soft horizontal waist crease, and squeezable love-handles.",
        "plump rosy cheeks and a gentle soft under-chin cushion",
        "a visibly chubby, plushly curved feminine build with soft rounded shoulders and thick soft upper arms, a wide doughy-soft waist with a natural horizontal waist crease and squeezable flank love-handles, pliable gravity-relaxed subcutaneous belly fullness (soft and fleshy rather than a taut pregnant dome), and wide plush hips with thick thighs",
    ),
    (
        18.0,
        "Band 12/18 · Late Stage 4 Plush Chubby & Soft Waist Roll (+15.2–18.0 kg)",
        "Late Stage 4: Richly chubby figure with soft under-chin contour, emerging standing waist roll, plush flanks, and heavy-curvy hips.",
        "full plump rosy cheeks and a clear soft under-chin contour framing her anime face",
        "a richly chubby, plushly cushioned build with thick soft upper arms, a prominent doughy-soft round belly with a soft standing horizontal waist roll, plush flank love-handles, and wide hips with thick thighs pressing softly together",
    ),
    (
        21.5,
        "Band 13/18 · Early Stage 5 Softly Plump (+18.0–21.5 kg)",
        "Early Stage 5 (+18.0–21.5 kg): Cohesive softly plump 2D anime build — cute plump rosy cheeks, soft under-chin curve, full bust meeting upper belly, soft waist rolls, and proportionate soft forearms & calves.",
        "youthful cute 2D anime facial features with large expressive eyes, plump rosy cheeks, and a soft smooth under-chin cushion (completely free of wrinkles or aging)",
        "a harmoniously proportioned, softly plump 2D anime feminine figure (+18 to 21.5 kg) with crisp ink linework separating every soft curve: rounded shoulders, thick soft upper arms tapering naturally into softly plump forearms and wrists, a heavy full bust resting with a clean drawn underbust crease above her soft upper belly, plush horizontal waist and flank rolls, a soft gravity-settled lower belly whose rounded underside gently brushes her upper lap/thighs (pliable and fleshy, never a stiff balloon), wide cushioned hips, and thick plush thighs with a clear inner-thigh lineart seam above proportionately full calves",
    ),
    (
        25.0,
        "Band 14/18 · Late Stage 5 Plump & Cushioned Rolls (+21.5–25.0 kg)",
        "Late Stage 5 (+21.5–25.0 kg): Clearly plump plus-size 2D anime figure — plush waist rolls, soft double-chin cushion, heavy lower belly resting onto upper lap, and full matching arms & legs.",
        "youthful cute 2D anime features with expressive sparkling eyes, full round rosy cheeks, and a soft rounded under-chin contour",
        "a clearly plump, deeply cushioned plus-size 2D anime feminine build (+21.5 to 25 kg) with clean anatomical lineart separation: plush rounded shoulders, thick soft upper arms and proportionately plump forearms (clearly separated from her torso), a heavy voluptuous bust resting naturally against her upper belly along a distinct drawn crease, defined soft horizontal waist rolls and wide cushioned love-handles, a heavy doughy-soft lower belly draping gently onto her upper lap/front thighs with gravity, and broad plush hips with very thick touching thighs and full cushioned calves",
    ),
    (
        33.0,
        "Band 15/18 · Stage 6 Deeply Plump Plus-Size (+25.0–33.0 kg)",
        "Stage 6 (+25.0–33.0 kg): Deeply plump plus-size 2D anime silhouette — cute youthful round face, double-tiered soft waist rolls, heavy lap-resting belly fold, and thick plush limbs.",
        "a cute, youthful 2D anime face with bright expressive eyes, chubby rosy cheeks, and a soft cushioned double-chin contour without any facial aging",
        "a deeply plump, cohesive plus-size 2D anime feminine figure (+25 to 33 kg) where head, limbs, and torso stay in balanced anime proportion: broad cushioned shoulders, thick plush upper arms and soft full forearms with crisp arm-to-torso ink separation, a very heavy full bust resting along a clean underbust fold over her upper belly, smooth double-tiered horizontal waist and flank rolls, a heavy gravity-draped lower-belly fold resting warmly across her upper lap and front thighs, and wide plush hips with thick thighs (separated by a crisp inner-thigh line) and full soft calves",
    ),
    (
        41.0,
        "Band 16/18 · Stage 7 Heavily Voluptuous & Doughy-Soft (+33.0–41.0 kg)",
        "Stage 7 (+33.0–41.0 kg): Heavily voluptuous, doughy-soft plus-size 2D anime build — pillowy cheeks, stacked soft waist rolls, wide gravity-draped belly apron, and matching thick forearms & calves.",
        "a cute, youthful 2D anime face with expressive eyes, small delicate nose, full pillowy rosy cheeks, and a soft rounded double chin",
        "a heavily voluptuous, doughy-soft plus-size 2D anime feminine figure (+33 to 41 kg) drawn with clean cel-shaded contour lines separating every curve: wide softly padded shoulders, thick pillowy upper arms and full soft forearms/wrists clearly distinct from her sides, a massive heavy bust resting along a defined crease atop her upper abdomen, deep smooth double-tiered waist and hip rolls, a wide soft overhanging lower-belly apron draping naturally with gravity across her upper thighs, and expansive cushioned hips with very thick plush thighs and proportionately full knees and calves",
    ),
    (
        50.0,
        "Band 17/18 · Stage 8 Lavishly Heavy & Pillowy-Round (+41.0–50.0 kg)",
        "Stage 8 (+41.0–50.0 kg): Lavishly heavy, pillowy-round plus-size 2D anime figure — youthful anime face, multi-tiered soft torso rolls, broad lap-draping belly apron, and thick cushioned limbs.",
        "a cute, recognizable youthful 2D anime face with sparkling eyes, very full pillowy rosy cheeks, and a soft cushioned double chin (smooth poreless anime skin, zero wrinkles)",
        "a lavishly heavy, pillowy-round plus-size 2D anime feminine silhouette (+41 to 50 kg) maintaining clean 2D anime lineart boundaries throughout: broad plush shoulders, very thick doughy upper arms tapering smoothly into plump forearms and soft hands with five clear fingers, an expansive heavy bust resting cleanly atop her upper belly roll, deep smooth multi-tiered horizontal waist and flank rolls, a broad soft overhanging lower-belly apron resting deeply across her lap/upper thighs, and very wide plush hips with thick cushioned thighs (cleanly divided by an inner-thigh seam) and full soft lower legs",
    ),
    (
        999.0,
        "Band 18/18 · Stage 9+ Sumptuously Massive Plus-Size (+50.0+ kg)",
        "Stage 9+ (+50.0+ kg): Sumptuously massive, ultra-plump plus-size 2D anime figure — cute youthful anime face, deep stacked cel-shaded rolls, and cohesive full-body proportions.",
        "a cute, youthful 2D anime face with large expressive eyes, full pillowy rosy cheeks, and a soft cushioned double chin rendered in smooth poreless cel shading",
        "a sumptuously massive, ultra-plump plus-size 2D anime feminine figure (+50+ kg) rendered with clean, well-structured 2D anime ink contours so no limbs merge into her torso: wide deeply cushioned shoulders, very thick doughy-soft upper arms and plump forearms kept clearly distinct from her bust and sides, an ultra-full heavy bust resting along a crisp crease over her upper belly, deep smooth multi-tiered waist and flank rolls, a wide heavy gravity-draped belly apron resting deeply across her lap and thighs, and breathtakingly wide plush hips with massive soft thighs (cleanly separated by an inner-thigh line) and thick cushioned calves",
    ),
)


def _clean_for_qwen3(text: str) -> str:
    cleaned = (
        str(text or "")
        .replace("💥", "")
        .replace("🚨", "")
        .replace("🔴", "")
        .replace("🟠", "")
        .replace("🟡", "")
        .replace("🟢", "")
    )
    for raw_term, safe_term in _QWEN3_CLEAN_PROPER_NOUNS:
        cleaned = cleaned.replace(raw_term, safe_term)
    # Remove photographic camera/lens/bokeh cues that pull Qwen Image 3 Pro toward live-action/3D photography
    photo_swaps = (
        ("toward the camera", "toward the viewer"),
        ("across the camera", "across the frame"),
        ("face the lens", "face forward toward the viewer"),
        ("toward the lens", "toward the viewer"),
        ("fairy-light bokeh", "warm painted fairy-light glow"),
        ("light bokeh", "soft painted warm light"),
        ("sconce bokeh", "soft painted sconce glow"),
        ("chandelier bokeh", "warm painted chandelier glow"),
        ("bokeh", "soft painted light"),
    )
    for raw_p, safe_p in photo_swaps:
        cleaned = cleaned.replace(raw_p, safe_p)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


def _select_qwen3_weight_band(true_gain_kg: float) -> Tuple[str, str, str, str]:
    g = max(0.0, float(true_gain_kg))
    for max_kg, label, progress_note, face_desc, body_desc in _QWEN3_WEIGHT_BANDS:
        if g < max_kg:
            return label, progress_note, face_desc, body_desc
    _, label, progress_note, face_desc, body_desc = _QWEN3_WEIGHT_BANDS[-1]
    return label, progress_note, face_desc, body_desc


def _build_qwen3_regional_proportion_clause(
    cid: str,
    metrics: Dict[str, Any],
    gain_kg: float,
    bvg: str,
) -> str:
    """
    Translates each heroine's exact `build_archetype` across slow, realistic stage tiers so Stage 0 only loses
    a tiny bit of definition, Stage 1 softens core definition before getting a tiny pooch at the late end,
    Stage 2 gradually reveals build-specific curves more and more, and Stages 3+ scale smoothly.
    """
    if bvg == "bloat_only" and gain_kg < 0.7:
        gain_kg = 0.0

    if gain_kg < 0.7:
        baseline_map = {
            "delphine": "She retains her crisp baseline voluptuous hourglass proportions with a naturally full bust, taut defined narrow waist, flat midriff, and balanced curvy hips.",
            "nessa": "She retains her crisp baseline softly curvy proportions with a medium-full bust, clean defined natural waist, flat stomach, and neat rounded hips.",
            "ione": "She retains her crisp athletic hourglass definition with toned shoulders, visible firm abdominal and oblique tone, a flat taut waist, and strong athletic thighs.",
            "maelys": "She retains her slender fine-boned pear baseline with delicate narrow shoulders, modest bust, crisp narrow upper waist, flat abdomen, and sleek curved hips.",
            "elowen": "She retains her petite top-curvy baseline with a naturally full bust, crisp narrow waist indentation, flat tummy, and neat softly rounded hips.",
            "yselle": "She retains her tall 172 cm statuesque baseline with a poised bust, crisply defined long waist, flat abdomen, and long sleek hips and legs.",
            "leonie": "She retains her crisp executive athletic baseline with a balanced full bust, firm defined waist, flat midriff, and toned hips and legs.",
        }
        return baseline_map.get(cid, "She retains her crisp, defined baseline feminine proportions with a flat stomach.")

    if gain_kg < 1.8:
        s0_late_map = {
            "delphine": "Her hourglass waist and flat stomach remain completely trim at baseline size, losing only a faint trace of sharp oblique definition while keeping her narrow waist pinch.",
            "nessa": "Her relaxed curvy frame stays at baseline size with a flat stomach, showing at most a tiny softening of sharp lower-abdominal surface definition.",
            "ione": "Her fit athletic frame stays lean and flat-stomached, losing only the sharpest edge of six-pack ab etching while keeping firm athletic tone everywhere else.",
            "maelys": "Her slender pear frame stays trim and flat-stomached, with only a faint trace of sharp hip-bone and lower-ab surface definition smoothing slightly.",
            "elowen": "Her petite top-curvy frame stays trim and flat-tummied, losing only a tiny bit of sharp ribcage-to-waist surface definition.",
            "yselle": "Her tall statuesque frame remains sleek and flat-stomached, with only a tiny trace of sharp abdominal line definition softening along her long torso.",
            "leonie": "Her toned executive frame remains trim and flat-stomached, losing only a faint trace of sharp oblique edge along her waist.",
        }
        return s0_late_map.get(cid, "Her frame stays at baseline size, losing at most a tiny bit of sharp abdominal definition.")

    if gain_kg < 3.6:
        s1_early_map = {
            "delphine": "Her hourglass figure has lost crisp abdominal definition for a velvety-smooth midriff and subtly fuller bust/hip contour, though her narrow waist still shows no obvious belly pooch yet.",
            "nessa": "Her midsection has lost its firm definition into a smooth, relaxed un-toned waist with lightly smoothed hip dips, without any prominent tummy pooch or obvious tells yet.",
            "ione": "Her visible ab lines have faded into a smooth, un-toned athletic core with slightly fuller quad/glute curves, though her stomach still looks nearly flat without huge tells yet.",
            "maelys": "Her slender upper waist has lost sharp bone/muscle definition while a subtle, smooth layer fills in her lower hip curve, still without an obvious tummy pooch yet.",
            "elowen": "Her petite torso has lost sharp waist tone into a soft, smooth un-toned midriff beneath her full bust, with no huge weight-gain tells yet.",
            "yselle": "Her long statuesque midsection has lost crisp abdominal definition into a smooth satin-like contour with subtly smoother thighs, still free of obvious tells.",
            "leonie": "Her toned core has lost sharp oblique definition into a smoother, slightly thicker executive waist line, though no obvious belly pooch stands out yet.",
        }
        return s1_early_map.get(cid, "She has lost crisp midriff definition into a smooth un-toned waist without obvious weight-gain tells yet.")

    if gain_kg < 4.5:
        s1_late_map = {
            "delphine": "While her hourglass waist stays clearly narrower than her full bust and hips, lost core definition now culminates in a tiny, subtle lower-belly pooch just below her navel.",
            "nessa": "At the late end of Stage 1, her smooth un-toned waist now shows a tiny, soft lower-belly pooch below her navel alongside slightly softer hips.",
            "ione": "With her athletic ab definition smoothed away, the late end of Stage 1 shows a tiny, cute lower-belly pooch below her navel above strong, slightly fuller thighs.",
            "maelys": "Keeping narrow shoulders and a modest bust, her late-Stage-1 softening shows as a tiny lower-belly pooch paired with a gentle early smoothing along her pear-shaped lower hips.",
            "elowen": "On her petite top-curvy frame, late Stage 1 brings a fuller-looking bust and a tiny, soft lower-tummy pooch curving subtly below her navel.",
            "yselle": "Along her tall frame, late Stage 1 replaces sharp waist definition with a tiny, understated lower-belly pooch and subtly fuller outer hip curves.",
            "leonie": "Her high-stress torso gain shows its first subtle late-Stage-1 tell as a tiny lower-belly pooch and slightly less pinched natural waist.",
        }
        return s1_late_map.get(cid, "Having lost midriff definition, she now shows a tiny, subtle lower-belly pooch just below her navel.")

    if gain_kg < 8.0:
        s2_tier = 2 if gain_kg >= 6.9 else (1 if gain_kg >= 5.7 else 0)
        s2_map = {
            "delphine": (
                "At late Stage 2 her voluptuous hourglass gain shows naturally across a lush fuller bust, wider curvy hips, thick touching thighs, a wider softened hourglass waist, and a soft lower-abdomen subcutaneous curve below the navel."
                if s2_tier == 2 else (
                    "At mid Stage 2 her hourglass curves look visibly thicker and softer with a fuller bust, wider rounded hips, touching upper thighs, a thicker waist taper, and gentle soft lower-tummy padding."
                    if s2_tier == 1 else
                    "Entering Stage 2, her hourglass figure looks noticeably softer than baseline with a plumper bust, wider hip flare, touching upper thighs, and a gentle soft lower-tummy curve."
                )
            ),
            "nessa": (
                "At late Stage 2 her cozy weight gain spreads naturally across cushioned upper arms, a wider soft waist with gentle flank padding, soft lower-tummy subcutaneous fullness, and wide rounded hips and touching thighs."
                if s2_tier == 2 else (
                    "At mid Stage 2 her gain is clearly visible across a noticeably wider softened waist, gentle lower-abdomen softness, and fuller rounded hips and touching thighs."
                    if s2_tier == 1 else
                    "Entering Stage 2, her soft weight gain becomes noticeable in a gentle lower-abdomen curve, a wider waist taper, and visibly fuller hips and touching upper thighs."
                )
            ),
            "ione": (
                "At late Stage 2 her softened athletic frame looks naturally thick-curvy through wide hips, thick thighs and glutes pressing together, softer upper arms, and a wider un-toned waist with soft lower-abdomen padding."
                if s2_tier == 2 else (
                    "At mid Stage 2 her athletic lower body and core show natural soft gain across thick full thighs without a thigh gap, rounder hips, and a wider softened waist."
                    if s2_tier == 1 else
                    "Entering Stage 2, her athletic frame shows noticeable soft weight gain across thicker touching thighs, fuller glutes and hips, and a soft lower-abdomen curve."
                )
            ),
            "maelys": (
                "At late Stage 2 her pear-shaped gain shows naturally—keeping narrower shoulders while wide rounded hips, thick touching thighs, and soft lower-abdomen subcutaneous padding stand out clearly."
                if s2_tier == 2 else (
                    "At mid Stage 2 her bottom-heavy pear softness is clearly visible in wide rounded lower hips, thick touching upper thighs, and a gentle soft lower-tummy layer."
                    if s2_tier == 1 else
                    "Entering Stage 2, her pear-shaped build shows noticeable soft gain across visibly wider rounded hips, fuller touching thighs, and a gentle soft lower-belly curve."
                )
            ),
            "elowen": (
                "At late Stage 2 her petite top-curvy frame looks naturally soft-curvy with a heavy lush bust, softly cushioned upper arms, a wider soft waist with gentle lower-tummy softness, and full touching thighs."
                if s2_tier == 2 else (
                    "At mid Stage 2 her compact petite figure shows natural soft fullness in a large full bust, softer upper arms, a wider waist, and fuller hips and thighs."
                    if s2_tier == 1 else
                    "Entering Stage 2, her petite top-curvy frame visibly fills out with a noticeably fuller bust, wider softened waist, and gentle lower-tummy softness."
                )
            ),
            "yselle": (
                "At late Stage 2 her tall 172 cm frame displays natural soft curves across wide regal hips, thick touching thighs, a fuller bust, and a wider softened waist with gentle lower-abdomen padding."
                if s2_tier == 2 else (
                    "At mid Stage 2 her statuesque build shows natural soft fullness across wider hips, full thighs pressing smoothly together, and a thicker un-toned waist."
                    if s2_tier == 1 else
                    "Entering Stage 2, her tall frame shows noticeable emerging softness in visibly wider hips, touching upper thighs, and a gentle soft lower-abdomen curve."
                )
            ),
            "leonie": (
                "At late Stage 2 her torso-and-hip gain looks naturally soft-thick across a heavy full bust, a wider softened waist with gentle flank padding, soft lower-abdomen fullness, and curvy hips and touching thighs."
                if s2_tier == 2 else (
                    "At mid Stage 2 her executive gain stands out naturally in a fuller bust, a visibly wider un-toned waist, gentle lower-tummy softness, and fuller hips."
                    if s2_tier == 1 else
                    "Entering Stage 2, her gain becomes clearly visible in a noticeably wider waist taper, fuller bust, and gentle soft lower-tummy padding."
                )
            ),
        }
        return s2_map.get(cid, "Across Stage 2, her wider softened waist, gentle lower-tummy softness, and fuller hips and touching thighs become clearly visible.")

    if gain_kg < 12.5:
        late_s3 = gain_kg >= 10.2
        s3_map = {
            "delphine": (
                "At +10.3 to 12.5 kg (late Stage 3), her weight distributes naturally across a plush mid-size hourglass frame: rounder cheeks, softly cushioned shoulders and plump upper arms, a lush heavy bust, a wider soft hourglass waist with squeezable hip-crest love-handles, a smooth flat-sloped upper midriff easing into soft, pliable lower-tummy subcutaneous padding (never a forward-jutting pregnant dome), and wide rounded hips with thick touching thighs and soft calves."
                if late_s3 else
                "At +8.0 to 10.2 kg (early Stage 3), her weight distributes naturally across a thick-curvy hourglass build: gently rounded cheeks, smooth cushioned shoulders and upper arms, a full heavy bust, a wider softly padded hourglass waist, a flat-sloped upper stomach leading into soft lower-abdomen subcutaneous fullness below the navel (never a spherical bump), and wide curvy hips with thick touching thighs and softly filled calves."
            ),
            "nessa": (
                "At +10.3 to 12.5 kg (late Stage 3), her cozy chubby-curvy weight spreads naturally everywhere: round rosy cheeks, soft cushioned upper arms and forearms, a full soft bust, a wide pinchably soft waist and flanks (love-handles) with pliable, gravity-relaxed subcutaneous tummy softness (sloped smoothly under the bust rather than sticking out like a pregnant ball), and broad cozy hips with thick soft thighs pressing together."
                if late_s3 else
                "At +8.0 to 10.2 kg (early Stage 3), her natural mid-size softness spreads evenly across her frame: softly rounded cheeks, smooth plump upper arms, a fuller bust, a wider soft waist with gentle flank love-handle padding and relaxed lower-tummy subcutaneous softness (never a high protruding dome), and wide rounded hips with thick touching thighs."
            ),
            "ione": (
                "At +10.3 to 12.5 kg (late Stage 3), her softened athletic frame carries natural mid-size-plus thickness from shoulders to calves: rounder cheeks, broad cushioned shoulders and plump arms, a full bust, a wide soft torso with lateral flank padding and a relaxed layer of subcutaneous tummy softness (flat-sloped under the ribs, never a spherical belly bump), and thick, plushly rounded hips, glutes, thighs, and calves."
                if late_s3 else
                "At +8.0 to 10.2 kg (early Stage 3), her athletic build carries natural thick-curvy weight evenly: smooth rounded cheeks, softly padded shoulders and upper arms, a full bust, a wider un-toned soft waist with gentle lower-abdomen subcutaneous padding (never a protruding dome), and wide hips with thick soft touching thighs and shapely filled calves."
            ),
            "maelys": (
                "At +10.3 to 12.5 kg (late Stage 3), her pear-shaped chubby-curvy gain stays completely natural: softened cheeks, smooth gently padded shoulders and upper arms (never bony), a softly filled-out medium bust, a wider soft waist and flanks with pliable lower-abdomen subcutaneous softness (sloped flat under the ribs, never a pregnant-like bump), and extra-wide plush pear hips with thick touching thighs and soft calves."
                if late_s3 else
                "At +8.0 to 10.2 kg (early Stage 3), her pear-shaped build distributes weight naturally: smooth cheeks, softly filled shoulders and upper arms, a gently fuller bust, a wider soft waist with gentle lower-tummy subcutaneous padding below the navel, and wide cushioned pear hips with thick touching thighs."
            ),
            "elowen": (
                "At +10.3 to 12.5 kg (late Stage 3), her petite 163 cm frame carries natural, evenly spread chubby-curvy softness: plump rosy cheeks, short cushioned upper arms and soft forearms, a very full heavy bust, a wide soft waist and flanks with a soft, pliable subcutaneous tummy layer (relaxed and natural rather than a stiff pregnant dome), and rounded hips with thick touching thighs and calves."
                if late_s3 else
                "At +8.0 to 10.2 kg (early Stage 3), her petite frame carries natural thick-curvy softness everywhere: round rosy cheeks, softly plump shoulders and upper arms, a large full bust, a wider soft waist with gentle lower-abdomen subcutaneous softness under her bust, and soft wide hips with thick touching thighs."
            ),
            "yselle": (
                "At +10.3 to 12.5 kg (late Stage 3), her tall 172 cm build distributes those ~25 lbs smoothly and naturally from head to calf: rounder cheeks, softly cushioned shoulders and plump arms, a full bust, a wider soft long waist with flank padding and pliable lower-tummy subcutaneous fullness (never a jutting pregnant-like dome), and broad regal hips with thick touching thighs and softly filled calves."
                if late_s3 else
                "At +8.0 to 10.2 kg (early Stage 3), her tall 172 cm frame carries natural mid-size thick-curvy proportions across every region: smooth rounded cheeks, softly padded shoulders and upper arms, a fuller bust, a wider soft long waist with gentle lower-abdomen softness, and wide rounded hips with thick touching thighs."
            ),
            "leonie": (
                "At +10.3 to 12.5 kg (late Stage 3), her executive build distributes weight naturally across torso and limbs: rounder cheeks, softly padded shoulders and plump upper arms, a heavy full bust, a wide cushioned waist and soft flank love-handles with pliable subcutaneous tummy fullness (sloped under the ribs, never a spherical maternity bump), and wide curvy hips with thick touching thighs and soft calves."
                if late_s3 else
                "At +8.0 to 10.2 kg (early Stage 3), her frame carries natural mid-size softness across every part: smooth rounded cheeks, softly cushioned upper arms, a noticeably full bust, a wider soft waist with gentle flank padding and natural lower-abdomen softness, and filled-out curvy hips and thick touching thighs."
            ),
        }
        return s3_map.get(
            cid,
            "Her +8 to 12.5 kg of weight distributes naturally across cheeks, plump arms, full bust, wider soft waist and flanks, wide hips, and thick touching thighs—with soft, natural subcutaneous lower-tummy padding and zero pregnant-like dome.",
        )

    if gain_kg < 18.0:
        # Stage 4 (+12.5-18.0 kg): Visibly chubby head-to-calf proportions
        late_s4 = gain_kg >= 15.2
        roll_note = "a soft standing horizontal waist roll" if late_s4 else "a soft horizontal waist crease"
        s4_map = {
            "delphine": f"At Stage 4 her chubby-hourglass proportions stay balanced everywhere: plump cheeks, thick soft upper arms and smooth forearms, a large lush bust, {roll_note} with plush flank love-handles, pliable doughy-soft belly fullness, and wide lush hips with thick thighs and soft calves.",
            "nessa": f"At Stage 4 her cozy chubby figure is evenly cushioned head to calf: plump cheeks, thick soft arms, a fuller soft bust, {roll_note} with squeezable love-handles and a doughy-soft tummy, and broad plush hips with thick thighs and calves.",
            "ione": f"At Stage 4 her chubby ex-athletic build carries balanced fullness everywhere: plump cheeks, cushioned shoulders and thick soft arms, a full shapely bust, {roll_note} across a wide chubby midsection, and very thick plush thighs, glutes, hips, and calves.",
            "maelys": f"At Stage 4 her bottom-heavy pear build stays naturally proportional: rounder cheeks, softly plump shoulders and upper arms (never thin), a gently fuller bust, {roll_note} and a soft rounded lower belly, and extra-wide chubby pear hips with very thick soft thighs and calves.",
            "elowen": f"At Stage 4 her petite top-curvy build carries cohesive chubby roundness: plump rosy cheeks, short thick soft arms, a lush heavy bust, {roll_note} and a doughy round cherub tummy, and wide soft hips with thick thighs and calves.",
            "yselle": f"At Stage 4 her tall 172 cm frame distributes chubby fullness smoothly from head to calf: plump cheeks, cushioned shoulders and thick soft arms, a fuller bust, {roll_note} along her wide soft torso, and broad chubby-curvy hips with thick thighs and soft calves.",
            "leonie": f"At Stage 4 her torso-and-hip chubby build stays cohesive across limbs and core: plump cheeks, thick soft arms, a heavy bust, {roll_note} with prominent flank padding and doughy belly fullness, and wide curvy hips with thick thighs and soft calves.",
        }
        return s4_map.get(cid, f"Her Stage-4 chubby fullness distributes evenly across plump arms, full bust, {roll_note}, wide hips, and thick thighs and calves.")

    # Stages 5 through 9+ (+18.0 to +50.0+ kg): Granular 4-tier plus-size anime regional scaling with strict forearm/calf balance
    ps_tier = 3 if gain_kg >= 41.0 else (2 if gain_kg >= 33.0 else (1 if gain_kg >= 25.0 else 0))
    limb_sync = (
        "keeping her forearms, wrists, knees, and calves proportionately plump and cushioned in clean 2D anime lineart so limbs never look thin or merge into her torso"
    )
    if cid == "maelys":
        tiers = (
            "softly plump shoulders and upper arms, a fuller rounded bust, soft horizontal waist rolls, and extra-wide plush pear hips, heavy glutes, a soft lower belly brushing her lap, and very thick plush thighs",
            "thick plush shoulders and arms, a full heavy bust resting over her upper belly, double-tiered soft waist rolls, and deeply cushioned wide pear hips with a heavy lap-resting lower belly and massive soft thighs",
            "broad doughy-soft shoulders and thick arms, a heavy full bust, stacked soft waist rolls, and sweeping wide plus-size pear hips, heavy thighs, and a wide soft overhanging lower-belly apron",
            "deeply cushioned shoulders and very thick doughy arms, a large heavy bust, deep multi-tiered waist rolls, and monumentally wide plush pear hips and thighs beneath a broad gravity-draped belly apron",
        )
        return f"Her plus-size pear distribution keeps her upper frame slightly narrower than her lower body yet fully cushioned with {tiers[ps_tier]}, {limb_sync}."
    if cid == "ione":
        tiers = (
            "broad cushioned shoulders and thick soft arms, a full heavy chest meeting her upper belly, plush waist rolls, and massive powerful-turned-plush thighs, wide hips, and full glutes",
            "broad plush shoulders and thick arms, a heavy bust resting on her upper abdomen, double-tiered soft waist rolls, a lap-resting lower-belly fold, and deeply cushioned plus-size hips, glutes, and thighs",
            "wide doughy-soft shoulders and thick pillowy arms, a massive bust, deep double-tiered torso rolls, a wide draping belly apron, and expansive plush thighs and hips",
            "expansive cushioned shoulders and very thick doughy arms, an ultra-heavy bust, multi-tiered stacked waist rolls, a broad lap-draping belly apron, and monumentally thick plush thighs and hips",
        )
        return f"Her plus-size lower-body-dominant build pairs {tiers[ps_tier]}, {limb_sync}."
    if cid == "elowen":
        tiers = (
            "short thick cushioned arms, a very large lush bust resting against her upper belly, soft waist rolls, and a round plump cherub belly brushing her upper lap above wide soft hips and thick thighs",
            "thick plush arms, a massive heavy bust resting on her upper belly, double-tiered soft waist rolls, and a heavy round lower-belly fold resting across her lap above wide plush hips and thick thighs",
            "thick pillowy arms, an ultra-lush heavy bust, deep stacked waist rolls, and a wide doughy overhanging belly apron draping over compact wide hips and thick plush thighs",
            "very thick doughy-soft arms, a sumptuously massive bust, deep multi-tiered torso rolls, and a broad pillowy belly apron draping deeply across her lap above wide cushioned hips and thighs",
        )
        return f"On her compact 163 cm petite frame, her top-curvy plus-size proportions feature {tiers[ps_tier]}, {limb_sync}."
    if cid == "delphine":
        tiers = (
            "thick plush arms, a large voluptuous bust meeting her upper belly, a deeply cushioned yet curve-indented hourglass waist with soft horizontal rolls, a rounded belly brushing her lap, and wide plush hips and thick thighs",
            "thick cushioned arms, a massive voluptuous bust resting on her upper abdomen, double-tiered soft hourglass waist and flank rolls, a heavy lap-resting belly fold, and wide lush plus-size hips and thighs",
            "broad pillowy arms, an expansive voluptuous bust, deep double-tiered waist rolls framing a heavy voluptuous hourglass silhouette, a wide overhanging belly fold, and broad plush hips and thighs",
            "very thick doughy arms, a sumptuously massive bust, deep multi-tiered waist and flank rolls, a broad gravity-draped belly apron, and breathtakingly wide voluptuous plus-size hips and thighs",
        )
        return f"Her plus-size voluptuous hourglass distribution features {tiers[ps_tier]}, {limb_sync}."
    if cid == "nessa":
        tiers = (
            "thick soft arms, a large full bust resting against her upper belly, plush waist rolls and deep squeezable love-handles, a soft heavy belly brushing her lap, and wide cozy hips and thick thighs",
            "thick plush arms, a heavy full bust, double-tiered soft waist rolls and wide cushioned flanks, a heavy round lower-belly fold resting on her lap, and broad plush hips and thighs",
            "broad pillowy arms, a very large soft bust, deep stacked waist and flank rolls, a wide doughy overhanging belly apron, and expansive cozy hips and thick thighs",
            "very thick doughy arms, a massive soft bust, deep multi-tiered waist and love-handle rolls, a broad pillowy belly apron resting deeply across her lap, and wide cushioned hips and thighs",
        )
        return f"Her cozy midsection-and-hip plus-size distribution features {tiers[ps_tier]}, {limb_sync}."
    if cid == "yselle":
        tiers = (
            "cushioned shoulders and thick soft arms, a large full bust meeting her upper belly, soft waist rolls along her tall 172 cm torso, a heavy soft belly brushing her lap, and broad regal hips and thick thighs",
            "broad plush shoulders and thick arms, a heavy bust, double-tiered soft horizontal torso rolls, a heavy lap-resting lower-belly fold, and wide cushioned plus-size hips and thick thighs",
            "wide pillowy shoulders and thick doughy arms, a very large bust, deep stacked torso rolls along her tall frame, a wide overhanging belly fold, and expansive plush hips and thighs",
            "expansive cushioned shoulders and very thick doughy arms, a massive bust, deep multi-tiered waist rolls, a broad gravity-draped belly apron, and monumentally wide regal plus-size hips and thighs",
        )
        return f"Along her tall 172 cm statuesque plus-size frame, her weight distributes into {tiers[ps_tier]}, {limb_sync}."
    if cid == "leonie":
        tiers = (
            "thick cushioned arms, a heavy full bust meeting her upper belly, a wide plushly rolled waist and cushioned flanks, a heavy rounded belly brushing her lap, and wide curvy hips and thick thighs",
            "thick plush arms, a very heavy bust resting on her upper abdomen, double-tiered waist and flank rolls, a heavy lap-resting belly fold, and broad cushioned hips and thick thighs",
            "broad pillowy arms, a massive bust, deep stacked torso and flank rolls, a wide overhanging lower-belly apron, and wide plush hips and thick thighs",
            "very thick doughy arms, an expansive heavy bust, deep multi-tiered torso rolls, a broad pillowy belly apron resting deeply over her lap, and wide cushioned plus-size hips and thighs",
        )
        return f"Her torso-and-hip executive plus-size build features {tiers[ps_tier]}, {limb_sync}."
    return f"Her plus-size curves distribute harmoniously across thick cushioned arms, heavy bust, smooth horizontal waist rolls, gravity-draped soft belly, wide hips, and thick thighs, {limb_sync}."


def _is_one_piece_without_waistband(outfit_low: str) -> bool:
    """
    Detects one-piece dresses, gowns, slips, bodysuits, teddies, chemises, babydolls, and rompers that have no separate
    skirt/trouser waistband, preventing hallucinated two-piece waistbands or contradictory 'waistband overhang' prose.
    """
    two_piece_bottoms = (
        "skirt", "mini-skirt", "midi-skirt", "maxi skirt", "skort", "jeans", "denim",
        "trousers", "slacks", "chinos", "culottes", "pants", "leggings", "joggers",
        "shorts", "boyshorts", "tap-short", "tap shorts", "breeches", "garter belt", "waist-cincher", "micro-sarong",
    )
    if any(b in outfit_low for b in two_piece_bottoms):
        return False
    one_piece_cues = (
        "gown", "dress", "ballgown", "micro-dress", "shirtdress", "sundress", "nightdress",
        "chemise", "micro-chemise", "babydoll", "teddy", "bodysuit",
        "micro-slip", "boudoir slip", "lounge slip", "short slip",
        "torsolette", "jumpsuit", "romper", "mini-romper", "pinafore", "sheath",
    )
    return any(c in outfit_low for c in one_piece_cues)


def _outfit_already_exposes_bra_or_lingerie(outfit_low: str, outfit_key: str) -> bool:
    """
    Prevents injecting a second conflicting underwear bra description when the selected outfit
    itself is already boudoir lingerie or already specifies an exposed bra/bralette/bustier/teddy.
    """
    if outfit_key.startswith("after_close_") or "_private_" in outfit_key:
        if any(
            t in outfit_low
            for t in (
                "bra", "bralette", "balconette", "demi-bra", "bustier", "teddy", "bodysuit",
                "chemise", "babydoll", "torsolette", "bandeau", "corset", "peignoir", "lingerie", "garter", "micro-slip", "boudoir slip",
            )
        ):
            return True
    if outfit_key.startswith("after_close_"):
        return True
    exposed_lingerie_terms = (
        "bra,", "bra ", "bralette", "balconette", "demi-bra", "bustier", "teddy", "bodysuit",
        "chemise", "babydoll", "torsolette", "bandeau", "corset", "peignoir", "lingerie", "garter",
    )
    return any(t in outfit_low for t in exposed_lingerie_terms)


def _normalize_outfit_for_qwen3_fit(raw_outfit: str, sev: int, gain_kg: float, bloat_cm: float) -> str:
    """
    Removes obstructing held-prop clauses and resolves conflicting 'oversized/baggy/neatly tucked/buttoned to the collar'
    wording when the garment is actually strained (Tier 2-3) or broken open (Tier 4), while strictly preserving
    open/parted outer robes, peignoirs, shrugs, and cowl necklines 1-for-1.
    """
    txt = _clean_for_qwen3(raw_outfit)
    # Strip trailing prop clauses that contradict unobstructed hands-clear posture
    txt = re.sub(r",?\s*tablet tucked under one arm", "", txt, flags=re.IGNORECASE)
    txt = re.sub(r",?\s*and an overstuffed canvas backpack", "", txt, flags=re.IGNORECASE)
    txt = re.sub(r"\s+with an event radio clipped to her lapel", "", txt, flags=re.IGNORECASE)

    # Protect intentional parted/open outer robe & cowl-neck constructions before applying tight-fit swaps
    protected_tokens = (
        ("belted loosely over", "__PARTED_BELTED_OVER__"),
        ("draped loosely over", "__PARTED_DRAPED_OVER__"),
        ("loosely belted", "__PARTED_LOOSE_BELT__"),
        ("draped cowl-neck", "__COWL_NECK_CUT__"),
    )
    for raw_tok, guard_tok in protected_tokens:
        txt = txt.replace(raw_tok, guard_tok)

    if sev >= 1:
        mild_loose_swaps = (
            ("an oversized ", "a snugly filled-out "),
            ("oversized ", "snugly filled-out "),
            ("a baggy ", "a curve-clinging "),
            ("baggy ", "curve-clinging "),
            ("a roomy ", "a snug "),
            ("roomy ", "snug "),
            ("a giant faded ", "a snugly stretched faded "),
            ("giant ", "snugly filled-out "),
            ("a slouchy ", "a fitted "),
            ("slouchy ", "fitted "),
            ("billowing ", "closely fitted "),
            ("shapeless ", "form-fitting "),
        )
        for old_m, new_m in mild_loose_swaps:
            txt = txt.replace(old_m, new_m)

    if sev >= 2 or gain_kg >= 5.8 or bloat_cm >= 3.2:
        tight_swaps = (
            ("a flowing ", "a skin-tight body-hugging "),
            ("flowing ", "skin-tight body-hugging "),
            ("fluttering ", "curve-clinging "),
            ("floaty ", "tightly stretched "),
            ("an airy ", "a tightly fitted "),
            ("airy ", "tightly fitted "),
            ("an A-line ", "a tight curve-hugging "),
            ("A-line ", "tight curve-hugging "),
            ("a-line ", "tight curve-hugging "),
            ("flared ", "hip-hugging "),
            ("draped ", "tautly stretched "),
            ("a loose ", "a tight "),
            ("loose ", "tight "),
            ("boxy ", "closely fitted "),
            ("relaxed-fit ", "tightly fitted "),
            ("relaxed ", "snug "),
            ("swingy ", "curve-clinging "),
            ("pleated ", "stretched-pleat "),
            ("tailored precisely to every millimeter of her frame", "stretched skin-tight across her fuller curves"),
        )
        for old_s, new_s in tight_swaps:
            txt = txt.replace(old_s, new_s)

        tuck_target = "riding up slightly at the strained waist of" if sev >= 3 else "pulling tautly at the waist of"
        for tuck_phrase in ("tucked neatly into", "tucked smoothly into", "tucked loosely into", "half-tucked into", "tucked into"):
            txt = txt.replace(tuck_phrase, tuck_target)

    if sev >= 3:
        collar_swaps = (
            ("buttoned to the collar", "straining along its front buttons"),
            ("fastened crisply to the collar", "straining along its front buttons"),
            ("belted tightly over", "straining around the belt over"),
            ("belted sharply over", "straining around the belt over"),
            ("cinched cleanly at the waist", "pulled drum-tight at the waist"),
            ("cinched cleanly with", "pulled drum-tight against"),
        )
        for old_c, new_c in collar_swaps:
            txt = txt.replace(old_c, new_c)

    restore_tokens = (
        ("__PARTED_BELTED_OVER__", "parted open in front and loosely sashed at the sides over"),
        ("__PARTED_DRAPED_OVER__", "hanging open off her shoulders over"),
        ("__PARTED_LOOSE_BELT__", "open-front parted"),
        ("__COWL_NECK_CUT__", "cowl-neck"),
    )
    for guard_tok, final_tok in restore_tokens:
        txt = txt.replace(guard_tok, final_tok)

    return re.sub(r"\s+", " ", txt).strip()


def _adapt_posture_for_qwen3_context(
    raw_pose_prose: str,
    outfit_low: str,
    outfit_key: str,
    location_id: str,
) -> str:
    """
    Cleans redundant degree phrases AND removes venue- or outfit-mismatched props (e.g., snow/scarves indoors,
    or boots/briefcases/textbooks/takeaway cups when wearing lingerie or formal evening gowns) for 1-for-1 accuracy.
    """
    p = _clean_for_qwen3(raw_pose_prose)
    angle_patterns = (
        r"\s*at an exact 90-degree perpendicular side profile across the frame",
        r"\s*at an exact 90-degree perpendicular side profile",
        r"\s*angled forward at a \d+-degree front-facing three-quarter view toward the viewer",
        r"\s*angled forward at a \d+-degree front-three-quarter (?:view|angle) toward the viewer",
        r"\s*angled forward at a \d+-degree front-side angle toward the viewer",
        r"\s*angled at a \d+-degree front-facing three-quarter view toward the viewer",
        r"\s*at a \d+-degree front-three-quarter (?:view|angle) toward the viewer",
        r"\s*at a \d+-degree front-side angle toward the viewer",
    )
    for pat in angle_patterns:
        p = re.sub(pat, "", p, flags=re.IGNORECASE)

    is_outdoor_loc = location_id in ("campus_ice_rink", "cabane_a_sucre", "maple_harvest_market", "founders_quad")
    if not is_outdoor_loc:
        indoor_swaps = (
            ("on the open snowy walkway", "in open indoor floor space"),
            ("along the open snowy walkway", "in open indoor floor space"),
            ("beside the open snowy walkway", "in open indoor floor space"),
            ("on the open snowy quad", "in open indoor floor space"),
            ("on the open snowy path", "in open indoor floor space"),
            ("beneath the lantern-lit snowfall", "in the warm indoor lighting"),
            ("with her cashmere scarf draped loosely around her neck so her front coat placket", "with her shoulders open so her front bodice"),
            ("keeping her front coat closure", "keeping her front outfit closure"),
        )
        for old_in, new_in in indoor_swaps:
            p = p.replace(old_in, new_in)

    is_priv_or_formal = (
        outfit_key.startswith("after_close_")
        or "_private_" in outfit_key
        or outfit_key.startswith("fancy_")
        or outfit_key in ("formal", "formal_winter")
    )
    has_stockings = any(k in outfit_low for k in ("stockings", "thigh-high"))
    if is_priv_or_formal:
        leg_tuck = "one stockinged ankle tucked neatly under her knee" if has_stockings else "one ankle tucked neatly under her knee"
        prop_swaps = (
            ("one boot tucked neatly under her knee", leg_tuck),
            ("and her designer strap hooked low by her hip", "and both hands relaxed gracefully clear of her hips"),
            ("with her psychology reader held low at her side", "with both arms relaxed slightly clear of her sides"),
            ("with her handbag set beside her hip on the cushion", "with her hands resting lightly on the cushion beside her thighs"),
            ("and her sketchbook set beside her hip", "with her fingers clearly visible on the cushion"),
            ("and her book set beside her hip", "and her hands resting lightly beside her hip"),
            ("with her tablet held low by her outer hip", "with both arms relaxed cleanly clear of her hips"),
            ("and her clipboard set beside her hip on the seat", "and her hands resting beside her thighs on the seat"),
            ("with her clipboard held low at her side", "with both arms relaxed slightly clear of her sides"),
            ("briefcase held low at her side", "arms relaxed slightly clear of her sides"),
            ("holding her takeaway cup low at her side", "with both arms relaxed clear of her sides"),
            ("warm cup held low at her side", "both hands relaxed clear of her sides"),
            ("holding her pastry bag low at her side", "one arm relaxed clear of her hip"),
        )
        for old_p, new_p in prop_swaps:
            p = p.replace(old_p, new_p)

    return re.sub(r"\s+", " ", p).strip()


def _build_qwen3_visual_silhouette_ratio(
    cid: str,
    metrics: Dict[str, Any],
    gain_kg: float,
    bloat_cm: float,
) -> str:
    """
    Converts each heroine's live bust / waist / hip / thigh ratio into an explicit 1-for-1 visual proportion anchor
    so Qwen Image 3 Pro renders her unique body-shape archetype rather than a generic template figure.
    """
    bust_cm = float(metrics.get("bust_cm", 90.0))
    waist_cm = float(metrics.get("waist_cm", 66.0))
    hips_cm = float(metrics.get("hips_cm", 94.0))
    hip_minus_bust = hips_cm - bust_cm
    waist_to_hip = waist_cm / max(1.0, hips_cm)

    if cid == "maelys" or hip_minus_bust >= 7.5:
        shape_core = "a distinct bottom-heavy pear silhouette where her hips and upper thighs flare noticeably wider than her narrower shoulders and medium bust"
    elif cid == "elowen" or (bust_cm - hips_cm >= 1.5):
        shape_core = "a compact, top-curvy silhouette on a petite 163 cm frame where her prominent full bust leads her upper silhouette above softly rounded hips"
    elif cid == "delphine":
        shape_core = "a voluptuous balanced hourglass silhouette where her full bust and wide rounded hips curve out symmetrically around her waist"
    elif cid == "ione":
        shape_core = "a lower-body-strong athletic-curvy silhouette with full glutes, thick shapely thighs, and balanced broad shoulders"
    elif cid == "yselle":
        shape_core = "a tall 172 cm statuesque long-waisted silhouette where gain concentrates heavily into wide regal hips, full thighs, and a full bust"
    elif cid == "leonie":
        shape_core = "a torso-and-hip-focused executive silhouette carrying noticeable fullness through her bust, softened midsection, and rounded hips"
    else:
        shape_core = "a cozy, evenly curved feminine silhouette carrying natural fullness across her waist, flank hip-crests, bust, and rounded hips"

    if waist_to_hip >= 0.88 or gain_kg >= 18.0 or bloat_cm >= 4.2:
        taper_note = "with a wide, plushly filled midsection profile"
    elif waist_to_hip >= 0.78 or gain_kg >= 6.5 or bloat_cm >= 2.2:
        taper_note = "with a noticeably softened, wider waist-to-hip transition"
    else:
        taper_note = "with a natural feminine waist-to-hip curve"

    return f"Visually, her body proportions follow {shape_core} {taper_note}."


def _build_qwen3_dynamic_negative_prompt(
    gain_kg: float,
    bvg: str,
    bloat_cm: float = 0.0,
    one_piece: bool = False,
    outfit_low: str = "",
    outfit_key: str = "",
    is_cropped: bool = False,
    is_broken: bool = False,
    sev: int = 0,
) -> str:
    """
    Precision Negative Prompt for Venice AI `Qwen Image 3 Pro` enforcing:
      1. Zero unexposed skin bleeding/clipping through opaque shirts or covered garments.
      2. Zero hallucinated double zippers unless the outfit explicitly features double/dual zippers.
      3. Anti-baggy / anti-loose dress guards whenever garment tension is snug/tight (Tiers 1-4).
      4. Dual-sided [Too-Skinny Floor + Too-Fat Ceiling] guards across every weight band (with strong
         Stage-2 anti-slimness enforcement so emerging soft curves render visibly).
    """
    base = VENICE_FLUX3_DEFAULT_NEGATIVE_PROMPT
    extra_guards: List[str] = []
    if one_piece:
        extra_guards.append("separate skirt waistband, two-piece outfit")

    has_double_zipper = any(
        k in outfit_low
        for k in (
            "double zipper", "double-zipper", "dual zipper", "dual-zipper",
            "two-way zip", "two-way zipper", "double-zip", "dual-zip",
        )
    )
    if not has_double_zipper:
        extra_guards.append(
            "double zippers, dual zippers, two parallel zipper tracks, duplicate zipper sliders, multiple zippers on one garment, extra fake zippers"
        )

    if "pocket" not in outfit_low:
        extra_guards.append(
            "hands in pockets, thumb hooked in pocket, fake pockets on bare skin, hand tucked into waistband"
        )

    if is_broken:
        extra_guards.append(
            "realistic macro textile photography, realistic metal zipper photo, photorealistic skin texture, 3D cloth simulation, "
            "hyperrealistic flesh, garbled broken zipper, melted fastener details, blurry smudged clothing gap, "
            "black void inside parted clothes, shredded ragged zombie clothes"
        )
        if bloat_cm < 1.80:
            extra_guards.append("stiff bloated balloon belly, taut spherical distended stomach")

    if sev >= 2 or is_broken:
        extra_guards.append(
            "baggy clothes, loose oversized dress, billowing loose skirt, roomy shapeless fit, loose waist drape, hidden body contour"
        )
    elif sev == 1:
        extra_guards.append("huge baggy oversized clothes, shapeless tent dress")

    has_intentional_sheer = any(
        k in outfit_low
        for k in ("sheer", "translucent", "mesh", "lace", "chiffon", "tulle", "organza", "gossamer")
    )
    has_intentional_midriff_skin = (
        is_cropped
        or is_broken
        or any(
            k in outfit_low
            for k in (
                "cutout", "keyhole", "bikini", "bralette", "balconette", "demi-bra", "bandeau",
                "underbust", "half-corset", "garter", "open ", "parted ", "unfastened", "unbuttoned", "knotted",
            )
        )
    )
    if not has_intentional_sheer:
        extra_guards.append(
            "see-through clothing, transparent shirt, translucent fabric, sheer top, skin visible through covered shirt"
        )
    if not has_intentional_midriff_skin:
        extra_guards.append(
            "exposed bare midriff, bare belly skin showing through shirt, crop top, open shirt exposing stomach"
        )

    already_lingerie_neg = _outfit_already_exposes_bra_or_lingerie(outfit_low, outfit_key)
    if not already_lingerie_neg:
        extra_guards.append(
            "exposed panties, visible panties, exposed briefs, visible underwear waistband, bikini bottoms over clothes, exposed garter straps"
        )
        if not is_broken:
            extra_guards.append(
                "exposed bra, visible bra cups, visible bra straps outside shirt, bikini top over shirt"
            )
    else:
        if any(k in outfit_low for k in ("robe", "peignoir", "shrug", "bolero", "cardigan", "jacket")):
            extra_guards.append("bra worn over robe, bra outside shrug or bolero, corset worn outside robe")
        if any(k in outfit_low for k in ("shorts", "boyshorts", "tap shorts", "hotpants", "skirt", "skort", "leggings", "trousers")):
            extra_guards.append("panties worn over shorts, panties worn outside skirt, briefs over leggings, garter belt outside shorts or skirt")

    garment_guard = (", " + ", ".join(extra_guards)) if extra_guards else ""

    # Bloat-only on a Stage-0 frame: keep limbs/face strictly at Stage-0 while bounding stomach strictly to bloat_cm
    if bvg == "bloat_only" and bloat_cm >= 0.75:
        floor_s0 = "emaciated, gaunt, skeletal ribs, anorexic, sunken hollow cheeks, stick-thin limbs"
        limb_ceil_s0 = "overweight body, chubby face, double chin, fat arms, thick fat thighs, obese body, love handles, back fat rolls"
        if bloat_cm < 1.80:
            return (
                f"{base}{garment_guard}, {floor_s0}, {limb_ceil_s0}, "
                "huge bloated belly, large protruding belly, distended dome belly, stomach rolls, muffin top, pregnant"
            )
        if bloat_cm < 3.60:
            return (
                f"{base}{garment_guard}, {floor_s0}, {limb_ceil_s0}, "
                "huge pregnant dome belly, massive distended belly, stacked fat rolls, overhanging belly, pregnant"
            )
        return f"{base}{garment_guard}, {floor_s0}, {limb_ceil_s0}, stacked fat rolls, overhanging apron belly, flat concave stomach, pregnant"

    # Helper for active meal bloat stacked on permanent stages: allow proportional tummy swell without inflating overall fat stage
    heavy_bloat = bloat_cm >= 3.60
    mild_bloat = 0.75 <= bloat_cm < 3.60

    if gain_kg < 0.7:
        # Band 1 (Stage 0 Crisp Baseline): neither gaunt/emaciated nor any soft gain/pooch
        stomach_ceil = "flat concave stomach" if heavy_bloat else (
            "huge bloated belly, large protruding belly, distended dome belly" if mild_bloat
            else "belly pooch, protruding stomach, bloated stomach, distended belly, soft belly fat"
        )
        return (
            f"{base}{garment_guard}, emaciated, gaunt, skeletal ribs, sunken cheeks, anorexic, stick-thin limbs, "
            f"overweight, chubby, plump, fat body, obese, plus-size, {stomach_ceil}, stomach rolls, "
            "muffin top, love handles, double chin, chubby cheeks, thick fat arms, fat thighs, pregnant"
        )
    if gain_kg < 1.8:
        # Band 2 (Late Stage 0 Trace Definition Loss): block ripped bodybuilder abs/gauntness AND block any pooch/chubbiness
        stomach_ceil = "flat concave stomach" if heavy_bloat else (
            "huge bloated belly, large protruding belly, distended dome belly" if mild_bloat
            else "belly pooch, round protruding stomach, bloated stomach, distended belly"
        )
        return (
            f"{base}{garment_guard}, emaciated, gaunt, skeletal ribs, sunken hollow stomach, shredded bodybuilder abs, "
            f"overweight, chubby, plump, fat body, obese, plus-size, {stomach_ceil}, stomach rolls, "
            "muffin top, love handles, double chin, chubby cheeks, fat arms, thick fat thighs, pregnant"
        )
    if gain_kg < 3.6:
        # Bands 3-4 (Early/Mid Stage 1 Lost Core Definition): block six-pack/skinny ribs AND block visible belly/chubbiness
        stomach_ceil = "flat concave stomach" if heavy_bloat else (
            "huge bloated belly, massive distended dome belly" if mild_bloat
            else "large protruding belly, bloated stomach, distended belly, big belly pooch"
        )
        return (
            f"{base}{garment_guard}, emaciated, gaunt, skeletal ribs, ripped six-pack abs, sharp muscular abs, sunken concave stomach, "
            f"chubby, plump, fat body, overweight, obese, plus-size, {stomach_ceil}, stomach rolls, "
            "overhanging belly, muffin top, love handles, double chin, round chubby face, thick fat arms, pregnant"
        )
    if gain_kg < 4.5:
        # Band 5 (Late Stage 1 First Tiny Pooch): block shredded abs/flat sunken belly AND block chubby/plump/rolls
        stomach_ceil = "huge overhanging apron belly" if heavy_bloat else "large protruding fat belly, huge bloated belly, overhanging apron belly"
        return (
            f"{base}{garment_guard}, emaciated, gaunt, skeletal ribs, ripped six-pack abs, sharp muscular abs, concave sunken stomach, bony hips, "
            f"plump, fat body, very chubby, obese, plus-size, {stomach_ceil}, stacked waist rolls, "
            "heavy muffin top, thick love handles, double chin, fat chubby face, thick fat arms, pregnant"
        )
    anti_preg_dome = (
        "pregnant, pregnant belly, maternity bump, baby bump, spherical dome belly, taut round ball stomach, "
        "high protruding upper-belly dome, basketball belly, convex pregnant profile, isolated potbelly on slim body"
        if not heavy_bloat
        else "pregnant, maternity photo, baby bump"
    )
    if gain_kg < 5.7:
        # Band 6 (Early Stage 2 Emerging Soft Curves): block default anime slimness/flat stomach/thigh-gap AND block pregnant dome / heavy rolls
        return (
            f"{base}{garment_guard}, skinny body, slender anime model, slim pinched waist, flat washboard abs, "
            "concave belly, athletic six-pack abs, thigh gap, stick-thin arms, bony hips, gaunt face, skeletal ribs, "
            "obese, morbidly obese, heavy plus-size, huge overhanging apron belly, "
            f"deep stacked fat rolls, multi-tiered belly rolls, double chin, fat neck, {anti_preg_dome}"
        )
    if gain_kg < 6.9:
        # Band 7 (Mid Stage 2 Noticeably Softer Waist & Hips): block slim/trim figure & flat belly AND block pregnant dome / Stage 5+ obesity
        return (
            f"{base}{garment_guard}, skinny body, slim figure, slender waist, trim athletic build, flat washboard stomach, "
            "concave belly, athletic six-pack abs, thigh gap, thin arms, thin thighs, visible ribs, sharp bony collarbone, "
            "obese, morbidly obese, super-plus-size, huge overhanging apron belly, "
            f"deep stacked fat rolls, multi-tiered belly rolls, heavy double chin, {anti_preg_dome}"
        )
    if gain_kg < 8.0:
        # Band 8 (Late Stage 2 Filled-Out Soft-Curvy): block slim/trim regression AND block pregnant dome / Stage 5+ apron/obesity
        return (
            f"{base}{garment_guard}, skinny body, slim build, slender fashion model, trim waist, flat washboard stomach, "
            "concave belly, athletic six-pack abs, visible ribs, thin arms, thin thighs, thigh gap, sharp bony jawline, "
            "morbidly obese, super-plus-size, huge overhanging apron belly, deep multi-tiered stacked fat rolls, "
            f"heavy double chin, triple chin, {anti_preg_dome}"
        )
    if gain_kg < 10.2:
        # Band 9 (Early Stage 3 +8.0-10.2 kg Natural Mid-Size Soft-Curvy): cohesive whole-body mid-size floor + strict anti-pregnant-dome & anti-obesity ceiling
        return (
            f"{base}{garment_guard}, skinny body, slim build, slender runway model, trim pinched wasp waist, "
            "narrow corseted waist, six-pack abs, flat washboard abs, concave belly, sharp protruding collarbone, bony shoulders, skinny arms, thin stick forearms, "
            "skinny legs, thin calves, thigh gap, gaunt sharp jawline, disproportionate body, skinny arms with big belly, mismatched body proportions, "
            "obese, morbidly obese, super-plus-size, overhanging apron belly, belly hanging over thighs, "
            f"deep stacked fat rolls, multi-tiered standing waist rolls, heavy double chin, triple chin, {anti_preg_dome}"
        )
    if gain_kg < 12.5:
        # Band 10 (Late Stage 3 +10.3-12.5 kg Soft Chubby-Curvy Mid-Size): full mid-size-plus softness everywhere + strict anti-pregnant-dome & anti-apron ceiling
        return (
            f"{base}{garment_guard}, skinny body, slim build, slender waist, trim figure, pinched wasp waist, "
            "toned athletic waist, six-pack abs, flat washboard abs, concave belly, visible ribs, sharp bony collarbone, bony shoulders, thin arms, thin forearms, "
            "thin thighs, skinny calves, thigh gap, sharp bony jawline, disproportionate body, skinny limbs on curvy torso, mismatched body proportions, "
            "morbidly obese, extreme super-plus-size, massive overhanging apron belly, belly draping down over knees, "
            f"deep multi-tiered stacked fat rolls, heavy triple chin, {anti_preg_dome}"
        )
    if gain_kg < 18.0:
        # Bands 11-12 (Stage 4 Visibly Chubby): block slim/trim/mildly-curvy AND block pregnant-dome / extreme Stage 7+ massive obesity
        return (
            f"{base}{garment_guard}, skinny body, slim waist, flat washboard stomach, trim figure, slender arms, thin thighs, "
            "thigh gap, visible ribs, sharp bony jawline, athletic six-pack abs, "
            f"morbidly obese, extreme super-plus-size, massive knee-length apron belly, extreme multi-tiered body folds, {anti_preg_dome}"
        )
    plus_size_quality_guards = (
        "old woman, middle-aged face, facial wrinkles, nasolabial creases, masculine face, ugly caricature, grotesque face, "
        "realistic fat photo, photorealistic skin pores, 3D CGI render, arms merged into torso, fused breasts and belly, "
        "fused thighs mono-leg, amorphous shapeless blob torso, sack-like undefined body, stick forearms on thick upper arms, "
        "skinny calves on thick thighs, tiny shrunken head, giant disproportionate head, spherical inflated balloon belly, "
        "taut pregnant maternity bump, pregnant"
    )
    if gain_kg < 25.0:
        # Bands 13-14 (Stage 5 +18.0-25.0 kg Softly Plump to Plump): block slim/mid-size regression AND block Stage 7-9 massive apron/extreme obesity
        return (
            f"{base}{garment_guard}, skinny body, slim build, slender waist, average slim weight, flat stomach, trim athletic body, "
            "pinched wasp waist, thin arms, thin forearms, thin legs, skinny calves, thigh gap, visible collarbone, visible ribs, sharp bony jawline, six-pack abs, "
            "morbidly obese, massive knee-length hanging apron belly, extreme multi-tiered super-obese folds, triple chin, "
            f"{plus_size_quality_guards}"
        )
    if gain_kg < 33.0:
        # Band 15 (Stage 6 +25.0-33.0 kg Deeply Plump Plus-Size): block slim/mid-size/mild-chubby regression AND block Stage 8-9 extreme mass
        return (
            f"{base}{garment_guard}, skinny, slim, slender, average weight, mid-size slim-curvy, small waist, flat stomach, "
            "thin arms, thin forearms, thin thighs, skinny calves, thigh gap, sharp bony face, visible ribs, visible collarbone, athletic build, "
            "extreme super-morbid obesity, knee-length hanging apron, exaggerated cartoon blob proportions, "
            f"{plus_size_quality_guards}"
        )
    if gain_kg < 41.0:
        # Band 16 (Stage 7 +33.0-41.0 kg Heavily Voluptuous Plus-Size): block slim/average/mid-size regression AND block non-human blob distortion
        return (
            f"{base}{garment_guard}, skinny, slim, slender, average weight, mid-size build, mildly chubby slim waist, small pinched waist, flat stomach, "
            "thin arms, thin forearms, thin thighs, skinny calves, thigh gap, sharp bony jawline, visible ribs, athletic build, "
            f"exaggerated cartoon blob anatomy, non-human proportions, {plus_size_quality_guards}"
        )
    if gain_kg < 50.0:
        # Band 17 (Stage 8 +41.0-50.0 kg Lavishly Heavy Plus-Size): strictly block any slim/mid-size/small-chubby regression + preserve clean 2D anime anatomy
        return (
            f"{base}{garment_guard}, skinny, slim, slender, average weight, mid-size build, small chubby build, small pinched waist, flat stomach, "
            "thin arms, thin forearms, thin thighs, skinny calves, thigh gap, sharp bony jawline, gaunt face, visible ribs, athletic six-pack abs, "
            f"distorted non-human blob anatomy, {plus_size_quality_guards}"
        )
    # Band 18 (Stage 9+ +50.0+ kg Sumptuously Massive Plus-Size): strictly block slim/mid-size/moderate regression + preserve clean 2D anime lineart
    return (
        f"{base}{garment_guard}, skinny, slim, slender, average weight, mid-size build, slightly chubby build, small pinched waist, flat stomach, "
        "thin arms, thin forearms, thin thighs, skinny calves, thigh gap, sharp bony jawline, gaunt face, visible ribs, athletic six-pack abs, "
        f"distorted non-human blob anatomy, {plus_size_quality_guards}"
    )


def _build_qwen3_outfit_and_malfunction(
    outfit: str,
    outfit_key: str,
    underwear: str,
    underwear_fit: Dict[str, Any],
    top_f: str,
    bot_f: str,
    is_cropped: bool,
    is_two_piece_lingerie: bool,
    one_piece: bool,
    zone: str,
    sev: int,
    is_broken: bool,
    is_u_broken: bool,
    gain_kg: float,
    bloat_cm: float,
    bvg: str,
) -> Tuple[str, str]:
    """
    Natural-language 1-for-1 outfit inventory + garment-accurate Tiers 0-4 strain & malfunction geometry for Qwen Image 3 Pro,
    separating exact clothing pieces/colors/fabrics from live fit physics with zero duplicate bra layering.
    """
    clean_outfit = _normalize_outfit_for_qwen3_fit(outfit, sev=sev, gain_kg=gain_kg, bloat_cm=bloat_cm)
    clean_underwear = _clean_for_qwen3(underwear)
    low = outfit.lower()
    already_lingerie = _outfit_already_exposes_bra_or_lingerie(low, outfit_key)

    has_top_buttons = any(k in low or k in top_f.lower() for k in ("button", "toggle", "cardigan", "henley", "waistcoat", "blazer", "blouse", "shirt"))
    has_top_zip = any(k in low or k in top_f.lower() for k in ("zip", "quarter-zip", "half-zip", "parka", "track jacket"))
    has_top_clasp_or_tie = any(k in low or k in top_f.lower() for k in ("hook", "clasp", "corset", "tie-front", "ribbon", "wrap", "halter", "bustier"))
    has_bot_button = (not one_piece) and any(k in low or k in bot_f.lower() for k in ("fly button", "skirt button", "jeans", "denim"))
    has_bot_zip = "zip" in bot_f.lower() or "side-zipper" in low or "back zipper" in low
    has_bot_clasp = (not one_piece) and any(k in low or k in bot_f.lower() for k in ("hook", "clasp", "buckle", "trousers", "slacks", "chinos", "pencil skirt"))

    crop_clause = ""
    if is_two_piece_lingerie and not one_piece:
        if gain_kg >= 8.0 or bloat_cm >= 3.0:
            crop_clause = (
                " Between her snug upper underband and low-rise bottoms, her entire bare soft midriff, navel, and plush waist-and-flank contour remain openly exposed in plain view."
            )
        elif gain_kg >= 3.6 or bloat_cm >= 1.5:
            crop_clause = (
                " Between her upper underband and low-rise bottoms, her entire smooth bare midriff, navel, and gently curved lower tummy remain openly visible."
            )
        else:
            crop_clause = (
                " Between her upper underband and bottoms, her bare midriff, waist, and navel remain cleanly exposed."
            )
    elif is_cropped and not one_piece:
        if gain_kg >= 8.0 or bloat_cm >= 3.0:
            crop_clause = (
                " The short cropped hem rides high beneath her fuller bust, leaving an expanse of bare soft midriff "
                "and navel curving visibly outward above her snug lower waistband."
            )
        elif gain_kg >= 4.5 or bloat_cm >= 1.5:
            crop_clause = (
                " The short cropped hem frames her smooth, un-toned bare midriff and gently curved lower tummy above her waistband."
            )
        elif gain_kg >= 3.6:
            crop_clause = (
                " The short cropped hem shows her smooth un-toned midriff and a tiny, subtle lower-belly pooch just below her navel."
            )
        else:
            crop_clause = " The short cropped hem leaves a neat band of smooth bare midriff and navel visible above her waistband."

    hosiery_clause = ""
    if any(k in low for k in ("thigh-high", "stockings", "garter", "knee-high socks", "over-the-knee socks")):
        if gain_kg >= 8.0:
            hosiery_clause = " The elastic cuffs of her stockings press a visible soft plush indentation into her full thighs."
        elif gain_kg >= 5.2:
            hosiery_clause = " The elastic tops of her stockings hug gently against her softly filled-out thighs."

    u_badge = str(underwear_fit.get("status_badge", ""))
    if already_lingerie:
        if is_u_broken or (is_broken and sev >= 4):
            under_clause = " One strained shoulder strap and cup edge sit slightly askew with snug elastic indenting her soft curves."
        elif "Overflowing" in u_badge or gain_kg >= 8.0:
            under_clause = " The snug cups show soft upper-bust overflow while the narrow straps and elastic bands indent gently into her plush skin."
        else:
            under_clause = ""
    else:
        # Never inject bra/panties nouns onto covered outer outfits, preventing Qwen from drawing bras or panties outside covering clothes
        under_clause = ""

    if is_broken:
        if bvg == "bloat_only":
            bloat_flesh = "a smooth cel-shaded curve of her taut rounded post-meal lower tummy pressing cleanly out through the parted gap"
            if one_piece and (has_top_zip or has_bot_zip):
                geom = (
                    "drawn in crisp 2D anime ink lineart, the dress's single zipper has burst open at the waist into a clean V-shaped gap "
                    f"with its lone small drawn slider stuck halfway down at the V-point, crisp zipper-tooth trim along both parted cloth edges, and {bloat_flesh}"
                )
            elif one_piece:
                geom = (
                    f"drawn in crisp 2D anime ink lineart, the overstretched waist seam of her {bot_f} has split open into a clean vertical oval gap "
                    f"with three crisp drawn horizontal stitch lines stretched across {bloat_flesh}"
                )
            elif has_bot_button:
                geom = (
                    f"drawn in crisp 2D anime ink lineart, the top button of her {bot_f} has popped off so the tight waistband parts wide into a clean V-shaped notch, "
                    f"clearly showing an empty oval buttonhole on one corner opposite a tiny drawn thread mark on the other while {bloat_flesh}"
                )
            elif has_bot_zip:
                geom = (
                    f"drawn in crisp 2D anime ink lineart, the single zipper of her {bot_f} has burst apart from the top into a clean V-shaped gap "
                    f"with its lone small drawn slider stuck halfway down at the bottom tip of the V, drawn zipper-tooth trim on both parted edges, and {bloat_flesh}"
                )
            else:
                geom = (
                    f"drawn in crisp 2D anime ink lineart, the top clasp of her {bot_f} has snapped unhooked into a clean V-shaped waistband gap "
                    f"with separated drawn clasp halves on each corner while {bloat_flesh}"
                )
            return (
                f"Her exact outfit consists of {clean_outfit}, rendered faithfully piece for piece. While her shoulders and upper fit stay trim, crisp 2D anime horizontal pull-creases radiate across her taut midsection where {geom}.{crop_clause}{hosiery_clause}{under_clause}",
                "Tier 4 · Open Fastener / Split-Seam Malfunction",
            )

        # Stage-calibrated soft flesh sticking through the broken gap — explicitly distinguishes unbloated outgrown tightness vs. active bloat!
        if bloat_cm >= 2.6:
            why_broke = "stretched past its limit by her permanent curves plus post-meal fullness"
            flesh_stick = (
                "a smooth, rounded cel-shaded curve of her full tummy pressing firmly outward through the parted fabric gap with a crisp anime rim shadow along the indenting cloth edges"
            )
        elif gain_kg < 8.0:
            why_broke = (
                "tailored a size too narrow for her current unbloated Stage-1/2 curves (her stomach itself is NOT bloated and stays strictly at her modest current stage size)"
            )
            flesh_stick = (
                "a small, modest cel-shaded cushion of her smooth unbloated skin puffing gently out through the parted gap where the too-narrow cloth edges pinch inward slightly around her waist"
            )
        elif gain_kg < 12.5:
            why_broke = (
                "tailored too small for her unbloated +8 to 12.5 kg Stage-3 mid-size curves (her stomach is completely unbloated, breaking the fastener purely because the outgrown garment circumference is narrower than her soft permanent waist and hips)"
            )
            flesh_stick = (
                "a soft, pinchable cel-shaded cushion of pliable unbloated subcutaneous waist-and-tummy flesh puffing naturally out through the parted opening where the tight fabric edges indent snugly around it, keeping her overall stomach relaxed and proportional rather than bloated"
            )
        elif gain_kg < 25.0:
            why_broke = (
                "severely outgrown by her unbloated chubby-plump permanent curves (her stomach is unbloated and doughy-soft, bursting the tight closure because the garment is far too narrow for her soft girth)"
            )
            flesh_stick = (
                "a plush, doughy-soft cel-shaded roll of unbloated belly-and-waist flesh spilling and puffing visibly out through the parted opening between the deeply indenting fabric edges"
            )
        else:
            why_broke = "completely outgrown by her heavy, unbloated plus-size permanent curves"
            flesh_stick = (
                "a deep, pillowy cel-shaded cushion of doughy-soft unbloated belly flesh spilling generously out through the wide parted opening between the tightly indenting garment edges"
            )

        has_any_zip = has_top_zip or has_bot_zip
        break_geom = ""
        if one_piece:
            if has_any_zip:
                zip_loc = "front bodice-to-waist" if has_top_zip else "fitted waist-to-hip"
                break_geom = (
                    f"drawn in crisp 2D anime ink lineart, the dress's single {zip_loc} zipper has burst open under curve pressure into a clean, well-defined V-shaped parted gap, "
                    "clearly showing one lone small anime-drawn slider jammed halfway down at the V-point and neat drawn zipper-tooth trim along both flared fabric edges, "
                    f"with {flesh_stick}"
                )
            elif has_top_buttons:
                break_geom = (
                    "drawn in crisp 2D anime ink lineart, the center button on the dress front has popped clean off so the tight placket pulls wide apart into a clean diamond-shaped opening, "
                    "clearly showing an empty oval buttonhole on one edge opposite a tiny drawn thread tuft on the other while neighboring buttons pull taut, "
                    f"with {flesh_stick}"
                )
            elif has_top_clasp_or_tie:
                break_geom = (
                    f"drawn in crisp 2D anime ink lineart, the strained front closure on her {top_f} has snapped unfastened into a clean open diamond gap "
                    f"with the two separated clasp ends clearly drawn on opposite edges and {flesh_stick}"
                )
            else:
                break_geom = (
                    f"drawn in crisp 2D anime ink lineart, the overstretched waist-to-hip seam of her {bot_f} has split open into a clean vertical almond-shaped gap "
                    f"with three or four crisp drawn horizontal stitch lines stretched taut across {flesh_stick}"
                )
        else:
            if (zone in ("bust", "midriff") and (has_top_buttons or has_top_zip or has_top_clasp_or_tie)) or (
                not has_bot_zip and not has_bot_button and not has_bot_clasp and (has_top_buttons or has_top_zip or has_top_clasp_or_tie)
            ):
                if has_top_zip:
                    break_geom = (
                        "drawn in crisp 2D anime ink lineart, her top's single front zipper has burst open into a clean V-shaped wedge "
                        "with its lone small anime-drawn slider stuck halfway down at the V-point and drawn zipper-tooth trim along both parted edges, "
                        f"framing {flesh_stick}"
                    )
                elif has_top_buttons:
                    break_geom = (
                        "drawn in crisp 2D anime ink lineart, a strained center button on her front placket has popped clean off into a clear open diamond-shaped gap, "
                        "showing an empty drawn buttonhole on one placket edge opposite a tiny thread tuft on the other while neighboring buttons pull taut, "
                        f"with {flesh_stick}"
                    )
                else:
                    break_geom = (
                        f"drawn in crisp 2D anime ink lineart, the strained front clasp on her {top_f} has snapped apart into a clean open diamond gap "
                        f"showing separated drawn clasp halves on opposite edges with {flesh_stick}"
                    )
            elif has_bot_zip:
                break_geom = (
                    f"drawn in crisp 2D anime ink lineart, the single waist zipper on her {bot_f} has burst apart from the top into a clean, sharp V-shaped opening "
                    "with its lone small drawn slider jammed halfway down at the bottom tip of the V and crisp drawn zipper-tooth trim lining both parted cloth edges, "
                    f"while {flesh_stick}"
                )
            elif has_bot_button:
                break_geom = (
                    f"drawn in crisp 2D anime ink lineart, the top waistband button of her {bot_f} has popped off under tension so the tight fly/waistband spreads open in a clean V-shaped notch, "
                    "clearly showing an empty oval buttonhole on one corner opposite a tiny drawn thread mark on the other, "
                    f"while {flesh_stick}"
                )
            elif has_bot_clasp:
                break_geom = (
                    f"drawn in crisp 2D anime ink lineart, the top waist hook of her {bot_f} has snapped unhooked so the tight waistband parts open in a clean V-shaped gap "
                    "with the two small separated hook halves clearly drawn on opposite corners, "
                    f"while {flesh_stick}"
                )
            elif has_top_zip:
                break_geom = (
                    "drawn in crisp 2D anime ink lineart, her single front zipper has burst open into a clean V-shaped wedge "
                    "with its lone small drawn slider stuck halfway down and drawn zipper-tooth trim along both parted edges, "
                    f"framing {flesh_stick}"
                )
            elif has_top_buttons:
                break_geom = (
                    "drawn in crisp 2D anime ink lineart, a strained lower-center button on her front placket has popped off into a clean open diamond gap "
                    "showing an empty oval buttonhole opposite a tiny thread mark, "
                    f"with {flesh_stick}"
                )
            else:
                break_geom = (
                    f"drawn in crisp 2D anime ink lineart, her tight {bot_f} pinches firmly into her soft waist while its overstretched outer hip-waist seam splits open into a clean vertical oval gap "
                    f"bridged by three crisp drawn taut stitch lines across {flesh_stick}"
                )

        mid_contour_lbl = (
            "taut post-feast belly"
            if bloat_cm >= 3.6
            else ("heavy soft belly" if gain_kg >= 16.0 else "softened waist, flanks, and lower abdomen")
        )
        one_piece_cling = (
            f", clinging like a second skin around her bust, {mid_contour_lbl}, and full hips with the tight hem riding higher on her thighs"
            if one_piece
            else ""
        )
        return (
            f"Her exact outfit consists of {clean_outfit} ({why_broke}){one_piece_cling}, rendered faithfully piece for piece with crisp 2D anime horizontal tension creases radiating toward the break point where {break_geom}.{crop_clause}{hosiery_clause}{under_clause}",
            "Tier 4 · Active Open-Fastener & Split-Seam Malfunction",
        )

    mid_contour_lbl = (
        "taut post-feast belly"
        if bloat_cm >= 3.6
        else ("heavy soft belly" if gain_kg >= 16.0 else "wider soft waist, flanks, and lower abdomen")
    )
    if sev == 3:
        if zone == "zipper" or has_top_zip or has_bot_zip:
            s_geom = (
                f"its single strained zipper slider snags halfway up in a taut V-shaped opening while deep horizontal stress creases pull drum-tight across her bust, {mid_contour_lbl}, and full hips"
            )
        elif has_top_buttons:
            waist_tail = (
                f"while the continuous dress fabric clings drum-tight around her {mid_contour_lbl} and full hips with the skirt hem riding higher"
                if one_piece
                else f"while her tight {bot_f} indents deeply into her soft waist"
            )
            s_geom = (
                f"her front button placket pulls tautly into open diamond-shaped peek gaps between each strained buttonhole across her bust and midsection {waist_tail}"
            )
        elif has_bot_button or has_bot_clasp:
            s_geom = (
                f"the top closure of her {bot_f} sits unfastened in a small V-shaped relief notch at the top of her tight waistband over her {mid_contour_lbl}, with sharp horizontal stretch folds pulling across her {top_f}"
            )
        elif one_piece:
            s_geom = (
                f"the outgrown garment stretches drum-tight like a second skin with zero loose slack, wrapping tightly around her full bust, {mid_contour_lbl}, "
                "and wide rounded hips and thighs with deep horizontal tension creases, taut specular stretch highlights across her bust, hips, and waist, "
                "strained side seams indenting into her soft silhouette, and the tight hem pulling inward beneath her thick thighs"
            )
        else:
            s_geom = (
                f"the fabric stretches drum-tight like a second skin across her bust, {mid_contour_lbl}, and full hips with sharp horizontal stress creases, "
                f"a riding-up strained hem on her {top_f}, and her tight {bot_f} pinching deeply into her soft waist"
            )
        return (
            f"Her exact outfit consists of {clean_outfit}, rendered faithfully piece for piece and clinging under extreme skin-tight tension as {s_geom}.{crop_clause}{hosiery_clause}{under_clause}",
            "Tier 3 · Critical Tension & Gapping Fasteners",
        )

    if sev == 2:
        if one_piece:
            return (
                f"Her exact outfit consists of {clean_outfit}, rendered faithfully piece for piece and clinging like a second skin around her bust, {mid_contour_lbl}, and full hips and thighs with zero loose drape; "
                "crisp horizontal stretch pull-lines and taut fabric highlights bridge across her bust apex, across her snug waist and lower abdomen, and from hip to hip, "
                f"clearly outlining her wider soft waist, hips, and thigh silhouette beneath the tight cloth.{crop_clause}{hosiery_clause}{under_clause}",
                "Tier 2 · Skin-Tight Contour & Taut Pull-Creases",
            )
        fastener_pull = (
            f"small oval pull-gaps straining between buttons along her {top_f}, "
            if has_top_buttons
            else f"taut horizontal stretch lines pulling across her {top_f}, "
        )
        return (
            f"Her exact outfit consists of {clean_outfit}, rendered faithfully piece for piece and pulled skin-tight across her bust, soft waist, and full hips with clear horizontal and diagonal tension creases, "
            f"{fastener_pull}and her tight {bot_f} indenting visibly into her soft waist and hugging her hips with zero loose slack.{crop_clause}{hosiery_clause}{under_clause}",
            "Tier 2 · Taut Pull-Creases & Snug Waistband",
        )

    if sev == 1:
        if one_piece:
            return (
                f"Her exact outfit consists of {clean_outfit}, rendered faithfully piece for piece and hugging her silhouette closely with zero baggy slack so the fitted fabric traces the exact side-profile contour of her bust, waist, lower tummy, and hips with gentle horizontal tension.{crop_clause}{hosiery_clause}{under_clause}",
                "Tier 1 · Closely Contoured Snug Fit",
            )
        return (
            f"Her exact outfit consists of {clean_outfit}, rendered faithfully piece for piece and closely contoured to her soft curves with snug fabric tension across her {top_f} and a form-fitting {bot_f} hugging her waist and hips without loose slack.{crop_clause}{hosiery_clause}{under_clause}",
            "Tier 1 · Closely Contoured Snug Fit",
        )

    upsized_note = " in an upsized, freshly tailored cut that drapes comfortably over her current curves without seam strain" if gain_kg >= 3.5 else " with a clean, comfortable tailored fit"
    return (
        f"Her exact outfit consists of {clean_outfit}{upsized_note}, rendered faithfully piece for piece.{crop_clause}{hosiery_clause}{under_clause}",
        "Tier 0 · Clean Tailored Fit",
    )


def build_venice_flux3_prompt_bundle(
    spec: Dict[str, Any],
    metrics: Dict[str, Any],
    outfit: str,
    outfit_key: str,
    outfit_fit: Dict[str, Any],
    underwear: str,
    underwear_fit: Dict[str, Any],
    anatomy_folds: Dict[str, Any],
    posture: Dict[str, str],
    malfunction: Dict[str, Any],
    live_fit_action: str,
    location_id: str,
    week: int,
    day: int,
    slot_idx: int,
) -> Dict[str, str]:
    """
    Builds a single continuous visual-direction prompt + stage-aware Negative Prompt
    specifically engineered for Venice AI's `Qwen Image 3 Pro` (`qwen-image-3-pro`) and `Qwen Image 3`.
    Eliminates colon-header layout triggers, photographic pore/bokeh drift, duplicate bras,
    one-piece vs. waistband contradictions, and baseline loose-fit wording clashes.
    """
    cid = str(spec.get("id", "")).lower()
    gain_kg = max(0.0, float(metrics.get("true_gain_kg", 0.0)))
    bvg = str(metrics.get("bloat_vs_gain_state", "baseline_clean"))
    bloat_cm = max(0.0, float(metrics.get("bloat_waist_cm", 0.0)))
    fill_pct = max(0.0, float(metrics.get("stomach_fill_pct", 0.0)))
    sev = int(malfunction.get("severity", 0))
    is_broken = bool(outfit_fit.get("is_broken_today")) or sev >= 4
    is_u_broken = bool(underwear_fit.get("is_broken_today"))
    zone = str(posture.get("stress_zone", "waist"))

    fasteners = _detect_garment_fasteners(outfit)
    top_f = _clean_for_qwen3(fasteners["top_fastener"])
    bot_f = _clean_for_qwen3(fasteners["bottom_fastener"])
    is_cropped = bool(fasteners["is_cropped_top"])
    is_two_piece_lingerie = bool(fasteners.get("is_two_piece_lingerie"))
    one_piece = _is_one_piece_without_waistband(outfit.lower())

    # 1. Pure 2D Japanese Anime CG Medium, Eye-Level Straight-Horizon Perspective & Single Unambiguous 45-to-90-Degree Spatial Orientation
    angle_deg = min(90, max(45, int(posture.get("angle_deg", 60))))
    raw_pose = posture.get("prose", "stands in an open three-quarter side turn")
    is_seated = any(raw_pose.lower().startswith(v) or f" {v} " in f" {raw_pose.lower()} " for v in ("sits", "perches"))
    framing_span = "seated three-quarter portrait from head to lower calves" if is_seated else "standing three-quarter portrait from head to mid-calf"

    if angle_deg >= 85:
        angle_desc = (
            "viewed at eye-level straight-horizon camera height (zero high-angle slimming or low-angle foreshortening) in an exact 90-degree lateral side profile across the canvas, with her torso, bust, natural waist, stomach, and hip silhouette facing cleanly sideways across the frame while her head turns gently toward the viewer"
        )
    else:
        angle_desc = (
            f"viewed at eye-level straight-horizon camera height (zero high-angle slimming or low-angle foreshortening) at an exact {angle_deg}-degree front-side three-quarter angle, so both the front center closures of her outfit and the outward side-three-quarter contour of her bust, waist, stomach, hips, and thighs are simultaneously visible in 1-for-1 proportion, with her face angled warmly toward the viewer"
        )

    opening_brief = (
        f"Create a single-frame vertical 3:4 2D Japanese anime visual-novel CG character illustration ({framing_span}), {angle_desc}. "
        "Use crisp fine dark-brown hand-drawn anime ink lineart, clean 2D cel shading blended with soft anime airbrush gradients, smooth poreless illustrated 2D skin, and expressive multi-highlight anime eyes."
    )

    fallback_id = _clean_for_qwen3(
        f"{spec.get('age', 21)}-year-old adult woman with {spec.get('hair', '')}, {spec.get('eyes', '')}, and {spec.get('skin', '')}"
    )
    identity_desc = _QWEN3_HEROINE_IDENTITY.get(cid, fallback_id)
    if gain_kg >= 8.0:
        # Remove baseline lean/athletic frame descriptors once mid-size or plus-size curves arrive so early tokens never contradict her live build
        identity_desc = (
            identity_desc.replace(", athletic-framed", "")
            .replace("athletic-framed ", "")
            .replace(", fine-boned", "")
            .replace("fine-boned ", "")
        )

    # 2. 18-Band Slow-Progression Body Anatomy + Heroine-Specific Live Silhouette Ratio & Stage Proportions
    if bvg == "bloat_only" and gain_kg < 0.7:
        band_label, progress_summary, face_desc, body_desc = _select_qwen3_weight_band(0.0)
    else:
        band_label, progress_summary, face_desc, body_desc = _select_qwen3_weight_band(gain_kg)
    silhouette_ratio_clause = _build_qwen3_visual_silhouette_ratio(cid=cid, metrics=metrics, gain_kg=gain_kg, bloat_cm=bloat_cm)
    regional_clause = _build_qwen3_regional_proportion_clause(cid=cid, metrics=metrics, gain_kg=gain_kg, bvg=bvg)

    # 3. Centimeter-Precise Post-Meal Bloat vs. Settled Gradual Body Progression
    if bloat_cm < 0.75:
        bloat_tier_tag = f"+{bloat_cm:.1f} cm (Negligible — Rendered Unbloated)" if bloat_cm >= 0.05 else "0.0 cm (Unbloated)"
        if gain_kg < 0.7:
            belly_state = "Her waist and stomach keep a taut, flat, completely unbloated natural line in side profile with zero belly bulge."
        elif gain_kg < 1.8:
            belly_state = "Her stomach stays flat and completely unbloated in side profile, with at most a faint softening of razor-sharp abdominal muscle definition and zero belly bulge."
        elif gain_kg < 3.6:
            belly_state = "Her stomach is flat-settled and unbloated right now, showing only her smooth, un-toned permanent midriff line without any post-meal distension or belly bulge."
        elif gain_kg < 4.5:
            belly_state = "Her stomach is unbloated right now, leaving only her natural tiny late-Stage-1 lower-belly pooch softly visible below the navel with zero stiff distension."
        elif gain_kg < 5.7:
            belly_state = "Her stomach is completely unbloated right now; her early-Stage-2 softness shows naturally as a wider un-toned waist and a gentle soft lower-abdomen curve below the navel (never a protruding dome)."
        elif gain_kg < 6.9:
            belly_state = "Her stomach is completely unbloated right now; her mid-Stage-2 gain sits naturally as a wider softened waist and a smooth, flat-sloped upper midriff easing into soft lower-tummy subcutaneous fullness."
        elif gain_kg < 8.0:
            belly_state = "Her stomach is completely unbloated right now; her late-Stage-2 gain widens her waist and hips naturally with a soft, relaxed layer of lower-abdomen subcutaneous fat rather than a taut or spherical bump."
        elif gain_kg < 10.2:
            belly_state = "Her stomach is completely unbloated right now; her +8.0 to 10.2 kg of natural weight sits mostly across her wider waist, hips, thighs, bust, and arms, keeping a smooth flat-sloped upper abdomen under her ribs with soft, relaxed lower-tummy subcutaneous padding below the navel—never a forward-sticking ball or pregnant-like belly."
        elif gain_kg < 12.5:
            belly_state = "Her stomach is completely unbloated right now; her +10.3 to 12.5 kg of natural weight widens her waist and flanks softly and settles as pliable, gravity-relaxed subcutaneous tummy softness (sloped smoothly under her bust with a light crease if seated)—never a high, spherical, or pregnant-like bump."
        elif gain_kg < 18.0:
            belly_state = "Her stomach is unbloated right now, so her Stage-4 chubby belly and soft waist crease settle with natural, pliable subcutaneous softness rather than a stiff spherical dome."
        elif gain_kg < 25.0:
            belly_state = "Her stomach is unbloated right now, so her Stage-5 plump belly and soft waist rolls hang and rest naturally with gravity toward her upper lap—pliable, smooth cel-shaded body fat with clean 2D anime contour lines rather than a stiff inflated balloon."
        elif gain_kg < 33.0:
            belly_state = "Her stomach is unbloated right now, so her Stage-6 deeply plump lower belly and double-tiered waist rolls drape softly and naturally with gravity onto her upper lap in smooth 2D anime cel shading rather than a spherical pregnant dome."
        else:
            belly_state = "Her stomach is unbloated right now, so her heavy plus-size belly apron and stacked soft waist rolls settle naturally downward with gravity in clean, smooth 2D anime cel-shaded folds rather than a taut inflated sphere."
    elif bloat_cm < 1.50:
        bloat_tier_tag = f"+{bloat_cm:.1f} cm (Barely Perceptible Trace Fullness)"
        if gain_kg < 1.8:
            belly_state = (
                "While her face, arms, and hips stay at her Stage-0 baseline, her stomach remains nearly flat in side profile "
                "with only a faint, barely perceptible hint of lower-abdomen softness and no protruding belly bulge."
            )
        else:
            belly_state = (
                "Atop her current permanent physique stage, her stomach shows only a faint, barely perceptible trace of post-snack softness "
                "without any stiff outward distension."
            )
    elif bloat_cm < 2.60:
        bloat_tier_tag = f"+{bloat_cm:.1f} cm (Gentle Lower-Tummy Swell)"
        if gain_kg < 1.8:
            belly_state = (
                "While her cheeks, arms, and hips stay at Stage-0 trimness, her lower abdomen shows only a modest, gentle post-meal curve "
                "just below the navel in side profile rather than a large or drum-tight belly."
            )
        else:
            belly_state = (
                "Layered atop her current permanent physique stage, her lower abdomen carries a modest, gentle post-meal swell "
                "adding only slight extra roundness below the navel in side profile."
            )
    elif bloat_cm < 4.00:
        bloat_tier_tag = f"+{bloat_cm:.1f} cm (Moderate Rounded Post-Meal Tummy)"
        if gain_kg < 1.8:
            belly_state = (
                "While her cheeks, arms, shoulders, and hips remain at her Stage-0 baseline size, her stomach curves outward "
                "in a moderate, smooth rounded post-meal tummy swell in side profile."
            )
        else:
            belly_state = (
                "Layered atop her current permanent physique stage, her midsection carries a clear, moderately rounded post-meal tummy swell "
                "projecting forward in side profile."
            )
    elif bloat_cm < 5.50 and fill_pct < 115.0:
        bloat_tier_tag = f"+{bloat_cm:.1f} cm (Full Taut Post-Feast Belly)"
        if gain_kg < 1.8:
            belly_state = (
                "While her face, arms, shoulders, and hips remain at her Stage-0 baseline size, her stomach projects firmly forward in side profile "
                "as a full, taut, round post-feast food-baby belly pressing snugly against her clothes."
            )
        else:
            belly_state = (
                "Layered atop her current permanent physique stage, her stomach pushes firmly outward in side profile "
                "with a full, round, taut post-feast belly visibly distending her midsection."
            )
    else:
        bloat_tier_tag = f"+{bloat_cm:.1f} cm (Over-Limit Dome Feast Bloat)"
        if gain_kg < 1.8:
            belly_state = (
                "While her cheeks, neck, arms, shoulders, and hips remain at her Stage-0 baseline size, her stomach projects prominently forward in side profile "
                "as a drum-taut, dome-round overstuffed post-feast belly straining tightly outward against her clothes."
            )
        else:
            belly_state = (
                "Layered atop her current permanent physique stage, her stomach projects prominently outward in side profile "
                "with a drum-taut, dome-round overstuffed feast belly heavily distending her midsection."
            )

    # 4. Complete Garment- & Posture-Aware Folds / Muffin-Top / Love-Handles / Bosom-Belly / Lap-Overlap
    muf_s = int(anatomy_folds.get("muffin_top_stage", 0))
    lh_s = int(anatomy_folds.get("love_handles_stage", 0))
    rol_s = int(anatomy_folds.get("rolls_stage", 0))
    has_bb = bool(anatomy_folds.get("has_bosom_belly_crease"))
    has_lap = bool(anatomy_folds.get("has_lap_belly_overlap"))
    fold_bits: List[str] = []

    if not one_piece and (sev >= 1 or is_cropped):
        if muf_s == 1:
            fold_bits.append("a soft muffin-top curve cresting gently above her snug waistband")
        elif muf_s == 2:
            fold_bits.append("a plump rounded muffin-top roll spilling visibly over her indented waistband")
        elif muf_s >= 3:
            fold_bits.append("a heavy pillowy muffin-top cushion overhanging her deeply pinched waistband")
    elif muf_s >= 1 and one_piece and sev >= 2:
        fold_bits.append("soft rounded waist and tummy fullness pressing visibly outward against the tight dress waist")

    if lh_s == 1:
        fold_bits.append("gentle soft love-handle curves padding her hip crests")
    elif lh_s == 2:
        fold_bits.append("plush rounded love-handles curving out above both hips")
    elif lh_s >= 3:
        fold_bits.append("wide deeply cushioned love-handles rounding out both flanks")

    if rol_s == 1:
        fold_bits.append("a soft natural horizontal waist crease")
    elif rol_s == 2:
        fold_bits.append("distinct soft horizontal waist rolls in profile")
    elif rol_s >= 3:
        fold_bits.append("deep multi-tiered pillowy waist rolls stacked along her soft midsection")

    if has_bb:
        fold_bits.append("a soft natural crease where her full bust rests warmly against her rounded upper belly")
    if has_lap:
        if is_seated:
            fold_bits.append("her heavy soft lower belly resting warmly across her upper lap and thighs as she sits")
        else:
            fold_bits.append("her wide soft overhanging lower-belly fold draping gently over her upper front thighs")

    folds_sentence = (" Her visible side-profile contours show " + ", ".join(fold_bits) + ".") if fold_bits else ""

    # 5. Expression (strictly forward/viewer-oriented — zero 'over shoulder' rear-turn cues)
    if is_broken or is_u_broken:
        expr_desc = (
            "a startled, deeply flustered anime expression with wide sparkling eyes glancing down toward her parted front fastener, "
            "parted lips in a small embarrassed gasp, a tiny anime sweat-drop at her temple, and a bright rose-crimson blush across her cheeks"
        )
    elif sev == 3:
        expr_desc = (
            "a flustered, self-conscious anime expression with a warm crimson-rose blush across her cheeks and nose bridge as she glances shyly toward the viewer"
        )
    elif sev == 2:
        expr_desc = (
            "a poised yet slightly self-conscious anime expression with a soft rose-pink cheek blush while looking toward the viewer"
        )
    else:
        expr_desc = (
            "a warm, character-authentic anime smile with a gentle natural cheek blush, looking toward the viewer"
        )

    # 6. Full 1-for-1 Outfit Inventory & Malfunction Geometry
    outfit_low_str = outfit.lower()
    outfit_section, fit_mode_badge = _build_qwen3_outfit_and_malfunction(
        outfit=outfit,
        outfit_key=outfit_key,
        underwear=underwear,
        underwear_fit=underwear_fit,
        top_f=top_f,
        bot_f=bot_f,
        is_cropped=is_cropped,
        is_two_piece_lingerie=is_two_piece_lingerie,
        one_piece=one_piece,
        zone=zone,
        sev=sev,
        is_broken=is_broken,
        is_u_broken=is_u_broken,
        gain_kg=gain_kg,
        bloat_cm=bloat_cm,
        bvg=bvg,
    )

    # 7. Venue- & Outfit-Matched Unobstructed Pose, Setting & Explicit Anti-Photo / Anti-Text Guard for Qwen Image 3 Pro
    pose_prose = _adapt_posture_for_qwen3_context(
        raw_pose_prose=raw_pose,
        outfit_low=outfit_low_str,
        outfit_key=outfit_key,
        location_id=location_id,
    )
    loc = LOCATIONS.get(location_id, LOCATIONS["gilded_finch"])
    raw_backdrop = LOCATION_VISUAL_BACKDROPS.get(location_id, loc.get("desc", loc["name"]))
    clean_backdrop = _clean_for_qwen3(raw_backdrop).replace(" — ", ", featuring ")
    season = get_season_for_week(week)
    is_hideaway = int(slot_idx) == AFTER_CLOSE_SLOT_IDX or location_id in PRIVATE_LOCKED_LOCATION_IDS
    if is_hideaway:
        light_desc = "warm candlelit evening ambiance, soft painted golden string-light glow, and crisp warm rim lighting tracing her exact side bust, belly, waist, and hip silhouette"
    else:
        light_desc = f"warm {season['label'].lower()} anime slice-of-life lighting with crisp rim illumination highlighting her front bodice, side belly curve, and illustrated fabric folds"

    has_sheer_panel = any(
        k in outfit_low_str
        for k in ("sheer", "translucent", "mesh", "lace", "chiffon", "tulle", "organza", "gossamer")
    )
    if is_broken:
        opacity_guard = (
            "Render the parted fastener hardware, the indenting cloth edges, and the soft skin puffing through the opening strictly in clean 2D hand-drawn anime ink lineart and smooth cel shading (never realistic skin or macro photo cloth); "
            "outside that single defined break opening and any intentional sheer lace accents, all covered clothing panels stay solid, opaque fabric so skin never bleeds anomalously through covered cloth, and any undergarments or bras stay strictly hidden underneath her outer clothes (never drawn outside covering fabric)."
        )
    elif not has_sheer_panel:
        opacity_guard = (
            "All covered clothing panels are rendered as solid, completely opaque fabric with distinct cloth folds and crisp ink edges "
            "so unexposed skin never bleeds through covered shirts, dresses, or skirts, and all bras and underwear remain completely hidden beneath her outer clothing (never drawn on top of covering garments)."
        )
    else:
        opacity_guard = (
            "Opaque fabric cups, satin panels, and hems keep crisp, solid cloth boundaries clearly distinct from intentional sheer lace, tulle, or mesh panels so skin never bleeds anomalously into solid cloth, and every layer follows natural inside-to-outside dressing order so bras and panties never appear outside any covering robe, shirt, skirt, or shorts."
        )

    hand_visibility_guard = (
        "keeping both complete arms, wrists, hands, and all five separated fingers on each hand cleanly drawn and 100% visible clear of her front torso and waist—never disappearing, never hidden behind her back, and never sunken or tucked into her skin, thighs, or pocketless fabric—with zero foreground tables or counters blocking her chest, waist, stomach, or hips"
    )

    unified_prompt = (
        f"{opening_brief} "
        f"The sole character in frame is a {identity_desc}, drawn with {face_desc} and {expr_desc}. "
        f"She has {body_desc} (strictly locked 1-for-1 to her exact current weight band—neither heavier nor thinner than described). "
        f"{silhouette_ratio_clause} {regional_clause} {belly_state}{folds_sentence} "
        f"{outfit_section} {opacity_guard} "
        f"She {pose_prose}, {hand_visibility_guard}. "
        f"The background behind her is set {clean_backdrop}, bathed in {light_desc}. "
        "The entire image must look like an authentic full-bleed 2D Japanese anime visual-novel CG illustration with clean hand-drawn linework and cel-plus-soft-gradient coloring, not a photograph, cosplay photo, 3D render, or multi-panel character sheet. "
        "Do not include any text, words, captions, labels, logos, signatures, UI elements, or watermarks anywhere in the image."
    )
    dynamic_neg = _build_qwen3_dynamic_negative_prompt(
        gain_kg=gain_kg,
        bvg=bvg,
        bloat_cm=bloat_cm,
        one_piece=one_piece,
        outfit_low=outfit_low_str,
        outfit_key=outfit_key,
        is_cropped=is_cropped,
        is_broken=is_broken,
        sev=sev,
    )
    c_len = len(unified_prompt)

    return {
        "qwen3_model": "Qwen Image 3 Pro",
        "qwen3_pro_v2": "true",
        "qwen3_pro_v3": "true",
        "qwen3_pro_v4": "true",
        "qwen3_pro_v5": "true",
        "qwen3_pro_v6": "true",
        "qwen3_pro_v7": "true",
        "qwen3_pro_v8": "true",
        "qwen3_pro_v9": "true",
        "qwen3_pro_v10": "true",
        "qwen3_pro_v11": "true",
        "qwen3_pro_v12": "true",
        "qwen3_pro_v13": "true",
        "angle_45_90_locked": "true",
        "flux_unified_prompt": unified_prompt,
        "flux_subtle_prompt": unified_prompt,
        "flux_negative_prompt": dynamic_neg,
        "flux_band_label": band_label,
        "flux_progress_summary": f"{progress_summary} · Active Bloat: {bloat_tier_tag}",
        "flux_fit_mode_badge": fit_mode_badge,
        "flux_budget_badge": f"{c_len:,} / 10,000 chars · {angle_deg}° Front-Side Lock",
    }


def build_visual_depiction_prompt(
    spec: Dict[str, Any],
    metrics: Dict[str, Any],
    outfit: str,
    outfit_key: str,
    outfit_fit: Dict[str, Any],
    underwear: str,
    underwear_fit: Dict[str, Any],
    anatomy_folds: Dict[str, Any],
    posture: Dict[str, str],
    malfunction: Dict[str, Any],
    live_fit_action: str,
    location_id: str,
    week: int,
    day: int,
    slot_idx: int,
) -> str:
    """
    Returns the unified Venice AI `Qwen Image 3 Pro` / `Qwen Image 3` prompt string.
    """
    bundle = build_venice_flux3_prompt_bundle(
        spec=spec,
        metrics=metrics,
        outfit=outfit,
        outfit_key=outfit_key,
        outfit_fit=outfit_fit,
        underwear=underwear,
        underwear_fit=underwear_fit,
        anatomy_folds=anatomy_folds,
        posture=posture,
        malfunction=malfunction,
        live_fit_action=live_fit_action,
        location_id=location_id,
        week=week,
        day=day,
        slot_idx=slot_idx,
    )
    return bundle["flux_unified_prompt"]

def describe_female_character(
    char_state: Dict[str, Any],
    location_id: str,
    week: int,
    day: int = 1,
    slot_idx: int = 0,
    seed: int = 2026,
    wardrobe_override: str = "auto",
    posture_override: str = "auto",
    underwear_override: str = "auto",
    persist_break: bool = False,
    active_event: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Generates physical, Body Fat %, diversified 30–51 outfit wardrobe, 5–6 underwear sets,
    build-specific rolls/folds/love-handles/muffin-tops, persistent broken-today & permanent replacement fit,
    Delphine's Stage 3–4 & Stage 5+ hideaway habits, dynamic posture (6 per girl),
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
        slot_idx=slot_idx,
        char_state=char_state,
        active_event=active_event,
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
        outfit_label=outfit_label,
        char_state=char_state,
        persist_break=persist_break,
    )
    # Re-fetch per-outfit fit metrics AFTER evaluate_wardrobe_malfunction in case it just broke on this turn!
    outfit_fit = get_outfit_fit_metrics(char_state, outfit_key, metrics)
    anatomy_folds = compute_regional_folds_and_rolls(
        cid=cid,
        true_gain_kg=metrics["true_gain_kg"],
        body_fat_pct=metrics["body_fat_pct"],
        delta_bust_cm=metrics["delta_bust_cm"],
        delta_waist_cm=metrics["delta_waist_cm"],
        delta_hips_cm=metrics["delta_hips_cm"],
        bloat_waist_cm=metrics["bloat_waist_cm"],
        live_tension_kg=outfit_fit["live_tension_kg"],
    )
    metrics = dict(metrics)
    metrics["anatomy_folds"] = anatomy_folds
    metrics["resting_fit_status"] = outfit_fit["resting_fit_status"]
    metrics["fit_status"] = outfit_fit["fit_status"]

    u_key, u_label, u_desc = select_character_underwear(
        cid=cid,
        outfit_key=outfit_key,
        week=week,
        day=day,
        slot_idx=slot_idx,
        seed=seed,
        override=underwear_override,
        char_state=char_state,
    )
    u_fit = evaluate_underwear_fit(
        cid=cid,
        underwear_desc=u_desc,
        underwear_key=u_key,
        underwear_label=u_label,
        metrics=metrics,
        anatomy_folds=anatomy_folds,
        char_state=char_state,
        persist_break=persist_break,
    )
    delphine_habit = get_delphine_stage_habit_note(
        cid=cid,
        stage=stage,
        slot_idx=slot_idx,
        location_id=location_id,
        week=week,
        day=day,
        true_gain_kg=metrics["true_gain_kg"],
        char_state=char_state,
        active_event=active_event,
    )
    possessive_quirk = get_heroine_possessive_quirk(
        cid=cid,
        true_gain_kg=metrics["true_gain_kg"],
        stage=stage,
        private_days=int(char_state.get("private_days_with_leo", 0)),
        slot_idx=slot_idx,
        location_id=location_id,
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
    loc_info = LOCATIONS.get(location_id, LOCATIONS["gilded_finch"])
    season_info = get_season_for_week(week)
    weather_info = get_daily_canadian_weather(week, day)
    header_prose = (
        f"**{spec['name']}** ({spec['age']}, {spec['major']}, {spec['height_cm']:.0f} cm) catches the light with "
        f"{spec['hair']}, {spec['eyes']}, and {spec['skin']}."
    )

    hang_note = ""
    if metrics.get("satiety_hangover", 0.0) >= 0.52 and metrics["stomach_bloat_kg"] < 0.08:
        hang_note = f" *(Post-feast satiety hangover: only {metrics['appetite_readiness_pct']}% hungry after pushing past her limit!)*"
    elif metrics.get("satiety_hangover", 0.0) >= 0.16 and metrics["stomach_bloat_kg"] < 0.08:
        hang_note = f" *(Lingering post-feast fullness: appetite reduced to {metrics['appetite_readiness_pct']}%.)*"

    outfit_clean = _strip_leading_article(outfit)
    folds_sentence = f" {anatomy_folds['prose_clause']}" if anatomy_folds.get("prose_clause") else ""
    rep_tag = (
        f" *(upsized permanent replacement #{outfit_fit['times_replaced']})*"
        if outfit_fit["times_replaced"] > 0 and not outfit_fit["is_broken_today"]
        else ""
    )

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
            f"Wearing {outfit}{rep_tag} ({u_fit['prose']}), the fabric drapes cleanly with effortless breathing room and a flat, unbloated "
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
            f"**Temporary Bloat Only:** Although she hasn't gained real body fat or permanent rolls yet, {bloat_detail} has temporarily "
            f"distended her waist from {metrics['resting_waist_cm']:.1f} cm out to **{metrics['waist_cm']:.1f} cm "
            f"(+{metrics['bloat_waist_cm']:.1f} cm bloat)**. Wearing {outfit} ({u_fit['prose']}), it still fits her trim hips and shoulders cleanly, "
            f"yet feels {outfit_fit['fit_status'].lower()} right across her warm, rounded post-pastry tummy—most of that physical volume "
            f"will fade away as water/digestion{conv_clause}."
        )

    else:
        gain_pattern = spec.get("gain_pattern_prose", "")
        gain_sentence = f" {gain_pattern[0].upper()}{gain_pattern[1:]}." if gain_pattern else ""
        thigh_note = f" ({metrics['thigh_cm']:.0f} cm thighs)"
        if stage <= 1:
            s1_detail = (
                "having lost her sharp midriff definition with a tiny, subtle lower-belly pooch just starting to show near the late end of Stage 1"
                if metrics["true_gain_kg"] >= 3.6
                else "having lost her crisp abdominal definition into a smooth un-toned midsection without any huge tells yet"
            )
            physique_prose = (
                f"At a permanent tissue weight of {metrics['true_weight_kg']:.1f} kg ({metrics['true_weight_lbs']:.1f} lbs, "
                f"+{metrics['true_gain_kg']:.1f} kg real tissue | {bf_str}, {bf_delta_str}), she sits at {metrics['bust_cm']:.0f}-{metrics['resting_waist_cm']:.0f}-{metrics['hips_cm']:.0f} cm "
                f"empty-stomach proportions{thigh_note}—{s1_detail}.{gain_sentence}{folds_sentence}"
            )
        elif stage == 2:
            physique_prose = (
                f"Tipping a permanent {metrics['true_weight_kg']:.1f} kg ({metrics['true_weight_lbs']:.1f} lbs, "
                f"+{metrics['true_gain_kg']:.1f} kg real tissue | {bf_str}, {bf_delta_str}), her gradual gain is becoming more and more visible across "
                f"a soft rounded lower-tummy curve, fuller thighs, and {metrics['bust_cm']:.0f}-{metrics['resting_waist_cm']:.0f}-{metrics['hips_cm']:.0f} cm "
                f"resting curves{thigh_note} that stay with her even first thing in the morning.{gain_sentence}{folds_sentence}"
            )
        elif stage == 3:
            physique_prose = (
                f"At {metrics['true_weight_kg']:.1f} kg of true permanent mass ({metrics['true_weight_lbs']:.1f} lbs, "
                f"+{metrics['true_gain_kg']:.1f} kg real tissue | {bf_str}, {bf_delta_str}), her frame has blossomed into "
                f"top-to-bottom softness ({metrics['bust_cm']:.0f}-{metrics['resting_waist_cm']:.0f}-{metrics['hips_cm']:.0f} cm resting{thigh_note})—plump "
                f"cheeks, cushioned upper arms, generous hips, and a permanent soft tummy.{gain_sentence}{folds_sentence}"
            )
        elif stage == 4:
            physique_prose = (
                f"Carrying {metrics['true_weight_kg']:.1f} kg of permanent chubby-curvy fullness ({metrics['true_weight_lbs']:.1f} lbs, "
                f"+{metrics['true_gain_kg']:.1f} kg real tissue | {bf_str}, {bf_delta_str}), her resting proportions stand at "
                f"{metrics['bust_cm']:.0f}-{metrics['resting_waist_cm']:.0f}-{metrics['hips_cm']:.0f} cm{thigh_note} with a soft double-curve under "
                f"her chin and pillowy waist rolls even before breakfast.{gain_sentence}{folds_sentence}"
            )
        elif stage == 5:
            physique_prose = (
                f"Now at a luxuriantly plump {metrics['true_weight_kg']:.1f} kg of permanent tissue ({metrics['true_weight_lbs']:.1f} lbs, "
                f"+{metrics['true_gain_kg']:.1f} kg real tissue | {bf_str}, {bf_delta_str}), her "
                f"{metrics['bust_cm']:.0f}-{metrics['resting_waist_cm']:.0f}-{metrics['hips_cm']:.0f} cm curves{thigh_note}, rosy round cheeks, "
                f"and soft rounded belly rest permanently against her lap 24/7.{gain_sentence}{folds_sentence}"
            )
        elif stage == 6:
            physique_prose = (
                f"Swelling to a deeply plump {metrics['true_weight_kg']:.1f} kg of permanent mass ({metrics['true_weight_lbs']:.1f} lbs, "
                f"+{metrics['true_gain_kg']:.1f} kg real tissue | {bf_str}, {bf_delta_str}), cushioned double-tiered waist rolls, "
                f"dimpled upper arms, wide {metrics['hips_cm']:.0f} cm hips, and a heavy, rounded belly fill out her "
                f"{metrics['bust_cm']:.0f}-{metrics['resting_waist_cm']:.0f}-{metrics['hips_cm']:.0f} cm silhouette{thigh_note} around the clock.{gain_sentence}{folds_sentence}"
            )
        elif stage == 7:
            physique_prose = (
                f"Weighing a heavily voluptuous {metrics['true_weight_kg']:.1f} kg of real permanent tissue ({metrics['true_weight_lbs']:.1f} lbs, "
                f"+{metrics['true_gain_kg']:.1f} kg real tissue | {bf_str}, {bf_delta_str}), her doughy-soft "
                f"{metrics['bust_cm']:.0f}-{metrics['resting_waist_cm']:.0f}-{metrics['hips_cm']:.0f} cm figure{thigh_note} sways warmly with every step—"
                f"full round cheeks framing a permanent soft under-chin curve while her plush belly drapes heavily across her lap.{gain_sentence}{folds_sentence}"
            )
        elif stage == 8:
            physique_prose = (
                f"Carrying a lavishly heavy, pillowy-round {metrics['true_weight_kg']:.1f} kg of permanent curves ({metrics['true_weight_lbs']:.1f} lbs, "
                f"+{metrics['true_gain_kg']:.1f} kg real tissue | {bf_str}, {bf_delta_str}), her expansive "
                f"{metrics['bust_cm']:.0f}-{metrics['resting_waist_cm']:.0f}-{metrics['hips_cm']:.0f} cm frame{thigh_note} features deeply cushioned shoulders, "
                f"thick plush thighs brushing together, and a broad, soft apron of permanent belly fullness even on an empty morning stomach.{gain_sentence}{folds_sentence}"
            )
        else:
            physique_prose = (
                f"At a sumptuously massive, ultra-plump {metrics['true_weight_kg']:.1f} kg of permanent tissue ({metrics['true_weight_lbs']:.1f} lbs, "
                f"+{metrics['true_gain_kg']:.1f} kg real tissue | {bf_str}, {bf_delta_str} — over +50 kg of lasting indulgence!), her "
                f"breathtakingly wide {metrics['bust_cm']:.0f}-{metrics['resting_waist_cm']:.0f}-{metrics['hips_cm']:.0f} cm curves{thigh_note}, "
                f"plush rosy cheeks, heavy bust, and deep, pillowy belly rolls dominate every booth and counter stool 24/7.{gain_sentence}{folds_sentence}"
            )

        if bvg == "actual_gain_unbloated":
            fit_prose = (
                f"**100% Permanent Curves (Zero Active Bloat):** Even on a settled, unbloated stomach (+{metrics['bloat_waist_cm']:.1f} cm bloat), "
                f"her {outfit_clean}{rep_tag} sits at **{outfit_fit['resting_fit_status'].lower()}** across her fuller hips, chest, and "
                f"{metrics['resting_waist_cm']:.1f} cm waist ({u_fit['prose']})—proving it isn't temporary coffee fullness anymore.{hang_note}"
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
                f"**Permanent Gain + Active Bloat:** On top of {outfit}{rep_tag} already sitting at *{outfit_fit['resting_fit_status'].lower()}* "
                f"on an empty stomach ({u_fit['prose']}), +{metrics['total_bloat_kg']:.2f} kg of fresh treat bloat{cap_note} pushes her waist from "
                f"{metrics['resting_waist_cm']:.1f} cm out to **{metrics['waist_cm']:.1f} cm (+{metrics['bloat_waist_cm']:.1f} cm)**, "
                f"escalating her waistband to **{outfit_fit['fit_status'].lower()}**!"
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
    time_lighting = (
        "candlelit after-close ambiance"
        if (int(slot_idx) == AFTER_CLOSE_SLOT_IDX or location_id == "vauclair_alcove")
        else f"{season_info['label']} ({weather_info['condition']})"
    )
    expr_cue = (
        "wide-eyed and crimson-faced in sudden flustered alarm"
        if (outfit_fit.get("is_broken_today") or int(malfunction.get("severity", 0)) >= 4)
        else "deeply flushed and self-consciously trying to stay composed"
        if int(malfunction.get("severity", 0)) == 3
        else "poised with a warm pink blush across her cheeks"
        if int(malfunction.get("severity", 0)) == 2
        else "relaxed and naturally expressive"
    )
    action_prose = (
        f" Right now at **{loc_info['name']}** ({time_lighting} · *{posture['label']}*), "
        f"looking {expr_cue}, she {posture['prose']}, and {live_fit_action}."
    )
    in_delphine_priv_ctx = (
        int(slot_idx) == AFTER_CLOSE_SLOT_IDX
        or location_id in ("vauclair_alcove", "vauclair_vip_suite")
        or bool(active_event and active_event.get("kind") == "delphine_private")
    )
    extra_habit_blocks: List[str] = []
    if delphine_habit and (in_delphine_priv_ctx or delphine_habit.get("daytime_sneak_active")):
        extra_habit_blocks.append(delphine_habit["spotlight_prose"])
    if possessive_quirk and not (cid == "delphine" and in_delphine_priv_ctx):
        extra_habit_blocks.append(possessive_quirk["spotlight_prose"])
    habit_suffix = ("\n\n" + "\n\n".join(extra_habit_blocks)) if extra_habit_blocks else ""
    flux_bundle = build_venice_flux3_prompt_bundle(
        spec=spec,
        metrics=metrics,
        outfit=outfit,
        outfit_key=outfit_key,
        outfit_fit=outfit_fit,
        underwear=u_desc,
        underwear_fit=u_fit,
        anatomy_folds=anatomy_folds,
        posture=posture,
        malfunction=malfunction,
        live_fit_action=live_fit_action,
        location_id=location_id,
        week=week,
        day=day,
        slot_idx=slot_idx,
    )
    visual_prompt = flux_bundle["flux_subtle_prompt"]

    return {
        "id": cid,
        "name": spec["name"],
        "emoji": spec["emoji"],
        "metrics": metrics,
        "outfit_key": outfit_key,
        "outfit_label": outfit_label,
        "outfit_category": get_outfit_category_info(outfit_key),
        "outfit": outfit,
        "outfit_fit": outfit_fit,
        "underwear_key": u_key,
        "underwear_label": u_label,
        "underwear": u_desc,
        "underwear_fit": u_fit,
        "anatomy_folds": anatomy_folds,
        "delphine_habit": delphine_habit,
        "possessive_quirk": possessive_quirk,
        "posture": posture,
        "wardrobe_malfunction": malfunction,
        "micro_actions": sol,
        "voice_short": voice_profile["voice_short"],
        "denial_mode": denial_mode,
        "full_description": f"{header_prose} {physique_prose} {fit_prose}{action_prose}{habit_suffix}",
        "visual_prompt": visual_prompt,
        "flux_prompt_bundle": flux_bundle,
        "denial_quote": denial_line,
    }
