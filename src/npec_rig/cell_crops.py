"""Cell crop export (#586): every tray cell of one photo, cropped upright and named
<dateindex>_T<tray tag>_<cell>.jpg, with a CSV of the per-cell areas and the researcher's own
grid-assembly script. One photo, not a range: the export is a single zip built synchronously,
since cropping one capture's cells takes under a second (metrology log, measured 2026-11-29), far
inside the per-photo budget that governs background jobs like the time lapse video.

Crops reuse `timelapse.cell_upright`, so a cell is never turned or mirrored: the homography it
returns maps full-size photo pixels to the cell upright, its opening at `timelapse.CELL_PX` with
`timelapse.CELL_MARGIN` around it.
"""
import csv
import hashlib
import io
import zipfile
from datetime import datetime
from pathlib import Path

import cv2
import numpy as np

from npec_rig import captures, database, timelapse, tray_readings
from npec_rig.exports import WARNINGS_SEP
from npec_rig.randomization import tray_type
from npec_rig.tray_placement import CELL_GRIDS

# The crop window in mm, per tray type: one and a half cell openings, chosen by Aaron from real
# photos (2026-11-29, metrology log). Not derived from the opening in code, so a tray type with an
# unusual opening doesn't silently inherit a formula nobody looked at.
DEFAULT_WINDOW_MM = {"4x5": 89.0, "2x2": 163.0}

_RESOURCES = Path(__file__).parent / "resources"

# cells.csv's columns, one line per cropped cell: the file name joins it to the crop, the rest
# follows cell-readings.csv's own naming (exports.py) so a researcher who has seen that file
# recognises this one. Both area methods, side by side, always: the experiment export has no
# toggle for this either (#586).
CELLS_CSV_COLUMNS = [
    "file", "dateindex", "taken_at", "tray", "cell", "holds",
    "plant_area_grow_from_leaf_cores_mm2", "plant_area_fixed_green_cutoff_mm2",
    "status_grow_from_leaf_cores", "status_fixed_green_cutoff", "crop_window_mm",
    "photo_excluded", "tray_warnings", "capture_path",
]


def dateindex(taken_at: str) -> str:
    """The capture's UTC timestamp as a sortable, unambiguous name part: 20270301T100000Z."""
    return datetime.fromisoformat(taken_at).strftime("%Y%m%dT%H%M%SZ")


def zip_filename(capture_path: str) -> str:
    """The download's file name for the photo at `capture_path`: cell-crops-<dateindex>.zip.
    Raises LookupError for a path with no row in rig.db, the same as `build`."""
    capture = database.captures_by_path([capture_path]).get(capture_path)
    if capture is None:
        raise LookupError(f"{capture_path} has no row in rig.db")
    return f"cell-crops-{dateindex(capture['taken_at'])}.zip"


def _window_homography(homography: np.ndarray, window_mm: float, opening_mm: float, panel: int) -> np.ndarray:
    """`homography` (`timelapse.cell_upright`'s own, which maps full-size photo pixels to the cell
    upright at `timelapse.CELL_PX` px per `opening_mm` mm of that tray's own cell opening) followed
    by a window of `window_mm` around the cell's centre, scaled back to `panel` px. A plain
    similarity, so the crop stays upright.

    `opening_mm` must be the tray's own type's opening (59.5 mm for a 4 x 5 tray, 108.93 mm for a
    2 x 2 one): taking the 4 x 5 figure for a 2 x 2 tray made its first crops come out about 1.8x
    too wide, because a frame pixel is a different number of millimetres on each tray type (#586).
    """
    across = window_mm / opening_mm * timelapse.CELL_PX
    scale = panel / across
    centre = timelapse.CELL_MARGIN + timelapse.CELL_PX / 2.0
    move = np.array([
        [scale, 0.0, panel / 2 - scale * centre],
        [0.0, scale, panel / 2 - scale * centre],
        [0.0, 0.0, 1.0],
    ])
    return move @ homography


def build(capture_path: str, *, window_mm: float | None = None, include_photo: bool = True) -> bytes:
    """A zip of every tray cell in the photo at `capture_path`, each cropped upright and named
    `<dateindex>_T<tray tag>_<cell>.jpg`. `window_mm` is the width around each cell's centre the
    crop covers; None uses `DEFAULT_WINDOW_MM` for that tray's own type, and a type not in it
    (1 x 1, black, other) is skipped: those trays have no cells. `include_photo` adds the original
    JPEG under `stills/`, as in the experiment export (Aaron ticked it on in the mockup by
    default, #586). Raises ValueError for a window_mm that is not a positive number, LookupError
    for a path with no row in rig.db, RuntimeError for one with no tray readings or a photo that
    cannot be read."""
    if window_mm is not None and window_mm <= 0:
        raise ValueError(f"window_mm must be a positive number of millimetres, not {window_mm!r}")
    capture = database.captures_by_path([capture_path]).get(capture_path)
    if capture is None:
        raise LookupError(f"{capture_path} has no row in rig.db")
    try:
        # tray_readings.capture_readings reads the photo file itself (exclusions.lights_checked),
        # ahead of the cv2.imread below: a corrupt file crashes there first, not at this module's
        # own read, with an exception this module does not otherwise see. Both are the same
        # failure to a caller -- a photo that cannot be read -- so both become RuntimeError here,
        # without catching the LookupError already raised above (found in review 2026-11-30).
        readings = tray_readings.capture_readings(capture, history=False)
        if readings is None or readings["status"] != "read":
            raise RuntimeError(f"{capture_path} has no tray readings")
        jpeg_path = captures.photo_file(capture_path)
        if jpeg_path is None:
            raise RuntimeError(f"{capture_path} has no photo file on disk")
        full = cv2.imread(str(jpeg_path), cv2.IMREAD_COLOR)
        if full is None:
            raise RuntimeError(f"{capture_path}'s photo file could not be decoded")
    except RuntimeError:
        raise
    except Exception as exc:
        raise RuntimeError(f"{capture_path}'s photo could not be read: {exc!r}") from exc
    index = dateindex(capture["taken_at"])

    rows = []
    skipped = []  # (tray_id, reason), for the README: nothing disappears without a trace
    digests: dict[str, str] = {}

    def write(zf: zipfile.ZipFile, name: str, content: bytes) -> None:
        zf.writestr(name, content)
        digests[name] = hashlib.sha256(content).hexdigest()

    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        for tray in readings["trays"]:
            if tray["tray_id"] is None or not tray["cells"] or not tray["outline_px"]:
                continue
            if timelapse.upright(tray) is None:
                continue
            if tray["not_counted"]:
                # A tray whose tag is shared, or whose outline holds two tags, cannot be told
                # apart from the tray it is confused with (tray_readings.py's own rule, #302,
                # #315): a cell crop is a file name that claims to be one tray's cell, so two
                # such trays would write the same file name twice, the second silently
                # overwriting the first in the zip. Skipped, not mislabelled; said in the README
                # instead of disappearing without a trace (#586, found in review 2026-11-30).
                skipped.append((tray["tray_id"], "; ".join(tray["not_counted"])))
                continue
            grid = CELL_GRIDS.get(tray_type(tray["tray_id"]).name)
            window = window_mm if window_mm is not None else DEFAULT_WINDOW_MM.get(
                tray_type(tray["tray_id"]).name)
            if grid is None or window is None:
                continue
            for cell in tray["cells"]:
                homography, size = timelapse.cell_upright(tray, cell["cell"])
                homography = _window_homography(homography, window, grid.opening_mm, size[0])
                crop = cv2.warpPerspective(full, homography, size, flags=cv2.INTER_AREA)
                ok, encoded = cv2.imencode(".jpg", crop, [cv2.IMWRITE_JPEG_QUALITY, 92])
                if not ok:
                    continue
                name = f"cells/{index}_T{tray['tray_id']}_{cell['cell']}.jpg"
                write(zf, name, encoded.tobytes())
                rows.append({
                    "file": name, "dateindex": index, "taken_at": capture["taken_at"],
                    "tray": tray["tray_id"], "cell": cell["cell"], "holds": cell["holds"],
                    "plant_area_grow_from_leaf_cores_mm2": cell.get("grown_area_mm2"),
                    "plant_area_fixed_green_cutoff_mm2": cell["area_mm2"],
                    "status_grow_from_leaf_cores": cell.get("grown_status"),
                    "status_fixed_green_cutoff": cell["status"],
                    "crop_window_mm": window,
                    "photo_excluded": readings["exclusion"],
                    "tray_warnings": WARNINGS_SEP.join(tray["warnings"]),
                    "capture_path": capture_path,
                })
        text = io.StringIO()
        writer = csv.DictWriter(text, fieldnames=CELLS_CSV_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
        write(zf, "cells.csv", text.getvalue().encode())
        if include_photo:
            # Only one photo is ever in this zip, so <day>/<stem>.jpg (no experiment folder
            # prefix) cannot collide, unlike the experiment export's stills/ (exports.py).
            still_path = Path(capture_path)
            write(zf, f"stills/{still_path.parent.name}/{still_path.name}.jpg", jpeg_path.read_bytes())
        write(zf, "assemble_grid.py", (_RESOURCES / "assemble_grid.py").read_bytes())
        write(zf, "example.csv", _example_csv(rows).encode())
        write(zf, "picks.csv", _blank_picks_csv().encode())
        write(zf, "README.txt", _readme(capture, index, len(rows), skipped).encode())
        zf.writestr("MANIFEST.sha256", "".join(f"{digest}  {name}\n" for name, digest in sorted(digests.items())))
    return buffer.getvalue()


def _readme(capture: dict, index: str, n_cells: int, skipped: list[tuple[int, str]]) -> str:
    skipped_note = ""
    if skipped:
        lines = "\n".join(f"  tray {tray_id}: {reason}" for tray_id, reason in skipped)
        skipped_note = f"""
Trays skipped, not cropped (their area would not count in the main export either):
{lines}
"""
    return f"""Cell crop export

Photo: {capture["taken_at"]} UTC, dateindex {index}.
{n_cells} cells cropped, one JPEG each, under cells/.
{skipped_note}
Files:
  cells/<dateindex>_T<tray tag>_<cell>.jpg   one crop per cell
  cells.csv                                  the file name, tray, cell, area and status of each crop
  stills/<day>/<time>.jpg                    the original photo, unless left out
  assemble_grid.py                           the grid-assembly script, see below
  example.csv                                a worked example, filled in from this export's own
                                              crops: try it first, unedited
  picks.csv                                  a blank template: tray, cell, label, one row per
                                              crop you want in the grid. Fill it in yourself
  MANIFEST.sha256                            every other file's checksum: sha256sum -c MANIFEST.sha256

Building a grid of chosen cells
--------------------------------
1. Unzip the download, then open a terminal in the folder it made (the one holding this
   README). The commands below only work from inside that folder.
2. Install uv, a small free tool that runs Python scripts and fetches Python and Pillow by
   itself, so you need neither. Its install page has instructions for macOS, Windows and Linux:
     https://docs.astral.sh/uv/getting-started/installation/
   Windows has its own installer on that page. If you use WSL, follow the Linux instructions
   instead. On Windows, close the terminal and open a new one in this folder after installing
   uv, or the command uv is not found.
   Already have Python 3.9 or later? You can skip uv: run "pip install pillow" once, then use
   the "With pip instead" commands below.
3. Try the worked example first, to see it work before changing anything:
     uv run assemble_grid.py example.csv out.png
   With pip instead: python assemble_grid.py example.csv out.png
4. Open picks.csv in a spreadsheet or text editor. Each row is one cell to put in the grid:
     tray,cell,label
     T7,C3,control
     T9,A2,drought
   tray is the tray's number as it appears in cells.csv (T7 or 7, either works). cell is one of
   A1 to D5 (a 4 x 5 tray) or A1 to B2 (a 2 x 2 tray), from cells.csv. label is the caption shown
   under that cell's picture: anything you like.
5. Run it on your own picks:
     uv run assemble_grid.py picks.csv mine.png
   With pip instead: python assemble_grid.py picks.csv mine.png
   Four rows make a 2 x 2 grid; the shape otherwise follows how many rows you give it. Add
   --title "..." for a heading, or --cols N to force a column count.
"""


def _blank_picks_csv() -> str:
    """The template a researcher fills in themselves: the header row alone, nothing to delete
    before typing (Aaron, 2026-11-29). `example.csv` is the worked, pre-filled version of this
    same shape."""
    text = io.StringIO()
    csv.writer(text).writerow(["tray", "cell", "label"])
    return text.getvalue()


def _example_csv(rows: list[dict]) -> str:
    """A worked example for assemble_grid.py, built from this zip's own crops (up to 4, cells
    holding a plant preferred over the tray tag) so it runs with no edits and never names a tray
    or cell this export does not actually hold."""
    picks = sorted(rows, key=lambda r: r["holds"] != "plant")[:4]
    text = io.StringIO()
    writer = csv.DictWriter(text, fieldnames=["tray", "cell", "label"])
    writer.writeheader()
    for row in picks:
        writer.writerow({"tray": f"T{row['tray']}", "cell": row["cell"], "label": f"T{row['tray']} {row['cell']}"})
    return text.getvalue()
