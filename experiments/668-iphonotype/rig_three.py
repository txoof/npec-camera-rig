"""#668 three-way step 4: the frozen pixel forest (p2v1, threshold 0.4) on the production photos, smallest kept piece 4 mm2
(headline, the app setting since 2026-12-16) and 0.5 mm2 (beside it), the app's cell rule, own scale and tray-tag scale (39.95 mm).
Captures: 16 Dec 5739 to 5745 and 5760, and every still of 15 and 17 Dec from 09:35:50 to 10:55:50 UTC (noise, change over the clock times).
Writes three-way/rig_areas.csv (long: capture, tray, cell, min_piece_mm2, scale_source, area_px, mm2_per_px, area_mm2, flags),
three-way/masks/<capture>_<min>.npz for the 16 Dec captures (packed). Resumes. Pattern of iphonotype_0935.py.
    PYTHONPATH=<wt>/src python rig_three.py   (python with joblib, sklearn, cv2, scipy)"""
import csv, os, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import rig_forest as RF
import geometry as G
import npec_rig.segmentation as seg
from pathlib import Path
H = os.path.expanduser("~/temp.nobackup/npec-668-data"); P = f"{H}/prod"; OUT = f"{H}/three-way"
G.DBS["R444"] = Path(P) / "rig.db"; G.BASES["R444"] = Path(P); G._conns.pop("R444", None)
RF.R444 = P; RF.OUT = OUT; os.makedirs(f"{OUT}/masks", exist_ok=True)
TRAYS = {1, 2, 3, 4, 5, 6, 7, 10, 19, 21, 27}
MINS = (4.0, 0.5)
FIELDS = ["capture", "taken_at", "tray_tag", "cell", "min_piece_mm2", "scale_source", "area_px", "mm2_per_px", "area_mm2", "flags"]


def captures():
    c = G.conn("R444")
    ids = [5739, 5740, 5741, 5742, 5743, 5744, 5745, 5760]
    for d in ("2026-12-15", "2026-12-17"):
        ids += [r[0] for r in c.execute("select id from capture where taken_at between ? and ? order by id", (f"{d}T09:35", f"{d}T10:56"))]
    return ids


def main():
    path = f"{OUT}/rig_areas.csv"
    done = set()
    if os.path.exists(path): done = {r["capture"] for r in csv.DictReader(open(path))}
    w = csv.DictWriter(open(path, "a", newline=""), FIELDS)
    if not done: w.writeheader()
    P2 = RF.model()
    for cap in captures():
        if str(cap) in done: continue
        t0 = time.time()
        row = G.capture_row("R444", cap)
        rgb = G.decode(G.photo_path("R444", cap))
        trays = [t for t in G.load_trays("R444", cap, rgb) if t.tray_id in TRAYS]
        sf = RF.scale_field(cap)
        tps = P2.probs(rgb, trays)
        for mn in MINS:
            mask = P2.finish(rgb.shape[:2], tps, P2.thr, mn)
            if cap <= 5760 and cap >= 5739:
                np.savez_compressed(f"{OUT}/masks/{cap}_{mn}.npz", packed=np.packbits(mask), shape=np.array(mask.shape))
            for t in trays:
                cells = list(t.cells)
                ms = seg.measure_cells(mask, cells, sf, outline_px=t.outline)
                side = RF.tag_side(t.tag_corners); tag_mm2 = (RF.TAG_MM / side) ** 2 if side else None
                for c, m in zip(cells, ms):
                    fl = []
                    if c.holds != "plant": fl.append(f"holds_{c.holds}")
                    if c.name == "A1": fl.append("tag_cell_excluded")
                    if m.over_other_cells: fl.append("over_other_cells")
                    own = (m.area_mm2 / m.plant_px) if m.plant_px else sf.mm_per_px(*c.centre) ** 2
                    for sc, k in (("own", own), ("tag", tag_mm2)):
                        if k is None: continue
                        w.writerow(dict(capture=cap, taken_at=row["taken_at"], tray_tag=t.tray_id, cell=c.name, min_piece_mm2=mn,
                                        scale_source=sc, area_px=m.plant_px, mm2_per_px=k, area_mm2=m.plant_px * k, flags=";".join(fl)))
        print(cap, row["taken_at"], len(trays), round(time.time() - t0, 1), flush=True)


if __name__ == "__main__":
    main()
