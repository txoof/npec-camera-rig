"""#668 prod stage step 1: Helios trips and shuffles from the copied production rig.db (read-only copy), experiment 2 (folder 2026-11-26_0d21bcf9).
Positions come from lit, non-excluded stills (exclusion name null), nominal 0.2032 mm/px for distances (event finding only).
Absence: run of consecutive stills (any except 'lights off') in which the tray has no reading; absent_min = first missing still to the first still back.
  helios_trip  absence 30 to 240 min and first still back within 50 mm of the last position before (this is the log's 'same spot' rule)
  trip_moved   same absence but back > 50 mm away (not used in the same-spot group)
  short_absence absence < 30 min (dropped reading, not a trip)
  long_absence  > 240 min (tray taken out, not a trip)
Shuffle: between consecutive lit non-excluded readings (no absence) the centre moved > 100 mm and the tray stays within 5 mm of the new place at the next lit still.
Before = last lit non-excluded still with the tray before it left; after = first lit non-excluded still back whose next lit still is within 5 mm.
Writes prod/events.csv."""
import sqlite3, math, csv, os, collections
from datetime import datetime
P = os.path.expanduser("~/temp.nobackup/npec-668-data/prod"); K = 0.2032
c = sqlite3.connect(f"file:{P}/rig.db?mode=ro", uri=True)
caps = c.execute("select p.id,p.taken_at,e.name from capture p left join exclusion e on e.capture_id=p.id where experiment_id=2 and purpose='capture' and (e.name is null or e.name!='lights off') order by taken_at").fetchall()
rd = collections.defaultdict(dict)
for cid, tid, x, y, o in c.execute("select capture_id,tray_id,centre_x_px,centre_y_px,outline from tray_reading r join capture p on p.id=r.capture_id where experiment_id=2 and tray_id is not null"):
    if o is not None: rd[tid][cid] = (x, y)
T = lambda s: datetime.fromisoformat(s)
mm = lambda a, b: math.hypot(a[0] - b[0], a[1] - b[1]) * K
ev = []
for t in sorted(rd):
    # absences over all non-lights-off stills
    gaps = []; i = 0; seen = False
    while i < len(caps):
        if caps[i][0] in rd[t]: seen = True; i += 1; continue
        j = i
        while j < len(caps) and caps[j][0] not in rd[t]: j += 1
        if seen and j < len(caps): gaps.append((i, j))
        i = j
    lit = [(cid, at) for cid, at, nm in caps if nm is None and cid in rd[t]]
    idx = {cid: k for k, (cid, at) in enumerate(lit)}
    def stable(k): return k + 1 < len(lit) and mm(rd[t][lit[k][0]], rd[t][lit[k + 1][0]]) <= 5
    for (i, j) in gaps:
        start, back = caps[i][1], caps[j][1]
        mins = round((T(back) - T(start)).total_seconds() / 60, 1)
        bef = [k for k, (cid, at) in enumerate(lit) if at < start]
        aft = [k for k, (cid, at) in enumerate(lit) if at >= back and stable(k)]
        if not bef or not aft: continue
        b, a = lit[bef[-1]], lit[aft[0]]
        d = mm(rd[t][b[0]], rd[t][a[0]])
        kind = "short_absence" if mins < 30 else "long_absence" if mins > 240 else ("helios_trip" if d <= 50 else "trip_moved")
        ev.append(dict(kind=kind, date=start[:10], time_utc=start[11:19], tray=t, absent_min=mins, distance_mm=round(d, 1), before_id=b[0], before_at=b[1], after_id=a[0], after_at=a[1]))
    for k in range(len(lit) - 1):
        (c0, a0), (c1, a1) = lit[k], lit[k + 1]
        if any(a0 < caps[i][1] and caps[j][1] <= a1 for i, j in [(g[0], g[1]) for g in gaps]): pass
        # an absence between two lit readings: any still between them with no reading
        between = [cid for cid, at, nm in caps if a0 < at < a1]
        if any(cid not in rd[t] for cid in between): continue
        d = mm(rd[t][c0], rd[t][c1])
        if d > 100 and stable(k + 1):
            ev.append(dict(kind="shuffle", date=a1[:10], time_utc=a0[11:19], tray=t, absent_min=0, distance_mm=round(d, 1), before_id=c0, before_at=a0, after_id=c1, after_at=a1))
ev.sort(key=lambda e: (e["before_at"], e["tray"]))
w = csv.DictWriter(open(f"{P}/events.csv", "w", newline=""), list(ev[0])); w.writeheader(); w.writerows(ev)
print(len(ev))
import itertools
for k, g in itertools.groupby(sorted(ev, key=lambda e: (e["kind"], e["date"])), key=lambda e: (e["kind"], e["date"])):
    g = list(g); print(k, len(g), sorted({e["tray"] for e in g}), "absent", min(e["absent_min"] for e in g), max(e["absent_min"] for e in g), "dist", min(e["distance_mm"] for e in g), max(e["distance_mm"] for e in g))
