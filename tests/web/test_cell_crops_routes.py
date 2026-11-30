"""Routes for the Data page's Cell crops tab (#586): the calendar/photo picker and the zip."""
import io
import zipfile
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from npec_rig import database
from npec_rig.app import app
from tests.helpers import turned_tray_photo

pytestmark = pytest.mark.unit

START = datetime(2027, 3, 1, 10, 0, tzinfo=timezone.utc)


@pytest.fixture
def experiment() -> int:
    e = database.create_experiment(uuid="u-586r", created_at=START.isoformat())
    database.start_experiment(e["id"], now=START.isoformat(), folder="experiments/x")
    return e["id"]


def test_the_calendar_names_only_days_that_have_a_photo(experiment):
    turned_tray_photo(experiment, START)
    turned_tray_photo(experiment, START + timedelta(days=2))
    client = TestClient(app)

    result = client.get(f"/api/data/cell-crops/days?experiment_id={experiment}&month=2027-03")

    assert result.status_code == 200, result.text
    assert result.json()["days"] == ["2027-03-01", "2027-03-03"]


def test_days_outside_the_requested_month_are_left_out(experiment):
    turned_tray_photo(experiment, START)
    turned_tray_photo(experiment, START + timedelta(days=35))  # April
    client = TestClient(app)

    result = client.get(f"/api/data/cell-crops/days?experiment_id={experiment}&month=2027-03")

    assert result.json()["days"] == ["2027-03-01"]


def test_photos_are_grouped_by_the_hour_they_were_taken(experiment):
    turned_tray_photo(experiment, START)
    turned_tray_photo(experiment, START + timedelta(minutes=5))
    turned_tray_photo(experiment, START + timedelta(hours=1))
    client = TestClient(app)

    result = client.get(f"/api/data/cell-crops/photos?experiment_id={experiment}&day=2027-03-01")

    assert result.status_code == 200, result.text
    hours = result.json()["hours"]
    assert sorted(hours) == ["10", "11"]
    assert [p["time"] for p in hours["10"]] == ["10:00:00", "10:05:00"]
    assert [p["time"] for p in hours["11"]] == ["11:00:00"]
    # Each photo's real path, not just its display time: a client cannot rebuild it from the time
    # alone (microseconds, and not every photo's path starts "rig/", #586).
    paths = [p["path"] for photos in hours.values() for p in photos]
    assert set(paths) == {c["path"] for c in database.captures_for_experiment(experiment)}


def test_the_zip_downloads_with_a_capture_time_in_its_file_name(experiment):
    turned_tray_photo(experiment, START)
    path = database.captures_for_experiment(experiment)[0]["path"]
    client = TestClient(app)

    result = client.post("/api/data/cell-crops", json={"capture_path": path})

    assert result.status_code == 200, result.text
    assert "20270301T100000Z" in result.headers["content-disposition"]
    with zipfile.ZipFile(io.BytesIO(result.content)) as zf:
        assert "cells.csv" in zf.namelist()


def test_an_unknown_capture_path_is_a_404_not_a_500(experiment):
    client = TestClient(app)

    result = client.post("/api/data/cell-crops", json={"capture_path": "rig/2099-01-01/000000_000000"})

    assert result.status_code == 404


def test_a_window_of_zero_or_less_is_a_422_not_a_500(experiment):
    turned_tray_photo(experiment, START)
    path = database.captures_for_experiment(experiment)[0]["path"]
    client = TestClient(app)

    result = client.post("/api/data/cell-crops", json={"capture_path": path, "window_mm": 0})

    assert result.status_code == 422, result.text
