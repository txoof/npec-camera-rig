"""#668: one slide, two plants moved by the trip (tray 4 cell B1 12 Nov; tray 1 cell A2 6 Nov). Reuses plant_change_slides.Slides."""
import os, sys, csv
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import plant_change_sheet as M
import plant_change_slides as S
S_PX = 520
# soil marks on the rig-after panel: (x, y, radius) in panel pixels (0..S_PX), filled in after looking
MARKS = {}
if os.path.exists(os.path.join(HERE, "plants_moved_two_marks.py")):
    exec(open(os.path.join(HERE, "plants_moved_two_marks.py")).read())
PLANTS = [("2026-11-12", "4", "B1"), ("2026-11-06", "1", "A2")]
LAB = {"before": "rig, before the trip", "helios": "Helios", "after": "rig, after the trip"}


def main(raw=False):
    ex = {(r["date"], r["tray_tag"], r["cell"]): r for r in csv.DictReader(open(f"{M.D}/moved_examples.csv"))}
    P = S.Slides()
    fig = plt.figure(figsize=(19.2, 10.8), dpi=100)
    fig.text(0.5, 0.955, "The trip to Helios can move plants", ha="center", va="center", fontsize=36, weight="bold")
    fig.text(0.5, 0.014, "12 Nov rig areas: model trained on these plants; 6 Nov: not", ha="center", va="bottom", fontsize=17)
    rowh = 0.425
    for i, key in enumerate(PLANTS):
        c = ex[key]; th = P.three(*key, S=S_PX)
        top = 0.875 - i * rowh
        # simple: square panels 0.325 high = 351 px, centred in a third each
        for j, role in enumerate(("before", "helios", "after")):
            side = 0.285 * 10.8 / 19.2
            cx = (j + 0.5) / 3
            ax = fig.add_axes([cx - side / 2, top - 0.285, side, 0.285])
            M.draw(ax, *th[role], "")
            ax.set_title(LAB[role], fontsize=22, pad=6)
            if role == "after" and key in MARKS:
                for (x, y, r, lab, lx, ly) in MARKS[key]:
                    ax.add_patch(Circle((x, y), r, fill=False, ec="#ffd400", lw=3.5))
                    ax.annotate(lab, (x, y), xytext=(lx, ly), color="#ffd400", fontsize=14, weight="bold",
                                ha="left", va="center", arrowprops=dict(arrowstyle="->", color="#ffd400", lw=2.5),
                                bbox=dict(fc="black", ec="none", alpha=0.75, pad=2))
        fig.text(0.015, top - 0.305, f"Tray {c['tray_tag']}, cell {c['cell']}, {M.DATE[c['date']]}", fontsize=26, weight="bold", va="top")
        fig.text(0.015, top - 0.345, f"area after vs before {float(c['after_vs_before_pct']):+.0f} %; plant outlines overlap {100 * float(c['iou']):.0f} %, centre moved {float(c['shift_mm']):.1f} mm", fontsize=22, va="top")
        if raw:
            for j, role in enumerate(("before", "after")):
                import cv2; cv2.imwrite(f"/tmp/two_{key[1]}_{key[2]}_{role}.png", th[role][0][:, :, ::-1])
    out = "66_plants_moved_two.png"
    for d in (M.F.FIG, M.F.SCR): fig.savefig(f"{d}/{out}", dpi=100)
    print("wrote", out)


if __name__ == "__main__":
    main(raw="--raw" in sys.argv)
