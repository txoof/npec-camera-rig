"""Check the recovered hand outlines in ../outlines/ against the values logged before they were lost (#715,
metrology log 65.18). Reads repo files only. Every expected value below is copied from the log or from a table
committed before the loss, never computed from the recovered files.

Run from this folder with a Python that has numpy and matplotlib (e.g. ~/temp.nobackup/npec-406-nn/env/bin/python).
Raster: experiments/645-exp18-group-bias/code/roi.py, the even-odd rasteriser of logs 61 and 65.
"""
import csv, hashlib, os, sys

import numpy as np
from matplotlib.path import Path

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "outlines")
REPO = os.path.join(HERE, "..", "..", "..")
sys.path.insert(0, os.path.join(REPO, "experiments", "645-exp18-group-bias", "code"))
import roi  # noqa: E402
from roifile import name, true_len  # noqa: E402


def mask(fn, box):
    """Even-odd raster of an ROI on the pixel grid box = (x0, y0, x1, y1)."""
    parts, _ = roi.polys(fn)
    gx, gy = np.meshgrid(np.arange(box[0], box[2]) + 0.5, np.arange(box[1], box[3]) + 0.5)
    pts = np.c_[gx.ravel(), gy.ravel()]
    acc = np.zeros(len(pts), bool)
    for q in parts:
        acc ^= Path(q).contains_points(pts)
    return acc


def bounds(*fns):
    xs, ys = [], []
    for fn in fns:
        for q in roi.polys(fn)[0]:
            xs += [p[0] for p in q]
            ys += [p[1] for p in q]
    return int(min(xs)) - 1, int(min(ys)) - 1, int(max(xs)) + 2, int(max(ys)) + 2


def check(label, got, want, source="logged"):
    print(f"{'PASS' if got == want else 'FAIL'}  {label}: {got} ({source} {want})")


# 1. The files are the ones in the manifest, each cut to exactly the length ImageJ writes, named as its file.
rows = list(csv.DictReader(open(os.path.join(OUT, "manifest.csv"))))
ok = 0
for r in rows:
    b = open(os.path.join(OUT, r["path"]), "rb").read()
    ok += (len(b) == int(r["bytes"]) == true_len(b) and hashlib.sha256(b).hexdigest() == r["sha256"]
           and ("other-saves" in r["path"] or name(b) == os.path.basename(r["path"])[:-4]))
check("manifest files intact", ok, len(rows), "rows in manifest:")

# 2. Exp 18 set B: area of each of the 60 scored outlines = ref_px of the committed table (log 65.7).
ref = {r["item"]: int(r["ref_px"]) for r in csv.DictReader(open(os.path.join(
    REPO, "experiments", "d6-hybrid-repro", "setB", "items_grow.csv")))}
check("set B items with area = ref_px", sum(roi.area(os.path.join(OUT, "exp18-setB", i + ".roi"))[0] == px
                                            for i, px in ref.items()), 60)

# 3. Exp 18 twins (log 64.14.2): corrected draft against the outline drawn from scratch, 10 plants.
twins = list(csv.DictReader(open(os.path.join(OUT, "exp18-setB", "twins.csv"))))
s = np.array([roi.area(os.path.join(OUT, "exp18-setB", t["scratch_item"] + ".roi"))[0] for t in twins])
c = np.array([roi.area(os.path.join(OUT, "exp18-setB", t["corrected_draft_item"] + ".roi"))[0] for t in twins])
r = c / s - 1
check("twins, mean of per-plant ratios", f"{r.mean():+.1%}", "+4.7%")
check("twins, pooled ratio", f"{c.sum() / s.sum() - 1:+.1%}", "+3.7%")
check("twins, range", f"{r.min():+.1%} to {r.max():+.1%}", "-0.1% to +11.9%")

# 4. Round 1 corrections (log 64.6): draft to corrected IoU, cells 08 and 10 drawn from scratch.
cells = sorted(f[:-4] for f in os.listdir(os.path.join(OUT, "corrections1")) if f.endswith(".roi"))
nodraft = [n for n in cells if not os.path.exists(os.path.join(OUT, "corrections1", "drafts", n + ".roi"))]
check("corrections without a draft", nodraft, ["cell08", "cell10"])
ious = []
for n in cells:
    if n in nodraft:
        continue
    a_fn = os.path.join(OUT, "corrections1", n + ".roi")
    d_fn = os.path.join(OUT, "corrections1", "drafts", n + ".roi")
    box = bounds(a_fn, d_fn)
    a, d = mask(a_fn, box), mask(d_fn, box)
    ious.append((a & d).sum() / (a | d).sum())
ious = np.array(ious)
check("corrections, median IoU draft to corrected", f"{np.median(ious):.3f}", "0.973")
check("corrections, IoU above 0.95", f"{(ious > 0.95).sum()} of {len(ious)}", "22 of 28")

# 5. Exp 5 test outlines (log 64.9): areas written in the outline check.
check("exp 5 plant17 area", roi.area(os.path.join(OUT, "exp5", "plant17.roi"))[0], 44462)
check("exp 5 plant19 area (ImageJ 43829 less 14 px)", roi.area(os.path.join(OUT, "exp5", "plant19.roi"))[0], 43815)
check("exp 5 plant12 area inside its 588 x 588 crop (ImageJ)",  # its outline runs 8 px past the left edge
      int(mask(os.path.join(OUT, "exp5", "plant12.roi"), (0, 0, 588, 588)).sum()), 41810)
