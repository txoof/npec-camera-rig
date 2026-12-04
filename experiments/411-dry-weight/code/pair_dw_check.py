"""Experiment 18, #411: sensitivity pairings A and B, appended to results/dw_stats.txt.
Run after pair_dw.py.  A: usable photo nearest 2026-11-22 13:00 UTC with all four trays (19 cells each).
B: per tray, last usable 23 Nov photo before 13:30 UTC with that tray read with all 19 cells
and a tray total of at least 50% of its A total (otherwise an emptied tray, area ~0, qualifies)."""
import csv, sqlite3
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
from scipy import stats
HERE = Path(__file__).resolve().parent.parent
DB = "/home/txoof/temp.nobackup/444-reprocess-app/rig.db"
T = (4, 5, 6, 7); NC = 19
con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
caps = con.execute("""SELECT c.id,c.taken_at FROM capture c JOIN exclusion e ON e.capture_id=c.id
    WHERE c.experiment_id=18 AND e.name IS NULL ORDER BY c.taken_at""").fetchall()
tm = {i: datetime.fromisoformat(t) for i, t in caps}
def cells(cap):
    return {(t, c): a for t, c, a in con.execute("""SELECT tray_id,cell,grown_area_mm2 FROM cell_reading
      WHERE capture_id=? AND tray_id IN (4,5,6,7) AND holds='plant'""", (cap,))}
def present(cap):
    d = {}
    for (t, c), a in cells(cap).items():
        if a is not None: d[t] = d.get(t, 0) + 1
    return d
def totals(cd):
    s = {}
    for (t, c), a in cd.items():
        if a is not None: s[t] = s.get(t, 0) + a
    return s
out = ["", "=" * 70, "SENSITIVITY PAIRINGS A and B (pair_dw_check.py)", "=" * 70]
def say(s=""): out.append(s)
# A
tgt = datetime(2026, 11, 22, 13, 0, tzinfo=timezone.utc)
full = [i for i, _ in caps if present(i) == {k: NC for k in T}]
A = min((i for i in full if abs((tm[i] - tgt).total_seconds()) < 6 * 3600), key=lambda i: abs((tm[i] - tgt).total_seconds()))
say(f"A: capture {A} at {tm[A]:%Y-%m-%d %H:%M:%S} UTC (nearest usable 4-tray photo to 22 Nov 13:00)")
cA = cells(A); tA = totals(cA)
# B
lim = datetime(2026, 11, 23, 13, 30, tzinfo=timezone.utc); lo = datetime(2026, 11, 23, tzinfo=timezone.utc)
B = {}
for i, _ in caps:
    if lo <= tm[i] < lim:
        tot = totals(cells(i))
        for t, n in present(i).items():
            # guard: an emptied tray still reads 19 cells at ~0 area; require >= 50% of its A total
            if n == NC and tot[t] >= 0.5 * tA[t]: B[t] = i
cB = {}; tB = {}
for t in T:
    cd = {k: v for k, v in cells(B[t]).items() if k[0] == t}
    cB.update(cd); tB[t] = totals(cd)[t]
P = [i for i, _ in caps if tm[i] <= datetime(2026, 11, 23, 0, 1, tzinfo=timezone.utc)][-1]
cP = cells(P); tP = totals(cP)
say("B per tray: " + "; ".join(f"tray {t} capture {B[t]} at {tm[B[t]]:%H:%M:%S} UTC" for t in T))
say("Tray totals, mm2 (grown area):")
say(f"  {'tray':5}{'primary 00:00 23 Nov':>22}{'A 22 Nov':>12}{'B':>10}   B vs A")
for t in T:
    r = tB[t] / tA[t] - 1
    say(f"  {t:<5}{tP[t]:>22.0f}{tA[t]:>12.0f}{tB[t]:>10.0f}   {r:+.1%}" + ("  FLAG >15%" if abs(r) > .15 else "")
        + f"   (primary vs A {tP[t]/tA[t]-1:+.1%})")
rows = [r for r in csv.DictReader(open(HERE / "results" / "dw_area.csv"))]
CC = ["+C", "-C", "Fl43", "Fl55", "Gld12", "Ze96"]
summary = {}
def block(name, cd):
    pl = [(r, float(r["DW"]), cd[(int(r["tray"]), r["cell"])]) for r in rows]
    zero = [f"t{r['tray']}{r['cell']} (DW {d:g})" for r, d, a in pl if a <= 0]
    if zero:
        say(); say(f"Pairing {name}: {len(zero)} plants with area 0 are dropped from the ln fits (Spearman and groups use the rest): " + ", ".join(zero))
        pl = [q for q in pl if q[2] > 0]
    x = np.array([p[2] for p in pl]); y = np.array([p[1] for p in pl]); lx, ly = np.log(x), np.log(y); n = len(x)
    pr, _ = stats.pearsonr(lx, ly); sr, sp = stats.spearmanr(x, y); lr = stats.linregress(lx, ly)
    ci = stats.t.ppf(.975, n - 2) * lr.stderr
    say(); say(f"=== All plants, pairing {name} ===")
    say(f"n = {n}; Pearson r (ln-ln) = {pr:.4f}; Spearman rho = {sr:.4f} (p {sp:.3g}); b = {lr.slope:.4f} +/- {ci:.4f} (95% CI {lr.slope-ci:.4f} to {lr.slope+ci:.4f}); a = {lr.intercept:.4f}")
    res = ly - lr.intercept - lr.slope * lx
    g = {}
    for (r, _, _), e in zip(pl, res): g.setdefault((r["soil"], r["nutrients"], r["bacteria"]), []).append(e)
    gm = {}
    for (r, d, a) in pl: gm.setdefault((r["soil"], r["nutrients"], r["bacteria"]), []).append((d, a))
    say("group | n | mean DW | mean area | mean ln-DW residual | SE")
    sel = []
    for k in sorted(g):
        if len(g[k]) < 3: continue
        e = np.array(g[k]); md = np.mean([v[0] for v in gm[k]]); ma = np.mean([v[1] for v in gm[k]])
        say(f"{','.join(k)}{' (CC)' if k[1]=='C' and k[2]=='C' else ''} | {len(e)} | {md:.1f} | {ma:.0f} | {e.mean():+.3f} | {e.std(ddof=1)/np.sqrt(len(e)):.3f}")
        sel.append((k, md, ma, e))
    rho, p = stats.spearmanr([s[1] for s in sel], [s[2] for s in sel])
    F, pa = stats.f_oneway(*[s[3] for s in sel])
    say(f"Group rank agreement (mean DW vs mean area, {len(sel)} groups): rho = {rho:.3f} (p {p:.3g})")
    say(f"One-way ANOVA of residuals: F = {F:.3f}, p = {pa:.3g}")
    signs = {s[0][0]: ("+" if s[3].mean() > 0 else "-") for s in sel if s[0][1] == "C" and s[0][2] == "C"}
    summary[name] = (n, sr, lr.slope, pa, rho, signs)
block("A (22 Nov ~13:00)", cA)
block("B (per tray, last before 13:30)", cB)
# primary and 2 h median from dw_area.csv for the comparison table
def fromcsv(col):
    return {(int(r["tray"]), r["cell"]): float(r[col]) for r in rows}
block("primary (00:00, re-run for table)", fromcsv("grown_area_mm2_last_photo"))
block("2 h median (re-run for table)", fromcsv("grown_area_mm2_median_2h"))
say(); say("=== Comparison ===")
say("pairing | n | Spearman | b | ANOVA p | group rho | CC residual signs (" + " ".join(CC) + ")")
for k, (n, sr, b, pa, rho, s) in summary.items():
    say(f"{k} | {n} | {sr:.3f} | {b:.3f} | {pa:.2g} | {rho:.3f} | " + " ".join(s[c] for c in CC))
p = HERE / "results" / "dw_stats.txt"
txt = p.read_text().split("\n" + "=" * 70)[0].rstrip("\n") + "\n"
p.write_text(txt + "\n".join(out) + "\n")
print("\n".join(out))

# per-tray Spearman, primary vs B (which tray breaks B)
extra = ["", "Per-tray Spearman rho (DW vs area): tray | n | primary | B"]
pc, bc = fromcsv("grown_area_mm2_last_photo"), cB
for t in T:
    ks = [(int(r["tray"]), r["cell"]) for r in rows if int(r["tray"]) == t]
    d = [float(r["DW"]) for r in rows if int(r["tray"]) == t]
    extra.append(f"  tray {t} | {len(ks)} | {stats.spearmanr([pc[k] for k in ks], d)[0]:+.2f} | {stats.spearmanr([bc[k] for k in ks], d)[0]:+.2f}")
print("\n".join(extra))
p.write_text(p.read_text() + "\n".join(extra) + "\n")
