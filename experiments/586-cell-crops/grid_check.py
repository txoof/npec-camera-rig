"""Spike for #586: how well does the tag-derived cell grid land on the plants?

The cell centres the crop uses are not measured from the image. `tray_placement.place_cells` lays
a 4 x 5 grid out from the tag in cell A1 at a pitch of 69.7 mm, which `reference/trays.md` records
as derived, not measured. The tag's own centre is found well; the question is whether the grid
extrapolated from it drifts across the tray.

This measures the residual: for every cell holding a plant big enough to trust, the offset between
the geometric cell centre and the plant mask's centroid, in mm, in the tray's upright frame. A
grid that is right gives small offsets with no pattern. A pitch that is wrong gives offsets that
grow with the column or row index.

    python grid_check.py <photo.jpg> <readings.json | capture path> <out.png>
"""
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import readings_source
from npec_rig import timelapse

# Only cells with at least this much plant: a tiny mask's centroid says nothing about the grid.
MIN_AREA_MM2 = 200.0
# The pitch and opening a result is quoted against come from the tray's own type, never from the
# 4 x 5 figures: a 2 x 2 tray has a 138 x 164.5 mm pitch and a 108.93 mm opening (#586).
PX_PER_MM = timelapse.TRAY_PX_PER_MM
# Drawn in the picture. Named in words wherever this is described (Aaron).
WHITE, BLACK, RED, YELLOW = (255, 255, 255), (0, 0, 0), (220, 30, 30), (240, 200, 0)


def font(size: int):
    for name in ("DejaVuSans.ttf", "Arial.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def to_frame(homography, point) -> np.ndarray:
    return cv2.perspectiveTransform(np.array([[point]], dtype=np.float32), homography).reshape(2).astype(np.float64)


def main() -> None:
    photo, source, out = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
    # Only these tray tags, when given: a tray holding a calibration sheet or a paper square is
    # not a plant and its centroid says nothing about the grid.
    only = {int(t) for t in sys.argv[4].split(",")} if len(sys.argv) > 4 else None
    readings = readings_source.load(source)
    full = cv2.imread(str(photo), cv2.IMREAD_COLOR)
    if full is None:
        raise SystemExit(f"could not decode {photo}")

    panels, rows = [], []
    for tray in readings["trays"]:
        if tray["tray_id"] is None or not tray["cells"] or not tray["outline_px"]:
            continue
        if only is not None and tray["tray_id"] not in only:
            continue
        made = timelapse.upright(tray)
        if made is None:
            continue
        from npec_rig.randomization import tray_type
        from npec_rig.tray_placement import CELL_GRIDS
        kind = tray_type(tray["tray_id"]).name
        grid = CELL_GRIDS.get(kind)
        homography, size = made
        view = cv2.warpPerspective(full, homography, size, flags=cv2.INTER_AREA)
        image = Image.fromarray(cv2.cvtColor(view, cv2.COLOR_BGR2RGB))
        draw = ImageDraw.Draw(image)

        for cell in tray["cells"]:
            centre = to_frame(homography, cell["centre_px"])
            x, y = centre
            draw.line([(x - 9, y), (x + 9, y)], fill=BLACK, width=5)
            draw.line([(x, y - 9), (x, y + 9)], fill=BLACK, width=5)
            draw.line([(x - 8, y), (x + 8, y)], fill=WHITE, width=2)
            draw.line([(x, y - 8), (x, y + 8)], fill=WHITE, width=2)

            plant = cell["plant_centre_px"]
            area = cell["area_mm2"] or 0.0
            if plant is None or cell["holds"] != "plant" or area < MIN_AREA_MM2:
                continue
            spot = to_frame(homography, plant)
            draw.line([tuple(centre), tuple(spot)], fill=YELLOW, width=3)
            draw.ellipse([spot[0] - 7, spot[1] - 7, spot[0] + 7, spot[1] + 7], fill=RED, outline=BLACK, width=2)
            offset = (spot - centre) / PX_PER_MM
            rows.append({
                "type": kind, "pitch_mm": grid.pitch_mm if grid else None,
                "opening_mm": grid.opening_mm if grid else None,
                "tray": tray["tray_id"], "cell": cell["cell"],
                "col": ord(cell["cell"][0]) - ord("A"), "row": int(cell["cell"][1:]) - 1,
                "dx_mm": offset[0], "dy_mm": offset[1],
                "distance_mm": float(np.hypot(*offset)), "area_mm2": area,
            })
        panels.append((tray["tray_id"], image))

    if not rows:
        raise SystemExit("no cell had a plant big enough to measure")

    width = sum(p.width for _, p in panels) + 10 * (len(panels) + 1)
    height = max(p.height for _, p in panels) + 46 + 38
    sheet = Image.new("RGB", (width, height), WHITE)
    draw = ImageDraw.Draw(sheet)
    at = 10
    for tag, panel in panels:
        sheet.paste(panel, (at, 46))
        draw.text((at, 14), f"tray tag {tag}", fill=BLACK, font=font(22))
        at += panel.width + 10
    draw.text((10, height - 28),
              "white cross: cell centre from the tag and the grid.  red dot: centroid of the plant mask.  "
              "yellow line: the offset between them.", fill=BLACK, font=font(18))
    sheet.save(out)

    dx = np.array([r["dx_mm"] for r in rows])
    dy = np.array([r["dy_mm"] for r in rows])
    far = np.array([r["distance_mm"] for r in rows])
    col = np.array([r["col"] for r in rows], dtype=float)
    row = np.array([r["row"] for r in rows], dtype=float)
    print(f"{out}: {len(panels)} trays, {len(rows)} cells with at least {MIN_AREA_MM2:.0f} mm2 of plant")
    print(f"  offset from the geometric cell centre: median {np.median(far):.1f} mm, "
          f"mean {far.mean():.1f} mm, worst {far.max():.1f} mm")
    print(f"  mean dx {dx.mean():+.2f} mm, mean dy {dy.mean():+.2f} mm "
          f"(a fixed shift of the whole grid shows up here)")
    kinds = {r["type"] for r in rows}
    one = rows[0] if len(kinds) == 1 else None
    print(f"  tray types measured: {', '.join(sorted(kinds))}")
    for n, (name, index, delta) in enumerate((("column", col, dx), ("row", row, dy))):
        slope, _ = np.polyfit(index, delta, 1)
        against = ""
        if one and one["pitch_mm"]:
            pitch = one["pitch_mm"][n]
            against = f" ({slope / pitch * 100:+.2f}% of the {pitch:g} mm pitch)"
        print(f"  offset grows {slope:+.2f} mm per {name} step{against}")
    if one and one["opening_mm"]:
        print(f"  cell opening is {one['opening_mm']:g} mm, so half an opening is "
              f"{one['opening_mm'] / 2:.1f} mm")


if __name__ == "__main__":
    main()
