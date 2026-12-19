"""#668 output A/B: the tray tag's side and area, rig before Helios, Helios, rig after Helios,
against callipers (39.95 mm, 1,596 mm2), by position on the chamber table.

Rig: project detector (npec_rig.tags.detect_tags, tray-tag settings for tags 0-299), 4 corners, mean
side px, shoelace polygon area px. Converted with the rig's own calibration scale field of that
photo (capture.calibration in rig.db): mm/px at the tag centre, mm2/px = its square. Table position:
the calibration's corner-tag table frame (fractions u, v) times the table span in mm, the span being
the corner-tag centre spacing converted by the same scale field (position only; see notes in
results/tags.md). Repeat spread: same measurement on lit, non-excluded stills in the 30 min before
each before-photo. Helios: s1/helios_scale.csv, side and area px with Helios's own psx/psy.

Usage: PYTHONPATH=<worktree>/src python tag_compare.py
"""
import csv
import json
import math
import sqlite3
import statistics
import sys
from datetime import datetime, timedelta
from multiprocessing import Pool
from pathlib import Path

import cv2
import numpy as np

from npec_rig.calibration import build_table_frame
from npec_rig.calibration_store import load_calibration
from npec_rig.tags import detect_tags, tag_area_px, tag_side_px

HOME = Path.home() / "temp.nobackup"
APP = HOME / "444-reprocess-app"
STILLS = APP / "experiments/2026-10-22_df206967/stills"
OUT = HOME / "npec-668-data/tags"
CACHE = OUT / "detections_cache.json"
HERE = Path(__file__).resolve().parent
BRACKET = json.loads((HERE.parent / "round3-helios/bracket.json").read_text())
# one after-photo per date (after_photo.py), replacing each tray's first-back photo
_AFTER = {r["date"]: r for r in csv.DictReader(open(HOME / "npec-668-data/after_photos.csv"))}
for _b in BRACKET:
    _b["first_back_path"] = _b["after_path"]
    _b["after_path"] = _AFTER[_b["date"]]["photo_path"]
    _b["after_at"] = _AFTER[_b["date"]]["time_utc"]
    _b["after_id"] = int(_AFTER[_b["date"]]["capture_id"])
SCALE_CSV = HOME / "npec-668-data/s1/helios_scale.csv"
CALLIPER_MM = 39.95
CALLIPER_MM2 = 1596.0
CENTRE = (4576.0, 3472.0)
TRAYS = range(1, 8)
CORNERS = {"TL": 450, "TR": 451, "BL": 452, "BR": 455}


def photo_file(path):
    return APP / (path + ".jpg")


def detect_one(path):
    """Tray tags 0-299 of one photo: {id: corners}. Runs in a worker."""
    cv2.setNumThreads(1)
    bgr = cv2.imread(str(photo_file(path)))
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    del bgr
    out = {}
    for d in detect_tags(rgb):
        if 0 <= d.tag_id < 300:
            out[str(d.tag_id)] = [list(map(float, c)) for c in d.corners]
    return path, out


def main():
    db = sqlite3.connect(f"file:{APP / 'rig.db'}?mode=ro", uri=True)
    db.row_factory = sqlite3.Row

    def cap_by_path(p):
        return db.execute("select id,taken_at,calibration from capture where path=?", (p,)).fetchone()

    # photos needed: before/after of the bracket, and the repeats before each before-photo
    repeats = {}  # before_path -> [paths]
    for b in BRACKET:
        bp = b["before_path"]
        if bp in repeats:
            continue
        t = datetime.fromisoformat(b["before_at"])
        rows = db.execute(
            "select c.path,c.taken_at from capture c left join exclusion e on e.capture_id=c.id "
            "where c.purpose='capture' and c.taken_at>=? and c.taken_at<? and e.name is null "
            "order by c.taken_at",
            ((t - timedelta(minutes=30)).isoformat(), t.isoformat()),
        ).fetchall()
        repeats[bp] = [r["path"] for r in rows if photo_file(r["path"]).exists()]
        print(bp, "repeat photos", len(repeats[bp]), flush=True)
    need = {b[k] for b in BRACKET for k in ("before_path", "after_path")}
    for v in repeats.values():
        need.update(v)
    cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    todo = sorted(p for p in need if p not in cache)
    print("photos to detect", len(todo), "of", len(need), flush=True)
    if todo:
        with Pool(4) as pool:
            for i, (p, res) in enumerate(pool.imap_unordered(detect_one, todo)):
                cache[p] = res
                CACHE.write_text(json.dumps(cache))
                print(i + 1, "/", len(todo), p, len(res), "tags", flush=True)

    frames = {}

    def frame_for(path):
        cal = cap_by_path(path)["calibration"]
        if cal not in frames:
            art = load_calibration(APP / "calibration" / f"{cal}.json")
            tf = build_table_frame(art.corner_baseline)
            sf = art.scale_field
            cen = {k: np.mean(np.array(art.corner_baseline.corners_by_id[i]), axis=0) for k, i in CORNERS.items()}

            def edge_mm(a, b):
                mid = (cen[a] + cen[b]) / 2
                return float(np.linalg.norm(cen[a] - cen[b]) * sf.mm_per_px(*mid))

            span_w = (edge_mm("TL", "TR") + edge_mm("BL", "BR")) / 2
            span_h = (edge_mm("TL", "BL") + edge_mm("TR", "BR")) / 2
            frames[cal] = (cal, sf, tf, span_w, span_h)
        return frames[cal]

    def measure(path, tray):
        c = cache[path].get(str(tray))
        if c is None:
            return None
        corners = tuple(tuple(x) for x in c)
        cal, sf, tf, sw, sh = frame_for(path)
        cx, cy = np.mean(np.array(corners), axis=0)
        mmpp = sf.mm_per_px(cx, cy)
        side, area = tag_side_px(corners), tag_area_px(corners)
        u, v = tf.to_fraction(cx, cy)
        return dict(side_px=side, area_px=area, side_mm=side * mmpp, area_mm2=area * mmpp ** 2,
                    px_per_mm_cal=1 / mmpp, tag_px_per_mm=side / CALLIPER_MM,
                    table_x_mm=u * sw, table_y_mm=v * sh, r=math.hypot(cx - CENTRE[0], cy - CENTRE[1]),
                    cal=cal, span=(sw, sh), cx=cx, cy=cy)

    rows = []
    for b in BRACKET:
        tray, date = b["tray_tag"], b["date"]
        reps = [m for m in (measure(p, tray) for p in repeats[b["before_path"]]) if m]
        n = len(reps)
        sd_a = statistics.stdev([m["area_mm2"] for m in reps]) if n > 1 else ""
        sd_s = statistics.stdev([m["side_mm"] for m in reps]) if n > 1 else ""
        base = dict(tray=tray, date=date)
        for role, key in (("before", "before_path"), ("after", "after_path")):
            m = measure(b[key], tray)
            if m is None:
                print("MISSING tag", tray, date, role, b[key])
                continue
            rows.append(dict(base, role=role, image_variant="rig", scale="rig calibration",
                             side_mm=m["side_mm"], area_mm2=m["area_mm2"],
                             area_err_pct=100 * (m["area_mm2"] / CALLIPER_MM2 - 1),
                             side_err_mm=m["side_mm"] - CALLIPER_MM,
                             table_x_mm=m["table_x_mm"], table_y_mm=m["table_y_mm"],
                             r_from_centre_px=m["r"], n_repeat=n, repeat_sd=sd_a, repeat_sd_side_mm=sd_s,
                             side_px=m["side_px"], area_px=m["area_px"], px_per_mm=m["px_per_mm_cal"],
                             tag_px_per_mm=m["tag_px_per_mm"], photo=b[key], calibration=m["cal"],
                             table_span_w_mm=m["span"][0], table_span_h_mm=m["span"][1]))
    pos = {(r["tray"], r["date"], r["role"]): r for r in rows}
    for r in csv.DictReader(open(SCALE_CSV)):
        tray, date = int(r["tray_tag"]), r["date"]
        side_px, area_px = float(r["tag_side_px"]), float(r["tag_area_px"])
        psx, psy = float(r["psx"]), float(r["psy"])
        side_mm = side_px * math.sqrt(psx * psy)
        area_mm2 = area_px * psx * psy
        bef = pos.get((tray, date, "before"), {})
        rows.append(dict(tray=tray, date=date, role="helios", image_variant=r["image_variant"],
                         scale="Helios own (psx, psy)", side_mm=side_mm, area_mm2=area_mm2,
                         area_err_pct=100 * (area_mm2 / CALLIPER_MM2 - 1), side_err_mm=side_mm - CALLIPER_MM,
                         table_x_mm="", table_y_mm="", r_from_centre_px="", n_repeat="", repeat_sd="",
                         repeat_sd_side_mm="", side_px=side_px, area_px=area_px,
                         px_per_mm=float(r["own_px_per_mm"]), tag_px_per_mm=side_px / CALLIPER_MM,
                         photo=r["scan"], calibration="", table_span_w_mm="", table_span_h_mm=""))
    rows.sort(key=lambda r: (r["date"], r["tray"], ["before", "helios", "after"].index(r["role"]), r["image_variant"]))
    fields = ["tray", "date", "role", "image_variant", "side_mm", "area_mm2", "area_err_pct", "side_err_mm",
              "table_x_mm", "table_y_mm", "r_from_centre_px", "n_repeat", "repeat_sd", "repeat_sd_side_mm",
              "scale", "side_px", "area_px", "px_per_mm", "tag_px_per_mm", "photo", "calibration",
              "table_span_w_mm", "table_span_h_mm"]
    with open(OUT / "tag_compare.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items() if k in fields} | {})
    print("rows", len(rows))


if __name__ == "__main__":
    main()
