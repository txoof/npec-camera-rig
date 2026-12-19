"""#668 stage plants: 16:9 slides (1920x1080) of the plants whose change differs from their tray's, and the moved-plant examples.
Orientation: each crop is turned by quarter turns (never mirrored) so the tray's cell A1 lies at the top-left of the tray in all three panels:
the vector from the tray's cell centroid to cell A1 (in that photo's own frame) is turned until both components are negative. Helios is built
in the rig-before frame (affine fit on the cell centres, a pure rotation), so it takes the rig-before turn. Run with figenv python, PYTHONPATH unset."""
import csv, os, sys, json
import numpy as np, cv2
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import plant_change_sheet as M
F = M.F; D = M.D; DATE = M.DATE
W, H = 19.2, 10.8


def quarter_k(a):
    """number of counter-clockwise quarter turns (display) that bring vector a (x right, y down) to x<0, y<0."""
    v = np.array(a, float)
    for k in range(4):
        if v[0] < 0 and v[1] < 0: return k
        v = np.array([v[1], -v[0]])
    return 0


class Slides(M.Panels):
    def three(self, date, tray, cell, S=300):
        b = M.BR[(date, tray)]; t = int(tray); out = {}
        tp, himg, hm = self.helios(date, b)
        cb = self.cells(b["before_id"], t)
        kb = None
        for role, cap in (("before", b["before_id"]), ("helios", b["before_id"]), ("after", b["after_id"])):
            cells = self.cells(cap, t); c2 = cells[cell]; ctr2 = c2.mean(0); half2 = np.linalg.norm(c2[0] - c2[1]) * 0.65
            a1 = cells["A1"].mean(0) - np.mean([x.mean(0) for x in cells.values()], axis=0)
            if role == "helios":
                n = [k for k in cells if k in tp]
                A = np.c_[np.array([cells[k].mean(0) for k in n]), np.ones(len(n))]
                Mh, *_ = np.linalg.lstsq(A, np.array([tp[k].mean(0) for k in n]), rcond=None)
                T = np.array([[2 * half2 / S, 0, ctr2[0] - half2], [0, 2 * half2 / S, ctr2[1] - half2], [0, 0, 1]])
                Mr = np.array([[Mh[0, 0], Mh[1, 0], Mh[2, 0]], [Mh[0, 1], Mh[1, 1], Mh[2, 1]], [0, 0, 1]]) @ T
                img = cv2.warpAffine(himg, Mr[:2], (S, S), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
                msk = cv2.warpAffine(hm.astype(np.uint8), Mr[:2], (S, S), flags=cv2.INTER_NEAREST | cv2.WARP_INVERSE_MAP) > 0
                k = kb
            else:
                im, mk = self.rigimg(cap)
                x0, y0 = int(round(ctr2[0] - half2)), int(round(ctr2[1] - half2)); w = int(round(2 * half2))
                img = cv2.resize(im[y0:y0 + w, x0:x0 + w], (S, S), interpolation=cv2.INTER_AREA)
                msk = cv2.resize(mk[y0:y0 + w, x0:x0 + w].astype(np.uint8), (S, S), interpolation=cv2.INTER_NEAREST) > 0
                k = quarter_k(a1)
                if role == "before": kb = k
            sqm = np.zeros((S, S), np.uint8)
            cv2.fillPoly(sqm, [np.round((c2 - ctr2) * S / (2 * half2) + S / 2).astype(np.int32).reshape(-1, 1, 2)], 1)
            out[role] = tuple(np.ascontiguousarray(np.rot90(x, k)) for x in (img, msk, sqm))
        return out


LAB = {"before": "rig, before trip", "helios": "Helios", "after": "rig, after trip"}


def blocks(P, rows, fname, title, texts):
    """rows: list of up to 6 plant rows; 3 grid rows x 2 plants."""
    fig = plt.figure(figsize=(W, H), dpi=100)
    fig.text(0.5, 0.965, title, ha="center", va="center", fontsize=24, weight="bold")
    fig.text(0.5, 0.012, "12 Nov rig areas: model trained on these plants", ha="center", va="bottom", fontsize=13)
    colw, rowh, top = 0.5, 0.288, 0.915
    for i, (r, txt) in enumerate(zip(rows, texts)):
        gc, gr = i % 2, i // 2
        x0 = gc * colw + 0.012; y0 = top - (gr + 1) * rowh
        th = P.three(r["date"], r["tray_tag"], r["cell"])
        pw = (colw - 0.03) / 3
        for j, role in enumerate(("before", "helios", "after")):
            ax = fig.add_axes([x0 + j * pw, y0 + 0.07, pw * 0.96, rowh - 0.10])
            M.draw(ax, *th[role], "")
            ax.set_title(LAB[role], fontsize=14, pad=3)
        fig.text(x0, y0 + 0.058, txt[0], fontsize=17, weight="bold", va="top")
        fig.text(x0, y0 + 0.028, txt[1], fontsize=15, va="top")
    F.save(fig, fname) if False else None
    for d in (F.FIG, F.SCR): fig.savefig(f"{d}/{fname}", dpi=100)
    plt.close(fig); print("wrote", fname)


def main():
    rows, sd = M.compute_r()
    sel = [r for r in rows if r["beyond_1sd"]]
    P = Slides()
    sup = f"{D}/superseded"; os.makedirs(sup, exist_ok=True)
    import glob, shutil
    for f in glob.glob(f"{F.FIG}/66_plants_change_sheet_p*.png"): shutil.move(f, f"{sup}/{os.path.basename(f)}")
    for f in glob.glob(f"{F.SCR}/66_plants_change_sheet_p*.png"): os.remove(f)
    names = []
    for si, i in enumerate(range(0, len(sel), 6), 1):
        pg = sel[i:i + 6]
        texts = []
        for r in pg:
            v = abs(r["r_pct"]); w = "larger" if r["r_pct"] > 0 else "smaller"
            texts.append((f"Tray {r['tray_tag']}, cell {r['cell']}, {DATE[r['date']]}", f"after the trip: {v:.0f} % {w} than the rest of its tray"))
        blocks(P, pg, f"66_plants_change_s{si}.png", "Plant area after the trip to Helios, compared with the rest of its tray (largest changes first)", texts)
    print("slides", si, "plants", len(sel), "SD", round(sd, 2))
    moved(P, rows)


def moved(P, rows):
    cand = []
    for r in rows:
        if float(r["before_mm2"]) < 50 or float(r["after_mm2"]) < 50: continue
        th = P.three(r["date"], r["tray_tag"], r["cell"])
        mb, ma = th["before"][1], th["after"][1]
        inter = (mb & ma).sum(); union = (mb | ma).sum()
        iou = inter / union if union else 1
        cb = np.array(np.nonzero(mb)).mean(1); ca = np.array(np.nonzero(ma)).mean(1)
        mm_px = 1.3 * 59.5 / 300
        shift = float(np.hypot(*(cb - ca))) * mm_px
        cand.append(dict(r, iou=float(iou), shift_mm=shift, area_ratio=float(ma.sum() / mb.sum())))
    # outline overlap lowest first, but the area change must be modest (so the lost overlap is a move, not growth): |after/before - 1| < 15 %
    pool = sorted([c for c in cand if abs(c["area_ratio"] - 1) < 0.15], key=lambda c: c["iou"])
    pick, used = [], {"2026-11-06": 0, "2026-11-12": 0}
    trays = set()
    for c in pool:
        if used[c["date"]] >= 3 or (c["date"], c["tray_tag"]) in trays: continue
        pick.append(c); used[c["date"]] += 1; trays.add((c["date"], c["tray_tag"]))
        if len(pick) == 6: break
    pick.sort(key=lambda c: c["iou"])
    with open(f"{D}/moved_examples.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, list(pick[0])); w.writeheader(); w.writerows(pick)
    texts = [(f"Tray {c['tray_tag']}, cell {c['cell']}, {DATE[c['date']]}", f"area after vs before {c['after_vs_before_pct']:+.0f} %; plant outlines overlap {100 * c['iou']:.0f} %, centre moved {c['shift_mm']:.1f} mm") for c in pick]
    blocks(P, pick, "66_plants_moved_examples.png", "Plants change position between photos 30 to 55 minutes apart: six examples", texts)
    for c in pick: print(c["date"], c["tray_tag"], c["cell"], round(c["after_vs_before_pct"], 1), round(c["iou"], 2), round(c["shift_mm"], 1))


if __name__ == "__main__":
    if "moved" in sys.argv:
        moved(Slides(), M.compute_r()[0])
    else:
        main()
