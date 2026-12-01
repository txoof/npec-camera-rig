"""The Growth tab's reads of rig.db (#441, #613): one lean row per photo, the tray IDs, and one tray's
readings in a time window, so a long experiment is never held whole."""
from datetime import datetime, timedelta, timezone

import pytest

from npec_rig import database

pytestmark = pytest.mark.unit

T0 = datetime(2027, 3, 2, 10, 0, tzinfo=timezone.utc)


def _experiment(uuid: str, started: bool = True) -> int:
    e = database.create_experiment(uuid=uuid, created_at=T0.isoformat())
    if started:  # only one experiment runs at a time; another one's photos need only its row
        database.start_experiment(e["id"], now=T0.isoformat(), folder=f"experiments/{uuid}")
    return e["id"]


def _tray(tray_id: int, cells: dict, **extra) -> dict:
    """A tray reading. `cells`: name to (grown_plant_px, grown_area_mm2), None (not worked out) or "tag"."""
    rows = []
    for i, (name, value) in enumerate(cells.items()):
        px, area = (None, None) if value in (None, "tag") else value
        rows.append({"cell": name, "holds": "tag" if value == "tag" else "plant", "centre_px": [100 + i, 100],
                     "corners_px": [[0, 0], [1, 0], [1, 1], [0, 1]], "plant_px": 7, "area_mm2": 0.7,
                     "over_other_cells": False, "grown_plant_px": px, "grown_area_mm2": area,
                     "grown_over_other_cells": name == "A3"})
    return {"tray_id": tray_id, "slot": None, "a1_corner": "NE", "placement": "placed", "centre_px": [405, 466],
            "tilt_deg": 0.0, "margin_mm": None, "found": "photo + tag", "warnings": [], "outline_px": None,
            "area_mm2": 0.0, "segmenter": "green threshold, 0.1", "cells": rows, **extra}


def _photo(experiment_id: int, minutes: float, trays: list[dict], status: str = "read", purpose: str = "capture",
           exposure_us: int | None = None, analogue_gain: float | None = None, ae_state: str | None = None,
           exclusion: str | None = None) -> int:
    taken = T0 + timedelta(minutes=minutes)
    capture_id = database.record_capture(
        taken_at=taken.isoformat(), path=f"rig/{taken:%H%M%S}-{experiment_id}-{purpose}", purpose=purpose,
        experiment_id=experiment_id, calibration=None, validation=None, lens_position=None, focus_locked_at=None,
        exposure_us=exposure_us, analogue_gain=analogue_gain, flags=[], ae_state=ae_state)
    database.record_tray_readings(capture_id, read_at=taken.isoformat(), status=status, trays=trays)
    if exclusion is not None:
        database.record_exclusions([{"capture_id": capture_id, "name": exclusion, "norm_e": None, "limit_fraction": None}],
                                   worked_out_at=taken.isoformat())
    return capture_id


def _iso(minutes: float) -> str:
    return (T0 + timedelta(minutes=minutes)).isoformat()


def test_one_trays_readings_in_a_window_come_with_only_what_the_growth_view_uses():
    experiment = _experiment("g1")
    other = _experiment("g2", started=False)
    first = _photo(experiment, 0, [
        _tray(4, {"A1": "tag", "A2": (10, 1.0), "A3": None}, warnings=["tag turned on tray"], outside_mm=14.5,
              grown_plant_px=10, grown_area_mm2=1.0),
        _tray(7, {"B1": (5, 0.5)})])
    two = _photo(experiment, 1, [_tray(4, {"A2": (11, 1.1)}), _tray(4, {"A2": (12, 1.2)})])
    _photo(experiment, 2, [], status="no trays found")
    _photo(experiment, 3, [_tray(4, {"A2": (99, 9.9)})], status="placement failed")  # not read: left out
    _photo(experiment, 4, [_tray(4, {"A2": (13, 1.3)})])  # exactly on the bound
    _photo(experiment, 1, [_tray(4, {"A2": (98, 9.8)})], purpose="validation")  # not a capture: left out
    _photo(other, 0, [_tray(4, {"A2": (97, 9.7)})])  # another experiment: left out

    rows = database.growth_readings(experiment, 4, _iso(0), _iso(4))

    # The photo with one tag carried twice has one row for each tray carrying it, both with the
    # photo's id, so the caller can see it is shared. The tag cell's row says "tag".
    assert [(r["capture_id"], r["taken_at"]) for r in rows] == [(first, _iso(0)), (two, _iso(1)), (two, _iso(1))]
    assert rows[1]["reading_id"] != rows[2]["reading_id"]
    one = rows[0]
    assert (one["placement"], one["warnings"], one["outside_mm"]) == ("placed", ["tag turned on tray"], 14.5)
    assert (one["grown_plant_px"], one["grown_area_mm2"]) == (10, 1.0)
    # Each cell once, in the order stored, with what the curves use. A cell not worked out has None.
    assert [(c["cell"], c["holds"], c["grown_plant_px"], c["grown_area_mm2"], bool(c["grown_over_other_cells"]),
             c["plant_px"], c["area_mm2"]) for c in one["cells"]] == [
        ("A1", "tag", None, None, False, 7, 0.7), ("A2", "plant", 10, 1.0, False, 7, 0.7),
        ("A3", "plant", None, None, True, 7, 0.7)]


def test_with_no_tray_given_a_window_holds_every_trays_readings_each_with_its_own_cells():
    experiment = _experiment("g9")
    first = _photo(experiment, 0, [_tray(7, {"B1": (5, 0.5)}), _tray(4, {"A1": "tag", "A2": (10, 1.0)})])
    two = _photo(experiment, 1, [_tray(4, {"A2": (11, 1.1)}), _tray(4, {"A2": (12, 1.2)})])
    _photo(experiment, 2, [_tray(4, {"A2": (99, 9.9)})], status="placement failed")  # not read: left out
    _photo(experiment, 3, [_tray(7, {"B1": (6, 0.6)})])  # on the end bound: left out

    rows = database.growth_readings(experiment, None, _iso(0), _iso(3))

    # Photo by photo, in tray ID order inside a photo, each reading with only its own tray's cells.
    assert [(r["capture_id"], r["tray_id"]) for r in rows] == [(first, 4), (first, 7), (two, 4), (two, 4)]
    assert [[(c["cell"], c["grown_plant_px"]) for c in r["cells"]] for r in rows] == [
        [("A1", None), ("A2", 10)], [("B1", 5)], [("A2", 11), ("A2", 12)], [("A2", 11), ("A2", 12)]]
    assert rows[1]["taken_at"] == _iso(0) and rows[1]["grown_area_mm2"] is None


def test_a_window_holds_the_photos_from_its_start_up_to_but_not_including_its_end():
    experiment = _experiment("g3")
    for minute in (0, 1, 2, 3):
        _photo(experiment, minute, [_tray(4, {"A2": (minute + 1, minute + 0.5)})])

    rows = database.growth_readings(experiment, 4, _iso(1), _iso(3))
    open_ended = database.growth_readings(experiment, 4, _iso(2), None)
    from_the_first = database.growth_readings(experiment, 4, None, _iso(1))

    assert [r["taken_at"] for r in rows] == [_iso(1), _iso(2)]
    assert [r["taken_at"] for r in open_ended] == [_iso(2), _iso(3)]
    assert [r["taken_at"] for r in from_the_first] == [_iso(0)]


def test_a_tray_with_no_cells_saved_has_an_empty_cell_list_and_a_tray_never_read_has_no_rows():
    experiment = _experiment("g4")
    _photo(experiment, 0, [_tray(4, {}, grown_plant_px=3, grown_area_mm2=0.3)])

    [row] = database.growth_readings(experiment, 4, None, None)

    assert row["cells"] == [] and (row["grown_plant_px"], row["grown_area_mm2"]) == (3, 0.3)
    assert database.growth_readings(experiment, 9, None, None) == []


def test_the_tray_ids_are_every_tray_with_a_reading_in_the_experiment_once_each():
    experiment = _experiment("g5")
    other = _experiment("g6", started=False)
    _photo(experiment, 0, [_tray(7, {"A2": (1, 0.1)}), _tray(4, {"A2": (1, 0.1)})])
    _photo(experiment, 1, [_tray(4, {"A2": (1, 0.1)}), _tray(4, {"A2": (1, 0.1)})])
    _photo(experiment, 2, [], status="no trays found")
    _photo(other, 0, [_tray(12, {"A2": (1, 0.1)})])

    assert database.experiment_tray_ids(experiment) == [4, 7]


def test_each_photo_of_an_experiment_comes_as_one_lean_row_with_its_light_its_exclusion_and_its_read_status():
    experiment = _experiment("g7")
    other = _experiment("g8", started=False)
    a = _photo(experiment, 0, [_tray(4, {"A2": (1, 0.1)})], exposure_us=5000, analogue_gain=1.0, ae_state="idle",
               exclusion="visit")
    b = _photo(experiment, 1, [], status="no trays found", exposure_us=64000, analogue_gain=4.0, ae_state="searching")
    _photo(experiment, 2, [], purpose="calibration")  # not a capture: left out
    _photo(other, 0, [])
    unread = database.record_capture(
        taken_at=_iso(3), path="rig/unread", purpose="capture", experiment_id=experiment, calibration=None,
        validation=None, lens_position=None, focus_locked_at=None, exposure_us=None, analogue_gain=None, flags=[])

    rows = database.growth_photos(experiment)

    assert [(r["id"], r["taken_at"], r["exposure_us"], r["analogue_gain"], r["ae_state"], r["exclusion"],
             r["worked_out"], r["status"]) for r in rows] == [
        (a, _iso(0), 5000, 1.0, "idle", "visit", True, "read"),
        (b, _iso(1), 64000, 4.0, "searching", None, False, "no trays found"),
        (unread, _iso(3), None, None, None, None, False, None)]


def test_the_newest_photo_time_is_that_of_the_experiments_latest_capture_or_none_without_photos():
    experiment = _experiment("g10")
    other = _experiment("g11", started=False)
    assert database.newest_photo_time(experiment) is None
    _photo(experiment, 0, [])
    _photo(experiment, 3, [], status="no trays found")
    _photo(experiment, 9, [], purpose="validation")  # not a capture: left out
    _photo(other, 20, [])  # another experiment: left out

    assert database.newest_photo_time(experiment) == _iso(3)
