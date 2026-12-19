"""#668 three-way step 9a: figures from the csv files of agree_three.py, noise_growth.py, categories.py. Colours and names from palette.py (one colour per method).
UU-presentation figures are written as UU_*.png, the others as log_*.png, in three-way/figs/ (not docs/ yet). figs/INDEX.md lists them with a caption.
Fill = scale in palette.py; here every point is on the system's own scale unless the file says otherwise. No person's name in any figure."""
import csv, os, sys, math, sqlite3, json
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import palette as PL
H = os.path.expanduser("~/temp.nobackup/npec-668-data"); OUT = f"{H}/three-way"; FIG = f"{OUT}/figs"; os.makedirs(FIG, exist_ok=True)
R = lambda p: list(csv.DictReader(open(p)))
COL = {"R": PL.COLOR["pixel_forest"], "H": PL.COLOR["exg_helios"], "I": PL.COLOR["iphonotype"]}
NM = {"R": PL.NAME["pixel_forest"], "H": "Helios", "I": "iPhonotype"}
BANDS = ["<10", "10-50", "50-100", "100-200", "200-500", ">500"]
S = R(f"{OUT}/stats.csv"); LAB = R(f"{OUT}/three_way_labels.csv"); CAT = R(f"{OUT}/category_shares.csv"); NOI = R(f"{OUT}/noise.csv")
headline = "0940" if any(r["photo"] == "0940" for r in S) else "0935"
HP = {"R-I": headline, "R-H": "1000", "H-I": ""}
pct = lambda x: f"{float(x)*100:+.0f}%"
index = []


def save(fig, name, cap):
    fig.savefig(f"{FIG}/{name}.png", dpi=100); plt.close(fig); index.append((name, cap))


def st(pair, cut="sq", sc="own", mn="4.0", photo=None):
    for r in S:
        if r["pair"] == pair and r["cut"] == cut and r["scale"] == sc and (pair == "H-I" or r["min_piece"] == mn) and r["photo"] == (photo if photo is not None else HP[pair]): return r


def foot(fig, t): fig.text(0.01, 0.01, t, fontsize=9, va="bottom")


def pairs_xy(pair, sc="own"):
    P = [r for r in R(f"{OUT}/per_plant.csv") if r["pair"] == pair and r["cut"] == "sq" and r["scale"] == sc and r["min_piece"] == "4.0" and r["photo"] == HP[pair]]
    return np.array([float(r["A"]) for r in P]), np.array([float(r["B"]) for r in P]), P


# ---- UU figures for slides: 16 x 9 in, 120 dpi, title 22 pt, panel titles 18, axis labels 16, ticks 14, caption 14; plain words, no symbols
from matplotlib.ticker import FixedLocator, FixedFormatter, NullLocator
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
plt.rcParams.update({"font.size": 14, "axes.titlesize": 18, "axes.labelsize": 16, "xtick.labelsize": 14, "ytick.labelsize": 14, "legend.fontsize": 14, "figure.dpi": 120})
SYS = {"R": "rig", "H": "Helios", "I": "iPhonotype"}
CAP_DATE = "Each dot is one plant, 16 December 2026, chamber D6 (potato). Areas are inside the same 60 mm square, each system's own scale; plants of 10 mm² and above."
CAP_PHOTO = "Rig photos at 09:40:50 UTC (against iPhonotype) and 10:00:50 UTC (against Helios)."


def slide(nrows=1, ncols=1, **kw):
    fig, axs = plt.subplots(nrows, ncols, figsize=(16, 9), dpi=120, **kw)
    return fig, axs


def finish(fig, name, title, cap, caption_lines, top=0.86, bottom=0.25, left=0.07, right=0.98, wspace=0.28, key_handles=None, key_ncol=3):
    import textwrap
    cl = [w for l in caption_lines for w in textwrap.wrap(l, 100)]
    fig.suptitle(textwrap.fill(title, 78), fontsize=22, y=0.985)
    cap_top = 0.012 + 0.031 * len(cl)
    fig.text(0.5, 0.012, "\n".join(cl), fontsize=14, ha="center", va="bottom")
    key_top = cap_top
    if key_handles:
        rows = -(-len(key_handles) // key_ncol)
        fig.legend(handles=key_handles, loc="lower center", ncol=key_ncol, fontsize=14, frameon=False, bbox_to_anchor=(0.5, cap_top + 0.005))
        key_top = cap_top + 0.005 + 0.036 * rows
    fig.subplots_adjust(top=top, bottom=max(key_top + 0.11, 0.2), left=left, right=right, wspace=wspace)
    save(fig, name, cap)


def logticks(ax, axis="both"):
    t = [10, 30, 100, 300, 1000]
    for a in ((ax.xaxis, ax.yaxis) if axis == "both" else (ax.xaxis,)):
        a.set_major_locator(FixedLocator(t)); a.set_major_formatter(FixedFormatter([str(x) for x in t])); a.set_minor_locator(NullLocator())


def lowhigh(x):
    x = float(x) * 100
    return f"{abs(x):.0f}% {'lower' if x < 0 else 'higher'}"


def half(q1, q3):
    a, b = float(q1) * 100, float(q3) * 100
    if a < 0 and b < 0: return f"{abs(b):.0f}% to {abs(a):.0f}% lower"
    if a > 0 and b > 0: return f"{a:.0f}% to {b:.0f}% higher"
    return f"{abs(a):.0f}% lower to {b:.0f}% higher"


# F1 each plant, each system compared with the middle value of the three
lb = [r for r in LAB if r["rig_photo"] == headline and r["label"] in ("all agree", "one differs", "all differ", "one pair differs")]
fig, ax = slide()
sz = np.array([float(r["size"]) for r in lb])
noise = {r["band_mm2"]: float(r["rig_5min_p95"]) for r in NOI}
edges = [10, 50, 100, 200, 500, 1500]
for i in range(5):
    n = noise[BANDS[i + 1]]; ax.fill_between([edges[i], edges[i + 1]], 1 - n, 1 + n, color=COL["R"], alpha=0.10, lw=0)
for s, mk in (("R", "o"), ("H", "D"), ("I", "^")):
    ax.scatter(sz, [float(r[f"{s}_over_med"]) for r in lb], s=40, color=COL[s], alpha=0.65, marker=mk)
ax.axhline(1, color="k", lw=1.2); ax.set_xscale("log"); ax.set_ylim(0.4, 1.6); logticks(ax, "x")
ax.set_xlabel("Plant area, mm² (average of the three systems)"); ax.set_ylabel("Area compared with the middle value\n(1.0 = the middle value of the three systems)")
rr = np.median([float(r["R_over_med"]) for r in lb]); ii = np.median([float(r["I_over_med"]) for r in lb])
ax.grid(alpha=.3)
kh = [Line2D([], [], marker="o", ls="", color=COL["R"], label="Rig (pixel forest)"), Line2D([], [], marker="D", ls="", color=COL["H"], label="Helios"), Line2D([], [], marker="^", ls="", color=COL["I"], label="iPhonotype"),
      Patch(color=COL["R"], alpha=0.2, label="how much the rig's own areas change between photos 5 minutes apart")]
finish(fig, "UU_F1_each_plant_over_median_of_three", f"Plant by plant, the rig reads about {abs(rr-1)*100:.0f}% below and iPhonotype about {abs(ii-1)*100:.0f}% above the middle value of the three systems", "F1 [UU]: each plant, each system compared with the middle value of the three, against plant area.",
       [f"Each dot is one plant ({len(lb)} plants of 10 mm² and above), 16 December 2026, chamber D6 (potato). Areas are inside the same 60 mm square, each system's own scale.", "Rig photo at 09:40:50 UTC, Helios scans 10:21 to 10:52 UTC, iPhonotype photos 09:35 to 09:37 UTC. Plant growth between these times is not corrected."], top=0.88, bottom=0.30, key_handles=kh, key_ncol=2)

# F2 three scatters (own scale) and F2b (tray-tag scale): same layout
PT = {"R-I": ("Rig against iPhonotype", "rig", "iPhonotype"), "R-H": ("Rig against Helios", "rig", "Helios"), "H-I": ("Helios against iPhonotype", "Helios", "iPhonotype")}


def f2(sc, name, title, caption_lines, cap):
    data = {pair: pairs_xy(pair, sc) for pair in PT}
    lo = min(min(d[0].min(), d[1].min()) for d in data.values()) * 0.85; hi = max(max(d[0].max(), d[1].max()) for d in data.values()) * 1.15
    fig, axs = slide(1, 3)
    for ax, pair in zip(axs, ("R-I", "R-H", "H-I")):
        a, b, _ = data[pair]; A_, B_ = pair.split("-")
        ax.scatter(b, a, s=34, color=COL[A_], alpha=.7, clip_on=False)
        ax.plot([lo, hi], [lo, hi], "k--", lw=1.5)
        ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlim(lo, hi); ax.set_ylim(lo, hi); ax.set_aspect("equal"); logticks(ax)
        r = st(pair, sc=sc)
        ax.set_xlabel(f"Area measured by {PT[pair][2] if B_ != 'R' else 'the rig'} (mm²)", fontsize=14); ax.set_ylabel(f"Area measured by {'the rig' if A_ == 'R' else PT[pair][1]} (mm²)", fontsize=14)
        ax.set_title(f"{PT[pair][0]}\n{PT[pair][1]} {lowhigh(r['median'])} (median of {r['n']} plants)", fontsize=15)
        ax.text(0.04, 0.96, "half of the plants:\n" + half(r["q1"], r["q3"]), transform=ax.transAxes, va="top", fontsize=13, bbox=dict(boxstyle="round", fc="white", ec="#888888"))
        ax.grid(alpha=.3)
    kh = [Line2D([], [], marker="o", ls="", color="#555555", label="one plant"), Line2D([], [], color="k", ls="--", label="same area in both systems")]
    finish(fig, name, title, cap, caption_lines, top=0.84, bottom=0.22, left=0.06, wspace=0.30, key_handles=kh, key_ncol=2)
    return {p: float(st(p, sc=sc)["median"]) for p in PT}


f2("own", "UU_F2_three_scatters_inside_square", "The rig reads the smallest areas and iPhonotype the largest; all three put the plants in the same order", [CAP_DATE, CAP_PHOTO], "F2 [UU]: three scatters inside the 60 mm square, own scale.")
mt = f2("tag", "UU_F2b_three_scatters_tag_scale", "Set to the same tag size, Helios and iPhonotype nearly agree and the rig stays below both" if (abs(float(st("H-I", sc="tag")["median"])) < 0.03 and float(st("R-I", sc="tag")["median"]) < -0.05 and float(st("R-H", sc="tag")["median"]) < -0.05) else "Areas on the tray-tag scale, three systems compared",
        ["Each dot is one plant, 16 December 2026, chamber D6 (potato). Areas inside the same 60 mm square, each converted to mm² from that picture's own tray tag, all set to the same tag size; plants of 10 mm² and above.",
         "In Helios the tag lies below the leaves (about 2 mm below the soil in earlier trays, not measured here) and its camera distance is not known, so its areas may read slightly high.", CAP_PHOTO], "F2b [UU]: three scatters inside the 60 mm square, tray-tag scale.")
print("F2b medians", mt)

# F3 median per tray: two panels (own cell | inside the 60 mm square); filled = own scale, hollow = tray-tag scale (palette rule)
T = R(f"{OUT}/tray_medians.csv"); TR = [1, 2, 3, 4, 5, 6, 7, 10, 19, 21, 27]
fig, axs = slide(1, 2, sharey=True)
allv = []
for ax, (cut, ttl) in zip(axs, (("cell", "Each system's own plant cell"), ("sq", "Inside the 60 mm square"))):
    for pair, off in (("R-I", -0.25), ("R-H", 0), ("H-I", 0.25)):
        for sc, fill in (("own", True), ("tag", False)):
            rr_ = [r for r in T if r["pair"] == pair and r["cut"] == cut and r["scale"] == sc and r["min_piece"] == "4.0" and r["photo"] == HP[pair]]
            xs = [TR.index(int(r["tray"])) + off + (-0.04 if fill else 0.04) for r in rr_]; ys = [float(r["median_ratio_minus1"]) * 100 for r in rr_]; allv += ys
            ax.plot(xs, ys, "o", color=COL[pair[0]], markerfacecolor=COL[pair[0]] if fill else "none", markersize=10, markeredgewidth=2)
    ax.axhline(0, color="k", lw=1.2); ax.set_xticks(range(11)); ax.set_xticklabels([str(t) for t in TR]); ax.set_title(ttl); ax.grid(alpha=.3); ax.set_xlabel("Tray number (tag on the tray)")
axs[0].set_ylabel("Difference between the two systems (%)\nmedian of the tray's plants")
kh = [Line2D([], [], marker="o", ls="", color=COL["R"], label="rig against the other"), Line2D([], [], marker="o", ls="", color=COL["H"], label="Helios against iPhonotype"),
      Line2D([], [], marker="o", ls="", color="#555555", label="filled: each system's own scale"), Line2D([], [], marker="o", ls="", color="#555555", markerfacecolor="none", markeredgewidth=2, label="hollow: scale from the tray's printed tag")]
finish(fig, "UU_F3_median_per_tray", f"The difference between systems changes from tray to tray, from {max(allv):.0f}% above to {abs(min(allv)):.0f}% below, in both cuts", "F3 [UU]: median difference per tray, own cell and inside the square; filled own scale, hollow tray-tag scale.",
       ["16 December 2026, chamber D6 (potato). Each dot is the median of one tray's plants (10 mm² and above; tray 27 has 8 plants). Negative = the first-named system reads lower.", "Rig photos at 09:40:50 UTC (against iPhonotype) and 10:00:50 UTC (against Helios). Rig against iPhonotype is drawn left in each group, rig against Helios in the middle."],
       top=0.83, bottom=0.31, left=0.08, wspace=0.05, key_handles=kh, key_ncol=2)

# F4 category shares (own cell), horizontal bars
cats = ["C1 leaves into neighbouring cells", "C3 rig image centre (< 1500 px)", "C4 iPhonotype leaf colour, top quarter", "C4 Helios share near cutoff, top quarter", "C5 soil share, top quarter", "C7 flagged at 09:35:50", "C2 size 10-50 mm2", "C2 size >500 mm2"]
words = ["Leaves reach the next cell", "Near the rig image centre", "Leaf colour near iPhonotype's cutoff", "Leaf colour near Helios's cutoff", "Most exposed soil (top quarter)", "Changed since 09:35:50", "Plants of 10 to 50 mm²", "Plants over 500 mm²"]
fig, axs = slide(1, 3, sharey=True)
hi_zero = True
for ax, (pair, ph) in zip(axs, (("R-I", headline), ("R-H", "1000"), ("H-I", ""))):
    rows = {r["category"]: r for r in CAT if r["pair"] == pair and (r["photo"] or "") == ph and r["category"] in cats}
    y = np.arange(len(cats)); w = 0.38
    vi = [float(rows[c]["share_beyond_in"]) * 100 if rows[c].get("share_beyond_in") else np.nan for c in cats]; vo = [float(rows[c]["share_beyond_out"]) * 100 if rows[c].get("share_beyond_out") else np.nan for c in cats]
    if pair == "H-I": hi_zero = all((v == 0 or v != v) for v in vi + vo)
    ax.barh(y - w / 2, vi, w, color=COL[pair[0]]); ax.barh(y + w / 2, vo, w, color="#bbbbbb")
    ax.set_yticks(y); ax.set_yticklabels(words); ax.invert_yaxis(); ax.set_xlim(0, 100); ax.set_title(f"{PT[pair][0]}"); ax.grid(axis="x", alpha=.3); ax.set_xlabel("Plants beyond the noise (%)", fontsize=14)
    if pair == "H-I": ax.text(0.5, 0.5, "no plant differs\nmore than the noise", transform=ax.transAxes, ha="center", fontsize=16)
kh = [Patch(color="#555555", label="coloured bar: plants in the group named on the left"), Patch(color="#bbbbbb", label="all other plants")]
t4 = "The rig differs from the other two systems on many plants beyond the noise, most on the largest plants; Helios and iPhonotype never differ beyond it" if hi_zero else "Share of plants that differ by more than the noise, by group"
finish(fig, "UU_F4_share_beyond_noise_by_category", t4, "F4 [UU]: share of plants beyond noise, in and outside each group, per pair.",
       ["16 December 2026, chamber D6 (potato). Noise: how much the rig changes between photos 5 minutes apart, and how much iPhonotype changes between its own views; Helios noise was not measured.", "Plants of 10 mm² and above; each system's own plant cell and own scale; the colour of the top bar is the first-named system."],
       top=0.82, bottom=0.30, left=0.27, wspace=0.12, key_handles=kh, key_ncol=2)

# F9 scorecard
SC = R(f"{OUT}/scorecard.csv")
fig, ax = slide(); ax.axis("off")
rows = []
for r, nm in zip(SC, ("R", "H", "I")):
    rk = r["rank_agreement_others"].replace("R:", "rig ").replace("H:", "Helios ").replace("I:", "iPhonotype ").replace(";", "\n")
    rows.append([{"R": "Rig\n(pixel forest)", "H": "Helios", "I": "iPhonotype"}[nm], f"{float(r['median_over_median_of_three']):.2f}\n(half of plants:\n{float(r['q1']):.2f} to {float(r['q3']):.2f})", rk,
                 f"{r['n_one_differs']} of {r['n_labelled']}", {"R": f"{float(NOI[5]['rig_5min_p95'])*100:.1f}% to {float(NOI[1]['rig_5min_p95'])*100:.0f}%\n(change over\n5 minutes)", "H": "not measured", "I": f"{min(float(q['iphonotype_view_to_view_p95']) for q in NOI[1:])*100:.0f}% to {max(float(q['iphonotype_view_to_view_p95']) for q in NOI[1:])*100:.0f}%\n(change between\nits views)"}[nm],
                 {"R": "0.145% per mm", "H": "not known", "I": "up to about 9%\nat 15 mm"}[nm]])
t = ax.table(cellText=rows, colLabels=["System", "Area compared\nwith the middle\nvalue (1.0 = same)", "Agreement on which\nplants are bigger\n(1.0 = same order)", "Plants where it\nis the odd one out", "Noise, from large\nto small plants", "Area change per\nmm of plant height"], loc="upper center", cellLoc="center", colWidths=[0.14, 0.17, 0.17, 0.16, 0.18, 0.18])
t.auto_set_font_size(False); t.set_fontsize(14); t.scale(1, 6.3)
for i, nm in enumerate(("R", "H", "I")): t[(i + 1, 0)].set_facecolor(COL[nm]); t[(i + 1, 0)].get_text().set_color("white")
for j in range(6): t[(0, j)].set_height(0.2)
finish(fig, "UU_F9_scorecard", f"The three systems agree on which plants are bigger; the rig is the odd one out on {SC[0]['n_one_differs']} of {SC[0]['n_labelled']} plants", "F9 [UU]: scorecard, one row per system.",
       ["16 December 2026, chamber D6 (potato). Areas inside the same 60 mm square, each system's own scale; plants of 10 mm² and above.", "Odd one out: both of its gaps to the other two are larger than the noise while those two agree with each other. Height is not corrected."], top=0.86, bottom=0.14, left=0.04, right=0.96)


plt.rcdefaults()
# F6 Bland-Altman style
fig, axs = plt.subplots(1, 3, figsize=(16, 6), dpi=100, sharey=True)
for ax, pair in zip(axs, ("R-I", "R-H", "H-I")):
    a, b, _ = pairs_xy(pair); A_ = pair[0]; d = np.log(a / b); g = np.exp((np.log(a) + np.log(b)) / 2)
    ax.scatter(g, np.exp(d) - 1, s=20, color=COL[A_], alpha=.7, label="one dot per plant")
    r = st(pair); ax.axhline(float(r["ba_bias"]), color="k", label="median bias"); ax.axhline(float(r["ba_lo"]), color="k", ls="--", label="2.5 to 97.5 percentile")
    ax.axhline(float(r["ba_hi"]), color="k", ls="--"); ax.set_xscale("log"); ax.set_xlabel("Geometric mean of the pair, mm²"); ax.grid(alpha=.3)
    ax.set_title(f"{NM[A_]} vs {NM[pair[2]]}: bias {pct(r['ba_bias'])}", fontsize=11); ax.legend(fontsize=8)
axs[0].set_ylabel("First ÷ second − 1")
fig.suptitle("The gap is larger for small plants in all three pairs", fontsize=13); fig.tight_layout(rect=(0, 0.03, 1, 0.94)); foot(fig, "16 Dec 2026, inside the 60 mm square, own scale.")
save(fig, "log_F6_log_ratio_vs_size", "F6: log ratio against geometric mean, Bland-Altman style.")

# F7 noise and growth
G = R(f"{OUT}/growth.csv")
fig, ax = plt.subplots(figsize=(16, 7), dpi=100)
x = np.arange(1, 6)
ax.plot(x, [float(r["rig_5min_p95"]) * 100 for r in NOI[1:]], "o-", color=COL["R"], label="Pixel forest (rig): 5-minute change, 95th percentile")
ax.plot(x, [float(r["iphonotype_view_to_view_p95"]) * 100 for r in NOI[1:]], "^-", color=COL["I"], label="iPhonotype: view to view (not a repeat), 95th percentile")
for gap, ls in (("rig10_to_helios", "--"), ("iph_to_helios", ":")):
    ax.plot(x, [float(r["abs_p95"]) * 100 for r in G if r["gap"] == gap and r["band_mm2"] != "<10"], ls, color=COL["R"], label=f"Pixel forest (rig): change over the gap '{gap.replace('_', ' ')}', |change| 95th percentile")
ax.set_xticks(x); ax.set_xticklabels(BANDS[1:]); ax.set_xlabel("Plant size, mm²"); ax.set_ylabel("%"); ax.set_yscale("log"); ax.grid(alpha=.3, which="both"); ax.legend(fontsize=9)
ax.set_title("Noise falls with plant size: the rig's 5-minute change is 1.6% above 500 mm² and 28% at 10 to 50 mm²; Helios noise was not measured", fontsize=12)
foot(fig, "15, 16 and 17 Dec 2026, chamber D6 (potato). Rig cell values, own scale, smallest piece 4 mm²."); save(fig, "log_F7_noise_and_change_bands", "F7: noise and change bands per size band.")

# F8 table map of R-H ratio
con = sqlite3.connect(f"file:{H}/prod/rig.db?mode=ro", uri=True)
cen = {(t, c): (x, y) for t, c, x, y in con.execute("select tray_id,cell,centre_x_px,centre_y_px from cell_reading where capture_id=5745 and tray_id is not null")}
_, _, P = pairs_xy("R-H")
fig, axs = plt.subplots(1, 2, figsize=(16, 7), dpi=100)
for ax, pair in zip(axs, ("R-H", "R-I")):
    _, _, P = pairs_xy(pair)
    xy = np.array([cen[(int(r["tray"]), r["name"].split("-")[1])] for r in P]); v = np.array([float(r["ratio_minus1"]) * 100 for r in P])
    sc = ax.scatter(xy[:, 0], xy[:, 1], c=v, cmap="RdBu", vmin=-40, vmax=40, s=55)
    ax.invert_yaxis(); ax.set_aspect("equal"); ax.set_xlabel("Position in the rig photo, px (9152 × 6944)"); ax.set_ylabel("px"); ax.set_title(f"{NM[pair[0]]} vs {NM[pair[2]]}: gap by table position", fontsize=11)
    ax.add_patch(plt.Circle((4576, 3472), 1500, fill=False, color="k", ls="--"))
    plt.colorbar(sc, ax=ax, label="first ÷ second − 1, %")
fig.suptitle("Where on the table the gaps lie (dashed circle: 1500 px from the image centre, the rig's central low-reading zone)", fontsize=12); foot(fig, "16 Dec 2026, inside the square, own scale; each dot one plant.")
save(fig, "log_F8_table_map", "F8: gap by position on the table.")

# F10 Helios rule check
HR = R(f"{OUT}/s1/helios_rule_check.csv"); iou = [float(r["iou"]) for r in HR if r["iou"] != ""]
fig, ax = plt.subplots(figsize=(12, 6), dpi=100); ax.hist(iou, bins=30, color=COL["H"]); ax.set_xlabel("Overlap (intersection ÷ union) of Helios's delivered plant mask and the mask recomputed from its stated rule"); ax.set_ylabel("Positions")
ax.set_title(f"Helios's masks follow its stated rule closely: median overlap {np.median(iou):.2f} over {len(iou)} positions (glare reduction not reproduced)", fontsize=11)
ax.grid(alpha=.3); ax.legend(["Helios (one count per position)"] ); foot(fig, "Helios export, 16 Dec 2026, 11 trays."); save(fig, "log_F10_helios_rule_check", "F10: Helios rule check, overlap per position.")
open(f"{FIG}/INDEX.md", "w").write("# Figures (three-way, #668)\n\n" + "\n".join(f"- `{n}.png`: {c}" for n, c in index) + "\n")
print(len(index), "figures")
