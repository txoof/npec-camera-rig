"""Exp 18 group-bias test (#663): the 10 plants outlined both ways (corrected SAM 3 draft and from scratch).
Method area / outline area against plant size, for plan 2 v1 (forest) and the plan 2 variant form 2 (SAM 2.1, last stage
trained), once against each outline. Dashed line: least-squares fit of the ratio against log10(from-scratch outline px).
Reads runs/exp18test/draft_pull.csv and items_<m>.csv. Writes the PNG given as argv[1].
    python plot_which_outline.py OUT.png   (any python with numpy and matplotlib)"""
import csv, os, sys
import numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

RD = os.path.expanduser("~/temp.nobackup/segmentation-plans/runs/exp18test/")
P = list(csv.DictReader(open(RD + "draft_pull.csv")))
def px(m): return {r["item"]: int(r["method_px"]) for r in csv.DictReader(open(RD + f"items_{m}.csv"))}
M = {"Forest (plan 2 v1)": px("p2v1"), "SAM 2.1, last stage trained": px("f2")}
COL = {"+C": "#1f77b4", "-C": "#d62728", "Fl43": "#2ca02c", "Fl55": "#9467bd", "Gld12": "#8c564b", "Ze96": "#ff7f0e"}
fig, ax = plt.subplots(2, 2, figsize=(13, 9), sharex=True, sharey=True)
for i, (name, d) in enumerate(M.items()):
    for j, (refname, refk) in enumerate((("your corrected SAM 3 draft", "draft_px"), ("your outline from scratch", "twin_px"))):
        a = ax[i, j]; xs = []; ys = []
        for r in P:
            x = int(r["twin_px"]); y = d[r["draft_item"]] / int(r[refk])
            xs.append(np.log10(x)); ys.append(y)
            a.plot(x, y, "o", color=COL[r["group"]], ms=9)
            a.annotate(r["group"], (x, y), xytext=(5, 3), textcoords="offset points", fontsize=8)
        b, c = np.polyfit(xs, ys, 1)
        xx = np.linspace(min(xs), max(xs), 10); a.plot(10 ** xx, b * xx + c, "k--", lw=1)
        a.axhspan(0.95, 1.05, color="0.9", zorder=0); a.axhline(1, color="0.5", lw=0.8)
        a.set_xscale("log"); a.set_xticks([3500, 5000, 8000, 13000]); a.set_xticklabels(["3500", "5000", "8000", "13000"]); a.minorticks_off()
        a.set_title(f"{name}\nmeasured against {refname}\nslope {b:+.3f} per tenfold size", fontsize=10)
        if j == 0: a.set_ylabel("method area / outline area")
        if i == 1: a.set_xlabel("plant size: your from-scratch outline, px (log scale)")
fig.suptitle("The same 10 plants, two outlines each. Flat dashed line = method treats small and big plants alike. Grey band = ±5%.", fontsize=11)
plt.tight_layout(); plt.savefig(sys.argv[1], dpi=105)
