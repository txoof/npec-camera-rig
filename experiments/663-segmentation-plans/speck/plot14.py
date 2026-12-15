"""Speck filter (#663): picture of T1 by band, before (0.5 mm2) and after (chosen), plan 2 v1 and form 1 against grow. Reads runs/speck/t1_bands.csv.
    ~/temp.nobackup/npec-406-nn/env/bin/python plot14.py CHOSEN        Writes ~/temp.nobackup/scratch/663-segmentation-plans/speck.png"""
import csv, os, sys
import numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
OUT = os.path.expanduser("~/temp.nobackup/segmentation-plans/runs/speck"); c = f"{float(sys.argv[1]):g}"
rows = list(csv.DictReader(open(f"{OUT}/t1_bands.csv")))
M = [("grow", "grow", "#888888"), ("p2v1@0.5", "plan 2 v1, before (0.5 mm2)", "#9ecae1"), (f"p2v1@{c}", f"plan 2 v1, after ({c} mm2)", "#08519c"),
     ("f1@0.5", "form 1, before (0.5 mm2)", "#fdae6b"), (f"f1@{c}", f"form 1, after ({c} mm2)", "#a63603")]
bands = sorted({(float(r["band_lo"]), float(r["band_hi"])) for r in rows if float(r["band_lo"]) >= 0.001 and int(r["n"]) >= 1})
get = lambda m, b: next((r for r in rows if r["method"] == m and (float(r["band_lo"]), float(r["band_hi"])) == b), None)
bands = [b for b in bands if get("grow", b) or get(M[1][0], b)]
fig, axs = plt.subplots(1, 2, figsize=(16, 7))
w = 0.16; x = np.arange(len(bands))
for k, (m, lab, col) in enumerate(M):
    for ax, key in ((axs[0], "rms"), (axs[1], "ratio_to_grow")):
        if key == "ratio_to_grow" and m == "grow": continue
        ys = []
        for b in bands:
            r = get(m, b); v = float(r[key]) if r and r[key] != "" else np.nan; ys.append(v)
        bars = ax.bar(x + (k - 2) * w, ys, w, color=col, label=lab, edgecolor="black", linewidth=0.5)
        if key == "rms":
            for xi, b, y in zip(x + (k - 2) * w, bands, ys):
                r = get(m, b)
                if r and not np.isnan(y): ax.text(xi, y, f"n{r['n']}", ha="center", va="bottom", fontsize=6, rotation=90)
axs[0].set_yscale("log"); axs[0].set_ylabel("RMS one-minute change (mm2, log scale)"); axs[0].set_title("T1 noise per band, 14 Nov 2026 (n = pairs)")
axs[1].axhline(1.10, color="red", ls="--"); axs[1].text(-0.4, 1.12, "T1 limit 1.10 x grow", color="red", fontsize=10)
axs[1].set_ylabel("RMS as a multiple of grow's RMS"); axs[1].set_title("Ratio to grow (bands under 1 mm2 are not judged)")
for ax in axs:
    ax.set_xticks(x); ax.set_xticklabels([f"{lo:g}-{hi:g}" for lo, hi in bands], rotation=45); ax.set_xlabel("band of mean cell area (mm2)")
axs[0].legend(fontsize=9, loc="upper left")
plt.tight_layout(); p = os.path.expanduser("~/temp.nobackup/scratch/663-segmentation-plans/speck.png"); plt.savefig(p, dpi=110); print(p)
