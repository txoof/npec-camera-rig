"""#668 stage plants: the comparison with NO Helios trip (log 66, 'Added before the run'). Follows that text.
Control days: 12 Nov -> 9, 10, 11 Nov; 6 Nov -> 3, 4, 5 Nov (bare soil) and 7, 8, 9 Nov (mats). Clock times: each tray's own before-photo time and the
single after-photo time of the trip day (UTC). Nearest lit, non-excluded still within +-240 s of each, with the tray's reading; else missing.
Per plant (pixel forest as rig_forest.py, cell rule, rig own scale): after/before, tray-relative change r (as the trip day: after/before divided by the median
of the other plants' after/before in that tray and day, minus 1; plants >= 1 mm2 in both photos), outline overlap (IoU) and outline-centre shift in mm,
both in the tray's cell frame (each photo's crop centred on that cell's own centre, cell side scaled, turned so A1 is at the top-left).
Tray movement between the two photos: shift of the stored tray centre, flagged above 1 mm.
Writes plants/no_trip_areas.csv (long schema), plants/no_trip.csv (per plant), plants/no_trip_trays.csv. Run with PYTHONPATH=<wt>/src:<plan2 pylib> (.venv python)."""
import csv, json, os, sys, time
from datetime import datetime, timedelta
from collections import defaultdict
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import rig_forest as RF
import geometry as G
HOME = os.path.expanduser("~"); D = f"{HOME}/temp.nobackup/npec-668-data/plants"
BR = json.load(open(f"{D}/bracket_single_after.json"))
CONTROL = {"2026-11-12": ["2026-11-11", "2026-11-10", "2026-11-09"], "2026-11-06": ["2026-11-07", "2026-11-08", "2026-11-09", "2026-11-05", "2026-11-04", "2026-11-03"]}
TOL = 240; S = 300
SQUARES = {(r["date"], r["cell"]) for r in csv.DictReader(open(os.path.join(HERE, "..", "round3-helios", "flat_targets.csv")))}


def excluded_cell(date, tray, cell):
    if date == "move": return cell == "A1"
    return cell == "A1" or (int(tray) == 7 and ((date, cell) in SQUARES or cell == "D5"))


def nearest(con, target, tray):
    lo = (target - timedelta(seconds=TOL)).isoformat(); hi = (target + timedelta(seconds=TOL)).isoformat()
    q = con.execute("""select c.id, c.taken_at from capture c left join exclusion e on e.capture_id=c.id
                       join tray_reading t on t.capture_id=c.id and t.tray_id=? and t.outline is not null
                       where c.experiment_id=18 and e.name is null and c.taken_at between ? and ? """, (tray, lo, hi)).fetchall()
    if not q: return None
    q.sort(key=lambda r: abs((datetime.fromisoformat(r[1]) - target).total_seconds()))
    return q[0]


def plan():
    con = G.conn("R444"); jobs = defaultdict(set); pairs = []
    for b in BR:
        t0 = datetime.fromisoformat(b["before_at"]); t1 = datetime.fromisoformat(b["after_at"])
        days = [(b["date"], "trip")] + [(d, "mats" if (b["date"] == "2026-11-12" or d > "2026-11-06") else "bare") for d in CONTROL[b["date"]]]
        for day, kind in days:
            if kind == "trip":
                bc, ac = (b["before_id"], b["before_at"]), (b["after_id"], b["after_at"])
            else:
                dd = datetime.fromisoformat(day + "T00:00:00+00:00").date()
                tb = datetime.combine(dd, t0.timetz()); ta = datetime.combine(dd, t1.timetz())
                bc, ac = nearest(con, tb, b["tray_tag"]), nearest(con, ta, b["tray_tag"])
            pairs.append(dict(trip_date=b["date"], day=day, kind=kind, tray_tag=b["tray_tag"], before=bc, after=ac))
            for c in (bc, ac):
                if c: jobs[c[0]].add(b["tray_tag"])
    return pairs, jobs


def run_forest(jobs):
    path = f"{D}/no_trip_areas.csv"
    done = set()
    if os.path.exists(path): done = {r["view_id"] for r in csv.DictReader(open(path))}
    w = csv.DictWriter(open(path, "a", newline=""), RF.FIELDS)
    if not done: w.writeheader()
    fn = RF.model()
    for cap, tags in sorted(jobs.items()):
        if str(cap) in done: continue
        rows, info = RF.run_photo(fn, cap, "notrip", tags, save_mask=True)
        w.writerows(rows); print(cap, sorted(tags), round(info["total_s"], 1), flush=True)


def quarter_k(a):
    v = np.array(a, float)
    for k in range(4):
        if v[0] < 0 and v[1] < 0: return k
        v = np.array([v[1], -v[0]])
    return 0


_masks = {}
def mask_of(cap):
    if cap not in _masks:
        if len(_masks) > 3: _masks.pop(next(iter(_masks)))
        z = np.load(f"{D}/masks/{cap}.npz")
        _masks[cap] = np.unpackbits(z["packed"])[:int(np.prod(z["shape"]))].reshape(tuple(z["shape"])).astype(np.uint8)
    return _masks[cap]


def cells_of(con, cap, tray):
    return {r[0]: np.array(json.loads(r[1]), float) for r in con.execute("select cell, corners from cell_reading where capture_id=? and tray_id=?", (cap, tray))}


def crop_mask(cap, cells, cell):
    c = cells[cell]; ctr = c.mean(0); half = np.linalg.norm(c[0] - c[1]) * 0.65
    a1 = cells["A1"].mean(0) - np.mean([x.mean(0) for x in cells.values()], axis=0)
    s = 2 * half / S
    m = np.array([[s, 0, ctr[0] - half], [0, s, ctr[1] - half]])
    out = cv2.warpAffine(mask_of(cap), m, (S, S), flags=cv2.INTER_NEAREST | cv2.WARP_INVERSE_MAP) > 0
    return np.rot90(out, quarter_k(a1)), 2 * half / S


def tag_centre(con, cap, tray, cells):
    """Centre of the tray's tag from the stored tag search; else the centre of cell A1 (the tag lies roughly centred in A1)."""
    try:
        for t in (G.stored_tags("R444", cap) or []):
            if t.tag_id == int(tray): return np.mean(np.asarray(t.corners, float), axis=0)
    except Exception: pass
    return cells["A1"].mean(0)


def metrics(pairs, extra_areas=()):
    con = G.conn("R444")
    area = {}
    for r in csv.DictReader(open(f"{D}/no_trip_areas.csv")):
        if r["scale_source"] == "own": area[(int(r["view_id"]), int(r["tray_tag"]), r["cell"])] = (float(r["area_mm2"]), float(r["mm2_per_px"]))
    for pth in extra_areas:
        for r in csv.DictReader(open(pth)):
            if r["scale_source"] == "own": area[(int(r["view_id"]), int(r["tray_tag"]), r["cell"])] = (float(r["area_mm2"]), float(r["mm2_per_px"]))
    # trip-day photos are in rig_areas_pairs.csv (same recipe, earlier run); use them for the trip day areas
    for r in csv.DictReader(open(f"{D}/rig_areas_pairs.csv")):
        if r["scale_source"] == "own": area[(int(r["view_id"]), int(r["tray_tag"]), r["cell"])] = (float(r["area_mm2"]), float(r["mm2_per_px"]))
    out, trays = [], []
    for p in pairs:
        tray = p["tray_tag"]
        if not p["before"] or not p["after"]:
            trays.append(dict(trip_date=p["trip_date"], day=p["day"], kind=p["kind"], tray_tag=tray, status="missing", before_id="" if not p["before"] else p["before"][0],
                              after_id="" if not p["after"] else p["after"][0], before_dt_s="", after_dt_s="", tray_move_mm="")); continue
        bcap, acap = p["before"][0], p["after"][0]
        cb, ca = cells_of(con, bcap, tray), cells_of(con, acap, tray)
        tb = con.execute("select centre_x_px, centre_y_px from tray_reading where capture_id=? and tray_id=?", (bcap, tray)).fetchone()
        ta = con.execute("select centre_x_px, centre_y_px from tray_reading where capture_id=? and tray_id=?", (acap, tray)).fetchone()
        scale = np.sqrt(area[(bcap, tray, "A2")][1])
        move = float(np.hypot(tb[0] - ta[0], tb[1] - ta[1])) * scale
        trays.append(dict(trip_date=p["trip_date"], day=p["day"], kind=p["kind"], tray_tag=tray, status="ok", before_id=bcap, after_id=acap,
                          before_dt_s="", after_dt_s="", tray_move_mm=round(move, 2), tray_moved=int(move > 1.0)))
        rows = []
        for cell in cb:
            if excluded_cell(p["trip_date"], tray, cell) or cell not in ca: continue
            ab, sb = area[(bcap, tray, cell)]; aa, sa = area[(acap, tray, cell)]
            if ab < 1 or aa < 1: continue
            rows.append(dict(trip_date=p["trip_date"], day=p["day"], kind=p["kind"], tray_tag=tray, cell=cell, before_id=bcap, after_id=acap,
                             before_mm2=ab, after_mm2=aa, ratio=aa / ab, tray_move_mm=round(move, 2)))
        if not rows: continue
        med = {}
        for r in rows:
            others = [x["ratio"] for x in rows if x["cell"] != r["cell"]]
            r["r_pct"] = 100 * (r["ratio"] / np.median(others) - 1) if others else ""
            r["after_vs_before_pct"] = 100 * (r["ratio"] - 1)
            mb, kb = crop_mask(bcap, cb, r["cell"]); ma, ka = crop_mask(acap, ca, r["cell"])
            inter = (mb & ma).sum(); uni = (mb | ma).sum()
            r["iou"] = float(inter / uni) if uni else ""
            cbp = np.array(np.nonzero(mb)).mean(1); cap_ = np.array(np.nonzero(ma)).mean(1)
            r["shift_mm"] = float(np.hypot(*(cbp - cap_))) * kb * scale
            r["abs_r_pct"] = abs(r["r_pct"]) if r["r_pct"] != "" else ""
            tc_ = tag_centre(con, bcap, tray, cb)
            r["dist_tag_mm"] = float(np.hypot(*(cb[r["cell"]].mean(0) - tc_))) * scale
        out.extend(rows)
    return out, trays


if __name__ == "__main__":
    pairs, jobs = plan()
    print("photos", len(jobs), "pairs", len(pairs), "missing pairs", sum(1 for p in pairs if not p["before"] or not p["after"]), flush=True)
    run_forest(jobs)
    rows, trays = metrics(pairs)
    for name, data in (("no_trip.csv", rows), ("no_trip_trays.csv", trays)):
        keys = list(dict.fromkeys(k for r in data for k in r))
        w = csv.DictWriter(open(f"{D}/{name}", "w", newline=""), keys); w.writeheader(); w.writerows(data)
    print("plant rows", len(rows), "tray rows", len(trays))
