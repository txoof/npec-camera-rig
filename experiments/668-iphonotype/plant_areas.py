"""#668 stage plants: per-plant areas, rig before / Helios / rig after, both scales (log 66.6).
Reads plants/rig_areas_pairs.csv, s1/helios_areas.csv, round3-helios/cores_compare.csv (rule A, secondary).
Writes plants/plant_areas.csv (one row per date, tray, cell; A1 excluded), plants/a1_areas.csv (A1 of both tools),
plants/same_cell.csv (the same-cell check). Scales: 'own' = each instrument's own scale; 'tag' = the tray-tag scale of each.
Same-cell check: the rig app's cell outline (the cell square stored with the rig photo, 59.5 mm) is the ONE common outline.
Rig mask clipped to it directly; Helios PlantMask clipped to the same square carried into the Helios picture by an affine
map fitted on the 20 cell centres (rig cell centres -> Helios TrayMask polygon centres). Each rig photo (before, after) has its own
outline and gives its own Helios clipped value. No cell rule, no tray outline in the clipped counts."""
import csv, glob, json, os, sqlite3, sys
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from helios_export import read_xsel, mask_bool
HOME = os.path.expanduser("~")
D = f"{HOME}/temp.nobackup/npec-668-data"
EXPORT = f"{HOME}/temp.nobackup/helios-658/export/ME_2026_000_Wout/RGB2/Analysis"
DB = f"{HOME}/temp.nobackup/444-reprocess-app/rig.db"
BR = json.load(open(f"{D}/plants/bracket_single_after.json"))
CORES = os.path.join(HERE, "..", "round3-helios", "cores_compare.csv")


def read(p): return list(csv.DictReader(open(p)))


# Tray 7 holds 12 flat squares of known area (round3-helios/flat_targets.csv; log 24.4, 35); they are not plants.
SQUARES = {(r["date"], r["cell"]): r for r in read(os.path.join(HERE, "..", "round3-helios", "flat_targets.csv"))}
def is_empty_pot(tray, cell): return int(tray) == 7 and cell == "D5"   # no plant in the pot (Aaron, 2026-12-18)
def is_square(date, tray, cell): return int(tray) == 7 and (date, cell) in SQUARES


def load_long():
    rig = {}
    for r in read(f"{D}/plants/rig_areas_pairs.csv"):
        rig[(int(r["view_id"]), int(r["tray_tag"]), r["cell"], r["scale_source"])] = r
    hel = {}
    for r in read(f"{D}/s1/helios_areas.csv"):
        hel[(r["date"], int(r["tray_tag"]), r["cell"], r["scale_source"])] = r
    return rig, hel


def common_cell(rig, hel):
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    out = []
    pm_cache = {}
    for b in BR:
        tray, date = b["tray_tag"], b["date"]
        stem = glob.glob(f"{EXPORT}/PlantMask/*_{date}_*_Tray_{b['helios_tray']}_RGB2_PlantMask.xsel")[0].split("/")[-1].split("_RGB2_")[0]
        psx, psy, _, _ = read_xsel(f"{EXPORT}/PlantMask/{stem}_RGB2_PlantMask.xsel")
        _, _, _, tpolys = read_xsel(glob.glob(f"{EXPORT}/TrayMask/{stem}_RGB2_*_TrayMask.xsel")[0])
        pm = mask_bool(f"{EXPORT}/PlantMask/{stem}_RGB2_PlantMask.png")
        for role, key in (("before", "before_id"), ("after", "after_id")):
            cap = b[key]
            z = np.load(f"{D}/plants/masks/{cap}.npz")
            if cap not in pm_cache:
                pm_cache[cap] = np.unpackbits(z["packed"])[:int(np.prod(z["shape"]))].reshape(tuple(z["shape"])).astype(bool)
            rm = pm_cache[cap]
            cells = {r[0]: np.array(json.loads(r[1]), float) for r in con.execute(
                "select cell, corners from cell_reading where capture_id=? and tray_id=?", (cap, tray))}
            names = [n for n in cells if n in tpolys]
            src = np.array([cells[n].mean(0) for n in names]); dst = np.array([tpolys[n].mean(0) for n in names])
            A = np.c_[src, np.ones(len(src))]
            M, *_ = np.linalg.lstsq(A, dst, rcond=None)           # 3x2 affine
            resid = np.hypot(*(A @ M - dst).T)
            ppm_h = hel[(date, tray, "A2", "tag")]
            for n in names:
                if n == "A1" or is_square(date, tray, n) or is_empty_pot(tray, n): continue
                rc = cells[n]; hc = np.c_[rc, np.ones(4)] @ M
                def count(mask, poly):
                    x0, y0 = np.floor(poly.min(0)).astype(int); x1, y1 = np.ceil(poly.max(0)).astype(int) + 1
                    x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, mask.shape[1]), min(y1, mask.shape[0])
                    f = np.zeros((y1 - y0, x1 - x0), np.uint8)
                    cv2.fillPoly(f, [np.round(poly - [x0, y0]).astype(np.int32).reshape(-1, 1, 2)], 1)
                    return int((mask[y0:y1, x0:x1] & (f > 0)).sum()), int(f.sum())
                rpx, rarea = count(rm, rc); hpx, harea = count(pm, hc)
                ro, rt = rig[(cap, tray, n, "own")], rig[(cap, tray, n, "tag")]
                ho, ht = hel[(date, tray, n, "own")], hel[(date, tray, n, "tag")]
                out.append(dict(date=date, tray_tag=tray, cell=n, rig_role=role, rig_capture=cap,
                                outline_px_rig=rarea, outline_px_helios=harea, affine_resid_px_max=round(float(resid.max()), 1),
                                rig_clipped_px=rpx, helios_clipped_px=hpx,
                                rig_clipped_mm2_own=rpx * float(ro["mm2_per_px"]), helios_clipped_mm2_own=hpx * float(ho["mm2_per_px"]),
                                rig_clipped_mm2_tag=rpx * float(rt["mm2_per_px"]), helios_clipped_mm2_tag=hpx * float(ht["mm2_per_px"]),
                                rig_cellrule_mm2_own=float(ro["area_mm2"]), helios_own_cells_mm2_own=float(ho["area_mm2"])))
    return out


def main():
    rig, hel = load_long()
    rows, a1, squares, empty = [], [], [], []
    cores = {(r["date"], int(r["tray"]), r["cell"]): r for r in read(CORES)}
    for b in BR:
        tray, date = b["tray_tag"], b["date"]
        cells = sorted({k[2] for k in hel if k[0] == date and k[1] == tray})
        for cell in cells:
            row = dict(date=date, tray_tag=tray, helios_tray=b["helios_tray"], cell=cell,
                       before_capture=b["before_id"], after_capture=b["after_id"], out_minutes=b["out_minutes"],
                       forest_in_sample=int(date == "2026-11-12"))
            for sc in ("own", "tag"):
                rb, ra = rig[(b["before_id"], tray, cell, sc)], rig[(b["after_id"], tray, cell, sc)]
                h = hel[(date, tray, cell, sc)]
                row[f"rig_before_px"] = int(rb["area_px"]); row["rig_after_px"] = int(ra["area_px"]); row["helios_px"] = int(h["area_px"])
                row[f"rig_before_mm2_{sc}"] = float(rb["area_mm2"]); row[f"helios_mm2_{sc}"] = float(h["area_mm2"])
                row[f"rig_after_mm2_{sc}"] = float(ra["area_mm2"])
                row[f"mm2_per_px_rig_before_{sc}"] = float(rb["mm2_per_px"]); row[f"mm2_per_px_helios_{sc}"] = float(h["mm2_per_px"])
                row[f"mm2_per_px_rig_after_{sc}"] = float(ra["mm2_per_px"])
            row["rig_before_flags"] = rig[(b["before_id"], tray, cell, "own")]["flags"]
            row["rig_after_flags"] = rig[(b["after_id"], tray, cell, "own")]["flags"]
            row["helios_flags"] = hel[(date, tray, cell, "own")]["flags"]
            c = cores.get((date, tray, cell))
            row["ruleA_rig_before_mm2"] = c["rig_before_mm2_A"] if c else ""
            row["ruleA_helios_mm2_tagscale"] = c["helios_mm2_A"] if c else ""
            row["ruleA_rig_after_mm2"] = c["rig_after_mm2_A"] if c else ""
            if is_square(date, tray, cell):
                row["known_mm2"] = SQUARES[(date, cell)]["known_mm2"]; row["size_class_mm"] = SQUARES[(date, cell)]["size_class_mm"]
                squares.append(row); continue
            if is_empty_pot(tray, cell):
                row["flag_empty_pot"] = "empty_pot_excluded"; empty.append(row); continue
            (a1 if cell == "A1" else rows).append(row)
    keys = list(rows[0])
    for name, data in (("plant_areas.csv", rows), ("a1_areas.csv", a1)):
        w = csv.DictWriter(open(f"{D}/plants/{name}", "w", newline=""), keys); w.writeheader(); w.writerows(data)
    w = csv.DictWriter(open(f"{D}/plants/empty_pot_areas.csv", "w", newline=""), list(empty[0])); w.writeheader(); w.writerows(empty)
    w = csv.DictWriter(open(f"{D}/plants/squares_areas.csv", "w", newline=""), list(squares[0])); w.writeheader(); w.writerows(squares)
    sc = common_cell(rig, hel)
    w = csv.DictWriter(open(f"{D}/plants/same_cell.csv", "w", newline=""), list(sc[0])); w.writeheader(); w.writerows(sc)
    print("plants", len(rows), "a1", len(a1), "squares", len(squares), "same-cell rows", len(sc))


if __name__ == "__main__":
    main()
