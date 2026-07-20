#!/usr/bin/env python3
"""Unpack every .xlsx in input/ into a pretty-printed folder in output/."""

from __future__ import annotations

import shutil
import zipfile
from pathlib import Path

from lxml import etree

ROOT = Path(__file__).resolve().parent
INPUT_DIR = ROOT / "input"
OUTPUT_DIR = ROOT / "output"


def is_xml_member(name: str, data: bytes) -> bool:
    lower = name.lower()
    if lower.endswith((".xml", ".rels", ".vml", ".svg")):
        return True
    if name == "[Content_Types].xml":
        return True
    head = data.lstrip()[:100].lower()
    return head.startswith(b"<?xml") or head.startswith(b"<")


def pretty_xml(data: bytes) -> bytes:
    parser = etree.XMLParser(remove_blank_text=True, huge_tree=True)
    root = etree.fromstring(data, parser=parser)
    return etree.tostring(
        root,
        pretty_print=True,
        xml_declaration=True,
        encoding="UTF-8",
        standalone=True,
    )


def unpack_one(xlsx_path: Path, out_dir: Path) -> None:
    if not zipfile.is_zipfile(xlsx_path):
        raise ValueError(f"not a zip/xlsx package: {xlsx_path.name}")

    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True)

    xml_count = 0
    other_count = 0
    with zipfile.ZipFile(xlsx_path, "r") as zf:
        for info in zf.infolist():
            if info.is_dir():
                (out_dir / info.filename).mkdir(parents=True, exist_ok=True)
                continue
            data = zf.read(info.filename)
            dest = out_dir / info.filename
            dest.parent.mkdir(parents=True, exist_ok=True)
            if is_xml_member(info.filename, data):
                try:
                    data = pretty_xml(data)
                    xml_count += 1
                except etree.XMLSyntaxError:
                    other_count += 1
            else:
                other_count += 1
            dest.write_bytes(data)

    print(f"unpacked {xlsx_path.name} → output/{out_dir.name}/")
    print(f"  pretty-printed XML: {xml_count}, other: {other_count}")


def main() -> None:
    INPUT_DIR.mkdir(exist_ok=True)
    OUTPUT_DIR.mkdir(exist_ok=True)

    files = sorted(
        p for p in INPUT_DIR.iterdir() if p.is_file() and p.suffix.lower() == ".xlsx"
    )
    if not files:
        print(f"no .xlsx files in {INPUT_DIR}")
        print("drop workbooks into input/ and run again")
        return

    ok = 0
    for xlsx_path in files:
        out_dir = OUTPUT_DIR / xlsx_path.stem
        try:
            unpack_one(xlsx_path, out_dir)
            ok += 1
        except Exception as exc:
            print(f"FAILED {xlsx_path.name}: {exc}")

    print(f"done: {ok}/{len(files)} unpacked → {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
