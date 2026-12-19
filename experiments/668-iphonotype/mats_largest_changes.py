"""66_mats_largest_changes.png: the 5 plant cells with the lowest before-after mat IoU; rig before | Helios | rig after,
same orientation (plant_change_slides.Slides.three turns by quarter turns, never mirrored, so A1 is in one corner).
Mat outline (hue rule of flag_mats.py) on the two rig panels only. Run with figenv python."""
import os, sys, csv, shutil
import numpy as np, cv2
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import plant_change_sheet as M
import plant_change_slides as S
OUT = os.path.expanduser("~/temp.nobackup/npec-668-data/mats")
LAB = {"before": "rig, before the trip", "helios": "Helios", "after": "rig, after the trip"}
HUE = (95, 125); SAT_MIN = 90; VAL_MIN = 50; CLOSE = 9


def mat_mask(rgb):
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    m = cv2.inRange(hsv, (HUE[0], SAT_MIN, VAL_MIN), (HUE[1], 255, 255))
    return cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (CLOSE, CLOSE)))


rows = [r for r in csv.DictReader(open(f"{OUT}/mat_flags.csv")) if r["kind"] == "move" and r["cell_content"] == "plant" and r["iou"] != ""]
rows.sort(key=lambda r: float(r["iou"])); rows = rows[:5]
P = S.Slides()
fig = plt.figure(figsize=(19.2, 10.8), dpi=100)
fig.text(0.5, 0.965, "Largest blue-mat changes over the trip: five cells", ha="center", va="center", fontsize=34, weight="bold")
for j, role in enumerate(("before", "helios", "after")):
    fig.text(0.17 + 0.27 * j + 0.135 + 0.0, 0.915, LAB[role], ha="center", va="center", fontsize=20, weight="bold")
ph = 0.165; side = ph * 10.8 / 19.2
for i, r in enumerate(rows):
    key = (r["date"], r["tray"], r["cell"]); th = P.three(*key, S=420); top = 0.9 - i * 0.176
    fig.text(0.012, top - ph / 2, f"Tray {r['tray']}, cell {r['cell']}, {M.DATE[r['date']]}\nmat overlap {float(r['iou']):.2f}", ha="left", va="center", fontsize=20, weight="bold")
    for j, role in enumerate(("before", "helios", "after")):
        cx = 0.17 + 0.27 * j + 0.135
        ax = fig.add_axes([cx - side / 2, top - ph, side, ph]); img, msk, sqm = th[role]
        ax.imshow(img); ax.axis("off")
        if role != "helios":
            mm = (mat_mask(img) > 0) & (sqm > 0)
            inner = cv2.erode(sqm.astype(np.uint8), np.ones((15, 15), np.uint8)) > 0   # hide the cell-edge line itself
            for cnt in cv2.findContours(mm.astype(np.uint8), cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)[0]:
                if cv2.contourArea(cnt) < 150: continue
                xy = cnt[:, 0, :].astype(float); keep = inner[cnt[:, 0, 1], cnt[:, 0, 0]]
                xy[~keep] = np.nan
                ax.plot(xy[:, 0], xy[:, 1], color="#ffd400", lw=1.4)
fig.text(0.5, 0.002, "Yellow line = edge of the blue mat inside the cell opening (rig panels only). Each cell turned in quarter turns so tray cell A1 is in the same corner in all three; never mirrored.", ha="center", va="bottom", fontsize=13)
out = "66_mats_largest_changes.png"
fig.savefig(f"{M.F.FIG}/{out}", dpi=100); shutil.copy(f"{M.F.FIG}/{out}", f"{M.F.SCR}/{out}")
print([(r["date"], r["tray"], r["cell"], r["iou"]) for r in rows])
