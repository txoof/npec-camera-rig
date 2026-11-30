"""The Data page (#64): time lapse videos of an experiment's trays. Exports move here later."""

from datetime import date, datetime, timedelta, timezone
from typing import Literal

from fastapi import APIRouter, HTTPException, Request, Response
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel

from npec_rig import cell_crops, database, exclusions, timelapse, tray_readings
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
    tab = tab if tab in ("timelapse", "export", "cellcrops") else "timelapse"
    context = {"nav_active": "data", "tab": tab, "experiments": started, "experiment": chosen, "trays": [],
               # As ui.choices options: value, text, detail.
               "methods": [(m["key"], m["name"], "") for m in tray_readings.AREA_METHODS],
               "per_hour": [(str(n), f"{n} per hour", "") for n in timelapse.PER_HOUR],
               "unavailable": timelapse.unavailable(), "latest": timelapse.latest()}
    # As ui.field_button choice options: value, text, detail. Trays are 4 x 5, 2 x 2 or 1 x 1.
    context["cell_options"] = [("tray", "Whole tray", "")] + [
        (f"{col}{row}", f"Cell {col}{row}", "") for col in "ABCD" for row in range(1, 6)]
    if chosen is not None:
        context["trays"] = timelapse.experiment_trays(chosen["id"])
        context["tray_options"] = [(str(t), f"Tray {t}", "") for t in context["trays"]] + (
            [(timelapse.ALL_TRAYS, "All trays", "one video per tray, in one zip")] if len(context["trays"]) > 1 else [])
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
# Photos left out because the lights were off or changing: a curve is joined across them.
DARK = ("lights off", "light changing")


def _epoch(taken_at: str) -> int:
    return int(datetime.fromisoformat(taken_at).timestamp())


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
               database.tray_readings(capture["id"], history=False))


def _cut(events: list[tuple], darks: list[int]) -> dict:
    """Cut one series into what the page draws, from its events: `(time, "point", area)`, `(time, "gap")` for a photo where no plant was seen, which the curve is
    never joined across. `darks`:
    the times of every photo of the experiment left out for light, which the curve is joined across
    whether or not the tray was read in them."""
    runs, joins, gaps = [], [], []
    run, last = None, None
    # `open_end`: no gap since the last reading; `dark_since`: photos left out for light since it.
    open_end = dark_since = in_gap = False
    for event in sorted(events + [(t, "dark") for t in darks], key=lambda e: e[0]):
        kind = event[1]
        if kind == "gap":
            run, open_end, dark_since = None, False, False
            if in_gap:
                gaps[-1][1] = event[0]
            else:
                gaps.append([event[0], event[0]])
        elif kind == "dark":
            run, dark_since = None, True
        else:
            point = [event[0], event[2]]
            if open_end and dark_since:
                joins.append([last, point])
            if run is None:
                run = []
                runs.append(run)
            run.append(point)
            last, open_end, dark_since = point, True, False
        in_gap = kind == "gap"
    return {"runs": runs, "joins": joins, "gaps": gaps}


# Photos in a row with plant in a cell for its first green. A decision (Aaron, 2026-11-20), not a
# measurement: tray 9 C4, C5, D4, D5 and tray 8 B1 of experiment 4 read 1 or 2 tiny detections in
# one photo that never grew, and the first green is the start of the plant that stayed.
GREEN_IN_A_ROW = 3


def _local(t: int) -> str:
    """A time in Dutch local time for the page, such as "18 Nov 09:04"."""
    local = datetime.fromtimestamp(t, timezone.utc).astimezone(timelapse.CHAMBER_TIME)
    return f"{local.day} {local:%b %H:%M}"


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


def growth_series(experiment_id: int, tray_id: int) -> dict:
    """Tray `tray_id`'s plant area per cell over time, by grow from leaf cores, cut ready to draw
    (#441). Times are epoch seconds (UTC). LookupError for an experiment or tray that is not there."""
    database.get_experiment(experiment_id)
    photos = list(_scan(experiment_id))
    events: dict[str, list[tuple]] = {}
    seen: dict[str, list[tuple[int, int]]] = {}
    tags: set[str] = set()
    for t, name, read in photos:
        tray = next((x for x in (read["trays"] if read else []) if x["tray_id"] == tray_id), None)
        for cell in (tray["cells"] if tray and name not in DARK else []):
            series = events.setdefault(cell["cell"], [])
            if cell["holds"] == "tag":
                tags.add(cell["cell"])
                continue
            series.append((t, "point", cell["grown_area_mm2"]) if cell["grown_plant_px"] else (t, "gap"))
            seen.setdefault(cell["cell"], []).append((t, cell["grown_plant_px"]))
    darks = [t for t, name, _ in photos if name in DARK]
    cells = {}
    for cell, series in events.items():
        first = _first_green(seen.get(cell, []))
        status = ("tag cell" if cell in tags else "no green yet" if first is None
                  else "green at first reading" if first == seen[cell][0][0] else "green")
        cells[cell] = {**_cut(series, darks), "status": status,
                       "first_green": None if first is None else {"time": first, "label": _local(first)}}
    return {"tray_id": tray_id, "nights": _nights(photos), "cells": cells}


def growth_overview(experiment_id: int) -> dict:
    """Every tray's total plant area over time (the sum of its cells' grown areas, the tag cell left
    out) and the number of its cells with plant in each photo, cut ready to draw (#441). A 1 x 1
    tray has no cells: it counts as one. LookupError for an experiment that is not there."""
    database.get_experiment(experiment_id)
    photos = list(_scan(experiment_id))
    totals: dict[int, list[tuple]] = {}
    greens: dict[int, list[tuple]] = {}
    sizes: dict[int, int] = {}
    for t, name, read in photos:
        for tray in (read["trays"] if read and name not in DARK else []):
            parts = [(c["grown_plant_px"], c["grown_area_mm2"]) for c in tray["cells"] if c["holds"] != "tag"] or [
                (tray["grown_plant_px"], tray["grown_area_mm2"])]
            sizes[tray["tray_id"]] = max(sizes.get(tray["tray_id"], 0), len(parts))
            total = sum(area for px, area in parts if px)
            totals.setdefault(tray["tray_id"], []).append((t, "point", total) if total else (t, "gap"))
            greens.setdefault(tray["tray_id"], []).append((t, "point", sum(1 for px, _ in parts if px)))
    darks = [t for t, name, _ in photos if name in DARK]
    return {"nights": _nights(photos), "trays": {
        str(tray): {"cells": sizes[tray], "total": _cut(totals[tray], darks), "green": _cut(greens[tray], darks)}
        for tray in sorted(totals)}}


@router.get("/api/data/growth/overview")
def growth_overview_route(experiment: int) -> dict:
    try:
        return growth_overview(experiment)
    except LookupError as exc:
        raise HTTPException(404, str(exc)) from exc


@router.get("/api/data/growth")
def growth(experiment: int, tray: int) -> dict:
    try:
        return growth_series(experiment, tray)
    except LookupError as exc:
        raise HTTPException(404, str(exc)) from exc
