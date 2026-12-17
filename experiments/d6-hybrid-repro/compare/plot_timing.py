"""65.6 figure 4: seconds per photo per method on media-server, median with range over five exp 18 photos
(timing/<method>.json from time_methods.py).    python -B plot_timing.py"""
import json
import os
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

import plot_common as PC

N = PC.N
T = Path(os.environ.get("TIMING_OUT", "/home/txoof/temp.nobackup/d6-hybrid-repro/compare/timing"))
CODES = {"grow": "grow", "margin20": "margin20", "margin10": "margin10", "ruleA": "ruleA", "forest": "p2v1",
         "sam3": "sam3", "hybrid": "hybrid"}
GPU = {"sam3", "hybrid"}


def main():
    recs = {m: json.loads((T / f"{m}.json").read_text()) for m in CODES}
    order = list(CODES)
    fig, ax = plt.subplots(figsize=(PC.W_IN, 5.4))
    y = np.arange(len(order))[::-1]
    for yy, m in zip(y, order):
        r = recs[m]
        c = CODES[m]
        ax.plot([r["min_s"], r["max_s"]], [yy, yy], color="k", lw=2, zorder=2)
        ax.plot(r["median_s"], yy, N.MARKER[c], ms=11, color=N.COLOR[c], mec="k", zorder=3)
        f = "{:.2f}" if r["median_s"] < 5 else "{:.1f}"
        txt = (f"{f.format(r['median_s'])} s per photo ({f.format(r['min_s'])} to {f.format(r['max_s'])}),  "
               f"{1000 * r['median_s_per_cell']:.0f} ms per cell,  {'GPU' if m in GPU else 'CPU only'}")
        if r["median_s"] > 50:
            ax.text(r["min_s"] / 1.15, yy, txt, va="center", ha="right", fontsize=10)
        else:
            ax.text(r["max_s"] * 1.15, yy, txt, va="center", fontsize=10)
    ax.set_xscale("log")
    ax.set_xlim(0.5, 1000)
    ax.set_yticks(y)
    ax.set_yticklabels([N.name(CODES[m]) for m in order], fontsize=10)
    N.mark_app_ticklabels(ax)
    ax.set_xlabel("seconds per photo, end to end, log scale\n(load photo, tray geometry, mask for 12 trays, 228 cell areas)",
                  fontsize=10.5)
    ax.set_xticks([0.5, 1, 2, 5, 10, 20, 50, 100, 200, 500, 1000])
    ax.set_xticklabels(["0.5", "1", "2", "5", "10", "20", "50", "100", "200", "500", "1000"])
    ax.grid(axis="x", color="#eee", which="both")
    ax.set_axisbelow(True)
    ax.set_ylim(-0.6, len(order) - 0.4)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    PC.finish(fig, "methods_timing.png",
              "Time per photo for each mask method: media-server (RTX 2060 SUPER), not Pi\n"
              "Five exp 18 photos (7 to 11 Nov 2026, 12 trays each), one timed run per photo",
              codes=[CODES[m] for m in order], swatch="marker",
              notes=["Marker: median of the five photos; black line: lowest to highest. Model loading (SAM 3 to the GPU, the forest file) is "
                     "done once before the photos and is not counted. One warm-up photo was run first and discarded.",
                     "Machine: AMD Ryzen 7 5700X (8 cores, 16 threads), RTX 2060 SUPER 8 GB; nothing else on the GPU. The forest uses 16 CPU "
                     "jobs. SAM 3 runs once per plant cell (228 crops per photo); the hybrid runs grow and SAM 3 itself, nothing reused.",
                     "No Pi time was measured. These seconds do not say how long a method would take on the Pi 5; SAM 3 does not run there."])


if __name__ == "__main__":
    main()
