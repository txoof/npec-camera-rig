"""#668 three-way step 5: one wide table, one row per tray position (A1 left out), with every system's value on both cuts and both scales.
Reads: rig_areas.csv + masks (rig_three.py), s1/ (helios_export.py), the Helios export masks (untrusted data, read only), iPhonotype's
comparison.csv / coverage.csv, and primary.npz (the 60 mm square of each position as an mm2 weight on every pixel of the rig's own 09:35:50 photo;
copy from the #665 repro, ~/temp.nobackup/d6-hybrid-repro/report/Evidence/primary.npz, np.load without pickle).
Cuts: 'cell' = each system's own value (rig: app cell rule; Helios: AREA_MM; iPhonotype: reference). 'sq' = inside iPhonotype's 60 mm square:
rig 09:35:50 and 09:40:50 .. 11:15:50 mask pixels inside the square (09:35:50 exactly from primary.npz; other photos and Helios: the square's 4 corners
carried by an affine map fitted on the 20 cell centres of capture 5740 -> the other picture; the tray's shift between 5740 and each rig photo is written to
tray_shift.csv). Scales: 'own' (rig ScaleField at the cell, Helios psx*psy, iPhonotype's mm2) and 'tag' (each system's tray-tag reading = 39.95 mm;
iPhonotype x (39.95/40.3)^2). 'ip' = the rig mask scored with iPhonotype's per-pixel mm2 (09:35:50 only).
    PYTHONPATH=<wt>/src:<plan2 pylib> python aperture_three.py"""
import csv, glob, json, os, sqlite3, sys
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from helios_export import read_xsel, mask_bool
H = os.path.expanduser("~/temp.nobackup/npec-668-data"); OUT = f"{H}/three-way"
EV = f"{H}/iphonotype-site/Evidence"; OV = f"{H}/iphonotype-site/Overheads"
EXPORT = os.path.expanduser("~/temp.nobackup/helios-668-jochem/export/ME_2026_000_Jochem/RGB2")
PRIMARY = os.path.expanduser("~/temp.nobackup/d6-hybrid-repro/report/Evidence/primary.npz")
RIGCAPS = {"0935": 5740, "0940": 5741, "1000": 5745, "1115": 5760}
MINS = ("4.0", "0.5")
IPH_TAG = (39.95 / 40.3) ** 2
R = lambda p: list(csv.DictReader(open(p)))
PARTIAL = {(4, "C5"), (4, "D5"), (7, "A2"), (7, "A3"), (7, "A4")}


def load_mask(cap, mn):
    z = np.load(f"{OUT}/masks/{cap}_{mn}.npz", allow_pickle=False)
    return np.unpackbits(z["packed"])[:int(np.prod(z["shape"]))].reshape(tuple(z["shape"])).astype(bool)


def count(mask, poly):
    x0, y0 = np.floor(poly.min(0)).astype(int); x1, y1 = np.ceil(poly.max(0)).astype(int) + 1
    x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, mask.shape[1]), min(y1, mask.shape[0])
    if x1 <= x0 or y1 <= y0: return 0, 0
    f = np.zeros((y1 - y0, x1 - x0), np.uint8)
    cv2.fillPoly(f, [np.round(poly - [x0, y0]).astype(np.int32).reshape(-1, 1, 2)], 1)
    return int((mask[y0:y1, x0:x1] & (f > 0)).sum()), int(f.sum())


def affine(src, dst):
    A = np.c_[src, np.ones(len(src))]
    M, *_ = np.linalg.lstsq(A, dst, rcond=None)
    return M, float(np.hypot(*(A @ M - dst).T).max())


def apply(M, pts):
    return np.c_[pts, np.ones(len(pts))] @ M


def main():
    con = sqlite3.connect(f"file:{H}/prod/rig.db?mode=ro", uri=True)
    cen = {}
    for cap in RIGCAPS.values():
        for t, c, x, y in con.execute("select tray_id,cell,centre_x_px,centre_y_px from cell_reading where capture_id=? and tray_id is not null", (cap,)):
            cen.setdefault(cap, {}).setdefault(t, {})[c] = np.array([x, y])
    rig = {}
    for r in csv.DictReader(open(f"{OUT}/rig_areas.csv")):
        if int(r["capture"]) in RIGCAPS.values():
            rig[(int(r["capture"]), int(r["tray_tag"]), r["cell"], r["min_piece_mm2"], r["scale_source"])] = (int(r["area_px"]), float(r["mm2_per_px"]), float(r["area_mm2"]))
    masks = {(cap, mn): load_mask(cap, mn) for cap in RIGCAPS.values() for mn in MINS}
    z = np.load(PRIMARY, allow_pickle=False)
    names = [str(n) for n in z["name"]]; xy0 = z["xy0"]; W = z["area_mm2"]
    sq = {}
    for i, n in enumerate(names):
        t, c = n.split("-")
        w = W[i] > 0; ys, xs = np.nonzero(w)
        pts = np.c_[xs + xy0[i][0], ys + xy0[i][1]].astype(np.float32)
        box = cv2.boxPoints(cv2.minAreaRect(pts))
        sq[(int(t), c)] = dict(i=i, box=box, w=w, x0=int(xy0[i][0]), y0=int(xy0[i][1]))
    comp = {tuple([int(r["name"].split("-")[0]), r["name"].split("-")[1]]): r for r in R(f"{EV}/0935/comparison.csv")}
    cover = {(int(r["tray"]), r["name"].split("-")[1]): r for r in R(f"{OV}/coverage.csv") if r["close"] == "True"}
    # Helios
    hmap = {r["scan"]: r for r in R(f"{OUT}/s1/helios_scale.csv") if r["image_variant"] == "FishEyeCorrected"}
    hareas = R(f"{OUT}/s1/helios_areas.csv")
    hcell = {}
    for r in hareas:
        hcell[(int(r["tray_tag"]), r["cell"], r["scale_source"])] = r
    hel = {}   # tray -> dict
    for scan, r in hmap.items():
        tray = int(r["tray_tag"]); hs, date = scan.split("_")
        stem = os.path.basename(glob.glob(f"{EXPORT}/Analysis/PlantMask/141_*_{date}_*_PS_Tray_{hs}_RGB2_PlantMask.xsel")[0]).split("_RGB2_")[0]
        psx, psy, _, _ = read_xsel(f"{EXPORT}/Analysis/PlantMask/{stem}_RGB2_PlantMask.xsel")
        _, _, _, polys = read_xsel(glob.glob(f"{EXPORT}/Analysis/TrayMask/{stem}_RGB2_*_TrayMask.xsel")[0])
        pm = mask_bool(f"{EXPORT}/Analysis/PlantMask/{stem}_RGB2_PlantMask.png")
        img = cv2.imread(f"{EXPORT}/Measurement/{stem}_RGB2_FishEyeCorrected.png").astype(np.float32) / 255
        exg = 4 * img[:, :, 1] - 3 * img[:, :, 0] - img[:, :, 2]
        hel[tray] = dict(psx=psx, psy=psy, tagppm=float(r["tag_px_per_mm"]), polys={k: v.mean(0) for k, v in polys.items()}, pm=pm, exg=exg, stem=stem)
    rows, shifts = [], []
    for (t, c), s in sorted(sq.items()):
        if c == "A1": continue
        n = f"{t}-{c}"
        group = "partial" if (t, c) in PARTIAL else ("empty_opening" if (t == 27 and c in {"B5", "C1", "C2", "C3", "C4", "C5", "D1", "D2", "D3", "D4", "D5"}) else "plant")
        if (t, c) == (19, "D5"): group = "plant_no_clear_leaf"
        row = dict(tray=t, cell=c, name=n, group=group)
        box = s["box"]
        for lab, cap in RIGCAPS.items():
            if cap == 5740:
                M = None; poly = box
            else:
                common = [k for k in cen[5740][t] if k in cen[cap][t] and k != "A1"]
                M, res = affine(np.array([cen[5740][t][k] for k in common]), np.array([cen[cap][t][k] for k in common]))
                poly = apply(M, box)
                ctr = np.mean([cen[5740][t][k] for k in common], 0)
                shifts.append(dict(tray=t, capture=cap, shift_mm=float(np.hypot(*(apply(M, ctr[None])[0] - ctr))) * 0.2032, affine_resid_px=res))
            for mn in MINS:
                m = masks[(cap, mn)]
                ow = rig[(cap, t, c, mn, "own")]; tg = rig[(cap, t, c, mn, "tag")]
                tag_ = f"{lab}_{mn}"
                row[f"rig_{tag_}_cell_own"] = ow[2]; row[f"rig_{tag_}_cell_tag"] = tg[2]; row[f"rig_{tag_}_cell_px"] = ow[0]
                if cap == 5740:
                    mm = m[s["y0"]:s["y0"] + 384, s["x0"]:s["x0"] + 384]
                    px = int((mm & s["w"]).sum())
                    row[f"rig_{tag_}_sq_ip"] = float((W[s["i"]] * mm).sum())
                    ring = cv2.dilate(s["w"].astype(np.uint8), np.ones((7, 7), np.uint8)) - cv2.erode(s["w"].astype(np.uint8), np.ones((7, 7), np.uint8))
                    row[f"rig_{tag_}_edge_px"] = int((mm & (ring > 0)).sum())
                else:
                    px, _ = count(m, poly)
                row[f"rig_{tag_}_sq_px"] = px
                row[f"rig_{tag_}_sq_own"] = px * ow[1]; row[f"rig_{tag_}_sq_tag"] = px * tg[1]
        row["rig_dist_centre_px"] = float(np.hypot(*(cen[5740][t][c] - np.array([4576, 3472]))))
        # Helios
        h = hel[t]; common = [k for k in cen[5740][t] if k in h["polys"] and k != "A1"]
        M, res = affine(np.array([cen[5740][t][k] for k in common]), np.array([h["polys"][k] for k in common]))
        hp = apply(M, box); hpx, hsq = count(h["pm"], hp)
        ho, ht = hcell[(t, c, "own")], hcell[(t, c, "tag")]
        row.update(helios_affine_resid_px=res, helios_cell_px=int(ho["area_px"]), helios_cell_own=float(ho["area_mm2"]), helios_cell_tag=float(ht["area_mm2"]),
                   helios_sq_px=hpx, helios_sq_own=hpx * h["psx"] * h["psy"], helios_sq_tag=hpx / h["tagppm"] ** 2, helios_no_pot=int("no_pot" in ho["flags"]),
                   helios_dist_centre_px=float(np.hypot(*(h["polys"][c] - np.array([h["pm"].shape[1] / 2, h["pm"].shape[0] / 2])))))
        x0, y0 = np.floor(hp.min(0)).astype(int); x1, y1 = np.ceil(hp.max(0)).astype(int) + 1
        f = np.zeros((y1 - y0, x1 - x0), np.uint8); cv2.fillPoly(f, [np.round(hp - [x0, y0]).astype(np.int32).reshape(-1, 1, 2)], 1)
        e = h["exg"][y0:y1, x0:x1]; fb = f > 0
        row["helios_sq_near_cutoff_share"] = float((fb & (e > 0) & (e < 0.05)).sum() / max(fb.sum(), 1))
        row["helios_sq_px_total"] = hsq
        # iPhonotype
        r = comp[(t, c)]
        prim = all(r[k] == "True" for k in ("pot_present", "still_complete", "camera_complete", "primary"))
        row["iph_primary"] = int(prim)
        row["iph_ref_own"] = float(r["reference"]) if r["reference"] else ""
        row["iph_ref_tag"] = float(r["reference"]) * IPH_TAG if r["reference"] else ""
        row["iph_strict"] = r["strict"]; row["iph_loose"] = r["loose"]
        cv = cover.get((t, c))
        row["iph_border_px"] = cv["green_at_border_px"] if cv else ""
        row["iph_offset_centre_px"] = float(np.hypot(float(cv["centre_u"]) - 960, float(cv["centre_v"]) - 720)) if cv else ""
        rows.append(row)
    keys = []
    for r in rows:
        for k in r:
            if k not in keys: keys.append(k)
    w = csv.DictWriter(open(f"{OUT}/three_long.csv", "w", newline=""), keys); w.writeheader(); w.writerows(rows)
    w = csv.DictWriter(open(f"{OUT}/tray_shift.csv", "w", newline=""), list(shifts[0])); w.writeheader()
    seen = set()
    for s_ in shifts:
        k = (s_["tray"], s_["capture"])
        if k not in seen: seen.add(k); w.writerow(s_)
    print("rows", len(rows), {g: sum(r["group"] == g for r in rows) for g in {r["group"] for r in rows}})


if __name__ == "__main__":
    main()
