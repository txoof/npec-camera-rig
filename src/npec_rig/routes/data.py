"""The Data page (#64): time lapse videos of an experiment's trays. Exports move here later."""

from datetime import date, datetime, timedelta, timezone
from typing import Literal

from fastapi import APIRouter, HTTPException, Request, Response
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel

from npec_rig import cell_crops, database, timelapse, tray_readings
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
