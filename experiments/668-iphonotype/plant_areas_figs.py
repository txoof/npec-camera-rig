"""#668 stage plants: figures 66_plants_*.png from plants/*.csv. Palette: palette.py only. Run with the project venv (matplotlib, cv2)."""
import csv, glob, json, os, sys, sqlite3
from collections import defaultdict
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import palette as PAL
HOME = os.path.expanduser("~"); D = f"{HOME}/temp.nobackup/npec-668-data/plants"
WT = os.path.abspath(os.path.join(HERE, "..", ".."))
FIG = os.path.join(WT, "docs", "figures", "66"); SCR = f"{HOME}/temp.nobackup/scratch/668-iphonotype"
os.makedirs(FIG, exist_ok=True); os.makedirs(SCR, exist_ok=True)
NOTE = "12 Nov rig numbers: model trained on these plants; 6 Nov: not."
DATE = {"2026-11-06": "6 Nov", "2026-11-12": "12 Nov"}
HEIGHT_PCT = {10: 1.45, 20: 2.9, 30: 4.35}
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False})
RC, HC = PAL.COLOR["pixel_forest"], PAL.COLOR["exg_helios"]


def rd(n): return list(csv.DictReader(open(f"{D}/{n}")))


def save(fig, name):
    for d in (FIG, SCR): fig.savefig(f"{d}/{name}", dpi=130, bbox_inches="tight")
    plt.close(fig); print("wrote", name)


def load():
    pa = rd("plant_areas.csv"); fl = {(r["date"], r["tray_tag"], r["cell"]): r for r in rd("flags_disturbance.csv")}
    out = []
    for r in pa:
        o = {k: (float(v) if k.startswith(("rig_", "helios_mm2", "helios_px")) and "flags" not in k and "capture" not in k else v) for k, v in r.items()}
        f = fl[(r["date"], r["tray_tag"], r["cell"])]
        o["disturbed"] = f["disturbed"] == "1"; o["helios_out_adj"] = f["helios_out_adj"] == "1"; o["helios_out_raw"] = f["helios_out_raw"] == "1"
        o["flagged"] = o["disturbed"] or o["helios_out_adj"]
        o["noise_band"] = float(f["noise_band"]) if f["noise_band"] else None
        out.append(o)
    return out


def gaps(P, a, b, sc, drop_flag=False):
    """a/b - 1 for rig/Helios/rig-after pairs; plants with either area 0 left out."""
    g = []
    for o in P:
        if drop_flag and o["flagged"]: continue
        x, y = o[f"{a}_mm2_{sc}"], o[f"{b}_mm2_{sc}"]
        if x > 0 and y > 0: g.append(x / y - 1)
    return np.array(g)


def fig_slope(P):
    fig, axs = plt.subplots(2, 7, figsize=(21, 9.5), sharey=True)
    fig.subplots_adjust(hspace=0.45)
    for i, d in enumerate(DATE):
        for j in range(1, 8):
            ax = axs[i, j - 1]
            for o in [o for o in P if o["date"] == d and o["tray_tag"] == str(j)]:
                for sc, ls in (("own", "-"), ("tag", ":")):
                    y = [o[f"rig_before_mm2_{sc}"], o[f"helios_mm2_{sc}"], o[f"rig_after_mm2_{sc}"]]
                    ax.plot([0, 1, 2], y, color="#777777", lw=0.5 if sc == "own" else 0.4, alpha=0.55, ls=ls)
                    fc = lambda c: c if sc == "own" else "none"
                    ax.plot([0], y[0], marker="o", color=RC, mfc=fc(RC), ms=4.5, ls="none", mew=1.1)
                    ax.plot([1], y[1], marker="D", color=HC, mfc=fc(HC), ms=4.5, ls="none", mew=1.1)
                    ax.plot([2], y[2], marker="s", color=RC, mfc=fc(RC), ms=4.5, ls="none", mew=1.1)
            ax.set_xticks([0, 1, 2]); ax.set_xticklabels(["rig\nbefore", "Helios", "rig\nafter"]); ax.set_xlim(-0.3, 2.3)
            ax.set_title(f"tray {j}, {DATE[d]}" + (" (in-sample)" if d == "2026-11-12" else " (out of sample)"), fontsize=10)
            if j == 1: ax.set_ylabel("Plant area (mm²)")
    h = [plt.Line2D([], [], marker="o", color=RC, ls="none", label="Rig before Helios (pixel forest)"),
         plt.Line2D([], [], marker="D", color=HC, ls="none", label="Helios (excess green, own analysis)"),
         plt.Line2D([], [], marker="s", color=RC, ls="none", label="Rig after Helios (pixel forest)"),
         plt.Line2D([], [], marker="o", color="k", ls="none", mfc="k", label="filled: each instrument's own scale (grey solid line)"),
         plt.Line2D([], [], marker="o", color="k", ls="none", mfc="none", label="hollow: tray-tag scale (grey dotted line)")]
    fig.legend(handles=h, loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(0.5, -0.07))
    fig.suptitle("Plant area of each of 19 plants per tray: rig before the tray went to Helios, Helios, rig after.   " + NOTE, y=1.0)
    save(fig, "66_plants_before_helios_after.png")


def fig_gap_size(P):
    fig, axs = plt.subplots(2, 2, figsize=(14, 10.5), sharey=True)
    fig.subplots_adjust(hspace=0.35)
    for i, d in enumerate(DATE):
        for j, role in enumerate(("before", "after")):
            ax = axs[i, j]
            for sc in ("own", "tag"):
                xs = [(o[f"helios_mm2_{sc}"], 100 * (o[f"rig_{role}_mm2_{sc}"] / o[f"helios_mm2_{sc}"] - 1)) for o in P
                      if o["date"] == d and o[f"rig_{role}_mm2_{sc}"] > 0 and o[f"helios_mm2_{sc}"] > 0]
                x, y = zip(*xs)
                ax.plot(x, y, **PAL.marker_kw(role, "pixel_forest", sc, 6), alpha=0.8)
            ax.axhline(0, color="k", lw=0.8)
            for mm, p in HEIGHT_PCT.items():
                ax.axhline(p, color="#999999", ls="--", lw=0.9); ax.text({10: 0.99, 20: 0.66, 30: 0.33}[mm], p, f"{mm} mm: +{p}%", transform=ax.get_yaxis_transform(), ha="right", va="bottom", fontsize=8, color="#555555")
            ax.set_xscale("log"); ax.set_ylim(-45, 20)
            ax.set_title(f"{DATE[d]} ({'in-sample' if d == '2026-11-12' else 'out of sample'}): rig {role} Helios scan", fontsize=11)
            ax.set_xlabel("Plant area in Helios (mm², log scale)")
            if j == 0: ax.set_ylabel("Rig area ÷ Helios area − 1 (%)")
    h = [plt.Line2D([], [], marker="o", color=RC, ls="none", mfc=RC, label="filled: each instrument's own scale"),
         plt.Line2D([], [], marker="o", color=RC, ls="none", mfc="none", label="hollow: tray-tag scale of each"),
         plt.Line2D([], [], color="#999999", ls="--", label="sensitivity, not measured: rig area change for 10/20/30 mm mean leaf height (0.145% per mm)")]
    fig.legend(handles=h, loc="lower center", ncol=1, frameon=False, bbox_to_anchor=(0.5, -0.08))
    fig.suptitle("Gap between rig and Helios, per plant, against plant size. Left: rig photo before the scan. Right: rig photo after.\n" + NOTE, y=1.0)
    save(fig, "66_plants_gap_vs_size.png")


def summ(P):
    rows = []
    for d in list(DATE) + ["both"]:
        Q = [o for o in P if d == "both" or o["date"] == d]
        for cmp_, (a, b) in {"rig before vs Helios": ("rig_before", "helios"), "rig after vs Helios": ("rig_after", "helios"),
                              "rig after vs rig before": ("rig_after", "rig_before")}.items():
            for sc in ("own", "tag"):
                for drop in (False, True):
                    g = []
                    for o in Q:
                        if drop and o["flagged"]: continue
                        x, y = o[f"{a}_mm2_{sc}"], o[f"{b}_mm2_{sc}"]
                        if x > 0 and y > 0: g.append(x / y - 1)
                    g = 100 * np.array(g)
                    rows.append(dict(date=d, comparison=cmp_, scale=sc, flagged_left_out=int(drop), n=len(g), median_pct=float(np.median(g)),
                                     p5_pct=float(np.percentile(g, 5)), p95_pct=float(np.percentile(g, 95)),
                                     iqr_lo_pct=float(np.percentile(g, 25)), iqr_hi_pct=float(np.percentile(g, 75))))
    w = csv.DictWriter(open(f"{D}/gap_summary.csv", "w", newline=""), list(rows[0])); w.writeheader(); w.writerows(rows)
    return rows


def fig_summary(P):
    rows = summ(P)
    fig, axs = plt.subplots(1, 2, figsize=(15, 6.5), sharey=True, sharex=True)
    cmps = ["rig before vs Helios", "rig after vs Helios", "rig after vs rig before"]
    mk = {"rig before vs Helios": "o", "rig after vs Helios": "s", "rig after vs rig before": "s"}
    for k, d in enumerate(DATE):
        ax = axs[k]
        for ci, c in enumerate(cmps):
            for si, sc in enumerate(("own", "tag")):
                for di, drop in enumerate((0, 1)):
                    r = [x for x in rows if x["date"] == d and x["comparison"] == c and x["scale"] == sc and x["flagged_left_out"] == drop][0]
                    y = ci * 1.0 + (si - 0.5) * 0.28 + (di - 0.5) * 0.12 * 0.0 + (di - 0.5) * 0.0
                    y = len(cmps) - 1 - ci + (0.5 - si) * 0.5 + (0.5 - di) * 0.16
                    col = RC if c != "rig after vs Helios" or True else RC
                    ax.plot([r["p5_pct"], r["p95_pct"]], [y, y], color=col, lw=1.2 if not drop else 2.4, alpha=0.7 if not drop else 1)
                    ax.plot([r["median_pct"]], [y], marker=mk[c], markersize=8, markeredgecolor=col, markerfacecolor=col if sc == "own" else "none",
                            markeredgewidth=1.6, ls="none", alpha=1 if drop else 0.55)
        ax.axvline(0, color="k", lw=0.8)
        ax.set_yticks(range(len(cmps))); ax.set_yticklabels(cmps[::-1])
        ax.set_xlabel("Area gap, first ÷ second − 1 (%)")
        ax.set_title(f"{DATE[d]}: " + ("in-sample (model trained on these plants)" if d == "2026-11-12" else "out of sample"))
        ax.grid(axis="x", alpha=0.3)
    h = [plt.Line2D([], [], marker="o", color=RC, ls="none", mfc=RC, label="filled: each instrument's own scale"),
         plt.Line2D([], [], marker="o", color=RC, ls="none", mfc="none", label="hollow: tray-tag scale"),
         plt.Line2D([], [], color=RC, lw=1.2, alpha=0.7, label="thin line, light dot: all plants"),
         plt.Line2D([], [], color=RC, lw=2.4, label="thick line, dark dot: flagged plants left out")]
    fig.legend(handles=h, loc="lower center", ncol=4, frameon=False, bbox_to_anchor=(0.5, -0.06))
    fig.suptitle("Median gap (dot) and plant-to-plant spread (line: 5th to 95th percentile) per comparison. Within each comparison: own scale above, tray-tag scale below.\n" + NOTE, y=1.02)
    save(fig, "66_plants_summary_placeholder.png" if False else "66_plants_gap_summary.png")


def fig_disturb(P):
    fig, axs = plt.subplots(1, 2, figsize=(16, 7), sharey=True)
    flagged_named = []
    for k, d in enumerate(DATE):
        ax = axs[k]
        for o in [o for o in P if o["date"] == d and o["rig_before_mm2_own"] >= 1 and o["rig_after_mm2_own"] >= 1 and o["noise_band"] is not None]:
            x = o["rig_before_mm2_own"]; y = 100 * (o["rig_after_mm2_own"] / x - 1); b = 100 * o["noise_band"]
            ax.plot([x, x], [-b, b], color="#bbbbbb", lw=2, zorder=1)
            fl = o["disturbed"]
            ax.plot([x], [y], marker="s", markersize=7 if fl else 5, markeredgecolor=RC, markerfacecolor=RC if fl else "none", ls="none", zorder=3)
            if fl: flagged_named.append((d, o, x, y))
        ax.axhline(0, color="k", lw=0.8); ax.set_xscale("log")
        ax.set_xlabel("Plant area in the rig photo before the scan (mm², log scale)")
        ax.set_title(f"{DATE[d]}: " + ("in-sample" if d == "2026-11-12" else "out of sample"))
        ax.grid(alpha=0.25)
    axs[0].set_ylabel("Rig area after ÷ before − 1 (%)")
    for d, o, x, y in sorted(flagged_named, key=lambda t: -abs(t[3]))[:14]:
        axs[list(DATE).index(d)].annotate(f"tray {o['tray_tag']}, {o['cell']}", (x, y), textcoords="offset points", xytext=(6, 4), fontsize=8)
    n = len(flagged_named)
    h = [plt.Line2D([], [], marker="s", color=RC, ls="none", mfc=RC, label=f"disturbed: change beyond the plant's own noise band ({n} plants; 14 largest changes named)"),
         plt.Line2D([], [], marker="s", color=RC, ls="none", mfc="none", label="change within the noise band"),
         plt.Line2D([], [], color="#bbbbbb", lw=2, label="plant's own noise band: 95th percentile of photo-to-photo change in the 30 min before the scan, drawn ±")]
    fig.legend(handles=h, loc="lower center", ncol=1, frameon=False, bbox_to_anchor=(0.5, -0.1))
    fig.suptitle("Change in each plant's area between the rig photos before and after the Helios scan, against its own noise (rig, pixel forest, own scale).\n" + NOTE, y=1.02)
    save(fig, "66_plants_disturbance.png")


def fig_small(P):
    bins = rd("small_bins.csv")
    keys = sorted({(float(r["bin_lo"]), r["bin_hi"]) for r in bins})
    lab = [f"{lo:g}–{float(hi):g}" if hi else f"≥{lo:g}" for lo, hi in keys]
    fig, axs = plt.subplots(1, 2, figsize=(15, 6), sharey=True)
    for k, role in enumerate(("before", "after")):
        ax = axs[k]
        for who, col in (("rig", HC), ("helios", RC)):
            xs, ys, ns = [], [], []
            for i, (lo, hi) in enumerate(keys):
                r = [r for r in bins if r["rig_photo"] == role and r["size_by"] == who and float(r["bin_lo"]) == lo and r["bin_hi"] == hi][0]
                if r["n_plants"] == "0": continue
                xs.append(i + (0.12 if who == "helios" else -0.12)); ys.append(100 * float(r["share"])); ns.append(r["n_plants"])
            ax.plot(xs, ys, marker="D" if who == "rig" else "o", color=col, ls="-", lw=1.2, ms=8)
            for x, y, n in zip(xs, ys, ns): ax.annotate(f"n={n}", (x, y), textcoords="offset points", xytext=(0, 9 if who == "rig" else -15), ha="center", fontsize=8)
        ax.set_xticks(range(len(keys))); ax.set_xticklabels(lab)
        ax.set_xlabel("Plant area in the tool that finds it (mm²)"); ax.set_ylim(-5, 110); ax.grid(alpha=0.3)
        ax.set_title(f"Rig photo {role} the scan")
    axs[0].set_ylabel("Share of those plants the other tool also finds (%)")
    h = [plt.Line2D([], [], marker="D", color=HC, label="Helios finds it, among plants the rig measures at this size (rig area on the axis)"),
         plt.Line2D([], [], marker="o", color=RC, label="Rig finds it, among plants Helios measures at this size (Helios area on the axis)")]
    fig.legend(handles=h, loc="lower center", ncol=1, frameon=False, bbox_to_anchor=(0.5, -0.1))
    fig.suptitle("Are small plants found? 'Found' = at least 1 mm² (Helios's smallest object is 2000 px, about 21 mm²). Own scales.\n" + NOTE, y=1.02)
    save(fig, "66_plants_small.png")


def unpack(cap):
    z = np.load(f"{D}/masks/{cap}.npz"); return np.unpackbits(z["packed"])[:int(np.prod(z["shape"]))].reshape(tuple(z["shape"])).astype(bool)


def fig_masks(P):
    import cv2
    sys.path.insert(0, HERE)
    from helios_export import read_xsel
    EXPORT = f"{HOME}/temp.nobackup/helios-658/export/ME_2026_000_Wout/RGB2"
    R444 = f"{HOME}/temp.nobackup/444-reprocess-app"
    con = sqlite3.connect(f"file:{R444}/rig.db?mode=ro", uri=True)
    BR = {(b["date"], str(b["tray_tag"])): b for b in json.load(open(f"{D}/bracket_single_after.json"))}
    ok = [o for o in P if o["rig_before_mm2_own"] > 0 and o["helios_mm2_own"] > 0]
    gap = lambda o: o["rig_before_mm2_own"] / o["helios_mm2_own"] - 1
    s = sorted(ok, key=gap)
    pick = [("largest gap (rig smaller)", s[0]), ("2nd largest gap (rig smaller)", s[1]), ("smallest gap", min(ok, key=lambda o: abs(gap(o)))),
            ("2nd smallest gap", sorted(ok, key=lambda o: abs(gap(o)))[1]), ("largest gap (rig larger)", s[-1]),
            ("a small plant (smallest in Helios)", min(P, key=lambda o: o["helios_mm2_own"]))]
    seen, fin = set(), []
    for t, o in pick:
        k = (o["date"], o["tray_tag"], o["cell"])
        if k in seen: continue
        seen.add(k); fin.append((t, o))
    fig, axs = plt.subplots(len(fin), 3, figsize=(12, 4.1 * len(fin)))
    cache = {}
    M_ = {}
    for r, (title, o) in enumerate(fin):
        b = BR[(o["date"], o["tray_tag"])]; tray = int(o["tray_tag"])
        stem = glob.glob(f"{EXPORT}/Analysis/PlantMask/*_{o['date']}_*_Tray_{b['helios_tray']}_RGB2_PlantMask.xsel")[0].split("/")[-1].split("_RGB2_")[0]
        _, _, _, tp = read_xsel(glob.glob(f"{EXPORT}/Analysis/TrayMask/{stem}_RGB2_*_TrayMask.xsel")[0])
        himg = cv2.cvtColor(cv2.imread(f"{EXPORT}/Measurement/{stem}_RGB2_FishEyeCorrected.png"), cv2.COLOR_BGR2RGB)
        hm = cv2.imread(f"{EXPORT}/Analysis/PlantMask/{stem}_RGB2_PlantMask.png", cv2.IMREAD_UNCHANGED)
        hm = (hm[:, :, 0] if hm.ndim == 3 else hm) > 0
        for c, (role, cap) in enumerate((("before", b["before_id"]), ("helios", None), ("after", b["after_id"]))):
            ax = axs[r, c]; ax.axis("off")
            capx = b["before_id"] if role == "helios" else cap
            cells = {x[0]: np.array(json.loads(x[1]), float) for x in con.execute("select cell, corners from cell_reading where capture_id=? and tray_id=?", (capx, tray))}
            cc = cells[o["cell"]]; ctr = cc.mean(0); side = np.linalg.norm(cc[0] - cc[1]); half = side * 0.65
            n = [k for k in cells if k in tp]
            A = np.c_[np.array([cells[k].mean(0) for k in n]), np.ones(len(n))]
            Mh, *_ = np.linalg.lstsq(A, np.array([tp[k].mean(0) for k in n]), rcond=None)
            S = 360
            if role == "helios":
                # output px (u,v) in S x S -> rig coords = ctr + ((u,v)/S - .5)*2*half -> Helios coords = [rig,1] @ Mh
                T = np.array([[2 * half / S, 0, ctr[0] - half], [0, 2 * half / S, ctr[1] - half], [0, 0, 1]])
                Mr = np.array([[Mh[0, 0], Mh[1, 0], Mh[2, 0]], [Mh[0, 1], Mh[1, 1], Mh[2, 1]], [0, 0, 1]]) @ T
                img = cv2.warpAffine(himg, Mr[:2], (S, S), flags=cv2.INTER_AREA | cv2.WARP_INVERSE_MAP if False else cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
                msk = cv2.warpAffine(hm.astype(np.uint8), Mr[:2], (S, S), flags=cv2.INTER_NEAREST | cv2.WARP_INVERSE_MAP) > 0
            else:
                if cap not in cache:
                    cache[cap] = (cv2.cvtColor(cv2.imread(f"{R444}/{con.execute('select path from capture where id=?', (cap,)).fetchone()[0]}.jpg"), cv2.COLOR_BGR2RGB), unpack(cap))
                im, mk = cache[cap]
                x0, y0 = int(round(ctr[0] - half)), int(round(ctr[1] - half)); w = int(round(2 * half))
                img = cv2.resize(im[y0:y0 + w, x0:x0 + w], (S, S), interpolation=cv2.INTER_AREA)
                msk = cv2.resize(mk[y0:y0 + w, x0:x0 + w].astype(np.uint8), (S, S), interpolation=cv2.INTER_NEAREST) > 0
            turned = False
            sqm = np.zeros((S, S), np.uint8)
            sqp = ((cc - ctr) * S / (2 * half) + S / 2)
            cv2.fillPoly(sqm, [np.round(sqp).astype(np.int32).reshape(-1, 1, 2)], 1)
            if role == "after":
                cb = {x[0]: np.array(json.loads(x[1]), float).mean(0) for x in con.execute("select cell, corners from cell_reading where capture_id=? and tray_id=?", (b["before_id"], tray))}
                nn = [k for k in cells if k in cb]
                Bm = np.array([cb[k] for k in nn]); Am = np.array([cells[k].mean(0) for k in nn])
                Bm -= Bm.mean(0); Am -= Am.mean(0)
                turned = float(np.sum(Bm * Am)) < 0          # after-photo tray lies half a turn from the before photo
                if turned:
                    img = img[::-1, ::-1]; msk = msk[::-1, ::-1]; sqm = sqm[::-1, ::-1]
            if role == "helios":
                # show Helios in its own orientation: undo the quarter turn used to build the patch in rig orientation
                L = Mh[:2]; theta = np.degrees(np.arctan2(L[0, 1], L[0, 0]))   # rotation rig -> Helios
                k = -1 if theta > 0 else 1
                a1 = cells["A1"].mean(0) - np.mean([x.mean(0) for x in cells.values()], axis=0)
                ang = np.radians(theta); v = np.array([a1[0] * np.cos(ang) - a1[1] * np.sin(ang), a1[0] * np.sin(ang) + a1[1] * np.cos(ang)])
                if v[1] < 0: k += 2                                          # half turn: tag side to the lower half
                img = np.rot90(img, k); msk = np.rot90(msk, k); sqm = np.rot90(sqm, k)
            ax.imshow(img)
            for cnt in cv2.findContours(msk.astype(np.uint8).copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]:
                ax.plot(cnt[:, 0, 0], cnt[:, 0, 1], color="#ff00ff", lw=1.2)
            for cnt in cv2.findContours(np.ascontiguousarray(sqm), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]:
                ax.plot(cnt[:, 0, 0], cnt[:, 0, 1], color="white", lw=0.8, ls=":")
            a_mm = {"before": o["rig_before_mm2_own"], "helios": o["helios_mm2_own"], "after": o["rig_after_mm2_own"]}[role]
            nm = {"before": "Rig before the scan", "helios": "Helios (its own orientation)", "after": "Rig after the scan" + (" (half turn)" if turned else "")}[role]
            ax.set_title(f"{nm}\n{a_mm:.0f} mm²", fontsize=10)
            if c == 0: ax.text(-0.02, 0.5, f"{title}\ntray {o['tray_tag']}, {o['cell']}, {DATE[o['date']]}", transform=ax.transAxes, rotation=90, va="center", ha="right", fontsize=10)
    fig.suptitle("Plant masks (magenta) on each tool's own photo; dotted white square: the rig's cell outline. Mask is the whole mask, not clipped to the cell.\n"
                 "Half turns only, never mirrored. Rig panels: before in the photo's own orientation, after turned a half turn where the tray was put back turned. Helios panel in its own orientation (turned a half turn only where needed to put the tray tag in its lower half).\n"
                 "The Helios scanner sees the tray a quarter turn from the rig, so the tag cannot sit in the same corner in all three panels with half turns only: it is on the left or right of the rig panels and at the top or bottom of the Helios panel.   " + NOTE, y=1.0, fontsize=10)
    plt.tight_layout()
    save(fig, "66_plants_masks.png")
    json.dump([dict(title=t, date=o["date"], tray=o["tray_tag"], cell=o["cell"]) for t, o in fin], open(f"{D}/masks_picked.json", "w"), indent=1)


if __name__ == "__main__":
    P = load()
    which = sys.argv[1:] or ["slope", "gap", "summary", "disturb", "small", "masks"]
    {"slope": fig_slope, "gap": fig_gap_size, "summary": fig_summary, "disturb": fig_disturb, "small": fig_small, "masks": fig_masks}
    for w in which:
        {"slope": fig_slope, "gap": fig_gap_size, "summary": fig_summary, "disturb": fig_disturb, "small": fig_small, "masks": fig_masks}[w](P)
