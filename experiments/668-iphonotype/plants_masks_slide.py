"""#668: 66_plants_masks.png as one 16:9 slide (1920x1080), three plants, rows = rig before | Helios | rig after.
Crops come from plant_change_slides.Slides.three, which turns every panel by quarter turns (never mirrored) so cell A1 is in the same corner."""
import os, sys, csv
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import plant_change_sheet as M
import plant_change_slides as S
PLANTS = [("2026-11-06", "1", "B4"), ("2026-11-12", "1", "A3"), ("2026-11-06", "4", "A5")]
LAB = {"before": "rig, before the trip", "helios": "Helios", "after": "rig, after the trip"}
KEY = {"before": "rig_before_mm2_own", "helios": "helios_mm2_own", "after": "rig_after_mm2_own"}


def main():
    pa = {(p["date"], p["tray_tag"], p["cell"]): p for p in csv.DictReader(open(f"{M.D}/plant_areas.csv"))}
    P = S.Slides()
    fig = plt.figure(figsize=(19.2, 10.8), dpi=100)
    fig.text(0.5, 0.965, "Both systems find and outline the plants reliably", ha="center", va="center", fontsize=34, weight="bold")
    fig.text(0.5, 0.925, "The measured area still differs, partly from table position and partly from how each plant lies", ha="center", va="center", fontsize=22)
    fig.text(0.5, 0.012, "12 Nov rig areas: model trained on these plants; 6 Nov: not", ha="center", va="bottom", fontsize=16)
    ph = 0.215; side = ph * 10.8 / 19.2
    for j, role in enumerate(("before", "helios", "after")):
        fig.text(0.2 + 0.28 * j + 0.14, 0.885, LAB[role], ha="center", va="center", fontsize=24, weight="bold")
    for i, key in enumerate(PLANTS):
        th = P.three(*key, S=420); top = 0.84 - i * 0.275
        fig.text(0.015, top - 0.12, f"Tray {key[1]},\ncell {key[2]},\n{M.DATE[key[0]]}", ha="left", va="center", fontsize=24, weight="bold")
        for j, role in enumerate(("before", "helios", "after")):
            cx = 0.2 + 0.28 * j + 0.14
            ax = fig.add_axes([cx - side / 2, top - 0.04 - ph, side, ph]); M.draw(ax, *th[role], "")
            fig.text(cx, top - 0.005, f"{float(pa[key][KEY[role]]):.0f} mm²", ha="center", va="center", fontsize=30, weight="bold")
    out = "66_plants_masks.png"
    for d in (M.F.FIG, M.F.SCR): fig.savefig(f"{d}/{out}", dpi=100)
    print("wrote", out)


if __name__ == "__main__":
    main()
