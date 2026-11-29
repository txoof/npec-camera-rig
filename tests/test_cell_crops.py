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
