"""Where each tray sits in each rig photo, and how far it moved between the before and after photos.

For every tray (tags 1-7) in every photo listed in bracket.json: the tray outline's centre and its
distance from the image centre, the tray's turn, the tray's own AprilTag (centre, side, px/mm), and
the flat scale full_run.py would use for that tray in that photo. Then per tray and scan date: the
move between before and after, the change in distance from the centre, the change in tag px/mm,
and the median over cells of rig after / rig before area (from full_run_results.csv). Also the
crop-vs-full scale comparison from crops/manifest.json.

Tray finding and flat scale are the steps full_run.py and tray_triptych.py use (copied, not
imported: full_run.py runs its whole sweep on import). Tag size: TAG_MM from helios_grid.py.

Usage: PYTHONPATH=<worktree>/src ./.venv/bin/python experiments/round3-helios/tray_positions.py
"""
import csv
import json
import math
import statistics
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from helios_grid import TAG_MM
from npec_rig.tags import detect_tags
from npec_rig.tray_placement import find_outlines, name_trays
from npec_rig.calibration import ScaleField

RIGDIR = Path.home() / 'temp.nobackup/helios-411/rigphotos'
CENTRE = (4576.0, 3472.0)      # 9152 x 6944 photo, centre = (W/2, H/2)
FINDER_FACTOR = 4              # full_run.py / tray_readings.py: the blue finder runs at 1/4 scale
TRAYS = range(1, 8)

bracket = json.loads((HERE / 'bracket.json').read_text())
manifest = json.loads((HERE / 'crops/manifest.json').read_text())
full_rows = list(csv.DictReader(open(HERE / 'full_run_results.csv')))
blind = {}
for row in csv.DictReader(open(HERE / 'crops/blind_key.csv')):
    blind[(int(row['tray_tag']), row['cell'], row['camera'])] = row['blind_file']

_cache = {}


def stem_of(path):
    return path.split('stills/')[1].replace('/', '_')


def tag_side_px(corners):
    c = np.asarray(corners, dtype=np.float64)
    return (np.linalg.norm(c[1] - c[0]) + np.linalg.norm(c[2] - c[1])
            + np.linalg.norm(c[3] - c[2]) + np.linalg.norm(c[0] - c[3])) / 4


def tag_heading(det):
    """Which way the tag's top faces: degrees clockwise from image up, from the tag centre to the
    midpoint of its top edge (corners 0 and 1, OpenCV marker order)."""
    c = np.asarray(det.corners, dtype=np.float64)
    top = (c[0] + c[1]) / 2
    dx, dy = top[0] - det.centre[0], top[1] - det.centre[1]
    return math.degrees(math.atan2(dx, -dy)) % 360


def analyse(stem):
    """One photo: flat scale (mean over all tray tags in it, as full_run.py) and each tray's
    placement and own tag. Cached per photo."""
    if stem in _cache:
        return _cache[stem]
    path = RIGDIR / f'{stem}.jpg'
    bgr = cv2.imread(str(path))
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    del bgr
    assert (rgb.shape[1], rgb.shape[0]) == (2 * CENTRE[0], 2 * CENTRE[1]), rgb.shape
    dets = detect_tags(rgb)
    del rgb
    tray_dets = [d for d in dets if 0 <= d.tag_id < 300]
    flat_ppm = float(np.mean([tag_side_px(d.corners) / TAG_MM for d in tray_dets]))
    scale_field = ScaleField(_coeffs=(1.0, 0.0, 0.0), _mean_px_per_mm=flat_ppm, residual_std_pct=0.0)
    with Image.open(path) as im:
        width = im.size[0]
        im.draft('RGB', (im.size[0] // FINDER_FACTOR, im.size[1] // FINDER_FACTOR))
        small = np.asarray(im.convert('RGB'))
    outlines = find_outlines(small, scale_field, width / small.shape[1])
    placements = name_trays(outlines, dets)
    trays = {}
    for t in TRAYS:
        p = next((p for p in placements if p.tray_id == t), None)
        own = [d for d in dets if d.tag_id == t]
        trays[t] = {
            'placement': p,
            'own': own[0] if len(own) == 1 else None,
            'n_own': len(own),
        }
    _cache[stem] = {'flat_ppm': flat_ppm, 'n_tray_tags': len(tray_dets), 'trays': trays}
    print(f'analysed {stem}: {len(tray_dets)} tray tags, flat {flat_ppm:.3f} px/mm', flush=True)
    return _cache[stem]


def wrap45(deg):
    return (deg + 45) % 90 - 45


# ---- tray_positions.csv: one row per tray per photo ----
positions = []
for b in bracket:
    t, date = b['tray_tag'], b['date']
    for role, key in (('before', 'before_path'), ('after', 'after_path')):
        stem = stem_of(b[key])
        a = analyse(stem)
        info = a['trays'][t]
        p, own = info['placement'], info['own']
        row = {
            'tray': t, 'date': date, 'photo_role': role, 'photo': stem,
            'capture_at_utc': b[f'{role}_at'],
            'outline_cx_px': '', 'outline_cy_px': '', 'dist_from_centre_px': '',
            'tray_rotation_deg': '', 'tag_heading_deg': '',
            'tag_cx_px': '', 'tag_cy_px': '', 'tag_side_px': '', 'tag_px_per_mm': '',
            'flat_px_per_mm': round(a['flat_ppm'], 4), 'flat_mm2_per_px': round(1 / a['flat_ppm'] ** 2, 7),
            'n_tray_tags_in_photo': a['n_tray_tags'],
            'found': '', 'status': '',
        }
        if p is None or p.outline is None:
            row['found'] = 'not found'
            row['status'] = 'no tray outline for this tag'
            print(f'WARNING tray {t} {date} {role}: outline not found in {stem}', flush=True)
        else:
            cx, cy = p.centre
            row.update({
                'outline_cx_px': round(cx, 1), 'outline_cy_px': round(cy, 1),
                'dist_from_centre_px': round(math.hypot(cx - CENTRE[0], cy - CENTRE[1]), 1),
                'tray_rotation_deg': round(p.tilt_deg, 2),
                'found': p.found, 'status': p.status,
            })
        if own is not None:
            side = tag_side_px(own.corners)
            row.update({
                'tag_cx_px': round(own.centre[0], 1), 'tag_cy_px': round(own.centre[1], 1),
                'tag_side_px': round(side, 2), 'tag_px_per_mm': round(side / TAG_MM, 4),
                'tag_heading_deg': round(tag_heading(own), 2),
            })
        else:
            row['status'] = (row['status'] + f'; own tag count {info["n_own"]}').lstrip('; ')
        positions.append(row)

with open(HERE / 'tray_positions.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(positions[0].keys()))
    w.writeheader()
    w.writerows(positions)

# ---- tray_moves.csv: one row per tray per date ----
def num(x):
    return float(x) if x != '' else None


ratios = {}
for r in full_rows:
    rb, ra = num(r['rig_before_mm2']), num(r['rig_after_mm2'])
    if rb and ra:
        ratios.setdefault((int(r['tray']), r['date']), []).append(ra / rb)

moves = []
for b in bracket:
    t, date = b['tray_tag'], b['date']
    bef = next(q for q in positions if q['tray'] == t and q['date'] == date and q['photo_role'] == 'before')
    aft = next(q for q in positions if q['tray'] == t and q['date'] == date and q['photo_role'] == 'after')
    row = {'tray': t, 'date': date}
    if bef['outline_cx_px'] != '' and aft['outline_cx_px'] != '':
        bx, by = num(bef['outline_cx_px']), num(bef['outline_cy_px'])
        ax, ay = num(aft['outline_cx_px']), num(aft['outline_cy_px'])
        move_px = math.hypot(ax - bx, ay - by)
        mean_ppm = (num(bef['flat_px_per_mm']) + num(aft['flat_px_per_mm'])) / 2
        d_b, d_a = num(bef['dist_from_centre_px']), num(aft['dist_from_centre_px'])
        row.update({
            'move_px': round(move_px, 1),
            'move_mm_at_mean_flat_scale': round(move_px / mean_ppm, 2),
            'move_dx_px': round(ax - bx, 1), 'move_dy_px': round(ay - by, 1),
            'dist_centre_before_px': d_b, 'dist_centre_after_px': d_a,
            'change_dist_centre_px': round(d_a - d_b, 1),
            'rotation_before_deg': num(bef['tray_rotation_deg']),
            'rotation_after_deg': num(aft['tray_rotation_deg']),
            'rotation_change_deg': round(wrap45(num(aft['tray_rotation_deg']) - num(bef['tray_rotation_deg'])), 2),
        })
    else:
        row['move_px'] = 'outline not found'
    if bef['tag_px_per_mm'] != '' and aft['tag_px_per_mm'] != '':
        pb, pa = num(bef['tag_px_per_mm']), num(aft['tag_px_per_mm'])
        row.update({
            'tag_px_per_mm_before': pb, 'tag_px_per_mm_after': pa,
            'tag_px_per_mm_change_pct': round(100 * (pa - pb) / pb, 2),
        })
    rs = ratios.get((t, date), [])
    row['median_rig_after_over_before_area'] = round(statistics.median(rs), 4) if rs else ''
    row['n_cells'] = len(rs)
    moves.append(row)

# Fields for every row: fill in the columns a 'not found' row lacks.
move_fields = []
for r in moves:
    for k in r:
        if k not in move_fields:
            move_fields.append(k)
with open(HERE / 'tray_moves.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=move_fields, restval='')
    w.writeheader()
    w.writerows(moves)

# ---- crop_vs_full_scale.csv: each rig crop's scale against the full run's flat scale ----
crop_rows = []
for m in manifest:
    t, cell = m['tray_tag'], m['cell']
    stem = m['rig_source'].removesuffix('.jpg')
    a = analyse(stem)
    flat_mm2 = 1 / a['flat_ppm'] ** 2
    crop_mm2 = m['rig_mm2_per_px']
    crop_rows.append({
        'tray': t, 'cell': cell, 'blind_file': blind.get((t, cell, 'rig'), ''),
        'rig_source_photo': stem,
        'in_bracket_for_tray': any(stem in (stem_of(b['before_path']), stem_of(b['after_path']))
                                   and b['tray_tag'] == t for b in bracket),
        'crop_rig_mm2_per_px': crop_mm2,
        'full_flat_mm2_per_px': round(flat_mm2, 7),
        'crop_over_full_ratio': round(crop_mm2 / flat_mm2, 4),
        'crop_vs_full_pct': round(100 * (crop_mm2 / flat_mm2 - 1), 2),
        'crop_px_per_mm': round(1 / math.sqrt(crop_mm2), 4),
        'full_px_per_mm': round(a['flat_ppm'], 4),
    })
with open(HERE / 'crop_vs_full_scale.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(crop_rows[0].keys()))
    w.writeheader()
    w.writerows(crop_rows)

print('wrote tray_positions.csv', len(positions), 'rows;', 'tray_moves.csv', len(moves),
      'rows;', 'crop_vs_full_scale.csv', len(crop_rows), 'rows')
