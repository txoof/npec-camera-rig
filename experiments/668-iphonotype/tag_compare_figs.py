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
    fig, axes = plt.subplots(2, 2, figsize=(17, 9), sharey="row")
    for j, (date, dlab) in enumerate(DATES):
        for i, (what, unit, cal, band) in enumerate((("area_mm2", "tag area, mm\u00b2", CAL_MM2, 2 * CAL_MM * BAND_MM),
                                                     ("side_mm", "tag side length, mm", CAL_MM, BAND_MM))):
            ax = axes[i, j]
            ax.axhspan(cal - band, cal + band, color=CALC, alpha=0.18, lw=0)
            ax.axhline(cal, color=CALC, lw=1.2)
            for t in range(1, 8):
                xs = {"before": t * 4 - 1, "helios": t * 4, "after": t * 4 + 1}
                b, h, ho, a = (get(t, date, "before"), get(t, date, "helios", "FishEyeCorrected"),
                               get(t, date, "helios", "Original"), get(t, date, "after"))
                ax.plot([xs["before"], xs["helios"], xs["after"]], [b[what], h[what], a[what]], color="#bbbbbb", lw=1, zorder=1)
                for role, r in (("before", b), ("after", a)):
                    sd = r["repeat_sd"] if what == "area_mm2" else r["repeat_sd_side_mm"]
                    ax.errorbar(xs[role], r[what], yerr=sd, color=RIGC, marker=ROLE_MARKER[role], ms=8, capsize=3, lw=1.2,
                                zorder=3)
                ax.plot(xs["helios"], h[what], marker="D", ms=7, color=HELC, ls="none", zorder=3)
                ax.plot(xs["helios"] + 0.0, ho[what], marker="D", ms=6, color=HELO, ls="none", zorder=2)
                ax.text(t * 4, ax.get_ylim()[0], "", ha="center")
            ax.set_xticks([t * 4 for t in range(1, 8)])
            ax.set_xticklabels([f"tray {t}" for t in range(1, 8)])
            ax.set_ylabel(unit)
            ax.set_title(f"{dlab} 2026: {unit.split(',')[0]} of the same tag, before Helios, in Helios, after Helios", fontsize=10.5)
            ax.grid(axis="y", alpha=0.3)
    handles = key_handles() + [
        Line2D([], [], marker="D", color=HELO, ls="none", ms=7, label="Helios, uncorrected (fisheye) image"),
        Line2D([], [], color=CALC, lw=1.2, label="callipers: 39.95 mm, 1,596 mm\u00b2"),
        Patch(color=CALC, alpha=0.18, label="calliper reading \u00b10.1 mm"),
        Line2D([], [], color=RIGC, marker="|", ls="none", ms=10, label="rig: \u00b11 standard deviation of repeat photos (30 min before the before photo)")]
    fig.legend(handles=handles, loc="lower center", ncol=3, fontsize=9, frameon=False, bbox_to_anchor=(0.5, -0.06))
    fig.suptitle("Tray tag size, left to right: rig before Helios, Helios, rig after Helios (each instrument's own scale)", fontsize=13)
    fig.tight_layout()
    save(fig, "66_tag_before_helios_after.png")


# ---- 3. error vs distance from centre ----
def fig_centre():
    fig, axes = plt.subplots(1, 2, figsize=(15, 6.2), sharey=True)
    sds = [100 * r["repeat_sd"] / CAL_MM2 for r in rows if r["role"] == "before" and r["repeat_sd"]]
    for ax, (date, dlab) in zip(axes, DATES):
        ax.axhline(0, color=CALC, lw=1.2)
        ax.axhspan(-np.mean(sds), np.mean(sds), color=RIGC, alpha=0.12, lw=0)
        for role in ("before", "after"):
            pts = [get(t, date, role) for t in range(1, 8)]
            ax.plot([p["r_from_centre_px"] for p in pts], [p["area_err_pct"] for p in pts], marker=ROLE_MARKER[role],
                    ms=9, color=RIGC, ls="none")
            for t, p in zip(range(1, 8), pts):
                ax.annotate(f"tray {t}", (p["r_from_centre_px"], p["area_err_pct"]), textcoords="offset points",
                            xytext=(6, 4), fontsize=8, color="#444444")
        ax.set_xlabel("distance of the tag from the centre of the rig photo, pixels (photo is 9,152 x 6,944)")
        ax.set_title(f"{dlab} 2026", fontsize=11)
        ax.grid(alpha=0.3)
    axes[0].set_ylabel("tag area error against callipers, %")
    handles = [Line2D([], [], marker="o", color=RIGC, ls="none", label="Rig, before Helios"),
               Line2D([], [], marker="s", color=RIGC, ls="none", label="Rig, after Helios"),
               Line2D([], [], color=CALC, lw=1.2, label="callipers: 0 % error"),
               Patch(color=RIGC, alpha=0.12, label="\u00b11 standard deviation of rig repeat photos (mean over trays)")]
    axes[1].legend(handles=handles, fontsize=9, loc="lower right")
    fig.suptitle("Chamber rig: tray tag area error against distance from the photo centre (7 tags per marker; rig's own calibration scale)",
                 fontsize=12)
    fig.tight_layout()
    save(fig, "66_tag_error_vs_centre.png")


# ---- 4. crops ----
PXMM = 6.0
OUTMM = 100
TAGPOS = (30, 70)  # tag centre from the crop's top-left, mm: tag bottom-left


def crop(img, corners, px_per_mm_native):
    c = np.asarray(corners, float)
    centre = c.mean(axis=0)
    up = (c[0] + c[1]) / 2 - centre  # tag top edge midpoint
    ang = math.degrees(math.atan2(up[0], -up[1]))  # clockwise from image up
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
    return cv2.warpAffine(src, M, (n, n), flags=cv2.INTER_LINEAR, borderValue=(255, 255, 255))


def fig_crops():
    cache = json.loads((HOME / "npec-668-data/tags/detections_cache.json").read_text())
    date = "2026-11-12"
    trays = sorted(range(1, 8), key=lambda t: get(t, date, "before")["r_from_centre_px"])
    pick = [trays[0], trays[3], trays[-1]]
    fig, axes = plt.subplots(3, 3, figsize=(12.5, 12.8))
    for i, t in enumerate(pick):
        for j, role in enumerate(("before", "helios", "after")):
            ax = axes[i, j]
            ax.axis("off")
            if role == "helios":
                h = get(t, date, "helios", "FishEyeCorrected")
                sc = next(r for r in csv.DictReader(open(HOME / "npec-668-data/s1/helios_scale.csv"))
                          if r["tray_tag"] == str(t) and r["date"] == date and r["image_variant"] == "FishEyeCorrected")
                n = 2687 + t
                f = next(HELIOS.glob(f"*{date}*Tray_{n}_RGB2_FishEyeCorrected.png"))
                img = cv2.imread(str(f))
                corners = [list(map(float, p.split(","))) for p in sc["corners"].split(";")]
                ppm = float(sc["tag_side_px"]) / CAL_MM
                title = f"Helios: {ppm:.2f} px/mm"
            else:
                r = get(t, date, role)
                img = cv2.imread(str(APP / (r["photo"] + ".jpg")))
                corners = cache[r["photo"]][str(t)]
                ppm = r["tag_px_per_mm"]
                title = f"Rig {'before' if role == 'before' else 'after'} Helios: {ppm:.2f} px/mm"
            out = crop(img, corners, ppm)
            ax.imshow(cv2.cvtColor(out, cv2.COLOR_BGR2RGB))
            ax.set_title(f"tray {t}, 12 Nov\n{title}", fontsize=10)
            # 20 mm scale bar
            n = out.shape[0]
            ax.plot([n - 20 - 20 * PXMM, n - 20], [n - 25, n - 25], color="#ffd400", lw=4)
            ax.text(n - 20 - 10 * PXMM, n - 38, "20 mm", color="#ffd400", ha="center", fontsize=9,
                    bbox=dict(fc="black", ec="none", alpha=0.5, pad=1))
            ax.set_xlim(0, n); ax.set_ylim(n, 0)
    fig.suptitle("The same printed tag at the same size (100 mm square, shown at 6 px/mm), rig and Helios, tag bottom-left\n"
                 "rows: tag nearest the rig photo centre, middle, farthest; px/mm is the tag's own pixels per calliper mm (39.95 mm)",
                 fontsize=12)
    fig.tight_layout()
    save(fig, "66_tag_crops.png")


if __name__ == "__main__":
    fig_map("2026-11-06", "6 Nov", "66_tag_table_map_6nov.png")
    fig_map("2026-11-12", "12 Nov", "66_tag_table_map_12nov.png")
    fig_bha()
    fig_centre()
    fig_crops()
