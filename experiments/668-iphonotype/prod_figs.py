"""#668 prod figure 66_prod_trip_vs_shuffle.png. figenv python, PYTHONPATH unset. Data: prod/prod_plants.csv (production experiment), plants/tray_moves_plants.csv (experiment 18, shuffles)."""
import csv, os, shutil
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
H = os.path.expanduser("~/temp.nobackup/npec-668-data")
OUT = "/home/txoof/temp.nobackup/npec-668-iphonotype/docs/figures/66"; SC = os.path.expanduser("~/temp.nobackup/scratch/668-iphonotype")
pr = list(csv.DictReader(open(f"{H}/prod/prod_plants.csv"))); mv = list(csv.DictReader(open(f"{H}/plants/tray_moves_plants.csv")))
G = [("Stayed put\n(production rig)", [r for r in pr if r["kind"] == "stayed"], "#9a9a9a", "o"),
     ("Helios trip, back to the same spot\n(production rig)", [r for r in pr if r["kind"] == "trip"], "#c0392b", "^"),
     ("Shuffled on the table, no trip\n(other experiment, other plants;\nnone recorded on the production rig)", mv, "#1b7f79", "s")]
v = lambda rows, k: np.array([float(r[k]) for r in rows if r[k] != ""])
m = [(np.median(v(r, "shift_mm")), np.median(v(r, "abs_r_pct"))) for n, r, c, k in G]
meas = [("abs_r_pct", "Change in seen area unlike the rest of its tray (%, absolute)"), ("shift_mm", "Plant centre moved between the two photos (mm)")]
fig, axs = plt.subplots(1, 2, figsize=(19.2, 10.8), dpi=100); rng = np.random.default_rng(3)
for ax, (k, lab) in zip(axs, meas):
    top = np.percentile(np.concatenate([v(r, k) for n, r, c, mk in G]), 99) * 1.1
    for i, (n, r, col, mk) in enumerate(G):
        y = v(r, k); ax.plot(i + rng.uniform(-0.33, 0.33, len(y)), np.clip(y, None, top), mk, ms=4, color=col, alpha=0.35, mec="none")
        md = float(np.median(y)); ax.plot([i - 0.4, i + 0.4], [md, md], color="k", lw=4)
        ax.text(i, top * 0.99, f"median {md:.1f}", ha="center", va="top", fontsize=15, weight="bold")
    ax.set_xticks(range(3)); ax.set_xticklabels([f"{n}\n{len(r)} plants" for n, r, c, mk in G], fontsize=11)
    ax.set_ylim(0, top); ax.set_title(lab, fontsize=15); ax.grid(axis="y", alpha=0.3)
fig.suptitle(f"A Helios trip to the same spot changes the seen area of a plant more than staying put (median {m[1][1]:.1f}% against {m[0][1]:.1f}%) "
             f"and moves its centre {m[1][0]:.1f} mm against {m[0][0]:.1f} mm; a shuffle (other experiment) moves it {m[2][0]:.1f} mm", fontsize=16, y=0.985, wrap=True)
fig.text(0.5, 0.008, "Each dot is one plant; black bar is the median. Values above the top of a panel are drawn at the top. Production rig, 30 Nov to 18 Dec, 9 trip days;\nstayed put: the same trays on the 2 nearest days without a trip, at the same clock times. Pixel forest, tray-tag frame.\nThe plants do not look like potato (see notes).", ha="center", fontsize=11)
fig.tight_layout(rect=(0, 0.05, 1, 0.93)); fig.savefig(f"{OUT}/66_prod_trip_vs_shuffle.png"); shutil.copy(f"{OUT}/66_prod_trip_vs_shuffle.png", SC); print(m)
