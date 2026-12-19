"""The Data page and its time lapse videos (#64)."""
import json
import subprocess
import time
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient as RawClient

from npec_rig import database
from npec_rig.app import app
from tests.helpers import needs_ffmpeg, turned_tray_photo

pytestmark = pytest.mark.unit


class TestClient(RawClient):
    """The Growth routes answer 202 with a percent while the numbers are being made in the background
    (#613). Most tests are about the numbers, so this client asks again until the answer is not 202;
    the tests about the 202 itself use `RawClient`."""

    def get(self, url, **kwargs):
        response = super().get(url, **kwargs)
        deadline = time.monotonic() + 60
        while response.status_code == 202 and "/api/data/growth" in url and time.monotonic() < deadline:
            time.sleep(0.02)
            response = super().get(url, **kwargs)
        return response

START = datetime(2027, 3, 1, 10, 0, tzinfo=timezone.utc)


@pytest.fixture
def experiment() -> int:
    e = database.create_experiment(uuid="u-64", created_at=START.isoformat())
    database.start_experiment(e["id"], now=START.isoformat(), folder="experiments/x")
    return e["id"]


def _request(experiment_id: int) -> dict:
    return {"experiment_id": experiment_id, "tray_id": 4, "start": START.isoformat(),
            "end": (START + timedelta(hours=3)).isoformat(), "per_hour": 1, "method": "fixed"}


def _made(client: TestClient, video_id: str, timeout_s: float = 60) -> dict:
    """Wait, as the page does, until the video is made: its progress."""
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        progress = client.get(f"/api/data/timelapse/{video_id}").json()
        if progress["state"] in ("ready", "failed"):
            return progress
        time.sleep(0.05)
    raise AssertionError(f"video {video_id} not made in {timeout_s} s")


@needs_ffmpeg
def test_a_tray_video_is_made_in_the_background_and_downloads_as_an_mp4_of_its_frames(experiment, tmp_path):
    turned_tray_photo(experiment, START)
    turned_tray_photo(experiment, START + timedelta(hours=1))
    client = TestClient(app)

    started = client.post("/api/data/timelapse", json=_request(experiment))
    assert started.status_code == 200, started.text
    progress = _made(client, started.json()["id"])
    assert progress["state"] == "ready", progress
    assert progress["frames"] == 2

    video = client.get(f"/api/data/timelapse/{started.json()['id']}/download")
    assert video.status_code == 200
    assert video.headers["content-type"] == "video/mp4"
    file = tmp_path / "tray.mp4"
    file.write_bytes(video.content)
    probe = json.loads(subprocess.run(
        ["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
         "stream=nb_read_frames,width,height,codec_name", "-of", "json", str(file)],
        capture_output=True, text=True, check=True).stdout)["streams"][0]
    assert probe["codec_name"] == "h264"
    assert int(probe["nb_read_frames"]) == 2
    assert probe["width"] == 610


@needs_ffmpeg
def test_a_video_is_kept_after_its_download_and_a_restart_until_the_next_one_is_started(experiment):
    from npec_rig import timelapse

    turned_tray_photo(experiment, START)
    client = TestClient(app)
    first = client.post("/api/data/timelapse", json=_request(experiment)).json()["id"]
    assert _made(client, first)["state"] == "ready"

    assert client.get(f"/api/data/timelapse/{first}/download").status_code == 200
    timelapse.clear()  # as the app does when it starts
    assert client.get(f"/api/data/timelapse/{first}").json()["state"] == "ready"
    assert client.get(f"/api/data/timelapse/{first}/download").status_code == 200

    second = client.post("/api/data/timelapse", json=_request(experiment)).json()["id"]
    assert client.get(f"/api/data/timelapse/{first}").json()["state"] == "replaced"
    assert _made(client, second)["state"] == "ready"
    assert [f.name for f in timelapse.videos_root().iterdir()] == [second]


@needs_ffmpeg
def test_the_data_page_opened_again_offers_the_latest_video(experiment):
    turned_tray_photo(experiment, START)
    client = TestClient(app)
    video = client.post("/api/data/timelapse", json=_request(experiment)).json()["id"]
    assert _made(client, video)["state"] == "ready"

    page = client.get(f"/data?experiment={experiment}")

    assert f'href="/api/data/timelapse/{video}/download"' in page.text


def test_with_no_ffmpeg_a_video_is_refused_with_the_reason(experiment, monkeypatch, tmp_path):
    turned_tray_photo(experiment, START)
    monkeypatch.setenv("PATH", str(tmp_path))  # a PATH with no ffmpeg on it

    refused = TestClient(app).post("/api/data/timelapse", json=_request(experiment))

    assert refused.status_code == 409
    assert "ffmpeg is not installed" in refused.json()["detail"]


def test_the_data_page_opens_from_the_rail_and_offers_the_experiments_trays(experiment):
    turned_tray_photo(experiment, START)
    database.update_experiment(experiment, name="Potato light")

    page = TestClient(app).get(f"/data?experiment={experiment}")

    assert page.status_code == 200
    assert '<a class="rail-btn hit" href="/data" aria-current="page">' in page.text
    assert "Potato light" in page.text
    assert 'data-value="4"' in page.text  # tray 4, the tray in its photos


@needs_ffmpeg
def test_a_video_replaced_by_a_newer_one_says_so_and_names_the_newer_one(experiment):
    turned_tray_photo(experiment, START)
    client = TestClient(app)
    first = client.post("/api/data/timelapse", json=_request(experiment)).json()["id"]
    assert _made(client, first)["state"] == "ready"
    second = client.post("/api/data/timelapse", json=_request(experiment)).json()["id"]

    replaced = client.get(f"/api/data/timelapse/{first}").json()

    assert replaced["state"] == "replaced"
    assert replaced["newer"] == second
    _made(client, second)


def test_a_request_with_its_start_after_its_end_or_an_unknown_cell_is_refused(experiment):
    client = TestClient(app)
    backwards = {**_request(experiment), "start": (START + timedelta(hours=3)).isoformat(), "end": START.isoformat()}
    no_such_cell = {**_request(experiment), "cell": "Z9"}

    assert client.post("/api/data/timelapse", json=backwards).status_code == 422
    assert client.post("/api/data/timelapse", json=no_such_cell).status_code == 422


def test_the_data_page_opens_on_the_export_tab_when_the_address_asks_for_it(experiment):
    page = TestClient(app).get(f"/data?experiment={experiment}&tab=export").text

    assert '<div data-tab-panel="export">' in page
    assert '<div data-tab-panel="timelapse" hidden>' in page
    assert "Sent means the rig finished sending a part." in page
    assert "Check README.txt in part 00" in page
    assert 'id="ex-export"' in page  # the experiment's Export button, moved from the Experiments page (#454)


def test_the_data_page_opens_on_the_time_lapse_tab_by_default(experiment):
    page = TestClient(app).get(f"/data?experiment={experiment}").text

    assert '<div data-tab-panel="timelapse">' in page
    assert '<div data-tab-panel="export" hidden>' in page



@needs_ffmpeg
def test_all_trays_gives_one_zip_holding_a_playable_video_of_each_tray(experiment, tmp_path):
    import io
    import zipfile

    turned_tray_photo(experiment, START, tray_id=4)
    turned_tray_photo(experiment, START + timedelta(minutes=1), tray_id=7)
    client = TestClient(app)

    started = client.post("/api/data/timelapse", json={**_request(experiment), "tray_id": "all"})
    assert started.status_code == 200, started.text
    assert _made(client, started.json()["id"])["state"] == "ready"
    download = client.get(f"/api/data/timelapse/{started.json()['id']}/download")

    assert download.headers["content-type"] == "application/zip"
    with zipfile.ZipFile(io.BytesIO(download.content)) as z:
        assert sorted(z.namelist()) == ["tray-4.mp4", "tray-7.mp4"]
        for name in z.namelist():
            (tmp_path / name).write_bytes(z.read(name))
            probe = json.loads(subprocess.run(
                ["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                 "stream=nb_read_frames,codec_name", "-of", "json", str(tmp_path / name)],
                capture_output=True, text=True, check=True).stdout)["streams"][0]
            assert probe["codec_name"] == "h264" and int(probe["nb_read_frames"]) == 1


def test_the_data_page_offers_all_trays_in_the_tray_list(experiment):
    turned_tray_photo(experiment, START, tray_id=4)
    turned_tray_photo(experiment, START + timedelta(minutes=1), tray_id=7)

    page = TestClient(app).get(f"/data?experiment={experiment}").text

    # In the Tray list's options (ui.field_button data-options), after the trays themselves.
    assert '["7", "Tray 7", ""], ["all", "All trays", "one video per tray, in one zip"]]' in page


@pytest.mark.parametrize("other_job, words", [
    (lambda e: database.create_export(e, now=START.isoformat()), "An export is being prepared"),
    (lambda e: database.create_reprocess_run(e, total=10, started_at=START.isoformat()), "A Reprocess is running"),
])
def test_a_video_asked_for_during_an_export_or_a_reprocess_is_refused_with_the_reason(experiment, other_job, words):
    other_job(experiment)

    refused = TestClient(app).post("/api/data/timelapse", json=_request(experiment))

    assert refused.status_code == 409
    assert words in refused.json()["detail"]


# --- The Growth tab (#441) ---------------------------------------------------------------------
# Chamber local time is UTC+1 on these dates (before the last Sunday of March), so 09:00 UTC is 10:00.
BASE = datetime(2027, 3, 2, 9, 0, tzinfo=timezone.utc)


def _tray(tray_id: int, cells: dict, **extra) -> dict:
    """One tray's reading. `cells`: cell name to (grown_plant_px, grown_area_mm2) and optionally a
    dict of more cell fields, None for a cell whose grown area was not worked out, or "tag" for the
    tray tag's cell."""
    rows = []
    for i, (name, value) in enumerate(cells.items()):
        grown_px, grown_area, *more = (None, None) if value in (None, "tag") else value
        rows.append({
            "cell": name, "holds": "tag" if value == "tag" else "plant", "centre_px": [100 + i, 100],
            "corners_px": [[0, 0], [1, 0], [1, 1], [0, 1]], "plant_px": 0, "area_mm2": 0.0,
            "over_other_cells": False, "grown_plant_px": grown_px, "grown_area_mm2": grown_area,
            "grown_over_other_cells": False, **(more[0] if more else {})})
    return {"tray_id": tray_id, "slot": None, "a1_corner": "NE", "placement": "placed", "centre_px": [405, 466],
            "tilt_deg": 0.0, "margin_mm": None, "found": "photo + tag", "warnings": [], "outline_px": None,
            "area_mm2": 0.0, "segmenter": "green threshold, 0.1", "cells": rows, **extra}


def _photo(experiment_id: int, taken: datetime, trays: list[dict] | None = None, exclusion: str | None = None,
           status: str = "read", ae_state: str | None = None) -> int:
    """A photo with its tray readings and its saved exclusion, as the rig stores them."""
    capture_id = database.record_capture(
        taken_at=taken.isoformat(), path=f"rig/{taken:%Y-%m-%d}/{taken:%H%M%S}", purpose="capture",
        experiment_id=experiment_id, calibration=None, validation=None, lens_position=None,
        focus_locked_at=None, exposure_us=None, analogue_gain=None, flags=[], ae_state=ae_state)
    database.record_tray_readings(capture_id, read_at=taken.isoformat(), status=status, trays=trays or [])
    database.record_exclusions([{"capture_id": capture_id, "name": exclusion, "norm_e": None, "limit_fraction": None}],
                               worked_out_at=taken.isoformat())
    return capture_id


def _t(taken: datetime) -> int:
    return int(taken.timestamp())


def _growth(client: TestClient, experiment_id: int, tray_id: int) -> dict:
    response = client.get(f"/api/data/growth?experiment={experiment_id}&tray={tray_id}")
    assert response.status_code == 200, response.text
    return response.json()


def test_a_cell_curve_is_solid_within_the_lit_hours_and_dotted_across_the_dark_photos_between(experiment):
    hour = timedelta(hours=1)
    areas = [(1, 50.0), (1, 60.0), None, None, (1, 80.0)]
    for i, value in enumerate(areas):
        # Dark photos are often "no trays found": no tray in them at all.
        if value is None:
            _photo(experiment, BASE + i * hour, exclusion="lights off", status="no trays found")
        else:
            _photo(experiment, BASE + i * hour, [_tray(4, {"A2": value})])

    growth = _growth(TestClient(app), experiment, 4)
    a2 = growth["cells"]["A2"]

    assert growth["span"] == [_t(BASE), _t(BASE + 4 * hour)]
    assert a2["runs"] == [[[_t(BASE), 50.0], [_t(BASE + hour), 60.0]], [[_t(BASE + 4 * hour), 80.0]]]
    assert a2["joins"] == [[[_t(BASE + hour), 60.0], [_t(BASE + 4 * hour), 80.0]]]
    # The band runs from half way to the last lit photo to half way to the next one.
    assert _growth(TestClient(app), experiment, 4)["nights"] == [[_t(BASE + 90 * timedelta(minutes=1)), _t(BASE + 210 * timedelta(minutes=1))]]


def test_a_lit_photo_where_no_plant_was_seen_is_a_gap_the_curve_is_not_joined_across(experiment):
    minute = timedelta(minutes=5)
    for i, value in enumerate([(300, 40.0), (0, 0.0), (310, 44.0)]):
        _photo(experiment, BASE + i * minute, [_tray(4, {"A3": value})])

    a3 = _growth(TestClient(app), experiment, 4)["cells"]["A3"]

    assert a3["runs"] == [[[_t(BASE), 40.0]], [[_t(BASE + 2 * minute), 44.0]]]
    assert a3["joins"] == []
    assert a3["gaps"] == [[_t(BASE + minute), _t(BASE + minute)]]


MORNING = datetime(2026, 11, 18, 8, 0, tzinfo=timezone.utc)  # 09:00 in the chamber: UTC+1 after 25 October


def _cell_over_time(experiment_id: int, pixels: list[int], cell: str = "B2", start: datetime = MORNING) -> dict:
    """One cell read in photos two minutes apart, with `pixels` grown plant pixels in each (the area
    is 0.1 mm2 a pixel), and its growth curve."""
    for i, px in enumerate(pixels):
        _photo(experiment_id, start + i * timedelta(minutes=2), [_tray(4, {cell: (px, px / 10)})])
    return _growth(TestClient(app), experiment_id, 4)["cells"][cell]


def test_first_green_is_the_first_photo_of_three_in_a_row_with_plant_in_the_cell_labelled_with_its_time_zone(experiment):
    b2 = _cell_over_time(experiment, [0, 0, 50, 80, 120])

    assert b2["first_green"] == {"time": _t(MORNING + timedelta(minutes=4)), "label": "18 Nov 09:04 CET"}
    assert b2["status"] == "green"


def test_a_first_green_in_summer_is_labelled_cest(experiment):
    summer = datetime(2027, 7, 18, 8, 0, tzinfo=timezone.utc)  # 10:00 in the chamber: UTC+2

    c2 = _cell_over_time(experiment, [0, 0, 50, 80, 120], cell="C2", start=summer)

    assert c2["first_green"]["label"] == "18 Jul 10:04 CEST"


def test_one_photo_with_a_few_plant_pixels_that_does_not_continue_is_not_a_first_green(experiment):
    c4 = _cell_over_time(experiment, [0, 3, 0, 0, 40, 60], cell="C4")

    # Plant in the second photo alone, and only two photos with plant at the end: no run of three.
    assert c4["first_green"] is None
    assert c4["status"] == "no green yet"


def test_green_in_the_first_photo_read_is_labelled_green_at_first_reading(experiment):
    d2 = _cell_over_time(experiment, [40, 60, 90, 100], cell="D2")

    assert d2["status"] == "green at first reading"
    assert d2["first_green"]["time"] == _t(MORNING)


def test_the_tag_cell_says_tag_cell_with_no_curve_and_a_cell_never_green_says_no_green_yet(experiment):
    for i in range(3):
        _photo(experiment, MORNING + i * timedelta(minutes=2),
               [_tray(4, {"A1": "tag", "A2": (0, 0.0), "A3": (0, 0.0)})])

    cells = _growth(TestClient(app), experiment, 4)["cells"]

    assert cells["A1"]["status"] == "tag cell"
    assert cells["A1"]["runs"] == [] and cells["A1"]["joins"] == []
    assert cells["A2"]["status"] == "no green yet"
    assert cells["A2"]["first_green"] is None


def test_the_overview_gives_each_trays_total_area_and_cells_with_green_per_photo(experiment):
    photos = [
        (_tray(4, {"A1": "tag", "A2": (10, 1.0), "A3": (0, 0.0)}), _tray(7, {"B1": (5, 0.5), "B2": (5, 0.25)})),
        (_tray(4, {"A1": "tag", "A2": (20, 3.0), "A3": (4, 0.5)}), _tray(7, {"B1": (5, 1.0), "B2": (0, 0.0)})),
        (_tray(4, {"A1": "tag", "A2": (30, 4.0), "A3": (8, 1.5)}), _tray(7, {"B1": (0, 0.0), "B2": (0, 0.0)})),
    ]
    for i, trays in enumerate(photos):
        _photo(experiment, MORNING + i * timedelta(minutes=2), list(trays))
    t = [_t(MORNING + i * timedelta(minutes=2)) for i in range(3)]

    response = TestClient(app).get(f"/api/data/growth/overview?experiment={experiment}")

    assert response.status_code == 200, response.text
    trays = response.json()["trays"]
    assert trays["4"]["cells"] == 2 and trays["7"]["cells"] == 2  # the tag cell is not counted
    assert trays["4"]["has_cells"] and trays["7"]["has_cells"]
    assert trays["4"]["total"]["runs"] == [[[t[0], 1.0], [t[1], 3.5], [t[2], 5.5]]]
    assert trays["4"]["green"]["runs"] == [[[t[0], 1], [t[1], 2], [t[2], 2]]]
    assert trays["7"]["total"]["runs"] == [[[t[0], 0.75], [t[1], 1.0]]]
    assert trays["7"]["total"]["gaps"] == [[t[2], t[2]]]  # no plant in the tray: a gap, never a total of 0
    assert trays["7"]["green"]["runs"] == [[[t[0], 2], [t[1], 1], [t[2], 0]]]


def test_a_tray_with_no_cells_is_marked_so_in_the_overview(experiment):
    _photo(experiment, MORNING, [_tray(4, {}, grown_plant_px=10, grown_area_mm2=5.0)])

    tray = TestClient(app).get(f"/api/data/growth/overview?experiment={experiment}").json()["trays"]["4"]

    assert tray["cells"] == 1 and not tray["has_cells"]  # a 1 x 1 tray counts as one cell, has none


def test_a_photo_where_two_trays_carry_one_tag_is_a_gap_for_that_tray_not_a_point(experiment):
    minute = timedelta(minutes=2)
    _photo(experiment, MORNING, [_tray(4, {"A2": (10, 1.0)})])
    _photo(experiment, MORNING + minute, [_tray(4, {"A2": (10, 1.0)}), _tray(4, {"A2": (90, 9.0)})])
    _photo(experiment, MORNING + 2 * minute, [_tray(4, {"A2": (12, 1.2)})])

    a2 = _growth(TestClient(app), experiment, 4)["cells"]["A2"]

    assert a2["runs"] == [[[_t(MORNING), 1.0]], [[_t(MORNING + 2 * minute), 1.2]]]
    assert a2["gaps"] == [[_t(MORNING + minute), _t(MORNING + minute)]]


def test_a_cell_whose_grown_area_was_not_worked_out_says_so_and_is_not_a_gap(experiment):
    minute = timedelta(minutes=2)
    for i, a3 in enumerate([None, None, (10, 1.0), (12, 1.2)]):
        _photo(experiment, MORNING + i * minute, [_tray(4, {"A2": None, "A3": a3})])

    cells = _growth(TestClient(app), experiment, 4)["cells"]

    assert cells["A2"]["status"] == "not worked out"
    assert cells["A2"]["runs"] == [] and cells["A2"]["gaps"] == []
    assert cells["A3"]["runs"] == [[[_t(MORNING + 2 * minute), 1.0], [_t(MORNING + 3 * minute), 1.2]]]
    assert cells["A3"]["unworked"] == [[_t(MORNING), _t(MORNING + minute)]]
    assert cells["A3"]["gaps"] == []


def test_the_data_page_opens_on_the_growth_tab_with_the_overview_button_only_and_no_scan_of_the_photos(experiment):
    turned_tray_photo(experiment, START, tray_id=4)
    turned_tray_photo(experiment, START + timedelta(minutes=1), tray_id=7)

    page = TestClient(app).get(f"/data?experiment={experiment}&tab=growth").text

    assert '<div data-tab-panel="growth">' in page
    assert '<div data-tab-panel="timelapse" hidden>' in page
    # The picker starts with the overview of every tray. The tray buttons come from the overview
    # answer, not from a scan of every photo when the page opens (#613).
    growth_tray = page[page.index('id="gr-tray"'):]
    growth_tray = growth_tray[:growth_tray.index("</div>")]
    assert 'data-value="all"' in growth_tray and 'data-value="7"' not in growth_tray and 'data-value="4"' not in growth_tray


def test_growth_of_an_unknown_experiment_or_tray_is_not_found(experiment):
    turned_tray_photo(experiment, START, tray_id=4)
    client = TestClient(app)

    assert client.get(f"/api/data/growth?experiment={experiment}&tray=4").status_code == 200
    assert client.get(f"/api/data/growth?experiment={experiment}&tray=99").status_code == 404
    assert client.get("/api/data/growth?experiment=9999&tray=4").status_code == 404
    assert client.get("/api/data/growth/overview?experiment=9999").status_code == 404


def test_readings_with_leaves_over_other_cells_are_their_own_pieces_apart_from_the_solid_curve(experiment):
    over = {"grown_over_other_cells": True}
    minute = timedelta(minutes=2)
    for i, value in enumerate([(10, 1.0), (20, 2.0, over), (25, 2.5, over), (30, 3.0)]):
        _photo(experiment, MORNING + i * minute, [_tray(4, {"B2": value})])

    b2 = _growth(TestClient(app), experiment, 4)["cells"]["B2"]

    assert b2["runs"] == [[[_t(MORNING), 1.0]], [[_t(MORNING + 3 * minute), 3.0]]]
    assert b2["over_runs"] == [[[_t(MORNING + minute), 2.0], [_t(MORNING + 2 * minute), 2.5]]]
    assert b2["joins"] == []


def test_a_cell_where_grown_area_is_far_above_the_fixed_cutoff_is_counted_for_a_written_note(experiment):
    minute = timedelta(minutes=2)
    # Grown 600 mm2 against fixed 20 mm2: more than 5 times and 100 mm2 more (an empty dark pot).
    pot = {"plant_px": 5, "area_mm2": 20.0}
    for i, value in enumerate([(10, 150.0, {"plant_px": 5, "area_mm2": 100.0}), (60, 600.0, pot), (62, 620.0, pot)]):
        _photo(experiment, MORNING + i * minute, [_tray(4, {"C3": value})])

    c3 = _growth(TestClient(app), experiment, 4)["cells"]["C3"]

    assert c3["flagged_photos"] == 2
    assert len(c3["runs"][0]) == 3  # still drawn: the page warns, it does not hide


def test_a_tray_whose_names_may_be_swapped_and_shared_tag_photos_are_counted_for_written_notes(experiment):
    minute = timedelta(minutes=2)
    turned = {"warnings": ["tag turned on tray"]}
    _photo(experiment, MORNING, [_tray(4, {"A2": (10, 1.0)})])
    _photo(experiment, MORNING + minute, [_tray(4, {"A2": (10, 1.0)}, **turned)])
    _photo(experiment, MORNING + 2 * minute, [_tray(4, {"A2": (10, 1.0)}), _tray(4, {"A2": (10, 1.0)})])
    _photo(experiment, MORNING + 3 * minute, [_tray(4, {"A2": (10, 1.0)}, **turned)])

    notes = _growth(TestClient(app), experiment, 4)["notes"]

    assert notes["names_unsure_since"] == {"time": _t(MORNING + minute), "label": "18 Nov 09:02 CET"}
    assert notes["shared_tag_photos"] == 1


def test_a_tray_whose_soil_reads_hidden_under_mats_is_marked_from_that_photo_for_a_written_note(experiment):
    """#653: the Growth tab only knew names_unsure_since, so a mat-caused area drop could be read
    as plant loss (the harm #424 exists to prevent)."""
    from npec_rig import segmentation

    minute = timedelta(minutes=2)
    _photo(experiment, MORNING, [_tray(4, {"A2": (10, 1.0)}), _tray(7, {"A2": (10, 1.0)})])
    _photo(experiment, MORNING + minute, [_tray(4, {"A2": (8, 0.8)}, warnings=[segmentation.SOIL_HIDDEN],
                                                 grown_blue_coverage=0.9),
                                           _tray(7, {"A2": (10, 1.0)})])
    _photo(experiment, MORNING + 2 * minute, [_tray(4, {"A2": (8, 0.8)}), _tray(7, {"A2": (10, 1.0)})])

    assert _growth(TestClient(app), experiment, 4)["notes"]["mats_since"] == {
        "time": _t(MORNING + minute), "label": "18 Nov 09:02 CET"}
    assert _growth(TestClient(app), experiment, 7)["notes"]["mats_since"] is None


@pytest.fixture(autouse=True)
def _growth_state_of_this_test():
    """No test reads numbers, a running build or a failure left by another. The tests about the hour
    set it themselves. A build thread still running when a test ends is waited for, so it never
    reads the next test's database."""
    from npec_rig.routes import data

    for state in (data._growth_kept, data._growth_running, data._growth_failed):
        state.clear()
    yield
    for running in list(data._growth_running.values()):
        running["thread"].join(30)
        assert not running["thread"].is_alive(), "a growth build was still running 30 s after its test ended"


def _later_photo_after_a_first_request(experiment) -> tuple[TestClient, dict, datetime]:
    _photo(experiment, MORNING, [_tray(4, {"A2": (10, 1.0)})])
    client = TestClient(app)
    first = _growth(client, experiment, 4)
    assert first["cells"]["A2"]["runs"] == [[[_t(MORNING), 1.0]]]
    later = datetime.now(timezone.utc) + timedelta(hours=1)  # taken after the numbers were made
    _photo(experiment, later, [_tray(4, {"A2": (12, 1.5)})])
    return client, first, later


def test_the_numbers_are_kept_for_an_hour_so_a_new_photo_does_not_change_them(experiment, monkeypatch):
    from npec_rig.routes import data

    monkeypatch.setattr(data, "GROWTH_KEPT_S", 3600.0)
    client, first, _ = _later_photo_after_a_first_request(experiment)

    again = _growth(client, experiment, 4)

    assert again["built_at"] == first["built_at"]
    assert again["built_label"].endswith(("CET", "CEST"))  # when it was made, in the chamber's zone
    assert again["cells"]["A2"]["runs"] == [[[_t(MORNING), 1.0]]]  # the old numbers


def test_after_the_hour_the_next_request_makes_the_numbers_again(experiment, monkeypatch):
    from npec_rig.routes import data

    monkeypatch.setattr(data, "GROWTH_KEPT_S", 3600.0)
    client, first, later = _later_photo_after_a_first_request(experiment)
    monkeypatch.setattr(data, "GROWTH_KEPT_S", 0.0)  # the hour has passed
    assert RawClient.get(client, f"/api/data/growth?experiment={experiment}&tray=4").status_code == 202  # making them again
    monkeypatch.setattr(data, "GROWTH_KEPT_S", 3600.0)  # the new numbers are good for an hour again

    again = _growth(client, experiment, 4)

    assert again["built_at"] > first["built_at"]
    assert again["cells"]["A2"]["runs"] == [[[_t(MORNING), 1.0], [_t(later), 1.5]]]


def test_refresh_makes_the_numbers_again_at_once_and_says_when(experiment, monkeypatch):
    from npec_rig.routes import data

    monkeypatch.setattr(data, "GROWTH_KEPT_S", 3600.0)
    client, first, later = _later_photo_after_a_first_request(experiment)

    refreshed = client.post(f"/api/data/growth/refresh?experiment={experiment}")

    # The numbers are made in the background: the answer is 202 with a percent, not the new numbers.
    assert refreshed.status_code == 202, refreshed.text
    assert refreshed.json()["making"] is True and 0 <= refreshed.json()["percent"] < 100
    again = _growth(client, experiment, 4)
    assert again["built_at"] > first["built_at"]
    assert again["cells"]["A2"]["runs"] == [[[_t(MORNING), 1.0], [_t(later), 1.5]]]
    assert _growth(client, experiment, 4)["built_at"] == again["built_at"]


def test_refresh_of_an_unknown_experiment_is_not_found():
    assert TestClient(app).post("/api/data/growth/refresh?experiment=9999").status_code == 404


@pytest.mark.parametrize("status", ["no trays found", "placement failed"])
def test_a_lit_photo_that_was_not_read_into_trays_is_a_gap_the_curve_is_not_joined_across(experiment, status):
    minute = timedelta(minutes=2)
    _photo(experiment, MORNING, [_tray(4, {"A2": (10, 1.0)})])
    _photo(experiment, MORNING + minute, status=status)
    _photo(experiment, MORNING + 2 * minute, [_tray(4, {"A2": (12, 1.2)})])

    a2 = _growth(TestClient(app), experiment, 4)["cells"]["A2"]

    assert a2["runs"] == [[[_t(MORNING), 1.0]], [[_t(MORNING + 2 * minute), 1.2]]]
    assert a2["joins"] == []
    assert a2["gaps"] == [[_t(MORNING + minute), _t(MORNING + minute)]]


def test_first_green_ignores_readings_with_leaves_over_other_cells(experiment):
    over = {"grown_over_other_cells": True}
    minute = timedelta(minutes=2)
    # Three photos in a row with plant, but the first two read leaves of other cells over this one.
    for i, value in enumerate([(10, 1.0, over), (12, 1.2, over), (14, 1.4), (0, 0.0), (16, 1.6)]):
        _photo(experiment, MORNING + i * minute, [_tray(4, {"B2": value})])

    b2 = _growth(TestClient(app), experiment, 4)["cells"]["B2"]

    assert b2["first_green"] is None
    assert b2["status"] == "no green yet"


def test_a_trays_warnings_are_counted_in_its_notes_and_in_the_overview(experiment):
    minute = timedelta(minutes=2)
    far = {"plant_px": 5, "area_mm2": 20.0}  # grown 600 mm2 against fixed 20: far above
    over = {"grown_over_other_cells": True}
    photos = [
        ([_tray(4, {"A2": (10, 1.0)})], None),
        ([_tray(4, {"A2": (10, 1.0)}, warnings=["fewer tags than trays"])], None),
        ([_tray(4, {"A2": (10, 1.0)}, warnings=["partly outside the photo"])], None),
        ([_tray(4, {"A2": (10, 1.0)})], "idle"),  # auto exposure off: lights off cannot be told
        ([_tray(4, {"A2": (60, 600.0, far)})], None),
        ([_tray(4, {"A2": (12, 1.2, over)})], None),
    ]
    for i, (trays, ae_state) in enumerate(photos):
        _photo(experiment, MORNING + i * minute, trays, ae_state=ae_state)
    client = TestClient(app)

    notes = _growth(client, experiment, 4)["notes"]
    card = client.get(f"/api/data/growth/overview?experiment={experiment}").json()["trays"]["4"]["notes"]

    for found in (notes, card):
        assert found["suspect_photos"] == 1 and found["outside_photos"] == 1 and found["unchecked_photos"] == 1
        assert found["flagged_photos"] == 1 and found["over_photos"] == 1


def test_the_overview_gives_each_trays_latest_reading_even_when_no_plant_was_seen_in_it(experiment):
    minute = timedelta(minutes=2)
    _photo(experiment, MORNING, [_tray(4, {"A2": (10, 1.0)}), _tray(7, {"B1": (10, 0.75)})])
    _photo(experiment, MORNING + minute, [_tray(4, {"A2": (0, 0.0)}), _tray(7, {"B1": (12, 1.5)})])

    trays = TestClient(app).get(f"/api/data/growth/overview?experiment={experiment}").json()["trays"]

    assert trays["4"]["last"] == {"time": _t(MORNING + minute), "label": "18 Nov 09:02 CET", "total": 0}  # not the older 1.0
    assert trays["7"]["last"] == {"time": _t(MORNING + minute), "label": "18 Nov 09:02 CET", "total": 1.5}


def test_the_overview_lists_every_tray_read_in_the_experiment_not_only_those_in_the_latest_photos(experiment):
    _photo(experiment, MORNING, [_tray(4, {"A2": (10, 1.0)}), _tray(7, {})])
    for i in range(1, 202):  # the latest 201 photos have no trays in them
        _photo(experiment, MORNING + timedelta(minutes=i), status="no trays found")

    overview = TestClient(app).get(f"/api/data/growth/overview?experiment={experiment}").json()

    assert list(overview["trays"]) == ["4", "7"]


def test_the_time_lapse_lists_a_tray_harvested_early_and_trays_of_an_experiment_that_ended_in_the_dark(experiment):
    # #639, #624: tray 7 is read only in the first photo (harvested), tray 4 in the first two, and the
    # experiment ends with 201 dark photos with no trays read, as experiment 18 did.
    _photo(experiment, MORNING, [_tray(4, {}), _tray(7, {})])
    _photo(experiment, MORNING + timedelta(minutes=1), [_tray(4, {})])
    for i in range(2, 203):
        _photo(experiment, MORNING + timedelta(minutes=i), status="no trays found")

    page = TestClient(app).get(f"/data?experiment={experiment}").text

    for option in ('["4", "Tray 4", ""]', '["7", "Tray 7", ""]', '["all", "All trays"'):
        assert option in page


def test_the_time_lapse_of_an_experiment_with_no_tray_read_in_any_photo_says_so(experiment):
    for i in range(3):
        _photo(experiment, MORNING + timedelta(minutes=i), status="no trays found")

    page = TestClient(app).get(f"/data?experiment={experiment}").text

    assert "No tray has been found in this experiment.</p>" in page


# --- The build reads one tray at a time, a window of photos at a time (#613) ----------------------
# With a window of 2 photos the readings arrive in many short reads, so every series, gap and first
# green below crosses a window edge. The expected values are worked by hand, as for a long window.


@pytest.fixture
def two_photo_windows(monkeypatch):
    from npec_rig.routes import data

    monkeypatch.setattr(data, "GROWTH_WINDOW_PHOTOS", 2)


def test_dark_photos_between_lit_ones_still_split_and_join_a_curve_when_the_readings_come_in_windows(experiment, two_photo_windows):
    # Photos 0 to 7, an hour apart: lit, lit, dark, lit, lit, dark, dark, lit. Windows: [0 1] [2 3] [4 5] [6 7].
    hour = timedelta(hours=1)
    values = [(1, 50.0), (1, 60.0), None, (1, 70.0), (1, 75.0), None, None, (1, 90.0)]
    for i, value in enumerate(values):
        if value is None:
            _photo(experiment, BASE + i * hour, exclusion="lights off", status="no trays found")
        else:
            _photo(experiment, BASE + i * hour, [_tray(4, {"A2": value})])

    growth = _growth(TestClient(app), experiment, 4)
    a2 = growth["cells"]["A2"]

    t = [_t(BASE + i * hour) for i in range(8)]
    assert a2["runs"] == [[[t[0], 50.0], [t[1], 60.0]], [[t[3], 70.0], [t[4], 75.0]], [[t[7], 90.0]]]
    assert a2["joins"] == [[[t[1], 60.0], [t[3], 70.0]], [[t[4], 75.0], [t[7], 90.0]]]
    assert a2["gaps"] == [] and a2["status"] == "green at first reading"
    assert growth["span"] == [t[0], t[7]]


def test_a_first_green_run_that_crosses_a_window_edge_is_found_at_its_first_photo(experiment, two_photo_windows):
    # Photos 0 to 6, two minutes apart; plant from photo 4 on. Windows [0 1] [2 3] [4 5] [6]: the three
    # in a row (4, 5, 6) cross the edge between 5 and 6, and the first of them is photo 4.
    b2 = _cell_over_time(experiment, [0, 0, 0, 0, 50, 80, 120])

    assert b2["first_green"] == {"time": _t(MORNING + 8 * timedelta(minutes=1)), "label": "18 Nov 09:08 CET"}
    assert b2["status"] == "green"


def test_a_run_of_gaps_that_crosses_window_edges_is_one_gap(experiment, two_photo_windows):
    # Photos 0 to 5, two minutes apart, 0.1 mm2 a pixel: plant, then no plant in 1, 2 and 3 (windows [0 1] [2 3] [4 5]).
    a3 = _cell_over_time(experiment, [100, 0, 0, 0, 120, 130], cell="A3")

    minute = timedelta(minutes=2)
    assert a3["gaps"] == [[_t(MORNING + minute), _t(MORNING + 3 * minute)]]
    assert a3["runs"] == [[[_t(MORNING), 10.0]], [[_t(MORNING + 4 * minute), 12.0], [_t(MORNING + 5 * minute), 13.0]]]


def test_a_tray_missing_from_lit_photos_across_window_edges_is_a_gap_for_the_photos_it_missed(experiment, two_photo_windows):
    # Tray 7 is in all of photos 0 to 5; tray 4 is out of photos 2 and 3 (a window of its own).
    minute = timedelta(minutes=2)
    for i in range(6):
        trays = [_tray(7, {"A2": (10, 1.0)})] + ([] if i in (2, 3) else [_tray(4, {"A2": (10 + i, 1.0 + i)})])
        _photo(experiment, MORNING + i * minute, trays)

    a2 = _growth(TestClient(app), experiment, 4)["cells"]["A2"]

    assert a2["runs"] == [[[_t(MORNING), 1.0], [_t(MORNING + minute), 2.0]],
                          [[_t(MORNING + 4 * minute), 5.0], [_t(MORNING + 5 * minute), 6.0]]]
    assert a2["gaps"] == [[_t(MORNING + 2 * minute), _t(MORNING + 3 * minute)]]


# --- The numbers are made in the background, with a percent (#613) ---------------------------------


@pytest.fixture
def slow_build(monkeypatch):
    """Windows of 2 photos and a pause after each window and each tray written, so a build lasts long
    enough to be asked about: the tests wait until they see it, never for a fixed time."""
    from npec_rig.routes import data

    monkeypatch.setattr(data, "GROWTH_WINDOW_PHOTOS", 2)
    monkeypatch.setattr(data, "GROWTH_WINDOW_DELAY_S", 0.3)


def _six_lit_photos(experiment, trays: tuple[int, ...] = (4,), start: datetime = MORNING) -> None:
    for i in range(6):
        _photo(experiment, start + i * timedelta(minutes=2), [_tray(t, {"A2": (10 + i, 1.0 + i)}) for t in trays])


def _until_done(client: RawClient, url: str, seen: list) -> dict:
    """Ask again every 50 ms until the answer is not 202; each 202 answer is added to `seen`."""
    deadline = time.monotonic() + 60
    while time.monotonic() < deadline:
        response = client.get(url)
        if response.status_code != 202:
            return response
        seen.append(response.json())
        time.sleep(0.05)
    raise AssertionError("the build did not finish")


def _until_seen(client: RawClient, url: str, seen: list, wanted) -> None:
    """Ask again every 50 ms until a 202 answer is one `wanted` accepts (it is added to `seen`, as are the
    answers before it). The build is held by the pause after each window, so it is still running."""
    deadline = time.monotonic() + 60
    while time.monotonic() < deadline:
        response = client.get(url)
        assert response.status_code == 202, f"the build ended before the answer wanted was seen: {response.text[:200]}"
        seen.append(response.json())
        if wanted(seen[-1]):
            return
        time.sleep(0.05)
    raise AssertionError("the answer wanted never came")


def test_while_the_numbers_are_made_the_routes_answer_202_with_a_percent_between_0_and_100_then_the_numbers(experiment, slow_build):
    _six_lit_photos(experiment)
    client = RawClient(app)
    url = f"/api/data/growth/overview?experiment={experiment}"
    first = client.get(url)

    assert first.status_code == 202 and first.json()["making"] is True
    seen = [first.json()]
    _until_seen(client, url, seen, lambda answer: 0 < answer["percent"] < 100)
    done = _until_done(client, url, seen)

    assert done.status_code == 200
    assert all(answer["percent"] < 100 for answer in seen)
    # The numbers are the hand-worked ones: tray 4's total area of its one cell in 6 photos.
    assert done.json()["photos"] == 6 and list(done.json()["trays"]) == ["4"]
    assert done.json()["trays"]["4"]["last"]["total"] == 6.0
    # A reload, a tray route and another client all see the finished numbers.
    assert RawClient(app).get(f"/api/data/growth?experiment={experiment}&tray=4").json()["cells"]["A2"]["runs"] == [
        [[_t(MORNING + i * timedelta(minutes=2)), 1.0 + i] for i in range(6)]]


def test_the_percent_with_several_trays_stays_between_0_and_99_and_never_goes_down(experiment, slow_build):
    from npec_rig.routes import data

    _six_lit_photos(experiment, trays=(4, 7, 9))
    client = RawClient(app)
    url = f"/api/data/growth/overview?experiment={experiment}"
    seen: list = []

    done = _until_done(client, url, seen)

    percents = [answer["percent"] for answer in seen]
    assert len(percents) > 4 and all(0 <= p <= 99 for p in percents) and percents == sorted(percents)
    assert done.status_code == 200 and list(done.json()["trays"]) == ["4", "7", "9"]
    assert data._growth_running == {}


def test_a_request_while_the_numbers_are_made_does_not_start_a_second_build(experiment, slow_build):
    from npec_rig.routes import data

    _six_lit_photos(experiment)
    client = RawClient(app)
    overview = f"/api/data/growth/overview?experiment={experiment}"
    tray = f"/api/data/growth?experiment={experiment}&tray=4"

    assert client.get(overview).status_code == 202
    assert client.get(tray).status_code == 202  # the tray route joins the build, it does not start another
    # No photo is newer than this build, so a refresh joins it too.
    assert client.post(f"/api/data/growth/refresh?experiment={experiment}").status_code == 202
    built_at = _until_done(client, overview, []).json()["built_at"]

    # Nothing is running or waiting to run: the one build was all there was.
    assert data._growth_running == {}
    again = client.get(overview)
    assert again.status_code == 200 and again.json()["built_at"] == built_at


def test_a_refresh_while_a_build_runs_that_began_before_the_newest_photo_makes_one_more_build_after_it(experiment, slow_build):
    _six_lit_photos(experiment)
    client = RawClient(app)
    overview = f"/api/data/growth/overview?experiment={experiment}"
    seen: list = []
    assert client.get(overview).status_code == 202
    # A photo taken after that build began: the build cannot have it.
    _photo(experiment, datetime.now(timezone.utc) + timedelta(hours=1), [_tray(4, {"A2": (30, 3.0)})])

    refreshed = client.post(f"/api/data/growth/refresh?experiment={experiment}")
    done = _until_done(client, overview, seen)

    assert refreshed.status_code == 202 and refreshed.json()["making"] is True
    assert done.status_code == 200 and done.json()["photos"] == 7  # the one more build saw the new photo
    assert all(answer["percent"] < 100 for answer in seen)
    # The percent started again for the second build: it fell at some point.
    percents = [answer["percent"] for answer in seen]
    assert any(later < earlier for earlier, later in zip(percents, percents[1:]))


def test_two_experiments_asked_at_once_are_built_one_after_the_other(experiment, slow_build):
    other = database.create_experiment(uuid="u-613-other", created_at=START.isoformat())["id"]  # not started: only its photos matter
    _six_lit_photos(experiment)
    _six_lit_photos(other, start=MORNING + timedelta(days=1))
    client = RawClient(app)
    first_url = f"/api/data/growth/overview?experiment={experiment}"
    second_url = f"/api/data/growth/overview?experiment={other}"
    answers = {}

    assert client.get(first_url).status_code == 202
    second = client.get(second_url)
    assert second.status_code == 202 and second.json()["percent"] == 0 and second.json()["waiting"] is True
    deadline = time.monotonic() + 60
    while len(answers) < 2 and time.monotonic() < deadline:
        # The second is asked first: if the first is still running when it is asked after, it was running
        # when the second was asked, so the second can only have been waiting.
        second = client.get(second_url)
        first = client.get(first_url)
        if first.status_code == 202 and second.status_code == 202:
            assert second.json()["percent"] == 0 and second.json()["waiting"] is True
        for name, response in (("first", first), ("second", second)):
            if response.status_code == 200:
                answers[name] = response.json()
        time.sleep(0.05)

    assert set(answers) == {"first", "second"}
    assert answers["first"]["built_at"] < answers["second"]["built_at"]


def test_a_refresh_with_new_photos_answers_202_with_a_percent_and_the_page_asks_again_until_the_new_numbers(experiment, slow_build, monkeypatch):
    from npec_rig.routes import data

    monkeypatch.setattr(data, "GROWTH_KEPT_S", 3600.0)
    _photo(experiment, MORNING, [_tray(4, {"A2": (10, 1.0)})])
    client = RawClient(app)
    overview = f"/api/data/growth/overview?experiment={experiment}"
    first = _until_done(client, overview, []).json()
    _photo(experiment, datetime.now(timezone.utc) + timedelta(hours=1), [_tray(4, {"A2": (12, 1.5)})])

    refreshed = client.post(f"/api/data/growth/refresh?experiment={experiment}")

    assert refreshed.status_code == 202 and refreshed.json()["making"] is True
    again = _until_done(client, overview, [])
    assert again.status_code == 200 and again.json()["built_at"] > first["built_at"]


def _break_stored_warnings(value: str) -> None:
    """A stored reading the build cannot make sense of ('not json'), or good again ('[]'): direct SQL on
    the test's database, so the build fails for a real reason and no function is replaced."""
    import sqlite3

    from npec_rig import settings

    with sqlite3.connect(settings.db_path()) as conn:
        conn.execute("UPDATE tray_reading SET warnings = ?", (value,))


# --- Numbers of a stopped experiment do not expire (Aaron, 2026-12-01) -----------------------------
# The hour applies while the experiment runs, or while a lit photo has not been read yet. A stopped
# experiment with every photo read keeps its numbers until the app restarts. GROWTH_KEPT_S 0 stands for
# "the hour has passed".


def _stopped(experiment) -> None:
    database.stop_experiment(experiment, now=(START + timedelta(minutes=1)).isoformat())


def _built_at_within_the_hour(client: RawClient, experiment: int, monkeypatch) -> float:
    """The numbers made, asked for under a long hour so a running experiment's do not expire meanwhile."""
    from npec_rig.routes import data

    monkeypatch.setattr(data, "GROWTH_KEPT_S", 3600.0)
    return _until_done(client, f"/api/data/growth/overview?experiment={experiment}", []).json()["built_at"]


def test_a_stopped_experiment_with_every_photo_read_keeps_its_numbers_after_the_hour(experiment, monkeypatch):
    from npec_rig.routes import data

    _photo(experiment, MORNING, [_tray(4, {"A2": (10, 1.0)})])
    _photo(experiment, MORNING + timedelta(hours=1), exclusion="lights off", status="no trays found")  # read: no trays in it
    _stopped(experiment)
    client = RawClient(app)
    built_at = _built_at_within_the_hour(client, experiment, monkeypatch)

    monkeypatch.setattr(data, "GROWTH_KEPT_S", 0.0)  # the hour has passed

    again = client.get(f"/api/data/growth/overview?experiment={experiment}")
    assert again.status_code == 200 and again.json()["built_at"] == built_at  # no 202, no new build
    assert client.get(f"/api/data/growth?experiment={experiment}&tray=4").json()["built_at"] == built_at


def test_a_running_experiment_still_makes_its_numbers_again_after_the_hour(experiment, monkeypatch):
    from npec_rig.routes import data

    _photo(experiment, MORNING, [_tray(4, {"A2": (10, 1.0)})])
    client = RawClient(app)
    _built_at_within_the_hour(client, experiment, monkeypatch)

    monkeypatch.setattr(data, "GROWTH_KEPT_S", 0.0)

    assert client.get(f"/api/data/growth/overview?experiment={experiment}").status_code == 202


def test_a_stopped_experiment_with_a_photo_not_read_yet_expires_until_that_photo_is_read(experiment, monkeypatch):
    from npec_rig.routes import data

    _photo(experiment, MORNING, [_tray(4, {"A2": (10, 1.0)})])
    later = MORNING + timedelta(minutes=2)
    unread = database.record_capture(  # a lit photo (no exclusion) whose trays have not been read
        taken_at=later.isoformat(), path="rig/unread", purpose="capture", experiment_id=experiment, calibration=None,
        validation=None, lens_position=None, focus_locked_at=None, exposure_us=None, analogue_gain=None, flags=[])
    _stopped(experiment)
    client = RawClient(app)
    overview = f"/api/data/growth/overview?experiment={experiment}"
    first = _built_at_within_the_hour(client, experiment, monkeypatch)

    monkeypatch.setattr(data, "GROWTH_KEPT_S", 0.0)  # the hour has passed
    assert client.get(overview).status_code == 202  # a photo is still to be read: the numbers expire
    monkeypatch.setattr(data, "GROWTH_KEPT_S", 3600.0)
    assert _until_done(client, overview, []).json()["built_at"] > first

    # The photo is read now. One more build sees that, and from then on the numbers do not expire.
    database.record_tray_readings(unread, read_at=later.isoformat(), status="read", trays=[_tray(4, {"A2": (12, 1.2)})])
    monkeypatch.setattr(data, "GROWTH_KEPT_S", 0.0)
    assert client.get(overview).status_code == 202  # the numbers made before still had a photo unread
    done = _until_done(client, overview, [])
    assert done.status_code == 200 and done.json()["trays"]["4"]["last"]["time"] == _t(later)
    again = client.get(overview)
    assert again.status_code == 200 and again.json()["built_at"] == done.json()["built_at"]


def test_numbers_made_while_the_experiment_was_stopped_expire_again_once_it_runs_again(experiment, monkeypatch):
    from npec_rig.routes import data

    _photo(experiment, MORNING, [_tray(4, {"A2": (10, 1.0)})])
    _stopped(experiment)
    client = RawClient(app)
    overview = f"/api/data/growth/overview?experiment={experiment}"
    _built_at_within_the_hour(client, experiment, monkeypatch)
    monkeypatch.setattr(data, "GROWTH_KEPT_S", 0.0)
    assert client.get(overview).status_code == 200  # stopped: kept

    database.start_experiment(experiment, now=(START + timedelta(minutes=5)).isoformat())  # a period is open again

    assert client.get(overview).status_code == 202  # running: the hour rule, from when they were built


def test_a_build_that_fails_is_not_kept_and_the_routes_say_why_in_plain_words_until_a_refresh_tries_again(experiment):
    from npec_rig.routes import data

    _photo(experiment, MORNING, [_tray(4, {"A2": (10, 1.0)})])
    _break_stored_warnings("not json")
    client = RawClient(app)
    overview = f"/api/data/growth/overview?experiment={experiment}"

    failed = _until_done(client, overview, [])

    assert failed.status_code == 200
    # A short plain reason: the exception's own text is for the log, not the page.
    assert failed.json() == {"making": False, "failed": "The plots could not be made."}
    assert data._growth_running == {}  # the build that died left nothing running
    assert client.get(f"/api/data/growth?experiment={experiment}&tray=4").json()["making"] is False
    assert client.get(overview).json() == failed.json()  # a reload sees it too
    _break_stored_warnings("[]")
    refreshed = client.post(f"/api/data/growth/refresh?experiment={experiment}")
    assert refreshed.status_code == 202
    assert _until_done(client, overview, []).json()["photos"] == 1


def test_a_failure_is_forgotten_after_the_hour_so_one_busy_moment_does_not_stick(experiment, monkeypatch):
    from npec_rig.routes import data

    monkeypatch.setattr(data, "GROWTH_KEPT_S", 3600.0)
    _photo(experiment, MORNING, [_tray(4, {"A2": (10, 1.0)})])
    _break_stored_warnings("not json")
    client = RawClient(app)
    overview = f"/api/data/growth/overview?experiment={experiment}"
    assert _until_done(client, overview, []).json()["making"] is False
    _break_stored_warnings("[]")  # the cause has passed
    assert client.get(overview).json()["making"] is False  # but within the hour the failure is still answered

    monkeypatch.setattr(data, "GROWTH_KEPT_S", 0.0)  # the hour has passed
    assert client.get(overview).status_code == 202  # a new build began
    monkeypatch.setattr(data, "GROWTH_KEPT_S", 3600.0)

    assert _until_done(client, overview, []).json()["photos"] == 1


def test_a_cell_with_plant_pixels_and_no_area_is_not_worked_out_never_a_number_or_a_nan(experiment):
    import sqlite3

    from npec_rig import settings

    _photo(experiment, MORNING, [_tray(4, {"A2": (10, 1.0), "A3": (20, 2.0)})])
    with sqlite3.connect(settings.db_path()) as conn:
        conn.execute("UPDATE cell_reading SET grown_area_mm2 = NULL WHERE cell = 'A2'")  # px 10, no area
    client = RawClient(app)

    overview = TestClient(app).get(f"/api/data/growth/overview?experiment={experiment}")
    tray = TestClient(app).get(f"/api/data/growth?experiment={experiment}&tray=4")

    assert "NaN" not in tray.text and "NaN" not in overview.text
    a2, a3 = tray.json()["cells"]["A2"], tray.json()["cells"]["A3"]
    assert a2["status"] == "not worked out" and a2["unworked"] == [[_t(MORNING), _t(MORNING)]] and a2["runs"] == []
    assert a3["runs"] == [[[_t(MORNING), 2.0]]]
    # The tray's total needs every cell worked out: it is not worked out, not the sum of the others.
    assert overview.json()["trays"]["4"]["total"]["unworked"] == [[_t(MORNING), _t(MORNING)]]
    assert tray.json()["tray_top"] == 2  # the largest area drawn: A3's 2.0 (power 1, 2 x 1 = 2)


def test_shared_tag_and_auto_exposure_off_photos_are_counted_when_they_straddle_a_window_edge(experiment, two_photo_windows):
    # Photos 0 to 3, two minutes apart. Windows [0 1] [2 3]. Tray 4's tag is carried twice in photo 1 (the last
    # of its window) and auto exposure is off in photo 2 (the first of the next): one photo of each.
    minute = timedelta(minutes=2)
    _photo(experiment, MORNING, [_tray(4, {"A2": (10, 1.0)}), _tray(7, {"A2": (10, 1.0)})])
    _photo(experiment, MORNING + minute, [_tray(4, {"A2": (11, 1.1)}), _tray(4, {"A2": (90, 9.0)}), _tray(7, {"A2": (11, 1.1)})])
    _photo(experiment, MORNING + 2 * minute, [_tray(4, {"A2": (12, 1.2)}), _tray(7, {"A2": (12, 1.2)})], ae_state="idle")
    _photo(experiment, MORNING + 3 * minute, [_tray(4, {"A2": (13, 1.3)}), _tray(7, {"A2": (13, 1.3)})])
    client = TestClient(app)

    four = _growth(client, experiment, 4)
    seven = _growth(client, experiment, 7)

    assert (four["notes"]["shared_tag_photos"], four["notes"]["unchecked_photos"]) == (1, 1)
    assert (seven["notes"]["shared_tag_photos"], seven["notes"]["unchecked_photos"]) == (0, 1)
    # Photo 1 is a gap for tray 4 and a point for tray 7.
    assert four["cells"]["A2"]["gaps"] == [[_t(MORNING + minute), _t(MORNING + minute)]]
    assert len(seven["cells"]["A2"]["runs"][0]) == 4


def test_each_cell_has_its_own_top_and_the_tray_the_top_of_its_largest_cell(experiment):
    # Tops are the largest value rounded up to the next of 1, 1.5, 2, 2.5, 3, 4, 5, 6, 8 or 10 times a
    # power of 10. Huge cell A2, 1234.5 mm2: power 1000, 1.5 x 1000 = 1500 is the first step at or above it.
    # Small cell A3, 12.3 mm2: power 10, 1.5 x 10 = 15 is the first step at or above it. The tray's top
    # is its largest cell's: 1500. On tray 7, B1 at 420 (power 100: 5 x 100 = 500) and B2 at 300 (3 x 100 = 300,
    # on a step, so it stays) give a tray top of 500.
    _photo(experiment, MORNING, [_tray(4, {"A1": "tag", "A2": (10, 1234.5), "A3": (10, 12.3)}),
                                 _tray(7, {"B1": (10, 420.0), "B2": (10, 300.0)})])
    client = TestClient(app)

    tray4, tray7 = _growth(client, experiment, 4), _growth(client, experiment, 7)

    assert (tray4["cells"]["A2"]["top"], tray4["cells"]["A3"]["top"], tray4["tray_top"]) == (1500, 15, 1500)
    assert (tray7["cells"]["B1"]["top"], tray7["cells"]["B2"]["top"], tray7["tray_top"]) == (500, 300, 500)
    # The tops of the whole experiment are gone: no plot is drawn on another tray's axis.
    assert "tops" not in tray4 and "tops" not in client.get(f"/api/data/growth/overview?experiment={experiment}").json()


def test_the_overview_has_one_top_for_every_tray_total_the_largest_total_rounded_up(experiment):
    # Tray 4's one cell is 800 mm2 (power 100: 8 x 100 = 800, on a step) and tray 7's is 3000 mm2 (power 1000:
    # 3 x 1000 = 3000, on a step). The totals are those areas (one cell each), so the overview's top is the
    # larger, 3000, and tray 4's own tray top stays 800.
    _photo(experiment, MORNING, [_tray(4, {"A2": (10, 800.0)}), _tray(7, {"A2": (10, 3000.0)})])
    client = TestClient(app)

    overview = client.get(f"/api/data/growth/overview?experiment={experiment}").json()

    assert overview["total_top"] == 3000
    assert (_growth(client, experiment, 4)["tray_top"], _growth(client, experiment, 7)["tray_top"]) == (800, 3000)


def test_an_experiment_with_no_photos_gets_an_empty_answer_not_an_error(experiment):
    client = TestClient(app)

    overview = client.get(f"/api/data/growth/overview?experiment={experiment}")

    assert overview.status_code == 200, overview.text
    assert overview.json()["trays"] == {} and overview.json()["photos"] == 0
    assert client.post(f"/api/data/growth/refresh?experiment={experiment}").status_code == 200


def test_a_missing_experiment_is_not_found_in_plain_words(experiment):
    missing = TestClient(app).get("/api/data/growth/overview?experiment=9999")

    assert missing.status_code == 404
    assert "9999" in missing.json()["detail"] and "LookupError" not in missing.json()["detail"]


def test_refresh_does_nothing_when_no_photo_is_newer_than_the_numbers_and_rebuilds_when_one_is(experiment, monkeypatch):
    from npec_rig.routes import data

    monkeypatch.setattr(data, "GROWTH_KEPT_S", 3600.0)
    _photo(experiment, MORNING, [_tray(4, {"A2": (10, 1.0)})])
    client = TestClient(app)
    first = client.get(f"/api/data/growth/overview?experiment={experiment}").json()

    same = client.post(f"/api/data/growth/refresh?experiment={experiment}").json()  # the only photo is older

    assert same["built_at"] == first["built_at"] and same["up_to_date"] is True
    future = datetime.now(timezone.utc) + timedelta(hours=1)  # a photo taken after the numbers were made
    _photo(experiment, future, [_tray(4, {"A2": (12, 1.5)})])
    newer = client.post(f"/api/data/growth/refresh?experiment={experiment}")
    assert newer.status_code == 202 and newer.json()["making"] is True
    assert client.get(f"/api/data/growth/overview?experiment={experiment}").json()["built_at"] > first["built_at"]
    assert _growth(client, experiment, 4)["cells"]["A2"]["runs"] == [[[_t(MORNING), 1.0], [_t(future), 1.5]]]


def test_a_tray_seen_only_in_photos_where_its_tag_was_shared_is_in_the_overview_with_the_reason(experiment):
    for i in range(2):
        _photo(experiment, MORNING + i * timedelta(minutes=2), [_tray(4, {"A2": (10, 1.0)}), _tray(4, {"A2": (12, 1.2)}), _tray(7, {"B1": (5, 0.5)})])
    client = TestClient(app)

    overview = client.get(f"/api/data/growth/overview?experiment={experiment}").json()["trays"]
    series = client.get(f"/api/data/growth?experiment={experiment}&tray=4")

    assert overview["4"]["not_counted"] == "shared tag" and overview["4"]["has_cells"] is False
    assert "not_counted" not in overview["7"]
    assert series.status_code == 200 and series.json()["not_counted"] == "shared tag" and series.json()["cells"] == {}


def test_a_tag_cell_with_plant_pixels_does_not_raise_the_axis_or_the_trays_warnings(experiment):
    # The tag cell A1 reads 500 px and 99999 mm2 against a fixed area of 20: a Gallery tag cell is never plant.
    tag = {"holds": "tag", "plant_px": 5, "area_mm2": 20.0, "grown_over_other_cells": True}
    _photo(experiment, MORNING, [_tray(4, {"A1": (500, 99999.0, tag), "A2": (10, 80.0)})])
    client = TestClient(app)

    overview = client.get(f"/api/data/growth/overview?experiment={experiment}").json()

    # 80 mm2 is the largest, and 80 is itself a clean number: 8 x 10.
    assert overview["total_top"] == 80 and _growth(client, experiment, 4)["tray_top"] == 80
    notes = overview["trays"]["4"]["notes"]
    assert notes["flagged_photos"] == 0 and notes["over_photos"] == 0
    assert overview["trays"]["4"]["total"]["runs"] == [[[_t(MORNING), 80.0]]]


def test_a_tiny_area_gets_a_real_axis_top_and_keeps_its_value(experiment):
    _photo(experiment, MORNING, [_tray(4, {"A2": (3, 0.16), "A3": (1, 0.0123)})])
    client = TestClient(app)

    overview = client.get(f"/api/data/growth/overview?experiment={experiment}").json()
    series = _growth(client, experiment, 4)

    assert series["tray_top"] == 0.2  # 0.16 is the largest: power 0.1, 2 x 0.1 = 0.2 is the next clean number
    assert series["cells"]["A3"]["top"] == 0.015  # 0.0123: power 0.01, 1.5 x 0.01 = 0.015
    assert series["cells"]["A3"]["runs"] == [[[_t(MORNING), 0.0123]]]  # not rounded to 0.01
