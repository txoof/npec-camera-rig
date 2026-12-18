"""#668 prod figure 66_prod_trip_vs_shuffle.png. figenv python, PYTHONPATH unset. Data: prod/prod_plants.csv (production experiment), plants/tray_moves_plants.csv (experiment 18, shuffles)."""
import csv, os, shutil
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
H = os.path.expanduser("~/temp.nobackup/npec-668-data")
OUT = "/home/txoof/temp.nobackup/npec-668-iphonotype/docs/figures/66"; SC = os.path.expanduser("~/temp.nobackup/scratch/668-iphonotype")
pr = list(csv.DictReader(open(f"{H}/prod/prod_plants.csv"))); mv = list(csv.DictReader(open(f"{H}/plants/tray_moves_plants.csv")))
G = [("Stayed put\n(production rig)", [r for r in pr if r["kind"] == "stayed"], "#9a9a9a", "o"),
     ("Helios trip, back to the same spot\n(production rig)", [r for r in pr if r["kind"] == "trip"], "#3b4cc0", "^"),
     ("Moved on the table, no trip\n(experiment 18: other plants, other dates;\nno table moves on the production rig)", mv, "#7b3294", "s")]
v = lambda rows, k: np.array([float(r[k]) for r in rows if r[k] != ""])
k = "abs_r_pct"
fig, ax = plt.subplots(figsize=(16, 9), dpi=120); rng = np.random.default_rng(3)
top = np.percentile(np.concatenate([v(r, k) for n, r, c, mk in G]), 99) * 1.1
m = []
for i, (n, r, col, mk) in enumerate(G):
    y = v(r, k); ax.plot(i + rng.uniform(-0.33, 0.33, len(y)), np.clip(y, None, top), mk, ms=4, color=col, alpha=0.35, mec="none")
    md = float(np.median(y)); m.append(md); ax.plot([i - 0.4, i + 0.4], [md, md], color="k", lw=4)
    ax.text(i, top * 0.99, f"median {md:.1f}%", ha="center", va="top", fontsize=16, weight="bold")
ax.set_xticks(range(3)); ax.set_xticklabels([f"{n}\n{len(r)} plants" for n, r, c, mk in G], fontsize=12)
ax.set_ylim(0, top); ax.set_ylabel("Change in seen area against the rest of its tray (%, either direction)", fontsize=13)
ax.grid(axis="y", alpha=0.3)
fig.suptitle(f"A Helios trip changes a plant's seen area a little more than leaving the tray alone ({m[1]:.1f}% against {m[0]:.1f}%),\n"
             f"about as much as moving the tray on the table ({m[2]:.1f}%). The trip was higher on all 9 trip days.", fontsize=17, y=0.98)
fig.text(0.5, 0.01, "Each dot is one plant, measured with the pixel forest in two rig photos about an hour apart; the black bar is the median. Values above the top are drawn at the top.\n"
         "Production rig (chamber D6, potato), 30 Nov to 18 Dec. Stayed put: the same trays at the same clock times on the 2 nearest days without a trip.\n"
         "Leaves move during the day, so even trays left alone change.", ha="center", fontsize=11)
fig.tight_layout(rect=(0, 0.07, 1, 0.91)); fig.savefig(f"{OUT}/66_prod_trip_vs_shuffle.png"); shutil.copy(f"{OUT}/66_prod_trip_vs_shuffle.png", SC); print(m)
