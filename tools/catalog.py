"""Single source of truth for generated OdysseyResourcePack items and models.

Edit item names, materials, trims, and weapon parts here. Every builder in
`tools/builders.py` reads exclusively from this module so item definitions,
item models, and texture/atlas checks cannot drift apart.
"""

NAMESPACE = "odyssey"

# ---------------------------------------------------------------------------
# Materials & Trims
# ---------------------------------------------------------------------------

VANILLA_WEAPON_MATERIALS = [
    "wooden",
    "golden",
    "copper",
    "stone",
    "iron",
    "diamond",
    "netherite",
]

ODYSSEY_GEAR_MATERIALS = [
    "silver",
    "soul_steel",
    "titanium",
    "anodized_titanium",
    "iridium",
    "mithril",
    "crystal_alloy",
]

WEAPON_MATERIALS = VANILLA_WEAPON_MATERIALS + ODYSSEY_GEAR_MATERIALS

# Armor materials (order preserved to match existing generated files)
VANILLA_ARMOR_MATERIALS = [
    "leather",
    "iron",
    "golden",
    "diamond",
    "netherite",
    "chainmail",
    "copper",
]

ODYSSEY_ARMOR_MATERIALS = [
    "mithril",
    "iridium",
    "soul_steel",
    "titanium",
    "anodized_titanium",
    "silver",
    "crystal_alloy",
    "spectreglass",
]

ARMOR_SLOTS = ["chestplate", "leggings", "boots", "helmet"]

BUCKLER_MATERIALS = [
    "wooden",
    "golden",
    "iron",
    "diamond",
    "netherite",
    "copper",
    "silver",
    "soul_steel",
    "titanium",
    "anodized_titanium",
    "iridium",
    "mithril",
    "crystal_alloy",
]

ODYSSEY_TRIMS = [
    "alexandrite",
    "anodized_titanium",
    "iridium",
    "jade",
    "jovianite",
    "kunzite",
    "mithril",
    "neptunian",
    "obsidian",
    "ruby",
    "silver",
    "soul_quartz",
    "soul_steel",
    "titanium",
    "crystal_alloy",
]

VANILLA_TRIMS = [
    "quartz",
    "iron",
    "netherite",
    "redstone",
    "copper",
    "gold",
    "emerald",
    "diamond",
    "lapis",
    "amethyst",
    "resin",
]

# trim_name -> namespace (ordered: Odyssey trims first, then vanilla)
TRIM_MATERIAL_MAP: dict[str, str] = {
    **{name: "odyssey" for name in ODYSSEY_TRIMS},
    **{name: "minecraft" for name in VANILLA_TRIMS},
}

# ---------------------------------------------------------------------------
# Tools & Weapons
# ---------------------------------------------------------------------------

TOOLS = ["pickaxe", "axe", "sword", "hoe", "shovel", "spear"]

WEAPON_TRIMS = ["jewel", "spine", "wings", "cross", "trace"]

WEAPON_PART_SETS = [
    "crusader",
    "danger",
    "fancy",
    "humble",
    "imperial",
    "marauder",
    "seraph",
    "vandal",
    "voyager",
]

ALL_BLADES = ["blade"] + [f"{s}_blade" for s in WEAPON_PART_SETS]
ALL_HANDLES = ["handle"] + [f"{s}_handle" for s in WEAPON_PART_SETS]
ALL_HILTS = ["hilt"] + [f"{s}_hilt" for s in WEAPON_PART_SETS]
ALL_POMMELS = ["pommel"] + [f"{s}_pommel" for s in WEAPON_PART_SETS]

_BASIC_PARTS = [["blade"], ["handle"], ["hilt"], ["pommel"]]
_FULL_PARTS = [ALL_BLADES, ["handle"], ALL_HILTS, ALL_POMMELS]
_POLEARM_PARTS = [ALL_BLADES, ALL_HANDLES, ALL_HILTS, ALL_POMMELS]

# Composite weapons: weapon -> [blades, handles, hilts, pommels]
# First entry in each slot list is the fallback part.
COMPOSITE_WEAPON_PARTS: dict[str, list[list[str]]] = {
    "chakram": _BASIC_PARTS,
    "claymore": _FULL_PARTS,
    "cutlass": _FULL_PARTS,
    "dagger": _FULL_PARTS,
    "glaive": _POLEARM_PARTS,
    "halberd": _POLEARM_PARTS,
    "katana": _FULL_PARTS,
    "kriegsmesser": _FULL_PARTS,
    "longsword": _FULL_PARTS,
    "kunai": _FULL_PARTS,
    "longaxe": _POLEARM_PARTS,
    "poleaxe": _POLEARM_PARTS,
    "rapier": _FULL_PARTS,
    "saber": _FULL_PARTS,
    "scythe": _BASIC_PARTS,
    "sickle": _FULL_PARTS,
    "warhammer": _POLEARM_PARTS,
    "zweihander": _FULL_PARTS,
    "pike": _POLEARM_PARTS,
    "double_axe": _POLEARM_PARTS,
}

# Composite weapons that currently have trim layers generated
TRIMMED_WEAPONS = {"longsword", "kriegsmesser"}

# 3D-modeled weapons (parent: weapons/<w>/base, texture key "0" + "particle")
MODELED_3D_WEAPONS = ["arm_blade", "battlesaw"]

# Flat recolored weapons (parent: weapons/<w>/base, texture key "layer0")
FLAT_VARIANT_WEAPONS = ["shuriken"]

# ---------------------------------------------------------------------------
# Arcane Runes
# ---------------------------------------------------------------------------

RUNE_ITEMS = [
    "amplify_rune",
    "ball_rune",
    "beam_rune",
    "bolt_rune",
    "break_rune",
    "convergence_rune",
    "differ_rune",
    "direct_rune",
    "heal_rune",
    "kernel_rune",
    "missile_rune",
    "nearby_rune",
    "next_rune",
    "origin_rune",
    "pick_up_rune",
    "point_rune",
    "self_rune",
    "size_rune",
    "slice_rune",
    "swap_rune",
    "teleport_rune",
    "trace_rune",
    "wall_rune",
    "zone_rune",
]

# ---------------------------------------------------------------------------
# Glyphs & Glyphsherds
# ---------------------------------------------------------------------------

# Item-definition glyph categories: suffix -> (tablet, material)
GLYPH_ITEM_CATEGORIES: dict[str, tuple[str, str]] = {
    "glyphsherd": ("brick", "diamond"),
}

# Glyphs with glyphsherd item definitions
GLYPH_ITEM_NAMES = [
    "assault",
    "break",
    "finesse",
    "force",
    "gravity",
    "guard",
    "grasp",
    "jump",
    "range",
    "size",
    "steadfast",
    "swift",
    "vitality",
    "unknown",
]

# Glyphs with model JSONs (includes "feather")
GLYPH_MODEL_NAMES = [
    "assault",
    "break",
    "feather",
    "finesse",
    "force",
    "gravity",
    "guard",
    "grasp",
    "jump",
    "range",
    "size",
    "steadfast",
    "swift",
    "vitality",
    "unknown",
]

GLYPH_TABLETS = ["brick", "clay", "tuff", "nether_brick", "deepslate"]

GLYPH_MATERIALS = ["diamond", "silver", "gold", "mithril"]

# ---------------------------------------------------------------------------
# Generic Items & Fish (both live under models/item/generic/ & textures/item/generic/)
# ---------------------------------------------------------------------------

# Flat generic items that get BOTH assets/odyssey/items/<name>.json
# AND assets/odyssey/models/item/generic/<name>.json
GENERIC_ITEMS = [
    # Ingredients & Materials
    "spell_scroll",
    "arcane_pen",
    "arcane_stylus",
    "arcanomicon",
    "alexandrite",
    "anodized_titanium_ingot",
    "cinnabar_shard",
    "coagulated_blood",
    "crystal_alloy_ingot",
    "ectoplasm",
    "heated_titanium_ingot",
    "iridium_ingot",
    "iridium_nugget",
    "irradiated_rod",
    "irradiated_shard",
    "jade",
    "jovianite",
    "kunzite",
    "mithril_ingot",
    "neptunian",
    "ruby",
    "sculk_heart",
    "silver_ingot",
    "silver_nugget",
    "soul_quartz",
    "soul_steel_ingot",
    "spectreglass",
    "spectreglass_chisel",
    "sulfur_powder",
    "titanium_ingot",
    "warden_entrails",
    # Misc & Accessories
    "ancient_tablet",
    "blazing_rocket",
    "builders_gauntlet",
    "crystal_alloy_trimmers",
    "crystalline_compost",
    "crystalline_potion",
    "explosive_arrow",
    "fish_bones",
    "irradiated_fruit",
    "music_disc_aura_monster",
    "music_disc_gilded",
    "ominous_eye",
    "opal_earrings",
    "prismatic_name_tag",
    "sculk_pointer",
    "shadow_trial_key",
    "soul_omamori",
    "soul_spice",
    "totem_of_vexing",
    # Smithing Templates & Patterns
    "imperial_armor_trim_smithing_template",
    "voyager_armor_trim_smithing_template",
    "leaf_armor_trim_smithing_template",
    "danger_armor_trim_smithing_template",
    "ring_armor_trim_smithing_template",
    "cross_weapon_trim_smithing_template",
    "spine_weapon_trim_smithing_template",
    "wings_weapon_trim_smithing_template",
    "trace_weapon_trim_smithing_template",
    "jewel_weapon_trim_smithing_template",
    "iridium_upgrade_template",
    "mithril_upgrade_template",
    "soul_steel_upgrade_template",
    "titanium_upgrade_template",
    "blade_part_upgrade_template",
    "handle_part_upgrade_template",
    "pommel_part_upgrade_template",
    "hilt_part_upgrade_template",
    "empty_part_upgrade_template",
    "crystal_alloy_upgrade_template",
    "voyager_part_pattern",
    "danger_part_pattern",
    "seraph_part_pattern",
    "marauder_part_pattern",
    "crusader_part_pattern",
    "vandal_part_pattern",
    "imperial_part_pattern",
    "fancy_part_pattern",
    "humble_part_pattern",
    "empty_part_pattern",
    "mastercrafted_tool_template",
    # Enchanting Tomes
    "blank_tome",
    "gilded_book",
    "tome_of_avarice",
    "tome_of_banishment",
    "tome_of_discharge",
    "tome_of_embrace",
    "tome_of_euphony",
    "tome_of_expenditure",
    "tome_of_extraction",
    "tome_of_harmony",
    "tome_of_imitation",
    "tome_of_infusion",
    "tome_of_polymerization",
    "tome_of_promotion",
    "tome_of_replication",
    # Glyphic Clay & Glazed Pieces
    "clay_dowel",
    "clay_key",
    "clay_skull",
    "clay_totem",
    "clay_orb",
    "clay_rods",
    "glazed_dowel",
    "glazed_key",
    "glazed_skull",
    "glazed_totem",
    "glazed_orb",
    "glazed_rods",
    # Food & Boba
    "allium_jade_boba_tea",
    "bacon",
    "berry_tart",
    "brisket",
    "chocolate_mochi",
    "coffee",
    "cooked_brisket",
    "cornflower_ceylon_boba_tea",
    "crystal_candy",
    "dog_milk_bone",
    "dog_sizzle_crisp",
    "dog_spinach",
    "earl_lily_boba_tea",
    "fish_n_chips",
    "french_toast",
    "fruit_bowl",
    "green_apple",
    "matcha_melon_boba_tea",
    "oolong_orchid_boba_tea",
    "salmon_nigiri",
    "salmon_roll",
    "shoyu_ramen",
    "spider_eye_boba",
    "steak_and_eggs",
    "thai_tulip_boba_tea",
    "tonkatsu",
    "tonkotsu_ramen",
]

# Fish items (textures & models live in generic/)
FISH_ITEMS = [
    "alaska_blackfish",
    "anchovy",
    "arapaima",
    "armoured_catfish",
    "axolotl",
    "bass",
    "black_seabass",
    "blind_cave_fish",
    "blind_minnow",
    "bluegill",
    "bujurqui",
    "carp",
    "catfish",
    "crappie",
    "echo_fish",
    "european_eel",
    "flounder",
    "flying_fish",
    "freshwater_pufferfish",
    "gar",
    "guppy",
    "gurnard",
    "herring",
    "humpback_whitefish",
    "lamprey",
    "mahi_mahi",
    "mediterranean_killifish",
    "monkfish",
    "muskellunge",
    "northern_pike",
    "oarfish",
    "opah",
    "painted_moray",
    "pale_fish",
    "piranha",
    "rainbow_wrasse",
    "salmon",
    "shad",
    "siberian_sturgeon",
    "skate",
    "spoonhead_sculpin",
    "striped_perch",
    "sturgeon",
    "swordfish",
    "tunisian_barb",
    "walleye",
    "wolffish",
]

# Generic items whose item definition in assets/odyssey/items/<name>.json is
# hand-authored (display_context / select / composite), so only their flat
# model in assets/odyssey/models/item/generic/<name>.json is generated.
HAND_AUTHORED_ITEM_DEFS = {
    "arcane_book",
    "oarfish",
}

# Model-only flat entries in assets/odyssey/models/item/generic/
GENERIC_MODELS_ONLY = [
    "arcane_book",
    "blank_rune",
    "scroll_open",
    "scroll_closed",
]


# Potion appearance layers. The first item in each list is the legacy fallback.
POTION_BOTTLES = [
    "potion_bottle",
    "volumetric_bottle",
    "square_bottle",
    "concoction_bottle",
    "conical_bottle",
    "pearshape_bottle",
    "tonic_bottle",
    "dairyshape_bottle",
    "round_bottle",
    "oil_bottle",
    "heart_bottle",
    "potent_bottle",
    "compact_bottle",
    "standard_bottle",
    "aura_bottle",
]
POTION_CAPS = [
    "potion_cap",
    "tall_cap",
    "short_cap",
    "diamond_cap",
    "skull_cap",
    "ring_cap",
    "screw_cap",
    "splash_cap",
    "lingering_cap",
    "fuse_cap",
    "valve_cap",
]
