"""#668 stage: tray moves WITHOUT a Helios trip (log 66, 'trays moved on the table without a trip').
1. Events from the reprocess rig.db: per tray (tags 1 to 6; tray 7 left out, it holds the squares from 5 Nov and plants before), over the lit, non-excluded
   stills (exclusion reason null, purpose capture; one reading per capture), consecutive readings whose stored tray centre differs by > 100 mm are 'jumps'
   (mm = px x sqrt(mm2/px) of the tray's scale). Jumps of one tray less than 10 minutes apart make one event. Before = the reading just before the first jump;
   after = the first reading from the end of the last jump on whose tray centre stays within 5 mm of the next lit, non-excluded still (the Helios after rule,
   per tray); an event counts when before-to-after net distance > 100 mm. Events with a date of 6, 12, 16 or 23 Nov are left out.
2. Per plant: no_trip.metrics (pixel forest, centre shift, overlap, change vs tray, distance of the cell centre from the tray tag in mm).
Writes plants/tray_moves.csv, tray_moves_areas.csv, tray_moves_plants.csv."""
import csv, math, os, sys, sqlite3
from datetime import datetime, timedelta
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import no_trip as NT
import rig_forest as RF
D = NT.D; EXCL_DATES = {"2026-11-06", "2026-11-12", "2026-11-16", "2026-11-23"}
JUMP, STABLE, GAP = 100.0, 5.0, timedelta(minutes=10)


def events():
    con = sqlite3.connect(f"file:{os.path.expanduser('~')}/temp.nobackup/444-reprocess-app/rig.db?mode=ro", uri=True)
    q = con.execute("""select cap.id, cap.taken_at, t.tray_id, t.centre_x_px, t.centre_y_px, t.area_mm2, t.plant_px from capture cap
        left join exclusion e on e.capture_id=cap.id join tray_reading t on t.capture_id=cap.id
        where cap.experiment_id=18 and cap.purpose='capture' and e.name is null and t.outline is not null and t.tray_id between 1 and 6 and t.centre_x_px is not null
        order by cap.taken_at, cap.id""").fetchall()
    sc = {}
    ev = []
    for tray in range(1, 7):
        L, seen = [], set()
        for r in q:
            if r[2] == tray and r[0] not in seen:
                seen.add(r[0]); L.append(r)
        mm = lambda a, b: math.hypot(a[3] - b[3], a[4] - b[4]) * 0.2032      # nominal 0.2032 mm/px (sqrt of 0.0413), only for finding events
        jumps = [i for i in range(len(L) - 1) if mm(L[i], L[i + 1]) > JUMP]
        groups = []
        for i in jumps:
            t = datetime.fromisoformat(L[i + 1][1])
            if groups and t - datetime.fromisoformat(L[groups[-1][-1] + 1][1]) < GAP: groups[-1].append(i)
            else: groups.append([i])
        for g in groups:
            b = L[g[0]]; j = g[-1] + 1
            while j < len(L) - 1 and mm(L[j], L[j + 1]) > STABLE: j += 1
            a = L[j]
            net = mm(b, a)
            if net <= JUMP: continue
            dates = {b[1][:10], a[1][:10]}
            if dates & EXCL_DATES: continue
            ev.append(dict(date=b[1][:10], time_utc=b[1][11:19], tray_tag=tray, before_id=b[0], before_at=b[1], after_id=a[0], after_at=a[1], distance_mm=round(net), n_jumps=len(g),
                           away_min=round((datetime.fromisoformat(a[1]) - datetime.fromisoformat(b[1])).total_seconds() / 60, 1)))
    return ev


if __name__ == "__main__":
    ev = events()
    ev.sort(key=lambda e: (e["before_at"], e["tray_tag"]))
    w = csv.DictWriter(open(f"{D}/tray_moves.csv", "w", newline=""), list(ev[0])); w.writeheader(); w.writerows(ev)
    print("events", len(ev), "dates", sorted({e["date"] for e in ev}))
    jobs = {}
    for e in ev:
        for k in ("before_id", "after_id"): jobs.setdefault(e[k], set()).add(e["tray_tag"])
    print("photos", len(jobs), flush=True)
    path = f"{D}/tray_moves_areas.csv"; done = set()
    if os.path.exists(path): done = {r["view_id"] for r in csv.DictReader(open(path))}
    wr = csv.DictWriter(open(path, "a", newline=""), RF.FIELDS)
    if not done: wr.writeheader()
    fn = RF.model()
    for cap, tags in sorted(jobs.items()):
        if str(cap) in done: continue
        rows, info = RF.run_photo(fn, cap, "move", tags, save_mask=True)
        wr.writerows(rows); print(cap, sorted(tags), round(info["total_s"], 1), flush=True)
    pairs = [dict(trip_date="move", day=e["date"] + "T" + e["time_utc"], kind="move", tray_tag=e["tray_tag"], before=(e["before_id"], e["before_at"]), after=(e["after_id"], e["after_at"])) for e in ev]
    rows, trays = NT.metrics(pairs, extra_areas=[path])
    keys = list(dict.fromkeys(k for r in rows for k in r))
    w = csv.DictWriter(open(f"{D}/tray_moves_plants.csv", "w", newline=""), keys); w.writeheader(); w.writerows(rows)
    print("plant rows", len(rows))
