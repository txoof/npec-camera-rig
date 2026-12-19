"""#668 stage plants: the frozen pixel forest on the rig before/after photos and the noise photos (log 66.6, 66.7).
Model: runs/plan2/models/p2_v1_interim.joblib (the frozen #666 forest), threshold 0.4, pieces < 0.5 mm2 removed
(runs/plan2/frozen_v1.json), cells by npec_rig.segmentation.measure_cells (the app's cell rule), scale = the
calibration saved with each capture (ScaleField, as the app), tag scale beside (39.95 mm calliper tag).
   rig_forest.py pairs | noise [N_NEAREST]
Writes plants/rig_areas_<mode>.csv (long schema), plants/masks/<capture>.npz (packed, compressed), plants/rig_forest.log.
"pairs" (2026-12-18, review fix): before-photos from round3-helios/bracket.json, after-photo = the one stable photo per date in
after_photos.csv (after_photo.py), for all 7 trays; it also writes plants/bracket_single_after.json (bracket.json with
after_id, after_at, after_path replaced; out_minutes unchanged), which plant_areas.py and the other plant scripts read.
Order of the chain: after_photo.py (writes after_photos.csv), tag_compare.py, rig_forest.py pairs, rig_forest.py noise,
plant_areas.py, flag_disturbance.py, flag_small.py, then the figure scripts. Not rerun end to end in the review fix:
only the logic of single_after_bracket() was checked (module not imported: joblib missing in the tool environment), and it reproduces the existing bracket_single_after.json exactly. (tag_compare.py
opens after_photos.csv when imported and after_photo.py imports tag_compare, so the very first creation of
after_photos.csv needs that csv to exist; the first-run file is kept in the data folder.)
Run with PYTHONPATH=<wt>/src:<plan2 pylib>."""
import csv, json, math, os, sqlite3, sys, time
from datetime import datetime, timedelta
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
WT = os.path.abspath(os.path.join(HERE, "..", ".."))
EXP = os.path.join(WT, "experiments", "663-segmentation-plans")
sys.path[:0] = [os.path.join(EXP, "harness"), os.path.join(EXP, "plan1"), os.path.join(EXP, "plan2")]
import joblib
import geometry as G
import npec_rig.segmentation as seg
from npec_rig.calibration_store import load_calibration
from npec_rig.tags import detect_tags
from p2method import P2

HOME = os.path.expanduser("~")
OUT = f"{HOME}/temp.nobackup/npec-668-data/plants"
RUNS = f"{HOME}/temp.nobackup/segmentation-plans/runs"
R444 = f"{HOME}/temp.nobackup/444-reprocess-app"
TAG_MM = 39.95
BRACKET = os.path.join(WT, "experiments", "round3-helios", "bracket.json")
FIELDS = ["source", "method", "scale_source", "date", "view_id", "view_time_utc", "role", "tray_tag", "cell", "area_px",
          "mm2_per_px", "area_mm2", "flags"]
_cal = {}


def uncached_tags(rgb, key):
    from npec_rig.tags import TagDetection
    return detect_tags(rgb)


G.detected_tags = uncached_tags


def scale_field(cap):
    cal = G.conn("R444").execute("select calibration from capture where id=?", (cap,)).fetchone()[0]
    if cal not in _cal:
        _cal[cal] = load_calibration(f"{R444}/calibration/{cal}.json").scale_field
    return _cal[cal]


def tag_side(corners):
    out = []
    for c in corners:
        c = np.asarray(c, float)
        out.append(np.mean([math.dist(c[i], c[(i + 1) % 4]) for i in range(4)]))
    return float(np.mean(out)) if out else None


def model():
    fz = json.load(open(f"{RUNS}/plan2/frozen_v1.json"))
    clf = joblib.load(f"{RUNS}/plan2/models/p2_v1_interim.joblib"); clf.n_jobs = 8
    assert fz["thr"] == 0.4 and fz["min_mm2"] == 0.5
    return P2(clf, fz["thr"], fz["min_mm2"])


def run_photo(fn, cap, role, tray_tags, save_mask=False):
    t0 = time.time()
    row = G.capture_row("R444", cap)
    rgb = G.decode(G.photo_path("R444", cap))
    trays = [t for t in G.load_trays("R444", cap, rgb) if t.tray_id in tray_tags]
    sf = scale_field(cap)
    t1 = time.time()
    mask = fn(rgb, trays)
    t2 = time.time()
    if save_mask:
        np.savez_compressed(f"{OUT}/masks/{cap}.npz", packed=np.packbits(mask), shape=np.array(mask.shape))
    rows = []
    date = row["taken_at"][:10]
    for t in trays:
        cells = list(t.cells)
        ms = seg.measure_cells(mask, cells, sf, outline_px=t.outline)
        side = tag_side(t.tag_corners)
        tag_mm2 = (TAG_MM / side) ** 2 if side else None
        for c, m in zip(cells, ms):
            fl = []
            if c.holds != "plant": fl.append(f"holds_{c.holds}")
            if c.name == "A1": fl.append("tag_cell_excluded")
            if m.over_other_cells: fl.append("over_other_cells")
            own = (m.area_mm2 / m.plant_px) if m.plant_px else sf.mm_per_px(*c.centre) ** 2
            for sc, k in (("own", own), ("tag", tag_mm2)):
                if k is None: continue
                rows.append(dict(source="rig", method="pixel_forest", scale_source=sc, date=date, view_id=cap,
                                 view_time_utc=row["taken_at"], role=role, tray_tag=t.tray_id, cell=c.name,
                                 area_px=m.plant_px, mm2_per_px=k, area_mm2=m.plant_px * k, flags=";".join(fl)))
    return rows, dict(read_s=t1 - t0, forest_s=t2 - t1, n_trays=len(trays), total_s=time.time() - t0)


def noise_captures(before_id, tray_tags, nearest=None):
    c = G.conn("R444")
    t0 = c.execute("select taken_at from capture where id=?", (before_id,)).fetchone()[0]
    lo = (datetime.fromisoformat(t0) - timedelta(minutes=30)).isoformat()
    q = c.execute("""select c.id, c.taken_at from capture c left join exclusion e on e.capture_id=c.id
                     where c.experiment_id=18 and e.name is null and c.taken_at < ? and c.taken_at >= ? order by c.taken_at desc""",
                  (t0, lo)).fetchall()
    ids = [r[0] for r in q]
    return ids[:nearest] if nearest else ids


AFTER_CSV = f"{HOME}/temp.nobackup/npec-668-data/after_photos.csv"


def single_after_bracket():
    """bracket.json with the one stable after-photo per date (after_photos.csv); written to plants/bracket_single_after.json."""
    after = {a["date"]: a for a in csv.DictReader(open(AFTER_CSV))}
    out = []
    for b in json.load(open(BRACKET)):
        a = after[b["date"]]
        out.append(dict(b, after_id=int(a["capture_id"]), after_at=a["time_utc"], after_path=a["photo_path"]))
    json.dump(out, open(f"{OUT}/bracket_single_after.json", "w"), indent=1)
    return out


def main():
    mode = sys.argv[1]
    nearest = int(sys.argv[2]) if len(sys.argv) > 2 else None
    br = single_after_bracket()
    fn = model()
    path = f"{OUT}/rig_areas_{mode}.csv"
    done = set()
    if os.path.exists(path):
        done = {r["view_id"] for r in csv.DictReader(open(path))}
    w = csv.DictWriter(open(path, "a", newline=""), FIELDS)
    if not done: w.writeheader()
    jobs = {}
    if mode == "pairs":
        for b in br:
            for k, role in (("before_id", "before"), ("after_id", "after")):
                jobs.setdefault((b[k], role), set()).add(b["tray_tag"])
    else:
        for b in br:
            for cid in noise_captures(b["before_id"], None, nearest):
                jobs.setdefault((cid, "noise"), set()).add(b["tray_tag"])
    for (cap, role), tags in sorted(jobs.items(), key=lambda kv: kv[0][0]):
        if str(cap) in done: continue
        rows, info = run_photo(fn, cap, role, tags, save_mask=(mode == "pairs"))
        w.writerows(rows); w.writerow  # noqa
        print(cap, role, sorted(tags), info, flush=True)
        sys.stdout.flush()


if __name__ == "__main__":
    main()
