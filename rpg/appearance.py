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
    "saskia_private_1": "🔭 Saskia Revealing Private #1: Low Off-Shoulder Constellation Micro-Crop & Starry Booty Shorts",
    "saskia_private_2": "🔭 Saskia Revealing Private #2: Plunging Twilight-Violet Tie-Under-Bust Top & Micro-Shorts",
    "saskia_private_3": "🔭 Saskia Revealing Private #3: Crescent-Clasp Indigo Velvet Plunge Cami & Celestial Micro-Skirt",
    "saskia_private_4": "🔭 Saskia Revealing Private #4: Sheer Star-Mesh Bolero, Satin Plunge Bralette & Velvet Shorts",
    "saskia_private_5": "🔭 Saskia Revealing Private #5: Backless Moonlight Keyhole Halter Crop & Midnight Tap Shorts",
    "saskia_private_6": "🔭 Saskia Revealing Private #6: Cosmic-Violet Sheer-Lace Babydoll Slip & Ruffled Micro-Shorts",
    "saskia_private_7": "🔭 Saskia Revealing Private #7: Single-Star-Pin Cropped Cardigan, Lace Plunge Demi & Shorts",
    "saskia_private_8": "🔭 Saskia Revealing Private #8: Deep-Scoop Indigo Velvet Corset Crop & Sheer-Panel Leggings",
    "saskia_private_9": "🔭 Saskia Revealing Private #9: Strappy Crisscross Starlight Satin Crop & Velvet Mini-Skort",
    "saskia_private_10": "🔭 Saskia Revealing Private #10: Parted Midnight-Velvet Observatory Robe & Twilight Lace Plunge Set",
    "saskia_private_11": "🔭 Saskia Revealing Private #11: Silver-Button Midnight Crop Cardigan, Star-Lace Bra & Velvet Shorts",
    "saskia_private_12": "🔭 Saskia Revealing Private #12: Side-Zipped Starry Twilight-Violet Corset Crop & Tap Shorts",
    "saskia_private_13": "🔭 Saskia Revealing Private #13: Off-Shoulder Moonlight Wrap Crop & Buttoned Corduroy Shorts",
    "saskia_private_14": "🔭 Saskia Revealing Private #14: Crescent-Clasp Indigo Velvet Plunge Cami & Starry Mini-Skort",
    "saskia_private_15": "🔭 Saskia Revealing Private #15: Front-Hooked Celestial Lace Bustier, Fleece Shrug & Satin Shorts",
    "saskia_private_16": "🔭 Saskia Revealing Private #16: Tie-Front Cosmic-Plum Chiffon Crop & Midnight Lounge Leggings",
    "saskia_private_17": "🔭 Saskia Revealing Private #17: Half-Buttoned Starlight Waffle Crop Henley & Violet Velvet Shorts",
    "saskia_private_18": "🔭 Saskia Revealing Private #18: Backless Sapphire Satin Halter Crop & Side-Zip Velvet Mini-Skirt",
    "saskia_private_19": "🔭 Saskia Revealing Private #19: Twilight-Blue Star-Lace Plunge Short Satin Slip Dress",
    "saskia_private_20": "🔭 Saskia Revealing Private #20: Ribbon-Tied Indigo Satin Bandeau, Constellation Shrug & Shorts",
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


def _detect_garment_fasteners(outfit: str) -> Dict[str, str]:
    """Extracts concrete fasteners, waistbands, and cover-up props from any of the 261 outfits."""
    low = outfit.lower()
    is_cropped_top = any(
        k in low
        for k in (
            "crop top", "cropped ", "crop sweater", "cropped-wrap", "baby tee", "racerback crop", "micro-crop", "crop tank", "crop vest", "crop cami", "crop jersey", "bralette", "bandeau",
        )
    )

    if "pearl" in low and "button" in low:
        top_fastener = "delicate pearl buttons and cropped hem" if is_cropped_top else "delicate pearl blouse buttons"
    elif "toggle" in low:
        top_fastener = "horn duffle-coat toggles and inner knit buttons"
    elif "blazer" in low or "coatigan" in low:
        top_fastener = "tailored blazer buttons and chest lapels"
    elif "tweed jacket" in low or "bouclé" in low:
        top_fastener = "hook-and-eye tweed jacket front clasps"
    elif "trench" in low:
        top_fastener = "double-breasted trench belt and buttons"
    elif "double-breasted" in low or "waistcoat" in low or ("vest" in low and "buttoned" in low):
        top_fastener = "structured waistcoat buttons"
    elif "tie-front" in low:
        top_fastener = "knotted tie-front bodice ribbons and cropped under-bust hem"
    elif "cardigan" in low:
        top_fastener = "cropped cardigan buttons and rib-knit hem" if is_cropped_top else "front cardigan buttons"
    elif "quarter-zip" in low or "half-zip" in low or "zip" in low or "parka" in low or "puffer" in low or "track jacket" in low:
        top_fastener = "cropped quarter-zip slider and under-bust hem" if is_cropped_top else "front zipper slider"
    elif "henley" in low:
        top_fastener = "buttoned henley placket and cropped waffle-knit hem" if is_cropped_top else "buttoned henley chest placket"
    elif "wrap" in low or "sash" in low or "belted" in low or "cinched" in low:
        top_fastener = "cropped wrap-front tie and under-bust hem" if is_cropped_top else "cinched waist sash and bodice wrap"
    elif "bustier" in low:
        top_fastener = "sheer lace sweetheart bustier hooks and underwire cups"
    elif "slip dress" in low or ("plunging" in low and "camisole" in low):
        top_fastener = "plunging velvet bust cups and thin gold chain straps"
    elif "plunge halter" in low or "halter" in low:
        top_fastener = "low-cut halter neck clasp and side bust seams"
    elif "keyhole" in low or "bodycon" in low:
        top_fastener = "deep keyhole neckline clasp and clinging bodycon chest seams"
    elif "peignoir" in low or "bralette-and-tap-short" in low or "satin robe" in low or "kimono" in low:
        top_fastener = "loosely knotted silk wrap sash and plunging neckline clasp"
    elif "babydoll" in low or "chemise" in low:
        top_fastener = "sheer plunging under-bust satin ribbon tie and bodice seams"
    elif "bodysuit" in low:
        top_fastener = "sheer lace bodysuit plunge seams and knotted silk shirt buttons"
    elif "overall" in low or "jumpsuit" in low:
        top_fastener = "structured bodice straps and waist buttons"
    elif "milkmaid" in low or "pinafore" in low or "sundress" in low or "shirtdress" in low:
        top_fastener = "fitted bodice seams and front buttons"
    elif "corset" in low or "gown" in low or "bodice" in low or "sheath" in low:
        top_fastener = "tailored bodice side-zipper and bust seams"
    elif "button-down" in low or "oxford shirt" in low or "poplin shirt" in low or "blouse" in low:
        top_fastener = "tailored blouse front buttons"
    elif is_cropped_top:
        top_fastener = "cropped under-bust rib-knit hem and chest seams"
    else:
        top_fastener = "ribbed knit hem and chest seams"

    if "leggings" in low or "yoga pants" in low:
        bottom_fastener = "high-waist stretch leggings waistband and outer hip seam"
    elif "joggers" in low or "sweatpants" in low:
        bottom_fastener = "high-rise jogger drawstring waistband and hip seam"
    elif "skort" in low:
        bottom_fastener = "fitted athletic skort side-zipper and inner short seam"
    elif "pleated" in low and "skirt" in low or "tartan" in low or "plaid" in low and "skirt" in low:
        bottom_fastener = "pleated skirt side-hook and zipper"
    elif "skirt" in low:
        bottom_fastener = "high-waisted skirt button and side seam"
    elif "jeans" in low or "denim" in low:
        bottom_fastener = "denim jeans top fly button and waistband"
    elif "culottes" in low or "chinos" in low or "trousers" in low or "slacks" in low or "cigarette pants" in low or "ankle pants" in low or "breeches" in low:
        bottom_fastener = "tailored trouser clasp and fly button"
    elif "bike shorts" in low or "shorts" in low or "tap-short" in low:
        bottom_fastener = "snug short waistband and outer hip seam"
    elif "jumpsuit" in low or "overall" in low:
        bottom_fastener = "tailored waist-to-hip side seam"
    elif "slip dress" in low or "bodycon" in low:
        bottom_fastener = "bias-cut thigh-slit hip seam"
    elif "gown" in low or "dress" in low:
        bottom_fastener = "fitted waist-to-hip dress seam"
    else:
        bottom_fastener = "tailored high-rise waistband"

    return {
        "top_fastener": top_fastener,
        "bottom_fastener": bottom_fastener,
        "is_cropped_top": is_cropped_top,
    }


CHARACTER_POSTURES: Dict[str, List[Dict[str, str]]] = {
    "delphine": [
        {
            "id": "counter_perch",
            "label": "Side-Profile High Espresso Stool Perch",
            "stress_zone": "waist",
            "prose": (
                "perches completely sideways in full side-profile on an open backless high stool with her hands resting behind her "
                "on the seat rim, sweeping her champagne-blonde hair back over her far shoulder while glancing over her near shoulder "
                "so her full side silhouette, midsection, and waistband stay completely unobstructed"
            ),
        },
        {
            "id": "forward_lean",
            "label": "Three-Quarter Open-Floor Couture Stance",
            "stress_zone": "bust",
            "prose": (
                "stands free in open café floor space turned three-quarters to the side with her weight shifted onto her back heel "
                "and one hand tucked lightly behind her hip, holding her chin tilted gracefully over her shoulder with nothing "
                "blocking her bodice, stomach, or hem"
            ),
        },
        {
            "id": "booth_lounge",
            "label": "Side-Angled Velvet Bench Sit",
            "stress_zone": "hips",
            "prose": (
                "sits turned sideways at a forty-five-degree angle on the edge of a sunlit velvet bench with no table in front of her, "
                "resting one gloved palm beside her thigh and her other hand lightly on the cushion behind her so her full midsection "
                "and hip silhouette remain clearly visible"
            ),
        },
        {
            "id": "standing_poise",
            "label": "Full Side-Profile Paris Runway Pause",
            "stress_zone": "zipper",
            "prose": (
                "stands tall in full side-profile in the open aisle away from any display case, one knee softly ahead of the other "
                "and her designer strap hooked over her far wrist behind her hip, glancing sideways toward the viewer with crisp "
                "Paris-salon poise"
            ),
        },
        {
            "id": "side_cross",
            "label": "Three-Quarter Crossed-Ankle Bistro Chair Pose",
            "stress_zone": "hips",
            "prose": (
                "sits turned three-quarters sideways on an open bistro chair with her ankles crossed cleanly to the side and her hands "
                "resting on the wooden seat edge beside her thighs, keeping her entire torso and skirt fit completely unobstructed"
            ),
        },
        {
            "id": "outdoor_winter",
            "label": "Side-Profile Frosty Promenade Stance",
            "stress_zone": "midriff",
            "prose": (
                "pauses mid-stroll in full side-profile on the open snowy walkway, holding her takeaway cup down at her far side "
                "with her cashmere scarf tossed cleanly back over her shoulder so her full coat silhouette and midsection remain in plain sight"
            ),
        },
    ],
    "nessa": [
        {
            "id": "booth_lounge",
            "label": "Three-Quarter Relaxed Corner Bench Sit",
            "stress_zone": "waist",
            "prose": (
                "sits turned three-quarters to the side on an open wooden bench with no table blocking her lap, resting one hand "
                "loosely on the seat behind her hip and glancing sideways with a slow, knowing grin"
            ),
        },
        {
            "id": "side_cross",
            "label": "Full Side-Profile Tucked-Boot Bench Pose",
            "stress_zone": "hips",
            "prose": (
                "turns completely sideways in full side-profile on the cushioned bench with one boot tucked neatly under her knee "
                "and her ceramic mug held off to her far side, leaving her entire torso, waist, and hips completely unobstructed"
            ),
        },
        {
            "id": "forward_lean",
            "label": "Three-Quarter Open-Floor Teasing Stance",
            "stress_zone": "bust",
            "prose": (
                "stands free in open café space angled forty-five degrees to the side with her psychology reader dangling down by "
                "her far thigh and one eyebrow raised over her shoulder in delighted spectator mode"
            ),
        },
        {
            "id": "counter_perch",
            "label": "Side-Profile Swivel Stool Perch",
            "stress_zone": "waist",
            "prose": (
                "sits turned completely sideways on an open backless counter stool with one elbow hooked back toward the rear edge "
                "and her free hand resting on her outer thigh, showcasing her unobstructed side profile"
            ),
        },
        {
            "id": "standing_poise",
            "label": "Three-Quarter Casual Walk-Pause Stance",
            "stress_zone": "zipper",
            "prose": (
                "stands completely upright and free in the open café walkway turned three-quarters to the side, one thumb hooked "
                "into her back pocket with laid-back warmth and zero furniture near her torso"
            ),
        },
        {
            "id": "outdoor_winter",
            "label": "Side-Profile Frosty Quad Stroll Pause",
            "stress_zone": "midriff",
            "prose": (
                "stands in crisp side-profile on the open snowy quad with her warm cup held low at her far side and her knit scarf "
                "wrapped snugly around her neck only, leaving her full winter silhouette completely clear"
            ),
        },
    ],
    "ione": [
        {
            "id": "forward_lean",
            "label": "Three-Quarter Post-Workout Open Stance",
            "stress_zone": "bust",
            "prose": (
                "stands free in open floor space turned three-quarters to the side with her shoulders rolled back and both hands "
                "resting loosely behind her waist, glancing sideways with bright post-practice energy"
            ),
        },
        {
            "id": "standing_poise",
            "label": "Full Side-Profile Overhead Athlete Stretch",
            "stress_zone": "midriff",
            "prose": (
                "stands in full side-profile in the open aisle lacing her fingers high overhead in an unselfconscious athlete's "
                "stretch, lifting her ribs cleanly so her entire unobstructed side silhouette, midsection, and waistband are in clear view"
            ),
        },
        {
            "id": "counter_perch",
            "label": "Side-Profile Open Stool Perch",
            "stress_zone": "hips",
            "prose": (
                "sits turned completely sideways on an open backless counter stool with both hands bracing the seat edge behind her "
                "hips and her gym bag on the floor by her sneakers, leaving her full side silhouette unobstructed"
            ),
        },
        {
            "id": "booth_lounge",
            "label": "Three-Quarter Relaxed Refuel Bench Sit",
            "stress_zone": "waist",
            "prose": (
                "sits turned three-quarters sideways on an open cushioned bench with no table in front of her, draping one arm "
                "back along the backrest rail in warm, well-fed athletic contentment"
            ),
        },
        {
            "id": "side_cross",
            "label": "Three-Quarter Hands-on-Hips Sideline Stance",
            "stress_zone": "zipper",
            "prose": (
                "stands free in open space turned forty-five degrees to the side with her hands planted back on her outer hips "
                "and elbows angled behind her, scanning the room sideways with her burgundy-red hair catching the light"
            ),
        },
        {
            "id": "outdoor_winter",
            "label": "Full Side-Profile Rink-Side Athlete Stance",
            "stress_zone": "zipper",
            "prose": (
                "stands in full side-profile beside the open snowy walkway, shifting her weight lightly from boot to boot with "
                "her mittened hands relaxed at her sides and her head turned sideways in a cheerful grin"
            ),
        },
    ],
    "maelys": [
        {
            "id": "side_cross",
            "label": "Side-Profile Feline Chair Leg-Cross",
            "stress_zone": "hips",
            "prose": (
                "sits turned completely sideways in full side-profile on an open minimalist café chair with one leg crossed smoothly "
                "over the other and her hands resting lightly on the chair edge behind her hip, gazing sidelong with feline stillness"
            ),
        },
        {
            "id": "standing_poise",
            "label": "Three-Quarter Gallery-Observer Stance",
            "stress_zone": "zipper",
            "prose": (
                "stands completely free in open gallery-style floor space turned three-quarters to the side with both arms relaxed "
                "at her sides and her chin angled gracefully over her near shoulder, missing nothing in the room"
            ),
        },
        {
            "id": "booth_lounge",
            "label": "Three-Quarter Velvet Armchair Perch",
            "stress_zone": "waist",
            "prose": (
                "sits turned forty-five degrees sideways on the front half of a low velvet armchair with her designer handbag set "
                "on the cushion behind her hip rather than her lap, leaving her full torso and waist completely unobstructed"
            ),
        },
        {
            "id": "forward_lean",
            "label": "Full Side-Profile Composed Standing Pause",
            "stress_zone": "bust",
            "prose": (
                "stands tall in full side-profile in the open sunlit aisle with her fingers loosely laced behind her lower back "
                "and her raven bob framing a cool, unreadable sidelong half-smile"
            ),
        },
        {
            "id": "counter_perch",
            "label": "Three-Quarter Bar-Stool Silhouette",
            "stress_zone": "hips",
            "prose": (
                "perches at a composed forty-five-degree side angle on an open backless end stool, tucking her raven bob behind "
                "her near ear with one hand while her other hand rests beside her hip on the stool"
            ),
        },
        {
            "id": "outdoor_winter",
            "label": "Full Side-Profile Belted Coat Promenade",
            "stress_zone": "midriff",
            "prose": (
                "stands in crisp full side-profile beneath the open lantern-lit snowfall with her hands slipped into her coat's "
                "side pockets behind the hip line, exhaling a slow ribbon of silver vapor while looking sideways"
            ),
        },
    ],
    "elowen": [
        {
            "id": "counter_perch",
            "label": "Side-Profile Swinging-Legs Stool Perch",
            "stress_zone": "waist",
            "prose": (
                "sits turned completely sideways in full side-profile on an open tall stool swinging her legs cheerfully, gripping "
                "the stool rim beside her hips while turning her head with a bright smile as her satin ribbon bobs"
            ),
        },
        {
            "id": "forward_lean",
            "label": "Three-Quarter Tiptoe Excitement Stance",
            "stress_zone": "midriff",
            "prose": (
                "rises eagerly onto her tiptoes in open café floor space turned three-quarters to the side with her arms angled "
                "happily behind her back, her sky-blue eyes sparkling sideways over her shoulder"
            ),
        },
        {
            "id": "booth_lounge",
            "label": "Three-Quarter Open Bench Sketchbook Sit",
            "stress_zone": "hips",
            "prose": (
                "sits turned forty-five degrees sideways on an open warm bench with her Art History sketchbook resting on the seat "
                "beside her rather than in front of her, wiggling her shoulders happily with her entire silhouette clear"
            ),
        },
        {
            "id": "standing_poise",
            "label": "Full Side-Profile Hands-Behind-Back Twirl",
            "stress_zone": "bust",
            "prose": (
                "stands free in open space turned in full side-profile with her hands clasped brightly behind her back, rocking "
                "lightly from heel to toe while beaming back over her shoulder with little-sister sunshine"
            ),
        },
        {
            "id": "side_cross",
            "label": "Three-Quarter Knees-Together Bistro Sit",
            "stress_zone": "hips",
            "prose": (
                "sits turned three-quarters to the side on an open bistro chair with her knees pressed neatly together and her "
                "palms resting lightly on her outer thighs, giggling sideways with nothing obstructing her torso"
            ),
        },
        {
            "id": "outdoor_winter",
            "label": "Three-Quarter Snowy Mitten Wave Stance",
            "stress_zone": "zipper",
            "prose": (
                "bounces lightly in crisp three-quarter side angle on the open snowy path with rosy pink cheeks, holding her warm "
                "pastry bag down at her far side while waving brightly with her other mitten"
            ),
        },
    ],
    "yselle": [
        {
            "id": "booth_lounge",
            "label": "Side-Profile Ruler-Straight Bench Posture",
            "stress_zone": "waist",
            "prose": (
                "sits turned completely sideways in full side-profile on an open wooden bench with ruler-straight parliamentary "
                "posture and her hands folded neatly behind her hip on the seat, her waist-length silver hair cascading down her back"
            ),
        },
        {
            "id": "standing_poise",
            "label": "Three-Quarter Parliamentary Standing Stance",
            "stress_zone": "bust",
            "prose": (
                "stands free in open floor space turned three-quarters to the side with immaculate upright posture, hands clasped "
                "behind her lower back and her chin level as she glances sidelong with composed authority"
            ),
        },
        {
            "id": "side_cross",
            "label": "Three-Quarter Academic Ankle-Cross Sit",
            "stress_zone": "hips",
            "prose": (
                "sits turned forty-five degrees sideways on an open wooden chair with one ankle crossed precisely behind the other "
                "and her philosophy volume resting on the seat beside her, keeping her entire waist and bodice unobstructed"
            ),
        },
        {
            "id": "forward_lean",
            "label": "Full Side-Profile Analytical Standing Pause",
            "stress_zone": "bust",
            "prose": (
                "stands tall in full side-profile in the open aisle with one hand tucked neatly behind her back and one fingertip "
                "resting thoughtfully near her chin, her piercing violet eyes glancing sideways"
            ),
        },
        {
            "id": "counter_perch",
            "label": "Side-Profile Upright Stool Perch",
            "stress_zone": "zipper",
            "prose": (
                "sits arrow-straight and turned completely sideways on an open backless stool, holding her teacup lightly out to "
                "her far side so her full side silhouette and tailored seams remain completely visible"
            ),
        },
        {
            "id": "outdoor_winter",
            "label": "Full Side-Profile Greatcoat Stride",
            "stress_zone": "midriff",
            "prose": (
                "pauses mid-stride in crisp full side-profile along the open snowy walkway, holding her leather briefcase down at "
                "her far side with her silver hair swept back behind her shoulders"
            ),
        },
    ],
    "saskia": [
        {
            "id": "booth_lounge",
            "label": "Three-Quarter Lamp-Lit Armchair Sit",
            "stress_zone": "hips",
            "prose": (
                "sits turned three-quarters to the side in an open lamp-lit armchair with her star charts set on the side table "
                "behind her elbow, nudging her thin reading glasses up with one hand while her midnight-blue braid hangs down her back"
            ),
        },
        {
            "id": "forward_lean",
            "label": "Full Side-Profile Shy Stargazer Stance",
            "stress_zone": "waist",
            "prose": (
                "stands free in open floor space turned in full side-profile with her astrophysics notebook held down at her far "
                "side rather than against her chest, peeking shyly sideways over her thin-framed glasses"
            ),
        },
        {
            "id": "standing_poise",
            "label": "Three-Quarter Quiet Open-Aisle Stance",
            "stress_zone": "bust",
            "prose": (
                "stands shyly in open café space turned forty-five degrees to the side with her hands loosely clasped behind her "
                "back and her toes angled inward, glancing warmly back over her shoulder"
            ),
        },
        {
            "id": "counter_perch",
            "label": "Side-Profile Quiet Stool Perch",
            "stress_zone": "waist",
            "prose": (
                "perches quietly in full side-profile on an open backless stool with her sweater sleeves pulled to her knuckles "
                "and both hands resting on the seat edge beside her thighs, keeping her full side profile unobstructed"
            ),
        },
        {
            "id": "side_cross",
            "label": "Full Side-Profile Window-Gaze Sit",
            "stress_zone": "hips",
            "prose": (
                "turns completely sideways in full side-profile on an open cushioned chair to watch snow drift past the tall "
                "window, absentmindedly twirling the tip of her dark-blue braid near her back shoulder"
            ),
        },
        {
            "id": "outdoor_winter",
            "label": "Three-Quarter Stargazer Sky-Gaze Stance",
            "stress_zone": "zipper",
            "prose": (
                "stands in three-quarter side angle on the open snowy quad tilting her chin toward the clear Canadian sky, "
                "holding her hot mocha down at her far side so her full winter knit silhouette remains completely clear"
            ),
        },
    ],
    "leonie": [
        {
            "id": "standing_poise",
            "label": "Three-Quarter Executive Open-Floor Stance",
            "stress_zone": "bust",
            "prose": (
                "stands briskly in open floor space turned three-quarters to the side with her tablet held low at her far hip "
                "and her dark-emerald ponytail swinging back as she glances sideways toward the wall clock"
            ),
        },
        {
            "id": "counter_perch",
            "label": "Side-Profile Rapid-Fire Stool Perch",
            "stress_zone": "waist",
            "prose": (
                "perches decisively in full side-profile on an open backless stool with her stylus tucked behind her near ear "
                "and both hands braced lightly on the stool edge behind her hips for a quick refuel"
            ),
        },
        {
            "id": "forward_lean",
            "label": "Full Side-Profile Brisk Briefing Stance",
            "stress_zone": "bust",
            "prose": (
                "stands upright in crisp full side-profile in the open walkway with one hand tucked behind her lower back and "
                "her free hand gesturing crisply out to the side, keeping her tailored blazer and waist completely unobstructed"
            ),
        },
        {
            "id": "side_cross",
            "label": "Three-Quarter Crossed-Leg Executive Chair Sit",
            "stress_zone": "hips",
            "prose": (
                "sits briskly upright turned forty-five degrees to the side on an open structured chair with her legs crossed at "
                "the knee and her clipboard resting on the seat beside her hip rather than across her lap"
            ),
        },
        {
            "id": "booth_lounge",
            "label": "Side-Profile Unwinding Bench Exhale",
            "stress_zone": "waist",
            "prose": (
                "sits turned completely sideways in full side-profile on an open wooden bench with no table blocking her, letting "
                "her shoulders drop half an inch with one hand resting behind her on the bench cushion"
            ),
        },
        {
            "id": "outdoor_winter",
            "label": "Full Side-Profile Snowy Campus Power-Stride",
            "stress_zone": "zipper",
            "prose": (
                "pauses mid-stride in crisp full side-profile on the open snowy walkway with her clipboard held down at her far "
                "side and her hot cup extended lightly away from her coat, glancing briskly sideways"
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
        ione_priv_keys = [f"ione_private_{i}" for i in range(1, 31) if f"ione_private_{i}" in wardrobe]
        unbroken_ip = [ik for ik in ione_priv_keys if ik not in broken_today]
        ip_pool = unbroken_ip if unbroken_ip else ione_priv_keys
        if ip_pool:
            pick_ip = ip_pool[(int(week) * 7 + int(day) * 3 + int(seed)) % len(ip_pool)]
            return pick_ip, WARDROBE_LABELS.get(pick_ip, pick_ip.title()), wardrobe[pick_ip]

    if is_heroine_private_turn:
        if revealing_private_unlocked:
            rev_priv_keys = [f"{cid}_private_{i}" for i in range(1, 21) if f"{cid}_private_{i}" in wardrobe]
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

    if location_id in ("gilded_finch", "vauclair_alcove", "holiday_hearth_lounge", "lantern_dice"):
        indoor_pool = ["counter_perch", "booth_lounge", "forward_lean", "side_cross", "standing_poise"]
    else:
        indoor_pool = ["standing_poise", "side_cross", "booth_lounge", "forward_lean", "outdoor_winter"]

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
        "saskia": "her thick astrophysics star-chart binder",
        "leonie": "her glowing event-planning tablet",
    }[cid]

    live_t = outfit_fit["live_tension_kg"]
    rest_t = outfit_fit["resting_tension_kg"]

    if bvg == "baseline_clean" or (live_t < 1.35 and bloat_cm < 0.8):
        severity = 0
    elif bvg == "bloat_only":
        if fill_pct >= 134 or bloat_cm >= 6.4 or live_t >= 10.2:
            severity = 4
        elif fill_pct >= 110 or bloat_cm >= 5.0:
            severity = 3
        elif fill_pct >= 75 or bloat_cm >= 3.0:
            severity = 2
        else:
            severity = 1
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
                "leave daytime shifts to her rivals—flaunting daring midriff-baring crop tops in broad daylight, pulling Campus "
                "Queen rank to claim the stool right in front of Leo's espresso bar, and catching his wrist over the counter to "
                "make him brush her soft bare waist while smugly knowing she still owns his guaranteed evening hideaway tonight!"
            ),
        },
        {
            "tier": 2,
            "min_gain_kg": 11.5,
            "min_private_days": 999,
            "badge": "👑 Daytime Crop-Top Possessiveness (Tier 2): Dismissing Rivals & Demanding Hand-Fed Pastries",
            "prose": (
                "**Delphine's Daytime Crop-Top Possessiveness (Tier 2):** Boldly showing off her plush belly rolls beneath tight "
                "daytime crop tops, she haughtily waves rival girls away from Leo's station, hooks her arm around his sleeve, and "
                "insists he hand-feed her warm test-batch pastries in front of the entire café before luring him upstairs tonight!"
            ),
        },
        {
            "tier": 3,
            "min_gain_kg": 17.0,
            "min_private_days": 999,
            "badge": "👑🔥 Daytime Crop-Top Monopoly (Tier 3): Corner Booth Ambushes & Total Daytime-Plus-Evening Claim",
            "prose": (
                "**Delphine's Daytime Crop-Top Possessiveness (Tier 3):** Even before her guaranteed candlelit lingerie evening "
                "begins after close, she dominates daytime shifts in straining micro-crop tops—glaring down every rival heroine, "
                "monopolizing Leo's hands and lap in secluded booth corners, and acting like his undisputed fiancée 24/7!"
            ),
        },
    ],
    "ione": [
        {
            "tier": 1,
            "min_gain_kg": 4.0,
            "min_private_days": 6,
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
            "min_private_days": 18,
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
            "min_private_days": 35,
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
    "saskia": [
        {
            "tier": 1,
            "min_gain_kg": 3.5,
            "min_private_days": 5,
            "badge": "🔭 Tier 1 Possessive Spark: Shyly Clutching Leo's Apron Hem",
            "prose": (
                "**Saskia's Out-of-the-Ordinary Possessiveness (Tier 1):** Shockingly bold for the shy astrophysicist, she keeps "
                "a white-knuckled grip on the corner of Leo's apron whenever louder girls approach and hides extra star-stickers "
                "inside his flashcard binder so he remembers her first."
            ),
        },
        {
            "tier": 2,
            "min_gain_kg": 9.0,
            "min_private_days": 9,
            "badge": "🔭 Tier 2 Jealous Claiming: Sharing One Blanket & Begging for Hand-Fed Brioche",
            "prose": (
                "**Saskia's Out-of-the-Ordinary Possessiveness (Tier 2):** Wrapping her oversized starry scarf or blanket around "
                "BOTH herself and Leo to wall out rival girls, she peers fiercely over her glasses at intruders while shyly "
                "opening her mouth for Leo to hand-feed her warm cinnamon brioche."
            ),
        },
        {
            "tier": 3,
            "min_gain_kg": 18.5,
            "min_private_days": 13,
            "badge": "🔭 Tier 3 Shameless Monopoly: Planted Stubbornly on Leo's Lap Refusing to Budge",
            "prose": (
                "**Saskia's Out-of-the-Ordinary Possessiveness (Tier 3):** With crimson cheeks but immovable bookworm resolve, she "
                "plants her soft, doughy-petite curves right onto Leo's lap, buries her face against his chest whenever rivals "
                "protest, and refuses to move an inch while nibbling pastries straight from his fingers!"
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
    "saskia_observatory_dome": (
        "inside Saskia's private rooftop copper Observatory Dome & Star-Chart Nook — gleaming brass telescope, celestial star maps, "
        "a cozy heated blanket-and-pillow alcove with warm fairy lights, and a private cocoa-and-pastry bar"
    ),
    "leonie_events_suite": (
        "inside Léonie's locked top-floor Executive Events Suite & Tasting Lounge — arched conservatory windows, plush emerald velvet sofa, "
        "warm golden chandelier bokeh, and a full private bakery tasting cart"
    ),
}


# ===========================================================================
# VENICE AI — FLUX 3 SUBTLE WEIGHT PROGRESSION & IDENTITY-LOCK PROMPT ENGINE
# ===========================================================================

VENICE_FLUX3_DEFAULT_NEGATIVE_PROMPT = (
    "photorealistic, 3d render, western cartoon, deformed anatomy, extra fingers, extra limbs, "
    "chibi, childlike proportions, extreme caricature, distorted face, altered hair color, "
    "altered eye color, foreground counter blocking waist, table covering midsection, "
    "multiple people, crowd, text, watermark, signature, logo, speech bubble, UI overlay, blurry"
)

_VENICE_FLUX3_SAFE_PHRASES: Tuple[Tuple[str, str], ...] = (
    ("Caldemere's", "the university"),
    ("Caldemere", "university"),
    ("Valecourt House", "an ornate heritage ballroom"),
    ("Valecourt", "heritage"),
    ("Delphine's", "a private"),
    ("Nessa's", "a cozy"),
    ("Ione's", "a private"),
    ("Maëlys's", "a private"),
    ("Elowen's", "a sunlit"),
    ("Yselle's", "a mahogany"),
    ("Saskia's", "a rooftop"),
    ("Léonie's", "an executive"),
    ("Leo's", "the viewer's"),
    ("Leo", "the viewer"),
    ("booty shorts", "fitted high-cut lounge shorts"),
    ("micro-shorts", "fitted short lounge shorts"),
    ("micro-leggings", "form-fitting lounge leggings"),
    ("micro-slip", "short silk-satin lounge slip"),
    ("micro-skirt", "short fitted mini-skirt"),
    ("second-skin shorts", "form-fitting stretch lounge shorts"),
    ("gossamer-sheer", "delicate translucent chiffon-lace"),
    ("sheer see-through", "delicate translucent lace-trimmed"),
    ("see-through", "delicate translucent"),
    ("sheer floral-lace", "delicate floral-lace"),
    ("sheer-lace", "delicate floral-lace"),
    ("sheer lace", "delicate floral-lace"),
    ("sheer-mesh", "delicate mesh-paneled"),
    ("sheer-paneled", "delicate lace-paneled"),
    ("sheer-panel", "delicate lace-panel"),
    ("sheer illusion", "delicate tulle-paneled"),
    ("sheer plum", "translucent plum chiffon"),
    ("sheer black", "translucent dark chiffon-lace"),
    ("diaphanous", "lightweight flowing chiffon"),
    ("barely-there", "fine-strap"),
    ("cheeky lace briefs", "lace-trim satin lounge briefs"),
    ("cheeky", "fitted lace-trim"),
    ("peignoir", "draped silk-velvet lounge robe"),
    ("babydoll", "short empire-waist silk lounge dress"),
    ("chemise", "fitted silk-satin slip dress"),
    ("lingerie", "satin-and-lace loungewear"),
    ("food-baby", "rounded post-meal tummy"),
    ("no-nonsense", "poised sharp"),
    ("without", "with clean"),
)

_FLUX3_HEROINE_IDENTITY_ANCHORS: Dict[str, str] = {
    "delphine": (
        "tall graceful 21-year-old adult university woman with long silky champagne-blonde hair cascading to her lower back, "
        "brilliant sapphire-blue anime eyes with long lashes, and luminous porcelain-fair skin"
    ),
    "nessa": (
        "21-year-old adult university woman of medium height with shoulder-length wavy chestnut-brown hair, "
        "expressive warm amber anime eyes, playful smile, and warm-undertone fair skin"
    ),
    "ione": (
        "tall athletic 20-year-old adult university woman with short tousled dark burgundy-red hair, "
        "bright emerald-green anime eyes, and lightly tanned sun-kissed skin"
    ),
    "maelys": (
        "composed 21-year-old adult university woman with sleek chin-length raven-black bobbed hair tucked behind one ear, "
        "cool silver-gray anime eyes, and smooth porcelain-pale skin"
    ),
    "elowen": (
        "romantic 20-year-old adult university woman with long softly curled strawberry-blonde hair tied with a satin ribbon, "
        "sparkling sky-blue anime eyes, and fair skin with rosy cheeks"
    ),
    "yselle": (
        "tall poised 22-year-old adult university woman with waist-length ruler-straight silver-white hair, "
        "piercing cool violet anime eyes, and porcelain-pale skin"
    ),
    "saskia": (
        "petite 19-year-old adult university woman with long midnight-blue hair woven into a loose messy side braid, "
        "warm golden-amber anime eyes behind thin-framed reading glasses, and soft fair skin"
    ),
    "leonie": (
        "tall brisk 21-year-old adult university woman with long dark emerald-green hair pulled into a high ponytail, "
        "sharp golden-amber anime eyes, and lightly tanned skin"
    ),
}

_FLUX3_REGIONAL_CURVE_BIAS: Dict[str, str] = {
    "delphine": "proportionally balanced across her hourglass bust, softly tapered waist, and rounded hips",
    "nessa": "settling naturally into a cozy soft midsection, gentle waist curves, and rounded hips",
    "ione": "blending with her toned athletic frame across fuller thighs, rounded glutes, and a softened core",
    "maelys": "concentrated in a lower-body pear silhouette with noticeably fuller hips, rounded thighs, and a soft lower tummy",
    "elowen": "concentrated in a soft romantic upper-and-mid figure with a fuller bust, gentle upper arms, and a rounded tummy",
    "yselle": "distributed smoothly along her tall frame with softer waist curves, fuller hips, and rounded thighs",
    "saskia": "showing clearly on her petite frame through a soft rounded lower tummy, cozy hips, and warm soft cheeks",
    "leonie": "filling out her tailored silhouette across her bust, softened waistline, and curvy hips",
}

# 14 smooth continuous bands keyed by exact true_gain_kg so Flux 3 steps up subtly past Stage 1
_FLUX3_SUBTLE_BANDS: Tuple[Tuple[float, str, str, str], ...] = (
    (
        1.0,
        "Band 1/14 · Trim Baseline",
        "defined youthful anime jawline and smooth slender neck",
        "slender baseline figure with smooth trim shoulders, natural bust, flat smooth waistline, and slim hips and thighs",
    ),
    (
        2.4,
        "Band 2/14 · Whisper of Softness",
        "clean youthful jawline with a subtle healthy warmth in her cheeks",
        "trim feminine figure with barely-there healthy softness along her waist, natural bust, and lightly rounded hips",
    ),
    (
        4.0,
        "Band 3/14 · Late Stage 1 Subtle Fullness",
        "gently softened youthful cheeks with her refined anime jawline clearly preserved",
        "subtly fuller feminine silhouette with smooth lightly softened upper arms, gently rounded bust, a soft natural waist contour, and lightly fuller hips and thighs",
    ),
    (
        5.8,
        "Band 4/14 · Early Stage 2 Gentle Curves",
        "softly rounded rosy cheeks framing her recognizable youthful jawline",
        "gently curvy figure with smooth soft shoulders, slightly fuller bust, a softly filled lower tummy curve, and smoothly rounded hips and thighs",
    ),
    (
        7.8,
        "Band 5/14 · Late Stage 2 Softly Curvy",
        "warm rounded cheeks with a delicate hint of softness under her chin",
        "noticeably curvier feminine build with softly cushioned upper arms, fuller rounded bust, a soft gentle waist curve above her waistband, and curvy hips and thighs",
    ),
    (
        10.0,
        "Band 6/14 · Stage 3 Softly Plump Curves",
        "rosy fuller cheeks and a subtle soft contour beneath her chin while keeping her clear anime facial structure",
        "softly plump curvy silhouette with smooth cushioned arms, full rounded bust with gentle cleavage, a soft natural tummy curve and light waist cushion, and full rounded hips and thighs",
    ),
    (
        12.5,
        "Band 7/14 · Early Stage 4 Plush Curvy",
        "soft plump rosy cheeks and a gentle rounded under-chin contour",
        "plush curvy figure with softly rounded shoulders and upper arms, generous full bust, a softly cushioned midsection with a gentle muffin-top curve at the waistband, and wide rounded hips and full thighs",
    ),
    (
        15.2,
        "Band 8/14 · Mid Stage 4 Chubby-Curvy",
        "full rosy cheeks and a soft gentle chin cushion framing her sweet anime face",
        "softly chubby-curvy figure with cushioned upper arms, voluptuous full bust, a plush rounded belly with soft flank curves above her hips, and full softly pressing thighs",
    ),
    (
        18.2,
        "Band 9/14 · Late Stage 4 / Early Stage 5 Soft Chubby",
        "round rosy cheeks and a soft under-chin curve with her expressive anime features intact",
        "visibly chubby softly rounded build with plush upper arms, heavy full bust, soft settled waist curves cresting gently over her waistband, cushioned love-handles, and wide plush hips and thighs",
    ),
    (
        21.5,
        "Band 10/14 · Late Stage 5 Plush Rounded",
        "full soft rosy cheeks and a clear soft under-chin fold",
        "plush chubby silhouette with softly cushioned arms and shoulders, generous heavy bust resting warmly above a softly creased rounded tummy, visible soft muffin-top fullness, and broad cushioned hips and thick thighs",
    ),
    (
        25.5,
        "Band 11/14 · Stage 6 Deeply Plush",
        "very full rosy cheeks and a soft rounded double-chin contour",
        "deeply plush chubby figure with soft rounded upper arms, sumptuous full bust brushing her upper midsection, soft layered waist rolls and cushioned flanks, and wide full hips and thighs",
    ),
    (
        30.0,
        "Band 12/14 · Stage 7 Generously Chubby",
        "plump rosy cheeks and a soft cushioned under-chin contour keeping her recognizable anime eyes and face",
        "generously chubby rounded build with plush arms, heavy full bust resting gently against her soft upper belly, pronounced soft waist folds and deep waistband overhang, and broad plush hips and thighs",
    ),
    (
        35.5,
        "Band 13/14 · Stage 8 Heavily Cushioned",
        "very full rosy anime cheeks and a soft rounded chin cushion",
        "heavily cushioned plus-size anime silhouette with plush shoulders and upper arms, deep full bust resting over a wide softly folded belly and cushioned lower-tummy drape, and wide plush hips and thighs",
    ),
    (
        999.0,
        "Band 14/14 · Stage 9+ Sumptuously Soft Plus-Size",
        "full pillowy rosy cheeks and a soft rounded under-chin cushion framing her expressive anime face",
        "sumptuously soft plus-size anime figure with deeply cushioned arms, heavy full bust resting warmly over a wide softly draped belly and cushioned lap fold, deep soft waist rolls, and broad plush hips and thighs",
    ),
)


def _sanitize_text_for_venice_flux3(text: str) -> str:
    cleaned = str(text or "").replace("💥", "").replace("🚨", "").replace("🔴", "").replace("🟠", "").replace("🟡", "").replace("🟢", "")
    for raw_term, safe_term in _VENICE_FLUX3_SAFE_PHRASES:
        cleaned = cleaned.replace(raw_term, safe_term)
        cleaned = cleaned.replace(raw_term.lower(), safe_term)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


def _select_flux3_subtle_band(true_gain_kg: float) -> Tuple[str, str, str]:
    g = max(0.0, float(true_gain_kg))
    for max_kg, label, face_cue, body_cue in _FLUX3_SUBTLE_BANDS:
        if g < max_kg:
            return label, face_cue, body_cue
    _, label, face_cue, body_cue = _FLUX3_SUBTLE_BANDS[-1]
    return label, face_cue, body_cue


def _build_flux31_garment_fit_and_malfunction(
    outfit: str,
    safe_outfit: str,
    top_f: str,
    bot_f: str,
    is_cropped: bool,
    zone: str,
    sev: int,
    is_broken: bool,
    gain_kg: float,
    bloat_cm: float,
    bvg: str,
) -> Tuple[str, str]:
    """
    Translates garment fit and Tiers 0-4 wardrobe malfunctions into concrete, static
    visual geometry optimized for Venice AI Flux 3.1.
    Avoids abstract event words ('popped', 'ruined', 'broken', 'malfunction') and
    semantic-collision words ('tear' / 'tears', which trigger crying eyes in Flux 3.1),
    replacing them with explicit open-placket diamond gaps, empty buttonholes, parted
    V-track metallic zipper teeth, and stretched-thread vertical split seam openings.
    """
    low = outfit.lower()
    has_top_buttons = any(k in low or k in top_f.lower() for k in ("button", "toggle", "cardigan", "henley", "waistcoat", "blazer", "blouse", "shirt"))
    has_top_zip = any(k in low or k in top_f.lower() for k in ("zip", "quarter-zip", "half-zip", "parka", "track jacket"))
    has_top_clasp_or_tie = any(k in low or k in top_f.lower() for k in ("hook", "clasp", "corset", "tie-front", "ribbon", "wrap", "halter", "bustier"))
    has_bot_button = any(k in low or k in bot_f.lower() for k in ("fly button", "skirt button", "jeans", "denim"))
    has_bot_zip = "zip" in bot_f.lower() or "side-zipper" in low or "back zipper" in low
    has_bot_clasp = any(k in low or k in bot_f.lower() for k in ("hook", "clasp", "buckle", "trousers", "slacks", "chinos", "pencil skirt"))

    crop_clause = ""
    if is_cropped:
        if gain_kg >= 4.0 or bloat_cm >= 1.8:
            crop_clause = (
                " Her short cropped hem rides noticeably higher beneath her bust, leaving a warm exposed band "
                "of soft bare midriff curving smoothly above her snug waistband."
            )
        else:
            crop_clause = " Her cropped hem reveals a neat band of smooth bare midriff above her waistband."

    if is_broken:
        # Tier 4 / Persistent Break — explicit static visual geometry for Flux 3.1
        if bvg == "bloat_only":
            if has_bot_button:
                geom = (
                    f"the top waistband closure of her {bot_f} sits pulled wide open in a sharp V-shaped notch over her rounded lower tummy, "
                    f"with an empty stitched buttonhole on one waistband corner opposite a short loose thread tail on the other and soft belly skin pressing smoothly into the open V-gap"
                )
            elif has_bot_zip:
                geom = (
                    f"the side zipper track of her {bot_f} sits parted open in a distinct V-shaped gap with the metal slider halfway down, "
                    f"clearly showing two separated rows of fine metallic zipper teeth curving around soft waist skin pressing gently through the opening"
                )
            else:
                geom = (
                    f"the top waist closure of her {bot_f} sits unfastened and parted wide in a V-shaped notch with separated metal hook halves at the corners, "
                    f"and a narrow vertical split opening along the side-waist stitch line bridged by taut stretched sewing threads over soft skin"
                )
            fit_prose = (
                f"Wearing {safe_outfit}; while the shoulders and sleeves drape cleanly, tight horizontal pull-creases radiate across her taut midsection where {geom}.{crop_clause}"
            )
            return fit_prose, "Tier 4 · Open Fastener / Split-Seam Geometry (Bloat)"

        top_break_geom = ""
        bot_break_geom = ""

        if zone in ("bust", "midriff") or (not has_bot_zip and not has_bot_button and has_top_buttons):
            if has_top_buttons:
                top_break_geom = (
                    "her snug front button placket pulls wide apart at the center over her fullest chest and tummy curve into an open diamond-shaped gap exposing soft skin, "
                    "clearly showing a tiny empty buttonhole on the left placket edge opposite a short loose thread loop on the right edge between the remaining tautly fastened buttons"
                )
            elif has_top_zip:
                top_break_geom = (
                    "her strained front zipper track sits parted open in a wide V-shaped wedge where the metal slider has slid halfway down under tension, "
                    "exposing two separated rows of fine metallic zipper teeth along the flared fabric edges over soft skin"
                )
            elif has_top_clasp_or_tie:
                top_break_geom = (
                    f"the strained center closure on her {top_f} sits unfastened and pulled apart by several inches under tension, "
                    "showing separated clasp halves and parted fabric edges framing a diamond opening of soft skin"
                )
            else:
                top_break_geom = (
                    f"an overstretched side-bodice seam along her {top_f} parts into a narrow vertical lens-shaped split opening "
                    "with taut white stitching threads stretched horizontally across soft skin pressing gently into the gap"
                )

        if zone == "zipper" or (not top_break_geom and (has_top_zip or has_bot_zip)):
            if has_top_zip:
                top_break_geom = (
                    f"the strained zipper track on her {top_f} sits parted wide open in a sharp V-shaped gap mid-track with the metal slider halfway down "
                    "and two separated rows of fine metallic zipper teeth clearly visible along the parted edges"
                )
            if has_bot_zip:
                bot_break_geom = (
                    f"the zipper track on her {bot_f} parts open in a V-shaped wedge showing separated metallic zipper teeth and a narrow vertical split seam opening bridged by taut stretched threads along her hip"
                )
            elif not bot_break_geom:
                bot_break_geom = (
                    f"a narrow vertical split opening parts along the snug hip-waist stitch seam of her {bot_f}, showing taut stretched sewing threads bridging a small oval gap of soft skin"
                )

        if not top_break_geom and not bot_break_geom:
            if has_bot_button:
                bot_break_geom = (
                    f"the top waistband closure of her {bot_f} sits pulled wide open in a V-shaped notch with an empty buttonhole on one corner opposite a loose thread tail, "
                    "paired with a narrow vertical split seam opening bridged by taut stretched threads along her outer hip"
                )
            elif has_bot_clasp:
                bot_break_geom = (
                    f"the top waist closure of her {bot_f} sits unfastened in a wide V-shaped gap showing separated metal hook-and-eye halves, "
                    "paired with a narrow vertical split seam opening along her hip stitch line where taut fine threads stretch across soft skin"
                )
            else:
                bot_break_geom = (
                    f"her {bot_f} indents deeply into her soft waist while a narrow vertical split opening parts along the overstretched outer hip-waist seam, "
                    "clearly showing taut fine sewing threads stretched horizontally across a small oval gap of soft skin"
                )

        combined_geom = " and ".join(g for g in (top_break_geom, bot_break_geom) if g)
        fit_prose = (
            f"Wearing {safe_outfit}, visibly outgrown and clinging tight with crisp horizontal tension creases radiating across the fabric as {combined_geom}.{crop_clause}"
        )
        return fit_prose, "Tier 4 · Flux 3.1 Open-Fastener & Split-Seam Geometry"

    if sev == 3:
        if zone == "zipper" or has_top_zip or has_bot_zip:
            strain_geom = (
                f"the zipper slider on her outfit sits snagged halfway up in a taut V-shaped opening with visible metallic zipper teeth along both parted edges, "
                f"while deep horizontal pull-creases stretch across her {bot_f}"
            )
        elif has_top_buttons and zone in ("bust", "midriff"):
            strain_geom = (
                f"her front button placket pulls tautly into open diamond-shaped peek gaps between each strained buttonhole across her chest and tummy, "
                f"while her snug {bot_f} indents visibly into her soft waist"
            )
        elif has_bot_button or has_bot_clasp:
            strain_geom = (
                f"the top closure of her {bot_f} sits unfastened in a small V-shaped relief notch at the top of her snug waistband over her rounded tummy, "
                f"with sharp horizontal stretch folds pulling across her {top_f}"
            )
        else:
            strain_geom = (
                f"the fabric stretches taut across her bust, rounded midsection, and hips with sharp horizontal stress creases, a riding-up hem on her {top_f}, "
                f"and her {bot_f} indenting snugly into her soft waist"
            )
        return f"Wearing {safe_outfit}, clinging tight under heavy fabric tension as {strain_geom}.{crop_clause}", "Tier 3 · High Tension & Gapping Fasteners"

    if sev == 2:
        if has_top_buttons and zone in ("bust", "midriff"):
            strain_geom = (
                f"small oval pull-gaps peek open between the strained buttons of her {top_f} with diagonal stretch creases from bust to hip and a snug indented {bot_f}"
            )
        else:
            strain_geom = (
                f"clinging closely across her bust, soft waist, and hips with clear diagonal fabric pull-creases, a slightly riding-up hem on her {top_f}, and a snug indented {bot_f}"
            )
        return f"Wearing {safe_outfit}, {strain_geom}.{crop_clause}", "Tier 2 · Taut Pull-Creases & Snug Waistband"

    if sev == 1:
        return (
            f"Wearing {safe_outfit}, closely contoured to her soft feminine curves with gentle fabric stretch across her {top_f} and a lightly snug {bot_f}.{crop_clause}",
            "Tier 1 · Closely Contoured Snug Fit",
        )

    return f"Wearing {safe_outfit} with a clean, comfortable tailored drape following her natural silhouette.{crop_clause}", "Tier 0 · Clean Tailored Fit"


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
    Builds a single unified, Venice AI (Flux 3.1) optimized, 100% affirmative prompt
    that locks character identity in the first 55 tokens, scales weight subtly across
    14 continuous bands, accurately reflects current bloat vs. real curves, and translates
    wardrobe malfunctions into concrete static visual geometry (open buttonhole diamond gaps,
    parted V-track zipper teeth, and stretched-thread vertical split seams).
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
    top_f = _sanitize_text_for_venice_flux3(fasteners["top_fastener"])
    bot_f = _sanitize_text_for_venice_flux3(fasteners["bottom_fastener"])
    is_cropped = bool(fasteners["is_cropped_top"])

    # 1. Front-loaded CLIP-L Identity Anchor (<55 tokens)
    fallback_anchor = _sanitize_text_for_venice_flux3(
        f"{spec.get('age', 21)}-year-old adult university woman with {spec.get('hair', '')}, {spec.get('eyes', '')}, and {spec.get('skin', '')}"
    )
    identity_anchor = _FLUX3_HEROINE_IDENTITY_ANCHORS.get(cid, fallback_anchor)
    regional_bias = _FLUX3_REGIONAL_CURVE_BIAS.get(
        cid,
        "distributed smoothly and naturally across her feminine waist, hips, and bust",
    )

    # 2. 14-Step Continuous Subtle Body & Face Progression
    if bvg in ("baseline_clean", "bloat_only") and gain_kg < 1.0:
        band_label, face_cue, body_cue = _select_flux3_subtle_band(0.0)
        proportion_clause = body_cue
    else:
        band_label, face_cue, body_cue = _select_flux3_subtle_band(gain_kg)
        proportion_clause = f"{body_cue}, {regional_bias}"

    # 3. Current Appearance: Post-Meal Belly Fullness vs. Settled Natural Softness
    if bvg == "bloat_only":
        if fill_pct >= 95.0 or bloat_cm >= 4.2:
            belly_state_cue = (
                "her otherwise trim frame shows a clearly rounded, firm post-feast tummy curve projecting smoothly forward in side profile"
            )
        elif fill_pct >= 45.0 or bloat_cm >= 2.0:
            belly_state_cue = (
                "her slender waist shows a gently rounded post-meal lower-tummy swell in three-quarter side profile"
            )
        else:
            belly_state_cue = "her lower tummy shows a subtle warm post-snack curve in side profile"
    elif bvg in ("gain_plus_bloat", "actual_gain_plus_bloat"):
        if fill_pct >= 95.0 or bloat_cm >= 4.2:
            belly_state_cue = (
                "her soft midsection projects further forward with a rounded, full post-meal belly contour pressing firmly against her outfit"
            )
        else:
            belly_state_cue = (
                "her soft waist carries an added gentle post-meal tummy roundness visible in three-quarter side profile"
            )
    elif bvg == "actual_gain_unbloated":
        belly_state_cue = (
            "her midsection rests with natural, relaxed soft weight and smooth organic feminine drape in three-quarter side profile"
        )
    else:
        belly_state_cue = "her waist and abdomen have a clean, smooth natural line in three-quarter side profile"

    # 4. Subtle Fold / Muffin-Top / Hosiery Detail
    muf_s = int(anatomy_folds.get("muffin_top_stage", 0))
    lh_s = int(anatomy_folds.get("love_handles_stage", 0))
    rol_s = int(anatomy_folds.get("rolls_stage", 0))
    has_bb = bool(anatomy_folds.get("has_bosom_belly_crease"))
    subtle_contour_bits: List[str] = []
    if muf_s == 1:
        subtle_contour_bits.append("a subtle soft waist cushion resting gently above her waistband edge")
    elif muf_s == 2:
        subtle_contour_bits.append("a soft rounded muffin-top contour cresting over her snug indented waistband")
    elif muf_s >= 3:
        subtle_contour_bits.append("a plush overhanging waist cushion resting over her deeply snug waistband")
    if lh_s >= 2:
        subtle_contour_bits.append("softly cushioned hip-crest curves")
    if rol_s == 1:
        subtle_contour_bits.append("a delicate natural horizontal tummy crease")
    elif rol_s >= 2:
        subtle_contour_bits.append("soft natural horizontal waist creases in side profile")
    if has_bb:
        subtle_contour_bits.append("her full bust resting warmly against her soft upper midsection")

    low_outfit = outfit.lower()
    if any(k in low_outfit for k in ("thigh-high", "stockings", "knee-high socks")) and gain_kg >= 5.0:
        subtle_contour_bits.append("a gentle soft thigh indentation at the top band of her stockings")
    contour_sentence = (", with " + ", ".join(subtle_contour_bits)) if subtle_contour_bits else ""

    # 5. Flux 3.1 Garment Fit & Static-Geometry Wardrobe Malfunction Engine
    safe_outfit = _sanitize_text_for_venice_flux3(outfit)
    safe_underwear = _sanitize_text_for_venice_flux3(underwear)
    fit_clause, fit_mode_badge = _build_flux31_garment_fit_and_malfunction(
        outfit=outfit,
        safe_outfit=safe_outfit,
        top_f=top_f,
        bot_f=bot_f,
        is_cropped=is_cropped,
        zone=zone,
        sev=sev,
        is_broken=is_broken,
        gain_kg=gain_kg,
        bloat_cm=bloat_cm,
        bvg=bvg,
    )

    peeking_cues = (
        "plunging", "keyhole", "bustier", "lace", "translucent", "chiffon", "bralette",
        "low-cut", "lounge robe", "slip dress", "bodysuit", "corset", "bolero", "cutout",
        "wrap crop", "tie-front", "camisole", "deeply scooped",
    )
    safe_low = safe_outfit.lower()
    if is_u_broken and (any(k in safe_low for k in peeking_cues) or is_broken):
        underlayer_clause = (
            f" At the parted gap edge, a slightly shifted strap and snug lace border of {safe_underwear} peek subtly."
        )
    elif any(k in safe_low for k in peeking_cues) or is_broken:
        underlayer_clause = f" Delicate trim of {safe_underwear} peeks subtly at the parted neckline or gap edge."
    elif gain_kg >= 6.0 or sev >= 2:
        underlayer_clause = " Smooth outer fabric contours hint subtly at a snug bra-band indentation line across her back."
    else:
        underlayer_clause = ""

    # 6. Expression, Unobstructed 3/4 Side Pose & Clean Backdrop
    if is_broken or is_u_broken:
        expr_clause = (
            "startled, shyly flustered anime expression with wide sparkling eyes glancing sideways at her parted outfit, parted lips in a tiny surprised blush, and warm rose-crimson cheeks"
        )
    elif sev == 3:
        expr_clause = (
            "shy flustered anime expression with a warm rose-pink blush across her cheeks and nose bridge, glancing sideways over her near shoulder toward the viewer"
        )
    elif sev == 2:
        expr_clause = (
            "poised yet slightly self-conscious warm anime expression with a soft rose blush on her cheeks, looking over her near shoulder toward the viewer"
        )
    else:
        expr_clause = (
            "warm, expressive character-authentic anime smile with soft natural cheek blush, looking over her near shoulder toward the viewer"
        )

    pose_prose = _sanitize_text_for_venice_flux3(posture.get("prose", "stands in an open three-quarter side turn"))
    loc = LOCATIONS.get(location_id, LOCATIONS["gilded_finch"])
    raw_backdrop = LOCATION_VISUAL_BACKDROPS.get(location_id, loc.get("desc", loc["name"]))
    safe_backdrop = _sanitize_text_for_venice_flux3(raw_backdrop)
    season = get_season_for_week(week)
    is_hideaway = int(slot_idx) == AFTER_CLOSE_SLOT_IDX or location_id in PRIVATE_LOCKED_LOCATION_IDS
    if is_hideaway:
        light_clause = "warm candlelit evening ambiance, soft golden bokeh lights, gentle rim lighting tracing her side silhouette, shallow depth of field"
    else:
        light_clause = f"warm golden {season['label'].lower()} slice-of-life lighting, soft side-rim highlights tracing her silhouette and fabric tension, shallow depth of field"

    style_header = (
        f"Polished modern anime light-novel character illustration, vertical 3:4 three-quarter side-angled portrait "
        f"(head to mid-calf, body turned 55 degrees sideways in open space) of a solo {identity_anchor}."
    )
    face_and_expr = f"She has {face_cue}, and a {expr_clause}."
    body_paragraph = f"Physique: {proportion_clause}; {belly_state_cue}{contour_sentence}."
    pose_and_scene = (
        f"Pose: she {pose_prose}, arms held clear of her waist so her full side torso profile and garment fit remain completely visible in the open. "
        f"Setting: {safe_backdrop}, {light_clause}. "
        f"Clean fine dark-brown anime lineart, luminous cel-and-soft-airbrush hybrid shading, detailed tactile cloth tension folds, multi-tone sparkling anime eyes."
    )

    unified_prompt = f"{style_header} {face_and_expr} {body_paragraph} {fit_clause}{underlayer_clause} {pose_and_scene}"
    word_count = len(unified_prompt.split())

    return {
        "flux_unified_prompt": unified_prompt,
        "flux_subtle_prompt": unified_prompt,
        "flux_negative_prompt": VENICE_FLUX3_DEFAULT_NEGATIVE_PROMPT,
        "flux_band_label": band_label,
        "flux_fit_mode_badge": fit_mode_badge,
        "flux_budget_badge": f"~{word_count} words · Flux 3.1 Unified",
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
    Returns the default Venice AI (Flux 3) Subtle-Weight & Identity-Lock prompt string.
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
    return bundle["flux_subtle_prompt"]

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
            physique_prose = (
                f"At a permanent tissue weight of {metrics['true_weight_kg']:.1f} kg ({metrics['true_weight_lbs']:.1f} lbs, "
                f"+{metrics['true_gain_kg']:.1f} kg real tissue | {bf_str}, {bf_delta_str}), a subtle, lasting seasonal softness has "
                f"rounded her cheeks, hips, and {metrics['bust_cm']:.0f}-{metrics['resting_waist_cm']:.0f}-{metrics['hips_cm']:.0f} cm "
                f"empty-stomach silhouette{thigh_note}.{gain_sentence}{folds_sentence}"
            )
        elif stage == 2:
            physique_prose = (
                f"Tipping a permanent {metrics['true_weight_kg']:.1f} kg ({metrics['true_weight_lbs']:.1f} lbs, "
                f"+{metrics['true_gain_kg']:.1f} kg real tissue | {bf_str}, {bf_delta_str}), weeks of Gilded Finch surpluses have "
                f"given her permanently rounder cheeks, fuller thighs, and lush "
                f"{metrics['bust_cm']:.0f}-{metrics['resting_waist_cm']:.0f}-{metrics['hips_cm']:.0f} cm resting curves{thigh_note} that stay "
                f"with her even first thing in the morning.{gain_sentence}{folds_sentence}"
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
