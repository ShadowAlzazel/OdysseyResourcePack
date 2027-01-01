#!/usr/bin/env python3
"""Build odyssey-resource-pack-v<version>.zip and print its SHA-1.

Replaces the old zip-pack.bat + get-pack-hash.bat scripts. Packs assets/,
pack.mcmeta, pack.png, and README.md deterministically (sorted paths + fixed
timestamp so the same inputs always give the same SHA-1 for OdysseyAssets.kt).

Compacts JSON inside the ZIP while leaving the source files formatted.
Refuses to build if any Python/batch scripts are left inside assets/.

USAGE
    python tools/build_pack.py 26.4
    python tools/build_pack.py 26.4 --check   # validate JSON & clean assets/ only
"""

from __future__ import annotations

import hashlib
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOP_LEVEL_FILES = ["pack.mcmeta", "pack.png", "README.md"]
FORBIDDEN_SUFFIXES = {".py", ".pyc", ".bat"}
FORBIDDEN_FILENAMES = {"_block_atlas.txt"}
FORBIDDEN_DIRS = {"__pycache__"}
JSON_SUFFIXES = {".json", ".mcmeta"}
TEXT_SUFFIXES = {".md", ".txt", ".properties", ".fsh", ".vsh"}
FIXED_TIME = (2020, 1, 1, 0, 0, 0)


def find_forbidden_files() -> list[Path]:
    bad: list[Path] = []
    for path in sorted((ROOT / "assets").rglob("*")):
        if not path.is_file():
            continue
        if (
            path.suffix.lower() in FORBIDDEN_SUFFIXES
            or path.name in FORBIDDEN_FILENAMES
            or FORBIDDEN_DIRS & set(path.parts)
        ):
            bad.append(path)
    return bad


def pack_files() -> list[Path]:
    files = [ROOT / name for name in TOP_LEVEL_FILES]
    for path in sorted((ROOT / "assets").rglob("*")):
        if not path.is_file():
            continue
        if (
            path.suffix.lower() in FORBIDDEN_SUFFIXES
            or path.name in FORBIDDEN_FILENAMES
            or FORBIDDEN_DIRS & set(path.parts)
        ):
            continue
        files.append(path)
    return files


def check_json(files: list[Path]) -> list[str]:
    errors: list[str] = []
    for path in files:
        if path.suffix.lower() in JSON_SUFFIXES:
            try:
                json.loads(path.read_text(encoding="utf-8-sig"))
            except (ValueError, UnicodeDecodeError) as exc:
                errors.append(f"{path.relative_to(ROOT)}: {exc}")
    return errors


def _read_pack_bytes(path: Path) -> bytes:
    suffix = path.suffix.lower()
    if suffix in JSON_SUFFIXES:
        value = json.loads(path.read_text(encoding="utf-8-sig"))
        return json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode("utf-8")

    data = path.read_bytes()
    if suffix in TEXT_SUFFIXES:
        return data.replace(b"\r\n", b"\n")
    return data


def build_zip(files: list[Path], out: Path) -> None:
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for path in files:
            info = zipfile.ZipInfo(path.relative_to(ROOT).as_posix(), FIXED_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zf.writestr(info, _read_pack_bytes(path))


def sha1(path: Path) -> str:
    h = hashlib.sha1()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2

    version = sys.argv[1]
    forbidden = find_forbidden_files()
    if forbidden:
        print(f"ERROR: Found {len(forbidden)} stray script(s) inside assets/:")
        for p in forbidden:
            print(f"  - {p.relative_to(ROOT).as_posix()}")
        return 1

    files = pack_files()
    errors = check_json(files)
    checked = sum(1 for p in files if p.suffix.lower() in JSON_SUFFIXES)
    print(f"Checked {checked} JSON/.mcmeta files: {len(errors)} errors")
    for err in errors:
        print(f"  {err}")
    if errors:
        return 1
    if "--check" in sys.argv:
        return 0

    out = ROOT / f"odyssey-resource-pack-v{version}.zip"
    build_zip(files, out)
    print(f"Built {out.name} ({len(files)} files, {out.stat().st_size / 1e6:.1f} MB)")
    print(f"SHA-1: {sha1(out)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
