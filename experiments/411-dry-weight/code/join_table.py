"""Dry weight beside the Helios and rig areas of #589's comparison table (metrology log 35.22).

Joins ../results/dw_area.csv (dry weight, rig area before harvest) with
../../round3-helios/all_plants.csv (rule A areas, rig photo before the scan and Helios, 6 and 12 Nov)
and the app's grow from leaf cores on those same rig photos (rig.db, read only).
Writes ../results/dw_table.csv and prints Spearman rho of dry weight against each area.
Run: python join_table.py
"""
import csv, os, sqlite3
from scipy import stats
H = os.path.dirname(os.path.abspath(__file__))
R3 = f'{H}/../../round3-helios'
dw = list(csv.DictReader(open(f'{H}/../results/dw_area.csv')))
ap = {(r['date'], r['tray'], r['cell']): r for r in csv.DictReader(open(f'{R3}/all_plants.csv'))}
db = sqlite3.connect('file:/home/txoof/temp.nobackup/444-reprocess-app/rig.db?mode=ro', uri=True)
# the rig photo before the scan, per tray and date, as #589 used it (all_plants.csv rig_before_photo)
def grown(d, tray, cell):
    a = ap.get((d, tray, cell))
    if not a: return ''
    stem = a['rig_before_photo'][:10] + '/' + a['rig_before_photo'][11:]  # 2026-11-06_092753_629904 -> 2026-11-06/092753_629904
    q = db.execute('select c.grown_area_mm2 from cell_reading c join capture k on k.id = c.capture_id '
                   "where k.experiment_id = 18 and substr(k.path, -length(?)) = ? "
                   "and c.tray_id = ? and c.cell = ? and c.holds = 'plant' order by k.id",
                   ('/' + stem, '/' + stem, int(tray), cell)).fetchall()
    assert len(q) <= 1, (stem, tray, cell, len(q))
    q = q[0] if q else None
    return q[0] if q else ''
out = []
for r in dw:
    row = {k: r[k] for k in ('tray', 'cell', 'sample', 'soil', 'nutrients', 'bacteria', 'DW')}
    row['rig_grown_mm2_23nov'] = r['grown_area_mm2_last_photo']
    for d, tag in (('2026-11-06', '6nov'), ('2026-11-12', '12nov')):
        a = ap.get((d, r['tray'], r['cell']))
        row[f'rig_ruleA_mm2_{tag}'] = a['rig_before_mm2'] if a else ''
        row[f'helios_ruleA_mm2_{tag}'] = a['helios_mm2'] if a else ''
        row[f'rig_grown_mm2_{tag}'] = grown(d, r['tray'], r['cell'])
    out.append(row)
with open(f'{H}/../results/dw_table.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
for col in [c for c in out[0] if c.endswith('mm2') or 'mm2_' in c]:
    pairs = [(float(o['DW']), float(o[col])) for o in out if o[col] not in ('', None)]
    rho, p = stats.spearmanr(*zip(*pairs))
    print(f'{col:24s} n={len(pairs):2d} Spearman rho={rho:.3f} p={p:.1e}')
