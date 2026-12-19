"""#668 moves figures: 66_moves_compare.png, 66_shift_vs_tag_distance.png. figenv python, PYTHONPATH unset."""
import csv, os, shutil
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
D = os.path.expanduser("~/temp.nobackup/npec-668-data/plants")
OUT = "/home/txoof/temp.nobackup/npec-668-iphonotype/docs/figures/66"
SC = os.path.expanduser("~/temp.nobackup/scratch/668-iphonotype")
nt = list(csv.DictReader(open(f"{D}/no_trip.csv")))
mv = list(csv.DictReader(open(f"{D}/tray_moves_plants.csv")))
G = [("No move, no trip (same position)", [r for r in nt if r["kind"] != "trip"], "#9a9a9a", "o"),
     ("Moved on the table, no trip", mv, "#1b7f79", "s"),
     ("Helios trip (taken away and back)", [r for r in nt if r["kind"] == "trip"], "#c0392b", "^")]
def v(rows, k): return np.array([float(r[k]) for r in rows if r[k] != ""])
def med(rows, k): return float(np.median(v(rows, k)))
M = {n: (med(r, "shift_mm"), med(r, "iou"), med(r, "abs_r_pct"), len(r)) for n, r, c, m in G}
a, b, c = (M[g[0]] for g in G)
title = (f"Moving a tray on the table shifts plants almost as much as a trip: median {b[0]:.1f} mm, against {a[0]:.1f} mm with no move "
         f"and {c[0]:.1f} mm on a trip")
meas = [("shift_mm", "Plant centre moved (mm)"), ("iou", "Overlap of the two plant outlines (1 = same place)"), ("abs_r_pct", "Change in area unlike its tray (%, absolute)")]
fig, axs = plt.subplots(1, 3, figsize=(19.2, 10.8), dpi=100)
rng = np.random.default_rng(2)
for ax, (k, lab) in zip(axs, meas):
    allv = np.concatenate([v(r, k) for n, r, cc, m in G]); top = 1.02 if k == "iou" else np.percentile(allv, 99) * 1.1
    for i, (n, r, col, mk) in enumerate(G):
        y = v(r, k); ax.plot(i + rng.uniform(-0.33, 0.33, len(y)), np.clip(y, None, top), mk, ms=4, color=col, alpha=0.4, mec="none")
        m = float(np.median(y)); ax.plot([i - 0.4, i + 0.4], [m, m], color="k", lw=4)
        ax.text(i, top * 0.99, f"median {m:.2f}" if k == "iou" else f"median {m:.1f}", ha="center", va="top", fontsize=14, weight="bold")
    ax.set_xticks(range(3)); ax.set_xticklabels([f"{n.replace(' (', chr(10)+'(').replace(', no trip', chr(10)+'no trip')}\n{len(r)} plants" for n, r, cc, m in G], fontsize=11)
    ax.set_ylim(0, top); ax.set_title(lab, fontsize=15); ax.grid(axis="y", alpha=0.3)
fig.suptitle(title, fontsize=19, y=0.985)
fig.text(0.5, 0.012, "Each dot is one plant; black bar is the median. Values above the top of a panel are drawn at the top. Moves: 70 tray moves on 10 dates (trays 1 to 6); trips: 6 and 12 Nov. Pixel forest, tray-tag frame; plants are in the same cell before and after.", ha="center", fontsize=11)
fig.tight_layout(rect=(0, 0.03, 1, 0.95))
fig.savefig(f"{OUT}/66_moves_compare.png"); plt.close(fig)

fig, ax = plt.subplots(figsize=(19.2, 10.8), dpi=100)
ymax = 40
for n, r, col, mk in G:
    x = v(r, "dist_tag_mm"); y = v(r, "shift_mm")
    ax.plot(x, np.clip(y, None, ymax), mk, ms=5, color=col, alpha=0.35, mec="none", label=f"{n} ({len(r)} plants)")
    bins = [0, 60, 120, 180, 240, 400]
    for lo, hi in zip(bins[:-1], bins[1:]):
        s = (x >= lo) & (x < hi)
        if s.sum() >= 5: ax.plot([lo + 4, hi - 4], [np.median(y[s])] * 2, color=col, lw=5, solid_capstyle="butt"); ax.plot([lo+4, hi-4], [np.median(y[s])]*2, color="k", lw=1)
    co = np.corrcoef(x, y)[0, 1]; sl = np.polyfit(x, y, 1)[0]
    print(n, "corr", round(co, 3), "slope mm/mm", round(sl, 5))
ax.set_ylim(0, ymax); ax.set_xlabel("Distance of the cell centre from the tray tag (mm)", fontsize=14); ax.set_ylabel("Plant centre moved between the two photos (mm)", fontsize=14)
ax.grid(alpha=0.3); ax.legend(fontsize=13, loc="upper right", markerscale=2.5)
ax.set_title("Plants far from the tray tag do not move more than plants near it, in any of the three groups", fontsize=19)
fig.text(0.5, 0.012, "Each dot is one plant (values above 40 mm drawn at 40). Thick bars: median per distance band (60 mm wide; last band 240 to 400 mm), shown where a band holds 5 or more plants.", ha="center", fontsize=11)
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(f"{OUT}/66_shift_vs_tag_distance.png"); plt.close(fig)
for f in ("66_moves_compare.png", "66_shift_vs_tag_distance.png"): shutil.copy(f"{OUT}/{f}", SC)
print(M)
