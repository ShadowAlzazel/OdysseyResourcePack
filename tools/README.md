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

# Check that disk JSON matches catalog.py, textures exist, and assets/ has no scripts
python tools/generate.py --check

# Preview or regenerate a single family (e.g. generic, fish, weapons, armor)
python tools/generate.py --dry-run generic fish
python tools/generate.py generic fish

# Validate pack JSON only
python tools/build_pack.py 26.4 --check

# Build release zip and print SHA-1
python tools/build_pack.py 26.4
```
