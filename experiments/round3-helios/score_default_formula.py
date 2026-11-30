"""Score default_formula.py's areas against the hand outlines (35.2's ground truth), for all
four image sets: rig before, rig after, Helios raw, Helios corrected (#589).

Tray 7 cell C3 is the known-area calibration square moved there 5 Nov (metrology log 24.4), not
a plant (make_crops.py's CHOSEN list, same exclusion as the rest of round 3). Kept in the output
under 'square', reported apart from the 9-plant summary, the same way summary.py keeps it apart.

    python score_default_formula.py crops/blind_key.csv outlines/imagej_results.csv \
        crops/manifest.json default_formula.csv out.json
"""
import csv
import json
import statistics as st
import sys

KEY, RES, MAN, FORMULA, OUT = sys.argv[1:6]
SQUARE = ('7', 'C3')

area_px = {r['Label']: float(r['Area']) for r in csv.DictReader(open(RES))}
key = {r['blind_file']: r for r in csv.DictReader(open(KEY))}
man = {(m['tray_tag'], m['cell']): m for m in
       [{**m, 'tray_tag': str(m['tray_tag'])} for m in json.load(open(MAN))]}

# outline area in mm2, per plant per camera (35.2's ground truth)
outline_mm2 = {}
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
    outline_mm2.setdefault(plant, {})[k['camera']] = mm2

formula = {}
for r in csv.DictReader(open(FORMULA)):
    plant = (r['tray_tag'], r['cell'])
    formula.setdefault(plant, {}).setdefault((r['camera'], r['role']), []).append(float(r['area_mm2']))

GROUPS = [('rig', 'before'), ('rig', 'after'), ('helios', 'corrected'), ('helios', 'raw')]
rows, square_rows = [], []
for plant in sorted(outline_mm2, key=lambda p: (int(p[0]), p[1])):
    if plant not in man:
        continue
    truth = outline_mm2[plant]
    if 'rig' not in truth or 'helios' not in truth:
        continue
    r = {'tray_tag': int(plant[0]), 'cell': plant[1],
         'rig_outline_mm2': truth['rig'], 'helios_outline_mm2': truth['helios']}
    ok = True
    for cam, role in GROUPS:
        vals = formula.get(plant, {}).get((cam, role))
        if not vals:
            ok = False
            continue
        area = vals[0]  # one tray/cell/role combination -> one area
        r[f'{cam}_{role}_mm2'] = area
        r[f'{cam}_{role}_over_outline'] = area / truth[cam]
    if not ok:
        print(f'tray {plant[0]} cell {plant[1]}: missing a formula result, row kept partial')
    (square_rows if plant == SQUARE else rows).append(r)


def summ(vals):
    v = [x for x in vals if x is not None]
    if not v:
        return {'n': 0}
    return {'n': len(v), 'median': st.median(v), 'min': min(v), 'max': max(v),
            'sd': st.stdev(v) if len(v) > 1 else None}


summary = {f'{cam}_{role}_over_outline': summ([r.get(f'{cam}_{role}_over_outline') for r in rows])
           for cam, role in GROUPS}
res = {'plants': rows, 'square': square_rows, 'summary': summary}
json.dump(res, open(OUT, 'w'), indent=1)

print(f"{'tag':>4} {'cell':>5}", *(f'{c[0][:1]}{c[1][:3]:>7}' for c in GROUPS))
for r in rows:
    print(f"{r['tray_tag']:>4} {r['cell']:>5}",
          *(f"{r.get(f'{cam}_{role}_over_outline', float('nan')):>8.3f}" for cam, role in GROUPS))
print()
for cam, role in GROUPS:
    s = summary[f'{cam}_{role}_over_outline']
    if s['n']:
        print(f"{cam} {role:>9}: n {s['n']}  median {s['median']:.3f}  range {s['min']:.3f} to {s['max']:.3f}"
              + (f"  sd {s['sd']:.3f}" if s['sd'] else ''))
    else:
        print(f'{cam} {role:>9}: no rows')
if square_rows:
    print('\nknown-area square (tray 7, C3), kept separate:')
    for r in square_rows:
        for cam, role in GROUPS:
            v = r.get(f'{cam}_{role}_over_outline')
            if v is not None:
                print(f"  {cam} {role}: {v:.3f} of the outline")
