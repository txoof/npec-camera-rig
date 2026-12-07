"""Check for metrology log 35.22 (reference comparison): each tray paired from its own last usable photo.

Tray 4 is not read after 23 Nov 00:30 UTC, so it keeps capture 47526 (00:00:53). Trays 5, 6 and 7 were
read in lit, unexcluded photos from 08:32 to 10:10 UTC; each takes its last such photo before 10:11 with
all 19 plant cells. Reports n, Spearman, the ln-ln slope, the residual ANOVA and the CC groups' residuals.
Run after pair_dw.py:  python pair_dw_morning.py
"""
import csv, os, sqlite3
import numpy as np
from scipy import stats
H = os.path.dirname(os.path.abspath(__file__))
db = sqlite3.connect('file:/home/txoof/temp.nobackup/444-reprocess-app/rig.db?mode=ro', uri=True)
caps = {4: 47526}
for t in (5, 6, 7):
    caps[t] = db.execute("""select c.id from capture c join exclusion e on e.capture_id = c.id
        where c.experiment_id = 18 and e.name is null and c.taken_at >= '2026-11-23T08:00' and c.taken_at < '2026-11-23T10:11'
        and (select count(*) from cell_reading r where r.capture_id = c.id and r.tray_id = ? and r.holds = 'plant') = 19
        order by c.taken_at desc limit 1""", (t,)).fetchone()[0]
for t, c in caps.items():
    when = db.execute('select taken_at from capture where id = ?', (c,)).fetchone()[0]
    tot = db.execute("select sum(grown_area_mm2) from cell_reading where capture_id = ? and tray_id = ? and holds = 'plant'", (c, t)).fetchone()[0]
    tot0 = db.execute("select sum(grown_area_mm2) from cell_reading where capture_id = 47526 and tray_id = ? and holds = 'plant'", (t,)).fetchone()[0]
    print(f'tray {t}: capture {c} at {when}, total {tot:.0f} mm2 ({100 * (tot / tot0 - 1):+.1f}% against 00:00)')
rows = [{k.strip(): v for k, v in r.items()} for r in csv.DictReader(open(f'{H}/../data/dws.csv'))]  # header has 'Tray_number '
pl = []
for r in rows:
    if not r['DW'].strip(): continue
    t = int(r['Tray_number'])
    a = db.execute("select grown_area_mm2 from cell_reading where capture_id = ? and tray_id = ? and cell = ? and holds = 'plant'",
                   (caps[t], t, r['Position'])).fetchone()[0]
    pl.append((float(r['DW']), a, (r['Soil'], r['Nutrients'], r['Bacteria'])))
dw = np.array([p[0] for p in pl]); ar = np.array([p[1] for p in pl])
rho, p = stats.spearmanr(dw, ar); lr = stats.linregress(np.log(ar), np.log(dw))
res = np.log(dw) - lr.intercept - lr.slope * np.log(ar)
g = {}
for (k, e) in zip([p[2] for p in pl], res): g.setdefault(k, []).append(e)
F, pa = stats.f_oneway(*g.values())
print(f'n = {len(pl)}, Spearman rho = {rho:.3f} (p {p:.1e}), slope b = {lr.slope:.3f}, residual ANOVA F = {F:.2f} p = {pa:.1e}')
for s in ['+C', '-C', 'Fl43', 'Fl55', 'Gld12', 'Ze96']:
    print(f'  {s} CC mean residual {np.mean(g[(s, "C", "C")]):+.3f}')
