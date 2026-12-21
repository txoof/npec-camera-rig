"""One photo, frozen pixel forest (thr 0.4, min piece 0.5 mm2 from frozen_v1.json): decode, forest mask of each
tray, the app's cell rule, cell areas. usage: unit.py PHOTO.jpg BUNDLE.json [OUTDIR]   (OUTDIR default results/exp18)
Env: FOREST_JOBS (threads and forest n_jobs, default 1). Writes OUTDIR/<photo_id>.csv atomically; does nothing when
it exists. Method identical to reprocess-timing/worker.py one(); the geometry comes from BUNDLE (no rig.db)."""
import os, sys
JOBS = int(os.environ.get("FOREST_JOBS", "1"))
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[v] = str(JOBS)
import csv, hashlib, json, platform, socket, time
from collections import namedtuple
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE / "src"), str(HERE / "plan2")]
import cv2, numpy as np
import sklearn, joblib
cv2.setNumThreads(JOBS)

from p2method import P2
import cellrule as CR
from common import poly_mask                  # plan1/common.py, put on the path by p2method

MODEL_SHA256 = "617fed41a2c7246725fea09ce172e45a69f0ab6d10cc42a87f10a609ee2330cd"
Cell = namedtuple("Cell", "name centre corners holds")
Tray = namedtuple("Tray", "tray_id outline tag_corners cells mm2_per_px")


def sha_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()


def load_trays(bundle):
    out = []
    for t in bundle["trays"]:
        cells = [Cell(c["name"], tuple(c["centre"]), tuple(tuple(p) for p in c["corners"]), c["holds"]) for c in t["cells"]]
        out.append(Tray(t["tray_id"], np.asarray(t["outline"], float), [np.asarray(c, float) for c in t["tag_corners"]],
                        cells, float(t["mm2_per_px"])))
    return out


def tray_mask_sha(mask, tr):
    """sha256 of the packed mask inside the tray's outline, over the outline's bounding box (+ the box)."""
    H, W = mask.shape
    o = tr.outline
    x0, y0 = np.clip(np.floor(o.min(0)).astype(int), 0, [W, H])
    x1, y1 = np.clip(np.ceil(o.max(0)).astype(int) + 1, 0, [W, H])
    inside = poly_mask((y1 - y0, x1 - x0), [o], offset=np.array([x0, y0], float))
    m = mask[y0:y1, x0:x1] & inside
    return hashlib.sha256(f"{x0},{y0},{x1},{y1}|".encode() + np.packbits(m, axis=None).tobytes()).hexdigest()


def main():
    photo, bpath = sys.argv[1], sys.argv[2]
    outdir = Path(sys.argv[3] if len(sys.argv) > 3 else "results/exp18")
    bundle = json.load(open(bpath))
    pid = bundle["photo_id"]
    dest = outdir / f"{pid}.csv"
    if dest.exists():
        print(f"{pid}: {dest} exists, skipped", flush=True)
        return
    t0 = time.perf_counter()
    model_path = HERE / "model" / "p2_v1_interim.joblib"
    model_sha = sha_file(model_path)
    if model_sha != MODEL_SHA256:
        raise SystemExit(f"model sha256 {model_sha} is not the frozen forest")
    fz = json.load(open(HERE / "model" / "frozen_v1.json"))
    clf = joblib.load(model_path)
    clf.n_jobs = JOBS
    fn = P2(clf, fz["thr"], fz["min_mm2"])
    assert fz["thr"] == 0.4
    t1 = time.perf_counter()
    img = cv2.imread(photo, cv2.IMREAD_COLOR)
    if img is None:
        raise SystemExit(f"cannot decode {photo}")
    rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    trays = load_trays(bundle)
    mask = fn(rgb, trays)
    pieces = CR.cell_pieces_for(mask, trays)
    rows = []
    for tr in trays:
        sha = tray_mask_sha(mask, tr)
        for k, c in enumerate(tr.cells):
            if c.holds == "tag":
                continue
            px = pieces[tr.tray_id].count(k) if tr.tray_id in pieces else 0
            rows.append((pid, tr.tray_id, c.name, px, repr(px * tr.mm2_per_px), sha))
    secs = round(time.perf_counter() - t1, 3)      # decode to cell areas; model load (t0 to t1) not counted
    meta = (socket.gethostname(), model_sha, sha_file(Path(__file__).resolve()), platform.python_version(),
            sklearn.__version__, np.__version__, secs)
    outdir.mkdir(parents=True, exist_ok=True)
    tmp = outdir / f".{pid}.csv.{os.getpid()}.tmp"
    with open(tmp, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["photo_id", "tray", "cell", "mask_px", "area_mm2", "tray_mask_sha256", "host", "model_sha256",
                    "worker_sha256", "python", "sklearn", "numpy", "seconds"])
        for r in rows:
            w.writerow(list(r) + list(meta))
        f.flush(); os.fsync(f.fileno())
    os.rename(tmp, dest)
    print(f"{pid}: {len(rows)} cells, {len(trays)} trays, {secs} s on {meta[0]}", flush=True)


main()
