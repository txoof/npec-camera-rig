"""Cell crop export (#586): every tray cell of one photo, cropped upright and named, with a CSV
and the researcher's grid-assembly script."""
import csv
import hashlib
import io
import subprocess
import sys
import zipfile
from datetime import datetime, timezone

import numpy as np
import pytest
from PIL import Image

from npec_rig import captures, cell_crops, database
from tests.helpers import turned_tray_photo

pytestmark = pytest.mark.unit

# NPEC_RIG_PHOTOS_DIR is one directory shared for the whole test process (tests/conftest.py),
# keyed only by day and time of day: a test that writes photo bytes another test in this file
# would not expect (corrupt, a different colour) must use its own time, not TAKEN, or it can
# silently overwrite a shared fixture image (found in review, 2026-11-30).
TAKEN = datetime(2027, 3, 1, 10, 0, tzinfo=timezone.utc)


@pytest.fixture
def experiment() -> int:
    e = database.create_experiment(uuid="u-586", created_at=TAKEN.isoformat())
    database.start_experiment(e["id"], now=TAKEN.isoformat(), folder="experiments/x")
    return e["id"]


def test_each_cell_is_cropped_and_named_by_its_tray_tag_and_cell(experiment):
    turned_tray_photo(experiment, TAKEN)
    path = database.captures_for_experiment(experiment)[0]["path"]

    data = cell_crops.build(path)

    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        names = zf.namelist()
        a1 = [n for n in names if n.endswith("_T4_A1.jpg")]
        d5 = [n for n in names if n.endswith("_T4_D5.jpg")]
        assert len(a1) == 1, names
        assert len(d5) == 1, names
        a1_img = Image.open(io.BytesIO(zf.read(a1[0])))
        d5_img = Image.open(io.BytesIO(zf.read(d5[0])))

    r, g, b = a1_img.getpixel((a1_img.width // 2, a1_img.height // 2))
    assert r > 200 and g < 60 and b < 60  # A1's red patch, centred in its crop
    r, g, b = d5_img.getpixel((d5_img.width // 2, d5_img.height // 2))
    assert b > 200 and r < 60 and g < 60  # D5's blue patch, centred in its crop


def _red_fraction(data: bytes) -> float:
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        name = next(n for n in zf.namelist() if n.endswith("_T4_A1.jpg"))
        arr = np.asarray(Image.open(io.BytesIO(zf.read(name))))
    red = (arr[..., 0] > 200) & (arr[..., 1] < 60) & (arr[..., 2] < 60)
    return float(red.mean())


def test_a_narrower_crop_window_shows_more_of_the_same_patch(experiment):
    turned_tray_photo(experiment, TAKEN)
    path = database.captures_for_experiment(experiment)[0]["path"]

    wide = cell_crops.build(path, window_mm=119.0)  # cell_upright's own full frame: opening + 2 x half a cell
    narrow = cell_crops.build(path, window_mm=59.5)  # the cell opening alone, no margin

    assert _red_fraction(narrow) > _red_fraction(wide)


def test_the_default_window_is_one_and_a_half_cell_openings_per_tray_type(experiment):
    # A 4 x 5 tray (tag 4) defaults to 89 mm, chosen by Aaron from real photos (2026-11-29):
    # one and a half of its 59.5 mm cell opening. Not derived in code: a decision, like the 163 mm
    # 2 x 2 default (metrology log, cell crop export).
    turned_tray_photo(experiment, TAKEN)
    path = database.captures_for_experiment(experiment)[0]["path"]

    default = cell_crops.build(path)
    explicit = cell_crops.build(path, window_mm=89.0)

    assert _red_fraction(default) == _red_fraction(explicit)


def test_cells_csv_joins_each_crop_to_its_tray_cell_and_area(experiment):
    turned_tray_photo(experiment, TAKEN)
    path = database.captures_for_experiment(experiment)[0]["path"]

    data = cell_crops.build(path)

    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        rows = list(csv.DictReader(io.StringIO(zf.read("cells.csv").decode())))
    by_cell = {(r["tray"], r["cell"]): r for r in rows}

    assert len(rows) == 20  # 4 x 5 tray: every cell, including A1, which holds no plant
    a1, b1 = by_cell[("4", "A1")], by_cell[("4", "B1")]
    assert a1["file"] == f"cells/{cell_crops.dateindex(TAKEN.isoformat())}_T4_A1.jpg"
    assert a1["holds"] == "tag"
    assert b1["holds"] == "plant"
    assert float(b1["plant_area_fixed_green_cutoff_mm2"]) == 100.0
    assert b1["crop_window_mm"] == "89.0"


def test_an_excluded_photo_says_so_in_every_row(experiment):
    """Found in review: cells.csv had ordinary-looking area numbers with no sign of a photo the
    main export would flag as unreliable -- CLAUDE.md's "Wrong numbers with no warning" harm
    (2026-11-30)."""
    turned_tray_photo(experiment, TAKEN)
    capture_id = database.captures_for_experiment(experiment)[0]["id"]
    path = database.captures_for_experiment(experiment)[0]["path"]
    database.record_exclusions(
        [{"capture_id": capture_id, "name": "lights off", "norm_e": None, "limit_fraction": None}],
        worked_out_at=TAKEN.isoformat())

    data = cell_crops.build(path)

    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        rows = list(csv.DictReader(io.StringIO(zf.read("cells.csv").decode())))
    assert rows
    assert all(r["photo_excluded"] == "lights off" for r in rows)


def test_a_tray_whose_tag_is_shared_is_skipped_not_mislabelled(experiment):
    """Found in review: two trays sharing a tag produced two crops under the identical file name,
    the second silently overwriting the first in the zip. tray_readings.py already has a rule for
    this exact case ("neither area counts... their areas cannot be told apart", #302): a cell
    crop is a file name that claims to be one tray's cell, so the same rule means skipping the
    crop, not writing two different trays under one ambiguous name. README.txt says which tray
    numbers were skipped and why, so nothing disappears without a trace (2026-11-30)."""
    turned_tray_photo(experiment, TAKEN, tray_id=5)  # a clean, unambiguous tray
    capture_id = database.captures_for_experiment(experiment)[0]["id"]
    path = database.captures_for_experiment(experiment)[0]["path"]

    def cell(name: str, x: float, y: float) -> dict:
        return {"cell": name, "holds": "plant", "centre_px": [x, y],
                "corners_px": [[x - 40, y - 40], [x + 40, y - 40], [x + 40, y + 40], [x - 40, y + 40]],
                "plant_px": 50, "area_mm2": 50.0, "over_other_cells": False}

    def ambiguous_tray(cx: float, cy: float) -> dict:
        # A minimal 2 x 2 cell set, enough for timelapse.upright to succeed, so this tray would
        # otherwise have produced a crop.
        return {"tray_id": 4, "slot": None, "a1_corner": "SW", "placement": "placed",
                "centre_px": [cx, cy], "tilt_deg": 0.0, "margin_mm": None, "found": "photo + tag",
                "warnings": [], "outline_px": [[cx - 100, cy - 100], [cx + 100, cy - 100],
                                                [cx + 100, cy + 100], [cx - 100, cy + 100]],
                "area_mm2": 1000.0, "segmenter": "green threshold, 0.1",
                "cells": [cell("A1", cx - 50, cy + 50), cell("B1", cx + 50, cy + 50),
                          cell("A2", cx - 50, cy - 50), cell("B2", cx + 50, cy - 50)]}

    saved = database.tray_readings(capture_id, history=False)
    trays = saved["trays"] + [ambiguous_tray(750, 150), ambiguous_tray(750, 750)]
    database.record_tray_readings(capture_id, read_at=TAKEN.isoformat(), status="read", trays=trays)

    data = cell_crops.build(path, include_photo=False)

    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        names = zf.namelist()
        readme = zf.read("README.txt").decode()
        rows = list(csv.DictReader(io.StringIO(zf.read("cells.csv").decode())))
    assert not any(n.endswith("_T4_A1.jpg") for n in names)  # no crop claims to be tray 4 at all
    assert all(r["tray"] != "4" for r in rows)  # and no cells.csv row does either
    assert any(r["tray"] == "5" for r in rows)  # the clean tray is unaffected
    assert "tray 4" in readme and "2 trays carry tag 4" in readme


def test_an_unknown_capture_path_is_a_lookup_error():
    with pytest.raises(LookupError):
        cell_crops.build("rig/2099-01-01/000000_000000")


def test_a_photo_with_no_tray_readings_is_a_runtime_error(experiment):
    day, stem = f"{TAKEN:%Y-%m-%d}", f"{TAKEN:%H%M%S}_{TAKEN:%f}"
    database.record_capture(
        taken_at=TAKEN.isoformat(), path=f"rig/{day}/{stem}", purpose="capture",
        experiment_id=experiment, calibration=None, validation=None, lens_position=None,
        focus_locked_at=None, exposure_us=None, analogue_gain=None, flags=[],
    )

    with pytest.raises(RuntimeError):
        cell_crops.build(f"rig/{day}/{stem}")


def test_a_window_of_zero_or_less_is_a_value_error_not_a_crash(experiment):
    """Found in review: window_mm=0 divided a scale by zero (a bare ZeroDivisionError, not
    LookupError/RuntimeError, so the route let it surface as an unhandled 500); a negative value
    mirrored the crop with no error at all (2026-11-30)."""
    turned_tray_photo(experiment, TAKEN)
    path = database.captures_for_experiment(experiment)[0]["path"]

    with pytest.raises(ValueError):
        cell_crops.build(path, window_mm=0)
    with pytest.raises(ValueError):
        cell_crops.build(path, window_mm=-10)


def test_a_photo_file_that_will_not_decode_is_a_runtime_error_not_a_crash(experiment):
    """Found in review: cv2.imread's result was never checked for None; a corrupt JPEG made the
    later warpPerspective call raise a bare cv2.error the route's LookupError/RuntimeError
    handling did not catch, surfacing as an unhandled 500 instead of a clean 422 (2026-11-30).

    NPEC_RIG_PHOTOS_DIR is one directory shared for the whole test process (tests/conftest.py),
    keyed only by day and time of day, not by test or experiment: a corrupt file written at the
    module's shared TAKEN would land on the same path other tests' real photos use. A time this
    test alone uses keeps the corruption local to it."""
    taken = TAKEN.replace(hour=23, minute=59)
    day, stem = f"{taken:%Y-%m-%d}", f"{taken:%H%M%S}_{taken:%f}"
    (captures.photos_root() / day).mkdir(parents=True, exist_ok=True)
    (captures.photos_root() / day / f"{stem}.jpg").write_bytes(b"not a jpeg")
    capture_id = database.record_capture(
        taken_at=taken.isoformat(), path=f"rig/{day}/{stem}", purpose="capture",
        experiment_id=experiment, calibration=None, validation=None, lens_position=None,
        focus_locked_at=None, exposure_us=None, analogue_gain=None, flags=[],
    )
    database.record_tray_readings(capture_id, read_at=taken.isoformat(), status="read", trays=[{
        "tray_id": 4, "slot": None, "a1_corner": "SW", "placement": "placed", "centre_px": [250, 250],
        "tilt_deg": 0.0, "margin_mm": None, "found": "photo + tag", "warnings": [],
        "outline_px": [[100, 100], [400, 100], [400, 400], [100, 400]], "area_mm2": 1000.0,
        "segmenter": "green threshold, 0.1",
        "cells": [{"cell": "A1", "holds": "plant", "centre_px": [150, 150],
                   "corners_px": [[110, 110], [190, 110], [190, 190], [110, 190]],
                   "plant_px": 50, "area_mm2": 50.0, "over_other_cells": False}],
    }])
    database.record_exclusions([{"capture_id": capture_id, "name": None, "norm_e": None, "limit_fraction": None}],
                               worked_out_at=taken.isoformat())

    with pytest.raises(RuntimeError):
        cell_crops.build(f"rig/{day}/{stem}")


def test_a_tray_with_no_upright_turn_is_skipped_not_crashed(experiment):
    day, stem = f"{TAKEN:%Y-%m-%d}", f"{TAKEN:%H%M%S}_{TAKEN:%f}"
    (captures.photos_root() / day).mkdir(parents=True, exist_ok=True)
    Image.new("RGB", (500, 500), (128, 128, 128)).save(captures.photos_root() / day / f"{stem}.jpg")
    capture_id = database.record_capture(
        taken_at=TAKEN.isoformat(), path=f"rig/{day}/{stem}", purpose="capture",
        experiment_id=experiment, calibration=None, validation=None, lens_position=None,
        focus_locked_at=None, exposure_us=None, analogue_gain=None, flags=[],
    )

    def cell(name: str, x: float, y: float) -> dict:
        return {"cell": name, "holds": "plant", "centre_px": [x, y],
                "corners_px": [[x - 20, y - 20], [x + 20, y - 20], [x + 20, y + 20], [x - 20, y + 20]],
                "plant_px": 50, "area_mm2": 50.0, "over_other_cells": False}

    # One column of cells only: `timelapse.upright` needs at least 2 columns and 2 rows to turn
    # the tray, so this tray cannot be cropped (#586).
    database.record_tray_readings(capture_id, read_at=TAKEN.isoformat(), status="read", trays=[{
        "tray_id": 50, "slot": None, "a1_corner": "SW", "placement": "placed", "centre_px": [250, 250],
        "tilt_deg": 0.0, "margin_mm": None, "found": "photo + tag", "warnings": [],
        "outline_px": [[100, 100], [400, 100], [400, 400], [100, 400]], "area_mm2": 1000.0,
        "segmenter": "green threshold, 0.1", "cells": [cell("A1", 150, 350), cell("A2", 150, 150)],
    }])
    database.record_exclusions([{"capture_id": capture_id, "name": None, "norm_e": None, "limit_fraction": None}],
                               worked_out_at=TAKEN.isoformat())

    data = cell_crops.build(f"rig/{day}/{stem}", include_photo=False)

    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        names = zf.namelist()
        assert not any(n.startswith("cells/") for n in names)  # the broken tray produced no crop
        assert "cells.csv" in names  # but nothing crashed, and the always-present files are there
        rows = list(csv.DictReader(io.StringIO(zf.read("cells.csv").decode())))
    assert rows == []


def test_the_original_photo_is_included_by_default_and_can_be_left_out(experiment):
    turned_tray_photo(experiment, TAKEN)
    path = database.captures_for_experiment(experiment)[0]["path"]
    jpeg_path = captures.photo_file(path)

    included = cell_crops.build(path)
    excluded = cell_crops.build(path, include_photo=False)

    with zipfile.ZipFile(io.BytesIO(included)) as zf:
        names = zf.namelist()
        still = next(n for n in names if n.startswith("stills/"))
        assert zf.read(still) == jpeg_path.read_bytes()
    with zipfile.ZipFile(io.BytesIO(excluded)) as zf:
        assert not any(n.startswith("stills/") for n in zf.namelist())


def test_the_bundled_script_assembles_a_grid_from_its_own_crops(experiment, tmp_path):
    """The script a researcher runs on their own laptop, exercised for real against this zip's
    own output: not a check that the file exists, but that it does what the ask was (#586) --
    read a tray/cell/label CSV and assemble those crops into a labelled grid."""
    turned_tray_photo(experiment, TAKEN)
    path = database.captures_for_experiment(experiment)[0]["path"]

    data = cell_crops.build(path, include_photo=False)

    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        zf.extractall(tmp_path)
    assert (tmp_path / "assemble_grid.py").exists()
    assert (tmp_path / "example.csv").exists()

    out = tmp_path / "grid.png"
    result = subprocess.run(
        [sys.executable, "-I", str(tmp_path / "assemble_grid.py"), str(tmp_path / "example.csv"), str(out)],
        cwd=tmp_path, capture_output=True, text=True, timeout=30,
    )

    assert result.returncode == 0, result.stderr
    assert out.exists()
    grid = Image.open(out)
    assert grid.width > 0 and grid.height > 0


def test_the_bundled_scripts_cols_flag_is_not_silently_dropped_at_zero(experiment, tmp_path):
    """Found in review: `args.cols or ...` treated an explicit `--cols 0` the same as not
    passing --cols at all, because 0 is falsy in Python; the researcher's explicit value was
    silently ignored (2026-11-30). 0 is invalid either way (no grid has 0 columns), so the fix
    is a clear error, not a silent substitution."""
    turned_tray_photo(experiment, TAKEN)
    path = database.captures_for_experiment(experiment)[0]["path"]
    data = cell_crops.build(path, include_photo=False)
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        zf.extractall(tmp_path)

    result = subprocess.run(
        [sys.executable, "-I", str(tmp_path / "assemble_grid.py"), str(tmp_path / "example.csv"),
         str(tmp_path / "out.png"), "--cols", "0"],
        cwd=tmp_path, capture_output=True, text=True, timeout=30,
    )

    assert result.returncode != 0
    assert "--cols" in result.stderr


def test_the_bundled_script_declares_its_own_uv_environment(experiment):
    """Asked for by Aaron (2026-11-29): a minimal uv environment to run the script with no setup
    by hand. A PEP 723 inline block (https://peps.python.org/pep-0723/), the first thing in the
    file: `uv run assemble_grid.py ...` reads it and builds a throwaway environment with Pillow
    in it, nothing installed globally. Checked by hand that `uv run` really works, against a real
    zip's own example.csv (metrology log, cell crop export): not asserted here, since a unit test
    must not need the network and a cold run would need to fetch Pillow."""
    turned_tray_photo(experiment, TAKEN)
    path = database.captures_for_experiment(experiment)[0]["path"]

    data = cell_crops.build(path, include_photo=False)

    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        script = zf.read("assemble_grid.py").decode()

    lines = script.splitlines()
    assert lines[0] == "# /// script"
    assert "# ///" in lines[:10]
    assert any("pillow" in line.lower() for line in lines[:10])


def test_the_manifest_checks_out_and_the_readme_names_the_capture(experiment):
    turned_tray_photo(experiment, TAKEN)
    path = database.captures_for_experiment(experiment)[0]["path"]

    data = cell_crops.build(path)

    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        names = zf.namelist()
        manifest = zf.read("MANIFEST.sha256").decode()
        checked = {line.split("  ", 1)[1]: line.split("  ", 1)[0] for line in manifest.splitlines() if line.strip()}
        assert set(checked) == {n for n in names if n != "MANIFEST.sha256"}
        for name, digest in checked.items():
            assert digest == hashlib.sha256(zf.read(name)).hexdigest()
        readme = zf.read("README.txt").decode()

    assert "cells.csv" in readme
    assert "sha256sum -c MANIFEST.sha256" in readme
    assert cell_crops.dateindex(TAKEN.isoformat()) in readme


def test_picks_csv_is_a_blank_template_beside_the_worked_example(experiment):
    """Asked for by Aaron (2026-11-29): a blank CSV the researcher fills in themselves, distinct
    from example.csv, which is already filled in from this export's own crops so it runs with no
    edits."""
    turned_tray_photo(experiment, TAKEN)
    path = database.captures_for_experiment(experiment)[0]["path"]

    data = cell_crops.build(path)

    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        picks_text = zf.read("picks.csv").decode()
        picks_rows = list(csv.DictReader(io.StringIO(picks_text)))
        example_rows = list(csv.DictReader(io.StringIO(zf.read("example.csv").decode())))
        readme = zf.read("README.txt").decode()

    assert picks_rows == []  # header only: nothing for the researcher to delete before typing
    assert list(csv.reader(io.StringIO(picks_text)))[0] == ["tray", "cell", "label"]
    assert example_rows  # the worked example still has real rows from this export's own crops
    assert "picks.csv" in readme


def test_the_readme_leads_with_uv_and_prints_its_install_page_in_full(experiment):
    """Many researchers have no Python (#602): the README names uv, prints its install page and
    gives the run command for the worked example. The strings come from the issue."""
    turned_tray_photo(experiment, TAKEN)
    path = database.captures_for_experiment(experiment)[0]["path"]

    data = cell_crops.build(path)

    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        readme = zf.read("README.txt").decode()

    assert "https://docs.astral.sh/uv/getting-started/installation/" in [line.strip() for line in readme.splitlines()]
    assert "uv run assemble_grid.py example.csv" in readme
