"""#668 three-way step 7: per-plant category flags (plan section 7, criteria fixed in the plan and log 66.9; C6 height dropped, decision D2).
Reads three_long.csv, noise.csv, flag0935.csv; decodes rig photos 5741 and 5745 for the mat/soil share. Writes categories.csv (one row per position).
 C1 leaves into neighbouring cells: rig (cell/square - 1) on the 5741 photo (4 mm2, own scale) above the rig's 5-minute noise of its size band, or iPhonotype green_at_border_px > 0, or rig mask pixels (09:35:50) in a 3 px ring on the square's edge.
 C2 size band (below). Size = geometric mean of the rig (5741), Helios and iPhonotype values inside the square (own scale); the two available if one is missing.
 C3 position: C3_rig_centre = rig cell centre within 1500 px of the image centre; C3_helios_far / C3_iph_far = top quarter of distance from the picture centre (Helios) or of offset from the close still's centre (iPhonotype).
 C4 leaf colour: C4_iph = top quarter of (loose - strict)/reference; C4_helios = top quarter of the share of square pixels with 0 < excess green < 0.05.
 C5 mats and soil: share of the square that is neither plant (forest mask 4 mm2) nor blue mat (flag_mats.py hue 95 to 125, saturation >= 90, value >= 50, 9 px closing): top quarter. mat_share_5741 for iPhonotype/rig pairs, mat_share_5745 for Helios pairs.
 C7 09:35:50 flagged (flag0935.csv).
Quarters are taken over the analysed plants (size >= 10 mm2, primary or partial)."""
import csv, os, sys
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
H = os.path.expanduser("~/temp.nobackup/npec-668-data"); OUT = f"{H}/three-way"
EDGES = [10, 50, 100, 200, 500]; BANDS = ["<10", "10-50", "50-100", "100-200", "200-500", ">500"]
band = lambda v: BANDS[int(np.searchsorted(EDGES, v, side="right"))]
R = lambda p: list(csv.DictReader(open(p)))
HUE, SAT, VAL, CLOSE = (95, 125), 90, 50, 9


def f(r, k):
    v = r.get(k, "")
    return float(v) if v not in ("", None) else float("nan")


def size_of(r):
    v = [f(r, "rig_0940_4.0_sq_own"), f(r, "helios_sq_own"), f(r, "iph_ref_own")]
    v = [x for x in v if x == x and x > 0]
    return float(np.exp(np.mean(np.log(v)))) if len(v) >= 2 else float("nan")


def mat_share(photo_path, cap, rows, mask, W_corner):
    """share of each square neither plant nor blue mat on one rig photo."""
    from aperture_three import affine, apply
    import sqlite3
    con = sqlite3.connect(f"file:{H}/prod/rig.db?mode=ro", uri=True)
    cen = {}
    for cc in (5740, cap):
        for t, c, x, y in con.execute("select tray_id,cell,centre_x_px,centre_y_px from cell_reading where capture_id=? and tray_id is not null", (cc,)):
            cen.setdefault(cc, {}).setdefault(t, {})[c] = np.array([x, y])
    img = cv2.imread(photo_path); hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV); del img
    out = {}
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (CLOSE, CLOSE))
    for r in rows:
        t, c = int(r["tray"]), r["cell"]; box = W_corner[(t, c)]
        common = [x for x in cen[5740][t] if x in cen[cap][t] and x != "A1"]
        M, _ = affine(np.array([cen[5740][t][x] for x in common]), np.array([cen[cap][t][x] for x in common]))
        poly = apply(M, box) if cap != 5740 else box
        x0, y0 = np.floor(poly.min(0)).astype(int); x1, y1 = np.ceil(poly.max(0)).astype(int) + 1
        fl = np.zeros((y1 - y0, x1 - x0), np.uint8); cv2.fillPoly(fl, [np.round(poly - [x0, y0]).astype(np.int32).reshape(-1, 1, 2)], 1); fl = fl > 0
        m = cv2.inRange(hsv[y0:y1, x0:x1], (HUE[0], SAT, VAL), (HUE[1], 255, 255)); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, k) > 0
        pl = mask[y0:y1, x0:x1]
        out[(t, c)] = float((fl & ~m & ~pl).sum() / max(fl.sum(), 1))
    return out


def main():
    from aperture_three import load_mask, PRIMARY
    L = R(f"{OUT}/three_long.csv")
    noise = {r["band_mm2"]: float(r["rig_5min_p95"]) for r in R(f"{OUT}/noise.csv")}
    flag = {r["name"]: r["flag"] for r in R(f"{OUT}/flag0935.csv")}
    z = np.load(PRIMARY, allow_pickle=False)
    W = {}
    for i, n in enumerate(z["name"]):
        t, c = str(n).split("-"); ys, xs = np.nonzero(z["area_mm2"][i] > 0)
        W[(int(t), c)] = cv2.boxPoints(cv2.minAreaRect(np.c_[xs + z["xy0"][i][0], ys + z["xy0"][i][1]].astype(np.float32)))
    pl = [r for r in L if r["group"] in ("plant", "partial", "plant_no_clear_leaf")]
    sizes = {r["name"]: size_of(r) for r in pl}
    ana = [r for r in pl if sizes[r["name"]] == sizes[r["name"]] and sizes[r["name"]] >= 10]
    q3 = lambda key, pop=ana: np.nanpercentile([key(r) for r in pop], 75)
    t_h = q3(lambda r: f(r, "helios_dist_centre_px")); t_i = q3(lambda r: f(r, "iph_offset_centre_px"))
    col_i = lambda r: (f(r, "iph_loose") - f(r, "iph_strict")) / f(r, "iph_ref_own") if f(r, "iph_ref_own") else float("nan")
    t_ci = q3(col_i); t_ch = q3(lambda r: f(r, "helios_sq_near_cutoff_share"))
    ms41 = mat_share(f"{H}/prod/experiments/2026-11-26_0d21bcf9/stills/2026-12-16/094050_161642.jpg", 5741, pl, load_mask(5741, "4.0"), W)
    ms45 = mat_share(f"{H}/prod/experiments/2026-11-26_0d21bcf9/stills/2026-12-16/100050_151151.jpg", 5745, pl, load_mask(5745, "4.0"), W)
    t_m41 = q3(lambda r: ms41[(int(r["tray"]), r["cell"])]); t_m45 = q3(lambda r: ms45[(int(r["tray"]), r["cell"])])
    rows = []
    for r in pl:
        n = r["name"]; k = (int(r["tray"]), r["cell"]); s = sizes[n]
        cs = f(r, "rig_0940_4.0_sq_own"); cc = f(r, "rig_0940_4.0_cell_own")
        c1a = bool(cs > 0 and (cc / cs - 1) > noise.get(band(s), 0)) if s == s else False
        row = dict(name=n, tray=r["tray"], cell=r["cell"], group=r["group"], size_mm2=s, band=band(s) if s == s else "", analysed=int(r in ana),
                   C1_rig_cell_over_sq=int(c1a), C1_iph_border=int(f(r, "iph_border_px") > 0), C1_rig_edge=int(f(r, "rig_0935_4.0_edge_px") > 0))
        row["C1"] = int(row["C1_rig_cell_over_sq"] or row["C1_iph_border"] or row["C1_rig_edge"])
        row["C3_rig_centre"] = int(f(r, "rig_dist_centre_px") < 1500)
        row["C3_helios_far"] = int(f(r, "helios_dist_centre_px") >= t_h); row["C3_iph_far"] = int(f(r, "iph_offset_centre_px") >= t_i) if f(r, "iph_offset_centre_px") == f(r, "iph_offset_centre_px") else 0
        row["C4_iph"] = int(col_i(r) >= t_ci) if col_i(r) == col_i(r) else 0
        row["C4_helios"] = int(f(r, "helios_sq_near_cutoff_share") >= t_ch)
        row["mat_share_5741"] = ms41[k]; row["mat_share_5745"] = ms45[k]
        row["C5_5741"] = int(ms41[k] >= t_m41); row["C5_5745"] = int(ms45[k] >= t_m45)
        row["C7_flag0935"] = int(flag.get(n) == "1")
        rows.append(row)
    w = csv.DictWriter(open(f"{OUT}/categories.csv", "w", newline=""), list(rows[0])); w.writeheader(); w.writerows(rows)
    print("rows", len(rows), "analysed", sum(r["analysed"] for r in rows), "thresholds quarter: helios_dist", t_h, "iph_off", t_i, "col_i", t_ci, "col_h", t_ch, "mat", t_m41, t_m45)


if __name__ == "__main__":
    main()
