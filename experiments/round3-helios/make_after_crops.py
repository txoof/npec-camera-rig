"""Rig AFTER crops for the 12 November cells that have a before crop (issue 589).

For each of the 10 cells (C3 on trays 1-7, B2 on trays 1-3) the cell is found in its AFTER photo
with the project's own pipeline (find_outlines + name_trays + place_cells, as full_run.py does).
The crop has the same field of view as make_crops.py: 0.70 of the 69.7 mm pitch either side of the
cell centre, measured from this cell's own corners. Nothing is resampled. The crop is turned 180
degrees (lossless) only when the tray's tag has moved half a turn between the before and after
photo, so the crop faces the same way as its before crop. Never 90 degrees, never mirrored.

Writes:
  crops/after/tag{t}_{cell}_after_rig.png     the 10 real crops (not in the package)
  crops/after_manifest.json                   scale, source capture, centre, turn, checks
  crops/blind_key_after.csv                   plant21..plant30 -> real file (not in the package)

Checks printed: the pipeline's before cell centre against the app's own DB corners for the same
capture (scale and geometry sanity), and the turn decided from the tag's bearing from the tray centre.
"""
import csv, json, math, os, random, sqlite3, sys
import cv2, numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', '..', 'src'))
from helios_grid import TAG_MM
from npec_rig.tags import detect_tags
from npec_rig.tray_placement import find_outlines, name_trays, place_cells
from npec_rig.calibration import ScaleField

CELL_PITCH_MM = 69.7
CELL_OPENING_MM = 59.5
RIG = os.path.expanduser('~/temp.nobackup/helios-411/rigphotos')
DB = os.path.expanduser('~/temp.nobackup/helios-411/rigdb/rig.db')
BEFORE_CROP_DIR = os.path.expanduser('~/temp.nobackup/helios-411/crops')
FINDER_FACTOR = 4  # tray_readings.py's constant, as in full_run.py
SEED = 589
OUT = os.path.join(HERE, 'crops', 'after')
os.makedirs(OUT, exist_ok=True)

# tray tag -> (before capture, after capture), 12 November (bracket.json)
CAPTURES = {
    1: ('2026-11-12_101653_622476', 32300, '2026-11-12_104653_639512', 32330),
    3: ('2026-11-12_101653_622476', 32300, '2026-11-12_104653_639512', 32330),
    4: ('2026-11-12_101653_622476', 32300, '2026-11-12_104653_639512', 32330),
    7: ('2026-11-12_101653_622476', 32300, '2026-11-12_104653_639512', 32330),
    2: ('2026-11-12_100153_637089', 32285, '2026-11-12_103553_628032', 32319),
    5: ('2026-11-12_100153_637089', 32285, '2026-11-12_103553_628032', 32319),
    6: ('2026-11-12_100153_637089', 32285, '2026-11-12_103653_636688', 32320),
}
CHOSEN = [(t, 'C3') for t in range(1, 8)] + [(t, 'B2') for t in (1, 2, 3)]


def bearing_deg(a, b):
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


def wrap(deg):
    return (deg + 180.0) % 360.0 - 180.0


_photo_cache = {}


def locate(stem):
    """Tags and every tray outline+placement in one photo, by the project's pipeline."""
    if stem in _photo_cache:
        return _photo_cache[stem]
    path = f'{RIG}/{stem}.jpg'
    bgr = cv2.imread(path)
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    dets = detect_tags(rgb)
    tray_dets = [d for d in dets if 0 <= d.tag_id < 300]
    ppm = float(np.mean([
        sum(np.linalg.norm(np.array(d.corners[i]) - np.array(d.corners[(i + 1) % 4])) for i in range(4)) / 4
        / TAG_MM for d in tray_dets]))
    scale = ScaleField(_coeffs=(1.0, 0.0, 0.0), _mean_px_per_mm=ppm, residual_std_pct=0.0)
    with Image.open(path) as image:
        width = image.size[0]
        image.draft('RGB', (image.size[0] // FINDER_FACTOR, image.size[1] // FINDER_FACTOR))
        small = np.asarray(image.convert('RGB'))
    factor = width / small.shape[1]
    outlines = find_outlines(small, scale, factor)
    placements = name_trays(outlines, dets)
    _photo_cache[stem] = (rgb, {d.tag_id: d for d in dets}, placements, scale, ppm)
    return _photo_cache[stem]


def tray_placement(stem, tray):
    rgb, tags, placements, scale, ppm = locate(stem)
    placement = next((p for p in placements if p.tray_id == tray), None)
    tag = tags.get(tray)
    if placement is None or placement.outline is None or tag is None:
        raise SystemExit(f'tray {tray}: not found in {stem}')
    return rgb, tag, placement, scale, ppm


def cell_from_pipeline(stem, tray, name):
    rgb, tag, placement, scale, ppm = tray_placement(stem, tray)
    cells = place_cells(placement, tag, scale)
    cell = next((c for c in cells if c.name == name), None)
    if cell is None:
        raise SystemExit(f'tray {tray} {name}: not placed in {stem}')
    return rgb, tag, placement, cell, scale, ppm


def tag_bearing(stem, tray):
    """Bearing from the tray's centre to its tag, in the photo (degrees)."""
    rgb, tag, placement, scale, ppm = tray_placement(stem, tray)
    tc = np.mean(np.array(tag.corners, dtype=float), axis=0)
    return bearing_deg(placement.centre, tc)


# ---- the app's own DB corners, for the sanity check only
db = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)


def db_row(capture_id, tray, name):
    return db.execute('select corners, area_mm2, plant_px from cell_reading '
                      'where capture_id=? and tray_id=? and cell=?', (capture_id, tray, name)).fetchone()


manifest = []
for tray, name in CHOSEN:
    before_stem, before_id, after_stem, after_id = CAPTURES[tray]
    # ---- geometry from the pipeline, in the AFTER photo
    rgb_a, tag_a, placement_a, cell_a, scale_a, ppm_a = cell_from_pipeline(after_stem, tray, name)
    poly = np.array(cell_a.corners, dtype=float)
    ctr = poly.mean(axis=0)
    side_px = float(np.mean([np.linalg.norm(poly[i] - poly[(i + 1) % 4]) for i in range(4)]))
    rad = 0.70 * (CELL_PITCH_MM / CELL_OPENING_MM) * side_px
    x0, y0, x1, y1 = int(ctr[0] - rad), int(ctr[1] - rad), int(ctr[0] + rad), int(ctr[1] + rad)
    crop = rgb_a[max(0, y0):min(rgb_a.shape[0], y1), max(0, x0):min(rgb_a.shape[1], x1)]
    short = crop.shape[0] < y1 - y0 or crop.shape[1] < x1 - x0
    # ---- orientation: tag bearing from tray centre, before vs after
    b_before = tag_bearing(before_stem, tray)
    b_after = tag_bearing(after_stem, tray)
    delta = wrap(b_after - b_before)
    if abs(abs(delta) - 180.0) <= 45.0:
        turn = 180
    elif abs(delta) <= 45.0:
        turn = 0
    else:
        raise SystemExit(f'tray {tray} {name}: tag turned {delta:.0f} deg, not a half turn or none')
    if turn == 180:
        crop = np.ascontiguousarray(np.rot90(crop, 2))
    # ---- scale, as make_crops.py: area / plant pixels of this cell in the AFTER capture
    row = db_row(after_id, tray, name)
    mm2_per_px = round(row[1] / row[2], 6) if row and row[1] is not None and row[2] else None
    # ---- sanity: pipeline BEFORE centre against the app's own DB corners for the before capture
    rgb_b, tag_b, placement_b, cell_b, scale_b, ppm_b = cell_from_pipeline(before_stem, tray, name)
    db_before = db_row(before_id, tray, name)
    db_poly = np.array(json.loads(db_before[0]), dtype=float)
    centre_gap_px = float(np.linalg.norm(np.array(cell_b.centre) - db_poly.mean(axis=0)))
    fname = f'tag{tray}_{name}_after_rig.png'
    cv2.imwrite(os.path.join(OUT, fname), cv2.cvtColor(crop, cv2.COLOR_RGB2BGR))
    manifest.append({
        'tray_tag': tray, 'cell': name, 'camera': 'rig-after',
        'rig_file': fname, 'rig_source': f'{after_stem}.jpg', 'rig_capture_id': after_id,
        'before_source': f'{before_stem}.jpg', 'before_capture_id': before_id,
        'rig_mm2_per_px': mm2_per_px,
        'rig_px_per_mm_at_cell': round(float(scale_a.px_per_mm(*cell_a.centre)), 4),
        'cell_centre_after_px': [round(float(v), 1) for v in cell_a.centre],
        'cell_side_px': round(side_px, 1),
        'crop_px': list(crop.shape[:2]), 'crop_short_at_frame_edge': bool(short),
        'turn_deg': turn, 'tag_bearing_delta_deg': round(float(delta), 1),
        'check_before_centre_vs_db_px': round(centre_gap_px, 1),
    })
    print(f'tray {tray} {name}: after {after_id} turn {turn} (tag bearing change {delta:+.1f} deg), '
          f'crop {crop.shape[:2]}, short={short}, mm2/px {mm2_per_px}, '
          f'before centre vs DB {centre_gap_px:.1f} px')

# ---- blind names: plant21..plant30, shuffled with seed 589
order = list(range(len(manifest)))
random.Random(SEED).shuffle(order)
rows = ['blind_file,tray_tag,cell,camera,real_file,helios_px_per_mm,rig_mm2_per_px']
for slot, idx in enumerate(order):
    m = manifest[idx]
    m['blind_file'] = f'plant{21 + slot:02d}.png'
    rows.append(f"{m['blind_file']},{m['tray_tag']},{m['cell']},{m['camera']},{m['rig_file']},,"
                f"{m['rig_mm2_per_px'] if m['rig_mm2_per_px'] is not None else ''}")
manifest.sort(key=lambda m: m['blind_file'])
json.dump(manifest, open(os.path.join(HERE, 'crops', 'after_manifest.json'), 'w'), indent=1)
open(os.path.join(HERE, 'crops', 'blind_key_after.csv'), 'w').write('\n'.join(rows) + '\n')
print('wrote', len(manifest), 'crops, manifest and blind key')
