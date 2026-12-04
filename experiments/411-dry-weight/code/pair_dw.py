"""Experiment 18, issue #411: pair each potato plant's dry weight (DW) with the rig's
plant area just before the trays 4-7 harvest of 23 Nov 2026.

A research script (reference comparison, metrology log 35.22): no error bands, no metrology.  Reads
data/dws.csv (made by xlsx_to_csv.py) and the experiment 18 rig.db (read only).
Writes results/dw_area.csv, results/dw_stats.txt and docs/figures/35.22/dw_vs_area.png.
Run:  python -I code/pair_dw.py
All rig times are UTC.  DW unit is as given by the researcher (not stated).
"""
import csv, sqlite3, statistics
from datetime import datetime, timedelta
from pathlib import Path
import numpy as np
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent.parent
DB = "/home/txoof/temp.nobackup/444-reprocess-app/rig.db"
FIG = HERE.parent.parent / "docs" / "figures" / "35.22" / "dw_vs_area.png"
EXP, TRAYS, DAY = 18, (4, 5, 6, 7), "2026-11-23"
out = []
def say(s=""):
    out.append(s); print(s)

# ---- DW table ----
rows = []
with open(HERE / "data" / "dws.csv") as f:
    for r in csv.DictReader(f):
        rows.append({k.strip(): v.strip() for k, v in r.items()})
blank = [r for r in rows if r["DW"] == ""]
say(f"DW rows read: {len(rows)}; blank DW (excluded): {len(blank)}")
for r in blank:
    say(f"  blank DW: tray {r['Tray_number']} {r['Position']} sample {r['Sample']} soil {r['Soil']} "
        f"nutrients {r['Nutrients']} bacteria {r['Bacteria']} replicate {r['Replicate']}")
dash = [r for r in rows if r["Replicate"] == "-"]
say(f"Rows with Replicate '-': {len(dash)}: " + "; ".join(
    f"tray {r['Tray_number']} {r['Position']} {r['Sample']} (Soil {r['Soil']}, Nutrients {r['Nutrients']}, "
    f"Bacteria {r['Bacteria']}, DW '{r['DW']}')" for r in dash))
rows = [r for r in rows if r["DW"] != ""]
say(f"Plants kept: {len(rows)}")

# ---- rig.db ----
con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
caps = con.execute("""SELECT c.id, c.taken_at, e.name FROM capture c JOIN exclusion e ON e.capture_id=c.id
                      WHERE c.experiment_id=? ORDER BY c.taken_at""", (EXP,)).fetchall()
t_of = {i: datetime.fromisoformat(t) for i, t, _ in caps}
usable = {i for i, _, n in caps if n is None}
def trays_in(cap):
    """{tray: number of plant cells with a grown area}"""
    return dict(con.execute("""SELECT tray_id, count(grown_area_mm2) FROM cell_reading
        WHERE capture_id=? AND tray_id IN (4,5,6,7) AND holds='plant' GROUP BY tray_id""", (cap,)).fetchall())
def tray_sum(cap):
    return dict(con.execute("""SELECT tray_id, sum(grown_area_mm2) FROM cell_reading
        WHERE capture_id=? AND tray_id IN (4,5,6,7) AND holds='plant' GROUP BY tray_id""", (cap,)).fetchall())
NCELL = 19

# ---- harvest start: first 23 Nov photo that has tray readings but a tray is missing or collapsed ----
day = [(i, t) for i, t, _ in caps if t.startswith(DAY)]  # t is the ISO text
prev_full = None
harvest = None
for i, t in day:
    tr = trays_in(i)
    if not tr:
        continue            # no tray readings at all (lights off)
    if set(tr) != set(TRAYS) or any(n < NCELL for n in tr.values()):
        harvest = i; break
say()
say(f"Harvest-start photo (first {DAY} photo with tray readings where a tray is missing): "
    f"capture {harvest} at {t_of[harvest]:%Y-%m-%d %H:%M:%S} UTC, exclusion "
    f"{dict((i,n) for i,_,n in caps)[harvest]}, trays present {sorted(trays_in(harvest))}")
# last usable photo strictly before it with all four trays complete and areas normal
cands = [i for i, _, n in caps if i in usable and t_of[i] < t_of[harvest]
         and trays_in(i) == {k: NCELL for k in TRAYS}]
last = cands[-1]
say(f"Last usable photo before it with all 4 trays x {NCELL} cells: capture {last} at {t_of[last]:%Y-%m-%d %H:%M:%S} UTC")
# normality: each cell vs photo ~1 h earlier
hour_ago = max((i for i in cands if t_of[i] <= t_of[last] - timedelta(hours=1)), key=lambda i: t_of[i])
say(f"Comparison photo about 1 h earlier: capture {hour_ago} at {t_of[hour_ago]:%Y-%m-%d %H:%M:%S} UTC")
def cells(cap):
    return {(t, c): a for t, c, a in con.execute("""SELECT tray_id, cell, grown_area_mm2 FROM cell_reading
        WHERE capture_id=? AND tray_id IN (4,5,6,7) AND holds='plant'""", (cap,))}
a_last, a_prev = cells(last), cells(hour_ago)
ratios = {k: a_last[k] / a_prev[k] for k in a_last if a_prev.get(k)}
rv = np.array(list(ratios.values()))
say(f"Cell area ratio last/1 h earlier over {len(rv)} cells: min {rv.min():.3f}, median {np.median(rv):.3f}, max {rv.max():.3f}")
ts_l, ts_p = tray_sum(last), tray_sum(hour_ago)
say("Tray total area last photo / 1 h earlier: " + ", ".join(f"tray {k}: {ts_l[k]:.0f}/{ts_p[k]:.0f} mm2 ({ts_l[k]/ts_p[k]:.3f})" for k in TRAYS))
say("Cells with area ratio < 0.8 or > 1.2: " + (", ".join(f"{k} {v:.2f}" for k, v in ratios.items() if v < .8 or v > 1.2) or "none"))
# tray presence timeline on harvest day (usable photos), for the record
say("Tray presence on the harvest day (every 30th photo with readings):")
n = 0
for i, t in day:
    tr = trays_in(i)
    if tr:
        n += 1
        if n % 30 == 1:
            say(f"  {t_of[i]:%H:%M} UTC capture {i} excl {dict((a,b) for a,_,b in caps)[i]} trays {sorted(tr)}")

# 2 h median over usable photos up to and including the last
win = [i for i in usable if t_of[last] - timedelta(hours=2) < t_of[i] <= t_of[last]]
say(f"2 h window ({t_of[last]-timedelta(hours=2):%H:%M} to {t_of[last]:%H:%M} UTC, {t_of[last]:%d %b}): {len(win)} usable photos")
ph = ",".join("?" * len(win))
series = {}
for t, c, a in con.execute(f"""SELECT tray_id, cell, grown_area_mm2 FROM cell_reading WHERE capture_id IN ({ph})
        AND tray_id IN (4,5,6,7) AND holds='plant' AND grown_area_mm2 IS NOT NULL""", win):
    series.setdefault((t, c), []).append(a)
last_rd = {(t, c): (a, i, o) for t, c, a, i, o in con.execute("""SELECT tray_id, cell, grown_area_mm2, capture_id,
        grown_over_other_cells FROM cell_reading WHERE capture_id=? AND tray_id IN (4,5,6,7) AND holds='plant'""", (last,))}

# ---- pair ----
plants = []
miss = []
for r in rows:
    k = (int(r["Tray_number"]), r["Position"])
    if k not in last_rd or last_rd[k][0] is None:
        miss.append(r); continue
    a, cid, over = last_rd[k]
    plants.append(dict(tray=k[0], cell=k[1], sample=r["Sample"], soil=r["Soil"], nutrients=r["Nutrients"],
        bacteria=r["Bacteria"], replicate=r["Replicate"], DW=float(r["DW"]), area=a,
        area_med2h=statistics.median(series[k]), capture_id=cid, over=over, n_med=len(series[k])))
say(f"Plants paired: {len(plants)}; DW rows with no rig reading on that photo: {len(miss)}")
for r in miss: say(f"  no reading: tray {r['Tray_number']} {r['Position']} {r['Sample']}")
with open(HERE / "results" / "dw_area.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["tray", "cell", "sample", "soil", "nutrients", "bacteria", "replicate", "DW",
                "grown_area_mm2_last_photo", "grown_area_mm2_median_2h", "capture_id", "over_other_cells"])
    for p in plants:
        w.writerow([p["tray"], p["cell"], p["sample"], p["soil"], p["nutrients"], p["bacteria"], p["replicate"],
                    p["DW"], p["area"], p["area_med2h"], p["capture_id"], p["over"]])
from collections import Counter
say(f"over_other_cells flagged (grown_over_other_cells=1) among paired plants: {sum(1 for p in plants if p['over'])}")
for p in plants:
    if p["over"]: say(f"  tray {p['tray']} {p['cell']} {p['sample']} area {p['area']:.0f} DW {p['DW']:g}")
srt = sorted(plants, key=lambda p: p["area"])
say("Smallest 5 areas (mm2): " + "; ".join(f"t{p['tray']}{p['cell']} {p['area']:.0f} (DW {p['DW']:g})" for p in srt[:5]))
say("Largest 3 areas (mm2): " + "; ".join(f"t{p['tray']}{p['cell']} {p['area']:.0f} (DW {p['DW']:g})" for p in srt[-3:]))
for key in ("area", "area_med2h"):
    if any(p[key] <= 0 for p in plants): say(f"WARNING zero/negative {key}")

# ---- statistics ----
def fit_block(key, label):
    x = np.array([p[key] for p in plants]); y = np.array([p["DW"] for p in plants])
    lx, ly = np.log(x), np.log(y)
    n = len(x)
    pr, pp = stats.pearsonr(lx, ly)
    sr, sp = stats.spearmanr(x, y)
    lr = stats.linregress(lx, ly)
    tcrit = stats.t.ppf(.975, n - 2)
    c = (x * y).sum() / (x * x).sum()
    rmse = np.sqrt(((y - c * x) ** 2).mean())
    say(); say(f"=== All plants, {label} ===")
    say(f"n = {n}")
    say(f"Pearson r (ln DW vs ln area) = {pr:.4f} (p = {pp:.3g}); r^2 = {pr**2:.4f}")
    say(f"Spearman rho (DW vs area) = {sr:.4f} (p = {sp:.3g})")
    say(f"ln DW = a + b ln area: a = {lr.intercept:.4f}, b = {lr.slope:.4f} +/- {tcrit*lr.stderr:.4f} (95% CI {lr.slope-tcrit*lr.stderr:.4f} to {lr.slope+tcrit*lr.stderr:.4f}); residual SD of ln DW = {np.sqrt(((ly-lr.intercept-lr.slope*lx)**2).sum()/(n-2)):.4f}")
    say(f"Straight line through zero: DW = {c:.6g} x area; RMSE {rmse:.2f} (DW units), mean DW {y.mean():.2f}")
    res = ly - lr.intercept - lr.slope * lx
    return x, y, lx, ly, lr, res
x, y, lx, ly, lr, res = fit_block("area", f"last usable photo (capture {last})")
sd = res.std(ddof=2)
say("Outliers (|standardised residual| > 2): " + (", ".join(
    f"t{p['tray']}{p['cell']} {p['sample']} area {p['area']:.0f} DW {p['DW']:g} z={r/sd:+.2f}" for p, r in zip(plants, res) if abs(r / sd) > 2) or "none"))
x2, y2, lx2, ly2, lr2, res2 = fit_block("area_med2h", "median of usable photos in the 2 h before (incl.) the last photo")

CC = ["+C", "-C", "Fl43", "Fl55", "Gld12", "Ze96"]
def group_table(resid, key, label):
    g = {}
    for p, r in zip(plants, resid):
        g.setdefault((p["soil"], p["nutrients"], p["bacteria"]), []).append((p, r))
    say(); say(f"=== Treatment groups (Soil, Nutrients, Bacteria), n >= 3, {label} ===")
    say("group | CC? | n | mean DW | mean area mm2 | mean ln-DW residual | SE")
    sel = []
    for k in sorted(g):
        v = g[k]
        if len(v) < 3: continue
        rs = np.array([r for _, r in v])
        mdw = np.mean([p["DW"] for p, _ in v]); mar = np.mean([p[key] for p, _ in v])
        flag = "CC" if k[1] == "C" and k[2] == "C" and k[0] in CC else ""
        say(f"{k[0]},{k[1]},{k[2]} | {flag} | {len(v)} | {mdw:.1f} | {mar:.0f} | {rs.mean():+.3f} | {rs.std(ddof=1)/np.sqrt(len(v)):.3f}")
        sel.append((k, mdw, mar, rs))
    small = [k for k, v in g.items() if len(v) < 3]
    say("Groups with n < 3 (not tabled): " + "; ".join(f"{','.join(k)} (n={len(g[k])})" for k in sorted(small)))
    rho, p = stats.spearmanr([s[1] for s in sel], [s[2] for s in sel])
    say(f"Spearman rank agreement, group mean DW vs group mean area over {len(sel)} groups: rho = {rho:.3f} (p = {p:.3g})")
    cc = [s for s in sel if s[0][1] == "C" and s[0][2] == "C"]
    if len(cc) >= 3:
        rho, p = stats.spearmanr([s[1] for s in cc], [s[2] for s in cc])
        say(f"  CC groups only ({len(cc)}): rho = {rho:.3f} (p = {p:.3g})")
    F, pa = stats.f_oneway(*[s[3] for s in sel])
    say(f"One-way ANOVA of ln-DW residuals between {len(sel)} groups: F = {F:.3f}, p = {pa:.3g}")
group_table(res, "area", "last usable photo")
group_table(res2, "area_med2h", "2 h median")
(HERE / "results" / "dw_stats.txt").write_text("\n".join(out) + "\n")

# ---- figure ----
style = {"+C": ("#257de0", "o"), "-C": ("#f47230", "s"), "Fl43": ("#00b894", "^"),
         "Fl55": ("#f2a600", "D"), "Gld12": ("#ee7fac", "v"), "Ze96": ("#008a17", "P")}
fig, ax = plt.subplots(figsize=(9, 6), dpi=110)
oth = [p for p in plants if not (p["nutrients"] == "C" and p["bacteria"] == "C")]
ax.scatter([p["area"] for p in oth], [p["DW"] for p in oth], s=34, c="#b5b5b5", marker="o", edgecolors="#888", linewidths=.5,
           label=f"Other treatments (n={len(oth)})")
for s, (col, m) in style.items():
    pp = [p for p in plants if p["soil"] == s and p["nutrients"] == "C" and p["bacteria"] == "C"]
    ax.scatter([p["area"] for p in pp], [p["DW"] for p in pp], s=60, c=col, marker=m, edgecolors="#191919", linewidths=.6,
               label=f"Soil {s}, nutrients C, bacteria C (n={len(pp)})")
xs = np.linspace(x.min() * .9, x.max() * 1.1, 50)
ax.plot(xs, np.exp(lr.intercept + lr.slope * np.log(xs)), c="#191919", lw=1.4,
        label=f"Fit: ln DW = {lr.intercept:.2f} + {lr.slope:.2f} ln area (all {len(plants)})")
ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xlabel("Rig area before harvest, mm² (grow from leaf cores)")
ax.set_ylabel("Dry weight (unit as given by the researcher)")
ax.set_title("Experiment 18, trays 4-7: dry weight against the rig's area before harvest (23 Nov)", fontsize=11)
ax.grid(True, which="both", c="#e7e7e7", lw=.6); ax.legend(fontsize=8, loc="lower right", frameon=True)
for s in ("top", "right"): ax.spines[s].set_visible(False)
fig.tight_layout(); FIG.parent.mkdir(parents=True, exist_ok=True); fig.savefig(FIG)
print("figure", FIG, FIG.stat().st_size, "bytes")
