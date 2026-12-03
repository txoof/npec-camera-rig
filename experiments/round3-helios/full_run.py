"""Full comparison: all 7 trays, both scan dates, rig-before / rig-after / Helios, per cell.

Cell placement: tag-detected, using the project's real measured constants (CELL_GRIDS["4x5"]
in src/npec_rig/tray_placement.py: 69.7mm pitch, 59.5mm opening; A1_TAG_TO_CENTRE_MM confirms A1's
own cell centre sits almost exactly at the tag's centre -- (104.0, 141.6) is within 1mm of
(1.5, 2.0) * 69.7mm, the offset from a corner cell to a 4x5 grid's centre). So A1 = tag centre,
same convention as helios_grid.py, just with the rig's own pitch/opening in mm instead of Helios's
tag-relative PITCH_SIDES. This is an approximation: no calibration file, no blue-rim tray-outline
detection, no per-tray scale-field (which the real app lets vary ~0.5-2% across a tray) -- scale
comes from the tag alone, per photo. Orientation (which of 4 rotations) is resolved by keeping all
19 non-tag cells within a generous local window around the tag; wrong rotations push some outside.

Scoring: 4G-3B-R, each camera's own tuned threshold (rig -0.05, Helios 0.10, from the 9-plant
sweep with small-blob discard instead of closing), discard connected components under 1mm^2.
"""
import sys, json, csv
import numpy as np
import cv2
from PIL import Image, ImageDraw
from scipy import ndimage
import openpyxl

ROUND3 = '/home/txoof/temp.nobackup/wt/npec-589-camera-comparison/experiments/round3-helios'
sys.path.insert(0, ROUND3)
sys.path.insert(0, '/home/txoof/temp.nobackup/wt/npec-589-camera-comparison/src')
from helios_grid import grid as helios_grid_fn, TAG_MM
from npec_rig.tags import detect_tags as _project_detect_tags

RIGDIR = '/home/txoof/temp.nobackup/helios-411/rigphotos'
HELDIR = '/home/txoof/temp.nobackup/helios-411/data/RGB2/Measurement'
OUTDIR = '/home/txoof/.claude/jobs/bd7676da/tmp/full_run_out'
import os
os.makedirs(OUTDIR, exist_ok=True)

CELL_OPENING_MM = 59.5
CELL_PITCH_MM = 69.7
THR_RIG = -0.05
THR_HELIOS = 0.10
MIN_BLOB_MM2 = 1.0
COLS, ROWS = 'ABCD', '12345'

HELIOS_FILE = {
 (1, '2026-11-06'): '138_1_2026-11-06_10-49-49_PS_Tray_2688', (1, '2026-11-12'): '138_2_2026-11-12_11-34-14_PS_Tray_2688',
 (2, '2026-11-06'): '138_1_2026-11-06_10-50-27_PS_Tray_2689', (2, '2026-11-12'): '138_2_2026-11-12_11-31-38_PS_Tray_2689',
 (3, '2026-11-06'): '138_1_2026-11-06_10-52-15_PS_Tray_2690', (3, '2026-11-12'): '138_2_2026-11-12_11-36-34_PS_Tray_2690',
 (4, '2026-11-06'): '138_1_2026-11-06_11-10-14_PS_Tray_2691', (4, '2026-11-12'): '138_2_2026-11-12_11-35-26_PS_Tray_2691',
 (5, '2026-11-06'): '138_1_2026-11-06_10-54-48_PS_Tray_2692', (5, '2026-11-12'): '138_2_2026-11-12_11-29-50_PS_Tray_2692',
 (6, '2026-11-06'): '138_1_2026-11-06_10-56-05_PS_Tray_2693', (6, '2026-11-12'): '138_2_2026-11-12_11-29-11_PS_Tray_2693',
 (7, '2026-11-06'): '138_1_2026-11-06_11-11-26_PS_Tray_2694', (7, '2026-11-12'): '138_2_2026-11-12_11-40-10_PS_Tray_2694',
}

bracket = json.load(open(f'{ROUND3}/bracket.json'))

def idx_map(rgb):
    r = rgb[..., 0].astype(np.float32); g = rgb[..., 1].astype(np.float32); b = rgb[..., 2].astype(np.float32)
    return (4 * g - 3 * b - r) / (r + g + b + 1e-6)


def discard_small(mask, min_px):
    labeled, n = ndimage.label(mask, structure=np.ones((3, 3)))
    if n == 0:
        return mask
    sizes = ndimage.sum(mask, labeled, range(1, n + 1))
    keep = np.where(sizes >= min_px)[0] + 1
    return np.isin(labeled, keep)


def poly_mask(shape, corners):
    im = Image.new('L', (shape[1], shape[0]), 0)
    ImageDraw.Draw(im).polygon([tuple(p) for p in corners], outline=1, fill=1)
    return np.array(im) > 0


from npec_rig.tray_placement import find_outlines, name_trays, place_cells
from npec_rig.calibration import ScaleField

FINDER_FACTOR = 4  # tray_readings.py's own constant: the blue-rim finder is tuned at this scale


def _small_copy(path):
    """Same draft-mode downscale tray_readings._small_copy uses, so find_outlines sees what the
    real app would give it."""
    with Image.open(path) as image:
        width = image.size[0]
        image.draft('RGB', (image.size[0] // FINDER_FACTOR, image.size[1] // FINDER_FACTOR))
        small = np.asarray(image.convert('RGB'))
    return small, width / small.shape[1]


def _tag_ppm(det):
    c = np.array(det.corners, dtype=np.float64)
    side = (np.linalg.norm(c[1] - c[0]) + np.linalg.norm(c[2] - c[1])
            + np.linalg.norm(c[3] - c[2]) + np.linalg.norm(c[0] - c[3])) / 4
    return side / TAG_MM


_rig_cache = {}


def rig_tray_areas(stem, tray_tag):
    """Uses the project's own tray-finding pipeline: find_outlines (blue plastic, image analysis,
    no tag involved) + name_trays (which tag lies inside which outline) + place_cells (the
    outline's own centre and axes, the tag only used to pick which corner is A1). This replaces an
    earlier from-scratch reconstruction that built the whole grid from the tag's position alone --
    confirmed broken two ways (floor/equipment misread as plant at a scene-wide threshold;
    independently, a half-cell positioning error with no outline to anchor to). The scale field is
    flat (one px/mm everywhere, from a tray tag's own measured size) since no real per-photo
    calibration file exists for these captures -- same approximation default_formula.py already
    uses for Helios (its FlatScale)."""
    key = (stem,)
    if key not in _rig_cache:
        path = f'{RIGDIR}/{stem}.jpg'
        bgr = cv2.imread(path)
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        dets = _project_detect_tags(rgb)
        tray_dets = [d for d in dets if 0 <= d.tag_id < 300]
        ppm = float(np.mean([_tag_ppm(d) for d in tray_dets]))
        scale_field = ScaleField(_coeffs=(1.0, 0.0, 0.0), _mean_px_per_mm=ppm, residual_std_pct=0.0)
        small, factor = _small_copy(path)
        outlines = find_outlines(small, scale_field, factor)
        placements = name_trays(outlines, dets)
        idx = idx_map(rgb)
        _rig_cache[key] = (rgb, idx, {d.tag_id: d for d in dets}, placements, scale_field)
    rgb, idx, tag_by_id, placements, scale_field = _rig_cache[key]
    placement = next((p for p in placements if p.tray_id == tray_tag), None)
    tag = tag_by_id.get(tray_tag)
    if placement is None or placement.outline is None or tag is None:
        return None
    cells = place_cells(placement, tag, scale_field)
    if not cells:
        return None
    min_px = MIN_BLOB_MM2 * scale_field.px_per_mm(*placement.centre) ** 2
    masked_all = discard_small(idx > THR_RIG, min_px)
    areas = {}
    for cell in cells:
        if cell.holds == 'tag':
            continue
        cmask = poly_mask(rgb.shape[:2], cell.corners)
        ppm_here = scale_field.px_per_mm(*cell.centre)
        areas[cell.name] = (masked_all & cmask).sum() / (ppm_here ** 2)
    return areas


_helios_cache = {}


def helios_tray_areas(stem):
    if stem not in _helios_cache:
        path = f'{HELDIR}/{stem}_RGB2_FishEyeCorrected.png'
        img, tag, cells, side, a, b = helios_grid_fn(path)
        rgb = np.array(Image.open(path).convert('RGB'))
        idx = idx_map(rgb)
        ppm = side / TAG_MM
        min_px = MIN_BLOB_MM2 * ppm ** 2
        masked_all = discard_small(idx > THR_HELIOS, min_px)
        areas = {}
        for name, (cx, cy) in cells.items():
            if name == 'A1':
                continue
            half = (CELL_OPENING_MM / 2) * ppm
            corners = [(cx + sx * half * a[0] + sy * half * b[0], cy + sx * half * a[1] + sy * half * b[1])
                       for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            cmask = poly_mask(rgb.shape[:2], corners)
            areas[name] = (masked_all & cmask).sum() / (ppm ** 2)
        _helios_cache[stem] = areas
    return _helios_cache[stem]


# ---- ground truth (the 9 hand-outlined plants) ----
truth = {}
for row in csv.DictReader(open(f'{ROUND3}/outlines/imagej_results.csv')):
    truth[row['Label']] = float(row['Area'])
blind = {}
for row in csv.DictReader(open(f'{ROUND3}/crops/blind_key.csv')):
    blind[(int(row['tray_tag']), row['cell'], row['camera'])] = row['blind_file'][:-4]
manifest = {(m['tray_tag'], m['cell']): m for m in json.load(open(f'{ROUND3}/crops/manifest.json'))}

# ---- dry weight ----
wb = openpyxl.load_workbook(
    '/home/txoof/temp.nobackup/scratch/589-camera-comparison/colour-picker-results/DWs.xlsx',
    data_only=True)
dw = {}
for row in wb['Blad1'].iter_rows(min_row=2, values_only=True):
    if row[0] is None:
        continue
    dw[(int(row[0]), row[2])] = row[9]

# ---- main sweep ----
rows_out = []
for b in bracket:
    tray, date = b['tray_tag'], b['date']
    before_stem = b['before_path'].split('stills/')[1].replace('/', '_')
    after_stem = b['after_path'].split('stills/')[1].replace('/', '_')
    rig_before = rig_tray_areas(before_stem, tray)
    rig_after = rig_tray_areas(after_stem, tray)
    hel_stem = HELIOS_FILE[(tray, date)]
    helios = helios_tray_areas(hel_stem)
    if rig_before is None or rig_after is None:
        print(f'WARNING tray {tray} {date}: tag not found in before/after photo', file=sys.stderr)
        continue
    for name in sorted(set(rig_before) | set(rig_after) | set(helios)):
        rb = rig_before.get(name); ra = rig_after.get(name); hv = helios.get(name)
        truth_mm2 = None
        for cam, val in (('rig', rb), ('helios', hv)):
            bk = blind.get((tray, name, cam))
            if bk and bk in truth:
                man = manifest.get((tray, name))
                if cam == 'rig' and man:
                    truth_mm2 = ('rig', truth[bk] * man['rig_mm2_per_px'])
                elif cam == 'helios' and man:
                    truth_mm2 = ('helios', truth[bk] / (man['helios_px_per_mm'] ** 2))
        dw_val = dw.get((tray, name))
        rows_out.append({
            'tray': tray, 'date': date, 'cell': name,
            'rig_before_mm2': round(rb, 2) if rb is not None else '',
            'rig_after_mm2': round(ra, 2) if ra is not None else '',
            'rig_gap_pct': round(100 * (ra - rb) / rb, 1) if rb and ra else '',
            'helios_mm2': round(hv, 2) if hv is not None else '',
            'out_minutes': b['out_minutes'],
            'dw': dw_val if dw_val is not None else '',
            'truth_source': truth_mm2[0] if truth_mm2 else '',
            'truth_mm2': round(truth_mm2[1], 2) if truth_mm2 else '',
        })

outpath = f'{OUTDIR}/full_run.csv'
with open(outpath, 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows_out[0].keys()))
    w.writeheader()
    w.writerows(rows_out)
print(f'wrote {len(rows_out)} rows to {outpath}')
