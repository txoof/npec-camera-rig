"""#668 prod stage steps 3: pixel forest (frozen p2v1, as rig_forest.py) on the copied production stills, then per-plant metrics as no_trip.metrics.
Patches the loaders to the production copy in ~/temp.nobackup/npec-668-data/prod (rig.db, stills, calibration). Writes prod/areas.csv, prod/masks/, prod/prod_plants.csv.
   prod_trips.py forest | metrics. Run with PYTHONPATH=<wt>/src:<plan2 pylib> (.venv python)."""
import csv, os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import rig_forest as RF
import geometry as G
import no_trip as NT
from pathlib import Path
P = os.path.expanduser("~/temp.nobackup/npec-668-data/prod")
G.DBS["R444"] = Path(P) / "rig.db"; G.BASES["R444"] = Path(P)
G._conns.pop("R444", None)
RF.R444 = P; RF.OUT = P; NT.D = P
os.makedirs(f"{P}/masks", exist_ok=True)
pairs = list(csv.DictReader(open(f"{P}/pairs.csv")))


def forest():
    jobs = {}
    for p in pairs:
        for k in ("before_id", "after_id"): jobs.setdefault(int(p[k]), set()).add(int(p["tray"]))
    path = f"{P}/areas.csv"; done = set()
    if os.path.exists(path): done = {r["view_id"] for r in csv.DictReader(open(path))}
    w = csv.DictWriter(open(path, "a", newline=""), RF.FIELDS)
    if not done: w.writeheader()
    fn = RF.model()
    for cap, tags in sorted(jobs.items()):
        if str(cap) in done: continue
        rows, info = RF.run_photo(fn, cap, "prod", tags, save_mask=True)
        w.writerows(rows); print(cap, sorted(tags), round(info["total_s"], 1), flush=True)


def metrics():
    pl = [dict(trip_date=p["trip_date"], day=p["day"], kind=p["group"], tray_tag=int(p["tray"]), before=(int(p["before_id"]), p["before_at"]), after=(int(p["after_id"]), p["after_at"])) for p in pairs]
    area = {}
    for r in csv.DictReader(open(f"{P}/areas.csv")):
        if r["scale_source"] == "own": area[(int(r["view_id"]), int(r["tray_tag"]), r["cell"])] = (float(r["area_mm2"]), float(r["mm2_per_px"]))
    # reuse no_trip.metrics by pointing its area reads at prod/areas.csv
    NT.excluded_cell = lambda date, tray, cell: cell == "A1"
    import builtins
    orig = csv.DictReader
    def patched(f, *a, **k):
        name = getattr(f, "name", "")
        if str(name).endswith("rig_areas_pairs.csv"): return iter(())
        if str(name).endswith("no_trip_areas.csv"): return orig(open(f"{P}/areas.csv"), *a, **k)
        return orig(f, *a, **k)
    NT.csv.DictReader = patched
    rows, trays = NT.metrics(pl)
    NT.csv.DictReader = orig
    for name, data in (("prod_plants.csv", rows), ("prod_trays.csv", trays)):
        keys = list(dict.fromkeys(k for r in data for k in r))
        w = csv.DictWriter(open(f"{P}/{name}", "w", newline=""), keys); w.writeheader(); w.writerows(data)
    print("plant rows", len(rows), "tray rows", len(trays))


if __name__ == "__main__":
    {"forest": forest, "metrics": metrics}[sys.argv[1]]()
