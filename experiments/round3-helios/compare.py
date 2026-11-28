"""Step 4: the comparison. Run only after the outlines are saved."""
import csv, json, sqlite3, statistics as st, sys

DB, KEY, MAN, RES, OUT = sys.argv[1:6]

area_px = {r['Label']: float(r['Area']) for r in csv.DictReader(open(RES))}
key = {r['blind_file']: r for r in csv.DictReader(open(KEY))}
man = {(m['tray_tag'], m['cell']): m for m in
       [{**m, 'tray_tag': str(m['tray_tag'])} for m in json.load(open(MAN))]}

# outline areas in mm2, per plant per camera
out = {}
for blind, k in key.items():
    stem = blind[:-4]
    if stem not in area_px:
        continue
    px = area_px[stem]
    plant = (k['tray_tag'], k['cell'])
    if k['camera'] == 'helios':
        mm2 = px / (float(k['helios_px_per_mm']) ** 2)
    else:
        mm2 = px * float(k['rig_mm2_per_px'])
    out.setdefault(plant, {})[k['camera']] = {'px': px, 'mm2': mm2, 'blind': stem}

c = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
rows = []
for plant in sorted(out, key=lambda p: (int(p[0]), p[1])):
    d = out[plant]
    if len(d) != 2:
        continue
    tag, cell = plant
    m = man[plant]
    cid = m['rig_capture_id']
    seg = c.execute('select area_mm2, grown_area_mm2, over_other_cells from cell_reading '
                    'where capture_id=? and tray_id=? and cell=?', (cid, int(tag), cell)).fetchone()
    if seg is None:
        print(f'no cell_reading row for tray {tag} cell {cell} in capture {cid}: skipped')
        continue
    cut, grown, over = seg
    r = {'tray_tag': int(tag), 'cell': cell, 'helios_tray': m['helios_tray'],
         'rig_outline_mm2': d['rig']['mm2'], 'helios_outline_mm2': d['helios']['mm2'],
         'cutoff_mm2': cut, 'grown_mm2': grown, 'over_other_cells': over,
         'helios_over_rig': d['helios']['mm2'] / d['rig']['mm2'],
         # 0.0 is a measured area, not a missing one: `if cut` would drop it from the
         # summary while keeping the plant in the other two, biasing them.
         'cutoff_over_outline': cut / d['rig']['mm2'] if cut is not None else None,
         'grown_over_outline': grown / d['rig']['mm2'] if grown is not None else None}
    rows.append(r)

def summ(key_):
    v = [r[key_] for r in rows if r[key_] is not None]
    return {'n': len(v), 'median': st.median(v), 'min': min(v), 'max': max(v),
            'sd': st.stdev(v) if len(v) > 1 else None}

res = {'plants': rows,
       'helios_over_rig': summ('helios_over_rig'),
       'grown_over_outline': summ('grown_over_outline'),
       'cutoff_over_outline': summ('cutoff_over_outline')}
json.dump(res, open(OUT, 'w'), indent=1)

print(f"{'tag':>4} {'cell':>5} {'rig out':>9} {'helios':>9} {'H/R':>6} {'grown':>9} {'g/out':>6} {'cutoff':>9} {'c/out':>6}")
def f(v, w, d):
    return f'{v:{w}.{d}f}' if v is not None else f'{"-":>{w}}'

for r in rows:
    print(f"{r['tray_tag']:>4} {r['cell']:>5} {f(r['rig_outline_mm2'],9,1)} {f(r['helios_outline_mm2'],9,1)} "
          f"{f(r['helios_over_rig'],6,3)} {f(r['grown_mm2'],9,1)} {f(r['grown_over_outline'],6,3)} "
          f"{f(r['cutoff_mm2'],9,1)} {f(r['cutoff_over_outline'],6,3)}")
print()
for k_ in ('helios_over_rig', 'grown_over_outline', 'cutoff_over_outline'):
    s = res[k_]
    print(f"{k_:>22}: n {s['n']}  median {s['median']:.3f}  range {s['min']:.3f} to {s['max']:.3f}"
          + (f"  sd {s['sd']:.3f}" if s['sd'] else ''))
