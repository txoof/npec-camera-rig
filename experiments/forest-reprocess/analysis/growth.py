"""Growth curves by soil group: grow from leaf cores (left) and pixel forest (right). Run: python -I growth.py"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker

FIG = OUT / "figs"
SER = OUT / "series"
FIG.mkdir(parents=True, exist_ok=True)
SER.mkdir(parents=True, exist_ok=True)
log = []


def P(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    log.append(s)


def sqrt_axis(ax, ymax, ticks):
    ax.set_yscale("function", functions=(lambda x: np.sqrt(np.clip(x, 0, None)), lambda x: x ** 2))
    ax.set_ylim(0, ymax)
    ax.set_yticks([t for t in ticks if t <= ymax])
    ax.grid(axis="y", color="#ddd", lw=0.7)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)


# ====================================================== experiment 18
T = pd.read_csv(REPO / "experiments/645-exp18-group-bias/data/treatment.csv")
T = T[T.Soil != "-"].rename(columns={"Tray_number": "tray_id", "Position": "cell"})[["tray_id", "cell", "Soil", "Nutrients", "Bacteria"]]
D0_18 = pd.Timestamp("2026-10-30", tz="UTC")
cut1 = pd.Timestamp("2026-11-16T14:29", tz="UTC")     # trays 1-3 removed
cut2 = pd.Timestamp("2026-11-23T10:11", tz="UTC")     # trays 4-7 handling starts


def load(exp):
    d = cells(exp)
    P(f"[{exp}] forest rows {len(d)}, photos {d.capture_id.nunique()}; rows with a grow area (plant cells, same photos) {int(d.grow_mm2.notna().sum())}")
    n0 = len(d)
    d = d[d.forest_mm2.notna() & d.grow_mm2.notna()]
    P(f"[{exp}] dropped for a missing area in either method: {n0 - len(d)}")
    cut = d.corner_outside == 1
    P(f"[{exp}] cell rows dropped, a corner outside the photo: {int(cut.sum())} "
      f"(cells {sorted(set(map(tuple, d.loc[cut, ['tray_id', 'cell']].drop_duplicates().values.tolist())))[:30]})")
    return d[~cut].drop(columns=["corner_outside", "taken_at_utc"])


d18 = load("exp18")
d18 = d18.merge(T, on=["tray_id", "cell"], how="left")
P("[exp18] cell rows with no treatment row (A1 tag cells, trays > 7, etc.): ", int(d18.Soil.isna().sum()),
  "cells:", sorted(set(map(tuple, d18.loc[d18.Soil.isna(), ["tray_id", "cell"]].drop_duplicates().values.tolist())))[:20])
d18 = d18[d18.Soil.notna()]
d18 = d18[(d18.t >= D0_18)]
gone = ((d18.tray_id <= 3) & (d18.t >= cut1)) | ((d18.tray_id >= 4) & (d18.t >= cut2))
P("[exp18] rows after harvest/handling cut (dropped):", int(gone.sum()))
d18 = d18[~gone]
P("[exp18] photos used:", d18.capture_id.nunique(), "cell rows:", len(d18), "last photo", d18.t.max())

EVENTS18 = [("2026-11-06T08:10", "Blue mats laid 6 Nov 08:10 UTC"),
            ("2026-11-16T14:29", "Trays 1-3 removed 16 Nov 14:29 UTC"),
            ("2026-11-23T10:11", "Trays 4-7 handled from 23 Nov 10:11 UTC")]


def dd(s, d0):
    return (pd.Timestamp(s, tz="UTC") - d0).total_seconds() / 86400


def curves(d, gcol, groups, d0, cols):
    out = {}
    for name, vcol in (("grow", "grow_mm2"), ("forest", "forest_mm2")):
        s = hourly(d, vcol, gcol, ["tray_id", "cell"], d0)
        out[name] = s
    ncell = d.groupby(gcol).apply(lambda g: g[["tray_id", "cell"]].drop_duplicates().shape[0])
    return out, ncell


def csv_series(out, tag):
    rows = []
    for name, s in out.items():
        x = s.rename(columns={"mean": "mean_mm2", "std": "std_mm2", "n": "n_cells"}).copy()
        x.insert(0, "method", {"grow": "grow from leaf cores", "forest": "pixel forest"}[name])
        rows.append(x)
    pd.concat(rows).round({"day": 4, "mean_mm2": 1, "std_mm2": 1}).to_csv(f"{SER}/{tag}_group_series.csv", index=False)


def two_panel(out, ncell, groups, col, ls, mk, d0, events, title, fname, xl, xmax, ticks, legend_title, label_fn=lambda g: g, band=True,
              figsize=(22, 8.5), ncol=2, dayfmt="Day of experiment"):
    ymax = max(float(np.nanmax(s["mean"] + s["std"].fillna(0))) for s in out.values()) * 1.05
    fig, axs = plt.subplots(1, 2, figsize=figsize, sharey=True)
    for ax, key, ttl in ((axs[0], "grow", "before: " + GROW_NAME), (axs[1], "forest", "after: " + FOREST_NAME)):
        s = out[key]
        for i, g in enumerate(groups):
            x = s[s[gcol_of[0]] == g].sort_values("hour")
            ok = x["std"].notna()
            ax.fill_between(x.day[ok], np.clip(x["mean"] - x["std"], 0, None)[ok], (x["mean"] + x["std"])[ok],
                            color=col[g], alpha=0.06, lw=0)
            ax.plot(x.day, x["mean"], color=col[g], ls=ls[g], lw=1.5, marker=mk[g], markevery=(i * 3 % 48, 48), ms=6, mfc="white",
                    label=f"{label_fn(g)} ({ncell[g]} cells)")
        sqrt_axis(ax, ymax, ticks)
        ax.set_xlim(0, xmax)
        ax.xaxis.set_major_locator(matplotlib.ticker.MultipleLocator(2 if xmax > 20 else 1))
        ax.set_title(ttl, loc="left", fontsize=11, fontweight="bold")
        ax.set_xlabel(xl)
        for t0, t1, lab in events:
            ax.axvspan(dd(t0, d0), dd(t1, d0), color="#555", alpha=0.35, lw=0)
            ax.axvline(dd(t0, d0), color="#333", ls="--", lw=0.8)
            ax.text(dd(t0, d0) - .08, .02, lab, rotation=90, va="bottom", ha="right", fontsize=7.5, transform=ax.get_xaxis_transform())
        ax.legend(title=legend_title, loc="upper left", ncol=ncol, fontsize=7.5, title_fontsize=7.5, frameon=False,
                  bbox_to_anchor=(0.0, 0.97))
    axs[0].set_ylabel("Cell plant area (mm$^2$, square-root scale)")
    fig.suptitle(title, fontsize=10, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    fig.savefig(f"{FIG}/{fname}", dpi=100)
    plt.close(fig)


# --- all soil plants
gcol_of = ["Soil"]
ev18 = [("2026-11-06T08:10", "2026-11-06T09:19", "Blue mats laid 6 Nov 08:10-09:19 UTC"),
        ("2026-11-16T14:29", "2026-11-16T14:37", "Trays 1-3 removed 16 Nov 14:29 UTC"),
        ("2026-11-23T10:11", "2026-11-23T13:40", "Trays 4-7 handled 23 Nov 10:11 UTC,\nlast photo plotted before")]
for tag, sel, ttl in (("exp18_soil_all", d18, "all plants of each soil group (Nutrients and Bacteria treatments mixed)"),
                      ("exp18_soil_CC", d18[(d18.Nutrients == "C") & (d18.Bacteria == "C")], "plants with Nutrients = C and Bacteria = C only (10 per group, as metrology log 63.1)")):
    out, ncell = curves(sel, "Soil", SOILS, D0_18, None)
    csv_series(out, tag)
    P(f"[{tag}] cells per group: {ncell.to_dict()}")
    two_panel(out, ncell, SOILS, SOIL_COL, SOIL_LS, SOIL_MK, D0_18, ev18,
              "Experiment 18 'Potato Plants v001': " + ttl + ". Same photos, same cells, same exclusions; only the area method differs.\n"
              "Hourly cell means (each cell averaged within each UTC hour), group mean $\\pm$ 1 SD across cells, nothing smoothed. "
              "Photos with an app exclusion (lights off, light changing, visit) left out; cells past the photo edge left out; "
              "photos are every 15 minutes.\nThe step at 16 Nov is trays 1-3 leaving, not growth.",
              f"{tag}_grow_vs_forest.png", "Day of experiment (day 0 = 30 Oct 2026 00:00 UTC; all times UTC)", 24.7,
              [0, 50, 100, 200, 400, 600, 800, 1000, 1200, 1400], "Soil group (colour + line style + marker)", band=True)
    # numbers
    for key in ("grow", "forest"):
        s = out[key]
        last = s[(s.day > dd("2026-11-22T21:00", D0_18)) & (s.day < dd("2026-11-23T00:00", D0_18))].groupby("Soil")["mean"].mean().round(0)
        P(f"[{tag}] {key}: mean of 22 Nov 21:00-24:00 UTC, mm2:", last.to_dict())
    a = out["grow"][out["grow"].day > dd("2026-11-22T21:00", D0_18)]
    b = out["forest"][out["forest"].day > dd("2026-11-22T21:00", D0_18)]
    la = a[a.day < dd("2026-11-23T00:00", D0_18)].groupby("Soil")["mean"].mean()
    lb = b[b.day < dd("2026-11-23T00:00", D0_18)].groupby("Soil")["mean"].mean()
    P(f"[{tag}] forest / grow, same window:", (lb / la).round(3).to_dict(), " order grow:", list(la.sort_values(ascending=False).index),
      " order forest:", list(lb.sort_values(ascending=False).index))
    # mid growth
    for lab, t0, t1 in (("5-6 Nov (before mats)", "2026-11-05T09:00", "2026-11-06T08:00"), ("14-15 Nov", "2026-11-14T09:00", "2026-11-15T21:00")):
        ra = out["grow"][(out["grow"].day > dd(t0, D0_18)) & (out["grow"].day < dd(t1, D0_18))].groupby("Soil")["mean"].mean()
        rb = out["forest"][(out["forest"].day > dd(t0, D0_18)) & (out["forest"].day < dd(t1, D0_18))].groupby("Soil")["mean"].mean()
        P(f"[{tag}] {lab} grow mm2 {ra.round(0).to_dict()}  forest mm2 {rb.round(0).to_dict()}  forest/grow {(rb / ra).round(3).to_dict()}")
    # across the mats: the 08:00 hour vs 10:00-13:00 on 6 Nov, and the same clock times on 5 Nov (no mats) as a control.
    # The 08:00 hour of 6 Nov is ONE photo, 08:30:53 UTC (id 23553), taken 20 minutes after the mats began to go down (08:10 to 09:19):
    # 08:00 is lights off, 08:15 light changing, 08:45 and 09:00 are visits, so no lit photo exists before the mats on 6 Nov.
    # The 5 Nov control hour holds two photos (08:30:53 and 08:45:53). The comparison is weaker than the label suggests.
    def win(s, day, h0, h1):
        t0 = f"2026-11-{day}T{h0}"; t1 = f"2026-11-{day}T{h1}"
        return s[(s.day > dd(t0, D0_18)) & (s.day < dd(t1, D0_18))].groupby("Soil")["mean"].mean()
    for key in ("grow", "forest"):
        s = out[key]
        P(f"[{tag}] {key}: change hour 08:00 -> 10:00-13:00 UTC, 6 Nov (mats laid 08:10-09:19), %:",
          ((win(s, '06', '10:00', '13:00') / win(s, '06', '08:00', '09:00') - 1) * 100).round(1).to_dict(),
          "| same clock times 5 Nov, no mats:", ((win(s, '05', '10:00', '13:00') / win(s, '05', '08:00', '09:00') - 1) * 100).round(1).to_dict())

# ====================================================== D6
TAG_TO_HELIOS = dict(pd.read_csv(DATA / "inputs/d6_tag_to_helios.csv").values.tolist())
lay = pd.read_csv(DATA / "inputs/d6_layout.csv")
lay["helios"] = lay.TrayID.str.extract(r"(\d{4})$")[0].astype(int)
lay = lay.rename(columns={"AREA": "cell", "Plant_Name": "plant"})[["helios", "cell", "plant"]]
d6 = load("d6")
d6["helios"] = d6.tray_id.map(TAG_TO_HELIOS)
n = len(d6)
P("[d6] cell rows on trays not in the tag map:", int(d6.helios.isna().sum()), "tray ids", sorted(d6[d6.helios.isna()].tray_id.unique()))
d6 = d6[d6.helios.notna()].astype({"helios": int}).merge(lay, on=["helios", "cell"], how="left")
P("[d6] cell rows with no plant listed in the layout (dropped):", int(d6.plant.isna().sum()), "QR rows:", int((d6.plant == "QR").sum()))
d6 = d6[d6.plant.notna() & (d6.plant != "QR")]
d6["prefix"] = d6.plant.str.split("_").str[0]
D0_6 = pd.Timestamp("2026-11-26", tz="UTC")
d6 = d6[d6.t >= D0_6]
P("[d6] photos used:", d6.capture_id.nunique(), "cell rows:", len(d6), "last photo", d6.t.max())
ev6 = [("2026-12-04T11:30", "2026-12-04T14:50", "Blue mats laid 4 Dec 11:30-14:50 UTC")]
tick6 = [0, 50, 100, 200, 400, 600, 800, 1000, 1200]
out, ncell = curves(d6, "prefix", D6_PREF, D0_6, None)
csv_series(out, "d6_prefix")
P("[d6_prefix] cells per group:", ncell.to_dict())
gcol_of[0] = "prefix"
xmax6 = out["forest"].day.max() + 0.3
two_panel(out, ncell, D6_PREF, D6_COL, D6_LS, D6_MK, D0_6, ev6,
          "Production experiment 2 (d6-daylight), groups = soil, inferred from the plant-name prefix (FL43, MC, ZE96; inference, pending review). "
          "Same photos, same cells; only the area method differs.\nHourly cell means, group mean $\\pm$ 1 SD across cells, nothing smoothed. "
          "Photos with an app exclusion left out; cells past the photo edge left out; photos are every 15 minutes.",
          "d6_prefix_grow_vs_forest.png", "Day of experiment (day 0 = 26 Nov 2026 00:00 UTC; all times UTC)", xmax6, tick6,
          "Soil (plant-name prefix) (colour + line style + marker)", ncol=1)
for key in ("grow", "forest"):
    s = out[key]
    last = s[s.hour > s.hour.max() - 3].groupby("prefix")["mean"].mean().round(0)
    P(f"[d6_prefix] {key}: mean of last 3 hours (to {s.time_utc.max()} UTC) mm2:", last.to_dict())
pre = lambda s: s[(s.day > dd("2026-12-04T09:00", D0_6)) & (s.day < dd("2026-12-04T11:30", D0_6))].groupby("prefix")["mean"].mean()
post = lambda s: s[(s.day > dd("2026-12-04T14:50", D0_6)) & (s.day < dd("2026-12-04T18:00", D0_6))].groupby("prefix")["mean"].mean()
P("[d6_prefix] across the mats change grow:", ((post(out['grow']) / pre(out['grow']) - 1) * 100).round(1).to_dict(),
  "forest:", ((post(out['forest']) / pre(out['forest']) - 1) * 100).round(1).to_dict())
ratio_end = (out["forest"][out["forest"].hour > out["forest"].hour.max() - 3].groupby("prefix")["mean"].mean() /
             out["grow"][out["grow"].hour > out["grow"].hour.max() - 3].groupby("prefix")["mean"].mean())
P("[d6_prefix] forest / grow, last 3 hours:", ratio_end.round(3).to_dict())

# full plant names
SUF = ["19", "20", "21", "23", "Hyb007"]
SLS = dict(zip(SUF, ["-", "--", ":", "-.", (0, (5, 1, 1, 1, 1, 1))]))
SMK = dict(zip(SUF, ["o", "s", "^", "D", "v"]))
names15 = [f"{p}_{s}" for p in D6_PREF for s in SUF]
col15 = {n: D6_COL[n.split("_")[0]] for n in names15}
ls15 = {n: SLS[n.split("_")[1]] for n in names15}
mk15 = {n: SMK[n.split("_")[1]] for n in names15}
out, ncell = curves(d6, "plant", names15, D0_6, None)
csv_series(out, "d6_plantname")
P("[d6_plantname] cells per group:", ncell.to_dict())
gcol_of[0] = "plant"
two_panel(out, ncell, names15, col15, ls15, mk15, D0_6, ev6,
          "Production experiment 2 (d6-daylight), groups = full Helios plant name (prefix x suffix, 15 groups). Same photos, same cells; only the area method differs.\n"
          "Hourly cell means, group mean $\\pm$ 1 SD across cells, nothing smoothed. Photos with an app exclusion left out; cells past the photo edge left out.",
          "d6_plantname_grow_vs_forest.png", "Day of experiment (day 0 = 26 Nov 2026 00:00 UTC; all times UTC)", xmax6, tick6,
          "Plant name: colour = prefix, line style + marker = suffix", ncol=1, figsize=(24, 10))

open(f"{SER}/growth_log.txt", "w").write("\n".join(log) + "\n")
