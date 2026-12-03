"""Each camera's mask scored against the hand outline drawn on that same picture (issue 589).

12 November 2026 only. 10 cells: C3 on trays 1-7, B2 on trays 1-3. Tray 7 C3 is the 20 mm test
square (397-399 mm2 by callipers), reported apart from the 9 plants. Each cell has three pictures,
each with its own hand outline (ImageJ ROI, returned 2026-12-02):

  rig_before  capture 32300 / 32285   plant01-20 (rig rows of crops/blind_key.csv)
  helios      _RGB2_FishEyeCorrected  plant01-20 (helios rows); make_crops.py cut the Helios
              crops from the FishEyeCorrected picture, not _Original: checked here pixel for pixel
  rig_after   capture 32330/32319/32320  plant21-30 (crops/blind_key_after.csv)

An outline is never compared across cameras or dates. Outline and mask are counted in pixels of
the same picture, so scale cancels from the ratio and IoU; mm2 is for display only, from each
manifest's own scale.

Outline area: every ROI component rasterised together, even-odd, a pixel counted when its centre
lies inside (ImageJ's own rule); not ImageJ's results.csv Area. Each crop's place in its picture
is rebuilt the way its crop script made it, and the rebuilt crop is checked pixel for pixel
against the image that was outlined, so the outline lands on the right pixels (the 180 degree
turn of the tray 5 C3 and tray 7 C3 after crops is undone on the outline mask).

Masks: 4G-3B-R over R+G+B, on the whole picture, then restricted to the cell's 59.5 mm opening.
Four pairings of a cutoff and a clean-up, so each step's effect can be read on its own:
  cutoff   shared  > 0.10 on both cameras
           own     rig > -0.05, Helios > 0.10 (so Helios changes only with the clean-up)
  clean-up closing default_formula.py's fill_holes: 5x5 closing in pixels, about 1.0 mm on the
                   rig (4.9 px/mm) but 0.5 mm on Helios (9.5 px/mm); no speck removal
           speck   full_run.py's discard_small: 8-connected blobs under 1 mm2 dropped; no closing
  shared_closing was run A of the first version, own_speck run B.
Cells: rig from find_outlines + name_trays + place_cells (full_run.py, flat scale from the tray
tags in the photo), Helios from helios_grid.grid + default_formula.helios_cells.

    PYTHONPATH=<worktree>/src python score_own_outlines.py
"""
import csv
import json
import os
import sqlite3
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from roifile import ImagejRoi

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', '..', 'src'))
from helios_grid import grid, TAG_MM, PITCH_SIDES  # noqa: E402
from default_formula import fill_holes, helios_cells  # noqa: E402
from npec_rig.tags import detect_tags  # noqa: E402
from npec_rig.tray_placement import find_outlines, name_trays, place_cells  # noqa: E402
from npec_rig.calibration import ScaleField  # noqa: E402

HOME = os.path.expanduser('~')
RIGDIR = f'{HOME}/temp.nobackup/helios-411/rigphotos'
HELDIR = f'{HOME}/temp.nobackup/helios-411/data/RGB2/Measurement'
DB = f'{HOME}/temp.nobackup/helios-411/rigdb/rig.db'
ROIS = f'{HOME}/temp.nobackup/589-returned-check/ret/output/rois'
PKG = f'{HOME}/temp.nobackup/scratch/589-camera-comparison/npec-589-outlines/images'
OUTDIR = f'{HOME}/temp.nobackup/scratch/589-camera-comparison/four-pairings'
OUT_CSV = os.path.join(HERE, 'score_own_outlines.csv')

CELL_PITCH_MM = 69.7
CELL_OPENING_MM = 59.5
FINDER_FACTOR = 4
MIN_BLOB_MM2 = 1.0
SQUARE = (7, 'C3')
CHOSEN = [(t, 'C3') for t in range(1, 8)] + [(t, 'B2') for t in (1, 2, 3)]
PICTURES = ('rig_before', 'helios', 'rig_after')
CUTOFFS = {'shared': {'rig': 0.10, 'helios': 0.10}, 'own': {'rig': -0.05, 'helios': 0.10}}
CLEANUPS = {'closing': 'fill_holes 5x5 closing', 'speck': 'discard_small <1 mm2, 8-connected'}
PAIRINGS = [(cut, clean) for cut in CUTOFFS for clean in CLEANUPS]   # shared_closing first
PNAME = {pr: f'{pr[0]}_{pr[1]}' for pr in PAIRINGS}
CUT_WORDS = {'shared': 'one shared cutoff 0.10', 'own': "each camera's own cutoff"}
CLEAN_WORDS = {'closing': 'fill small gaps (closing)', 'speck': 'remove small specks'}
CUT_DETAIL = {'shared': '4G-3B-R > 0.10 on both cameras',
              'own': '4G-3B-R > -0.05 on the rig, > 0.10 on Helios'}
CLEAN_DETAIL = {'closing': '5x5 px closing (rig about 1.0 mm, Helios about 0.5 mm)',
                'speck': 'blobs under 1 mm2 removed'}
HELIOS_FILE = {1: '138_2_2026-11-12_11-34-14_PS_Tray_2688', 2: '138_2_2026-11-12_11-31-38_PS_Tray_2689',
               3: '138_2_2026-11-12_11-36-34_PS_Tray_2690', 4: '138_2_2026-11-12_11-35-26_PS_Tray_2691',
               5: '138_2_2026-11-12_11-29-50_PS_Tray_2692', 6: '138_2_2026-11-12_11-29-11_PS_Tray_2693',
               7: '138_2_2026-11-12_11-40-10_PS_Tray_2694'}


# ---------------------------------------------------------------- outlines

def raster_roi(roi, w, h):
    """All components of an ImageJ ROI, even-odd, pixel counted when its centre is inside."""
    comps = [np.asarray(c, dtype=np.float64) for c in roi.coordinates(multi=True)]
    edges = []
    for c in comps:
        edges.append(np.stack([c, np.roll(c, -1, axis=0)], axis=1))
    e = np.concatenate(edges)                      # (n, 2, 2): start xy, end xy
    x0, y0, x1, y1 = e[:, 0, 0], e[:, 0, 1], e[:, 1, 0], e[:, 1, 1]
    mask = np.zeros((h, w), dtype=bool)
    for i in range(h):
        yc = i + 0.5
        hit = ((y0 <= yc) & (yc < y1)) | ((y1 <= yc) & (yc < y0))
        if not hit.any():
            continue
        xs = np.sort(x0[hit] + (yc - y0[hit]) * (x1[hit] - x0[hit]) / (y1[hit] - y0[hit]))
        for xa, xb in zip(xs[0::2], xs[1::2]):
            ja, jb = int(np.ceil(xa - 0.5)), int(np.ceil(xb - 0.5))
            mask[i, max(ja, 0):min(jb, w)] ^= True
    return mask, comps


def shoelace(c):
    return 0.5 * abs(np.dot(c[:, 0], np.roll(c[:, 1], -1)) - np.dot(c[:, 1], np.roll(c[:, 0], -1)))


# ---------------------------------------------------------------- masks

def index_map(rgb):
    out = np.empty(rgb.shape[:2], dtype=np.float32)
    for top in range(0, rgb.shape[0], 512):
        r, g, b = (rgb[top:top + 512, :, i].astype(np.float32) for i in range(3))
        out[top:top + 512] = (4 * g - 3 * b - r) / (r + g + b + 1e-6)
    return out


def discard_small(mask, min_px):
    """full_run.py's discard_small, with cv2 labelling (same 8-connectivity)."""
    n, labels, stats, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8), connectivity=8)
    keep = np.zeros(n, dtype=bool)
    keep[1:] = stats[1:, cv2.CC_STAT_AREA] >= min_px
    return keep[labels]


def run_masks(rgb, camera, ppm):
    idx = index_map(rgb)
    out = {}
    for cut, clean in PAIRINGS:
        raw = idx > CUTOFFS[cut][camera]
        out[PNAME[(cut, clean)]] = fill_holes(raw) if clean == 'closing' else \
            discard_small(raw, MIN_BLOB_MM2 * ppm ** 2)
    return out


def poly_mask(shape, corners):
    im = Image.new('L', (shape[1], shape[0]), 0)
    ImageDraw.Draw(im).polygon([tuple(p) for p in corners], outline=1, fill=1)
    return np.array(im) > 0


# ---------------------------------------------------------------- pictures

_rig = {}


def rig_photo(stem):
    """Photo, both run masks, tags, placements, flat scale (full_run.rig_tray_areas)."""
    if stem not in _rig:
        _rig.clear()
        path = f'{RIGDIR}/{stem}.jpg'
        rgb = cv2.cvtColor(cv2.imread(path), cv2.COLOR_BGR2RGB)
        dets = detect_tags(rgb)
        tray_dets = [d for d in dets if 0 <= d.tag_id < 300]
        ppm = float(np.mean([sum(np.linalg.norm(np.array(d.corners[i]) - np.array(d.corners[(i + 1) % 4]))
                                 for i in range(4)) / 4 / TAG_MM for d in tray_dets]))
        scale = ScaleField(_coeffs=(1.0, 0.0, 0.0), _mean_px_per_mm=ppm, residual_std_pct=0.0)
        with Image.open(path) as image:
            width = image.size[0]
            image.draft('RGB', (image.size[0] // FINDER_FACTOR, image.size[1] // FINDER_FACTOR))
            small = np.asarray(image.convert('RGB'))
        placements = name_trays(find_outlines(small, scale, width / small.shape[1]), dets)
        _rig[stem] = dict(rgb=rgb, masks=run_masks(rgb, 'rig', ppm), tags={d.tag_id: d for d in dets},
                          placements=placements, scale=scale, ppm=ppm)
    return _rig[stem]


def rig_cells(stem, tray):
    p = rig_photo(stem)
    placement = next(x for x in p['placements'] if x.tray_id == tray)
    cells = place_cells(placement, p['tags'][tray], p['scale'])
    return {c.name: c for c in cells}


def axes_of(centres):
    """Row direction (A1 -> A5) and column direction (A1 -> D1), unit vectors."""
    r = np.asarray(centres['A5']) - np.asarray(centres['A1'])
    c = np.asarray(centres['D1']) - np.asarray(centres['A1'])
    return r / np.linalg.norm(r), c / np.linalg.norm(c)


def rot_dir(v, k):
    for _ in range(k):
        v = np.array([v[1], -v[0]])               # np.rot90 once, on an (x, y-down) vector
    return v


def turns_to_match(row, col, ref_row, ref_col):
    k = int(np.argmax([np.dot(rot_dir(row, k), ref_row) for k in range(4)]))
    mirrored = np.dot(rot_dir(col, k), ref_col) < 0
    return k, bool(mirrored)


def window(img, x0, y0, w, h):
    return img[y0:y0 + h, x0:x0 + w]


# ---------------------------------------------------------------- the pictures of each cell

before_key = {(int(r['tray_tag']), r['cell'], r['camera']): r for r in csv.DictReader(open(f'{HERE}/crops/blind_key.csv'))}
after_key = {(int(r['tray_tag']), r['cell']): r for r in csv.DictReader(open(f'{HERE}/crops/blind_key_after.csv'))}
manifest = {(m['tray_tag'], m['cell']): m for m in json.load(open(f'{HERE}/crops/manifest.json'))}
after_man = {(m['tray_tag'], m['cell']): m for m in json.load(open(f'{HERE}/crops/after_manifest.json'))}
old_areas = {r['Label']: float(r['Area']) for r in csv.DictReader(open(f'{HERE}/outlines/imagej_results.csv'))}
db = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)


def build(tray, cell, picture):
    """Everything about one picture of one cell, in the coordinates of that picture's crop window
    (the crop before any turn)."""
    if picture == 'helios':
        m = manifest[(tray, cell)]
        blind = before_key[(tray, cell, 'helios')]['blind_file'][:-4]
        src = f'{HELDIR}/{HELIOS_FILE[tray]}_RGB2_FishEyeCorrected.png'
        bgr, htag, hc, side, a, b = grid(src)
        assert htag == tray
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        cells, _outline, ppm = helios_cells(hc, side, a, b)
        corners = next(c for c in cells if c.name == cell).corners
        cx, cy = hc[cell]
        half = 0.70 * PITCH_SIDES * side
        x0, y0, x1, y1 = int(cx - half), int(cy - half), int(cx + half), int(cy + half)
        masks = run_masks(rgb, 'helios', ppm)
        mm2_per_px = 1.0 / m['helios_px_per_mm'] ** 2
        centres = hc
        turn_crop = 0
        source = os.path.basename(src)
    else:
        if picture == 'rig_before':
            m = manifest[(tray, cell)]
            blind = before_key[(tray, cell, 'rig')]['blind_file'][:-4]
            stem = m['rig_source'][:-4]
            row = db.execute('select corners from cell_reading where capture_id=? and tray_id=? and cell=?',
                             (m['rig_capture_id'], tray, cell)).fetchone()
            poly = np.array(json.loads(row[0]), dtype=float)      # make_crops.py framed on these
            turn_crop = 0
        else:
            m = after_man[(tray, cell)]
            blind = after_key[(tray, cell)]['blind_file'][:-4]
            stem = m['rig_source'][:-4]
            poly = None
            turn_crop = m['turn_deg']
        p = rig_photo(stem)
        rgb, masks = p['rgb'], p['masks']
        cells = rig_cells(stem, tray)
        corners = cells[cell].corners
        if poly is None:
            poly = np.array(corners, dtype=float)                   # make_after_crops.py framed on these
        ctr = poly.mean(axis=0)
        side_px = float(np.mean([np.linalg.norm(poly[i] - poly[(i + 1) % 4]) for i in range(4)]))
        rad = 0.70 * (CELL_PITCH_MM / CELL_OPENING_MM) * side_px
        x0, y0, x1, y1 = int(ctr[0] - rad), int(ctr[1] - rad), int(ctr[0] + rad), int(ctr[1] + rad)
        mm2_per_px = m['rig_mm2_per_px']
        centres = {k: v.centre for k, v in cells.items()}
        source = f'{stem}.jpg'
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(rgb.shape[1], x1), min(rgb.shape[0], y1)
    w, h = x1 - x0, y1 - y0
    crop = window(rgb, x0, y0, w, h)
    shown = np.rot90(crop, 2) if turn_crop == 180 else crop
    outlined = cv2.cvtColor(cv2.imread(f'{PKG}/{blind}.png'), cv2.COLOR_BGR2RGB)
    assert shown.shape == outlined.shape and np.array_equal(shown, outlined), \
        f'{picture} tray {tray} {cell}: rebuilt crop is not the outlined image {blind}'
    roi = ImagejRoi.fromfile(f'{ROIS}/{blind}.roi')
    omask, comps = raster_roi(roi, outlined.shape[1], outlined.shape[0])
    if turn_crop == 180:
        omask = np.rot90(omask, 2)
    cmask = poly_mask((h, w), [(x - x0, y - y0) for x, y in corners])
    return dict(tray=tray, cell=cell, picture=picture, blind=blind, source=source,
                rgb=crop.copy(), outline=omask, cellmask=cmask,
                masks={k: window(v, x0, y0, w, h).copy() for k, v in masks.items()},
                mm2_per_px=mm2_per_px, centres=centres, n_components=len(comps),
                shoelace_px=sum(shoelace(c) for c in comps))


def main():
    items = {}
    # one rig photo in memory at a time: group by source
    order = []
    for tray, cell in CHOSEN:
        order.append((manifest[(tray, cell)]['rig_source'], tray, cell, 'rig_before'))
        order.append((after_man[(tray, cell)]['rig_source'], tray, cell, 'rig_after'))
        order.append(('helios' + str(tray), tray, cell, 'helios'))
    for _src, tray, cell, picture in sorted(order):
        print('building', picture, 'tray', tray, cell, flush=True)
        items[(tray, cell, picture)] = build(tray, cell, picture)
    _rig.clear()

    # ---- orientation: every panel turned to face like its rig before panel
    for tray, cell in CHOSEN:
        ref_row, ref_col = axes_of(items[(tray, cell, 'rig_before')]['centres'])
        for picture in PICTURES:
            it = items[(tray, cell, picture)]
            row, col = axes_of(it['centres'])
            it['k'], it['mirrored'] = turns_to_match(row, col, ref_row, ref_col)

    # ---- scores
    rows = []
    for tray, cell in CHOSEN:
        for picture in PICTURES:
            it = items[(tray, cell, picture)]
            o = it['outline']
            o_px = int(o.sum())
            o_in = int((o & it['cellmask']).sum())
            for cut, clean in PAIRINGS:
                run = PNAME[(cut, clean)]
                msk = it['masks'][run] & it['cellmask']
                m_px = int(msk.sum())
                inter = int((msk & o).sum())
                union = int((msk | o).sum())
                camera = 'helios' if picture == 'helios' else 'rig'
                old = old_areas.get(it['blind']) if picture != 'rig_after' else None
                rows.append({
                    'pairing': run, 'cutoff': cut, 'clean_up': clean,
                    'tray': tray, 'cell': cell, 'picture': picture,
                    'is_square': int((tray, cell) == SQUARE),
                    'threshold': CUTOFFS[cut][camera], 'post': CLEANUPS[clean],
                    'source': it['source'], 'outline_file': it['blind'] + '.roi',
                    'outline_components': it['n_components'],
                    'outline_px': o_px, 'outline_shoelace_px': round(it['shoelace_px'], 1),
                    'outline_px_outside_cell': o_px - o_in,
                    'old_imagej_area_px': old if old is not None else '',
                    'mask_px': m_px, 'ratio': round(m_px / o_px, 4), 'iou': round(inter / union, 4),
                    'mm2_per_px': it['mm2_per_px'],
                    'outline_mm2': round(o_px * it['mm2_per_px'], 1),
                    'mask_mm2': round(m_px * it['mm2_per_px'], 1),
                    'panel_quarter_turns': it['k'], 'mirrored_vs_rig_before': int(it['mirrored']),
                })
    with open(OUT_CSV, 'w', newline='') as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0]))
        wr.writeheader()
        wr.writerows(rows)
    print('wrote', len(rows), 'rows to', OUT_CSV)
    stats = summarise(rows)
    os.makedirs(OUTDIR, exist_ok=True)
    for pr in PAIRINGS:
        sheet(items, rows, pr)
    examples(items, rows)
    summary_png(stats)


def q(v):
    v = np.asarray(v, dtype=float)
    return (f'median {np.median(v):.3f}  min {v.min():.3f}  max {v.max():.3f}  '
            f'middle half {np.percentile(v, 25):.3f}-{np.percentile(v, 75):.3f}')


PLANTS = [c for c in CHOSEN if c != SQUARE]


def summarise(rows):
    print('\n---- sanity: before outlines against the older ImageJ areas (35.2)')
    for r in rows:
        if r['pairing'] == 'shared_closing' and r['picture'] != 'rig_after':
            d = 100 * (r['outline_px'] - r['old_imagej_area_px']) / r['old_imagej_area_px']
            print(f"  {r['outline_file']} tray {r['tray']} {r['cell']} {r['picture']:10s} "
                  f"px {r['outline_px']} old {r['old_imagej_area_px']:.0f} ({d:+.1f}%)  "
                  f"outside cell {r['outline_px_outside_cell']}")
    by = {(r['pairing'], r['tray'], r['cell'], r['picture']): r for r in rows}
    stats = {}
    for pr in PAIRINGS:
        run = PNAME[pr]
        print(f'\n---- {run}  ({CUT_DETAIL[pr[0]]}; {CLEAN_DETAIL[pr[1]]})')
        st = stats[run] = {}
        for pic in PICTURES:
            ratio = [by[(run, t, c, pic)]['ratio'] for t, c in PLANTS]
            iou = [by[(run, t, c, pic)]['iou'] for t, c in PLANTS]
            st[pic] = ratio
            print(f'  {pic:10s} ratio {q(ratio)}')
            print(f'  {"":10s} IoU   {q(iou)}')
        for pic in ('rig_before', 'rig_after'):
            pr_ = [by[(run, t, c, pic)]['ratio'] / by[(run, t, c, 'helios')]['ratio'] for t, c in PLANTS]
            st[pic + '/helios'] = pr_
            print(f'  paired {pic}/helios ratio: median {np.median(pr_):.3f} range {min(pr_):.3f}-{max(pr_):.3f}')
        for pic in PICTURES:
            r = by[(run, *SQUARE, pic)]
            print(f"  square {pic:10s} outline {r['outline_mm2']} mm2  mask {r['mask_mm2']} mm2  "
                  f"ratio {r['ratio']} IoU {r['iou']}")
    print('\n---- step effects, per plant change in ratio (median, range)')

    def eff(a, b, pic):
        d = np.array(stats[PNAME[b]][pic]) - np.array(stats[PNAME[a]][pic])
        return f'{np.median(d):+.3f} ({d.min():+.3f} to {d.max():+.3f})'
    for clean in CLEANUPS:
        for pic in PICTURES:
            print(f'  cutoff shared->own, clean-up {clean:7s} {pic:10s} {eff(("shared", clean), ("own", clean), pic)}')
    for cut in CUTOFFS:
        for pic in PICTURES:
            print(f'  clean-up closing->speck, cutoff {cut:6s} {pic:10s} {eff((cut, "closing"), (cut, "speck"), pic)}')
    return stats


# ---------------------------------------------------------------- pictures for Aaron

PANEL = 340
PINK = np.array([255, 60, 170], dtype=np.float32)
TITLES = {'rig_before': 'rig before', 'helios': 'Helios', 'rig_after': 'rig after'}
FONT_B = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FONT_R = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'


def fonts(big, small):
    return ImageFont.truetype(FONT_B, big), ImageFont.truetype(FONT_R, small)


def panel(it, run):
    rgb = it['rgb'].astype(np.float32)
    cm = it['cellmask']
    ys, xs = np.nonzero(cm)
    pad = 8
    y0, y1 = max(ys.min() - pad, 0), min(ys.max() + pad + 1, cm.shape[0])
    x0, x1 = max(xs.min() - pad, 0), min(xs.max() + pad + 1, cm.shape[1])
    m = it['masks'][run] & cm
    img = rgb.copy()
    img[~cm] *= 0.45
    img[m] = 0.45 * img[m] + 0.55 * PINK
    img = img[y0:y1, x0:x1]
    out = it['outline'][y0:y1, x0:x1]
    k = it['k']
    img = np.ascontiguousarray(np.rot90(img, k))
    out = np.ascontiguousarray(np.rot90(out, k)).astype(np.uint8)
    s = PANEL / max(img.shape[:2])
    small = cv2.resize(img.clip(0, 255).astype(np.uint8), (round(img.shape[1] * s), round(img.shape[0] * s)),
                       interpolation=cv2.INTER_AREA)
    contours, _ = cv2.findContours(out, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    scaled = [np.round((c.astype(np.float32) + 0.5) * s - 0.5).astype(np.int32) for c in contours]
    cv2.polylines(small, scaled, True, (255, 255, 0), 2, lineType=cv2.LINE_AA)
    canvas = np.full((PANEL, PANEL, 3), 255, np.uint8)
    canvas[:small.shape[0], :small.shape[1]] = small
    return canvas


def put_panel(im, d, items, sc, run, tray, cell, pic, x, y, font, small):
    it = items[(tray, cell, pic)]
    r = sc[(run, tray, cell, pic)]
    im.paste(Image.fromarray(panel(it, run)), (x, y))
    t = f"ratio {r['ratio']:.2f}   IoU {r['iou']:.2f}"
    if it['mirrored']:
        t += '  MIRRORED'
    d.text((x, y + PANEL + 4), t, fill='black', font=font)
    d.text((x, y + PANEL + 30), f"outline {r['outline_mm2']:.0f} mm2, mask {r['mask_mm2']:.0f} mm2",
           fill='black', font=small)


def sheet(items, rows, pr):
    run = PNAME[pr]
    sc = {(r['pairing'], r['tray'], r['cell'], r['picture']): r for r in rows}
    font, small = fonts(22, 19)
    LEFT, GAP, TXT, HEAD = 230, 14, 54, 154
    W = LEFT + 3 * (PANEL + GAP) + GAP
    H = HEAD + len(CHOSEN) * (PANEL + TXT + GAP)
    im = Image.new('RGB', (W, H), 'white')
    d = ImageDraw.Draw(im)
    d.text((12, 8), f'{CUT_WORDS[pr[0]]}, {CLEAN_WORDS[pr[1]]}', fill='black', font=font)
    for n, line in enumerate((f'{CUT_DETAIL[pr[0]]}; {CLEAN_DETAIL[pr[1]]}; only inside the cell opening.',
                              'Pink = mask. Yellow line = hand outline drawn on that same picture.',
                              'Panels turned (quarter or half turns) to face like the rig before panel.')):
        d.text((12, 40 + 24 * n), line, fill='black', font=small)
    for j, pic in enumerate(PICTURES):
        d.text((LEFT + GAP + j * (PANEL + GAP), HEAD - 34), TITLES[pic], fill='black', font=font)
    for i, (tray, cell) in enumerate(CHOSEN):
        y = HEAD + i * (PANEL + TXT + GAP)
        d.text((12, y + PANEL // 2 - 24), f'tray {tray}, cell {cell}', fill='black', font=font)
        if (tray, cell) == SQUARE:
            d.text((12, y + PANEL // 2 + 6), '20 mm test square', fill='black', font=small)
        for j, pic in enumerate(PICTURES):
            put_panel(im, d, items, sc, run, tray, cell, pic, LEFT + GAP + j * (PANEL + GAP), y, font, small)
    path = f'{OUTDIR}/sheet_{run}.jpg'
    im.save(path, quality=88)
    print('sheet', path, im.size)


EXAMPLES = [((3, 'B2'), "the rig's lowest ratio"), ((1, 'C3'), "Helios's highest ratio"),
            ((4, 'C3'), 'a typical cell')]


def examples(items, rows):
    sc = {(r['pairing'], r['tray'], r['cell'], r['picture']): r for r in rows}
    font, small = fonts(22, 19)
    big = ImageFont.truetype(FONT_B, 30)
    LEFT, GAP, TXT, HEAD, BHEAD = 350, 14, 54, 110, 90
    W = LEFT + 3 * (PANEL + GAP) + GAP
    block = BHEAD + len(PAIRINGS) * (PANEL + TXT + GAP)
    H = HEAD + len(EXAMPLES) * (block + 30)
    im = Image.new('RGB', (W, H), 'white')
    d = ImageDraw.Draw(im)
    for n, line in enumerate(('Three cells under the four pairings of cutoff and clean-up, only inside the cell opening.',
                              'Pink = mask. Yellow line = hand outline drawn on that same picture.',
                              'Panels turned (quarter or half turns) to face like the rig before panel.')):
        d.text((12, 8 + 26 * n), line, fill='black', font=small)
    y = HEAD
    for (tray, cell), why in EXAMPLES:
        d.line([(12, y), (W - 12, y)], fill='black', width=3)
        d.text((12, y + 10), f'tray {tray}, cell {cell}: {why}', fill='black', font=big)
        for j, pic in enumerate(PICTURES):
            d.text((LEFT + GAP + j * (PANEL + GAP), y + BHEAD - 32), TITLES[pic], fill='black', font=font)
        yy = y + BHEAD
        for pr in PAIRINGS:
            d.text((12, yy + PANEL // 2 - 30), CUT_WORDS[pr[0]], fill='black', font=font)
            d.text((12, yy + PANEL // 2 + 2), CLEAN_WORDS[pr[1]], fill='black', font=font)
            for j, pic in enumerate(PICTURES):
                put_panel(im, d, items, sc, PNAME[pr], tray, cell, pic, LEFT + GAP + j * (PANEL + GAP), yy, font, small)
            yy += PANEL + TXT + GAP
        y += block + 30
    path = f'{OUTDIR}/examples.jpg'
    im.save(path, quality=88)
    print('examples', path, im.size)


def summary_png(stats):
    head = ImageFont.truetype(FONT_B, 30)
    big = ImageFont.truetype(FONT_B, 40)
    lab = ImageFont.truetype(FONT_B, 28)
    sub = ImageFont.truetype(FONT_R, 26)
    cols = [('rig_before', 'rig before'), ('helios', 'Helios'), ('rig_after', 'rig after'),
            ('rig_before/helios', 'rig before\n/ Helios'), ('rig_after/helios', 'rig after\n/ Helios')]
    LEFT, CW, RH, TOP = 470, 250, 130, 250
    W = LEFT + len(cols) * CW + 30
    H = TOP + len(PAIRINGS) * RH + 150
    im = Image.new('RGB', (W, H), 'white')
    d = ImageDraw.Draw(im)
    d.text((20, 16), 'Plant area found by the mask, as a share of the hand outline on the same picture',
           fill='black', font=head)
    d.text((20, 60), '9 plants, 12 November 2026. Big number: median. Under it: lowest to highest.',
           fill='black', font=sub)
    d.text((20, 94), 'Last two columns: per plant, rig ratio divided by Helios ratio.', fill='black', font=sub)
    for j, (_k, name) in enumerate(cols):
        d.multiline_text((LEFT + j * CW + 10, TOP - 90), name, fill='black', font=lab, spacing=4)
    for i, pr in enumerate(PAIRINGS):
        y = TOP + i * RH
        if i % 2 == 0:
            d.rectangle([(10, y), (W - 10, y + RH)], fill=(238, 238, 238))
        d.text((20, y + 22), CUT_WORDS[pr[0]], fill='black', font=lab)
        d.text((20, y + 64), CLEAN_WORDS[pr[1]], fill='black', font=lab)
        st = stats[PNAME[pr]]
        for j, (k, _name) in enumerate(cols):
            v = np.asarray(st[k])
            d.text((LEFT + j * CW + 10, y + 14), f'{np.median(v):.2f}', fill='black', font=big)
            d.text((LEFT + j * CW + 10, y + 70), f'{v.min():.2f} to {v.max():.2f}', fill='black', font=sub)
    d.line([(LEFT + 3 * CW - 2, TOP - 100), (LEFT + 3 * CW - 2, TOP + len(PAIRINGS) * RH)], fill='black', width=3)
    yb = TOP + len(PAIRINGS) * RH + 24
    d.text((20, yb), "Helios's cutoff is 0.10 in both settings, so Helios changes only with the clean-up.",
           fill='black', font=sub)
    d.text((20, yb + 36), 'The 5 x 5 pixel closing is about 1.0 mm on the rig but about 0.5 mm on Helios.',
           fill='black', font=sub)
    path = f'{OUTDIR}/summary.png'
    im.save(path)
    print('summary', path, im.size)


if __name__ == '__main__':
    main()
