"""usage: build_bundles.py IDS.txt  -> in/<id>.json and in/<id>.jpg (hard link to the photo) for each id in the
manifest. Reads rig.db read only. Mirrors experiments/663-segmentation-plans/harness/geometry.load_trays, but
needs the app's stored tag search (version 2) and fails when it is missing, instead of running detect_tags."""
import csv, json, os, sqlite3, sys
import os
from pathlib import Path
ROOT = Path(os.environ.get("FOREST_ROOT", "/home/txoof/temp.nobackup/forest-reprocess"))
BASE = Path(os.environ.get("EXP18_APP_DIR", "/home/txoof/temp.nobackup/444-reprocess-app"))
DEFAULT_MM2_PER_PX = 0.0408
D6 = len(sys.argv) > 2 and sys.argv[2] == "d6"      # production snapshot, photos in prod/photos
DB = ROOT / "prod/rig_d6_snapshot.db" if D6 else BASE / "rig.db"
INDIR = ROOT / ("in_d6" if D6 else "in")
c = sqlite3.connect(f"file:{DB}?mode=ro", uri=True); c.row_factory = sqlite3.Row
man = {r["photo_id"]: r for r in csv.DictReader(open(ROOT / ("manifest/d6_15min.csv" if D6 else "manifest/exp18_15min.csv")))}
INDIR.mkdir(exist_ok=True)
for pid in map(str.strip, open(sys.argv[1])):
    if not pid: continue
    m = man[pid]; cid = int(pid)
    row = c.execute("select path from capture where id=?", (cid,)).fetchone()
    r = c.execute("select version, value from capture_analysis where source=? and kind='tags'", (row["path"],)).fetchone()
    if r is None or r["version"] != 2:
        raise SystemExit(f"{pid}: no stored tag search (version 2)")
    tags = json.loads(r["value"])
    trays = []
    for t in c.execute("select * from tray_reading where capture_id=? and outline is not null and tray_id is not null order by id", (cid,)).fetchall():
        cells = [dict(name=x["cell"], centre=[x["centre_x_px"], x["centre_y_px"]], corners=json.loads(x["corners"]), holds=x["holds"])
                 for x in c.execute("select * from cell_reading where capture_id=? and tray_id=? order by id", (cid, t["tray_id"]))]
        mm2 = (t["area_mm2"] / t["plant_px"]) if t["area_mm2"] and t["plant_px"] else DEFAULT_MM2_PER_PX
        trays.append(dict(tray_id=t["tray_id"], outline=json.loads(t["outline"]), mm2_per_px=float(mm2), cells=cells,
                          tag_corners=[d["corners"] for d in tags if d["tag_id"] == t["tray_id"]]))
    j = INDIR / f"{pid}.json"
    j.write_text(json.dumps(dict(photo_id=cid, taken_at=m["taken_at_utc"], source_photo=m["path"], file_sha256=m["file_sha256"], trays=trays)))
    link = INDIR / f"{pid}.jpg"
    if not link.exists(): os.link(m["path"], link)
    print(pid, len(trays), "trays", sum(len(t["cells"]) for t in trays), "cells")
