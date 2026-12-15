"""Shared helpers for the #599 lens-model investigation (b-lensmodel). Research code, not app code."""
import json
import math
import os
import pickle
from pathlib import Path

import cv2
import numpy as np

WT = Path(__file__).resolve().parents[2]  # the repository
DATA = Path(os.environ.get("T2_EXTREME_DATA", "."))  # the copied photos, see README.md
WORK = Path(".")  # every step reads and writes in the folder it is run from
W, H = 4056, 3040

_man = json.load(open(WT / "reference/calibration-sheets/apriltags-36h11-30mm-a4-300-449.manifest.json"))
LAYOUT = {t["id"]: (t["page"], t["center_x_mm"], t["center_y_mm"]) for t in _man["tags"]}
TAG_MM = 30.0

# Corner offsets in page mm (x right, y up), in the detector's corner order. Chosen by test_order.
CORNER_OFFSETS = None


def side_px(c):
    c = np.asarray(c)
    return float(np.mean(np.hypot(*(np.roll(c, -1, 0) - c).T)))


def sheets(dets, link=1.9):
    """Group calibration-tag detections into sheet instances: same page, centres within `link`
    times the local tag side of each other, connected components. Returns list of lists."""
    cal = [d for d in dets if d.tag_id in LAYOUT]
    n = len(cal)
    parent = list(range(n))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i in range(n):
        for j in range(i + 1, n):
            a, b = cal[i], cal[j]
            if LAYOUT[a.tag_id][0] != LAYOUT[b.tag_id][0]:
                continue
            s = 0.5 * (side_px(a.corners) + side_px(b.corners))
            pa, pb = LAYOUT[a.tag_id], LAYOUT[b.tag_id]
            mm = math.hypot(pa[1] - pb[1], pa[2] - pb[2])
            d = math.dist(a.centre, b.centre)
            # neighbours only, and image distance roughly matching printed distance
            if mm < 60 and d < link * s and 0.6 < (d / s * TAG_MM) / mm < 1.6:
                parent[find(i)] = find(j)
    groups = {}
    for i in range(n):
        groups.setdefault(find(i), []).append(cal[i])
    out = []
    for g in groups.values():
        ids = [d.tag_id for d in g]
        if len(ids) != len(set(ids)):
            # duplicate ids: split by keeping the larger cluster for each id (rare); report
            print("warning: duplicate ids in one sheet group", sorted(ids))
            continue
        if len(g) >= 4:
            out.append(g)
    return out


def sheet_points(group, offsets):
    """Object (page mm) and image (px) points for every corner of every tag of one sheet."""
    obj, img, tag_index, side = [], [], [], []
    for k, d in enumerate(group):
        _, cx, cy = LAYOUT[d.tag_id]
        s = side_px(d.corners)
        for (ox, oy), (u, v) in zip(offsets, d.corners):
            obj.append((cx + ox * TAG_MM / 2, cy + oy * TAG_MM / 2))
            img.append((u, v))
            tag_index.append(k)
            side.append(s)
    return np.array(obj, float), np.array(img, float), np.array(tag_index), np.array(side)


BASE = [(-1, 1), (1, 1), (1, -1), (-1, -1)]


def candidate_orders():
    cands = []
    for flip in (False, True):
        b = [(-x, y) for x, y in BASE] if flip else BASE
        for r in range(4):
            cands.append(b[r:] + b[:r])
    return cands


def load_dets():
    return pickle.load(open(WORK / "det_raw.pkl", "rb"))


def to_gray(path):
    from PIL import Image
    return np.asarray(Image.open(path).convert("RGB"))


def centre_points(group):
    """Printed tag centres (page mm) and measured centres (mean of the 4 corners, px)."""
    obj = np.array([LAYOUT[d.tag_id][1:] for d in group], float)
    img = np.array([np.mean(d.corners, axis=0) for d in group], float)
    side = np.array([side_px(d.corners) for d in group])
    return obj, img, side
