"""Metrology log 16.9 rerun for #395: the same undisturbed pairs and tray tables as script_a.py,
made for both plant-area rules stored in the finished Reprocess of experiment 18 (#444, #511),
instead of the green threshold alone. Reads a read-only copy of the finished Reprocess `rig.db`;
writes CSVs beside this file under OUT/<rule>/. None writes to a rig.

Rule-independent infrastructure (undisturbed pairs, chamber day/window) is analysis.py, unchanged
from script_a.py's import. The end date, shuffle windows, benchmark-from date and the 28 Oct
duplicate-tag skip are the same as script_a.py, so the two rules are compared on exactly the same
photos and the same pairs (the issue's own requirement).

Departures inherited from script_a.py (see its docstring; same reasoning applies here):
- Rule 5 app uptime: sidecar files are not available on this box either. Uptime is worked out from
  the app_start table (rows only from 2 Nov 16:19:27 UTC); the 10,187 earlier undisturbed pairs
  keep `uptime_known = False` and are kept in the main tables, reported separately in the "strict"
  tables (uptime known only). The 37 app-restart pairs that script_a.py's companion `restarts.py`
  found from the sidecars (22 to 28 Oct) are NOT removed here for the same reason: no sidecar copy
  was available for this rerun. This is a known, small gap against the published 16.9 headline
  figures (37 of about 193,000 pairs, documented there as well).
- Rule 8 slot: tray_reading.slot is NULL since the 2 Nov re-read; the slot is the nearest slot of
  the calibration's slot layout to the stored tray centre (tray_placement.nearest_slot), as 22.1.
- Tray 8 pairs whose earlier photo is before 22 Oct 09:34:53 UTC (benchmark put on, 16.5) are left out.
- Shuffle windows: blank start = 60 min before finish for shuffles 0 and 1 (as movements.py).

New for #395:
- Two rules read from the same tray_reading row: "fixed" (area_mm2, the green threshold 0.1, the
  only rule in the published 16.9) and "grown" (grown_area_mm2, grow from leaf cores, the
  production default since #373). A tray/pair is included under a rule only when that rule's own
  area (and, for the distance table, that rule's own plant centre) is not NULL; the two rules can
  therefore drop slightly different pairs for "no area".
- tray8_vs_distance.csv: one row per distinct undisturbed photo of tray 8, the rule's plant-pixel
  centre distance from the photo centre (9152x6944, centre 4576,3472 px, metrology log 26.1), for
  the scatter of 16.9's position note.
"""
import csv
import json
import math
import statistics
import sqlite3
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROUND2 = Path(__file__).resolve().parents[1]  # experiments/round2-run
REPO = ROUND2.parents[1]
sys.path.insert(0, str(ROUND2))
import analysis  # noqa: E402

sys.path.insert(0, str(REPO / "src"))
from npec_rig.tray_placement import nearest_slot  # noqa: E402

HOME = Path.home()
OUT_ROOT = HOME / "temp.nobackup/scratch/395-steadiness-rerun"  # outputs, not kept in the repository
DB = HOME / "temp.nobackup/444-amd-reprocess/ac-testing/var/lib/npec-rig/rig.db"
RECORD = ROUND2 / "sessions/shuffle-record-2026-10-22.csv"
SLOTS = json.loads((HOME / "temp.nobackup/444-amd-reprocess/ac-testing/var/lib/npec-rig/calibration"
                     "/validations/slot-layouts/20261022T072523939958.json").read_text())["slots"]
EXP = 18
UTC = timezone.utc
END = datetime(2026, 11, 9, 10, 40, tzinfo=UTC)  # photos after 10:40 UTC not used, as script_a.py
DUP = (datetime(2026, 10, 28, 8, 47, 53, tzinfo=UTC), datetime(2026, 10, 28, 8, 50, 2, tzinfo=UTC))  # rule 9
NO_START, PAD = timedelta(minutes=60), timedelta(minutes=15)
BAD_WARN = {"no tag", "tag seen, tray not found in the photo", "two tags in one tray outline"}
BENCH_FROM = datetime(2026, 10, 22, 9, 34, 53, tzinfo=UTC)  # 16.5, 17.2
BENCH, PLANTS, EMPTY = 8, range(1, 8), range(9, 13)
ROUND2_END = "2026-11-05"
PHOTO_W, PHOTO_H = 9152, 6944  # photo_size.py, metrology log 26.1
CENTRE_PX = (PHOTO_W / 2, PHOTO_H / 2)

# key -> (area column, plant-centre x column, plant-centre y column, label for the write-up)
RULES = {
    "fixed": ("fixed_area", "fixed_cx", "fixed_cy", "green threshold, 0.1 (fixed green cutoff)"),
    "grown": ("grown_area", "grown_cx", "grown_cy", "grow from leaf cores, core 0.07"),
}

# key -> (cell_reading area column, cell_reading over_other_cells column)
CELL_COLS = {
    "fixed": ("area_mm2", "over_other_cells"),
    "grown": ("grown_area_mm2", "grown_over_other_cells"),
}


def T(s):
    return datetime.fromisoformat(s)


def chamber_utc(date, clock):
    return datetime.fromisoformat(f"{date}T{clock}").replace(tzinfo=analysis.CHAMBER).astimezone(UTC)


def shuffle_windows():
    out = []
    for r in csv.DictReader(RECORD.open()):
        fin = chamber_utc(r["date"], r["finish"])
        st = chamber_utc(r["date"], r["start"]) if r["start"] else fin - NO_START
        out.append((int(r["shuffle"]), st - PAD, fin + PAD))
    return out


def load():
    c = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    c.row_factory = sqlite3.Row
    starts = sorted(T(r[0]) for r in c.execute("SELECT started_at FROM app_start"))
    excl = {r[0]: r[1] for r in c.execute("SELECT capture_id, name FROM exclusion")}
    photos = []
    for r in c.execute("SELECT c.*, r.status FROM capture c LEFT JOIN tray_read r ON r.capture_id=c.id"
                        " WHERE c.experiment_id=? AND c.purpose='capture' ORDER BY c.taken_at", (EXP,)):
        t = T(r["taken_at"])
        if t >= END:
            continue
        before = [s for s in starts if s <= t]
        photos.append({"capture_id": r["id"], "path": r["path"], "taken_at": t, "status": r["status"] or "not read",
                       "calibration": r["calibration"], "lens_position": r["lens_position"],
                       "flags": json.loads(r["flags"] or "[]"),
                       "app_up_s": (t - before[-1]).total_seconds() if before else 10**9,
                       "uptime_known": bool(before), "exclusion": excl.get(r["id"])})
    reads = defaultdict(lambda: defaultdict(list))
    for r in c.execute(
            "SELECT t.capture_id, t.tray_id, t.placement, t.centre_x_px, t.centre_y_px,"
            " t.area_mm2, t.plant_centre_x_px, t.plant_centre_y_px,"
            " t.grown_area_mm2, t.grown_plant_centre_x_px, t.grown_plant_centre_y_px,"
            " t.warnings FROM tray_reading t JOIN capture c ON c.id=t.capture_id"
            " WHERE c.experiment_id=? AND t.tray_id IS NOT NULL", (EXP,)):
        reads[r[0]][r[1]].append({
            "slot": nearest_slot(r[3], r[4], SLOTS)[0],
            "fixed_area": r[5], "fixed_cx": r[6], "fixed_cy": r[7],
            "grown_area": r[8], "grown_cx": r[9], "grown_cy": r[10],
            "placement": r[2], "warnings": set(json.loads(r[11] or "[]"))})
    events = [T(r[0]) for r in c.execute(
        "SELECT time_utc FROM camera_events WHERE COALESCE(detail,'') NOT LIKE '%synthetic camera%'")]
    return photos, reads, events, starts


def tray_ok(rs, rule):
    """Rule 8 for one photo, one plant-area rule: (reading or None, reason)."""
    area_f, cx_f, cy_f, _ = RULES[rule]
    if not rs:
        return None, "tray not read"
    if len(rs) > 1:
        return None, "tag on two trays"
    r = rs[0]
    if r["placement"] != "placed":
        return None, "placement not placed"
    bad = r["warnings"] & BAD_WARN
    if bad:
        return None, "warning " + sorted(bad)[0]
    if r[area_f] is None:
        return None, "no area"
    return {"slot": r["slot"], "area": r[area_f], "cx": r[cx_f], "cy": r[cy_f],
            "warnings": r["warnings"]}, None


def pct(xs, q):
    o = sorted(xs)
    return o[min(len(o) - 1, max(0, math.ceil(q * len(o)) - 1))]


def stats(changes):
    a = [abs(x) for x in changes]
    return {"pairs": len(a), "median_abs": round(statistics.median(a), 3), "p95_abs": round(pct(a, 0.95), 3),
            "rms": round(math.sqrt(sum(x * x for x in changes) / len(changes)), 3), "largest_abs": round(max(a), 3)}


def area_sd(rs):
    seen = {}
    for r in rs:
        seen[r["before_id"]] = r["before_mm2"]
        seen[r["after_id"]] = r["after_mm2"]
    v = list(seen.values())
    return {"photos": len(v), "mean_mm2": round(statistics.fmean(v), 1), "sd_mm2": round(statistics.pstdev(v), 1),
            "sd_pct": round(100 * statistics.pstdev(v) / statistics.fmean(v), 2) if statistics.fmean(v) else None}


def write(out, name, rows):
    rows = list(rows)
    with (out / name).open("w", newline="") as f:
        if not rows:
            return
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def run_rule(rule, good, by_id):
    out = OUT_ROOT / rule
    out.mkdir(parents=True, exist_ok=True)
    tray_reason = Counter()
    rows = []  # one per tray per undisturbed pair, this rule's area
    centre_points = {}  # capture_id -> (day, slot, distance_px, area_mm2), tray 8 only
    for a, b in good:
        day, win = analysis.window(b["taken_at"])
        for tray in range(1, 13):
            ra, why_a = tray_ok(a["reads"].get(tray), rule)
            rb, why_b = tray_ok(b["reads"].get(tray), rule)
            why = why_a or why_b
            if not why and ra["slot"] != rb["slot"]:
                why = "slot changed"
            if not why and tray == BENCH and a["taken_at"] < BENCH_FROM:
                why = "tray 8 before the benchmark was put on (16.5)"
            if why:
                tray_reason[(tray, why)] += 1
                continue
            outside = "partly outside the photo" in (ra["warnings"] | rb["warnings"])
            tray_reason[(tray, "used, partly outside the photo" if outside else "used")] += 1
            mean = (ra["area"] + rb["area"]) / 2
            rows.append({"tray": tray, "day": day, "window": win, "slot": rb["slot"],
                         "before_id": a["capture_id"], "after_id": b["capture_id"],
                         "before_utc": a["taken_at"].isoformat(), "after_utc": b["taken_at"].isoformat(),
                         "before_path": a["path"], "after_path": b["path"],
                         "before_mm2": round(ra["area"], 2), "after_mm2": round(rb["area"], 2),
                         "change_mm2": round(rb["area"] - ra["area"], 3),
                         "change_pct": round(100 * (rb["area"] - ra["area"]) / mean, 4) if mean > 0 else None,
                         "partly_outside": outside, "uptime_known": b["uptime_known"]})
            if tray == BENCH:
                for end, r in ((a, ra), (b, rb)):
                    if r["cx"] is None or r["cy"] is None:
                        continue
                    dist = math.hypot(r["cx"] - CENTRE_PX[0], r["cy"] - CENTRE_PX[1])
                    centre_points[end["capture_id"]] = {
                        "capture_id": end["capture_id"], "taken_at": end["taken_at"].isoformat(),
                        "day": analysis.window(end["taken_at"])[0], "slot": r["slot"],
                        "distance_px": round(dist, 1), "area_mm2": round(r["area"], 2)}
    write(out, "tray_pair_reasons.csv", [{"tray": t, "reason": r, "pairs": n} for (t, r), n in sorted(tray_reason.items())])
    write(out, "tray_pairs_all.csv", rows)
    write(out, "tray8_vs_distance.csv", sorted(centre_points.values(), key=lambda r: r["taken_at"]))

    def grouped(sel, keyf, field="change_pct"):
        g = defaultdict(list)
        for r in rows:
            if sel(r) and r[field] is not None:
                g[keyf(r)].append(r)
        return g

    for tag, sel0 in (("", lambda r: True), ("strict_", lambda r: r["uptime_known"])):
        out_r = []
        for (d, slot), rs in sorted(grouped(lambda r: sel0(r) and r["tray"] == BENCH, lambda r: (r["day"], r["slot"])).items()):
            out_r.append({"day": d, "slot": slot, **stats([r["change_pct"] for r in rs]), **area_sd(rs)})
        write(out, f"{tag}tray8_day_slot.csv", out_r)

        out_r = []
        for slot, rs in sorted(grouped(lambda r: sel0(r) and r["tray"] == BENCH, lambda r: r["slot"]).items()):
            out_r.append({"slot": slot, **stats([r["change_pct"] for r in rs]), **area_sd(rs)})
        write(out, f"{tag}tray8_slot.csv", out_r)

        out_r = []
        for w, rs in sorted(grouped(lambda r: sel0(r) and r["tray"] == BENCH, lambda r: r["window"]).items()):
            out_r.append({"window": w, **stats([r["change_pct"] for r in rs])})
        allb = [r for r in rows if sel0(r) and r["tray"] == BENCH]
        out_r.append({"window": "all", **stats([r["change_pct"] for r in allb])})
        write(out, f"{tag}tray8_overall.csv", out_r)

        # Period table to match the published 16.9 breakdown (whole run / 22-25 Oct / 26 Oct-5 Nov / 6-9 Nov).
        def period(d):
            if d < "2026-10-26":
                return "22 to 25 Oct"
            if d <= "2026-11-05":
                return "26 Oct to 5 Nov"
            return "6 to 9 Nov"
        out_r = [{"period": "whole run", **stats([r["change_pct"] for r in allb])}]
        for p, rs in sorted(grouped(lambda r: sel0(r) and r["tray"] == BENCH, lambda r: period(r["day"])).items(),
                            key=lambda kv: ["22 to 25 Oct", "26 Oct to 5 Nov", "6 to 9 Nov"].index(kv[0])):
            out_r.append({"period": p, **stats([r["change_pct"] for r in rs])})
        write(out, f"{tag}tray8_period.csv", out_r)

        out_r = []
        for tray in PLANTS:
            g = grouped(lambda r: sel0(r) and r["tray"] == tray, lambda r: r["day"])
            days = sorted(g)
            med = {}
            for d in days:
                ph = {}
                for r in g[d]:
                    ph[r["before_id"]] = (T(r["before_utc"]), r["before_mm2"])
                    ph[r["after_id"]] = (T(r["after_utc"]), r["after_mm2"])
                ts = sorted(t for t, _ in ph.values())
                med[d] = (statistics.median(a for _, a in ph.values()), ts[len(ts) // 2])
            for i, d in enumerate(days):
                s = stats([r["change_pct"] for r in g[d]])
                gpm = gpct = None
                if i + 1 < len(days):
                    (a0, t0), (a1, t1) = med[d], med[days[i + 1]]
                    mins = (t1 - t0).total_seconds() / 60
                    gpm = (a1 - a0) / mins
                    gpct = 100 * gpm / a0 if a0 else None
                out_r.append({"tray": tray, "day": d, **s, "median_area_mm2": round(med[d][0], 1),
                              "next_day": days[i + 1] if i + 1 < len(days) else "",
                              "growth_mm2_per_min": round(gpm, 4) if gpm is not None else None,
                              "growth_pct_per_min": round(gpct, 5) if gpct is not None else None,
                              "rms_over_growth": round(s["rms"] / abs(gpct), 1) if gpct else None})
        write(out, f"{tag}plants_tray_day.csv", out_r)

        out_r = []
        for (tray, w), rs in sorted(grouped(lambda r: sel0(r) and r["tray"] in PLANTS, lambda r: (r["tray"], r["window"])).items()):
            out_r.append({"tray": tray, "window": w, **stats([r["change_pct"] for r in rs])})
        for tray in PLANTS:
            rs = [r for r in rows if sel0(r) and r["tray"] == tray and r["change_pct"] is not None]
            out_r.append({"tray": tray, "window": "all", **stats([r["change_pct"] for r in rs])})
        write(out, f"{tag}plants_tray_window.csv", out_r)

        out_r = []
        for (tray, d), rs in sorted(grouped(lambda r: sel0(r) and r["tray"] in EMPTY, lambda r: (r["tray"], r["day"]), "change_mm2").items()):
            out_r.append({"tray": tray, "day": d, **{k.replace("abs", "abs_mm2").replace("rms", "rms_mm2"): v
                          for k, v in stats([r["change_mm2"] for r in rs]).items()},
                          "median_area_mm2": round(statistics.median(r["after_mm2"] for r in rs), 1)})
        for tray in EMPTY:
            rs = [r for r in rows if sel0(r) and r["tray"] == tray]
            if not rs:
                continue
            out_r.append({"tray": tray, "day": "all", **{k.replace("abs", "abs_mm2").replace("rms", "rms_mm2"): v
                          for k, v in stats([r["change_mm2"] for r in rs]).items()},
                          "median_area_mm2": round(statistics.median(r["after_mm2"] for r in rs), 1)})
        write(out, f"{tag}empty_tray_day_mm2.csv", out_r)

    cols = ["tray", "day", "window", "slot", "before_id", "after_id", "before_utc", "after_utc", "before_path",
            "after_path", "before_mm2", "after_mm2", "change_mm2", "change_pct", "partly_outside"]
    for name, sel in (("largest20_tray8.csv", lambda r: r["tray"] == BENCH),
                      ("largest20_trays1-7.csv", lambda r: r["tray"] in PLANTS)):
        rs = sorted((r for r in rows if sel(r) and r["change_pct"] is not None), key=lambda r: -abs(r["change_pct"]))[:20]
        write(out, name, [{k: r[k] for k in cols} for r in rs])

    return rows


CELLS_FROM = datetime(2026, 11, 6, 12, 28, 0, tzinfo=UTC)  # as cells.py, cell areas stored from here
# Cell size bins, as experiments/round2-run/steadiness/cells.py.
SIZE_BINS = [(0, 0.001), (0.001, 1), (1, 5), (5, 10), (10, 20), (20, 50), (50, 100),
             (100, 200), (200, 500), (500, 1000), (1000, 5000)]


def cell_rows(rule, good):
    """One row per plant cell per undisturbed pair, trays 1 to 7, from CELLS_FROM, this rule's area.
    Tray-level inclusion (rule 8, same slot) mirrors tray_ok; a cell also needs this rule's own
    area in both photos and is counted apart (not dropped) when either photo marks it
    over_other_cells, as cells.py."""
    area_col, over_col = CELL_COLS[rule]
    c = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    cells = defaultdict(dict)  # capture_id -> {(tray, cell): (area, over)}
    q = (f"SELECT r.capture_id, r.tray_id, r.cell, r.{area_col}, r.{over_col} FROM cell_reading r"
         " JOIN capture c ON c.id=r.capture_id WHERE c.experiment_id=? AND r.holds='plant'"
         " AND r.tray_id BETWEEN 1 AND 7 AND c.taken_at >= ?")
    for cid, tray, cell, area, over in c.execute(q, (EXP, CELLS_FROM.isoformat())):
        cells[cid][(tray, cell)] = (area, over)
    rows = []
    for a, b in good:
        if a["taken_at"] < CELLS_FROM:
            continue
        for tray in range(1, 8):
            ra, why_a = tray_ok(a["reads"].get(tray), rule)
            rb, why_b = tray_ok(b["reads"].get(tray), rule)
            if why_a or why_b or ra["slot"] != rb["slot"]:
                continue
            ca, cb = cells.get(a["capture_id"], {}), cells.get(b["capture_id"], {})
            for key, (va, ova) in ca.items():
                if key[0] != tray or key not in cb:
                    continue
                vb, ovb = cb[key]
                if va is None or vb is None:
                    continue
                mean = (va + vb) / 2
                rows.append({"tray": tray, "cell": key[1], "day": analysis.window(b["taken_at"])[0],
                            "before_mm2": va, "after_mm2": vb, "change_mm2": vb - va,
                            "change_pct": 100 * (vb - va) / mean if mean > 0 else None,
                            "over": bool(ova or ovb)})
    return rows


def cell_tables(rule, rows):
    out = OUT_ROOT / rule
    write(out, "cell_pairs_all.csv", rows)
    clean = [r for r in rows if not r["over"]]

    out_r = []
    for tray in PLANTS:
        rs = [r for r in clean if r["tray"] == tray]
        if not rs:
            continue
        s = {k.replace("abs", "abs_mm2").replace("rms", "rms_mm2"): v
             for k, v in stats([r["change_mm2"] for r in rs]).items()}
        out_r.append({"tray": tray, **s})
    allc = [r["change_mm2"] for r in clean]
    if allc:
        s = {k.replace("abs", "abs_mm2").replace("rms", "rms_mm2"): v for k, v in stats(allc).items()}
        out_r.append({"tray": "all", **s})
    write(out, "cells_by_tray.csv", out_r)

    out_r = []
    for lo, hi in SIZE_BINS:
        rs = [r for r in clean if lo <= (r["before_mm2"] + r["after_mm2"]) / 2 < hi]
        if not rs:
            continue
        absmm2 = [abs(r["change_mm2"]) for r in rs]
        pcts = [abs(r["change_pct"]) for r in rs if r["change_pct"] is not None] if lo > 0 else []
        out_r.append({
            "bin_lo_mm2": lo, "bin_hi_mm2": hi, "pairs": len(rs),
            "median_abs_mm2": round(statistics.median(absmm2), 3),
            "p95_abs_mm2": round(pct(absmm2, 0.95), 3),
            "median_abs_pct": round(statistics.median(pcts), 2) if pcts else None,
            "p95_abs_pct": round(pct(pcts, 0.95), 2) if pcts else None})
    write(out, "cells_size_bins.csv", out_r)


def distance_regression(rule):
    """Per period: slope of tray 8 area against distance from the photo centre (16.9's position note)."""
    out = OUT_ROOT / rule
    rows = list(csv.DictReader((out / "tray8_vs_distance.csv").open()))

    def period(d):
        if d < "2026-10-26":
            return "22 to 25 Oct"
        if d <= "2026-11-05":
            return "26 Oct to 5 Nov"
        return "6 to 9 Nov"

    out_r = []
    for p in ("whole run", "22 to 25 Oct", "26 Oct to 5 Nov", "6 to 9 Nov"):
        rs = rows if p == "whole run" else [r for r in rows if period(r["day"]) == p]
        if len(rs) < 2:
            continue
        x = [float(r["distance_px"]) for r in rs]
        y = [float(r["area_mm2"]) for r in rs]
        mean_x, mean_y = statistics.fmean(x), statistics.fmean(y)
        cov = sum((xi - mean_x) * (yi - mean_y) for xi, yi in zip(x, y))
        var = sum((xi - mean_x) ** 2 for xi in x)
        slope = cov / var if var else None
        out_r.append({"period": p, "photos": len(rs), "mean_area_mm2": round(mean_y, 1),
                      "mean_distance_px": round(mean_x, 1),
                      "slope_mm2_per_1000px": round(slope * 1000, 2) if slope is not None else None,
                      "slope_pct_per_1000px": round(100 * slope * 1000 / mean_y, 3)
                      if slope is not None and mean_y else None})
    write(out, "distance_regression.csv", out_r)


def main():
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    photos, reads, events, starts = load()
    by_id = {p["capture_id"]: {**p, "reads": reads[p["capture_id"]]} for p in photos}
    shuf = shuffle_windows()
    breaks = [(s, e) for _, s, e in shuf] + [DUP]
    pairs = analysis.pairs(photos, breaks, events)
    counts = Counter()
    good = []
    for pr in pairs:
        a, b = by_id[pr["before"]], by_id[pr["after"]]
        reason = pr["reason"]
        if reason == "shuffle or event":
            hit = [n for n, s, e in shuf if s <= b["taken_at"] and e > a["taken_at"]]
            reason = "shuffle window (rule 7)" if hit else "28 Oct duplicate-tag photos (rule 9)"
        if reason is None and (a["exclusion"] or b["exclusion"]):
            reason = "exclusion: " + " / ".join(sorted({x for x in (a["exclusion"], b["exclusion"]) if x}))
        counts[reason or "undisturbed"] += 1
        if reason is None:
            good.append((a, b))
    write(OUT_ROOT, "pair_reasons.csv", [{"reason": k, "pairs": v} for k, v in counts.most_common()])
    print("photos", len(photos), "pairs", len(pairs), dict(counts))

    for rule in RULES:
        rows = run_rule(rule, good, by_id)
        tray8 = [r for r in rows if r["tray"] == BENCH]
        crows = cell_rows(rule, good)
        cell_tables(rule, crows)
        distance_regression(rule)
        print(rule, "tray rows", len(rows), "tray8 rows", len(tray8), "cell rows", len(crows))


if __name__ == "__main__":
    main()
