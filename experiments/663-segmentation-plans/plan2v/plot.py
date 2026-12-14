"""Plan 2 variant (#663): one picture of cross-validation mean IoU per item set for each method, from runs/plan2v/cv/summary.json.
Run with ~/temp.nobackup/npec-406-nn/env/bin/python (matplotlib)."""
import json, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RUN = os.path.expanduser("~/temp.nobackup/segmentation-plans/runs/plan2v")
S = json.load(open(f"{RUN}/cv/summary.json"))
SETS = [("log61", "log 61 plants\n(potato on soil, 56)"), ("log33prod", "log 33 production\ncells (10)"),
        ("log33dev", "log 33 development\ncells (20)"), ("exp5corr", "exp 5 corrected cells,\ncrop group green (30)")]
NAMES = {"control": "Plan 2 pixel forest (control, same samples)",
         "f1_s10_rf": "Form 1: forest, pixel + SAM 2.1 features, canvas scale 1.0",
         "f1_s05_rf": "Form 1: forest, pixel + SAM 2.1 features, canvas scale 0.5",
         "f1_s10_nn": "Form 1: small network, pixel + SAM 2.1 features, scale 1.0",
         "f1_s05_nn": "Form 1: small network, pixel + SAM 2.1 features, scale 0.5"}
methods = [(NAMES[k], v) for k, v in S["form1_best"].items() if k in NAMES]
if "form2_best" in S:
    d = S["form2_best"]
    methods.append((f"Form 2: SAM decoder trained ({d['epoch']} epochs, scale 1.0), box = window", d))
    z = S["form2_zero_shot_best"]
    methods.append(("Form 2 reference: decoder not trained (IoU below 0.2, off the scale)", z))
colors = ["#6b6b6b", "#1b6ca8", "#5fa8d3", "#e08e0b", "#f2c14e", "#2a9d5c", "#a3a3a3"]
fig, ax = plt.subplots(figsize=(13, 8))
w = 0.8 / len(methods)
for i, (nm, d) in enumerate(methods):
    vals = [d.get(k, np.nan) for k, _ in SETS] + [d["mean_iou"]]
    ax.bar(np.arange(5) + i * w - 0.4 + w / 2, vals, w, label=nm, color=colors[i % len(colors)])
    for x, v in zip(np.arange(5) + i * w - 0.4 + w / 2, vals):
        if not np.isnan(v):
            ax.text(x, v + 0.005, f"{v:.2f}", ha="center", fontsize=7)
ax.set_xticks(range(5)); ax.set_xticklabels([n for _, n in SETS] + ["all 116 items"], fontsize=8)
ax.set_ylim(0.6, 1.0); ax.set_ylabel("mean IoU in cross-validation (held-out folds)")
ax.set_title("Plan 2 variant: pretrained SAM 2.1 features or decoder on top of the human labels (training data only, no test data)\n"
             "Crop groups gray-green and grass have no training outlines; the only crop group with a score is green (exp 5 corrected cells)", fontsize=9)
ax.legend(fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=2)
os.makedirs(os.path.expanduser("~/temp.nobackup/scratch/663-segmentation-plans"), exist_ok=True)
out = os.path.expanduser("~/temp.nobackup/scratch/663-segmentation-plans/plan2v.png")
fig.savefig(out, dpi=130, bbox_inches="tight")
print(out)
