"""Rig-to-Helios gap by plant size group (quintiles of Helios area), per date; median dot + 25-75th percentile bar."""
import csv, os, sys
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(__file__))
from palette import COLOR, ROLE_MARKER, ROLE_NAME
D = os.path.expanduser("~/temp.nobackup/npec-668-data/plants")
FIG = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../docs/figures/66"))
SCR = os.path.expanduser("~/temp.nobackup/scratch/668-iphonotype")
rows = list(csv.DictReader(open(f"{D}/plant_areas.csv")))
c = COLOR["pixel_forest"]
panels = [("2026-11-06", "6 Nov: rig model not trained on these plants"), ("2026-11-12", "12 Nov: rig model trained on these plants")]
fig, axs = plt.subplots(1, 2, figsize=(16, 9), sharey=True); fig.subplots_adjust(bottom=0.2, top=0.88, wspace=0.05)
res = {}
for ax, (d, ttl) in zip(axs, panels):
    P = [(float(r["helios_mm2_own"]), float(r["rig_before_mm2_own"]), float(r["rig_after_mm2_own"])) for r in rows
         if r["date"] == d and float(r["helios_mm2_own"]) > 0 and float(r["rig_before_mm2_own"]) > 0 and float(r["rig_after_mm2_own"]) > 0]
    P = np.array(sorted(P)); h = P[:, 0]
    groups = np.array_split(np.arange(len(P)), 5)
    labs = []; meds = []
    for i, ix in enumerate(groups):
        for k, (col, role, off) in enumerate((("1", "before", -0.12), ("2", "after", 0.12))):
            g = (P[ix, int(col)] / P[ix, 0] - 1) * 100
            q1, m, q3 = np.percentile(g, [25, 50, 75])
            ax.plot([i + off] * 2, [q1, q3], color=c, lw=4, solid_capstyle="butt", alpha=0.6)
            ax.plot(i + off, m, marker=ROLE_MARKER[role], markersize=13, markerfacecolor=c, markeredgecolor="white", linestyle="none", zorder=3,
                    label=ROLE_NAME[role] if i == 0 else None)
            if role == "before": meds.append(round(m, 1))
        labs.append(f"{h[ix].min():.0f} to\n{h[ix].max():.0f} mm²\nn = {len(ix)}")
    res[d] = (meds, len(P))
    ax.axhline(0, color="k", lw=1)
    ax.set_xticks(range(5)); ax.set_xticklabels(labs, fontsize=10)
    ax.set_xlim(-0.6, 4.6); ax.set_title(ttl, fontsize=14)
    ax.set_xlabel("Plant size group (Helios area, five equal-count groups, smallest to largest)", fontsize=12)
    ax.grid(axis="y", alpha=0.3)
axs[0].set_ylabel("Rig area compared with Helios area, % (rig ÷ Helios − 1)", fontsize=12)
axs[0].set_ylim(-19, 9); axs[0].legend(loc="lower right", ncol=1, fontsize=11, title="Dot = median, bar = middle half of plants", title_fontsize=10)
m0 = res["2026-11-06"][0]; m1 = res["2026-11-12"][0]
span = max(max(m0) - min(m0), max(m1) - min(m1))
fig.suptitle("PLACEHOLDER", fontsize=17, y=0.98)
os.makedirs(SCR, exist_ok=True)
print(res)
import json; json.dump(res, open("/tmp/gvs.json", "w"))
fig._t = fig.suptitle
import builtins
T = sys.argv[1] if len(sys.argv) > 1 else "Rig-to-Helios gap by plant size"
fig.suptitle(T, fontsize=17, y=0.98)
fig.text(0.5, 0.005, "Each instrument on its own scale. Plants with a zero area left out. Rig = pixel forest.", ha="center", fontsize=10)
for dd in (FIG, SCR): fig.savefig(f"{dd}/66_plants_gap_vs_size.png", dpi=100)
