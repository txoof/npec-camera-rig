"""Pixel forest and grow from leaf cores against Helios, by group (method.md part B). Run: python -I bias.py"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

FIG = OUT / "figs"
SER = OUT / "series"
FIG.mkdir(parents=True, exist_ok=True)
SER.mkdir(parents=True, exist_ok=True)
md = []


def P(s=""):
    print(s)
    md.append(s)


def table(res, meta, title):
    P(f"**{title}**")
    P(f"n = {meta['n']} plants, k = {meta['k']} groups, intervals at {meta['level']:.2f}%. ANOVA on ln r: F = {meta['F']:.2f}, p = {meta['pF']:.4g}; "
      f"Kruskal-Wallis H = {meta['H']:.1f}, p = {meta['pH']:.4g}. Overall median r = {meta['overall_median_r']:.3f} "
      f"({100 * (meta['overall_median_r'] - 1):+.1f}%).")
    P()
    P("| Group | n | Median r | Against the others | Interval | Welch p | Interval excludes 0 |")
    P("|---|---|---|---|---|---|---|")
    for _, r in res.iterrows():
        P(f"| {r.group} | {r.n} | {r.median_r:.3f} | {r.pct_vs_others:+.1f}% | {r.lo:+.1f}% to {r.hi:+.1f}% | {r.welch_p:.4f} | {'yes' if r.excludes0 else 'no'} |")
    P()


def panel(ax, df, groups, level, title, colour_ticks=None):
    ov = {}
    for j, (m, c, mk, off, lab) in enumerate(((("grow", C_GROW, "o", -0.15, GROW_NAME)), (("forest", C_FOREST, "*", 0.15, FOREST_NAME)))):
        med, lo, hi = [], [], []
        for g in groups:
            x = df.loc[df.group == g, f"r_{m}"].values
            med.append(np.median(x))
            l, h = boot_median_ci(x, level)
            lo.append(l)
            hi.append(h)
        xs = np.arange(len(groups)) + off
        ax.errorbar(xs, med, yerr=[np.array(med) - lo, np.array(hi) - med], fmt=mk, color=c, ms=11 if mk == "*" else 7,
                    capsize=4, lw=1.5, label=lab)
        o = float(np.median(df[f"r_{m}"]))
        ax.axhline(o, color=c, ls="--", lw=1, alpha=0.8, label=f"overall median, {lab.split(' (')[0].lower()}: {o:.3f}")
    ax.axhline(1.0, color="#222", lw=0.8)
    ax.set_xticks(range(len(groups)))
    ax.set_xticklabels([f"{g}\n(n = {int((df.group == g).sum())})" for g in groups])
    if colour_ticks:
        for t, g in zip(ax.get_xticklabels(), groups):
            t.set_color(colour_ticks[g])
            t.set_fontweight("bold")
    ax.set_title(title, loc="left", fontsize=10, fontweight="bold")
    ax.set_ylabel("r = rig area / Helios area (1 = same)")
    ax.grid(axis="y", color="#ddd", lw=0.7)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.legend(fontsize=7.5, frameon=False, loc="lower left", ncol=1)


def analyse(df, groups, tag, label, level_k):
    """df: group, r_forest, r_grow; returns stats for both methods and prints tables."""
    for m, nm in (("forest", FOREST_NAME), ("grow", GROW_NAME)):
        res, meta = welch_table(df.rename(columns={f"r_{m}": "r"}), "group", "r", groups)
        table(res, meta, f"{label}, {nm}")
        res.assign(method=nm, analysis=label, **{k: v for k, v in meta.items()}).to_csv(f"{SER}/bias_{tag}_{m}.csv", index=False)


# ============================================================ experiment 18
pa = pd.read_csv(DATA / "inputs/plant_areas.csv")
T = pd.read_csv(REPO / "experiments/645-exp18-group-bias/data/treatment.csv").rename(columns={"Tray_number": "tray_tag", "Position": "cell"})
pa = pa.merge(T[["tray_tag", "cell", "Soil", "Nutrients", "Bacteria"]], on=["tray_tag", "cell"], how="left")
P(f"## Experiment 18, {len(pa)} plant-date rows; rows with no treatment row: {int(pa.Soil.isna().sum())}")
LOOK = pd.read_csv(DATA / "inputs/bias_grow_lookup.csv").set_index(["capture_id", "tray_id", "cell"]).grow_mm2.to_dict()


def grow_at(cap, tray, cell):
    """The app's grown_area_mm2 (read from rig.db by make_bias_inputs.py); nan when absent."""
    v = LOOK.get((int(cap), int(tray), cell), np.nan)
    return np.nan if v is None else v


pa["grow_before"] = [grow_at(a, b, d) for a, b, d in zip(pa.before_capture, pa.tray_tag, pa.cell)]
pa["grow_after"] = [grow_at(a, b, d) for a, b, d in zip(pa.after_capture, pa.tray_tag, pa.cell)]
P(f"Grow area found for the before-capture: {int(pa.grow_before.notna().sum())} of {len(pa)}; after-capture: {int(pa.grow_after.notna().sum())} of {len(pa)}")
pa.to_csv(f"{SER}/exp18_bias_input.csv", index=False)
fig_cols = {}
DATES = [("2026-11-06", "6 Nov", "out of sample"), ("2026-11-12", "12 Nov", "IN SAMPLE: the forest was trained on these plants")]
fig, axs = plt.subplots(2, 2, figsize=(15, 11), sharey=True)
for ri, when in enumerate(("before", "after")):
    for ci, (date, dl, samp) in enumerate(DATES):
        d = pa[pa.date == date].copy()
        d["r_forest"] = d[f"rig_{when}_mm2_own"] / d.helios_mm2_own
        d["r_grow"] = d[f"grow_{when}"] / d.helios_mm2_own
        d["group"] = d.Soil
        P(f"### {dl} {when}-photos ({samp}); forest in_sample flag values: {sorted(d.forest_in_sample.unique())}")
        P(f"Plants {len(d)}; zero or missing forest area: {int((~(d.r_forest > 0)).sum())}; zero or missing grow area: {int((~(d.r_grow > 0)).sum())}; zero or missing Helios: {int((~(d.helios_mm2_own > 0)).sum())}")
        dd_ = d[(d.r_forest > 0) & (d.r_grow > 0)]
        P(f"Overall median forest/Helios - 1: {100 * (np.median(d.r_forest) - 1):+.1f}% ; grow/Helios - 1: {100 * (np.median(dd_.r_grow) - 1):+.1f}% ({len(dd_)} plants with both)")
        P()
        tag = f"exp18_{date[5:]}_{when}"
        analyse(dd_, SOILS, tag + "_allsoil", f"Experiment 18, {dl} {when}-photos, all {len(dd_)} plants, by treatment group", None)
        cc = dd_[(dd_.Nutrients == "C") & (dd_.Bacteria == "C")]
        analyse(cc, SOILS, tag + "_CC", f"Experiment 18, {dl} {when}-photos, Nutrients C and Bacteria C only ({len(cc)} plants), by treatment group", None)
        lvl = 100 * (1 - 0.05 / len(SOILS))
        panel(axs[ri, ci], dd_, SOILS, lvl, f"{dl} {when}-photos ({samp})", SOIL_COL)
fig.suptitle("Experiment 18, all 120 plants: rig area / Helios area (Helios's own scale), by treatment group (codes from the sheet column headed 'Soil'). Points: group median; bars: 99.17% bootstrap interval of the median "
             "(10000 resamples).\nDashed lines: overall median of all plants for each method. Helios is not truth; a group away from the line means the two instruments "
             "disagree differently for that group.\nLeft column out of sample for the pixel forest, right column in sample (trained on 56 of these plants).",
             fontsize=10, x=0.01, ha="left")
fig.tight_layout(rect=(0, 0, 1, 0.92))
fig.savefig(f"{FIG}/exp18_bias_vs_helios_by_soil.png", dpi=100)
plt.close(fig)

# ============================================================ D6
P()
P("## D6 (experiment 2), 16 Dec Helios scans")
rh = pd.read_csv(DATA / "inputs/per_plant_RH_4mm2_cell_own.csv")      # pair R-H, smallest piece 4 mm2, own cell, own scale
ra = pd.read_csv(DATA / "inputs/rig_areas_4mm2_own.csv.gz")
TAG_TO_HELIOS = dict(pd.read_csv(DATA / "inputs/d6_tag_to_helios.csv").values.tolist())
lay = pd.read_csv(DATA / "inputs/d6_layout.csv")
lay["helios"] = lay.TrayID.str.extract(r"(\d{4})$")[0].astype(int)
lay = lay.rename(columns={"AREA": "cell", "Plant_Name": "plant"})[["helios", "cell", "plant"]]
rh["tray_tag"] = rh.name.str.split("-").str[0].astype(int)
rh["cell"] = rh.name.str.split("-").str[1]
rh["helios"] = rh.tray_tag.map(TAG_TO_HELIOS)
rh = rh.merge(lay, on=["helios", "cell"], how="left")
P(f"R-H rows {len(rh)}; rows with no plant name in the layout: {int(rh.plant.isna().sum())}")
rh = rh[rh.plant.notna() & (rh.plant != "QR")]
rh["group"] = rh.plant.str.split("_").str[0]
fig, axs = plt.subplots(1, 2, figsize=(15, 6.5), sharey=True)
for ax, (ph, clock) in zip(axs, ((1000, "10:00:50"), (1115, "11:15:50"))):
    cap = ra[ra.taken_at.str.startswith(f"2026-12-16T{clock}")].capture.unique()
    assert len(cap) == 1, cap
    cap = int(cap[0])
    x = rh[rh.photo == ph].copy()
    chk = x.merge(ra[ra.capture == cap][["tray_tag", "cell", "area_mm2"]], on=["tray_tag", "cell"], how="left")
    P(f"### Rig photo {clock} UTC (capture {cap}); A column equals three-way/rig_areas.csv forest area for {int((abs(chk.A - chk.area_mm2) < 1e-6).sum())} of {len(chk)} plants")
    x["r_forest"] = x.A / x.B
    x["grow_mm2"] = [grow_at(cap, t, cl) for t, cl in zip(x.tray_tag, x.cell)]
    x["r_grow"] = x.grow_mm2 / x.B
    P(f"Plants {len(x)}; Helios zero: {int((x.B <= 0).sum())}; forest zero: {int((x.A <= 0).sum())}; grow zero or missing: {int((~(x.grow_mm2 > 0)).sum())}")
    xx = x[(x.r_forest > 0) & (x.r_grow > 0)]
    P(f"Overall median forest/Helios - 1: {100 * (np.median(x.r_forest) - 1):+.1f}% ; grow/Helios - 1: {100 * (np.median(xx.r_grow) - 1):+.1f}% ({len(xx)} plants with both)")
    P(f"Plants per prefix: {xx.groupby('group').size().to_dict()}")
    P()
    analyse(xx, D6_PREF, f"d6_{ph}", f"D6, rig photo {clock} UTC, by name prefix", None)
    panel(ax, xx, D6_PREF, 100 * (1 - 0.05 / 3), f"Rig photo {clock} UTC, 16 Dec (Helios scans 16 Dec); pixel forest not trained on D6", D6_COL)
fig.suptitle("D6 (experiment 2): rig area / Helios area (Helios's own scale), by plant-name prefix (best guess: soil origin, not confirmed, pending review). Points: group median; bars: 98.33% bootstrap interval of the median.\n"
             "Dashed lines: overall median of all plants for each method. Helios is not truth.", fontsize=10, x=0.01, ha="left")
fig.tight_layout(rect=(0, 0, 1, 0.9))
fig.savefig(f"{FIG}/d6_bias_vs_helios_by_prefix.png", dpi=100)
plt.close(fig)
open(f"{SER}/bias_tables.md", "w").write("\n".join(md) + "\n")
