#!/usr/bin/env python3
"""Unified generator and verifier for OdysseyResourcePack assets.

Replaces the scattered `_gen_*.py` scripts that used to live inside `assets/`.
All item lists, materials, trims, and weapon parts live in `tools/catalog.py`.

USAGE
    python tools/generate.py --list                # list targets & file counts
    python tools/generate.py --check [target...]   # verify disk parity, atlas, PNGs, & clean assets/
    python tools/generate.py --dry-run [target...] # preview what would change
    python tools/generate.py [target...]           # generate (prompts before writing)
    python tools/generate.py [target...] --yes     # generate without prompt
    python tools/generate.py --atlas-weapons       # print weapon/tool atlas texture list
    python tools/generate.py --sync-atlas [--yes]  # sync weapon paletted_permutations in items.json
"""

from __future__ import annotations

import argparse
import itertools
import json
import struct
import sys
import zlib
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
ROOT = TOOLS_DIR.parent
sys.path.insert(0, str(TOOLS_DIR))

import builders as B  # noqa: E402
import catalog as C  # noqa: E402

FORBIDDEN_ASSET_SUFFIXES = {".py", ".pyc", ".bat"}
FORBIDDEN_ASSET_FILENAMES = {"_block_atlas.txt"}
FORBIDDEN_ASSET_DIRS = {"__pycache__"}

WEAPON_ATLAS_PATH = ROOT / "assets/minecraft/atlases/items.json"
WEAPON_PALETTE_PATH = (
    ROOT / "assets/odyssey/textures/palettes/colormap/weapon_palettes/base_weapon_palette.png"
)
# Intentional fixed accent pixels (do not recolor across materials):
#   - tan leather wraps on vandal hilts
#   - blue cloth shaft wrap on base pike handle
ALLOWED_FIXED_WEAPON_RGB: set[tuple[int, int, int]] = {
    (130, 96, 65),
    (168, 128, 84),
    (180, 139, 91),
    (199, 158, 103),
    (86, 107, 155),
    (121, 128, 194),
    (189, 173, 199),
}
ALLOWED_EMPTY_WEAPON_PARTS: set[str] = {
    "chakram/hilt",
    "chakram/pommel",
    "glaive/pommel",
    "scythe/pommel",
}


def _read_png_rgba(path: Path) -> tuple[int, int, set[tuple[int, int, int]]]:
    """Pure-stdlib PNG reader returning (width, height, set_of_opaque_rgb)."""
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG")
    pos = 8
    width = height = bit_depth = color_type = 0
    plte = b""
    trns = b""
    idat_chunks: list[bytes] = []
    while pos < len(data):
        length, ctype = struct.unpack(">I4s", data[pos : pos + 8])
        chunk = data[pos + 8 : pos + 8 + length]
        pos += 12 + length
        if ctype == b"IHDR":
            width, height, bit_depth, color_type, _, _, interlace = struct.unpack(">IIBBBBB", chunk)
            if bit_depth != 8 or interlace != 0:
                raise ValueError(f"unsupported PNG format (depth={bit_depth}, interlace={interlace})")
        elif ctype == b"PLTE":
            plte = chunk
        elif ctype == b"tRNS":
            trns = chunk
        elif ctype == b"IDAT":
            idat_chunks.append(chunk)
        elif ctype == b"IEND":
            break

    bpp_map = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}
    if color_type not in bpp_map:
        raise ValueError(f"unsupported PNG color_type={color_type}")
    bpp = bpp_map[color_type]
    stride = width * bpp
    raw = zlib.decompress(b"".join(idat_chunks))
    prev = bytearray(stride)
    colors: set[tuple[int, int, int]] = set()
    idx = 0

    for _ in range(height):
        filt = raw[idx]
        idx += 1
        row = bytearray(raw[idx : idx + stride])
        idx += stride
        if filt == 1:  # Sub
            for i in range(bpp, stride):
                row[i] = (row[i] + row[i - bpp]) & 0xFF
        elif filt == 2:  # Up
            for i in range(stride):
                row[i] = (row[i] + prev[i]) & 0xFF
        elif filt == 3:  # Average
            for i in range(stride):
                left = row[i - bpp] if i >= bpp else 0
                row[i] = (row[i] + ((left + prev[i]) >> 1)) & 0xFF
        elif filt == 4:  # Paeth
            for i in range(stride):
                a = row[i - bpp] if i >= bpp else 0
                b = prev[i]
                c = prev[i - bpp] if i >= bpp else 0
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                row[i] = (row[i] + pr) & 0xFF
        elif filt != 0:
            raise ValueError(f"unknown PNG filter {filt}")

        if color_type == 6:  # RGBA
            for i in range(0, stride, 4):
                if row[i + 3] > 0:
                    colors.add((row[i], row[i + 1], row[i + 2]))
        elif color_type == 2:  # RGB
            for i in range(0, stride, 3):
                colors.add((row[i], row[i + 1], row[i + 2]))
        elif color_type == 3:  # Indexed
            for i in range(stride):
                pi = row[i]
                alpha = trns[pi] if pi < len(trns) else 255
                if alpha > 0:
                    colors.add((plte[pi * 3], plte[pi * 3 + 1], plte[pi * 3 + 2]))
        elif color_type == 4:  # Grayscale + Alpha
            for i in range(0, stride, 2):
                if row[i + 1] > 0:
                    g = row[i]
                    colors.add((g, g, g))
        elif color_type == 0:  # Grayscale
            for i in range(stride):
                g = row[i]
                colors.add((g, g, g))
        prev = row

    return width, height, colors


def _find_weapon_atlas_source(atlas_data: dict) -> dict | None:
    for src in atlas_data.get("sources", []):
        if (
            src.get("type") == "paletted_permutations"
            and src.get("palette_key") == f"{C.NAMESPACE}:colormap/weapon_palettes/base_weapon_palette"
        ):
            return src
    return None


def _check_weapon_atlas_and_pngs() -> tuple[list[str], list[str]]:
    """Validate weapon atlas parity and composite weapon part PNG dimensions/palettes."""
    atlas_issues: list[str] = []
    png_issues: list[str] = []

    if not WEAPON_ATLAS_PATH.is_file():
        atlas_issues.append("Missing assets/minecraft/atlases/items.json")
    else:
        atlas_data = json.loads(WEAPON_ATLAS_PATH.read_text(encoding="utf-8-sig"))
        src = _find_weapon_atlas_source(atlas_data)
        if src is None:
            atlas_issues.append("Missing weapon paletted_permutations source in items.json")
        else:
            listed = set(src.get("textures", []))
            for tex in B.weapon_atlas_textures():
                if tex not in listed:
                    atlas_issues.append(f"Atlas missing texture: {tex}")
                rel = tex.split(":", 1)[1]
                png = ROOT / "assets" / C.NAMESPACE / "textures" / f"{rel}.png"
                if not png.is_file():
                    atlas_issues.append(f"Atlas base PNG missing on disk: {png.relative_to(ROOT).as_posix()}")

    allowed_rgb = set(ALLOWED_FIXED_WEAPON_RGB)
    if WEAPON_PALETTE_PATH.is_file():
        _, _, pal_colors = _read_png_rgba(WEAPON_PALETTE_PATH)
        allowed_rgb |= pal_colors

    tex_root = ROOT / "assets" / C.NAMESPACE / "textures/item/weapon"
    for weapon, part_groups in C.COMPOSITE_WEAPON_PARTS.items():
        wdir = tex_root / weapon
        base_blade = wdir / "blade.png"
        if not base_blade.is_file():
            png_issues.append(f"{weapon}/blade.png missing")
            continue
        try:
            bw, bh, _ = _read_png_rgba(base_blade)
        except Exception as exc:
            png_issues.append(f"{weapon}/blade.png unreadable: {exc}")
            continue
        for part in itertools.chain.from_iterable(part_groups):
            png = wdir / f"{part}.png"
            key = f"{weapon}/{part}"
            if not png.is_file():
                png_issues.append(f"{key}.png missing")
                continue
            try:
                w, h, cols = _read_png_rgba(png)
            except Exception as exc:
                png_issues.append(f"{key}.png unreadable: {exc}")
                continue
            if (w, h) != (bw, bh):
                png_issues.append(f"{key}.png is {w}x{h}, expected {bw}x{bh}")
            if not cols and key not in ALLOWED_EMPTY_WEAPON_PARTS:
                png_issues.append(f"{key}.png is completely transparent/empty")
            bad_cols = sorted(cols - allowed_rgb)
            if bad_cols:
                png_issues.append(f"{key}.png has {len(bad_cols)} off-palette RGB color(s): {bad_cols[:4]}")

    return atlas_issues, png_issues


def run_sync_atlas(assume_yes: bool) -> int:
    """Sync weapon paletted_permutations textures in assets/minecraft/atlases/items.json."""
    atlas_data = json.loads(WEAPON_ATLAS_PATH.read_text(encoding="utf-8-sig"))
    src = _find_weapon_atlas_source(atlas_data)
    if src is None:
        print("ERROR: Could not find weapon paletted_permutations source in items.json")
        return 1

    existing: list[str] = list(src.get("textures", []))
    managed = B.weapon_atlas_textures()
    managed_set = set(managed)
    composite_prefixes = tuple(
        f"{C.NAMESPACE}:item/weapon/{w}/" for w in C.COMPOSITE_WEAPON_PARTS
    )
    tool_prefix = f"{C.NAMESPACE}:item/tool/"
    flat_prefixes = tuple(
        f"{C.NAMESPACE}:item/weapon/{w}/" for w in C.FLAT_VARIANT_WEAPONS
    )
    extras = [
        t
        for t in existing
        if t not in managed_set
        and not t.startswith(composite_prefixes)
        and not t.startswith(tool_prefix)
        and not t.startswith(flat_prefixes)
    ]
    updated = managed + extras
    added = [t for t in updated if t not in set(existing)]
    removed = [t for t in existing if t not in set(updated)]

    print(
        f"Weapon atlas: {len(existing)} -> {len(updated)} textures "
        f"(+{len(added)} added, -{len(removed)} removed)"
    )
    if not added and not removed and existing == updated:
        print("Atlas is already up to date.")
        return 0

    for t in added[:20]:
        print(f"  + {t}")
    if len(added) > 20:
        print(f"  ... +{len(added) - 20} more added")
    for t in removed[:20]:
        print(f"  - {t}")

    if not assume_yes:
        ans = input("\nUpdate assets/minecraft/atlases/items.json? (y/n): ").strip().lower()
        if ans != "y":
            print("Cancelled.")
            return 0

    src["textures"] = updated
    WEAPON_ATLAS_PATH.write_text(
        json.dumps(atlas_data, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print("Updated assets/minecraft/atlases/items.json.")
    return 0


def _collect_expected(target_names: list[str]) -> dict[str, dict]:
    expected: dict[str, dict] = {}
    for name in target_names:
        built = B.TARGETS[name]()
        for rel, obj in built.items():
            if rel in expected and expected[rel] != obj:
                raise RuntimeError(f"Conflicting builders for {rel} (target {name})")
            expected[rel] = obj
    return expected


def _find_stray_scripts() -> list[str]:
    bad: list[str] = []
    for path in sorted((ROOT / "assets").rglob("*")):
        if path.is_dir() and path.name in FORBIDDEN_ASSET_DIRS:
            bad.append(path.relative_to(ROOT).as_posix())
        elif path.is_file() and (
            path.suffix.lower() in FORBIDDEN_ASSET_SUFFIXES
            or path.name in FORBIDDEN_ASSET_FILENAMES
            or FORBIDDEN_ASSET_DIRS & set(path.parts)
        ):
            bad.append(path.relative_to(ROOT).as_posix())
    return bad


def _load_atlas_textures() -> set[str]:
    """Expand paletted_permutations in assets/*/atlases/items.json into texture IDs."""
    generated: set[str] = set()
    for atlas_path in (ROOT / "assets").glob("*/atlases/items.json"):
        data = json.loads(atlas_path.read_text(encoding="utf-8-sig"))
        for source in data.get("sources", []):
            if source.get("type") != "paletted_permutations":
                continue
            perms = source.get("permutations", {})
            for base in source.get("textures", []):
                if ":" not in base:
                    base = f"minecraft:{base}"
                for suffix in perms:
                    generated.add(f"{base}_{suffix}")
    return generated


def _texture_exists(tex_ref: str, atlas_textures: set[str]) -> bool:
    if not tex_ref.startswith(f"{C.NAMESPACE}:"):
        return True  # vanilla / external texture
    if tex_ref in atlas_textures:
        return True
    rel_tex = tex_ref.split(":", 1)[1]
    return (ROOT / "assets" / C.NAMESPACE / "textures" / f"{rel_tex}.png").is_file()


def _check_catalog_duplicates() -> list[str]:
    issues: list[str] = []
    named_lists = [
        ("GENERIC_ITEMS", C.GENERIC_ITEMS),
        ("FISH_ITEMS", C.FISH_ITEMS),
        ("RUNE_ITEMS", C.RUNE_ITEMS),
        ("WEAPON_MATERIALS", C.WEAPON_MATERIALS),
        ("ODYSSEY_GEAR_MATERIALS", C.ODYSSEY_GEAR_MATERIALS),
        ("VANILLA_ARMOR_MATERIALS", C.VANILLA_ARMOR_MATERIALS),
        ("ODYSSEY_ARMOR_MATERIALS", C.ODYSSEY_ARMOR_MATERIALS),
        ("BUCKLER_MATERIALS", C.BUCKLER_MATERIALS),
        ("ODYSSEY_TRIMS", C.ODYSSEY_TRIMS),
        ("VANILLA_TRIMS", C.VANILLA_TRIMS),
    ]
    for label, seq in named_lists:
        seen: set[str] = set()
        for item in seq:
            if item in seen:
                issues.append(f"Duplicate entry {item!r} in catalog.{label}")
            seen.add(item)
    overlap = set(C.GENERIC_ITEMS) & set(C.FISH_ITEMS)
    for item in sorted(overlap):
        issues.append(f"Item {item!r} listed in both GENERIC_ITEMS and FISH_ITEMS")
    return issues


def run_check(target_names: list[str]) -> int:
    expected = _collect_expected(target_names)
    missing: list[str] = []
    drifted: list[str] = []
    parse_errors: list[str] = []

    for rel, exp_obj in sorted(expected.items()):
        path = ROOT / rel
        if not path.is_file():
            missing.append(rel)
            continue
        try:
            actual = json.loads(path.read_text(encoding="utf-8-sig"))
        except (ValueError, UnicodeDecodeError) as exc:
            parse_errors.append(f"{rel}: {exc}")
            continue
        if actual != exp_obj:
            drifted.append(rel)

    atlas_textures = _load_atlas_textures()
    missing_textures: list[str] = []
    for rel, obj in sorted(expected.items()):
        textures = obj.get("textures")
        if not isinstance(textures, dict):
            continue
        for key, ref in textures.items():
            if isinstance(ref, str) and not _texture_exists(ref, atlas_textures):
                missing_textures.append(f"{rel} [{key}] -> {ref}")

    catalog_issues = _check_catalog_duplicates()
    stray_scripts = _find_stray_scripts()
    atlas_issues, png_issues = _check_weapon_atlas_and_pngs()

    print(
        f"Checked {len(expected)} generated files across "
        f"{len(target_names)} target(s): {', '.join(target_names)}"
    )
    print(f"  Missing files:     {len(missing)}")
    print(f"  Drifted files:     {len(drifted)}")
    print(f"  Parse errors:      {len(parse_errors)}")
    print(f"  Missing textures:  {len(missing_textures)}")
    print(f"  Atlas issues:      {len(atlas_issues)}")
    print(f"  Weapon PNG issues: {len(png_issues)}")
    print(f"  Catalog issues:    {len(catalog_issues)}")
    print(f"  Scripts in assets: {len(stray_scripts)}")

    def _dump(title: str, rows: list[str], limit: int = 25) -> None:
        if not rows:
            return
        print(f"\n{title}:")
        for row in rows[:limit]:
            print(f"  - {row}")
        if len(rows) > limit:
            print(f"  ... and {len(rows) - limit} more")

    _dump("Missing files", missing)
    _dump("Drifted files", drifted)
    _dump("Parse errors", parse_errors)
    _dump("Missing textures (not a PNG and not in atlas paletted_permutations)", missing_textures)
    _dump("Atlas parity issues", atlas_issues)
    _dump("Weapon part PNG issues", png_issues)
    _dump("Catalog issues", catalog_issues)
    _dump("Stray scripts inside assets/", stray_scripts)

    has_error = any(
        [
            missing,
            drifted,
            parse_errors,
            missing_textures,
            atlas_issues,
            png_issues,
            catalog_issues,
            stray_scripts,
        ]
    )
    print("\nOK" if not has_error else "\nFAIL")
    return 1 if has_error else 0


def run_generate(target_names: list[str], dry_run: bool, assume_yes: bool) -> int:
    expected = _collect_expected(target_names)
    to_create: list[str] = []
    to_update: list[str] = []

    for rel, exp_obj in sorted(expected.items()):
        path = ROOT / rel
        if not path.is_file():
            to_create.append(rel)
            continue
        try:
            actual = json.loads(path.read_text(encoding="utf-8-sig"))
        except (ValueError, UnicodeDecodeError):
            to_update.append(rel)
            continue
        if actual != exp_obj:
            to_update.append(rel)

    print(
        f"Targets: {', '.join(target_names)} "
        f"({len(expected)} total, {len(to_create)} new, {len(to_update)} changed)"
    )
    if not to_create and not to_update:
        print("Everything is already up to date.")
        return 0

    for rel in to_create[:20]:
        print(f"  + {rel}")
    if len(to_create) > 20:
        print(f"  ... +{len(to_create) - 20} more new")
    for rel in to_update[:20]:
        print(f"  ~ {rel}")
    if len(to_update) > 20:
        print(f"  ... ~{len(to_update) - 20} more changed")

    if dry_run:
        return 0

    if not assume_yes:
        ans = input("\nWrite these files? (y/n): ").strip().lower()
        if ans != "y":
            print("Cancelled.")
            return 0

    for rel in to_create + to_update:
        path = ROOT / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps(expected[rel], indent=2),
            encoding="utf-8",
            newline="\n",
        )

    print(f"Wrote {len(to_create) + len(to_update)} files.")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Unified OdysseyResourcePack item/model generator & verifier."
    )
    parser.add_argument(
        "targets",
        nargs="*",
        choices=[*B.TARGETS.keys()],
        metavar="TARGET",
        help=f"Optional target(s): {', '.join(B.TARGETS.keys())}. Defaults to all.",
    )
    parser.add_argument("--list", action="store_true", help="List targets and file counts.")
    parser.add_argument("--check", action="store_true", help="Verify files, textures, and clean assets/.")
    parser.add_argument("--dry-run", action="store_true", help="Show pending changes without writing.")
    parser.add_argument("-y", "--yes", action="store_true", help="Write without confirmation prompt.")
    parser.add_argument(
        "--atlas-weapons",
        action="store_true",
        help="Print weapon/tool base texture IDs for atlases/items.json.",
    )
    parser.add_argument(
        "--sync-atlas",
        action="store_true",
        help="Sync weapon/tool paletted_permutations in assets/minecraft/atlases/items.json.",
    )
    args = parser.parse_args(argv)

    if args.list:
        total = 0
        for name, fn in B.TARGETS.items():
            count = len(fn())
            total += count
            print(f"  {name:<10} {count:>5} files")
        print(f"  {'TOTAL':<10} {total:>5} files")
        return 0

    if args.atlas_weapons:
        for tex in B.weapon_atlas_textures():
            print(f'"{tex}",')
        return 0

    if args.sync_atlas:
        return run_sync_atlas(assume_yes=args.yes)

    target_names = args.targets or list(B.TARGETS.keys())
    if args.check:
        return run_check(target_names)
    return run_generate(target_names, dry_run=args.dry_run, assume_yes=args.yes)


if __name__ == "__main__":
    raise SystemExit(main())
