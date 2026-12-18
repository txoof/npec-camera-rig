"""Figures for the tray tag comparison (#668 output A/B). Reads tags/tag_compare.csv.

Usage: PYTHONPATH=<worktree>/src python tag_compare_figs.py
"""
import csv
import json
import math
import shutil
import sys
from pathlib import Path

import cv2
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Rectangle

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from palette import COLOR, ROLE_MARKER, ROLE_NAME  # noqa: E402

HOME = Path.home() / "temp.nobackup"
DATA = HOME / "npec-668-data/tags/tag_compare.csv"
FIGDIR = HERE.parent.parent / "docs/figures/66"
SCRATCH = HOME / "scratch/668-iphonotype"
APP = HOME / "444-reprocess-app"
HELIOS = HOME / "helios-658/export/ME_2026_000_Wout/RGB2/Measurement"
CAL_MM, CAL_MM2 = 39.95, 1596.0
CENTRE = (4576.0, 3472.0)
BAND_MM = 0.1
DATES = [("2026-11-06", "6 Nov"), ("2026-11-12", "12 Nov")]
RIGC, HELC, CALC = COLOR["pixel_forest"], COLOR["exg_helios"], COLOR["calliper"]
HELO = COLOR["exg_helios_original"]
ROLEC = {"before": RIGC, "helios": HELC, "after": RIGC}
LAB = {"before": "Rig, before Helios", "helios": "Helios, corrected image", "after": "Rig, after Helios"}

rows = list(csv.DictReader(open(DATA)))
for r in rows:
    r["tray"] = int(r["tray"])
    for k in ("side_mm", "area_mm2", "area_err_pct", "side_err_mm", "table_x_mm", "table_y_mm",
              "r_from_centre_px", "repeat_sd", "repeat_sd_side_mm", "px_per_mm", "tag_px_per_mm"):
        r[k] = float(r[k]) if r[k] != "" else None


def get(tray, date, role, variant=None):
    for r in rows:
        if (r["tray"], r["date"], r["role"]) == (tray, date, role) and (variant is None or r["image_variant"] == variant):
            return r


def save(fig, name):
    FIGDIR.mkdir(parents=True, exist_ok=True)
    SCRATCH.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGDIR / name, dpi=110, bbox_inches="tight")
    shutil.copy(FIGDIR / name, SCRATCH / name)
    plt.close(fig)
    print("wrote", name)


def key_handles():
    return [Line2D([], [], marker=ROLE_MARKER[k], color=ROLEC[k], markerfacecolor=ROLEC[k], linestyle="none",
                   markersize=8, label=LAB[k]) for k in ("before", "helios", "after")]


# ---- 1. table map ----
from matplotlib import cm, colors  # noqa: E402
NORM = colors.Normalize(-4, 4)
CMAP = plt.get_cmap("RdBu_r")


def table_tools(cal):
    """px -> table mm for one calibration (same construction as tag_compare.py)."""
    from npec_rig.calibration import build_table_frame
    from npec_rig.calibration_store import load_calibration
    art = load_calibration(APP / "calibration" / f"{cal}.json")
    tf = build_table_frame(art.corner_baseline)
    sw, sh = float(rows[0]["table_span_w_mm"]), float(rows[0]["table_span_h_mm"])
    return lambda x, y: (tf.to_fraction(x, y)[0] * sw, tf.to_fraction(x, y)[1] * sh)


def fig_map(date, dlab, fname):
    import sqlite3
    db = sqlite3.connect(f"file:{APP / 'rig.db'}?mode=ro", uri=True)
    bracket = json.loads((HERE.parent / "round3-helios/bracket.json").read_text())
    for x in bracket:
        a = next(r for r in csv.DictReader(open(HOME / "npec-668-data/after_photos.csv")) if r["date"] == x["date"])
        x["after_path"], x["after_at"], x["after_id"] = a["photo_path"], a["time_utc"], int(a["capture_id"])
    cache = json.loads((HOME / "npec-668-data/tags/detections_cache.json").read_text())
    to_mm = table_tools(rows[0]["calibration"] or next(r["calibration"] for r in rows if r["calibration"]))
    sw, sh = float(rows[0]["table_span_w_mm"]), float(rows[0]["table_span_h_mm"])
    afters = sorted({x["after_path"] for x in bracket if x["date"] == date})
    ncol = 1 + len(afters) + 1
    fig = plt.figure(figsize=(8.2 * (ncol - 1) + 3.2, 10.5))
    gs = fig.add_gridspec(1, ncol, width_ratios=[5.6] * (ncol - 1) + [1.6], wspace=0.22, left=0.04, right=0.995, top=0.82, bottom=0.2)
    for k in (0,):
        panels = [("before", None)]
        for p in sorted({x["after_path"] for x in bracket if x["date"] == date}):
            panels.append(("after", p))
        for j, (role, only) in enumerate(panels):
            ax = fig.add_subplot(gs[k, j])
            ax.add_patch(Rectangle((0, 0), sw, sh, fill=False, ec="#444444", lw=1.8))
            for t in range(1, 8):
                r = get(t, date, role)
                bk = next(x for x in bracket if x["date"] == date and x["tray_tag"] == t)
                if only and bk["after_path"] != only:
                    continue
                cap, path = bk[f"{role}_id"], bk[f"{role}_path"]
                outline = db.execute("select outline from tray_reading where capture_id=? and tray_id=?", (cap, t)).fetchone()[0]
                q = np.array([to_mm(*p) for p in json.loads(outline)])
                ax.add_patch(plt.Polygon(q, fill=False, ec="#555555", lw=1.3))
                for f in (1, 2, 3):
                    ax.plot(*zip(q[0] + (q[1] - q[0]) * f / 4, q[3] + (q[2] - q[3]) * f / 4), color="#cccccc", lw=0.6, zorder=1)
                for f in (1, 2, 3, 4):
                    ax.plot(*zip(q[0] + (q[3] - q[0]) * f / 5, q[1] + (q[2] - q[1]) * f / 5), color="#cccccc", lw=0.6, zorder=1)
                corners = np.array([to_mm(*c) for c in cache[path][str(t)]])
                ax.add_patch(plt.Polygon(corners, fc=CMAP(NORM(r["area_err_pct"])), ec="black", lw=1.4, zorder=3))
                mid = q.mean(axis=0)
                ax.text(mid[0], mid[1] - 22, f"tray {t}", ha="center", va="bottom", fontsize=19, fontweight="bold", zorder=5,
                        bbox=dict(fc="white", ec="none", alpha=0.75, pad=1.5))
                ax.text(mid[0], mid[1] - 6, f"{r['area_err_pct']:+.1f} %", ha="center", va="top", fontsize=19, zorder=5,
                        bbox=dict(fc="white", ec="none", alpha=0.75, pad=1.5))
            ax.set_xlim(-60, sw + 60)
            ax.set_ylim(sh + 60, -60)
            ax.set_aspect("equal")
            ax.set_xlabel("position across the chamber table, mm (left to right in the rig photo)", fontsize=9)
            ax.set_ylabel("position down the chamber table, mm", fontsize=9)
            if role == "before":
                tt = sorted({x["before_at"][11:16] for x in bracket if x["date"] == date})
                ax.set_title(f"{dlab} 2026: rig photo BEFORE Helios\n(photo{'s' if len(tt) > 1 else ''} {' and '.join(tt)} UTC)", fontsize=15)
            else:
                at = next(x["after_at"][11:16] for x in bracket if x["after_path"] == only)
                ax.set_title(f"{dlab} 2026: rig photo AFTER Helios\n(photo {at} UTC: all 7 trays back, none moving)", fontsize=14)
        hx = fig.add_subplot(gs[k, ncol - 1])
        hx.axvline(0, color=CALC, lw=1.2)
        for t in range(1, 8):
            h, ho = get(t, date, "helios", "FishEyeCorrected"), get(t, date, "helios", "Original")
            hx.plot(ho["area_err_pct"], t, marker="D", ms=7, color=HELO, ls="none")
            hx.plot(h["area_err_pct"], t, marker="D", ms=9, color=HELC, ls="none")
        hx.set_ylim(7.6, 0.4)
        hx.set_xlim(-5.5, 1.5)
        hx.set_yticks(range(1, 8))
        hx.set_yticklabels([f"tray {t}" for t in range(1, 8)], fontsize=13)
        hx.set_xlabel("area error, %")
        hx.set_title(f"{dlab}: Helios\n(no table position)", fontsize=14)
        hx.grid(axis="x", alpha=0.3)
    cax = fig.add_axes([0.3, 0.1, 0.4, 0.025])
    cb = fig.colorbar(cm.ScalarMappable(norm=NORM, cmap=CMAP), cax=cax, orientation="horizontal")
    cb.set_label("rig tag area error against callipers (1,596 mm\u00b2), %: blue = reads small, red = reads large", fontsize=12)
    handles = [Rectangle((0, 0), 1, 1, fc="none", ec="#555555", label="tray outline on the table (faint lines: its 4 x 5 cells); coloured square = its tag"),
               Line2D([], [], marker="D", color=HELC, ls="none", ms=9, label="Helios, corrected image"),
               Line2D([], [], marker="D", color=HELO, ls="none", ms=7, label="Helios, uncorrected (fisheye) image")]
    fig.legend(handles=handles, loc="lower center", ncol=3, fontsize=12, frameon=False, bbox_to_anchor=(0.5, 0.0))
    fig.suptitle(f"{dlab} 2026: the same printed tray tag (callipers 39.95 mm, 1,596 mm\u00b2), chamber rig by tray position on the table, and Helios",
                 fontsize=16, y=0.97)
    save(fig, fname)


# ---- 2. before -> Helios -> after ----
def fig_bha():
    fig, axes = plt.subplots(1, 2, figsize=(16, 9), sharey=True)
    for ax, (date, dlab) in zip(axes, DATES):
        ax.axhspan(CAL_MM - BAND_MM, CAL_MM + BAND_MM, color=CALC, alpha=0.18, lw=0)
        ax.axhline(CAL_MM, color=CALC, lw=1.5)
        for t in range(1, 8):
            xs = {"before": t * 4 - 1, "helios": t * 4, "after": t * 4 + 1}
            b, h, ho, a = (get(t, date, "before"), get(t, date, "helios", "FishEyeCorrected"),
                           get(t, date, "helios", "Original"), get(t, date, "after"))
            ax.plot([xs["before"], xs["helios"], xs["after"]], [b["side_mm"], h["side_mm"], a["side_mm"]], color="#bbbbbb", lw=1, zorder=1)
            for role, r in (("before", b), ("after", a)):
                ax.errorbar(xs[role], r["side_mm"], yerr=r["repeat_sd_side_mm"], color=RIGC, marker=ROLE_MARKER[role], ms=11,
                            capsize=3, lw=1.5, zorder=3)
                if r["r_from_centre_px"] < 1000:
                    ax.plot(xs[role], r["side_mm"], marker="o", ms=22, mfc="none", mec="black", mew=2, ls="none", zorder=4)
            ax.plot(xs["helios"], h["side_mm"], marker="D", ms=11, color=HELC, ls="none", zorder=3)
            ax.plot(xs["helios"], ho["side_mm"], marker="D", ms=10, color=HELO, ls="none", zorder=2)
        ax.set_xticks([t * 4 for t in range(1, 8)])
        ax.set_xticklabels([f"tray {t}" for t in range(1, 8)], fontsize=13)
        ax.tick_params(axis="y", labelsize=12)
        ax.set_title(f"{dlab} 2026", fontsize=15)
        ax.grid(axis="y", alpha=0.3)
        ax.set_ylim(38.85, 40.55)
    axes[0].set_ylabel("tag side length, mm (callipers 39.95 mm)", fontsize=13)
    handles = key_handles() + [
        Line2D([], [], marker="D", color=HELO, ls="none", ms=10, label="Helios, uncorrected (fisheye) image"),
        Line2D([], [], color=CALC, lw=1.5, label="callipers: 39.95 mm"),
        Patch(color=CALC, alpha=0.18, label="calliper reading \u00b10.1 mm"),
        Line2D([], [], color=RIGC, marker="|", ls="none", ms=12, label="rig: \u00b11 standard deviation of repeat photos"),
        Line2D([], [], marker="o", mfc="none", mec="black", mew=2, ls="none", ms=16,
               label="tag near the middle of the rig photo: reads short (see table map)")]
    fig.legend(handles=handles, loc="lower center", ncol=3, fontsize=11.5, frameon=False, bbox_to_anchor=(0.5, 0.0))
    fig.suptitle("Helios reads the tag about 0.5 mm short every time; the rig reads short only near the middle of its photo", fontsize=17, y=0.97)
    fig.subplots_adjust(left=0.06, right=0.99, top=0.88, bottom=0.2, wspace=0.05)
    fig.savefig(FIGDIR / "66_tag_before_helios_after.png", dpi=120)
    shutil.copy(FIGDIR / "66_tag_before_helios_after.png", SCRATCH / "66_tag_before_helios_after.png")
    plt.close(fig)
    print("wrote 66_tag_before_helios_after.png")


# ---- 3. error vs distance from centre ----
def fig_centre():
    DARK, LIGHT = "#d62728", "#f0a0a0"
    shade = {"2026-11-06": DARK, "2026-11-12": LIGHT}
    fig, ax = plt.subplots(figsize=(16, 9))
    ax.axhline(0, color=CALC, lw=1.5)
    sd = np.mean([100 * r["repeat_sd"] / CAL_MM2 for r in rows if r["role"] == "before" and r["repeat_sd"]])
    ax.axhspan(-sd, sd, color=RIGC, alpha=0.12, lw=0)
    ax.set_xlim(0, 3700)
    ax.set_ylim(-4.6, 3.3)
    pts = []
    for date, dlab in DATES:
        for role in ("before", "after"):
            for t in range(1, 8):
                p = get(t, date, role)
                pts.append((p["r_from_centre_px"], p["area_err_pct"], f"tray {t}, {dlab}", role, date))
                ax.plot(p["r_from_centre_px"], p["area_err_pct"], marker=ROLE_MARKER[role], ms=13, color=shade[date],
                        mec="#7a1010", mew=1, ls="none", zorder=3)
    ax.set_xlabel("distance of the tag from the centre of the rig photo, pixels (photo is 9,152 x 6,944)", fontsize=13)
    ax.set_ylabel("tag area error against callipers, %", fontsize=13)
    ax.tick_params(labelsize=12)
    ax.grid(alpha=0.3)
    fig.subplots_adjust(left=0.07, right=0.985, top=0.86, bottom=0.2)
    fig.canvas.draw()
    rend = fig.canvas.get_renderer()
    marks = []
    for x, y, *_ in pts:
        c = ax.transData.transform((x, y))
        marks.append((c[0] - 12, c[1] - 12, c[0] + 12, c[1] + 12))
    axbb = ax.get_window_extent()
    placed = []

    def hit(bx, others):
        return any(not (bx[2] < o[0] or bx[0] > o[2] or bx[3] < o[1] or bx[1] > o[3]) for o in others)

    order = sorted(range(len(pts)), key=lambda i: pts[i][0])
    for i in order:
        x, y, text = pts[i][:3]
        c = ax.transData.transform((x, y))
        t = ax.annotate(text, (x, y), fontsize=10)
        bb = t.get_window_extent(rend)
        t.remove()
        w, h = bb.width + 6, bb.height + 6
        best = None
        for dist in (40, 55, 75, 100, 130, 165, 205, 250, 300):
            for ang in (90, 270, 0, 180, 45, 135, 225, 315, 60, 120, 240, 300, 20, 160, 200, 340):
                dx, dy = dist * math.cos(math.radians(ang)), dist * math.sin(math.radians(ang))
                bx = (c[0] + dx - w / 2, c[1] + dy - h / 2, c[0] + dx + w / 2, c[1] + dy + h / 2)
                if bx[0] < axbb.x0 or bx[2] > axbb.x1 or bx[1] < axbb.y0 or bx[3] > axbb.y1:
                    continue
                if not hit(bx, placed + marks):
                    best = (dx, dy, bx)
                    break
            if best:
                break
        if best is None:
            print("WARNING not placed", text)
            best = (0, 30, (c[0] - w / 2, c[1] + 30 - h / 2, c[0] + w / 2, c[1] + 30 + h / 2))
        placed.append(best[2])
        ax.annotate(text, (x, y), xytext=(best[0], best[1]), textcoords="offset pixels", fontsize=10, ha="center", va="center",
                    bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#888888", lw=0.6),
                    arrowprops=dict(arrowstyle="-", color="#888888", lw=0.7, shrinkA=0, shrinkB=7), zorder=2)
    handles = [Line2D([], [], marker="o", color=DARK, mec="#7a1010", ls="none", ms=12, label="photo before Helios, 6 Nov (dark red)"),
               Line2D([], [], marker="s", color=DARK, mec="#7a1010", ls="none", ms=12, label="photo after Helios, 6 Nov (dark red)"),
               Line2D([], [], marker="o", color=LIGHT, mec="#7a1010", ls="none", ms=12, label="photo before Helios, 12 Nov (light red)"),
               Line2D([], [], marker="s", color=LIGHT, mec="#7a1010", ls="none", ms=12, label="photo after Helios, 12 Nov (light red)"),
               Line2D([], [], color=CALC, lw=1.5, label="callipers: 0 % error"),
               Patch(color=RIGC, alpha=0.12, label="\u00b11 standard deviation of repeat photos of one tag (0.17 %)")]
    fig.legend(handles=handles, loc="lower center", ncol=3, fontsize=11.5, frameon=False, bbox_to_anchor=(0.5, 0.0))
    fig.suptitle("The rig reads the printed tag about 3.5 % small near the photo centre and close to right away from it",
                 fontsize=18, y=0.965)
    ax.set_title("Tray tag area against callipers, chamber rig, 7 trays x before and after Helios x 2 dates (28 readings)", fontsize=12)
    FIGDIR.mkdir(parents=True, exist_ok=True)
    SCRATCH.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGDIR / "66_tag_error_vs_centre.png", dpi=120)
    shutil.copy(FIGDIR / "66_tag_error_vs_centre.png", SCRATCH / "66_tag_error_vs_centre.png")
    plt.close(fig)
    print("wrote 66_tag_error_vs_centre.png")


# ---- 4. crops ----
PXMM = 6.0
OUTMM = 100
TAGPOS = (30, 70)  # tag centre from the crop's top-left, mm: tag bottom-left


def crop(img, corners, px_per_mm_native):
    c = np.asarray(corners, float)
    centre = c.mean(axis=0)
    up = (c[0] + c[1]) / 2 - centre  # tag top edge midpoint
    ang = math.degrees(math.atan2(up[0], -up[1]))  # clockwise from image up
    ang = round(ang / 90) * 90  # whole turns only: any small tray tilt stays visible
    scale = PXMM / px_per_mm_native
    src = img
    if scale < 1:
        src = cv2.resize(img, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
        centre = centre * scale
        scale = 1.0
    M = cv2.getRotationMatrix2D((float(centre[0]), float(centre[1])), ang, scale)
    M[0, 2] += TAGPOS[0] * PXMM - centre[0]
    M[1, 2] += TAGPOS[1] * PXMM - centre[1]
    n = int(OUTMM * PXMM)
    return cv2.warpAffine(src, M, (n, n), flags=cv2.INTER_LINEAR, borderValue=(255, 255, 255)), ang


def fig_crops():
    import sqlite3
    from matplotlib.patches import Polygon
    db = sqlite3.connect(f"file:{APP / 'rig.db'}?mode=ro", uri=True)
    cache = json.loads((HOME / "npec-668-data/tags/detections_cache.json").read_text())
    bracket = json.loads((HERE.parent / "round3-helios/bracket.json").read_text())
    after = {r["date"]: r for r in csv.DictReader(open(HOME / "npec-668-data/after_photos.csv"))}
    to_mm = table_tools(next(r["calibration"] for r in rows if r["calibration"]))
    sw, sh = float(rows[0]["table_span_w_mm"]), float(rows[0]["table_span_h_mm"])
    centre_mm = to_mm(*CENTRE)
    T = 4
    fig = plt.figure(figsize=(16, 9))
    gs = fig.add_gridspec(4, 3, height_ratios=[4.6, 1.5, 4.6, 1.5], hspace=0.3, wspace=0.0, left=0.0, right=1.0, top=0.86, bottom=0.035)
    for k, (date, dlab) in enumerate(DATES):
        for j, role in enumerate(("before", "helios", "after")):
            ax = fig.add_subplot(gs[2 * k, j])
            ax.axis("off")
            if role == "helios":
                h = get(T, date, "helios", "FishEyeCorrected")
                sc = next(r for r in csv.DictReader(open(HOME / "npec-668-data/s1/helios_scale.csv"))
                          if r["tray_tag"] == str(T) and r["date"] == date and r["image_variant"] == "FishEyeCorrected")
                f = next(HELIOS.glob(f"*{date}*Tray_{2687 + T}_RGB2_FishEyeCorrected.png"))
                img = cv2.imread(str(f))
                corners = [list(map(float, p.split(","))) for p in sc["corners"].split(";")]
                ppm = float(sc["tag_side_px"]) / CAL_MM
                title = f"Helios\n{ppm:.2f} px/mm, area error {h['area_err_pct']:+.1f} %".replace("-", "\u2212")
            else:
                r = get(T, date, role)
                img = cv2.imread(str(APP / (r["photo"] + ".jpg")))
                corners = cache[r["photo"]][str(T)]
                ppm = r["tag_px_per_mm"]
                title = f"rig {role} Helios\n{ppm:.2f} px/mm, area error {r['area_err_pct']:+.1f} %".replace("-", "\u2212")
            out, ang = crop(img, corners, ppm)
            print(date, role, "turn", ang, f"{ppm:.2f}")
            ax.imshow(cv2.cvtColor(out, cv2.COLOR_BGR2RGB))
            ax.set_title(f"{dlab}: {title}", fontsize=15, fontweight="bold", pad=6)
            n = out.shape[0]
            ax.plot([n - 20 - 20 * PXMM, n - 20], [n - 25, n - 25], color="#ffd400", lw=4)
            ax.text(n - 20 - 10 * PXMM, n - 38, "20 mm", color="#ffd400", ha="center", fontsize=10, bbox=dict(fc="black", ec="none", alpha=0.5, pad=1))
            ax.set_xlim(0, n); ax.set_ylim(n, 0)
            dx = fig.add_subplot(gs[2 * k + 1, j])
            if role == "helios":
                dx.axis("off")
                dx.text(0.5, 0.5, "Helios scanner:\nevery tray at the same spot", ha="center", va="center", fontsize=15, transform=dx.transAxes)
                continue
            dx.set_aspect("equal")
            dx.add_patch(Rectangle((0, 0), sw, sh, fill=False, ec="#444444", lw=1.2))
            for t in range(1, 8):
                bk = next(x for x in bracket if x["date"] == date and x["tray_tag"] == t)
                cap = bk["before_id"] if role == "before" else int(after[date]["capture_id"])
                o = db.execute("select outline from tray_reading where capture_id=? and tray_id=?", (cap, t)).fetchone()
                if o is None:
                    continue
                q = np.array([to_mm(*p) for p in json.loads(o[0])])
                dx.add_patch(Polygon(q, fc="#555555" if t == T else "#e4e4e4", ec="#aaaaaa", lw=0.6))
            dx.plot(*centre_mm, marker="o", color=RIGC, ms=7, mec="black")
            dx.set_xlim(-30, sw + 30); dx.set_ylim(sh + 30, -30)
            dx.set_xticks([]); dx.set_yticks([])
            for sp in dx.spines.values():
                sp.set_visible(False)
    fig.text(0.5, 0.008, "Small diagrams: the chamber table seen from above in that rig photo. Dark grey = tray 4, light grey = the other trays, red dot = centre of the rig photo. Crops: whole turns only, tag at lower left.", ha="center", fontsize=11.5)
    fig.suptitle(CROPS_TITLE, fontsize=16, y=0.985)
    fig.savefig(FIGDIR / "66_tag_crops.png", dpi=120)
    shutil.copy(FIGDIR / "66_tag_crops.png", SCRATCH / "66_tag_crops.png")
    plt.close(fig)
    print("wrote 66_tag_crops.png")


CROPS_TITLE = ("Tray 4's tag reads 3.5 % small near the middle of the rig photo (6 Nov, after) and within 0.6 % further out;\n"
               "the crop near the middle looks no softer than the ones further out. Helios has twice the pixels per mm (9.5 against 4.9).")


if __name__ == "__main__":
    fig_map("2026-11-06", "6 Nov", "66_tag_table_map_6nov.png")
    fig_map("2026-11-12", "12 Nov", "66_tag_table_map_12nov.png")
    fig_bha()
    fig_centre()
    fig_crops()
