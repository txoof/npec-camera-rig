"""Spike for #586: crop every cell of every tray in one capture, and write the CSV beside them.

The rig side of the export. Reuses `timelapse.cell_upright`, which already builds the homography
from full-size photo pixels to one cell upright, so the crop is never turned or mirrored.

    python crop_cells.py <photo.jpg> <capture path in rig.db> <out dir>

Not the shipped code: a spike to put a sample grid in front of Aaron before the page is designed
(#586).
"""
import csv
import os
import sys
from datetime import datetime
from pathlib import Path

import cv2
import numpy as np

import readings_source
from npec_rig import timelapse

# The name of each crop: <dateindex>_<tag_number>_<Cell_xy>.jpg, the dateindex being the capture's
# UTC timestamp so the name sorts and is unambiguous (#586, open question 1).
NAME = "{dateindex}_T{tag}_{cell}.jpg"
JPEG_QUALITY = 92
# The cell opening in mm (reference/trays.md) and its size in cell_upright's frame.
OPENING_MM = 59.5
# How wide a window around the cell's centre each crop covers, in mm, per tray type. The centre is
# always the cell's own centre, never the plant mask's centroid (#586).
#
# Aaron chose 89 mm for a 4 x 5 tray from the pictures (2026-11-29). Its cell opening is 59.5 mm,
# so that is one and a half openings: the cell fills two thirds of the frame and a quarter of an
# opening of its neighbours shows on each side. The 2 x 2 default is the same multiple of its own
# 108.93 mm opening, so a crop of either tray type looks the same. Set per run; these are only the
# defaults.
WINDOW_RATIO = 1.5
DEFAULT_WINDOW_MM = {"4x5": 89.0, "2x2": 163.0}

COLUMNS = [
    "file", "dateindex", "taken_at_utc", "tray_tag", "cell", "holds",
    "area_mm2_fixed", "plant_px_fixed", "area_mm2_grown", "plant_px_grown",
    "over_other_cells_fixed", "over_other_cells_grown",
    "centre_x_px", "centre_y_px", "segmenter", "cell_rule", "crop_window_mm", "calibration",
    "capture_path",
]


def dateindex(taken_at: str) -> str:
    """The capture's UTC timestamp as a sortable name part: 20261126T124608Z."""
    return datetime.fromisoformat(taken_at).strftime("%Y%m%dT%H%M%SZ")


def window_for(tray_id: int) -> float:
    """The default crop window in mm for the tray type `tray_id` belongs to, None when that type
    has no cells (1 x 1, black, other)."""
    from npec_rig.randomization import tray_type
    return DEFAULT_WINDOW_MM.get(tray_type(tray_id).name)


def tighten(homography, window_mm: float, panel: int):
    """`homography` followed by the window of `window_mm` around the cell's centre, scaled to
    `panel` px. A plain similarity, so the crop is not turned."""
    import numpy as np
    across = window_mm / OPENING_MM * timelapse.CELL_PX
    scale = panel / across
    centre = timelapse.CELL_MARGIN + timelapse.CELL_PX / 2.0
    move = np.array([[scale, 0.0, panel / 2 - scale * centre],
                     [0.0, scale, panel / 2 - scale * centre],
                     [0.0, 0.0, 1.0]])
    return move @ homography


def main(photo: Path, capture_path: str, out_dir: Path, window_mm: float | None = None) -> None:
    readings = readings_source.load(capture_path)
    taken = readings_source.taken_at(readings, capture_path)
    index = dateindex(taken)

    full = cv2.imread(str(photo), cv2.IMREAD_COLOR)
    if full is None:
        raise SystemExit(f"could not decode {photo}")
    print(f"decoded {photo.name}: {full.shape[1]} x {full.shape[0]} px")

    cells_dir = out_dir / "cells"
    cells_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    for tray in readings["trays"]:
        if tray["tray_id"] is None or not tray["cells"] or not tray["outline_px"]:
            continue
        if timelapse.upright(tray) is None:
            print(f"  T{tray['tray_id']}: no upright turn, skipped")
            continue
        window = window_mm or window_for(tray["tray_id"])
        if window is None:
            print(f"  T{tray['tray_id']}: tray type has no cell crop window, skipped")
            continue
        for cell in tray["cells"]:
            homography, size = timelapse.cell_upright(tray, cell["cell"])
            crop = cv2.warpPerspective(full, tighten(homography, window, size[0]), size,
                                       flags=cv2.INTER_AREA)
            name = NAME.format(dateindex=index, tag=tray["tray_id"], cell=cell["cell"])
            cv2.imwrite(str(cells_dir / name), crop, [cv2.IMWRITE_JPEG_QUALITY, JPEG_QUALITY])
            rows.append({
                "file": f"cells/{name}",
                "dateindex": index,
                "taken_at_utc": taken,
                "tray_tag": tray["tray_id"],
                "cell": cell["cell"],
                "holds": cell["holds"],
                "area_mm2_fixed": cell["area_mm2"],
                "plant_px_fixed": cell["plant_px"],
                "area_mm2_grown": cell["grown_area_mm2"],
                "plant_px_grown": cell["grown_plant_px"],
                "over_other_cells_fixed": cell["over_other_cells"],
                "over_other_cells_grown": cell["grown_over_other_cells"],
                "centre_x_px": round(cell["centre_px"][0], 1),
                "centre_y_px": round(cell["centre_px"][1], 1),
                "segmenter": cell["segmenter"],
                "cell_rule": cell["cell_rule"],
                "crop_window_mm": window,
                "calibration": tray["calibration"],
                "capture_path": capture_path,
            })
        print(f"  T{tray['tray_id']}: {len(tray['cells'])} cells, {window:.0f} mm window")

    with (out_dir / "cells.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    print(f"{len(rows)} crops and cells.csv in {out_dir}")


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]),
         float(sys.argv[4]) if len(sys.argv) > 4 else None)
