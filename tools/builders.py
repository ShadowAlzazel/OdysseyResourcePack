"""Pure asset builders for OdysseyResourcePack.

Each `build_<target>()` function returns a `dict[str, dict]` mapping
pack-relative POSIX paths (e.g. `"assets/odyssey/items/ruby.json"`) to
their JSON data objects. Nothing writes to disk here; `tools/generate.py`
handles verification, diffing, and writing.
"""

from __future__ import annotations

import itertools
from typing import Callable

import catalog as C

FileMap = dict[str, dict]
NS = C.NAMESPACE


# ---------------------------------------------------------------------------
# Generic & Fish
# ---------------------------------------------------------------------------

def _flat_item_def(model_ref: str) -> dict:
    return {
        "model": {
            "type": "minecraft:model",
            "model": model_ref,
        }
    }


def _flat_item_model(texture_ref: str, parent: str = "minecraft:item/generated") -> dict:
    return {
        "parent": parent,
        "textures": {
            "layer0": texture_ref,
        },
    }


def build_generic() -> FileMap:
    files: FileMap = {}
    for name in C.GENERIC_ITEMS:
        if name not in C.HAND_AUTHORED_ITEM_DEFS:
            files[f"assets/{NS}/items/{name}.json"] = _flat_item_def(
                f"{NS}:item/generic/{name}"
            )
        files[f"assets/{NS}/models/item/generic/{name}.json"] = _flat_item_model(
            f"{NS}:item/generic/{name}"
        )
    for name in C.GENERIC_MODELS_ONLY:
        files[f"assets/{NS}/models/item/generic/{name}.json"] = _flat_item_model(
            f"{NS}:item/generic/{name}"
        )
    return files


def build_fish() -> FileMap:
    files: FileMap = {}
    for name in C.FISH_ITEMS:
        if name not in C.HAND_AUTHORED_ITEM_DEFS:
            files[f"assets/{NS}/items/{name}.json"] = _flat_item_def(
                f"{NS}:item/generic/{name}"
            )
        files[f"assets/{NS}/models/item/generic/{name}.json"] = _flat_item_model(
            f"{NS}:item/generic/{name}"
        )
    return files


# ---------------------------------------------------------------------------
# Arcane Runes
# ---------------------------------------------------------------------------

def build_runes() -> FileMap:
    files: FileMap = {}
    for rune in C.RUNE_ITEMS:
        mark = rune.replace("_rune", "_rune_mark")
        files[f"assets/{NS}/items/{rune}.json"] = _flat_item_def(
            f"{NS}:item/arcane/{rune}"
        )
        files[f"assets/{NS}/models/item/arcane/{mark}.json"] = _flat_item_model(
            f"{NS}:item/arcane/{mark}"
        )
        files[f"assets/{NS}/models/item/arcane/{rune}.json"] = {
            "parent": "minecraft:item/generated",
            "textures": {
                "layer0": f"{NS}:item/arcane/blank_rune",
                "layer1": f"{NS}:item/arcane/{mark}",
            },
        }
    return files


# ---------------------------------------------------------------------------
# Glyphs & Glyphsherds
# ---------------------------------------------------------------------------

def build_glyphs() -> FileMap:
    files: FileMap = {}
    for suffix, (tablet, material) in C.GLYPH_ITEM_CATEGORIES.items():
        for glyph in C.GLYPH_ITEM_NAMES:
            files[f"assets/{NS}/items/{glyph}_{suffix}.json"] = {
                "model": {
                    "type": "minecraft:composite",
                    "models": [
                        {
                            "type": "minecraft:model",
                            "model": f"{NS}:item/glyphs/{tablet}_tablet",
                        },
                        {
                            "type": "minecraft:model",
                            "model": f"{NS}:item/glyphs/{glyph}_glyph_{material}",
                        },
                    ],
                }
            }
    for glyph in C.GLYPH_MODEL_NAMES:
        for material in C.GLYPH_MATERIALS:
            files[f"assets/{NS}/models/item/glyphs/{glyph}_glyph_{material}.json"] = (
                _flat_item_model(f"{NS}:item/glyphs/{glyph}_glyph_{material}")
            )
    for tablet in C.GLYPH_TABLETS:
        files[f"assets/{NS}/models/item/glyphs/{tablet}_tablet.json"] = (
            _flat_item_model(f"{NS}:item/glyphs/{tablet}_tablet")
        )
    return files


# ---------------------------------------------------------------------------
# Bucklers
# ---------------------------------------------------------------------------

def build_bucklers() -> FileMap:
    files: FileMap = {}
    for mat in C.BUCKLER_MATERIALS:
        files[f"assets/{NS}/items/{mat}_buckler.json"] = {
            "model": {
                "type": "minecraft:condition",
                "on_false": {
                    "type": "minecraft:model",
                    "model": f"{NS}:item/equipment/buckler/variants/{mat}",
                },
                "on_true": {
                    "type": "minecraft:model",
                    "model": f"{NS}:item/equipment/buckler/variants/{mat}_blocking",
                },
                "property": "minecraft:using_item",
            }
        }
        tex = f"{NS}:item/equipment/buckler/texture_{mat}"
        files[f"assets/{NS}/models/item/equipment/buckler/variants/{mat}.json"] = {
            "parent": f"{NS}:item/equipment/buckler/base",
            "textures": {"0": tex, "particle": tex},
        }
        files[
            f"assets/{NS}/models/item/equipment/buckler/variants/{mat}_blocking.json"
        ] = {
            "parent": f"{NS}:item/equipment/buckler/base_blocking",
            "textures": {"0": tex, "particle": tex},
        }
    return files


# ---------------------------------------------------------------------------
# Tools (Odyssey material variants)
# ---------------------------------------------------------------------------

def build_tools() -> FileMap:
    files: FileMap = {}
    for tool in C.TOOLS:
        for mat in C.ODYSSEY_GEAR_MATERIALS:
            item_name = f"{mat}_{tool}"
            files[f"assets/{NS}/items/{item_name}.json"] = _flat_item_def(
                f"{NS}:item/tools/{tool}/{item_name}"
            )
            files[f"assets/{NS}/models/item/tools/{tool}/{item_name}.json"] = {
                "parent": f"{NS}:item/tools/{tool}/_base",
                "textures": {
                    "layer0": f"{NS}:item/tool/{tool}_{mat}",
                },
            }
    return files


# ---------------------------------------------------------------------------
# Armor (Vanilla overrides + Odyssey armor + trim models)
# ---------------------------------------------------------------------------

_LEATHER_TINT = [{"type": "minecraft:dye", "default": -6265536}]


def _armor_trim_model(material: str, slot: str, trim_name: str, armor_ns: str) -> dict:
    trim_id = f"{trim_name}_darker" if trim_name == material else trim_name
    layer0 = (
        f"{NS}:item/armor/{material}_{slot}"
        if armor_ns == NS
        else f"minecraft:item/{material}_{slot}"
    )
    if material == "leather":
        textures = {
            "layer0": layer0,
            "layer1": f"{layer0}_overlay",
            "layer2": f"minecraft:trims/items/{slot}_trim_{trim_id}",
        }
    else:
        textures = {
            "layer0": layer0,
            "layer1": f"minecraft:trims/items/{slot}_trim_{trim_id}",
        }
    return {
        "parent": "minecraft:item/generated",
        "textures": textures,
    }


def build_armor() -> FileMap:
    files: FileMap = {}

    # Vanilla armor item definitions (minecraft:items/<mat>_<slot>.json)
    for mat in C.VANILLA_ARMOR_MATERIALS:
        is_leather = mat == "leather"
        for slot in C.ARMOR_SLOTS:
            stem = f"{mat}_{slot}"
            cases = []
            for trim_name, trim_ns in C.TRIM_MATERIAL_MAP.items():
                model_path = (
                    f"minecraft:item/{stem}_{trim_name}_trim"
                    if trim_ns == "minecraft"
                    else f"{NS}:item/armor/{stem}_{trim_name}_trim"
                )
                entry_model: dict = {"type": "minecraft:model", "model": model_path}
                if is_leather:
                    entry_model["tints"] = _LEATHER_TINT
                cases.append({"model": entry_model, "when": f"{trim_ns}:{trim_name}"})

            fallback: dict = {
                "type": "minecraft:model",
                "model": f"minecraft:item/{stem}",
            }
            if is_leather:
                fallback["tints"] = _LEATHER_TINT

            files[f"assets/minecraft/items/{stem}.json"] = {
                "model": {
                    "type": "minecraft:select",
                    "cases": cases,
                    "fallback": fallback,
                    "property": "minecraft:trim_material",
                }
            }

            # Odyssey trim models for vanilla armor
            for trim_name in C.ODYSSEY_TRIMS:
                files[f"assets/{NS}/models/item/armor/{stem}_{trim_name}_trim.json"] = (
                    _armor_trim_model(mat, slot, trim_name, "minecraft")
                )

    # Odyssey armor item definitions + base & trim models
    for mat in C.ODYSSEY_ARMOR_MATERIALS:
        for slot in C.ARMOR_SLOTS:
            stem = f"{mat}_{slot}"
            cases = [
                {
                    "model": {
                        "type": "minecraft:model",
                        "model": f"{NS}:item/armor/{stem}_{trim_name}_trim",
                    },
                    "when": f"{trim_ns}:{trim_name}",
                }
                for trim_name, trim_ns in C.TRIM_MATERIAL_MAP.items()
            ]
            files[f"assets/{NS}/items/{stem}.json"] = {
                "model": {
                    "type": "minecraft:select",
                    "cases": cases,
                    "fallback": {
                        "type": "minecraft:model",
                        "model": f"{NS}:item/armor/{stem}",
                    },
                    "property": "minecraft:trim_material",
                }
            }
            files[f"assets/{NS}/models/item/armor/{stem}.json"] = _flat_item_model(
                f"{NS}:item/armor/{stem}"
            )
            for trim_name in C.TRIM_MATERIAL_MAP:
                files[f"assets/{NS}/models/item/armor/{stem}_{trim_name}_trim.json"] = (
                    _armor_trim_model(mat, slot, trim_name, NS)
                )

    return files


# ---------------------------------------------------------------------------
# Weapons (composite, 3D modeled, flat variants, and weapon trims)
# ---------------------------------------------------------------------------

def _weapon_trim_selector(weapon: str) -> dict:
    cases = []
    for pattern in C.WEAPON_TRIMS:
        trim_cases = [
            {
                "model": {
                    "type": "minecraft:model",
                    "model": f"{NS}:item/weapons/{weapon}/trims/{pattern}_{mat}_trim",
                },
                "when": f"{ns}:{mat}",
            }
            for mat, ns in C.TRIM_MATERIAL_MAP.items()
        ]
        cases.append(
            {
                "model": {
                    "type": "minecraft:select",
                    "cases": trim_cases,
                    "fallback": {
                        "type": "minecraft:model",
                        "model": f"{NS}:item/weapons/{weapon}/no_trim",
                    },
                    "property": "minecraft:trim_material",
                },
                "when": f"{pattern}_trim",
            }
        )
    return {
        "type": "minecraft:select",
        "cases": cases,
        "fallback": {
            "type": "minecraft:model",
            "model": f"{NS}:item/weapons/{weapon}/no_trim",
        },
        "property": "minecraft:custom_model_data",
        "index": 5,
    }


def build_weapons() -> FileMap:
    files: FileMap = {}

    # 1. Composite weapons
    for weapon, part_groups in C.COMPOSITE_WEAPON_PARTS.items():
        all_parts = list(itertools.chain.from_iterable(part_groups))

        for part in all_parts:
            files[f"assets/{NS}/models/item/weapons/{weapon}/{part}.json"] = {
                "parent": f"{NS}:item/weapons/{weapon}/_base",
                "textures": {"layer0": f"{NS}:item/weapon/{weapon}/{part}"},
            }

        for mat in C.WEAPON_MATERIALS:
            # Item definition
            models = []
            for idx, group in enumerate(part_groups, start=1):
                models.append(
                    {
                        "type": "minecraft:select",
                        "cases": [
                            {
                                "model": {
                                    "type": "minecraft:model",
                                    "model": f"{NS}:item/weapons/{weapon}/composite/{part}_{mat}",
                                },
                                "when": part,
                            }
                            for part in group
                        ],
                        "fallback": {
                            "type": "minecraft:model",
                            "model": f"{NS}:item/weapons/{weapon}/composite/{group[0]}_{mat}",
                        },
                        "property": "minecraft:custom_model_data",
                        "index": idx,
                    }
                )
            if weapon in C.TRIMMED_WEAPONS:
                models.append(_weapon_trim_selector(weapon))

            files[f"assets/{NS}/items/{mat}_{weapon}.json"] = {
                "model": {
                    "type": "minecraft:composite",
                    "models": models,
                }
            }

            # Composite part models
            for part in all_parts:
                files[
                    f"assets/{NS}/models/item/weapons/{weapon}/composite/{part}_{mat}.json"
                ] = {
                    "parent": f"{NS}:item/weapons/{weapon}/{part}",
                    "textures": {
                        "layer0": f"{NS}:item/weapon/{weapon}/{part}_{mat}",
                    },
                }

        # Weapon trims
        if weapon in C.TRIMMED_WEAPONS:
            for pattern in C.WEAPON_TRIMS:
                files[
                    f"assets/{NS}/models/item/weapons/{weapon}/{pattern}_trim.json"
                ] = {
                    "parent": f"{NS}:item/weapons/{weapon}/_base",
                    "textures": {"layer0": f"{NS}:item/weapon/{weapon}/{pattern}_trim"},
                }
                for trim_mat in C.TRIM_MATERIAL_MAP:
                    files[
                        f"assets/{NS}/models/item/weapons/{weapon}/trims/{pattern}_{trim_mat}_trim.json"
                    ] = {
                        "parent": f"{NS}:item/weapons/{weapon}/{pattern}_trim",
                        "textures": {
                            "layer0": f"{NS}:item/weapon/{weapon}/{pattern}_trim_{trim_mat}",
                        },
                    }

    # 2. 3D modeled weapons (arm_blade, battlesaw)
    for weapon in C.MODELED_3D_WEAPONS:
        for mat in C.WEAPON_MATERIALS:
            files[f"assets/{NS}/items/{mat}_{weapon}.json"] = _flat_item_def(
                f"{NS}:item/weapons/{weapon}/variants/{mat}"
            )
            tex = f"{NS}:item/weapon/{weapon}/texture_{mat}"
            files[
                f"assets/{NS}/models/item/weapons/{weapon}/variants/{mat}.json"
            ] = {
                "parent": f"{NS}:item/weapons/{weapon}/base",
                "textures": {"0": tex, "particle": tex},
            }

    # 3. Flat recolored weapons (shuriken)
    for weapon in C.FLAT_VARIANT_WEAPONS:
        for mat in C.WEAPON_MATERIALS:
            files[f"assets/{NS}/items/{mat}_{weapon}.json"] = _flat_item_def(
                f"{NS}:item/weapons/{weapon}/variants/{mat}"
            )
            files[
                f"assets/{NS}/models/item/weapons/{weapon}/variants/{mat}.json"
            ] = {
                "parent": f"{NS}:item/weapons/{weapon}/base",
                "textures": {"layer0": f"{NS}:item/weapon/{weapon}/base_{mat}"},
            }

    return files


# ---------------------------------------------------------------------------
# Registry of all builder targets
# ---------------------------------------------------------------------------

def build_weapon_review() -> FileMap:
    """Select the normal weapon layers for a display-only oversized copy."""
    weapons = build_weapons()
    cases = []
    for weapon, parts in C.COMPOSITE_WEAPON_PARTS.items():
        if all(len(options) == 1 for options in parts):
            continue
        for material in C.WEAPON_MATERIALS:
            model = f"{material}_{weapon}"
            source = weapons[f"assets/{NS}/items/{model}.json"]["model"]
            cases.append({"when": f"{NS}:{model}", "model": source})
    return {
        f"assets/{NS}/items/ui/weapon_part_review.json": {
            "oversized_in_gui": True,
            "model": {
                "type": "minecraft:select",
                "property": "minecraft:custom_model_data",
                "index": 6,
                "cases": cases,
                "fallback": {"type": "minecraft:model", "model": "minecraft:item/iron_sword"},
            },
        }
    }


def build_potions() -> FileMap:
    """Generate the existing bottle-and-cap selectors and their layer models."""
    files: FileMap = {}
    models = f"assets/{NS}/models/item/misc"
    items = f"assets/{NS}/items"
    tint = [{"type": "minecraft:potion", "default": -13083194}]

    def layer(name: str, tinted: bool) -> dict:
        model = {"type": "minecraft:model", "model": f"{NS}:item/misc/alchemy_potion/{name}"}
        if tinted:
            model["tints"] = tint
        return model

    selectors = []
    for index, names in ((1, C.POTION_BOTTLES), (2, C.POTION_CAPS)):
        tinted = index == 1
        selectors.append({
            "type": "minecraft:select",
            "cases": [{"model": layer(name, tinted), "when": name} for name in names],
            "fallback": layer(names[0], tinted),
            "property": "minecraft:custom_model_data",
            "index": index,
        })
        for name in names:
            texture = f"{NS}:item/misc/{name}"
            files[f"{models}/alchemy_potion/{name}.json"] = {
                "parent": "minecraft:item/generated",
                "textures": {"layer0": f"{texture}_overlay", "layer1": texture}
                if tinted else {"layer0": texture},
            }

    files[f"{items}/alchemy_potion.json"] = {"model": {"type": "minecraft:composite", "models": selectors}}
    return files


TARGETS: dict[str, Callable[[], FileMap]] = {
    "generic": build_generic,
    "fish": build_fish,
    "runes": build_runes,
    "glyphs": build_glyphs,
    "bucklers": build_bucklers,
    "tools": build_tools,
    "armor": build_armor,
    "weapons": build_weapons,
    "weapon_review": build_weapon_review,
    "potions": build_potions,
}


def weapon_atlas_textures() -> list[str]:
    """Return every weapon & tool base texture that needs paletted_permutations."""
    lines = [f"{NS}:item/tool/{tool}" for tool in C.TOOLS]
    for weapon, part_groups in C.COMPOSITE_WEAPON_PARTS.items():
        for part in itertools.chain.from_iterable(part_groups):
            lines.append(f"{NS}:item/weapon/{weapon}/{part}")
    for weapon in C.FLAT_VARIANT_WEAPONS:
        lines.append(f"{NS}:item/weapon/{weapon}/base")
    return lines
