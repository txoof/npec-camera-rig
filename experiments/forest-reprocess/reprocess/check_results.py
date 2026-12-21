"""usage: check_results.py IDS.txt RESULTS_DIR [IN_DIR]   (IN_DIR: in for experiment 18, the default; in_d6 for D6)   completeness against bundles, per-host counts and median seconds."""
import csv, json, sys, statistics, collections
import os
from pathlib import Path
ROOT = Path(os.environ.get("FOREST_ROOT", "/home/txoof/temp.nobackup/forest-reprocess"))
IN = sys.argv[3] if len(sys.argv) > 3 else "in"
ids = [l.strip() for l in open(sys.argv[1]) if l.strip()]; res = ROOT / sys.argv[2]
hosts = collections.defaultdict(list); bad = []; vers = set()
for i in ids:
    f = res / f"{i}.csv"
    if not f.exists(): bad.append((i, "missing")); continue
    rows = list(csv.DictReader(open(f)))
    b = json.load(open(ROOT / IN / f"{i}.json"))
    want = {(str(t["tray_id"]), c["name"]) for t in b["trays"] for c in t["cells"] if c["holds"] != "tag"}
    got = {(r["tray"], r["cell"]) for r in rows}
    if want != got or len(rows) != len(got): bad.append((i, f"cells {len(got)} of {len(want)}"))
    hosts[rows[0]["host"]].append(float(rows[0]["seconds"]))
    vers.add((rows[0]["model_sha256"][:8], rows[0]["worker_sha256"][:8], rows[0]["python"], rows[0]["sklearn"], rows[0]["numpy"]))
print("photos", len(ids), "incomplete", bad); print("versions", vers)
for h, s in hosts.items(): print(h, len(s), "median s", round(statistics.median(s), 1))
