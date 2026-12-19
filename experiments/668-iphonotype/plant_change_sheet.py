"""#668 stage plants, jobs 1 and 2 (Aaron, 2026-12-18): plants/plant_change.csv, 66_plants_change_sheet_p*.png and the redesigned 66_plants_gap_summary.png.
r = (after / before) / (median after/before of the OTHER plants of the same tray and date) - 1, rig own scale, plants with before and after >= 1 mm2.
SD = standard deviation of r over all such plants. Sheet: every plant with |r| > 1 SD, largest |r| first, separator where |r| < 2 SD.
Panels: rig before | Helios | rig after, half turns only (see plant_areas_figs.fig_masks). Run with figenv python, PYTHONPATH unset."""
import csv, glob, json, os, sqlite3, sys
from collections import defaultdict
import numpy as np, cv2
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import palette as PAL
from helios_export import read_xsel
import plant_areas_figs as F
HOME = os.path.expanduser("~"); D = F.D; DATE = F.DATE; NOTE = F.NOTE
EXPORT = f"{HOME}/temp.nobackup/helios-658/export/ME_2026_000_Wout/RGB2"; R444 = f"{HOME}/temp.nobackup/444-reprocess-app"
BR = {(b["date"], str(b["tray_tag"])): b for b in json.load(open(f"{D}/bracket_single_after.json"))}
RC, HC = F.RC, F.HC


def compute_r():
    pa = list(csv.DictReader(open(f"{D}/plant_areas.csv")))
    ok = [p for p in pa if float(p["rig_before_mm2_own"]) >= 1 and float(p["rig_after_mm2_own"]) >= 1]
    ratio = {(p["date"], p["tray_tag"], p["cell"]): float(p["rig_after_mm2_own"]) / float(p["rig_before_mm2_own"]) for p in ok}
    byt = defaultdict(list)
    for k, v in ratio.items(): byt[k[:2]].append((k, v))
    rows = []
    for k, v in ratio.items():
        others = [x for kk, x in byt[k[:2]] if kk != k]
        rows.append(dict(date=k[0], tray_tag=k[1], cell=k[2], before_mm2=[p for p in ok if (p["date"], p["tray_tag"], p["cell"]) == k][0]["rig_before_mm2_own"],
                         after_mm2=[p for p in ok if (p["date"], p["tray_tag"], p["cell"]) == k][0]["rig_after_mm2_own"],
                         after_vs_before_pct=100 * (v - 1), tray_median_others_pct=100 * (np.median(others) - 1), r_pct=100 * (v / np.median(others) - 1)))
    sd = float(np.std([r["r_pct"] for r in rows], ddof=1))
    for r in rows:
        r["abs_r_over_sd"] = abs(r["r_pct"]) / sd; r["beyond_1sd"] = int(abs(r["r_pct"]) > sd); r["beyond_2sd"] = int(abs(r["r_pct"]) > 2 * sd)
    rows.sort(key=lambda r: -abs(r["r_pct"]))
    w = csv.DictWriter(open(f"{D}/plant_change.csv", "w", newline=""), list(rows[0])); w.writeheader(); w.writerows(rows)
    return rows, sd


class Panels:
    def __init__(self):
        self.con = sqlite3.connect(f"file:{R444}/rig.db?mode=ro", uri=True)
        self.rig = {}; self.hel = {}

    def rigimg(self, cap):
        if cap not in self.rig:
            p = self.con.execute("select path from capture where id=?", (cap,)).fetchone()[0]
            self.rig[cap] = (cv2.cvtColor(cv2.imread(f"{R444}/{p}.jpg"), cv2.COLOR_BGR2RGB), F.unpack(cap))
        return self.rig[cap]

    def helios(self, date, b):
        if date + str(b["helios_tray"]) not in self.hel:
            stem = glob.glob(f"{EXPORT}/Analysis/PlantMask/*_{date}_*_Tray_{b['helios_tray']}_RGB2_PlantMask.xsel")[0].split("/")[-1].split("_RGB2_")[0]
            _, _, _, tp = read_xsel(glob.glob(f"{EXPORT}/Analysis/TrayMask/{stem}_RGB2_*_TrayMask.xsel")[0])
            im = cv2.cvtColor(cv2.imread(f"{EXPORT}/Measurement/{stem}_RGB2_FishEyeCorrected.png"), cv2.COLOR_BGR2RGB)
            hm = cv2.imread(f"{EXPORT}/Analysis/PlantMask/{stem}_RGB2_PlantMask.png", cv2.IMREAD_UNCHANGED)
            self.hel[date + str(b["helios_tray"])] = (tp, im, (hm[:, :, 0] if hm.ndim == 3 else hm) > 0)
        return self.hel[date + str(b["helios_tray"])]

    def cells(self, cap, tray):
        return {x[0]: np.array(json.loads(x[1]), float) for x in self.con.execute("select cell, corners from cell_reading where capture_id=? and tray_id=?", (cap, tray))}

    def three(self, date, tray, cell, S=300):
        b = BR[(date, tray)]; t = int(tray); out = {}
        tp, himg, hm = self.helios(date, b)
        cb = self.cells(b["before_id"], t)
        cc = cb[cell]; ctr = cc.mean(0); half = np.linalg.norm(cc[0] - cc[1]) * 0.65
        for role, cap in (("before", b["before_id"]), ("helios", b["before_id"]), ("after", b["after_id"])):
            cells = self.cells(cap, t); c2 = cells[cell]; ctr2 = c2.mean(0); half2 = np.linalg.norm(c2[0] - c2[1]) * 0.65
            if role == "helios":
                n = [k for k in cells if k in tp]
                A = np.c_[np.array([cells[k].mean(0) for k in n]), np.ones(len(n))]
                Mh, *_ = np.linalg.lstsq(A, np.array([tp[k].mean(0) for k in n]), rcond=None)
                T = np.array([[2 * half2 / S, 0, ctr2[0] - half2], [0, 2 * half2 / S, ctr2[1] - half2], [0, 0, 1]])
                Mr = np.array([[Mh[0, 0], Mh[1, 0], Mh[2, 0]], [Mh[0, 1], Mh[1, 1], Mh[2, 1]], [0, 0, 1]]) @ T
                img = cv2.warpAffine(himg, Mr[:2], (S, S), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
                msk = cv2.warpAffine(hm.astype(np.uint8), Mr[:2], (S, S), flags=cv2.INTER_NEAREST | cv2.WARP_INVERSE_MAP) > 0
            else:
                im, mk = self.rigimg(cap)
                x0, y0 = int(round(ctr2[0] - half2)), int(round(ctr2[1] - half2)); w = int(round(2 * half2))
                img = cv2.resize(im[y0:y0 + w, x0:x0 + w], (S, S), interpolation=cv2.INTER_AREA)
                msk = cv2.resize(mk[y0:y0 + w, x0:x0 + w].astype(np.uint8), (S, S), interpolation=cv2.INTER_NEAREST) > 0
            sqm = np.zeros((S, S), np.uint8)
            cv2.fillPoly(sqm, [np.round((c2 - ctr2) * S / (2 * half2) + S / 2).astype(np.int32).reshape(-1, 1, 2)], 1)
            if role == "after":
                Bm = np.array([cb[k].mean(0) for k in cells if k in cb]); Am = np.array([cells[k].mean(0) for k in cells if k in cb])
                if float(np.sum((Bm - Bm.mean(0)) * (Am - Am.mean(0)))) < 0:
                    img, msk, sqm = img[::-1, ::-1], msk[::-1, ::-1], sqm[::-1, ::-1]
            if role == "helios":
                theta = np.degrees(np.arctan2(Mh[0, 1], Mh[0, 0])); k = -1 if theta > 0 else 1
                a1 = cells["A1"].mean(0) - np.mean([x.mean(0) for x in cells.values()], axis=0)
                ang = np.radians(theta); v1 = a1[0] * np.sin(ang) + a1[1] * np.cos(ang)
                if v1 < 0: k += 2
                img, msk, sqm = np.rot90(img, k), np.rot90(msk, k), np.rot90(sqm, k)
            out[role] = (np.ascontiguousarray(img), np.ascontiguousarray(msk), np.ascontiguousarray(sqm))
        return out


def draw(ax, img, msk, sqm, title):
    ax.imshow(img); ax.axis("off"); ax.set_title(title, fontsize=9)
    for cnt in cv2.findContours(msk.astype(np.uint8).copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]:
        ax.plot(cnt[:, 0, 0], cnt[:, 0, 1], color="#ff00ff", lw=1.1)
    for cnt in cv2.findContours(sqm.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]:
        ax.plot(cnt[:, 0, 0], cnt[:, 0, 1], color="white", lw=0.7, ls=":")


def sheet(rows, sd, per=8):
    P = Panels(); sel = [r for r in rows if r["beyond_1sd"]]
    pa = {(p["date"], p["tray_tag"], p["cell"]): p for p in csv.DictReader(open(f"{D}/plant_areas.csv"))}
    pages = [sel[i:i + per] for i in range(0, len(sel), per)]
    names = []
    for pi, pg in enumerate(pages, 1):
        fig, axs = plt.subplots(len(pg), 4, figsize=(15, 3.3 * len(pg)), gridspec_kw=dict(width_ratios=[1, 1, 1, 1.25], hspace=0.35))
        axs = np.atleast_2d(axs)
        prev2 = True if pi > 1 else None
        for i, r in enumerate(pg):
            p = pa[(r["date"], r["tray_tag"], r["cell"])]
            th = P.three(r["date"], r["tray_tag"], r["cell"])
            draw(axs[i, 0], *th["before"], f"Rig before the scan: {float(p['rig_before_mm2_own']):.0f} mm²")
            draw(axs[i, 1], *th["helios"], f"Helios (own orientation): {float(p['helios_mm2_own']):.0f} mm²")
            draw(axs[i, 2], *th["after"], f"Rig after the scan: {float(p['rig_after_mm2_own']):.0f} mm²")
            axs[i, 3].axis("off")
            axs[i, 3].text(0, 0.62, f"after vs before: {r['after_vs_before_pct']:+.0f} %\\ntray-relative r: {r['r_pct']:+.0f} %".replace("\\n", "\n"), fontsize=17, weight="bold", va="center")
            axs[i, 3].text(0, 0.18, f"tray {r['tray_tag']}, cell {r['cell']}, {DATE[r['date']]}\n|r| = {r['abs_r_over_sd']:.1f} SD" + ("   (beyond 2 SD)" if r["beyond_2sd"] else ""), fontsize=13, va="center")
            if prev2 is not None and prev2 and not r["beyond_2sd"]:
                axs[i, 0].annotate("", xy=(0, 1.22), xytext=(3.95, 1.22), xycoords="axes fraction", arrowprops=dict(arrowstyle="-", color="k", lw=2))
                axs[i, 0].text(0, 1.3, f"above this line: |r| beyond 2 SD ({2 * sd:.1f} %); below it: between 1 SD ({sd:.1f} %) and 2 SD", transform=axs[i, 0].transAxes, fontsize=11, weight="bold")
            prev2 = bool(r["beyond_2sd"])
        fig.suptitle(f"Plants whose change between the rig photos is unlike their tray's: |r| > 1 SD (SD of r = {sd:.1f} %, {len(sel)} of {len(rows)} plants), largest first. Page {pi} of {len(pages)}.\n"
                     "r = (after ÷ before) ÷ (median after ÷ before of the other plants in the tray and date) − 1, rig own scale. Plant outline magenta; dotted white square: the rig's cell outline.\n"
                     "Half turns only, never mirrored: rig after turned a half turn where the tray was put back turned. Helios is in its own orientation; the scanner views the tray a quarter turn from the rig, so the tag cannot be in the same corner in all panels.\n" + NOTE,
                     y=0.995, fontsize=10)
        n = f"66_plants_change_sheet_p{pi}.png"; F.save(fig, n); names.append(n)
    return names, len(sel)


def summary_fig():
    pa = list(csv.DictReader(open(f"{D}/plant_areas.csv")))
    cmps = [("rig before vs Helios", "rig_before", "helios"), ("rig after vs Helios", "rig_after", "helios"), ("rig after vs rig before", "rig_after", "rig_before")]
    def g(Q, a, b, sc):
        return np.array([100 * (float(p[f"{a}_mm2_{sc}"]) / float(p[f"{b}_mm2_{sc}"]) - 1) for p in Q if float(p[f"{a}_mm2_{sc}"]) > 0 and float(p[f"{b}_mm2_{sc}"]) > 0])
    allm = {c[0]: np.median(g(pa, c[1], c[2], "own")) for c in cmps}
    fig, axs = plt.subplots(1, 2, figsize=(16, 7.5), sharex=True, sharey=True)
    rng = np.random.default_rng(668)
    for k, d in enumerate(DATE):
        ax = axs[k]; Q = [p for p in pa if p["date"] == d]
        for ri, (name, a, b) in enumerate(cmps):
            y0 = 1.5 * (len(cmps) - 1 - ri)
            x = g(Q, a, b, "own"); inn = x[(x >= -40) & (x <= 40)]
            ax.plot(inn, y0 + rng.uniform(-0.28, 0.28, len(inn)), "o", ms=4, color=RC if "Helios" in name or True else RC, alpha=0.45, mec="none")
            m = float(np.median(x)); ax.plot([m, m], [y0 - 0.36, y0 + 0.36], color="k", lw=5, solid_capstyle="butt")
            ax.text(m, y0 + 0.4, f"median {m:+.1f} %", ha="center", va="bottom", fontsize=12, weight="bold")
            lo, hi = int((x < -40).sum()), int((x > 40).sum())
            ax.text(-39.5, y0 - 0.33, f"◄ {lo} below" if lo else "", fontsize=9, va="center"); ax.text(39.5, y0 - 0.33, f"{hi} above ►" if hi else "", fontsize=9, va="center", ha="right")
            xt = g(Q, a, b, "tag")
            ax.text(-39.5, y0 - 0.45, f"tray-tag scale median: {np.median(xt):+.1f} %   ({len(x)} plants)", fontsize=9, color="#444444", va="top")
        ax.axvline(0, color="k", lw=0.8); ax.set_xlim(-40, 40); ax.set_ylim(-0.9, 1.5 * (len(cmps) - 1) + 0.75)
        ax.set_yticks([1.5 * i for i in range(len(cmps))]); ax.set_yticklabels([c[0] for c in cmps][::-1], fontsize=12)
        ax.set_title(f"{DATE[d]} ({'model trained on these plants' if d == '2026-11-12' else 'model not trained on these plants'})", fontsize=13)
        ax.set_xlabel("Area difference, first ÷ second − 1 (%): each dot is one plant"); ax.grid(axis="x", alpha=0.3)
    fig.suptitle(f"The rig reads plants {abs(allm['rig before vs Helios']):.0f} % smaller than Helios before the trip and {abs(allm['rig after vs Helios']):.0f} % smaller after (medians of all plants, both dates).\n"
                 "Each dot is one plant (rig pixel forest and Helios, each on its own scale); black bar: median. Plants beyond ±40 % are counted at the edge.   " + NOTE, y=1.01, fontsize=12)
    F.save(fig, "66_plants_gap_summary.png")


if __name__ == "__main__":
    rows, sd = compute_r()
    n1 = sum(r["beyond_1sd"] for r in rows); n2 = sum(r["beyond_2sd"] for r in rows)
    print("plants", len(rows), "SD", round(sd, 2), "beyond1", n1, "beyond2", n2)
    summary_fig()
    if "nosheet" not in sys.argv: print(sheet(rows, sd))
