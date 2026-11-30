"""Nights in the Gallery (#419): which runs of lights-off photos collapse into one line.

A run collapses when it lasts 15 minutes or more (from its first photo to the next lit one),
wherever it falls in the day (Aaron, 2026-11-23 and 2026-11-24). The rules are tested on plain
lists of photos, one minute apart unless a test says otherwise, so every answer can be counted
off the list without the code. Only the database read is tested with real rows, a few dozen.
"""

from datetime import datetime, timedelta

import pytest

from npec_rig import dark_runs, database

pytestmark = pytest.mark.unit

DAY = datetime.fromisoformat("2026-11-16T00:00:00+00:00")
MINUTE = timedelta(minutes=1)
OFF = "lights off"
# A photo the background reading has not reached yet: no light mark saved.
UNREAD = "unread"


def _list(marks: list[str | None], *, start: datetime = DAY, every: timedelta = MINUTE) -> list[dict]:
    """Photos as `night_runs_of` takes them: one per mark, `every` apart from `start`, no database."""
    return [{"taken_at": (start + i * every).isoformat(), "name": mark} for i, mark in enumerate(marks)]


def _experiment() -> int:
    """A running experiment with a photo every minute."""
    experiment = database.create_experiment(uuid="e-60", created_at=DAY.isoformat(), interval_s=60)
    database.start_experiment(experiment["id"], now=DAY.isoformat(), folder="2026-11-16_e60")
    return experiment["id"]


def _photos(experiment_id: int, marks: list[str | None]) -> None:
    """Real rows: one photo a minute from DAY per mark, with that light mark saved (none for UNREAD)."""
    rows = []
    for i, mark in enumerate(marks):
        taken = DAY + i * MINUTE
        capture_id = database.record_capture(
            taken_at=taken.isoformat(), path=f"experiments/e/{taken:%Y-%m-%d}/{taken:%H%M%S}_000000",
            purpose="capture", experiment_id=experiment_id, calibration=None, validation=None,
            lens_position=None, focus_locked_at=None, exposure_us=None, analogue_gain=None, flags=[],
        )
        if mark != UNREAD:
            rows.append({"capture_id": capture_id, "name": mark, "norm_e": None, "limit_fraction": None})
    database.record_exclusions(rows, worked_out_at=DAY.isoformat())


def test_one_night_is_one_run() -> None:
    """Lights off 00:28 to 08:02 UTC, as in experiment 18: 454 photos, the last at 08:01, lit at 08:02."""
    photos = _list([None, None] + [OFF] * 454 + [None], start=DAY + 26 * MINUTE)
    assert dark_runs.night_runs_of(photos, interval_s=60, running=True) == [
        {"start": "2026-11-16T00:28:00+00:00", "end": "2026-11-16T08:01:00+00:00", "photos": 454, "still_dark": False,
         "lights_on": "2026-11-16T08:02:00+00:00"}
    ]


def test_a_dark_spell_under_15_minutes_stays_photos() -> None:
    """14 dark photos from 00:05, lit again at 00:19: 14 minutes."""
    photos = _list([None] * 5 + [OFF] * 14 + [None] * 5)
    assert dark_runs.night_runs_of(photos, interval_s=60, running=True) == []


def test_a_dark_spell_of_exactly_15_minutes_collapses() -> None:
    """15 dark photos from 00:05, lit again at 00:20: 15 minutes."""
    photos = _list([None] * 5 + [OFF] * 15 + [None] * 5)
    assert dark_runs.night_runs_of(photos, interval_s=60, running=True) == [
        {"start": "2026-11-16T00:05:00+00:00", "end": "2026-11-16T00:19:00+00:00", "photos": 15, "still_dark": False,
         "lights_on": "2026-11-16T00:20:00+00:00"}
    ]


def test_a_dark_spell_in_the_day_collapses_too() -> None:
    """20 dark photos from 14:00 to 14:19, between lit ones. Any run of 15 minutes or more collapses,
    wherever it falls (Aaron, 2026-11-24)."""
    photos = _list([None] * 5 + [OFF] * 20 + [None] * 5, start=DAY + timedelta(hours=13, minutes=55))
    assert dark_runs.night_runs_of(photos, interval_s=60, running=True) == [
        {"start": "2026-11-16T14:00:00+00:00", "end": "2026-11-16T14:19:00+00:00", "photos": 20, "still_dark": False,
         "lights_on": "2026-11-16T14:20:00+00:00"}
    ]


def test_a_night_still_going_is_marked_still_dark() -> None:
    """5 lit photos, then 30 dark ones to 00:34, the newest photo: the experiment is running."""
    photos = _list([None] * 5 + [OFF] * 30)
    assert dark_runs.night_runs_of(photos, interval_s=60, running=True) == [
        {"start": "2026-11-16T00:05:00+00:00", "end": "2026-11-16T00:34:00+00:00", "photos": 30, "still_dark": True,
         "lights_on": None}
    ]


def test_a_night_still_going_needs_15_minutes_too() -> None:
    """The newest photo counts until one photo interval after it: 14 dark photos are 14 minutes,
    15 are 15."""
    assert dark_runs.night_runs_of(_list([None] * 5 + [OFF] * 14), interval_s=60, running=True) == []
    fifteen = dark_runs.night_runs_of(_list([None] * 5 + [OFF] * 15), interval_s=60, running=True)
    assert [(run["photos"], run["still_dark"]) for run in fifteen] == [(15, True)]


def test_a_stopped_experiment_has_no_night_still_going() -> None:
    """The same list as a night going, but the experiment is stopped: that night ended with its last photo."""
    photos = _list([None] * 5 + [OFF] * 30)
    assert dark_runs.night_runs_of(photos, interval_s=60, running=False) == [
        {"start": "2026-11-16T00:05:00+00:00", "end": "2026-11-16T00:34:00+00:00", "photos": 30, "still_dark": False,
         "lights_on": None}
    ]


def test_three_photos_five_minutes_apart_are_15_minutes() -> None:
    """Photos every 5 minutes: 3 dark photos (00:05, 00:10, 00:15), lit at 00:20, are 15 minutes; 2 are 10."""
    five = timedelta(minutes=5)
    three = dark_runs.night_runs_of(_list([None, OFF, OFF, OFF, None], every=five), interval_s=300, running=True)
    assert [(run["start"], run["photos"]) for run in three] == [("2026-11-16T00:05:00+00:00", 3)]
    assert dark_runs.night_runs_of(_list([None, OFF, OFF, None], every=five), interval_s=300, running=True) == []


def test_lamps_on_in_the_night_split_it_in_two() -> None:
    """20 dark photos, the lamps on for 2 minutes (Aaron's example, 2026-11-23), 20 more dark ones."""
    photos = _list([OFF] * 20 + [None] * 2 + [OFF] * 20 + [None])
    assert [(run["start"], run["end"], run["photos"]) for run in dark_runs.night_runs_of(photos, interval_s=60, running=True)] == [
        ("2026-11-16T00:00:00+00:00", "2026-11-16T00:19:00+00:00", 20),
        ("2026-11-16T00:22:00+00:00", "2026-11-16T00:41:00+00:00", 20),
    ]


def test_photos_with_no_lights_off_have_no_nights() -> None:
    assert dark_runs.night_runs_of(_list([None] * 3), interval_s=60, running=True) == []
    assert dark_runs.night_runs_of([], interval_s=60, running=True) == []


def test_nights_are_read_from_the_experiments_photos() -> None:
    """Real rows: 3 lit photos, 20 dark ones from 00:03, 2 lit ones."""
    experiment = _experiment()
    _photos(experiment, [None] * 3 + [OFF] * 20 + [None] * 2)
    assert dark_runs.night_runs(experiment) == [
        {"start": "2026-11-16T00:03:00+00:00", "end": "2026-11-16T00:22:00+00:00", "photos": 20, "still_dark": False,
         "lights_on": "2026-11-16T00:23:00+00:00"}
    ]


def test_photos_not_yet_read_neither_end_nor_split_a_night() -> None:
    """Real rows: 12 dark photos, one whose reading failed (00:12), 19 more dark ones to 00:31, and
    the newest 2 not read yet. Still one night, still dark, its newest read photo at 00:31."""
    experiment = _experiment()
    _photos(experiment, [OFF] * 12 + [UNREAD] + [OFF] * 19 + [UNREAD] * 2)
    assert dark_runs.night_runs(experiment) == [
        {"start": "2026-11-16T00:00:00+00:00", "end": "2026-11-16T00:31:00+00:00", "photos": 31, "still_dark": True,
         "lights_on": None}
    ]


def test_an_experiment_stopped_in_the_dark_has_no_night_still_going() -> None:
    """Real rows: 20 dark photos, then the experiment is stopped at 00:25."""
    experiment = _experiment()
    _photos(experiment, [OFF] * 20)
    database.stop_experiment(experiment, now="2026-11-16T00:25:00+00:00")
    assert dark_runs.night_runs(experiment) == [
        {"start": "2026-11-16T00:00:00+00:00", "end": "2026-11-16T00:19:00+00:00", "photos": 20, "still_dark": False,
         "lights_on": None}
    ]


def test_an_unknown_experiment_is_a_lookup_error() -> None:
    with pytest.raises(LookupError):
        dark_runs.night_runs(999)
