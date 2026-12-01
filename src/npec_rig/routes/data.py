"""The Data page (#64): time lapse videos of an experiment's trays. Exports move here later."""

import json
import math
import threading
import time
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from typing import Literal

from fastapi import APIRouter, HTTPException, Request, Response
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel

from npec_rig import cell_crops, database, exclusions, timelapse, tray_readings
from npec_rig.tray_placement import BLOCK_SUSPECT
from npec_rig.routes.shared import templates

router = APIRouter()


class CellCropsRequest(BaseModel):
    capture_path: str
    # None: cell_crops.DEFAULT_WINDOW_MM for that photo's own tray types.
    window_mm: float | None = None
    include_photo: bool = True


class VideoRequest(BaseModel):
    experiment_id: int
    # A tray ID, or "all": one video per tray in one zip (#64).
    tray_id: int | Literal["all"]
    start: str
    end: str
    per_hour: int
    method: str
    cell: str | None = None
    # True: show the leaf area method's own mask over each frame.
    mask: bool = False


@router.get("/data", response_class=HTMLResponse)
def data_page(request: Request, experiment: int | None = None, tab: str = "timelapse") -> HTMLResponse:
    """The Data page: a time lapse video of one of an experiment's trays. The experiment named in
    the address, else the running one, else the latest started (the list is newest first)."""
    started = [e for e in database.list_experiments() if e["periods"] and e["state"] != "purged"]
    chosen = next((e for e in started if e["id"] == experiment), None) or next(
        (e for e in started if e["state"] == "running"), None) or (started[0] if started else None)
    # The tab to open, from the address, so a link can land on Export (#454).
    tab = tab if tab in ("timelapse", "export", "cellcrops", "growth") else "timelapse"
    context = {"nav_active": "data", "tab": tab, "experiments": started, "experiment": chosen, "trays": [],
               # As ui.choices options: value, text, detail.
               "methods": [(m["key"], m["name"], "") for m in tray_readings.AREA_METHODS],
               "per_hour": [(str(n), f"{n} per hour", "") for n in timelapse.PER_HOUR],
               "unavailable": timelapse.unavailable(), "latest": timelapse.latest(),
               # The Growth tab's one method (#441): its warning, as the Gallery shows it.
               "growth_warning": next(m["warning"] for m in tray_readings.AREA_METHODS if m["key"] == "grown")}
    # As ui.field_button choice options: value, text, detail. Trays are 4 x 5, 2 x 2 or 1 x 1.
    context["cell_options"] = [("tray", "Whole tray", "")] + [
        (f"{col}{row}", f"Cell {col}{row}", "") for col in "ABCD" for row in range(1, 6)]
    if chosen is not None:
        context["trays"] = timelapse.experiment_trays(chosen["id"])
        context["tray_options"] = [(str(t), f"Tray {t}", "") for t in context["trays"]] + (
            [(timelapse.ALL_TRAYS, "All trays", "one video per tray, in one zip")] if len(context["trays"]) > 1 else [])
        # Every tray with a reading in any photo, not only those in the latest few (#441).
        every = timelapse.experiment_trays(chosen["id"], start=datetime(2000, 1, 1, tzinfo=timezone.utc),
                                           end=datetime(3000, 1, 1, tzinfo=timezone.utc))
        context["growth_options"] = [("all", "All trays", "")] + [(str(t), f"Tray {t}", "") for t in every]
        context["first"] = chosen["periods"][0]["started_at"]
        context["last"] = chosen["periods"][-1]["ended_at"] or datetime.now(timezone.utc).isoformat()
    return templates.TemplateResponse(request, "data.html", context)


@router.post("/api/data/timelapse")
def start_video(request: VideoRequest) -> dict:
    """Start making a video in the background: its id. 409 with the reason when none can be made
    now (a video is being made, an export or a Reprocess is running, or ffmpeg is missing)."""
    try:
        return timelapse.start(request.model_dump())
    except (timelapse.VideoBusy, timelapse.VideoRefused, timelapse.VideoUnavailable) as exc:
        raise HTTPException(409, str(exc)) from exc
    except LookupError as exc:
        raise HTTPException(404, str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc


@router.get("/api/data/timelapse/{video_id}")
def video_progress(video_id: str) -> dict:
    return timelapse.progress(video_id)


@router.get("/api/data/timelapse/{video_id}/download")
def download_video(video_id: str) -> FileResponse:
    """The finished video. It stays on the rig until the next one is started (Aaron, 2026-11-20)."""
    file = timelapse.video_file(video_id)
    if file is None:
        raise HTTPException(404, "This video is gone: a newer one was started. Make it again.")
    if file.suffix == ".zip":
        return FileResponse(file, media_type="application/zip", filename=f"timelapse-all-trays-{video_id}.zip")
    return FileResponse(file, media_type="video/mp4", filename=f"timelapse-{video_id}.mp4")


@router.get("/api/data/cell-crops/days")
def cell_crops_days(experiment_id: int, month: str) -> dict:
    """The days of `month` (YYYY-MM) that have at least one photo of `experiment_id`, for the
    calendar's dots (#586). A day with no photo is left out, not marked some other way: the picker
    greys out whatever this does not name.

    Bounded to the month asked for: fetching the whole experiment's capture history to answer one
    month, as a researcher clicks through a calendar, scales with every photo the experiment has
    ever taken, not with what is shown (found in review, 2026-11-30)."""
    year, month_num = (int(part) for part in month.split("-"))
    start = f"{year:04d}-{month_num:02d}-01"
    next_month = date(year, month_num, 1) + timedelta(days=32)
    end = f"{next_month.year:04d}-{next_month.month:02d}-01"
    days = sorted({c["taken_at"][:10] for c in database.captures_in_range(experiment_id, start, end)})
    return {"days": days}


@router.get("/api/data/cell-crops/photos")
def cell_crops_photos(experiment_id: int, day: str) -> dict:
    """The photos of `experiment_id` taken on `day` (YYYY-MM-DD), grouped by the UTC hour they
    were taken (#586), for the hour grid and the photo list under it. Each photo's `time` is
    HH:MM:SS to show, and its `path`: not every photo's path starts "rig/", and a path carries
    microseconds a display time does not, so a client cannot rebuild it from the time alone.
    Bounded to the day asked for, as `cell_crops_days` is."""
    next_day = date.fromisoformat(day) + timedelta(days=1)
    hours: dict[str, list[dict]] = {}
    for c in database.captures_in_range(experiment_id, day, next_day.isoformat()):
        hours.setdefault(c["taken_at"][11:13], []).append({"time": c["taken_at"][11:19], "path": c["path"]})
    return {"hours": hours}


@router.post("/api/data/cell-crops")
def build_cell_crops(request: CellCropsRequest) -> Response:
    """The zip of every tray cell in one photo (#586): a crop per cell, cells.csv, the original
    photo, and the grid-assembly script. Built synchronously: one photo's crops measure well under
    a second (metrology log), unlike the open-ended work timelapse and export run in the
    background. 404 for a photo with no row in rig.db, 422 for one with no tray readings, a photo
    that cannot be decoded, or a window_mm that is not a positive number."""
    try:
        data = cell_crops.build(
            request.capture_path, window_mm=request.window_mm, include_photo=request.include_photo)
    except LookupError as exc:
        raise HTTPException(404, str(exc)) from exc
    except (RuntimeError, ValueError) as exc:
        raise HTTPException(422, str(exc)) from exc
    name = cell_crops.zip_filename(request.capture_path)
    return Response(data, media_type="application/zip", headers={"content-disposition": f'attachment; filename="{name}"'})


# --- Growth curves (#441) ---------------------------------------------------------------------------
# Photos left out because the lights were off or changing: a curve is joined across them (Aaron,
# 2026-11-20). Any other name (visit: someone at the table) leaves the photo out as a gap.
DARK = ("lights off", "light changing")
# Where two tray outlines or two tags share one tray (`tray_readings.capture_readings`, #302, #331):
# neither tray's area is counted in that photo.
SHARED_PLACEMENTS = ("two trays in one slot", "two tags in one outline")

# Photos in a row with plant in a cell for its first green. A decision (Aaron, 2026-11-20), not a
# measurement: tray 9 C4, C5, D4, D5 and tray 8 B1 of experiment 4 read 1 or 2 tiny detections in
# one photo that never grew, and the first green is the start of the plant that stayed.
GREEN_IN_A_ROW = 3


def _epoch(taken_at: str) -> int:
    return int(datetime.fromisoformat(taken_at).timestamp())


def _local(t: int) -> str:
    """A time in the chamber's zone for the page, with the zone's own abbreviation worked out from
    the date: "18 Nov 09:04 CET", "18 Jul 10:04 CEST"."""
    local = datetime.fromtimestamp(t, timezone.utc).astimezone(timelapse.CHAMBER_TIME)
    return f"{local.day} {local:%b %H:%M} {local.tzname()}"


def _scan(experiment_id: int):
    """The experiment's photos taken as captures, oldest first, each as `(taken_at in epoch seconds,
    exclusion name or None, tray readings or None)`. The readings come from `database.tray_readings`
    without its history search: one photo at a time, so a long experiment is never held whole."""
    captures = [c for c in database.captures_for_experiment(experiment_id) if c["purpose"] == "capture"]
    saved = {e["taken_at"]: e for e in database.experiment_exclusions(experiment_id)}
    # A photo with no saved exclusion is judged from its own exposure and its neighbours.
    worked_out = exclusions.light_exclusions(captures)["exclusions"]
    for capture, fresh in zip(captures, worked_out):
        row = saved.get(capture["taken_at"])
        yield (_epoch(capture["taken_at"]), row["name"] if row and row["worked_out"] else fresh,
               database.tray_readings(capture["id"], history=False), exclusions.lights_checked(capture))


def _collect(experiment_id: int, keep) -> dict:
    """One pass over the experiment's photos. `keep(tray)` is what to remember of each tray in each
    usable photo. Returns `photos` (`(time, exclusion name)` of every photo), `rows` (tray ID to
    `(time, kept)` oldest first), `lost` (tray ID to the times of lit, read photos where its
    reading cannot be used: the tray is not in the photo, or two trays carry its tag) and `shared`
    (the same, for the second reason only), `unread` (times of lit photos with no tray read) and
    `counts` (tray ID to how many usable photos carry each of the flags `keep` returns, and
    "unchecked" for auto exposure off)."""
    photos, rows, lost, shared, unread, counts = [], {}, {}, {}, set(), {}
    read_times = []
    for t, name, read, checked in _scan(experiment_id):
        photos.append((t, name))
        if name is None and (not read or read["status"] != "read"):
            unread.add(t)  # lit, but no tray was read in it: no number, so a gap
        if name is not None or not read or read["status"] != "read":
            continue
        read_times.append(t)
        carried = Counter(tray["tray_id"] for tray in read["trays"] if tray["tray_id"] is not None)
        for tray in read["trays"]:
            tray_id = tray["tray_id"]
            if tray_id is None:
                continue
            if carried[tray_id] > 1 or tray["placement"] in SHARED_PLACEMENTS:
                lost.setdefault(tray_id, set()).add(t)
                shared.setdefault(tray_id, set()).add(t)
            else:
                kept = keep(tray)
                rows.setdefault(tray_id, []).append((t, kept))
                # Photos where this tray carries a warning, and photos where auto exposure was off,
                # so the rig could not tell lights off (#507), counted for the page's written notes.
                counts.setdefault(tray_id, Counter()).update(kept[2] + (() if checked else ("unchecked",)))
    for tray_id, kept in rows.items():
        present = {t for t, _ in kept}
        lost.setdefault(tray_id, set()).update(t for t in read_times if t not in present)
    return {"photos": photos, "rows": rows, "lost": lost, "shared": shared, "unread": unread, "counts": counts}


def _short(value: float) -> float:
    return float(f"{value:.4g}")


def _cut(events: list[tuple], darks: list[int]) -> dict:
    """Cut one series into what the page draws, from its events: `(time, "point", value)`,
    `(time, "gap")` for a photo left out or where no plant was seen, which the curve is never joined
    across, `(time, "over", value)` for a reading with leaves over other cells, drawn apart from the
    solid curve, and `(time, "unworked")` for one whose value was not worked out. `darks`: the times of
    every photo of the experiment left out for light, which the curve is joined across whether or
    not the tray was read in them. Returns `runs` (solid pieces), `joins` (dotted pieces), `over_runs`
    (the leaves-over pieces) and `gaps` and `unworked` (`[first, last]` times of each stretch of
    photos)."""
    runs, joins, over_runs = [], [], []
    spans: dict[str, list[list[int]]] = {"gap": [], "unworked": []}
    run, over_run, last, previous = None, None, None, None
    # `open_end`: nothing broke the curve since the last point; `dark_since`: photos left out for
    # light since it.
    open_end = dark_since = False
    for event in sorted(events + [(t, "dark") for t in darks], key=lambda e: e[0]):
        kind = event[1]
        if kind in spans:
            run, open_end, dark_since = None, False, False
            if previous == kind:
                spans[kind][-1][1] = event[0]
            else:
                spans[kind].append([event[0], event[0]])
        elif kind == "dark":
            run, dark_since = None, True
        elif kind == "over":
            run, open_end, dark_since = None, False, False
            if previous != "over":
                over_run = []
                over_runs.append(over_run)
            over_run.append([event[0], _short(event[2])])
        else:
            # To 4 significant digits (mm2 or a count): far finer than any area here is known, a third of the
            # text, and small areas keep their value.
            point = [event[0], _short(event[2])]
            if open_end and dark_since:
                joins.append([last, point])
            if run is None:
                run = []
                runs.append(run)
            run.append(point)
            last, open_end, dark_since = point, True, False
        previous = kind
    return {"runs": runs, "joins": joins, "over_runs": over_runs, "gaps": spans["gap"], "unworked": spans["unworked"]}


def _first_green(seen: list[tuple[int, int]]) -> int | None:
    """The time of the first photo that starts GREEN_IN_A_ROW photos in a row with plant, from a
    cell's usable photos `(time, grown plant pixels)` oldest first. None when none does."""
    for i in range(len(seen) - GREEN_IN_A_ROW + 1):
        if all(px > 0 for _, px in seen[i:i + GREEN_IN_A_ROW]):
            return seen[i][0]
    return None


def _nights(photos: list[tuple]) -> list[list[int]]:
    """The grey bands: each stretch of photos left out for light, from half way to the photo before
    it to half way to the photo after it (the photo's own time at either end of the experiment)."""
    bands, i = [], 0
    while i < len(photos):
        if photos[i][1] in DARK:
            j = i
            while j + 1 < len(photos) and photos[j + 1][1] in DARK:
                j += 1
            start = photos[i][0] if i == 0 else (photos[i - 1][0] + photos[i][0]) // 2
            end = photos[j][0] if j + 1 == len(photos) else (photos[j][0] + photos[j + 1][0]) // 2
            bands.append([start, end])
            i = j
        i += 1
    return bands


def _span(photos: list[tuple]) -> list[int]:
    """The time axis every plot shares: from the experiment's first photo to its last."""
    return [photos[0][0], photos[-1][0]] if photos else [0, 0]


def _breaks(found: dict, tray_id: int, first: int, last: int) -> list[tuple]:
    """The gap events a tray has between its first and last usable photo: photos left out for a
    reason that is not light, lit photos with no tray read in them, and lit photos where its reading
    cannot be used."""
    times = {t for t, name in found["photos"] if name is not None and name not in DARK} | found["lost"].get(tray_id, set()) | found["unread"]
    return [(t, "gap") for t in times if first <= t <= last]


def _keep(tray: dict) -> tuple[list[tuple], tuple[int, float | None, int | None]]:
    """What the curves need of one tray in one photo: each cell's reading, and the tray's totals."""
    cells = [
        (c["cell"], c["holds"], c["grown_plant_px"], c["grown_area_mm2"], bool(c["grown_over_other_cells"]),
         # The rule of the Gallery's "grown and fixed areas disagree" warning, on this cell.
         tray_readings.grown_far_above_fixed(
             c["grown_area_mm2"] if c["grown_plant_px"] else None, c["area_mm2"] if c["plant_px"] else None))
        for c in tray["cells"]]
    plants = [c for c in cells if c[1] != "tag"]  # the tag cell holds no plant, as in the Gallery
    flags = tuple(flag for flag, on in (
        ("flagged", any(c[5] for c in plants)), ("over", any(c[4] and c[2] for c in plants)),
        # The Gallery's own warnings, by their stored names (tray_placement.BLOCK_SUSPECT).
        ("suspect", BLOCK_SUSPECT in tray["warnings"]),
        ("outside", "partly outside the photo" in tray["warnings"]
         or (tray["outside_mm"] or 0) > tray_readings.PAST_EDGE_MM)) if on)
    # A tray's number of cells (the tag cell left out; a 1 x 1 tray is one), the sum of their grown
    # areas and how many have plant. The sum and count are None when any was not worked out.
    parts = [(c["grown_plant_px"], c["grown_area_mm2"]) for c in tray["cells"] if c["holds"] != "tag"] or [
        (tray["grown_plant_px"], tray["grown_area_mm2"])]
    if any(px is None for px, _ in parts):
        return cells, (len(parts), None, None), flags
    return cells, (len(parts), sum(area for px, area in parts if px), sum(1 for px, _ in parts if px)), flags


def _notes(found: dict, experiment_id: int, tray_id: int) -> dict:
    """What a tray's numbers must be read with, as counts of photos the page writes out."""
    # From its first photo with the tag turned, for the rest of the experiment (#385).
    since = database.first_warnings(experiment_id, tray_readings.TAG_TURNED).get(tray_id)
    since = None if since is None else _epoch(since)
    counts = found["counts"].get(tray_id, Counter())
    return {"names_unsure_since": None if since is None else {"time": since, "label": _local(since)},
            "shared_tag_photos": len(found["shared"].get(tray_id, ())),
            **{f"{flag}_photos": counts[flag] for flag in ("flagged", "over", "suspect", "outside", "unchecked")}}


# The steps a shared axis may top out at, times a power of 10: the next one up from the largest area.
CLEAN_STEPS = (1, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10)


def _clean_top(value: float) -> float:
    """`value` rounded up to a clean number: 1234.5 gives 1500, 2034.5 gives 2500."""
    if value <= 0:
        return 1
    scale = 10 ** math.floor(math.log10(value))
    return float(f"{next(step * scale for step in CLEAN_STEPS if step * scale >= value):.6g}")


def _tops(found: dict) -> dict:
    """The top of the one axis every cell plot shares and of the one every tray total shares, over
    the whole experiment and all its trays, so plots can be compared by eye."""
    rows = [kept for tray_rows in found["rows"].values() for _, kept in tray_rows]
    return {"cell": _clean_top(max((c[3] for cells, _, _ in rows for c in cells if c[2] and c[1] != "tag"), default=0)),
            "total": _clean_top(max((total or 0 for _, (_, total, _), _ in rows), default=0))}


def _series(found: dict, experiment_id: int, tray_id: int) -> dict:
    """Tray `tray_id`'s plant area per cell over time, cut ready to draw."""
    if tray_id not in found["rows"]:
        # Its tag was shared in every photo it was seen in, so no reading of it is counted.
        return {"tray_id": tray_id, "built_at": found["built_at"], "built_label": _local(int(found["built_at"])),
                "span": _span(found["photos"]), "nights": _nights(found["photos"]), "cells": {}, "tops": found["tops"],
                "notes": _notes(found, experiment_id, tray_id), "not_counted": "shared tag"}
    rows = found["rows"][tray_id]
    events: dict[str, list[tuple]] = {}
    seen: dict[str, list[tuple[int, int]]] = {}
    tags, worked = set(), set()
    flagged: dict[str, int] = {}
    for t, (cells, _, _) in rows:
        for cell, holds, px, area, over, far in cells:
            series = events.setdefault(cell, [])
            if holds == "tag":
                tags.add(cell)
            elif px is None:
                series.append((t, "unworked"))
            else:
                series.append((t, "over" if over and px else "point", area) if px else (t, "gap"))
                worked.add(cell)
                if not over:  # a plant of another cell may be what shows here: not a first green
                    seen.setdefault(cell, []).append((t, px))
                flagged[cell] = flagged.get(cell, 0) + far
    darks = [t for t, name in found["photos"] if name in DARK]
    others = _breaks(found, tray_id, rows[0][0], rows[-1][0])
    cells = {}
    for cell, series in events.items():
        first_green = _first_green(seen.get(cell, []))
        status = ("tag cell" if cell in tags else "not worked out" if cell not in worked
                  else "no green yet" if first_green is None
                  else "green at first reading" if first_green == seen[cell][0][0] else "green")
        cells[cell] = {**_cut([] if cell in tags else series + others, darks), "status": status,
                       "flagged_photos": flagged.get(cell, 0),
                       "first_green": None if first_green is None else {"time": first_green, "label": _local(first_green)}}
    return {"tray_id": tray_id, "built_at": found["built_at"], "built_label": _local(int(found["built_at"])),
            "span": _span(found["photos"]), "nights": _nights(found["photos"]), "cells": cells,
            "tops": found["tops"], "notes": _notes(found, experiment_id, tray_id)}


def _overview(found: dict, experiment_id: int) -> dict:
    """Every tray's total plant area over time (the sum of its cells' grown areas, the tag cell left
    out) and the number of its cells with plant in each photo, cut ready to draw. A tray with no
    plant anywhere is a gap in its total, never a total of 0."""
    darks = [t for t, name in found["photos"] if name in DARK]
    trays = {}
    for tray_id, rows in sorted(found["rows"].items()):
        others = _breaks(found, tray_id, rows[0][0], rows[-1][0])
        totals = [(t, "unworked") if total is None else (t, "point", total) if total else (t, "gap")
                  for t, (_, (_, total, _), _) in rows]
        greens = [(t, "unworked") if green is None else (t, "point", green) for t, (_, (_, _, green), _) in rows]
        trays[str(tray_id)] = {"cells": max(n for _, (_, (n, _, _), _) in rows),
                               "has_cells": any(cells for _, (cells, _, _) in rows),
                               "total": _cut(totals + others, darks), "green": _cut(greens + others, darks),
                               "notes": _notes(found, experiment_id, tray_id),
                               # The tray's latest photo, not its latest number: total None is not worked out.
                               "last": {"time": rows[-1][0], "label": _local(rows[-1][0]), "total": rows[-1][1][1][1]}}
    # A tray seen only in photos where its tag was shared: a card with the reason, and no plot.
    for tray_id in set(found["shared"]) - set(found["rows"]):
        trays[str(tray_id)] = {"cells": 0, "has_cells": False, "not_counted": "shared tag", "notes": _notes(found, experiment_id, tray_id)}
    trays = dict(sorted(trays.items(), key=lambda item: int(item[0])))
    return {"built_at": found["built_at"], "built_label": _local(int(found["built_at"])),
            "photos": len(found["photos"]), "span": _span(found["photos"]), "nights": _nights(found["photos"]),
            "tops": found["tops"], "trays": trays}


# One pass over an experiment's photos takes about 4 ms a photo (database.tray_readings, measured on
# the controller: 600 photos in 2 s, so about 15 s for the 3,800 photos of a 2-week experiment at one
# photo in 5 minutes). Every tray's curves and the overview come from that one pass, and the answer
# is kept as JSON text (about 230 kB a tray, where the same lists in Python took about 5 times as
# much) in memory only. It is reused for GROWTH_KEPT_S whatever photos are read meanwhile (Aaron,
# 2026-12-01); the first request after that makes it again, and the Refresh button makes it at once.
# The latest two experiments are kept.
GROWTH_KEPT_S = 3600.0
_growth_kept: dict[tuple, dict] = {}
_growth_locks: dict[tuple, threading.Lock] = {}
_growth_locks_guard = threading.Lock()


class _Unknown(LookupError):
    """A missing experiment or tray, in plain words: the one lookup the routes answer with 404. A
    KeyError or IndexError from a bug in the build is not this, and is not hidden as a 404."""


def _lock_for(key: tuple) -> threading.Lock:
    """One lock for each experiment, so a long build of one does not hold up another."""
    with _growth_locks_guard:
        return _growth_locks.setdefault(key, threading.Lock())


def _newest_photo(experiment_id: int) -> float | None:
    taken = database.experiment_exclusions(experiment_id)
    return _epoch(taken[-1]["taken_at"]) if taken else None


def _growth_entry(experiment_id: int, *, refresh: bool = False) -> tuple[dict, bool]:
    """The kept numbers of the experiment (`built_at`, and `texts`: the JSON text of the overview, key
    "overview", and of each tray's curves, key: its ID), made by one pass, and whether they were
    already up to date when a refresh was asked for. One build at a time for an experiment: a request
    that waits for the lock while another is building uses that build, unless it is a refresh asked
    for after that build began, which makes one more (and the refreshes waiting behind it use that).
    A refresh is ignored when the numbers were made after the newest photo was taken. `built_at` is
    when the pass began, so the numbers never claim a photo newer than the pass could see. A build
    that fails is not kept and does not hold the lock."""
    try:
        database.get_experiment(experiment_id)
    except LookupError as exc:
        raise _Unknown(f"There is no experiment {experiment_id}.") from exc
    asked = time.time()
    key = (database.db_path(), experiment_id)
    with _lock_for(key):
        kept = _growth_kept.get(key)
        if kept is not None and refresh:
            newest = _newest_photo(experiment_id)
            if newest is None or newest <= kept["built_at"]:
                return kept, True
        stale = kept is None or (kept["built_at"] < asked if refresh else asked - kept["built_at"] >= GROWTH_KEPT_S)
        if stale:
            started = time.time()
            found = _collect(experiment_id, _keep)
            found["tops"] = _tops(found)
            found["built_at"] = started
            built = {"overview": json.dumps(_overview(found, experiment_id), separators=(",", ":"))}
            built.update({str(tray_id): json.dumps(_series(found, experiment_id, tray_id), separators=(",", ":"))
                          for tray_id in set(found["rows"]) | set(found["shared"])})
            _growth_kept.pop(key, None)
            while len(_growth_kept) >= 2:
                del _growth_kept[next(iter(_growth_kept))]
            kept = _growth_kept[key] = {"built_at": started, "texts": built}
        return kept, False


def _growth_all(experiment_id: int, *, refresh: bool = False) -> dict[str, str]:
    return _growth_entry(experiment_id, refresh=refresh)[0]["texts"]


def growth_series(experiment_id: int, tray_id: int) -> dict:
    """Tray `tray_id`'s plant area per cell over time, by grow from leaf cores, cut ready to draw
    (#441). Times are epoch seconds (UTC). `_Unknown` (a LookupError) for an experiment or tray that is
    not there."""
    kept = _growth_all(experiment_id)
    if str(tray_id) not in kept:
        raise _Unknown(f"Tray {tray_id} was not found in the photos of this experiment.")
    return json.loads(kept[str(tray_id)])


def growth_overview(experiment_id: int) -> dict:
    """The overview of every tray (#441). `_Unknown` for an experiment that is not there."""
    return json.loads(_growth_all(experiment_id)["overview"])


def _json(text: str) -> Response:
    return Response(text, media_type="application/json")


@router.get("/api/data/growth/overview")
def growth_overview_route(experiment: int) -> Response:
    try:
        return _json(_growth_all(experiment)["overview"])
    except _Unknown as exc:
        raise HTTPException(404, str(exc)) from exc


@router.post("/api/data/growth/refresh")
def growth_refresh(experiment: int) -> Response:
    """Make the Growth numbers again now: the new overview, with its `built_at` and `up_to_date`
    (true when nothing was done because no photo is newer than the numbers)."""
    try:
        kept, up_to_date = _growth_entry(experiment, refresh=True)
    except _Unknown as exc:
        raise HTTPException(404, str(exc)) from exc
    return _json(json.dumps({**json.loads(kept["texts"]["overview"]), "up_to_date": up_to_date}, separators=(",", ":")))


@router.get("/api/data/growth")
def growth(experiment: int, tray: int) -> Response:
    try:
        kept = _growth_all(experiment)
    except _Unknown as exc:
        raise HTTPException(404, str(exc)) from exc
    if str(tray) not in kept:
        raise HTTPException(404, f"Tray {tray} was not found in the photos of this experiment.")
    return _json(kept[str(tray)])
