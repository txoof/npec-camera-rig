"""Combine the per-photo CSVs of the forest reprocess into one cell table, and add the app's grow-from-leaf-cores
area for the same rows, so the analysis can be rerun without the rig.db files.

usage: python -I make_cell_tables.py NAME RESULTS_DIR MANIFEST.csv RIG_DB OUT_DIR
  NAME         exp18 or d6 (names the output files)
  RESULTS_DIR  folder of <photo_id>.csv written by reprocess/unit.py
  MANIFEST     manifest/<name>_15min.csv (photo_id, taken_at_utc)
  RIG_DB       rig.db that holds the app's cell_reading rows, opened read only
Placeholder scale: build_bundles.py gives a tray the placeholder 0.0408 mm2/px when the app's tray_reading has no plant
pixels (area_mm2 / plant_px is then undefined). For those trays this script takes the scale from the app's grown area
(grown_area_mm2 / grown_plant_px) and recomputes area_mm2 = mask_px * scale; when that is undefined too, the rows are dropped.
It prints how many rows of each kind. Writes OUT_DIR/<NAME>_cells.csv.gz and OUT_DIR/run_info_<NAME>.json. Columns that repeat on every row of a run (model,
worker, Python and library versions) go to the json, and the script stops if they differ between files."""
import glob
import json
import sqlite3
import sys

import pandas as pd

W, H = 9152, 6944
RUN_COLS = ["model_sha256", "worker_sha256", "python", "sklearn", "numpy"]
name, res, man, db, out = sys.argv[1:6]

files = sorted(glob.glob(f"{res}/*.csv"))
f = pd.concat((pd.read_csv(p) for p in files), ignore_index=True)
info = {c: sorted(f[c].astype(str).unique().tolist()) for c in RUN_COLS}
if any(len(v) != 1 for v in info.values()):
    sys.exit(f"run columns differ between files: {info}")
info = {c: v[0] for c, v in info.items()}
info.update(photos=len(files), cell_rows=len(f), hosts=f.groupby("host").photo_id.nunique().to_dict(),
            seconds_column="not kept here: per-photo worker seconds are in the joblogs of the run (README)")
m = pd.read_csv(man, usecols=["photo_id", "taken_at_utc"])
f = f.merge(m, on="photo_id", how="left", validate="many_to_one")
if f.taken_at_utc.isna().any():
    sys.exit("photo ids missing from the manifest")

c = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
ids = sorted(f.photo_id.unique())
parts = []
for i in range(0, len(ids), 500):
    chunk = [int(x) for x in ids[i:i + 500]]
    q = ("select capture_id as photo_id, tray_id as tray, cell, grown_area_mm2 as grow_mm2, corners from cell_reading "
         "where holds='plant' and capture_id in (%s)" % ",".join("?" * len(chunk)))
    parts.append(pd.read_sql_query(q, c, params=chunk))
g = pd.concat(parts, ignore_index=True)
g["corner_outside"] = g.corners.map(lambda s: int(any(x < 0 or x > W or y < 0 or y > H for x, y in json.loads(s))))
g = g.drop(columns="corners")
d = f.merge(g, on=["photo_id", "tray", "cell"], how="left", validate="one_to_one")
tr = pd.concat((pd.read_sql_query(
    "select capture_id as photo_id, tray_id as tray, area_mm2 as t_area, plant_px as t_px, grown_area_mm2 as g_area, grown_plant_px as g_px "
    "from tray_reading where outline is not null and tray_id is not null and capture_id in (%s)" % ",".join("?" * len(ch)), c,
    params=ch) for ch in ([int(x) for x in ids[i:i + 500]] for i in range(0, len(ids), 500))), ignore_index=True)
d = d.merge(tr, on=["photo_id", "tray"], how="left", validate="many_to_one")
placeholder = ~((d.t_area > 0) & (d.t_px > 0))
new_scale = d.g_area / d.g_px
fix = placeholder & (d.g_area > 0) & (d.g_px > 0)
drop = placeholder & ~fix
print(name, "placeholder-scale rows:", int(placeholder.sum()), "recomputed from the grown scale:", int(fix.sum()), "dropped:", int(drop.sum()),
      "(tray-photos dropped:", d[drop][["photo_id", "tray"]].drop_duplicates().shape[0], ", trays", sorted(d[drop].tray.unique().tolist()), ")")
d.loc[fix, "area_mm2"] = d.loc[fix, "mask_px"] * new_scale[fix]
d = d[~drop]
cols = ["photo_id", "taken_at_utc", "tray", "cell", "mask_px", "area_mm2", "tray_mask_sha256", "host", "grow_mm2", "corner_outside"]
d = d.sort_values(["photo_id", "tray", "cell"])[cols]
d.to_csv(f"{out}/{name}_cells.csv.gz", index=False, float_format="%.10g")
json.dump(info, open(f"{out}/run_info_{name}.json", "w"), indent=1)
print(name, len(d), "rows", d.photo_id.nunique(), "photos; grow missing:", int(d.grow_mm2.isna().sum()))
