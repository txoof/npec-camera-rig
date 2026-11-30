"""Dark runs of an experiment (#419): the runs of lights-off photos the Gallery shows as one line.

Read from each photo's saved light mark (`exclusion.name`, exclusions.py); nothing is written.
`night_runs_of` holds the rules and takes a plain list of photos; `night_runs` reads an
experiment's photos from the database and calls it.
"""

from datetime import datetime, timedelta

from npec_rig import database

LIGHTS_OFF = "lights off"
# Aaron's decision (2026-11-23), not a measurement: a shorter dark spell stays as photos.
SHORTEST_NIGHT = timedelta(minutes=15)


def night_runs_of(photos: list[dict], *, interval_s: float | None, running: bool) -> list[dict]:
    """The dark runs among `photos`, oldest first. Each photo is `{"taken_at": UTC ISO 8601,
    "name": its light mark}`, oldest first, every one already read for its light. Each run is
    `start` and `end` (the first and last lights-off photo), `lights_on` (the first lit photo
    after them, None for none yet), `photos`, and `still_dark` (the experiment is `running` and
    the newest photo is one of them).

    Every run of consecutive lights-off photos that lasts SHORTEST_NIGHT or more counts, at any
    time of day (Aaron, 2026-11-24): from its first photo to the next lit one, or, for a run that
    reaches the newest photo, to one photo interval (`interval_s`) after it."""
    interval = timedelta(seconds=interval_s or 0)
    nights: list[dict] = []
    i = 0
    while i < len(photos):
        if photos[i]["name"] != LIGHTS_OFF:
            i += 1
            continue
        first = i
        while i < len(photos) and photos[i]["name"] == LIGHTS_OFF:
            i += 1
        newest = i == len(photos)
        start = datetime.fromisoformat(photos[first]["taken_at"])
        if newest:
            ends = datetime.fromisoformat(photos[i - 1]["taken_at"]) + interval
        else:
            ends = datetime.fromisoformat(photos[i]["taken_at"])
        if ends - start >= SHORTEST_NIGHT:
            nights.append({"start": photos[first]["taken_at"], "end": photos[i - 1]["taken_at"],
                           "photos": i - first, "still_dark": newest and running,
                           "lights_on": None if newest else photos[i]["taken_at"]})
    return nights


def night_runs(experiment_id: int) -> list[dict]:
    """The experiment's dark runs, oldest first, as `night_runs_of` gives them. A photo not read
    for its light yet (the newest, or one whose reading failed) neither ends nor splits a run: it
    is left out. Raises LookupError for an unknown experiment."""
    experiment = database.get_experiment(experiment_id)
    photos = [p for p in database.experiment_exclusions(experiment_id) if p["worked_out"]]
    return night_runs_of(photos, interval_s=experiment["interval_s"], running=experiment["state"] == "running")
