"""results.md and the summary picture from the baseline CSVs.
    PYTHONPATH=<worktree>/src python make_results.py"""
import csv
import json
import os
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import geometry as G
import methods as M

B = G.BASELINE
METH = list(M.METHODS)
SETS = ["log24", "log44", "log33test"]
LABEL = {"log24": "log 24 potato (15)", "log44": "log 44.4 cells (8)", "log33test": "log 33 test (18, secondary;\n21 of 60 truths are accepted grow drafts)"}


def rd(p):
    return list(csv.DictReader(open(p)))


def f(x, d=3):
    try:
        return f"{float(x):.{d}f}"
    except Exception:
        return str(x)


def main():
    commit = json.load(open(B / "log24__meta.json"))["commit"]
    L = [f"# Step 0 baseline results (development check)\n\nHarness commit {commit}. media-server time, not a Pi time. "
         "Human floor: IoU 0.915, about 4.0% area per outline (potato on soil).\n"]
    summ = {s: [r for r in rd(B / f"{s}__summary.csv") if r["by"] == "all"] for s in SETS}
    L.append("## Outline sets, all items\n\n| Set | Method | n | median r | p10 | p90 | median abs(r-1) | pooled | mean IoU | median IoU | dropped |\n|---|---|---|---|---|---|---|---|---|---|---|")
    for s in SETS:
        for m in METH:
            r = next(x for x in summ[s] if x["method"] == m)
            L.append(f"| {s} | {m} | {r['n']} | {f(r['median_r'])} | {f(r['p10_r'])} | {f(r['p90_r'])} | {f(r['median_abs_r_minus_1'])} | {f(r['pooled_ratio'])} | {f(r['mean_iou'])} | {f(r['median_iou'])} | {r['dropped']} |")
    L.append("\n## Outline sets by group\n\n| Set | group | Method | n | median r | median IoU |\n|---|---|---|---|---|---|")
    for s in SETS:
        for r in rd(B / f"{s}__summary.csv"):
            if r["by"] == "group" and s != "log24":
                L.append(f"| {s} | {r['group']} | {r['method']} | {r['n']} | {f(r['median_r'])} | {f(r['median_iou'])} |")
    L.append("\n## Log 24.4: squares on mats (ratio to calliper area; after / 1.0022)\n\n| Method | size mm | backing | mat | change % |\n|---|---|---|---|---|")
    for r in rd(B / "log24_4__summary.csv"):
        L.append(f"| {r['method']} | {r['size_mm']} | {f(r['ratio_backing'])} ({r['range_backing']}) | {f(r['ratio_mat'])} ({r['range_mat']}) | {f(r['change_pct'], 1)} |")
    for lab in ("design", "no_visit_photos"):
        L.append(f"\n## Log 36: tray step on mats ({lab} windows; published grow: -22.7 / -22.3)\n\n| Method | tray | n before | n after | step % |\n|---|---|---|---|---|")
        for r in rd(B / f"log36__{lab}__summary.csv"):
            L.append(f"| {r['method']} | {r['tray']} | {r['n_before']} | {r['n_after']} | {f(r['step_pct'], 1)} |")
    L.append("\n## Steadiness, exp 18, 13 Nov (a) one-minute change by band (mm2)\n\n| Method | band mm2 | n | median abs | p95 abs | RMS |\n|---|---|---|---|---|---|")
    for r in rd(B / "steady_a__bands.csv"):
        L.append(f"| {r['method']} | {r['band_lo']}-{r['band_hi']} | {r['n']} | {f(r['median_abs'], 2)} | {f(r['p95_abs'], 2)} | {f(r['rms'], 2)} |")
    L.append("\n## (c) Daily swing, max / min of hourly medians, per tray\n\n| Method | tray | swing | hour max | hour min |\n|---|---|---|---|---|")
    for r in rd(B / "steady_c__swing.csv"):
        L.append(f"| {r['method']} | {r['tray']} | {f(r['swing'], 2)} | {r['hour_max']} | {r['hour_min']} |")
    sec = rd(B / "steady_seconds.csv")
    L.append("\n## Seconds per photo (method call only, serial, 120 photos of 13 Nov 10:00 to 12:00)\n\n| Method | median s | p90 s |\n|---|---|---|")
    for m in METH:
        v = [float(r["seconds"]) for r in sec if r["method"] == m]
        L.append(f"| {m} | {np.median(v):.2f} | {np.percentile(v, 90):.2f} |")
    (B / "results.md").write_text("\n".join(L) + "\n")

    # picture
    fig, axs = plt.subplots(1, 2, figsize=(12, 5.2))
    mk = {"grow": "o", "margin20": "s", "ruleA": "^"}
    nm = {"grow": "grow from cores", "margin20": "blue margin 20", "ruleA": "rule A (hue)"}
    for ax, key, title in ((axs[0], "median_r", "Area ratio r = method / outline (1.0 = equal)"),
                           (axs[1], "median_iou", "Overlap with the outline (IoU)")):
        for j, m in enumerate(METH):
            for i, s in enumerate(SETS):
                r = next(x for x in summ[s] if x["method"] == m)
                x = i + (j - 1) * 0.22
                ax.plot(x, float(r[key]), mk[m], color="#222", mfc="white" if m == "margin20" else ("#222" if m == "grow" else "#888"),
                        ms=9, label=nm[m] if i == 0 else None)
                if key == "median_r":
                    ax.plot([x, x], [float(r["p10_r"]), float(r["p90_r"])], color="#222", lw=1)
                ax.annotate(f"{float(r[key]):.2f}", (x, float(r[key])), textcoords="offset points", xytext=(9, -3), fontsize=8)
        ax.set_xticks(range(len(SETS)))
        ax.set_xticklabels([LABEL[s] for s in SETS], fontsize=8)
        ax.set_title(title, fontsize=10)
        ax.grid(axis="y", alpha=0.3)
    axs[0].axhspan(0.96, 1.04, color="#bbb", alpha=0.5)
    axs[0].axhline(1, color="#555", lw=0.8)
    axs[0].text(-0.45, 1.06, "grey band: human floor 1.00 +/- 4%", fontsize=8)
    axs[0].set_ylim(0.4, 1.4)
    axs[1].axhline(0.915, color="#555", ls="--")
    axs[1].text(2.45, 0.925, "human floor IoU 0.915", fontsize=8, ha="right")
    axs[1].set_ylim(0.3, 1.0)
    axs[0].legend(fontsize=8, loc="lower left")
    fig.suptitle("Step 0 baseline (development check): median per set, whiskers p10 to p90 of r. Circle = grow, hollow square = margin 20, triangle = rule A", fontsize=9)
    out = Path.home() / "temp.nobackup" / "scratch" / "663-segmentation-plans"
    out.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(out / "baseline.png", dpi=130)


if __name__ == "__main__":
    main()
