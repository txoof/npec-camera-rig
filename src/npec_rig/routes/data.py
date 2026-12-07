"""The Data page (#64): time lapse videos of an experiment's trays. Exports move here later."""

import itertools
import json
import logging
import math
import sqlite3
import threading
import time
from array import array
from bisect import bisect_left, bisect_right
from datetime import date, datetime, timedelta, timezone
from itertools import groupby
from operator import itemgetter
from typing import Literal

from fastapi import APIRouter, HTTPException, Request, Response
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel

from npec_rig import cell_crops, database, exclusions, images, segmentation, timelapse, tray_readings
from npec_rig.tray_placement import BLOCK_SUSPECT
from npec_rig.routes.shared import templates

router = APIRouter()
_log = logging.getLogger(__name__)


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
        # The Growth tab starts with the overview of every tray; its tray buttons are added by the page
        # from the overview answer. Listing every tray read in any photo here scanned all of a long
        # experiment's photos on every page load (#613).
        context["growth_options"] = [("all", "All trays", "")]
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


# The photos asked of rig.db at a time, for every tray (`database.growth_readings`): short reads, so
# no read holds the file's snapshot for long (#439), and a window's rows (200 photos of 12 trays of
# 20 cells is 48,000 cells, about 20 MB) are in memory only while it is reduced. A module constant
# so tests can make the windows two photos wide.
GROWTH_WINDOW_PHOTOS = 200
# A pause after each window and after each tray's text, 0 on a rig. A test makes it longer, so that a
# build lasts long enough to ask how far it has got.
GROWTH_WINDOW_DELAY_S = 0.0


def _context(experiment_id: int) -> dict:
    """What every tray's build shares, from one lean row per photo (`database.growth_photos`): `photos`
    (`(time, exclusion name)` of every photo), `lit_read` (photo ID to time, for the lit photos with
    trays read), `read_times` (the same times), `unchecked` (IDs of those where auto exposure was off,
    so the rig could not tell lights off, #507), `darks` (times of photos left out for light, sorted),
    `gap_times` (sorted times of photos that are a gap for every tray: left out for a reason that is
    not light, and lit photos with no tray read), `waiting` (how many lit photos have not been read
    yet, which the kept numbers' expiry needs), `windows`, the `[start, end)` of each read of a
    tray's readings, and the time axis `span` and grey `nights` every plot shares. A photo with no
    saved exclusion is judged from its own exposure and its neighbours."""
    rows = database.growth_photos(experiment_id)
    worked_out = exclusions.light_exclusions(rows)["exclusions"]
    photos, lit_read, unchecked, unread, other_gaps = [], {}, set(), set(), set()
    waiting = 0  # lit photos whose trays have not been read yet: the numbers are not final while there are any
    for row, fresh in zip(rows, worked_out):
        t = _epoch(row["taken_at"])
        name = row["exclusion"] if row["worked_out"] else fresh
        photos.append((t, name))
        if name is None:
            if row["status"] == "read":
                lit_read[row["id"]] = t
                if not exclusions.lights_checked(row):
                    unchecked.add(row["id"])
            else:
                unread.add(t)  # lit, but no tray was read in it: no number, so a gap
                waiting += row["status"] is None
        elif name not in DARK:
            other_gaps.add(t)
    starts = [None] + [rows[i]["taken_at"] for i in range(GROWTH_WINDOW_PHOTOS, len(rows), GROWTH_WINDOW_PHOTOS)]
    return {"photos": photos, "lit_read": lit_read, "read_times": set(lit_read.values()), "unchecked": unchecked,
            "darks": sorted(t for t, name in photos if name in DARK), "gap_times": sorted(unread | other_gaps),
            "windows": list(zip(starts, starts[1:] + [None])), "span": _span(photos), "nights": _nights(photos),
            "waiting": waiting}


def _new_tray() -> dict:
    """The compact numbers of one tray, filled by `_add_reading`: `times`, `totals`, `greens` (one for
    each usable photo: its time, the sum of its cells' grown areas and how many have plant), `cells`
    (cell name to `[is the tag cell, index into times, grown plant pixels, grown area, flags]`, the
    last four arrays, where -1 and NaN mean not worked out and flags are 1 for leaves over other
    cells and 2 for a grown area far above the fixed one), `shared` (times where its tag was carried
    twice or its outline shared), `counts` (photos with each warning), the largest cell area and
    tray total, and the numbers the overview card shows. A Python tuple for every cell of every
    photo was 2 GB for a month of photos a minute (#613); these are about 17 bytes a cell."""
    return {"times": array("q"), "totals": array("d"), "greens": array("i"), "cells": {}, "shared": set(),
            "counts": {}, "cell_top": None, "total_top": None, "last_total": None, "max_n": 0, "has_cells": False}


def _add_reading(data: dict, t: int, capture_id: int, group: list[dict], ctx: dict) -> None:
    """Add one photo's reading of one tray, `group`: the tray's rows in photo `capture_id` taken at
    `t`. A tray carried by two tags, or placed in a shared slot, is not counted
    (`tray_readings.capture_readings`, #302, #331)."""
    if len(group) > 1 or group[0]["placement"] in SHARED_PLACEMENTS:
        data["shared"].add(t)
        return
    nan = float("nan")
    kept_cells, (n, total, green), flags = _keep(group[0])
    times, cells = data["times"], data["cells"]
    index = len(times)
    times.append(t)
    data["totals"].append(nan if total is None else total)
    data["greens"].append(-1 if green is None else green)
    data["max_n"], data["last_total"] = max(data["max_n"], n), total
    data["has_cells"] = data["has_cells"] or bool(kept_cells)
    if (total or 0) > (data["total_top"] if data["total_top"] is not None else -1):
        data["total_top"] = total or 0
    for name, holds, px, area, over, far in kept_cells:
        record = cells.get(name)
        if record is None:
            record = cells[name] = [False, array("i"), array("q"), array("d"), array("b")]
        if holds == "tag":
            record[0] = True
            continue
        record[1].append(index)
        record[2].append(-1 if px is None else px)
        record[3].append(nan if area is None else area)
        record[4].append(int(over) | int(far) << 1)
        if px and (data["cell_top"] is None or area > data["cell_top"]):
            data["cell_top"] = area
    # Photos where this tray carries a warning, and photos where auto exposure was off,
    # so the rig could not tell lights off (#507), counted for the page's written notes.
    counts = data["counts"]
    for flag in flags + (() if capture_id not in ctx["unchecked"] else ("unchecked",)):
        counts[flag] = counts.get(flag, 0) + 1


def _read_trays(experiment_id: int, ctx: dict, tray_ids: list[int], progress=None) -> dict[int, dict]:
    """The numbers of every tray in `tray_ids` (`_new_tray`), reduced in one pass over the experiment's
    readings, a window of photos at a time: each window's rows of all trays are read once, added to
    each tray's arrays and let go. Trays are read together, not one after the other, because one pass
    for each tray read the whole of a month's cell table again for each (725 s for 50,000 photos, of
    which 171 s were work, #613). `progress(done, total)` is called after each window."""
    trays = {tray_id: _new_tray() for tray_id in tray_ids}
    for done, (start, end) in enumerate(ctx["windows"], 1):
        readings = database.growth_readings(experiment_id, None, start, end)
        for capture_id, photo in groupby(readings, key=itemgetter("capture_id")):
            t = ctx["lit_read"].get(capture_id)
            if t is None:
                continue  # a photo left out for its light, or not read: the photo lists name them
            for tray_id, group in groupby(photo, key=itemgetter("tray_id")):
                if tray_id in trays:
                    _add_reading(trays[tray_id], t, capture_id, list(group), ctx)
        if GROWTH_WINDOW_DELAY_S:
            time.sleep(GROWTH_WINDOW_DELAY_S)
        if progress:
            progress(done, len(ctx["windows"]))
    return trays


def _short(value: float) -> float:
    return float(f"{value:.4g}")


def _cut(events: list[tuple], darks: list[int]) -> dict:
    """Cut one series into what the page draws, from its events, oldest first: `(time, "point", value)`,
    `(time, "gap")` for a photo left out or where no plant was seen, which the curve is never joined
    across, `(time, "over", value)` for a reading with leaves over other cells, drawn apart from the
    solid curve, and `(time, "unworked")` for one whose value was not worked out. `darks`: the times
    of every photo of the experiment left out for light, sorted, which the curve is joined across
    whether or not the tray was read in them. Returns `runs` (solid pieces), `joins` (dotted pieces),
    `over_runs` (the leaves-over pieces) and `gaps` and `unworked` (`[first, last]` times of each
    stretch of photos).

    The photos left out for light are not walked one by one: a bisection says whether any lies between
    one event and the next (at the same time as an event, after it), and one that does breaks the
    solid piece and stands for the dark photo in between."""
    runs, joins, over_runs = [], [], []
    spans: dict[str, list[list[int]]] = {"gap": [], "unworked": []}
    run, over_run, last, previous = None, None, None, None
    # `open_end`: nothing broke the curve since the last point; `dark_since`: photos left out for
    # light since it. `seen_darks`: how many photos left out for light are before the last event.
    open_end = dark_since = False
    seen_darks = 0
    for event in events:
        kind = event[1]
        before = bisect_left(darks, event[0], seen_darks)
        if before > seen_darks:
            run, dark_since, previous = None, True, "dark"
            seen_darks = before
        if kind in spans:
            run, open_end, dark_since = None, False, False
            if previous == kind:
                spans[kind][-1][1] = event[0]
            else:
                spans[kind].append([event[0], event[0]])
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


def _first_green(times: array, indexes: array, pixels: array, flags: array) -> tuple[int | None, int | None]:
    """A cell's first green and its first usable photo, from its readings (`_read_tray`: `indexes`
    into `times`, grown plant pixels, flags). The usable photos are those with a number that is not
    leaves over other cells (a plant of another cell may be what shows there). The first green is the
    time of the first photo that starts GREEN_IN_A_ROW usable photos in a row with plant. Each is
    None when there is none."""
    first_seen = first_green = start = None
    in_a_row = 0
    for index, px, flag in zip(indexes, pixels, flags):
        if px < 0 or flag & 1:
            continue
        if first_seen is None:
            first_seen = times[index]
        if px > 0:
            if in_a_row == 0:
                start = times[index]
            in_a_row += 1
            if in_a_row == GREEN_IN_A_ROW:
                first_green = start
                break
        else:
            in_a_row = 0
    return first_green, first_seen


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


def _breaks(ctx: dict, lost: set[int], first: int, last: int) -> list[tuple]:
    """The gap events a tray has between its first and last usable photo `first` and `last`: photos
    left out for a reason that is not light, lit photos with no tray read in them (`ctx["gap_times"]`,
    the same for every tray) and lit photos where its reading cannot be used (`lost`)."""
    gaps = ctx["gap_times"]
    times = set(gaps[bisect_left(gaps, first):bisect_right(gaps, last)])
    times.update(t for t in lost if first <= t <= last)
    return [(t, "gap") for t in sorted(times)]


def _worked(px: int | None, area: float | None) -> int | None:
    """A reading's plant pixels as the curves use them: None, not worked out, when plant pixels have no
    area to go with them. Such a reading never becomes an area, a sum or a top (NaN in the text)."""
    return None if px and area is None else px


def _keep(tray: dict) -> tuple[list[tuple], tuple[int, float | None, int | None]]:
    """What the curves need of one tray in one photo: each cell's reading, and the tray's totals."""
    cells = [
        (c["cell"], c["holds"], _worked(c["grown_plant_px"], c["grown_area_mm2"]), c["grown_area_mm2"],
         bool(c["grown_over_other_cells"]),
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
    parts = [(c[2], c[3]) for c in plants] or [
        (_worked(tray["grown_plant_px"], tray["grown_area_mm2"]), tray["grown_area_mm2"])]
    if any(px is None for px, _ in parts):
        return cells, (len(parts), None, None), flags
    return cells, (len(parts), sum(area for px, area in parts if px), sum(1 for px, _ in parts if px)), flags


def _notes(experiment_id: int, tray_id: int, data: dict) -> dict:
    """What a tray's numbers must be read with, as counts of photos the page writes out."""
    # From its first photo with the tag turned, for the rest of the experiment (#385).
    since = database.first_warnings(experiment_id, tray_readings.TAG_TURNED).get(tray_id)
    since = None if since is None else _epoch(since)
    # From its first photo whose blue coverage marked it mats_since (#424, #653): see
    # tray_readings.capture_readings for why this is keyed on the stored measurement, not on the
    # SOIL_HIDDEN warning's wording.
    mats = database.first_blue_covered(experiment_id, segmentation.GROWN_BLUE_COVERAGE_MIN).get(tray_id)
    mats = None if mats is None else _epoch(mats)
    return {"names_unsure_since": None if since is None else {"time": since, "label": _local(since)},
            "mats_since": None if mats is None else {"time": mats, "label": _local(mats)},
            "shared_tag_photos": len(data["shared"]),
            **{f"{flag}_photos": data["counts"].get(flag, 0) for flag in ("flagged", "over", "suspect", "outside", "unchecked")}}


# The steps a shared axis may top out at, times a power of 10: the next one up from the largest area.
CLEAN_STEPS = (1, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10)


def _clean_top(value: float) -> float:
    """`value` rounded up to a clean number: 1234.5 gives 1500, 2034.5 gives 2500."""
    if value <= 0:
        return 1
    scale = 10 ** math.floor(math.log10(value))
    return float(f"{next(step * scale for step in CLEAN_STEPS if step * scale >= value):.6g}")


def _json_text(value) -> str:
    return json.dumps(value, separators=(",", ":"))


def _merged(events: list[tuple], others: list[tuple]) -> list[tuple]:
    """`events` and the gap events `others` as one list in time order. At the same time an event comes
    first (a stable sort), as the sort of both lists together did."""
    return sorted(events + others, key=itemgetter(0)) if others else events


def _tray_texts(ctx: dict, experiment_id: int, tray_id: int, data: dict, built_at: float) -> tuple:
    """Tray `tray_id`'s answers as JSON text, made from its `data` (`_read_tray`) and then no longer
    needed: `(series, card)`. `series`: its plant area per cell over time, cut ready to draw, each
    cell with its own `top` (its largest area, rounded up to a clean number) and the tray with its
    `tray_top`, the top of its largest cell (#615). `card`: its entry in the overview, the total
    plant area over time (the sum of its cells' grown areas, the tag cell left out) and the number of
    its cells with plant in each photo. A tray with
    no plant anywhere is a gap in its total, never a total of 0. A tray seen only in photos where
    its tag was shared has a card with the reason and no plot."""
    head = ",".join(f"{_json_text(key)}:{_json_text(value)}" for key, value in (
        ("tray_id", tray_id), ("built_at", built_at), ("built_label", _local(int(built_at))),
        ("span", ctx["span"]), ("nights", ctx["nights"])))
    notes = _notes(experiment_id, tray_id, data)
    times = data["times"]
    if not times:
        # Its tag was shared in every photo it was seen in, so no reading of it is counted.
        card = _json_text({"cells": 0, "has_cells": False, "not_counted": "shared tag", "notes": notes})
        series = "{" + head + f',"cells":{{}},"tray_top":{_json_text(_clean_top(0))},"notes":{_json_text(notes)},"not_counted":"shared tag"' + "}"
        return series, card
    lost = ctx["read_times"] - set(times)
    others = _breaks(ctx, lost, times[0], times[-1])
    darks = ctx["darks"]
    pieces = []
    for cell, (is_tag, indexes, pixels, areas, flags) in data["cells"].items():
        first_green, first_seen = _first_green(times, indexes, pixels, flags)
        worked = any(px >= 0 for px in pixels)
        status = ("tag cell" if is_tag else "not worked out" if not worked
                  else "no green yet" if first_green is None
                  else "green at first reading" if first_green == first_seen else "green")
        events = []
        if not is_tag:
            for index, px, area, flag in zip(indexes, pixels, areas, flags):
                t = times[index]
                events.append((t, "unworked") if px < 0 else (t, "over" if flag & 1 else "point", area) if px else (t, "gap"))
            events = _merged(events, others)
        # A reading's grown area far above the fixed one, counted for a written note, but not for a cell
        # whose number was not worked out.
        flagged = sum(1 for px, flag in zip(pixels, flags) if px >= 0 and flag & 2)
        pieces.append(f"{_json_text(cell)}:" + _json_text({
            **_cut(events, darks), "status": status, "flagged_photos": flagged,
            "first_green": None if first_green is None else {"time": first_green, "label": _local(first_green)},
            # This cell's own axis: its largest area of any reading drawn, the tag cell none (#615).
            "top": None if is_tag else _clean_top(max((a for px, a in zip(pixels, areas) if px > 0), default=0))}))
    series = ("{" + head + ',"cells":{' + ",".join(pieces) + f'}},"tray_top":{_json_text(_clean_top(data["cell_top"] or 0))},'
              f'"notes":{_json_text(notes)}' + "}")
    totals = [(t, "unworked") if total != total else (t, "point", total) if total else (t, "gap")
              for t, total in zip(times, data["totals"])]
    greens = [(t, "unworked") if green < 0 else (t, "point", green) for t, green in zip(times, data["greens"])]
    card = _json_text({"cells": data["max_n"], "has_cells": data["has_cells"],
                       "total": _cut(_merged(totals, others), darks), "green": _cut(_merged(greens, others), darks),
                       "notes": notes,
                       # The tray's latest photo, not its latest number: total None is not worked out.
                       "last": {"time": times[-1], "label": _local(times[-1]), "total": data["last_total"]}})
    return series, card


# Of the percent a build shows, reading the photos takes this many and writing the texts the rest up
# to 99. The split follows where a build spends its time (3 s of 4 at 5,000 photos, profile in #613);
# it is for the bar, not a measurement of anything.
READ_SHARE = 75


def _build_growth(experiment_id: int, built_at: float, progress=None) -> tuple[dict[str, str], int]:
    """The JSON text of the overview (key "overview") and of each tray's curves (key: its ID) of an
    experiment. Every tray's readings are reduced into compact arrays, a window of photos at a time
    (`_read_trays`); then each tray in turn is written out as text and its arrays let go (#613). The
    one top the overview's plots share, the largest tray total, needs every tray: only each tray's
    largest is kept, and it is put into the overview's text at the end (#615). `progress(percent)`, when given, is told how far the build has
    got: reading the windows counts as the first READ_SHARE percent, writing the trays' texts as the
    rest up to 99, so it is never 100 before the numbers are kept. Returns the texts and how many lit
    photos had not been read when the build began."""
    say = progress or (lambda percent: None)
    ctx = _context(experiment_id)
    texts, cards, total_top = {}, {}, None
    trays = _read_trays(experiment_id, ctx, database.experiment_tray_ids(experiment_id),
                        lambda done, total: say(READ_SHARE * done // total))
    tray_count = len(trays)  # once: `trays` shrinks as each tray is written
    for written, tray_id in enumerate(sorted(trays)):
        say(READ_SHARE + (99 - READ_SHARE) * written // tray_count)
        if GROWTH_WINDOW_DELAY_S:
            time.sleep(GROWTH_WINDOW_DELAY_S)
        data = trays.pop(tray_id)
        if not data["times"] and not data["shared"]:
            continue  # only in photos left out for light: no card
        if data["total_top"] is not None and (total_top is None or data["total_top"] > total_top):
            total_top = data["total_top"]
        texts[str(tray_id)], cards[tray_id] = _tray_texts(ctx, experiment_id, tray_id, data, built_at)
        del data
    head = ",".join(f"{_json_text(key)}:{_json_text(value)}" for key, value in (
        ("built_at", built_at), ("built_label", _local(int(built_at))), ("photos", len(ctx["photos"])),
        ("span", ctx["span"]), ("nights", ctx["nights"])))
    trays = ",".join(f"{_json_text(str(tray_id))}:{cards[tray_id]}" for tray_id in sorted(cards))
    texts["overview"] = "{" + head + f',"total_top":{_json_text(_clean_top(total_top or 0))},"trays":{{' + trays + "}}"
    images.release_freed_memory()  # the arrays are gone: hand the pages back (the app stays small, #348)
    return texts, ctx["waiting"]


# The numbers are made in a background thread (one at a time for an experiment) and kept as JSON
# text (about 230 kB a tray for 3,800 photos, where the same lists in Python took about 5 times as
# much) in memory only. The first version read every photo with `database.tray_readings` (4 ms a
# photo) and held a tuple for every cell of every photo: 2 GB for a month of photos a minute (#613,
# where the timings and memory of both are). A request never waits for a build: it is answered with
# the numbers when they are kept, else with 202 and how far the build has got. The numbers are reused
# for GROWTH_KEPT_S whatever photos are read meanwhile (Aaron, 2026-12-01); the first request after
# that makes them again, and the Refresh button makes them at once. That hour applies only while the
# experiment runs or a lit photo of it is still to be read: the numbers of a stopped experiment with
# every photo read are kept until the app restarts. The latest two experiments are kept.
GROWTH_KEPT_S = 3600.0
_growth_kept: dict[tuple, dict] = {}
# Key to the build running or waiting its turn: its `percent`, `turn`, `started` (when its build began,
# None while it waits), `again` (a photo newer than the build was found: one more build follows) and
# `thread`.
_growth_running: dict[tuple, dict] = {}
# Key to `(why its last build failed, when)`, until a Refresh tries again or GROWTH_KEPT_S has passed.
_growth_failed: dict[tuple, tuple[str, float]] = {}
# Held only to read or write the dicts above, never while a build runs or a request waits. The
# condition is on the same lock: a build waits on it for its turn.
_growth_guard = threading.Lock()
_growth_turn = threading.Condition(_growth_guard)
_growth_turns = itertools.count()


class _Unknown(LookupError):
    """A missing experiment or tray, in plain words: the one lookup the routes answer with 404. A
    KeyError or IndexError from a bug in the build is not this, and is not hidden as a 404."""


def _plain_reason(exc: Exception) -> str:
    """Why a build failed, for the page: always the same plain sentence, with a short cause only
    for the few that a researcher can act on. The exception's own text is for the log."""
    if isinstance(exc, sqlite3.OperationalError) and "locked" in str(exc):
        return "The plots could not be made. The rig database was busy."
    if isinstance(exc, MemoryError):
        return "The plots could not be made. The rig ran out of memory."
    return "The plots could not be made."


def _run_build(key: tuple, experiment_id: int, running: dict) -> None:
    """The build thread. One build runs at a time on the rig, whatever the experiment: three long
    experiments built at once would hold three builds in memory on a 4 GB Pi, so a build waits its
    turn (first asked, first built). It makes the numbers and keeps them, and makes them once more
    when a Refresh found a photo newer than the build; or it records why it could not. `built_at` is
    when the build began, so the numbers never claim a photo newer than it could see. A build that
    fails is not kept. However it ends, nothing is left running."""
    failure = None
    try:
        with _growth_turn:
            while min(other["turn"] for other in _growth_running.values()) != running["turn"]:
                _growth_turn.wait()
        while True:
            started = time.time()
            with _growth_guard:
                running.update(started=started, again=False, percent=0)
            texts, waiting = _build_growth(experiment_id, started, lambda percent: running.update(percent=percent))
            with _growth_guard:
                _growth_kept.pop(key, None)
                while len(_growth_kept) >= 2:
                    del _growth_kept[next(iter(_growth_kept))]
                _growth_kept[key] = {"built_at": started, "texts": texts, "waiting": waiting}
                if not running["again"]:
                    _growth_running.pop(key, None)  # decided with the last look at `again`: a Refresh is never lost
                    return
    except Exception as exc:  # noqa: BLE001 - whatever it was, the page is told in plain words
        _log.exception("The growth plots of experiment %s could not be made", experiment_id)
        failure = _plain_reason(exc)
    finally:
        with _growth_turn:
            if failure is not None:
                _growth_failed[key] = (failure, time.time())
            if _growth_running.get(key) is running:
                del _growth_running[key]
            _growth_turn.notify_all()


def _growth_state(experiment_id: int, *, refresh: bool = False) -> tuple:
    """Where the experiment's numbers stand, never waiting for a build: `("kept", entry, up_to_date)`
    with the entry (`built_at`, and `texts`: the JSON text of the overview, key "overview", and of
    each tray's curves, key: its ID), `("making", percent, waiting)` while a build runs (`waiting`:
    another experiment's build has the turn) or `("failed", reason)`. A build is started in the
    background when there is none and the numbers are not kept or are older than GROWTH_KEPT_S; a
    refresh starts one when a photo is newer than the numbers (`up_to_date` is True when none is) and
    clears an earlier failure. A refresh asked while a build runs joins it, unless a photo is newer
    than that build began: then one more build follows it. A failure is answered until a refresh or
    until GROWTH_KEPT_S has passed. `_Unknown` for an experiment that is not there."""
    try:
        experiment = database.get_experiment(experiment_id)
    except LookupError as exc:
        raise _Unknown(f"There is no experiment {experiment_id}.") from exc
    asked = time.time()
    key = (database.db_path(), experiment_id)
    newest = None
    if refresh:
        # Always asked, never only when numbers are kept: None here means the experiment has no photo.
        # One index seek, made before the guard so no request waits on the database for the others.
        taken = database.newest_photo_time(experiment_id)
        newest = None if taken is None else _epoch(taken)
    with _growth_guard:
        running = _growth_running.get(key)
        if running is not None:
            if refresh and newest is not None and running["started"] is not None and newest > running["started"]:
                running["again"] = True
            turns = [other["turn"] for other in _growth_running.values()]
            return ("making", running["percent"], running["turn"] != min(turns))
        kept = _growth_kept.get(key)
        if refresh:
            _growth_failed.pop(key, None)
            if kept is not None and (newest is None or newest <= kept["built_at"]):
                return ("kept", kept, True)
        else:
            # The hour applies while the experiment runs, or a lit photo was still to be read when the
            # numbers were made. Otherwise nothing can change them: they are kept until the app restarts
            # (Aaron, 2026-12-01).
            if kept is not None:
                final = experiment["state"] != "running" and kept["waiting"] == 0
                if final or asked - kept["built_at"] < GROWTH_KEPT_S:
                    return ("kept", kept, False)
            failed = _growth_failed.get(key)
            if failed is not None:
                if asked - failed[1] < GROWTH_KEPT_S:
                    return ("failed", failed[0])
                del _growth_failed[key]  # long enough: one busy moment must not stick
        running = {"percent": 0, "turn": next(_growth_turns), "started": None, "again": False}
        waiting = bool(_growth_running)
        # Registered only once the thread is running: a thread that could not start leaves nothing behind.
        thread = threading.Thread(
            target=_run_build, args=(key, experiment_id, running), name=f"growth-{experiment_id}", daemon=True)
        thread.start()
        running["thread"] = thread
        _growth_running[key] = running
        return ("making", 0, waiting)


def _json(text: str, status: int = 200) -> Response:
    return Response(text, status_code=status, media_type="application/json")


def _not_ready(state: tuple) -> Response | None:
    """The answer for numbers that are not kept: 202 with the percent while they are made (and
    `waiting` while another experiment's build has the turn), or the reason a build failed (status
    200, `making` false). None when they are kept."""
    if state[0] == "making":
        return _json(json.dumps({"making": True, "percent": state[1], **({"waiting": True} if state[2] else {})}), 202)
    if state[0] == "failed":
        return _json(json.dumps({"making": False, "failed": state[1]}))
    return None


@router.get("/api/data/growth/overview")
def growth_overview_route(experiment: int) -> Response:
    try:
        state = _growth_state(experiment)
    except _Unknown as exc:
        raise HTTPException(404, str(exc)) from exc
    return _not_ready(state) or _json(state[1]["texts"]["overview"])


@router.post("/api/data/growth/refresh")
def growth_refresh(experiment: int) -> Response:
    """Make the Growth numbers again now, in the background: 202 with the percent. When no photo is
    newer than the numbers nothing is done: the overview, with its `built_at` and `up_to_date` true."""
    try:
        state = _growth_state(experiment, refresh=True)
    except _Unknown as exc:
        raise HTTPException(404, str(exc)) from exc
    return _not_ready(state) or _json(
        json.dumps({**json.loads(state[1]["texts"]["overview"]), "up_to_date": state[2]}, separators=(",", ":")))


@router.get("/api/data/growth")
def growth(experiment: int, tray: int) -> Response:
    try:
        state = _growth_state(experiment)
    except _Unknown as exc:
        raise HTTPException(404, str(exc)) from exc
    if (answer := _not_ready(state)) is not None:
        return answer
    if str(tray) not in state[1]["texts"]:
        raise HTTPException(404, f"Tray {tray} was not found in the photos of this experiment.")
    return _json(state[1]["texts"][str(tray)])
