"""Spike for #586: the same cells cropped several ways, side by side, to choose how tight.

Each variant is built on top of `timelapse.cell_upright`, which maps the cell opening to a
300 px square with half a cell around it. In that frame 1 px is 59.5 / 300 mm, so a variant is
just a window of W mm around a chosen centre, resized to one panel size. The centre is either the
cell's own centre or the centroid of the plant mask (`plant_centre_px`, already stored per cell).

    python crop_variants.py <photo.jpg> <capture path> <out.png> T7:A2 T3:C4 ...
"""
import os
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import readings_source
from npec_rig import timelapse

# The cell opening in cell_upright's frame. The millimetres it stands for depend on the tray type,
# so it is read per tray from CELL_GRIDS, never assumed to be the 4 x 5 figure (#586).
OPENING_PX = float(timelapse.CELL_PX)
PANEL = 360          # px per panel in the sheet
HEAD, SIDE, GAP = 54, 150, 6
INK, BACKGROUND, WARN = (20, 20, 20), (255, 255, 255), (170, 30, 30)

# (column heading, window across in mm, centre on the plant mask's centroid).
VARIANTS = [
    ("before\ncell centre, 119 mm", 119.0, False),
    ("cell centre\n89 mm", 89.0, False),
    ("cell centre\n59.5 mm (opening)", 59.5, False),
    ("mask centroid\n59.5 mm (opening)", 59.5, True),
    ("mask centroid\n30 mm", 30.0, True),
]


def font(size: int):
    for name in ("DejaVuSans.ttf", "Arial.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def window(homography, centre_px, window_mm: float, panel: int, opening_mm: float) -> np.ndarray:
    """`homography` followed by the window of `window_mm` around `centre_px` (a point in the
    cell_upright frame), scaled to `panel` px. A plain similarity, so nothing is turned."""
    across = window_mm / opening_mm * OPENING_PX
    scale = panel / across
    move = np.array([
        [scale, 0.0, panel / 2 - scale * centre_px[0]],
        [0.0, scale, panel / 2 - scale * centre_px[1]],
        [0.0, 0.0, 1.0],
    ])
    return move @ homography


def main() -> None:
    photo, capture_path, out = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
    picks = [p.split(":") for p in sys.argv[4:]]
    readings = readings_source.load(capture_path)
    full = cv2.imread(str(photo), cv2.IMREAD_COLOR)

    width = SIDE + len(VARIANTS) * (PANEL + GAP) + GAP
    height = HEAD + len(picks) * (PANEL + GAP) + GAP
    sheet = Image.new("RGB", (width, height), BACKGROUND)
    draw = ImageDraw.Draw(sheet)
    head, side = font(19), font(17)

    for column, (title, _, _) in enumerate(VARIANTS):
        draw.multiline_text((SIDE + column * (PANEL + GAP) + 4, 6), title, fill=INK, font=head, spacing=3)

    for row, (tray_name, cell_name) in enumerate(picks):
        tag = int(tray_name.lstrip("Tt"))
        tray = next(t for t in readings["trays"] if t["tray_id"] == tag)
        from npec_rig.randomization import tray_type
        from npec_rig.tray_placement import CELL_GRIDS
        opening_mm = CELL_GRIDS[tray_type(tag).name].opening_mm
        cell = next(c for c in tray["cells"] if c["cell"] == cell_name)
        homography, _ = timelapse.cell_upright(tray, cell_name)
        centre = np.array([timelapse.CELL_MARGIN + OPENING_PX / 2.0] * 2)
        plant = cell["plant_centre_px"]
        if plant is not None:
            plant = cv2.perspectiveTransform(
                np.array([[plant]], dtype=np.float32), homography).reshape(2).astype(np.float64)

        y = HEAD + row * (PANEL + GAP)
        area = cell["area_mm2"] or 0.0
        draw.multiline_text((4, y + 6), f'T{tag} {cell_name}\n{area:.1f} mm2', fill=INK, font=side, spacing=3)
        if plant is None:
            draw.multiline_text((4, y + 56), "no mask:\nfalls back to\nthe cell centre", fill=WARN, font=side, spacing=3)

        for column, (_, window_mm, on_plant) in enumerate(VARIANTS):
            at = plant if (on_plant and plant is not None) else centre
            crop = cv2.warpPerspective(full, window(homography, at, window_mm, PANEL, opening_mm),
                                       (PANEL, PANEL), flags=cv2.INTER_AREA)
            panel = Image.fromarray(cv2.cvtColor(crop, cv2.COLOR_BGR2RGB))
            sheet.paste(panel, (SIDE + column * (PANEL + GAP), y))

    sheet.save(out)
    print(f"{out}: {len(picks)} cells x {len(VARIANTS)} variants, {width} x {height} px")


if __name__ == "__main__":
    main()
