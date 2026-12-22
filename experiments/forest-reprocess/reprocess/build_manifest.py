"""Build manifest/exp18_15min.csv from rig.db (read only). Rule in README.md."""
import csv, hashlib, sqlite3, sys
from datetime import datetime, timedelta
import os
from pathlib import Path
FR = Path(os.environ.get("FOREST_ROOT", "/home/txoof/temp.nobackup/forest-reprocess"))
APP = Path(os.environ.get("EXP18_APP_DIR", "/home/txoof/temp.nobackup/444-reprocess-app"))  # holds experiment 18's rig.db
if len(sys.argv) > 1 and sys.argv[1] == "d6":
    # production snapshot (prod/rig_d6_snapshot.db); photos are copied to prod/photos/<capture.path>.jpg
    BASE = FR / "prod/photos"
    DB = str(FR / "prod/rig_d6_snapshot.db")
    OUT = FR / "manifest/d6_15min.csv"
    EXP, CUTOFF, HASH_ALL = 2, "2026-12-20T23:00:00+00:00", False
else:
    BASE = APP
    DB = str(BASE / "rig.db")
    OUT = FR / "manifest/exp18_15min.csv"
    EXP, CUTOFF, HASH_ALL = 18, None, True
c = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
rows = c.execute("""select c.id, c.taken_at, c.path, e.name, e.capture_id is not null,
  exists(select 1 from tray_reading t where t.capture_id=c.id and t.outline is not null and t.tray_id is not null)
  from capture c left join exclusion e on e.capture_id=c.id
  where c.experiment_id=? and c.purpose='capture' order by c.taken_at""", (EXP,)).fetchall()
if CUTOFF:
    rows = [r for r in rows if datetime.fromisoformat(r[1]) < datetime.fromisoformat(CUTOFF)]
ts = [datetime.fromisoformat(r[1]) for r in rows]
step = timedelta(minutes=15); win = timedelta(minutes=5)
t0 = ts[0].replace(minute=0, second=0, microsecond=0)
while t0 < ts[0]: t0 += step
import bisect
out = []; skipped = 0
b = t0
while b <= ts[-1] and (not CUTOFF or b < datetime.fromisoformat(CUTOFF)):
    i = bisect.bisect_left(ts, b)
    if i < len(ts) and ts[i] < b + win:
        out.append((b, rows[i]))
    else:
        skipped += 1
    b += step
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""): h.update(ch)
    return h.hexdigest()
with open(OUT, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["boundary_utc", "photo_id", "taken_at_utc", "path", "file_sha256", "file_bytes", "exclusion", "excluded_or_dark", "has_tray_readings"])
    for b, (cid, taken, path, exname, has_ex, has_tr) in out:
        p = BASE / (path + ".jpg")
        if HASH_ALL:
            h, n = sha(p), p.stat().st_size
        else:           # D6: photos not copied yet; sha256 and size are added by prod/copy_d6.sh after the copy (lit, not excluded only)
            h, n = "", ""
        w.writerow([b.strftime("%Y-%m-%dT%H:%M"), cid, taken, str(p), h, n, exname or "", int(bool(exname)), int(bool(has_tr))])
print("boundaries", len(out) + skipped, "photos", len(out), "no photo within 5 min", skipped)
