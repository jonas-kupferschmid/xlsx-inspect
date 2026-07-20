#!/usr/bin/env python3
"""Pack every unpacked workbook folder in input/ into a .xlsx in output/."""

from __future__ import annotations

import os
import zipfile
from pathlib import Path

COMPRESSION = zipfile.ZIP_DEFLATED
SKIP_NAMES = {".DS_Store", "Thumbs.db"}
SKIP_DIRS = {".git", ".venv", "venv", "__pycache__"}

ROOT = Path(__file__).resolve().parent
INPUT_DIR = ROOT / "input"
OUTPUT_DIR = ROOT / "output"


def iter_package_files(src_dir: Path):
    """Yield (arcname, path). Keeps OPC names like ``_rels/.rels``."""
    for root, dirs, files in os.walk(src_dir):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in files:
            if name in SKIP_NAMES:
                continue
            path = Path(root) / name
            arcname = path.relative_to(src_dir).as_posix()
            yield arcname, path


def is_workbook_folder(path: Path) -> bool:
    return path.is_dir() and (path / "[Content_Types].xml").is_file()


def pack_one(src_dir: Path, xlsx_path: Path) -> None:
    xlsx_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = xlsx_path.with_suffix(xlsx_path.suffix + ".tmp")
    count = 0
    try:
        with zipfile.ZipFile(tmp, "w", compression=COMPRESSION) as zf:
            for arcname, path in sorted(iter_package_files(src_dir)):
                zf.write(path, arcname)
                count += 1
        tmp.replace(xlsx_path)
    except Exception:
        if tmp.exists():
            tmp.unlink()
        raise

    print(f"packed {src_dir.name}/ → output/{xlsx_path.name} ({count} members)")


def main() -> None:
    INPUT_DIR.mkdir(exist_ok=True)
    OUTPUT_DIR.mkdir(exist_ok=True)

    folders = sorted(p for p in INPUT_DIR.iterdir() if is_workbook_folder(p))
    skipped = sorted(
        p.name
        for p in INPUT_DIR.iterdir()
        if p.is_dir() and not is_workbook_folder(p)
    )
    if skipped:
        print(f"skipping non-workbook dirs: {', '.join(skipped)}")

    if not folders:
        print(f"no unpacked workbook folders in {INPUT_DIR}")
        print("drop folders that contain [Content_Types].xml into input/ and run again")
        return

    ok = 0
    for src_dir in folders:
        xlsx_path = OUTPUT_DIR / f"{src_dir.name}.xlsx"
        try:
            pack_one(src_dir, xlsx_path)
            ok += 1
        except Exception as exc:
            print(f"FAILED {src_dir.name}/: {exc}")

    print(f"done: {ok}/{len(folders)} packed → {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
