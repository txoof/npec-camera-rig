"""#668 prod stage step 2: photo pairs. Reads prod/events.csv and prod/rig.db (read-only copy). Writes prod/pairs.csv, prod/photos.txt (stills to copy).
Groups: trip = helios_trip with absence >= 60 min, back within 50 mm, not 26 Nov (set-up day), with before/after as in events.csv.
 stayed = the same tray on control days: the 2 days nearest in time with no absence >= 30 min and no >100 mm move of that tray on that day;
   stills nearest the trip's own before and after clock times (UTC), within +-240 s, lit, non-excluded, tray present, tray centre moved <= 5 mm between them.
 shuffle: none found in this experiment (see events.csv), so no group."""
import csv, os, sqlite3, collections
from datetime import datetime, timedelta, date
P = os.path.expanduser("~/temp.nobackup/npec-668-data/prod")
c = sqlite3.connect(f"file:{P}/rig.db?mode=ro", uri=True)
ev = list(csv.DictReader(open(f"{P}/events.csv")))
trips = [e for e in ev if e["kind"] == "helios_trip" and float(e["absent_min"]) >= 60 and e["date"] != "2026-11-26"]
bad = collections.defaultdict(set)   # tray -> dates with any absence >= 30 / long absence / trip_moved / shuffle
for e in ev:
    if e["kind"] != "short_absence": bad[int(e["tray"])].add(e["date"])
    if e["kind"] != "short_absence": bad[int(e["tray"])].add(e["after_at"][:10])
T = lambda s: datetime.fromisoformat(s)
lit = c.execute("select p.id,p.taken_at from capture p left join exclusion e on e.capture_id=p.id where experiment_id=2 and purpose='capture' and e.name is null order by taken_at").fetchall()
rd = {}
for cid, tid, x, y in c.execute("select capture_id,tray_id,centre_x_px,centre_y_px from tray_reading r join capture p on p.id=r.capture_id where experiment_id=2 and tray_id is not null and outline is not null"):
    rd[(cid, tid)] = (x, y)
bytime = {at: cid for cid, at in lit}; times = [(T(at), cid, at) for cid, at in lit]
def nearest(t, tray, target):
    best = None
    for tt, cid, at in times:
        if abs((tt - target).total_seconds()) <= 240 and (cid, tray) in rd:
            if best is None or abs((tt - target).total_seconds()) < abs((T(best[1]) - target).total_seconds()): best = (cid, at)
    return best
alld = sorted({at[:10] for cid, at in lit})
pairs = []; photos = set()
for e in trips:
    tray = int(e["tray"]); tb, ta = T(e["before_at"]), T(e["after_at"])
    d0 = date.fromisoformat(e["date"])
    pairs.append(dict(group="trip", trip_date=e["date"], day=e["date"], tray=tray, absent_min=e["absent_min"], before_id=e["before_id"], before_at=e["before_at"], after_id=e["after_id"], after_at=e["after_at"]))
    cand = sorted((d for d in alld if d != e["date"] and d not in bad[tray] and d >= "2026-11-28"), key=lambda d: abs((date.fromisoformat(d) - d0).days))[:2]
    for d in cand:
        dd = date.fromisoformat(d)
        b = nearest(None, tray, datetime.combine(dd, tb.timetz())); a = nearest(None, tray, datetime.combine(dd, ta.timetz()))
        if not b or not a: continue
        m = ((rd[(b[0], tray)][0] - rd[(a[0], tray)][0]) ** 2 + (rd[(b[0], tray)][1] - rd[(a[0], tray)][1]) ** 2) ** .5 * 0.2032
        if m > 5: continue
        pairs.append(dict(group="stayed", trip_date=e["date"], day=d, tray=tray, absent_min=0, before_id=b[0], before_at=b[1], after_id=a[0], after_at=a[1]))
for p in pairs:
    photos.add(int(p["before_id"])); photos.add(int(p["after_id"]))
w = csv.DictWriter(open(f"{P}/pairs.csv", "w", newline=""), list(pairs[0])); w.writeheader(); w.writerows(pairs)
paths = {r[0]: r[1] for r in c.execute("select id,path from capture")}
open(f"{P}/photos.txt", "w").write("\n".join(paths[i] + ".jpg" for i in sorted(photos)) + "\n")
print("trip pairs", sum(p["group"] == "trip" for p in pairs), "stayed pairs", sum(p["group"] == "stayed" for p in pairs), "photos", len(photos))
print(collections.Counter(p["trip_date"] for p in pairs if p["group"] == "trip"))
