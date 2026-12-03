"""Score default_formula.py's areas against the hand outlines (35.2's ground truth), for all
four image sets: rig before, rig after, Helios raw, Helios corrected (#589).

Both cameras scanned every tray twice, 6 and 12 November. The hand outlines (35.2) were drawn
from the 12 November crops only (manifest.json's `rig_capture_id`, `helios_source`). Every
formula row is matched to that same date, from `bracket.json` (which capture ids belong to which
date) -- taking "whichever row comes first" silently scored most plants against the wrong date's
photo, a week of growth away from the one the outline was drawn on (Aaron, 2026-11-30).

Tray 7 cell C3 is the known-area calibration square moved there 5 Nov (metrology log 24.4), not
a plant (make_crops.py's CHOSEN list, same exclusion as the rest of round 3). Kept in the output
under 'square', reported apart from the 9-plant summary, the same way summary.py keeps it apart.

"Nearest" is whichever of the rig's before/after photos is closer in time to the actual Helios
scan for that tray -- not always "before", the one the outline happens to be drawn from (Aaron,
2026-11-30: "use the photos as close as possible to when the trays went through Helios").

    python score_default_formula.py crops/blind_key.csv outlines/imagej_results.csv \
        crops/manifest.json bracket.json pairs.json default_formula.csv out.json
"""
import csv
import json
import os
import statistics as st
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from default_formula import nearest_role

KEY, RES, MAN, BRACKET, PAIRS, FORMULA, OUT = sys.argv[1:8]
SQUARE = ('7', 'C3')

brackets = json.load(open(BRACKET))
pairs = json.load(open(PAIRS))

# capture_id -> date, both rig roles, from bracket.json (every tray, both dates)
CID_DATE = {}
for b in brackets:
    CID_DATE[b['before_id']] = b['date']
    CID_DATE[b['after_id']] = b['date']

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
    formula.setdefault(plant, {}).setdefault((r['camera'], r['role'], r['date']), []).append(float(r['area_mm2']))

GROUPS = [('rig', 'before'), ('rig', 'after'), ('helios', 'corrected'), ('helios', 'raw')]
rows, square_rows = [], []
for plant in sorted(outline_mm2, key=lambda p: (int(p[0]), p[1])):
    if plant not in man:
        continue
    truth = outline_mm2[plant]
    if 'rig' not in truth or 'helios' not in truth:
        continue
    target_date = CID_DATE[int(man[plant]['rig_capture_id'])]
    nearest, sec_before, sec_after = nearest_role(int(plant[0]), target_date, pairs, brackets)
    r = {'tray_tag': int(plant[0]), 'cell': plant[1], 'date': target_date,
         'nearest_role': nearest, 'nearest_before_s': round(sec_before), 'nearest_after_s': round(sec_after),
         'rig_outline_mm2': truth['rig'], 'helios_outline_mm2': truth['helios']}
    ok = True
    for cam, role in GROUPS:
        vals = formula.get(plant, {}).get((cam, role, target_date))
        if not vals:
            ok = False
            continue
        assert len(vals) == 1, (plant, cam, role, target_date, vals)
        area = vals[0]
        r[f'{cam}_{role}_mm2'] = area
        r[f'{cam}_{role}_over_outline'] = area / truth[cam]
    if 'rig' in truth and f'rig_{nearest}_over_outline' in r:
        r['rig_nearest_mm2'] = r[f'rig_{nearest}_mm2']
        r['rig_nearest_over_outline'] = r[f'rig_{nearest}_over_outline']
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
summary['rig_nearest_over_outline'] = summ([r.get('rig_nearest_over_outline') for r in rows])
res = {'plants': rows, 'square': square_rows, 'summary': summary}
json.dump(res, open(OUT, 'w'), indent=1)

print(f"{'tag':>4} {'cell':>5} {'nearest':>7}", *(f'{c[0][:1]}{c[1][:3]:>7}' for c in GROUPS), f"{'r.near':>8}")
for r in rows:
    print(f"{r['tray_tag']:>4} {r['cell']:>5} {r['nearest_role']:>7}",
          *(f"{r.get(f'{cam}_{role}_over_outline', float('nan')):>8.3f}" for cam, role in GROUPS),
          f"{r.get('rig_nearest_over_outline', float('nan')):>8.3f}")
print()
for cam, role in GROUPS:
    s = summary[f'{cam}_{role}_over_outline']
    if s['n']:
        print(f"{cam} {role:>9}: n {s['n']}  median {s['median']:.3f}  range {s['min']:.3f} to {s['max']:.3f}"
              + (f"  sd {s['sd']:.3f}" if s['sd'] else ''))
    else:
        print(f'{cam} {role:>9}: no rows')
s = summary['rig_nearest_over_outline']
if s['n']:
    print(f"rig  nearest: n {s['n']}  median {s['median']:.3f}  range {s['min']:.3f} to {s['max']:.3f}"
          + (f"  sd {s['sd']:.3f}" if s['sd'] else ''))
if square_rows:
    print('\nknown-area square (tray 7, C3), kept separate:')
    for r in square_rows:
        for cam, role in GROUPS:
            v = r.get(f'{cam}_{role}_over_outline')
            if v is not None:
                print(f"  {cam} {role}: {v:.3f} of the outline")
