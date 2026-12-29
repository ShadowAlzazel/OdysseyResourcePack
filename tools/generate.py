#!/usr/bin/env python3
"""Unified generator and verifier for OdysseyResourcePack assets.

Replaces the scattered `_gen_*.py` scripts that used to live inside `assets/`.
All item lists, materials, trims, and weapon parts live in `tools/catalog.py`.

USAGE
    python tools/generate.py --list                # list targets & file counts
    python tools/generate.py --check [target...]   # verify disk parity, textures, & clean assets/
    python tools/generate.py --dry-run [target...] # preview what would change
    python tools/generate.py [target...]           # generate (prompts before writing)
    python tools/generate.py [target...] --yes     # generate without prompt
    python tools/generate.py --atlas-weapons       # print weapon/tool atlas texture list
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
ROOT = TOOLS_DIR.parent
sys.path.insert(0, str(TOOLS_DIR))

import builders as B  # noqa: E402
import catalog as C  # noqa: E402

FORBIDDEN_ASSET_SUFFIXES = {".py", ".pyc", ".bat"}
FORBIDDEN_ASSET_FILENAMES = {"_block_atlas.txt"}
FORBIDDEN_ASSET_DIRS = {"__pycache__"}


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

    print(
        f"Checked {len(expected)} generated files across "
        f"{len(target_names)} target(s): {', '.join(target_names)}"
    )
    print(f"  Missing files:     {len(missing)}")
    print(f"  Drifted files:     {len(drifted)}")
    print(f"  Parse errors:      {len(parse_errors)}")
    print(f"  Missing textures:  {len(missing_textures)}")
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
    _dump("Catalog issues", catalog_issues)
    _dump("Stray scripts inside assets/", stray_scripts)

    has_error = any(
        [missing, drifted, parse_errors, missing_textures, catalog_issues, stray_scripts]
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

    target_names = args.targets or list(B.TARGETS.keys())
    if args.check:
        return run_check(target_names)
    return run_generate(target_names, dry_run=args.dry_run, assume_yes=args.yes)


if __name__ == "__main__":
    raise SystemExit(main())
