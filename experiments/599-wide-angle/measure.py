"""Radial plot + row curvature from detected sheet tags (30.0 mm). Measured, no lens model."""
import json, math, sys, collections
import numpy as np
from npec_rig.calibration import sheet_layout
L = sheet_layout()
d = json.load(open(sys.argv[1]))
W, H = d["size"]; C = np.array([W / 2, H / 2])
S = 30.0
tags = [t for t in d["tags"] if t["kind"] == "sheet"]
sq = np.array([[-S/2, -S/2], [S/2, -S/2], [S/2, S/2], [-S/2, S/2]])  # tag's own corner order TL,TR,BR,BL
rows = []
for t in tags:
    q = np.array(t["corners"]); c = q.mean(0)
    # affine fit mm -> px over the 4 corners: px = A @ mm + b
    M = np.hstack([sq, np.ones((4, 1))]); sol, *_ = np.linalg.lstsq(M, q, rcond=None); A = sol[:2].T
    rvec = c - C; r = float(np.linalg.norm(rvec))
    ur = rvec / r if r > 1 else np.array([1.0, 0.0]); ut = np.array([-ur[1], ur[0]])
    Ai = np.linalg.inv(A)
    s_rad = 1 / np.linalg.norm(Ai @ ur); s_tan = 1 / np.linalg.norm(Ai @ ut)
    rows.append(dict(id=t["id"], x=c[0], y=c[1], r=r, side=t["side_px"], ppm_side=t["side_px"] / S,
                     ppm_rad=s_rad, ppm_tan=s_tan, ppm_area=math.sqrt(abs(np.linalg.det(A)))))
# group into physical sheets: same page & near neighbours
n = len(tags); parent = list(range(n))
def f(i):
    while parent[i] != i: parent[i] = parent[parent[i]]; i = parent[i]
    return i
for i in range(n):
    for j in range(i + 1, n):
        a, b = tags[i], tags[j]
        if L[a["id"]][0] != L[b["id"]][0] or a["id"] == b["id"]: continue
        dmm = math.hypot(L[a["id"]][1] - L[b["id"]][1], L[a["id"]][2] - L[b["id"]][2])
        dpx = math.dist(a["centre"], b["centre"])
        ppm = (a["side_px"] + b["side_px"]) / 2 / S
        if 30 <= dmm <= 60 and abs(dpx / dmm - ppm) / ppm < 0.35:
            parent[f(i)] = f(j)
groups = collections.defaultdict(list)
for i in range(n): groups[f(i)].append(i)
sheets = [g for g in groups.values() if len(g) >= 4]
for g in sheets:
    ids = [tags[i]["id"] for i in g]
    assert len(ids) == len(set(ids)), ("duplicate id in one sheet", sorted(ids))
# spacing-based px/mm between printed neighbours on one sheet
for g in sheets:
    for i in g:
        a = tags[i]; vals = []
        for j in g:
            b = tags[j]
            dmm = math.hypot(L[a["id"]][1] - L[b["id"]][1], L[a["id"]][2] - L[b["id"]][2])
            if 30 <= dmm <= 45: vals.append(math.dist(a["centre"], b["centre"]) / dmm)
        rows[i]["ppm_spacing"] = float(np.mean(vals)) if vals else None
# per sheet: homography residuals (printed mm -> px) and row/column sagitta
import cv2
sheet_out = []; lines = []
for g in sheets:
    mm = np.array([[L[tags[i]["id"]][1], L[tags[i]["id"]][2]] for i in g], np.float32)
    px = np.array([tags[i]["centre"] for i in g], np.float32)
    Hm, _ = cv2.findHomography(mm, px, 0)
    proj = cv2.perspectiveTransform(mm[None], Hm)[0]; res = np.linalg.norm(proj - px, axis=1)
    cen = px.mean(0)
    sheet_out.append(dict(n=len(g), centre=cen.tolist(), r=float(np.linalg.norm(cen - C)), H_rms=float(np.sqrt((res**2).mean())), H_max=float(res.max())))
    for axis, key in ((1, "row"), (0, "col")):
        by = collections.defaultdict(list)
        for k, i in enumerate(g): by[round(float(mm[k][axis]), 1)].append(k)
        for val, ks in by.items():
            if len(ks) < 4: continue
            ks.sort(key=lambda k: mm[k][1 - axis])
            p0, p1 = px[ks[0]], px[ks[-1]]; u = (p1 - p0) / np.linalg.norm(p1 - p0); nrm = np.array([-u[1], u[0]])
            dev = [(px[k] - p0) @ nrm for k in ks]
            lines.append(dict(kind=key, n=len(ks), length_px=float(np.linalg.norm(p1 - p0)), span_mm=float(abs(mm[ks[-1]][1-axis] - mm[ks[0]][1-axis])),
                              r_mid=float(np.linalg.norm(px[ks].mean(0) - C)), mid=px[ks].mean(0).tolist(),
                              sagitta=float(max(dev, key=abs)), ends=[p0.tolist(), p1.tolist()], pts=px[ks].tolist()))
json.dump(dict(tags=rows, sheets=sheet_out, lines=lines), open(sys.argv[2], "w"), indent=1)
R = np.array([t["r"] for t in rows])
print("sheet tags", len(rows), "sheets", len(sheets), "r range", R.min().round(), R.max().round())
for lo, hi in ((0, 300), (300, 700), (700, 1100), (900, 1100), (1100, 1300), (1400, 1600), (1600, 1800), (1800, 2000), (1900, 2100), (2000, 2600)):
    sel = [t for t in rows if lo <= t["r"] < hi]
    if not sel: print(f"r {lo}-{hi}: none"); continue
    med = lambda k: np.median([t[k] for t in sel if t.get(k) is not None])
    print(f"r {lo:4d}-{hi:4d} n={len(sel):3d} side {med('side'):6.1f}px ppm_side {med('ppm_side'):.3f} spacing {med('ppm_spacing'):.3f} radial {med('ppm_rad'):.3f} tangential {med('ppm_tan'):.3f}  rad/tan {med('ppm_rad')/med('ppm_tan'):.3f}")
for s in sorted(sheet_out, key=lambda s: s["r"]): print("sheet r=%4.0f n=%2d homography rms %.1f px max %.1f px" % (s["r"], s["n"], s["H_rms"], s["H_max"]))
for l in sorted(lines, key=lambda l: -abs(l["sagitta"]))[:12]: print("%s n=%d r_mid=%4.0f len=%4.0fpx (%3.0f mm) sagitta %.1f px  mid=(%d,%d)" % (l["kind"], l["n"], l["r_mid"], l["length_px"], l["span_mm"], l["sagitta"], *l["mid"]))
print("line count", len(lines), "sagitta |median| by r_mid:")
for lo, hi in ((0, 800), (800, 1300), (1300, 1800), (1800, 2600)):
    s = [abs(l["sagitta"]) for l in lines if lo <= l["r_mid"] < hi]
    if s: print(f"  r {lo}-{hi}: n={len(s)} median {np.median(s):.1f} max {max(s):.1f}")
