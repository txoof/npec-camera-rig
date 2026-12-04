"""Figure 61 of the metrology log: grow from leaf cores divided by the hand outline, per group.

Run from this folder: python figure61.py ../results/results_60.csv OUT.png
"""
import csv
import sys
from collections import defaultdict

import numpy as np
from scipy import stats
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

GROUPS = ["+C", "-C", "Fl43", "Fl55", "Gld12", "Ze96"]
LEVEL = 1 - 0.05 / 6  # 95% with a Bonferroni correction for six groups

src, out = sys.argv[1], sys.argv[2]
r = defaultdict(list)
for row in csv.DictReader(open(src)):
    r[row["group"]].append(float(row["r_grown"]))

rng = np.random.default_rng(1)
fig, ax = plt.subplots(figsize=(8, 5))
for i, g in enumerate(GROUPS):
    v = np.array(r[g])
    ax.scatter(i + rng.uniform(-0.15, 0.15, len(v)), v, color="#4c72b0", alpha=0.85, zorder=3)
    m = v.mean()
    half = stats.t.ppf(1 - (1 - LEVEL) / 2, len(v) - 1) * v.std(ddof=1) / np.sqrt(len(v))
    ax.errorbar(i + 0.3, m, yerr=half, fmt="o", color="#d62728", capsize=6, zorder=4)
ax.axhline(1.0, color="grey", ls="--", lw=1)
ax.set_xticks(range(len(GROUPS)), GROUPS)
ax.set_xlabel("Treatment group")
ax.set_ylabel("Rig area ÷ hand outline area (1 = the same)")
ax.set_title("Experiment 18, 12 Nov photos, 60 plants (10 per group): grow from leaf cores\n"
             "Blue: one plant each. Red: group mean with its 99.17% range", fontsize=10)
fig.tight_layout()
fig.savefig(out, dpi=110)
