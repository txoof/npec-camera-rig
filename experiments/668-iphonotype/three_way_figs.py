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


def pairs_xy(pair):
    P = [r for r in R(f"{OUT}/per_plant.csv") if r["pair"] == pair and r["cut"] == "sq" and r["scale"] == "own" and r["min_piece"] == "4.0" and r["photo"] == HP[pair]]
    return np.array([float(r["A"]) for r in P]), np.array([float(r["B"]) for r in P]), P


# F1 each plant, each system / median of three, against size
lb = [r for r in LAB if r["rig_photo"] == headline and r["label"] in ("all agree", "one differs", "all differ", "one pair differs")]
fig, ax = plt.subplots(figsize=(16, 9), dpi=100)
sz = np.array([float(r["size"]) for r in lb])
noise = {r["band_mm2"]: float(r["rig_5min_p95"]) for r in NOI}
edges = [10, 50, 100, 200, 500, 1500]
for i in range(5):
    n = noise[BANDS[i + 1]]; ax.fill_between([edges[i], edges[i + 1]], 1 - n, 1 + n, color=COL["R"], alpha=0.10, lw=0)
for s, mk in (("R", "o"), ("H", "D"), ("I", "^")):
    ax.scatter(sz, [float(r[f"{s}_over_med"]) for r in lb], s=26, color=COL[s], alpha=0.65, marker=mk, label=NM[s])
ax.axhline(1, color="k", lw=1); ax.set_xscale("log"); ax.set_ylim(0.4, 1.6)
ax.set_xlabel("Plant size inside the 60 mm square, mm² (geometric mean of the three systems)"); ax.set_ylabel("Each system's area ÷ median of the three systems")
rr = [float(r["R_over_med"]) for r in lb]; ii = [float(r["I_over_med"]) for r in lb]
ax.set_title(f"Per plant, the pixel forest reads below and iPhonotype above the middle value: medians {np.median(rr):.2f} and {np.median(ii):.2f} of the median of the three (n {len(lb)})", fontsize=13)
ax.legend(title="Shaded: the rig's 5-minute noise (95th percentile) per size band", loc="upper right"); ax.grid(alpha=.3)
foot(fig, f"Production chamber D6 (potato), 16 Dec 2026. Rig photo {headline[:2]}:{headline[2:]}:50 UTC, Helios scans 10:21 to 10:52 UTC, iPhonotype stills 09:35 to 09:37 UTC. Own scale, inside iPhonotype's 60 mm square. Plants under 10 mm² left out. Growth not corrected.")
save(fig, "UU_F1_each_plant_over_median_of_three", "F1 [UU]: each plant, each system divided by the median of the three, against plant size.")

# F2 three 1:1 scatters
fig, axs = plt.subplots(1, 3, figsize=(16, 6), dpi=100)
for ax, pair in zip(axs, ("R-I", "R-H", "H-I")):
    a, b, _ = pairs_xy(pair); A_, B_ = pair.split("-")
    ax.scatter(b, a, s=24, color=COL[A_], alpha=.7, label=f"{NM[A_]} (one dot per plant)")
    m = max(a.max(), b.max()) * 1.1; ax.plot([10, m], [10, m], "k--", lw=1, label="1:1 line")
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlim(8, m); ax.set_ylim(8, m); ax.set_aspect("equal")
    r = st(pair); ax.set_xlabel(f"{NM[B_]}, mm²"); ax.set_ylabel(f"{NM[A_]}, mm²"); ax.grid(alpha=.3)
    ax.set_title(f"{NM[A_]} vs {NM[B_]}: median {pct(r['median'])}, middle half {pct(r['q1'])} to {pct(r['q3'])} (n {r['n']})", fontsize=10); ax.legend(loc="upper left", fontsize=9)
fig.suptitle("Inside the same 60 mm square, each pair differs by a median of 6 to 16% and keeps the same plant order", fontsize=14)
foot(fig, "16 Dec 2026, chamber D6 (potato). Own scale. Both axes logarithmic, plants of 10 mm² and above. Rig photos 09:40:50 (against iPhonotype) and 10:00:50 (against Helios) UTC.")
fig.tight_layout(rect=(0, 0.03, 1, 0.94)); save(fig, "UU_F2_three_scatters_inside_square", "F2 [UU]: three 1:1 scatters inside the 60 mm square, own scale.")

# F3 median per tray: two panels (own cell | inside the 60 mm square); filled = own scale, hollow = tray-tag scale (palette rule)
T = R(f"{OUT}/tray_medians.csv"); TR = [1, 2, 3, 4, 5, 6, 7, 10, 19, 21, 27]
fig, axs = plt.subplots(1, 2, figsize=(16, 9), dpi=100, sharey=True)
for ax, (cut, ttl) in zip(axs, (("cell", "Each system's own cell"), ("sq", "Inside iPhonotype's 60 mm square"))):
    for pair, off in (("R-I", -0.25), ("R-H", 0), ("H-I", 0.25)):
        for sc, fill in (("own", True), ("tag", False)):
            rr = [r for r in T if r["pair"] == pair and r["cut"] == cut and r["scale"] == sc and r["min_piece"] == "4.0" and r["photo"] == HP[pair]]
            xs = [TR.index(int(r["tray"])) + off + (-0.04 if fill else 0.04) for r in rr]
            ax.plot(xs, [float(r["median_ratio_minus1"]) * 100 for r in rr], "o", color=COL[pair[0]], markerfacecolor=COL[pair[0]] if fill else "none", markersize=9, markeredgewidth=2,
                    label=f"{NM[pair[0]]} vs {NM[pair[2]]}, " + ("own scale" if fill else "tray-tag scale"))
    ax.axhline(0, color="k", lw=1); ax.set_xticks(range(11)); ax.set_xticklabels([f"tray {t}" for t in TR], fontsize=9, rotation=45); ax.set_title(ttl, fontsize=12); ax.grid(alpha=.3)
axs[0].set_ylabel("Median of (first ÷ second − 1) over the tray's plants, %"); axs[0].set_xlabel("Tray (tag number)"); axs[1].set_xlabel("Tray (tag number)")
axs[0].legend(ncol=1, fontsize=8, title="Colour = first system of the pair; filled = own scale, hollow = tray-tag scale")
fig.suptitle("The gap between systems varies by tray, from +5% to −24%, and cutting to the 60 mm square barely moves it", fontsize=13)
foot(fig, "16 Dec 2026, chamber D6. Rig photos 09:40:50 (against iPhonotype) and 10:00:50 (against Helios) UTC. Plants of 10 mm² and above; tray 27 has 8 pots.")
fig.tight_layout(rect=(0, 0.03, 1, 0.95)); save(fig, "UU_F3_median_per_tray", "F3 [UU]: median ratio per tray, three pairs; left own cell, right inside the square; filled own scale, hollow tray-tag scale.")

# F4 category shares (own cell)
cats = ["C1 leaves into neighbouring cells", "C3 rig image centre (< 1500 px)", "C4 iPhonotype leaf colour, top quarter", "C4 Helios share near cutoff, top quarter", "C5 soil share, top quarter", "C7 flagged at 09:35:50", "C2 size 10-50 mm2", "C2 size >500 mm2"]
short = ["leaves into\nnext cell", "rig image\ncentre", "iPhonotype\nleaf colour", "Helios near\ncutoff", "soil share\ntop quarter", "flagged\n09:35:50", "size\n10-50 mm²", "size\n>500 mm²"]
fig, axs = plt.subplots(1, 3, figsize=(16, 7), dpi=100, sharey=True)
for ax, (pair, ph) in zip(axs, (("R-I", headline), ("R-H", "1000"), ("H-I", ""))):
    rows = {r["category"]: r for r in CAT if r["pair"] == pair and (r["photo"] or "") == ph and r["category"] in cats}
    x = np.arange(len(cats)); w = 0.38
    vi = [float(rows[c]["share_beyond_in"]) * 100 if rows[c].get("share_beyond_in") else np.nan for c in cats]; vo = [float(rows[c]["share_beyond_out"]) * 100 if rows[c].get("share_beyond_out") else np.nan for c in cats]
    ax.bar(x - w / 2, vi, w, color=COL[pair[0]], label="plants in the category"); ax.bar(x + w / 2, vo, w, color="#bbbbbb", label="plants outside it")
    if pair == "H-I": ax.text(0.5, 0.5, "0 plants beyond noise in any category", transform=ax.transAxes, ha="center", fontsize=12)
    ax.set_xticks(x); ax.set_xticklabels([t.replace("\n", " ") for t in short], fontsize=8, rotation=35, ha="right"); ax.set_title(f"{NM[pair[0]]} vs {NM[pair[2]]}", fontsize=12); ax.grid(axis="y", alpha=.3); ax.legend(fontsize=9)
axs[0].set_ylabel("Share of plants whose gap is beyond noise, %")
fig.suptitle("Share of plants beyond noise, inside and outside each category; Helios against iPhonotype has no plant beyond noise in any category", fontsize=12)
foot(fig, "16 Dec 2026, chamber D6. Own cell, own scale, plants of 10 mm² and above. Noise: rig 5-minute change, iPhonotype view to view, Helios not measured; gaps with different clock times add the rig's measured change.")
fig.tight_layout(rect=(0, 0.05, 1, 0.93)); save(fig, "UU_F4_share_beyond_noise_by_category", "F4 [UU]: share of plants beyond the pair threshold, inside vs outside each category, per pair.")

# F9 scorecard table
SC = R(f"{OUT}/scorecard.csv"); md = open(f"{OUT}/results/three_way.md").read()
tagline = [l for l in md.split("\n") if l.startswith("| Pixel forest (rig) | ") and "H:" in l][0].split("|")
fig, ax = plt.subplots(figsize=(16, 6), dpi=100); ax.axis("off")
rows = []
for r, nm in zip(SC, ("R", "H", "I")):
    rows.append([r["system"], f"{float(r['median_over_median_of_three']):.2f}  ({float(r['q1']):.2f} to {float(r['q3']):.2f})", r["rank_agreement_others"].replace("R:", "pixel forest ").replace("H:", "Helios ").replace("I:", "iPhonotype ").replace(";", ", "),
                 f"{r['n_one_differs']} of {r['n_labelled']}", {"R": f"5-minute change, {float(NOI[5]['rig_5min_p95'])*100:.1f} to {float(NOI[1]['rig_5min_p95'])*100:.0f}% by size", "H": "not measured", "I": f"view to view, {min(float(r['iphonotype_view_to_view_p95']) for r in NOI[1:])*100:.0f} to {max(float(r['iphonotype_view_to_view_p95']) for r in NOI[1:])*100:.0f}% by size"}[nm],
                 {"R": "0.145% per mm", "H": "not known", "I": "up to about 9% at 15 mm"}[nm]])
t = ax.table(cellText=rows, colLabels=["System", "Median ÷ median of three\n(middle half)", "Rank agreement (Spearman)\nwith the other two", "Plants where it is\nthe one that differs", "Noise", "Height sensitivity"], loc="center", cellLoc="center")
t.auto_set_font_size(False); t.set_fontsize(11); t.scale(1, 3.2)
for i, nm in enumerate(("R", "H", "I")): t[(i + 1, 0)].set_facecolor(COL[nm]); t[(i + 1, 0)].get_text().set_color("white")
ax.set_title(f"Scorecard: the pixel forest is the one that differs on {SC[0]['n_one_differs']} of {SC[0]['n_labelled']} plants; the three agree on plant order (Spearman 0.98 or more)", fontsize=13)
foot(fig, "16 Dec 2026, chamber D6 (potato). Inside iPhonotype's 60 mm square, own scale, plants of 10 mm² and above; one differs = both of its pair gaps beyond threshold while the other two agree.")
save(fig, "UU_F9_scorecard", "F9 [UU]: scorecard, one row per system.")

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
