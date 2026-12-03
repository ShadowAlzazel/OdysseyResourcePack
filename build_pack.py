#!/usr/bin/env python3
"""
build_pack.py

Cross-platform replacement for zip-pack.bat + get-pack-hash.bat.

Builds odyssey-resource-pack-v<version>.zip from assets/, pack.mcmeta,
pack.png and README.md (skipping .py/.pyc/__pycache__, like zip-pack.bat),
checks that every .json and .mcmeta file parses, and prints the SHA-1 the
plugin needs in OdysseyAssets.kt.

The zip is reproducible: files are added in sorted order with a fixed
timestamp, so the same sources always give the same SHA-1.

USAGE
    python build_pack.py 26.3
    python build_pack.py 26.3 --check   # validate JSON only, no zip
"""

import hashlib
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOP_LEVEL_FILES = ["pack.mcmeta", "pack.png", "README.md"]
SKIP_SUFFIXES = {".py", ".pyc"}
SKIP_DIRS = {"__pycache__"}
FIXED_TIME = (2020, 1, 1, 0, 0, 0)


def pack_files():
    files = [ROOT / name for name in TOP_LEVEL_FILES]
    for path in sorted((ROOT / "assets").rglob("*")):
        if not path.is_file():
            continue
        if path.suffix in SKIP_SUFFIXES or SKIP_DIRS & set(path.parts):
            continue
        files.append(path)
    return files


def check_json(files):
    errors = []
    for path in files:
        if path.suffix in (".json", ".mcmeta"):
            try:
                json.loads(path.read_text(encoding="utf-8-sig"))
            except (ValueError, UnicodeDecodeError) as e:
                errors.append(f"{path.relative_to(ROOT)}: {e}")
    return errors


def build_zip(files, out: Path):
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for path in files:
            info = zipfile.ZipInfo(path.relative_to(ROOT).as_posix(), FIXED_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zf.writestr(info, path.read_bytes())


def sha1(path: Path) -> str:
    h = hashlib.sha1()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    version = sys.argv[1]
    files = pack_files()

    errors = check_json(files)
    checked = sum(1 for p in files if p.suffix in (".json", ".mcmeta"))
    print(f"Checked {checked} JSON/.mcmeta files: {len(errors)} errors")
    for e in errors:
        print(f"  {e}")
    if errors:
        sys.exit(1)
    if "--check" in sys.argv:
        return

    out = ROOT / f"odyssey-resource-pack-v{version}.zip"
    build_zip(files, out)
    print(f"Built {out.name} ({len(files)} files, {out.stat().st_size / 1e6:.1f} MB)")
    print(f"SHA-1: {sha1(out)}")


if __name__ == "__main__":
    main()
