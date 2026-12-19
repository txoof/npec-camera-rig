"""#668 no-trip figures: 66_no_trip_compare.png, 66_no_trip_examples.png. figenv python, PYTHONPATH unset. Data: plants/no_trip.csv."""
import csv, os, sys, glob
import numpy as np, cv2
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import plant_change_sheet as M
import plant_change_slides as SL
import json, sqlite3
F = M.F; D = F.D
RC = F.RC
rows = list(csv.DictReader(open(f"{D}/no_trip.csv")))
DAYN = lambda d: f"{int(d[8:])} Nov"
SETS = [("2026-11-12", ["2026-11-12", "2026-11-11", "2026-11-10", "2026-11-09"]),
        ("2026-11-06", ["2026-11-06", "2026-11-07", "2026-11-08", "2026-11-09", "2026-11-05", "2026-11-04", "2026-11-03"])]


def vals(trip, day, key):
    return np.array([float(r[key]) for r in rows if r["trip_date"] == trip and r["day"] == day and r[key] != ""])


def compare():
    meas = [("shift_mm", "Plant centre moved (mm)"), ("iou", "Overlap of the two plant outlines (1 = same place)"), ("abs_r_pct", "Change in area unlike its tray (%, absolute)")]
    fig, axs = plt.subplots(1, 3, figsize=(19.2, 10.8), dpi=100)
    rng = np.random.default_rng(1)
    for ai, (key, lab) in enumerate(meas):
        ax = axs[ai]; x = 0; ticks = []; labs = []
        allv = np.concatenate([vals(t, d, key) for t, ds in SETS for d in ds]); ytop = np.percentile(allv, 99) * 1.1 if key != "iou" else 1.02
        for t, ds in SETS:
            for d in ds:
                v = vals(t, d, key); trip = d == t
                kind = "trip" if trip else ("mats" if (t == "2026-11-12" or d > "2026-11-06") else "bare")
                ax.plot(x + rng.uniform(-0.3, 0.3, len(v)), np.clip(v, None, ytop), "o", ms=3.5 if not trip else 4.5, color=RC if trip else "#888888", alpha=0.55 if not trip else 0.7, mec="none")
                m = float(np.median(v)); ax.plot([x - 0.4, x + 0.4], [m, m], color="k", lw=4)
                ax.text(x, ytop * (0.985 if x % 2 == 0 else 0.93) if key != "iou" else (1.0 if x % 2 == 0 else 0.95), f"{m:.2f}" if key == "iou" else f"{m:.1f}", ha="center", va="top", fontsize=11, weight="bold")
                ticks.append(x); labs.append(f"{DAYN(d)}\n" + ("TRIP" if trip else "no\ntrip") + ("\nbare" if kind == "bare" else ""))
                x += 1
            x += 0.8
        ax.set_xticks(ticks); ax.set_xticklabels(labs, fontsize=9); ax.set_ylim(0 if key != "iou" else 0, ytop + (0 if key == "iou" else 0))
        ax.set_title(lab, fontsize=15); ax.grid(axis="y", alpha=0.3)
        for tl, d in zip(ax.get_xticklabels(), [d for t, ds in SETS for d in ds]):
            pass
    ts = np.concatenate([vals(t, t, "shift_mm") for t, _ in SETS]); ns = np.concatenate([vals(t, d, "shift_mm") for t, ds in SETS for d in ds[1:]])
    ti = np.concatenate([vals(t, t, "iou") for t, _ in SETS]); ni = np.concatenate([vals(t, d, "iou") for t, ds in SETS for d in ds[1:]])
    fig.suptitle(f"On trip days plants moved a median {np.median(ts):.1f} mm and their outlines overlapped {100 * np.median(ti):.0f} %;\non days with no trip, over the same clock times, {np.median(ns):.1f} mm and {100 * np.median(ni):.0f} %", fontsize=21, weight="bold", y=0.985)
    fig.text(0.5, 0.012, "Each dot is one plant (about 120 per day, rig pixel forest, in the tray's own frame); black bar and number: median; red: trip day, grey: no trip. Left set in each panel: 12 Nov and the 3 days before it;\nright set: 6 Nov, 3 days after (mats), then 3 days before (bare soil, no mats yet). 12 Nov rig areas: model trained on these plants.", ha="center", fontsize=11)
    fig.subplots_adjust(top=0.88, bottom=0.17, left=0.04, right=0.99, wspace=0.12)
    for d in (F.FIG, F.SCR): fig.savefig(f"{d}/66_no_trip_compare.png", dpi=100)
    plt.close(fig); print("wrote compare", np.median(ts), np.median(ns), np.median(ti), np.median(ni))


def crop(P, cap, tray, cell, con):
    cells = {r[0]: np.array(json.loads(r[1]), float) for r in con.execute('select cell, corners from cell_reading where capture_id=? and tray_id=?', (cap, int(tray)))}; c = cells[cell]; ctr = c.mean(0); half = np.linalg.norm(c[0] - c[1]) * 0.65; S = 300
    a1 = cells["A1"].mean(0) - np.mean([x.mean(0) for x in cells.values()], axis=0); k = SL.quarter_k(a1)
    im, mk = P.rigimg(cap)
    s = 2 * half / S; m = np.array([[s, 0, ctr[0] - half], [0, s, ctr[1] - half]])
    img = cv2.warpAffine(im, m, (S, S), flags=cv2.INTER_AREA | cv2.WARP_INVERSE_MAP)
    msk = cv2.warpAffine(mk.astype(np.uint8), m, (S, S), flags=cv2.INTER_NEAREST | cv2.WARP_INVERSE_MAP) > 0
    sqm = np.zeros((S, S), np.uint8); cv2.fillPoly(sqm, [np.round((c - ctr) * S / (2 * half) + S / 2).astype(np.int32).reshape(-1, 1, 2)], 1)
    return tuple(np.ascontiguousarray(np.rot90(x, k)) for x in (img, msk, sqm))


def examples():
    pick = list(csv.DictReader(open(f"{D}/moved_examples.csv")))
    con = sqlite3.connect(f"file:{os.path.expanduser('~')}/temp.nobackup/444-reprocess-app/rig.db?mode=ro", uri=True); P = SL.Slides(); P.rig = {}
    byk = {(r["trip_date"], r["day"], r["tray_tag"], r["cell"]): r for r in rows}
    fig = plt.figure(figsize=(19.2, 10.8), dpi=100)
    fig.text(0.5, 0.965, "The same plants on a day with no trip: moved much less (six examples)", ha="center", va="center", fontsize=24, weight="bold")
    fig.text(0.5, 0.012, "12 Nov rig areas: model trained on these plants. Same clock times on both days; outlines magenta; A1 corner at top-left.", ha="center", va="bottom", fontsize=13)
    colw, rowh, top = 0.5, 0.288, 0.915
    pw = (colw - 0.03) / 4
    for i, c in enumerate(pick):
        gc, gr = i % 2, i // 2; x0 = gc * colw + 0.012; y0 = top - (gr + 1) * rowh
        nd = "2026-11-11" if c["date"] == "2026-11-12" else "2026-11-07"
        trip = byk[(c["date"], c["date"], c["tray_tag"], c["cell"])]; nt = byk[(c["date"], nd, c["tray_tag"], c["cell"])]
        panels = [(int(trip["before_id"]), "trip day, before"), (int(trip["after_id"]), "trip day, after"), (int(nt["before_id"]), f"{DAYN(nd)}, before"), (int(nt["after_id"]), f"{DAYN(nd)}, after")]
        for j, (cap, lab) in enumerate(panels):
            ax = fig.add_axes([x0 + j * pw, y0 + 0.07, pw * 0.96, rowh - 0.10])
            M.draw(ax, *crop(P, cap, c["tray_tag"], c["cell"], con), ""); ax.set_title(lab, fontsize=13, pad=3)
            if j == 1 or j == 3:
                pass
        fig.text(x0, y0 + 0.058, f"Tray {c['tray_tag']}, cell {c['cell']}, {DAYN(c['date'])}", fontsize=17, weight="bold", va="top")
        fig.text(x0, y0 + 0.028, f"moved {float(trip['shift_mm']):.1f} mm on the trip day, {float(nt['shift_mm']):.1f} mm on {DAYN(nd)}", fontsize=15, va="top")
        for k in list(P.rig):
            if k not in [p[0] for p in panels]: P.rig.pop(k)
    for d in (F.FIG, F.SCR): fig.savefig(f"{d}/66_no_trip_examples.png", dpi=100)
    plt.close(fig); print("wrote examples")


if __name__ == "__main__":
    compare(); examples()
