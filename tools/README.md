# OdysseyResourcePack Tools

All Python builders and packaging scripts live here so `assets/` stays pure
pack content (no `.py` or `.bat` files anywhere inside `assets/`).

## Files

- `catalog.py` — Single source of truth for materials, trims, weapons, tools,
  armor, bucklers, runes, glyphs, generic items, and fish.
- `builders.py` — Pure JSON builders for every generated asset family.
- `generate.py` — CLI to check parity/textures or regenerate one or all families.
- `build_pack.py` — Validates JSON, enforces zero scripts in `assets/`, builds
  reproducible `odyssey-resource-pack-v<version>.zip`, and prints the SHA-1
  for `MinecraftOdyssey` (`OdysseyAssets.kt`).

## Common Commands

```bash
# List generator targets and counts
python tools/generate.py --list

# Check that disk JSON matches catalog.py, atlas & weapon PNGs are valid, and assets/ has no scripts
python tools/generate.py --check

# Sync weapon paletted_permutations in assets/minecraft/atlases/items.json from catalog.py
python tools/generate.py --sync-atlas --yes

# Preview or regenerate a single family (e.g. generic, fish, weapons, weapon_review, armor)
python tools/generate.py --dry-run generic fish
python tools/generate.py generic fish

# Validate pack JSON only
python tools/build_pack.py 26.4 --check

# Build release zip and print SHA-1
python tools/build_pack.py 26.4
```

## Weapon Part Authoring & Validation

Composite weapons live in `catalog.COMPOSITE_WEAPON_PARTS` (`[blades, handles, hilts, pommels]`):

- **4-part polearms & long-shafts** (`double_axe`, `glaive`, `halberd`, `longaxe`, `pike`, `poleaxe`, `warhammer`) use `_POLEARM_PARTS` (all 9 styles for `blade`, `handle`, `hilt`, and `pommel`).
- **3-part blades & greatswords** (`claymore`, `cutlass`, `dagger`, `katana`, `kriegsmesser`, `kunai`, `longsword`, `rapier`, `saber`, `sickle`, `zweihander`) use `_FULL_PARTS` (all 9 styles for `blade`, `hilt`, and `pommel`; standard `handle`).
- **Palette & size rules:** Every composite part PNG must match its weapon's base canvas dimensions (`32x32`, `48x48`, or `64x64`) and use only colors from `assets/odyssey/textures/palettes/colormap/weapon_palettes/base_weapon_palette.png` (plus the documented fixed-accent allowlist in `generate.py`). `python tools/generate.py --check` enforces atlas parity, PNG dimensions, non-empty styled parts, and palette compliance with pure Python stdlib.
- Keep `WeaponPartCatalog.kt` in `MinecraftOdyssey` in sync whenever a weapon gains new customizable part slots.
