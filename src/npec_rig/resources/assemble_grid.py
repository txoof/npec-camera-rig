# /// script
# requires-python = ">=3.9"
# dependencies = ["pillow"]
# ///
"""Assemble chosen tray cells into a labelled grid.

This is the script that ships inside the export zip (#586). It needs only Python 3.9+ and Pillow,
imports nothing from the rig, and works wherever the unzipped export folder is. With uv installed
(https://docs.astral.sh/uv/), the block above is a PEP 723 inline dependency declaration: `uv run`
builds a throwaway environment with Pillow in it and needs nothing installed by hand.

    uv run assemble_grid.py picks.csv out.png

Without uv, install Pillow yourself first (`pip install pillow`), then:

    python assemble_grid.py picks.csv out.png

`picks.csv` names the cells you want and the label for each:

    tray,cell,label
    T56,C3,parent line A
    T53,C3,parent line B
    T34,C3,parent line C
    T50,C3,parent line D

Four rows make a 2 x 2 grid. Pass --cols to choose the shape yourself, and --title for a heading.
"""
import argparse
import csv
import math
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

GAP = 16           # px between panels
MARGIN = 24        # px around the whole grid
LABEL_PX = 34      # height of the caption strip under each panel
TITLE_PX = 44      # height of the heading, when there is one
BACKGROUND = (255, 255, 255)
INK = (20, 20, 20)
MISSING = (235, 235, 235)


def font(size: int):
    """A readable font, whatever the machine has."""
    for name in ("DejaVuSans.ttf", "Arial.ttf", "Helvetica.ttc"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def tag_of(text: str) -> str:
    """The tray tag written in any of the ways a researcher might: T56, t56, 56, tray 56."""
    found = re.search(r"\d+", text)
    if not found:
        raise SystemExit(f"no tray number in {text!r}")
    return found.group()


def find_crop(folder: Path, tray: str, cell: str) -> Path | None:
    """The crop for one tray and cell, whatever the dateindex in front of it."""
    matches = sorted(folder.glob(f"*_T{tag_of(tray)}_{cell.strip().upper()}.jpg"))
    return matches[0] if matches else None


def read_picks(path: Path) -> list[dict]:
    with path.open(newline="") as handle:
        rows = [row for row in csv.DictReader(handle) if any((v or "").strip() for v in row.values())]
    if not rows:
        raise SystemExit(f"{path} has no rows")
    for needed in ("tray", "cell"):
        if needed not in rows[0]:
            raise SystemExit(f"{path} needs a {needed!r} column; it has {list(rows[0])}")
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("picks", type=Path, help="CSV with tray, cell and label columns")
    parser.add_argument("out", type=Path, help="the grid image to write")
    parser.add_argument("--cells", type=Path, default=None, help="the cells folder (default: cells/ beside picks.csv)")
    parser.add_argument("--cols", type=int, default=None, help="columns in the grid (default: as square as possible)")
    parser.add_argument("--title", default=None, help="a heading above the grid")
    args = parser.parse_args()

    if args.cols is not None and args.cols < 1:
        raise SystemExit(f"--cols must be a positive number, not {args.cols}")
    folder = args.cells or args.picks.parent / "cells"
    if not folder.is_dir():
        raise SystemExit(f"no cells folder at {folder}")
    picks = read_picks(args.picks)
    # Not `args.cols or ...`: an explicit --cols 0 is caught above, but `or` would otherwise
    # treat it the same as not passing --cols at all, since 0 is falsy (found in review 2026-11-30).
    cols = args.cols if args.cols is not None else math.ceil(math.sqrt(len(picks)))
    rows = math.ceil(len(picks) / cols)

    panels = []
    for pick in picks:
        found = find_crop(folder, pick["tray"], pick["cell"])
        label = (pick.get("label") or "").strip() or f'T{tag_of(pick["tray"])} {pick["cell"].strip().upper()}'
        if found is None:
            print(f"missing: T{tag_of(pick['tray'])} {pick['cell']}", file=sys.stderr)
        panels.append((found, label))

    size = max((Image.open(p).size[0] for p, _ in panels if p), default=600)
    top = MARGIN + (TITLE_PX if args.title else 0)
    width = MARGIN * 2 + cols * size + (cols - 1) * GAP
    height = top + rows * (size + LABEL_PX) + (rows - 1) * GAP + MARGIN
    sheet = Image.new("RGB", (width, height), BACKGROUND)
    draw = ImageDraw.Draw(sheet)
    caption, heading = font(22), font(30)

    if args.title:
        draw.text((MARGIN, MARGIN // 2), args.title, fill=INK, font=heading)

    for n, (found, label) in enumerate(panels):
        x = MARGIN + (n % cols) * (size + GAP)
        y = top + (n // cols) * (size + LABEL_PX + GAP)
        if found is None:
            draw.rectangle([x, y, x + size, y + size], fill=MISSING)
            draw.text((x + 12, y + size // 2), "not in this export", fill=INK, font=caption)
        else:
            panel = Image.open(found).convert("RGB")
            if panel.size != (size, size):
                panel = panel.resize((size, size), Image.LANCZOS)
            sheet.paste(panel, (x, y))
        draw.text((x + 2, y + size + 6), label, fill=INK, font=caption)

    sheet.save(args.out)
    print(f"{args.out}: {len(panels)} panels, {cols} x {rows}, {width} x {height} px")


if __name__ == "__main__":
    main()
