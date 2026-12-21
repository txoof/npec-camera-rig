"""Collect the small inputs of bias.py in data/inputs/, from the files of the #668 comparison (metrology log 66), the
D6 layout file and the two rig.db files, so bias.py can be rerun from the repository.

usage: python -I make_bias_inputs.py PLANT_AREAS.csv PER_PLANT.csv RIG_AREAS.csv LAYOUT.xlsx EXP18_RIG_DB D6_RIG_DB OUT_DIR
Writes in OUT_DIR: plant_areas.csv (copied), per_plant_RH_4mm2_cell_own.csv and rig_areas_4mm2_own.csv.gz (the rows
bias.py uses), d6_layout.csv (the layout file as CSV), d6_tag_to_helios.csv, bias_grow_lookup.csv (the app's
grown_area_mm2 for every capture, tray and cell bias.py asks for, 0 rows missing is checked)."""
import sqlite3
import sys

import pandas as pd

pa_f, pp_f, ra_f, lay_f, db18, db6, out = sys.argv[1:8]
TAG_TO_HELIOS = {1: 2701, 2: 2702, 3: 2703, 4: 2704, 5: 2705, 6: 2706, 7: 2707, 10: 2708, 19: 2709, 21: 2710, 27: 2711}
pa = pd.read_csv(pa_f)
pa.to_csv(f"{out}/plant_areas.csv", index=False)
pp = pd.read_csv(pp_f)
rh = pp[(pp.pair == "R-H") & (pp.min_piece == 4.0) & (pp.cut == "cell") & (pp.scale == "own")]
rh.to_csv(f"{out}/per_plant_RH_4mm2_cell_own.csv", index=False)
ra = pd.read_csv(ra_f)
ra = ra[(ra.min_piece_mm2 == 4.0) & (ra.scale_source == "own")]
ra.to_csv(f"{out}/rig_areas_4mm2_own.csv.gz", index=False)
pd.read_excel(lay_f).to_csv(f"{out}/d6_layout.csv", index=False)
pd.DataFrame(sorted(TAG_TO_HELIOS.items()), columns=["rig_tray_tag", "helios_tray"]).to_csv(f"{out}/d6_tag_to_helios.csv", index=False)


def grow(db, keys):
    c = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    rows = []
    for cap, tray, cell in sorted(set(keys)):
        r = c.execute("select grown_area_mm2 from cell_reading where capture_id=? and tray_id=? and cell=?", (int(cap), int(tray), cell)).fetchone()
        rows.append((int(cap), int(tray), cell, None if r is None else r[0]))
    return rows


keys18 = [(a, t, c) for col in ("before_capture", "after_capture") for a, t, c in zip(pa[col], pa.tray_tag, pa.cell)]
d6_caps = ra[ra.taken_at.str.startswith(("2026-12-16T10:00:50", "2026-12-16T11:15:50"))].capture.unique()
rh_cells = rh.name.str.split("-", expand=True)
keys6 = [(int(cap), int(t), c) for cap in d6_caps for t, c in zip(rh_cells[0], rh_cells[1])]
look = pd.DataFrame(grow(db18, keys18) + grow(db6, keys6), columns=["capture_id", "tray_id", "cell", "grow_mm2"])
look.to_csv(f"{out}/bias_grow_lookup.csv", index=False)
print("lookup rows", len(look), "missing grow", int(look.grow_mm2.isna().sum()), "d6 captures", list(d6_caps))
