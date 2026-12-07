"""Pilot spread of grow from leaf cores against the #589 hand outlines (metrology log 61).

Reads ../results/pilot_results.csv (hand areas from run.py) and grown_plant_px from rig.db (read
only), writes ../results/pilot_grown_results.csv and prints r's range and spread per date.
Run: python pilot_grown.py
"""
import csv, os, sqlite3, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__))
DB = '/home/txoof/temp.nobackup/444-reprocess-app/rig.db'
db = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
rows = [r for r in csv.DictReader(open(f'{HERE}/../results/pilot_results.csv')) if r['benchmark'] != '1']
out = []
for r in rows:
    g = db.execute('select grown_plant_px from cell_reading where capture_id=? and tray_id=? and cell=?',
                   (r['capture_id'], r['tray'], r['cell'])).fetchone()[0]
    out.append({**{k: r[k] for k in ('date', 'photo', 'capture_id', 'tray', 'cell', 'hand_area')},
                'grown_px': g, 'r_grown': g / float(r['hand_area'])})
with open(f'{HERE}/../results/pilot_grown_results.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
for name, sel in [('6 Nov', lambda d: d == '2026-11-06'), ('12 Nov', lambda d: d.startswith('2026-11-12'))]:
    v = [o['r_grown'] for o in out if sel(o['date'])]
    print(name, len(v), 'r %.3f to %.3f' % (min(v), max(v)), 'spread %.1f%%' % (100 * st.stdev(v) / st.mean(v)))
