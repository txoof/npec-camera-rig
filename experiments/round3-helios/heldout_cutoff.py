"""Does the rig's cutoff hold on data it was not chosen on? (issue 589, metrology log 35.10)

The method is 35.10, written before this run. This script only carries it out.

1. Sweep 4G-3B-R over R+G+B from -0.20 to +0.30 in 0.01 steps, speck removal
   (full_run.discard_small: 8-connected blobs under 1 mm2 dropped, on the whole picture), mask
   restricted to the cell opening, scored against the hand outline drawn on the same picture.
   Rig: the 12 November before photos. Helios: the FishEyeCorrected pictures. 9 plants (tray 7 C3,
   the 20 mm square, kept out of every plant statistic). Chosen: highest median IoU per camera.
2. Leave-one-out: each plant scored with the cutoff chosen on the other 8.
3. The step 1 rig cutoff on the 12 November rig after photos (outlines of 35.8).
4. New plants: the 15 outlines of section 24 (3 November production still, drawn from nothing),
   and, as a second set with its own caveats, the production cells of section 33 whose truth was
   corrected by Aaron. Cells that are one of the 9 plants (same tray and cell, earlier date) are
   kept out.

Each picture's crop, outline, cell and speck scale come from score_own_outlines.build, so the
masks are the ones of 35.9: at rig -0.05 and Helios 0.10 the sweep reproduces
score_own_outlines.csv (own_speck rows) pixel for pixel, and the script stops if it does not.

Also, as extra information outside 35.10: the original criterion of threshold_sweep.py (median
ratio closest to 1.0) applied to these cell-restricted masks on the 0.01 grid.

    PYTHONPATH=<worktree>/src .venv/bin/python experiments/round3-helios/heldout_cutoff.py
Writes heldout_cutoff_sweep.csv (every picture, plant and cutoff), heldout_cutoff.csv (the
results of steps 1 to 4) and heldout_new_plants.csv (step 4 per plant), and the mask sheet
new_plants.jpg / after_photos.jpg in the scratch folder.
"""
import csv
import json
import os
import sqlite3
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', '352-green-threshold', 'code'))
import score_own_outlines as S  # noqa: E402
from rois import read_zip, read_results, raster  # noqa: E402  (section 24's own outline reader)

HOME = os.path.expanduser('~')
STILLS = (f'{HOME}/temp.nobackup/444-amd-reprocess/ac-testing/var/lib/npec-rig/experiments/'
          '2026-10-22_df206967/stills')
DB444 = f'{HOME}/temp.nobackup/444-amd-reprocess/ac-testing/var/lib/npec-rig/rig.db'
T24 = os.path.join(HERE, '..', '352-green-threshold', 'data', 'imagej')
T33 = os.path.join(HERE, '..', 'round3-classifier', 'data')
OUTDIR = f'{HOME}/temp.nobackup/scratch/589-camera-comparison/heldout'
SWEEP_CSV = os.path.join(HERE, 'heldout_cutoff_sweep.csv')
RESULT_CSV = os.path.join(HERE, 'heldout_cutoff.csv')
NEW_CSV = os.path.join(HERE, 'heldout_new_plants.csv')

CUTS = [round(k / 100, 2) for k in range(-20, 31)]      # python floats: compared in float32, as S does
OLD = {'rig': -0.05, 'helios': 0.10}
NINE = set(S.PLANTS)

# ---------------------------------------------------------------- hooks into score_own_outlines
# build() is used unchanged; these two wrappers only record the crop window and the full picture.
_LAST = {}
_window = S.window


def _rec_window(img, x0, y0, w, h):
    _LAST['win'] = (x0, y0, w, h)
    return _window(img, x0, y0, w, h)


def _rec_run_masks(rgb, camera, ppm):
    _LAST['full'] = dict(rgb=rgb, camera=camera, ppm=ppm)
    return {}                                    # the four fixed pairings are not needed here


S.window = _rec_window
S.run_masks = _rec_run_masks


def clean_mask(idx, cut, ppm):
    return S.discard_small(idx > cut, S.MIN_BLOB_MM2 * ppm ** 2)


def score(mask, outline):
    m = int(mask.sum())
    o = int(outline.sum())
    inter = int((mask & outline).sum())
    union = int((mask | outline).sum())
    return m, o, inter, union


# ---------------------------------------------------------------- step 1 to 3 data: the sweep

def sweep_rows():
    order = []
    for tray, cell in S.CHOSEN:
        order.append((S.manifest[(tray, cell)]['rig_source'], tray, cell, 'rig_before'))
        order.append((S.after_man[(tray, cell)]['rig_source'], tray, cell, 'rig_after'))
        order.append(('helios' + str(tray), tray, cell, 'helios'))
    order.sort()
    groups = []
    for src, tray, cell, picture in order:
        if not groups or groups[-1][0] != src:
            groups.append((src, []))
        groups[-1][1].append((tray, cell, picture))
    rows, keep = [], {}
    for src, members in groups:
        built = []
        for tray, cell, picture in members:
            print('building', picture, tray, cell, flush=True)
            it = S.build(tray, cell, picture)
            if picture == 'helios':
                full = _LAST['full']
            else:
                p = S._rig[it['source'][:-4]]
                full = dict(rgb=p['rgb'], ppm=p['ppm'], camera='rig')
            built.append((it, _LAST['win']))
        idx = S.index_map(full['rgb'])
        for cut in CUTS:
            cm = clean_mask(idx, cut, full['ppm'])
            for it, (x0, y0, w, h) in built:
                msk = cm[y0:y0 + h, x0:x0 + w] & it['cellmask']
                it.setdefault('packed', {})[cut] = np.packbits(msk)
                m, o, inter, union = score(msk, it['outline'])
                rows.append(dict(picture=it['picture'], tray=it['tray'], cell=it['cell'],
                                 is_square=int((it['tray'], it['cell']) == S.SQUARE), cutoff=cut,
                                 mask_px=m, outline_px=o, inter_px=inter, union_px=union,
                                 ratio=round(m / o, 5), iou=round(inter / union, 5),
                                 ppm=round(full['ppm'], 4), source=it['source']))
                if picture_key(it) not in keep:
                    keep[picture_key(it)] = it
        S._rig.clear()
    return rows, keep


def picture_key(it):
    return (it['tray'], it['cell'], it['picture'])


def check_against_35_9(rows):
    ref = {(r['pairing'], int(r['tray']), r['cell'], r['picture']): r
           for r in csv.DictReader(open(S.OUT_CSV))}
    n = 0
    for r in rows:
        cam = 'helios' if r['picture'] == 'helios' else 'rig'
        for pairing, cut in (('own_speck', OLD[cam]), ('shared_speck', 0.10)):
            if r['cutoff'] == cut:
                q = ref[(pairing, r['tray'], r['cell'], r['picture'])]
                assert int(q['mask_px']) == r['mask_px'] and int(q['outline_px']) == r['outline_px'] \
                    and abs(float(q['iou']) - r['iou']) < 1e-4, (r, q)
                n += 1
    print(f'reproduces score_own_outlines.csv on {n} rows (own_speck and shared_speck)')
    return n


# ---------------------------------------------------------------- choosing

def table(rows, picture):
    """{cutoff: {(tray, cell): row}} for the 9 plants of one picture."""
    t = {c: {} for c in CUTS}
    for r in rows:
        if r['picture'] == picture and (r['tray'], r['cell']) in NINE:
            t[r['cutoff']][(r['tray'], r['cell'])] = r
    return t


def best_iou(t, plants):
    meds = [(float(np.median([t[c][p]['iou'] for p in plants])), c) for c in CUTS]
    top = max(m for m, _ in meds)
    ties = [c for m, c in meds if m == top]
    return ties[0], top, ties                    # lowest cutoff among exact ties


def closest_ratio(t, plants):
    return min(CUTS, key=lambda c: abs(np.median([t[c][p]['ratio'] for p in plants]) - 1.0))


def med(t, c, key, plants):
    return float(np.median([t[c][p][key] for p in plants]))


# ---------------------------------------------------------------- step 4: new plants

def ro_db():
    return sqlite3.connect(f'file:{DB444}?mode=ro&immutable=1', uri=True)


def stored_cells(db, capture_id, tray):
    return {c: np.array(json.loads(k)) for c, k in db.execute(
        'select cell, corners from cell_reading where capture_id=? and tray_id=?', (capture_id, tray))}


def place_new(stem):
    """The still's tray placements and flat scale, by score_own_outlines.rig_photo (the app's code)."""
    S.RIGDIR = STILLS
    p = S.rig_photo(stem)
    return p


def cell_of(cells, cx, cy):
    for name, c in cells.items():
        if cv2.pointPolygonTest(np.asarray(c.corners, np.float32), (float(cx), float(cy)), False) >= 0:
            return name
    return None


def score_in_cell(idx_full, ppm, cut, corners, outline_full_box, outline_mask, restrict_outline):
    """Mask and outline in a window round the cell and the outline. outline_full_box = (x0, y0, w, h)
    of outline_mask in the full picture."""
    corners = np.asarray(corners, float)
    ox, oy, ow, oh = outline_full_box
    x0 = int(min(corners[:, 0].min(), ox)) - 4
    y0 = int(min(corners[:, 1].min(), oy)) - 4
    x1 = int(max(corners[:, 0].max(), ox + ow)) + 5
    y1 = int(max(corners[:, 1].max(), oy + oh)) + 5
    w, h = x1 - x0, y1 - y0
    cellm = S.poly_mask((h, w), [(x - x0, y - y0) for x, y in corners])
    out = np.zeros((h, w), bool)
    out[oy - y0:oy - y0 + oh, ox - x0:ox - x0 + ow] = outline_mask
    out_used = out & cellm if restrict_outline else out
    res = {}
    for c in cut:
        msk = idx_full['clean'][c][y0:y0 + h, x0:x0 + w] & cellm
        res[c] = score(msk, out_used) + (int((out & ~cellm).sum()),)
    return res, (x0, y0, w, h), cellm, out_used


def crop_of(rgb, full, win):
    x0, y0, w, h = win
    return dict(rgb=rgb[y0:y0 + h, x0:x0 + w].copy(),
                masks={c: m[y0:y0 + h, x0:x0 + w].copy() for c, m in full['clean'].items()})


def new_plants(cuts_used):
    db = ro_db()
    rows, sheet = [], []
    # ---- section 24: 15 outlines drawn from nothing on the 3 November still, two passes
    stem = '2026-11-03/105853_597207'
    p = place_new(stem)
    man = {r['file']: r for r in csv.DictReader(open(os.path.join(T24, 'manifest.csv')))}
    passes = {}
    for k in (1, 2):
        zp = [f for f in os.listdir(T24) if f.startswith(f'pass_{k}_') and f.endswith('.roi.zip')][0]
        rp = [f for f in os.listdir(T24) if f.startswith(f'pass_{k}_') and f.endswith('Results.csv')][0]
        rs = read_zip(os.path.join(T24, zp))
        res = read_results(os.path.join(T24, rp))
        if k == 1:
            res = res[:15] + [res[16]]       # as section 24's compare.py: row 16 was not saved
        passes[k] = {r['Label'].split(':')[0]: (typ, poly, int(r['Area'])) for (_n, typ, poly), r in zip(rs, res)}
    idx = S.index_map(p['rgb'])
    full = {'clean': {c: clean_mask(idx, c, p['ppm']) for c in cuts_used}}
    cells_by_tray = {}
    stored = {}
    for f, m in man.items():
        if f.endswith('_t6_p1.tif'):
            continue                          # replaced by t6_p1b (section 24)
        tray = int(m['tray'])
        if tray not in cells_by_tray:
            cells_by_tray[tray] = S.rig_cells(stem, tray)
            stored[tray] = stored_cells(db, 19380, tray)
        cells = cells_by_tray[tray]
        x0, y0, w, h = (int(m[k]) for k in ('x0', 'y0', 'width', 'height'))
        for k in (1, 2):
            typ, poly, area = passes[k][f]
            om = raster(poly, w, h) if typ == 0 else None
            if om is None:                     # only its box was saved: centre of the crop
                cy, cx = y0 + h / 2, x0 + w / 2
            else:
                ys, xs = np.nonzero(om)
                cy, cx = y0 + ys.mean() + 0.5, x0 + xs.mean() + 0.5
            cell = cell_of(cells, cx, cy)
            dev = float(np.abs(np.asarray(cells[cell].corners) - stored[tray][cell]).max()) if cell else None
            base = dict(set='24', background='bare soil', outline=f'{os.path.basename(f)[25:-4]} pass {k}', pass_=k, tray=tray,
                        cell=cell, date='2026-11-03', capture=19380,
                        among_the_9=int((tray, cell) in NINE), box_only=int(typ != 0),
                        imagej_area_px=area, cell_vs_stored_max_px=round(dev, 2) if dev is not None else '')
            if om is None:
                for c in cuts_used:
                    res, *_ = score_in_cell(full, p['ppm'], [c], cells[cell].corners, (x0, y0, w, h),
                                            np.zeros((h, w), bool), False)
                    mpx = res[c][0]
                    rows.append(dict(base, cutoff=c, mask_px=mpx, outline_px=area, iou='',
                                     ratio=round(mpx / area, 5), outline_px_outside_cell=''))
                continue
            res, win, cellm, out_used = score_in_cell(full, p['ppm'], cuts_used, cells[cell].corners,
                                                      (x0, y0, w, h), om, False)
            for c in cuts_used:
                mpx, opx, inter, union, outside = res[c]
                rows.append(dict(base, cutoff=c, mask_px=mpx, outline_px=opx, iou=round(inter / union, 5),
                                 ratio=round(mpx / opx, 5), outline_px_outside_cell=outside))
            if k == 1:
                sheet.append(dict(label=f"sec. 24, tray {tray} {cell}", sub='3 Nov, bare soil', **crop_of(p['rgb'], full, win), cellm=cellm,
                                  out=out_used, among=(tray, cell) in NINE,
                                  rowkey=('24', base['outline'])))
    S._rig.clear()
    del full, idx

    # ---- section 33: production cells whose truth Aaron corrected (corrected drafts, not drawn
    # from nothing; every leaf in the crop counts, neighbours too; yellow is not plant). The truth
    # is restricted to the cell, like the mask, because it holds the neighbours' leaves.
    man33 = {r['id']: r for r in csv.DictReader(open(os.path.join(T33, 'manifest.csv')))}
    photos = {r['day']: r for r in csv.DictReader(open(os.path.join(T33, 'photos_manifest.csv'))) if r['rig'] == 'prod'}
    truth = [r for r in csv.DictReader(open(os.path.join(T33, 'truth', 'truth_index.csv')))
             if r['rig'] == 'prod' and r['truth_source'] == 'corrected by Aaron']
    truth.sort(key=lambda r: r['day'])
    cur = None
    for r in truth:
        m = man33[r['id']]
        day = r['day']
        stem = f"{day}/{os.path.basename(photos[day]['file']).split('_', 1)[1][:-4]}"
        if stem != cur:
            S._rig.clear()
            p = place_new(stem)
            idx = S.index_map(p['rgb'])
            full = {'clean': {c: clean_mask(idx, c, p['ppm']) for c in cuts_used}}
            cur = stem
        tray, cell = int(m['tray']), m['cell']
        cells = S.rig_cells(stem, tray)
        st = stored_cells(db, int(m['capture_id']), tray)
        dev = float(np.abs(np.asarray(cells[cell].corners) - st[cell]).max()) if cell in st else None
        x0, y0, w, h = (int(m[k]) for k in ('crop_x0', 'crop_y0', 'crop_w', 'crop_h'))
        crop = np.array(Image.open(os.path.join(T33, 'crops', r['file'] + '.png')).convert('RGB'))
        assert np.array_equal(crop, p['rgb'][y0:y0 + h, x0:x0 + w]), r['id']
        tm = np.array(Image.open(os.path.join(T33, 'truth', r['file'] + '_truth.png')).convert('L')) > 127
        assert tm.shape == (h, w)
        res, win, cellm, out_used = score_in_cell(full, p['ppm'], cuts_used, cells[cell].corners,
                                                  (x0, y0, w, h), tm, True)
        base = dict(set='33', background='blue mat' if 'blue mat' in m['stratum'] else 'bare soil', outline=r['id'], pass_='', tray=tray, cell=cell, date=day,
                    capture=int(m['capture_id']), among_the_9=int((tray, cell) in NINE), box_only=0,
                    imagej_area_px=int(r['truth_px']),
                    cell_vs_stored_max_px=round(dev, 2) if dev is not None else '')
        for c in cuts_used:
            mpx, opx, inter, union, outside = res[c]
            rows.append(dict(base, cutoff=c, mask_px=mpx, outline_px=opx,
                             iou=round(inter / union, 5) if union else '',
                             ratio=round(mpx / opx, 5) if opx else '', outline_px_outside_cell=outside))
        sheet.append(dict(label=f"sec. 33 {r['id']}, tray {tray} {cell}", sub=f"{day[5:]}, {base['background']}", **crop_of(p['rgb'], full, win),
                          cellm=cellm, out=out_used, among=(tray, cell) in NINE,
                          rowkey=('33', r['id'])))
    S._rig.clear()
    return rows, sheet


# ---------------------------------------------------------------- pictures

FONT_B = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FONT_R = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
PINK = np.array([255, 60, 170], np.float32)
P = 300


def draw_panel(rgb, cellm, mask, outline):
    img = rgb.astype(np.float32).copy()
    img[~cellm] *= 0.45
    img[mask] = 0.45 * img[mask] + 0.55 * PINK
    s = P / max(img.shape[:2])
    small = cv2.resize(img.clip(0, 255).astype(np.uint8), (round(img.shape[1] * s), round(img.shape[0] * s)),
                       interpolation=cv2.INTER_AREA)
    contours, _ = cv2.findContours(outline.astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    scaled = [np.round((c.astype(np.float32) + 0.5) * s - 0.5).astype(np.int32) for c in contours]
    cv2.polylines(small, scaled, True, (255, 255, 0), 2, lineType=cv2.LINE_AA)
    canvas = np.full((P, P, 3), 255, np.uint8)
    canvas[:small.shape[0], :small.shape[1]] = small
    return canvas


def mask_sheet(panels, title, lines, path, ncol=5):
    font, small = ImageFont.truetype(FONT_B, 20), ImageFont.truetype(FONT_R, 18)
    GAP, TXT, HEAD = 14, 98, 40 + 26 * (len(lines) + 1)
    nrow = (len(panels) + ncol - 1) // ncol
    W = GAP + ncol * (P + GAP)
    im = Image.new('RGB', (W, HEAD + nrow * (P + TXT + GAP)), 'white')
    d = ImageDraw.Draw(im)
    d.text((GAP, 8), title, fill='black', font=ImageFont.truetype(FONT_B, 26))
    for n, line in enumerate(lines):
        d.text((GAP, 44 + 26 * n), line, fill='black', font=small)
    for i, pn in enumerate(panels):
        x, y = GAP + (i % ncol) * (P + GAP), HEAD + (i // ncol) * (P + TXT + GAP)
        im.paste(Image.fromarray(pn['img']), (x, y))
        d.text((x, y + P + 4), pn['l1'], fill='black', font=font)
        d.text((x, y + P + 28), pn['l2'], fill='black', font=small)
        for n, key in enumerate(('l3', 'l4')):
            if pn.get(key):
                d.text((x, y + P + 50 + 22 * n), pn[key], fill='black', font=small)
    im.save(path, quality=88)
    print('picture', path, im.size)


# ---------------------------------------------------------------- main

def fmt(v):
    return f'{v:.3f}'


def main():
    os.makedirs(OUTDIR, exist_ok=True)
    rows, items = sweep_rows()
    with open(SWEEP_CSV, 'w', newline='') as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0]))
        wr.writeheader()
        wr.writerows(rows)
    print('wrote', len(rows), 'rows to', SWEEP_CSV)
    check_against_35_9(rows)

    plants = sorted(NINE)
    out = []

    def add(step, camera, what, value, note=''):
        out.append(dict(step=step, camera=camera, what=what, value=value, note=note))
        print(f'{step:>4} {camera:7s} {what:55s} {value}  {note}')

    chosen = {}
    for camera, pic in (('rig', 'rig_before'), ('helios', 'helios')):
        t = table(rows, pic)
        c, top, ties = best_iou(t, plants)
        chosen[camera] = c
        add('1', camera, 'chosen cutoff (highest median IoU, 9 plants)', c,
            '' if len(ties) == 1 else f'exact ties at {ties}, lowest taken')
        add('1', camera, 'all-9 median IoU at chosen', fmt(top),
            f"range {min(t[c][p]['iou'] for p in plants):.3f}-{max(t[c][p]['iou'] for p in plants):.3f}")
        add('1', camera, 'all-9 median ratio at chosen', fmt(med(t, c, 'ratio', plants)),
            f"range {min(t[c][p]['ratio'] for p in plants):.3f}-{max(t[c][p]['ratio'] for p in plants):.3f}")
        o = OLD[camera]
        add('1', camera, f'all-9 median IoU at the old cutoff {o}', fmt(med(t, o, 'iou', plants)))
        add('1', camera, f'all-9 median ratio at the old cutoff {o}', fmt(med(t, o, 'ratio', plants)))
        near = [cc for cc in CUTS if med(t, cc, 'iou', plants) >= top - 0.005]
        add('1', camera, 'cutoffs within 0.005 of the best median IoU', f'{near[0]} to {near[-1]}')
        sq = [r for r in rows if r['picture'] == pic and r['is_square'] and r['cutoff'] == c][0]
        add('1', camera, 'square at chosen: ratio / IoU', f"{sq['ratio']:.3f} / {sq['iou']:.3f}")

        # step 2
        lo_iou, lo_ratio, lo_cut = [], [], []
        for p in plants:
            others = [q for q in plants if q != p]
            cc, _, _ = best_iou(t, others)
            lo_cut.append(cc)
            lo_iou.append(t[cc][p]['iou'])
            lo_ratio.append(t[cc][p]['ratio'])
            out.append(dict(step='2 per plant', camera=camera, what=f'tray {p[0]} {p[1]}',
                            value=cc, note=f"left-out IoU {t[cc][p]['iou']:.4f} ratio {t[cc][p]['ratio']:.4f}; "
                                           f"all-9 IoU {t[c][p]['iou']:.4f} ratio {t[c][p]['ratio']:.4f}"))
        a_iou, a_ratio = med(t, c, 'iou', plants), med(t, c, 'ratio', plants)
        add('2', camera, 'leave-one-out cutoffs chosen (range)', f'{min(lo_cut)} to {max(lo_cut)}',
            f'{sorted(lo_cut)}')
        add('2', camera, 'left-out median IoU', fmt(np.median(lo_iou)),
            f'change from all-9 {np.median(lo_iou) - a_iou:+.4f}')
        add('2', camera, 'left-out median ratio', fmt(np.median(lo_ratio)),
            f'change from all-9 {100 * (np.median(lo_ratio) / a_ratio - 1):+.2f}%')

        # extra: the original criterion on these masks
        cr = closest_ratio(t, plants)
        add('extra', camera, 'original criterion (median ratio closest to 1.0), 0.01 grid', cr,
            f'median ratio {med(t, cr, "ratio", plants):.3f}, median IoU {med(t, cr, "iou", plants):.3f}')
        cr5 = min([cc for cc in CUTS if abs(round(cc * 20) - cc * 20) < 1e-9 and cc >= -0.10],
                  key=lambda cc: abs(med(t, cc, 'ratio', plants) - 1.0))
        add('extra', camera, 'original criterion on the original 0.05 grid (-0.10 to 0.30)', cr5,
            f'median ratio {med(t, cr5, "ratio", plants):.3f}')

    # step 3
    ta = table(rows, 'rig_after')
    tb = table(rows, 'rig_before')
    c = chosen['rig']
    add('3', 'rig', f'after photos at the step 1 cutoff {c}: median IoU', fmt(med(ta, c, 'iou', plants)),
        f"change from all-9 before {med(ta, c, 'iou', plants) - med(tb, c, 'iou', plants):+.4f}")
    add('3', 'rig', f'after photos at the step 1 cutoff {c}: median ratio', fmt(med(ta, c, 'ratio', plants)),
        f"change from all-9 before {100 * (med(ta, c, 'ratio', plants) / med(tb, c, 'ratio', plants) - 1):+.2f}%")
    ca, topa, _ = best_iou(ta, plants)
    add('3', 'rig', 'for information: the after photos\' own best cutoff', ca, f'median IoU {topa:.3f}')
    add('3', 'rig', 'after photos at -0.05: median IoU / ratio',
        f"{med(ta, -0.05, 'iou', plants):.3f} / {med(ta, -0.05, 'ratio', plants):.3f}")

    # step 4
    cuts_used = sorted({chosen['rig'], -0.05})
    nrows, sheet = new_plants(cuts_used)
    with open(NEW_CSV, 'w', newline='') as f:
        wr = csv.DictWriter(f, fieldnames=list(nrows[0]))
        wr.writeheader()
        wr.writerows(nrows)
    print('wrote', len(nrows), 'rows to', NEW_CSV)
    a_iou, a_ratio = med(tb, c, 'iou', plants), med(tb, c, 'ratio', plants)
    for setname, pas, bg, label in (('24', 1, 'bare soil', 'sec. 24 pass 1, bare soil'),
                                    ('24', 2, 'bare soil', 'sec. 24 pass 2, bare soil'),
                                    ('33', '', 'bare soil', 'sec. 33 corrected, bare soil'),
                                    ('33', '', 'blue mat', 'sec. 33 corrected, blue mat')):
        for cc in cuts_used:
            sel = [r for r in nrows if r['set'] == setname and r['pass_'] == pas and r['cutoff'] == cc
                   and r['background'] == bg]
            new = [r for r in sel if not r['among_the_9']]
            ious = [r['iou'] for r in new if r['iou'] != '']
            ratios = [r['ratio'] for r in new if r['ratio'] != '']
            excl = [f"{r['tray']} {r['cell']}" for r in sel if r['among_the_9']]
            add('4', 'rig', f'{label} at {cc}: n plants (IoU n) / median IoU / median ratio',
                f'{len(ratios)} ({len(ious)}) / {np.median(ious):.3f} / {np.median(ratios):.3f}',
                (f'IoU change {np.median(ious) - a_iou:+.4f}, ratio change '
                 f'{100 * (np.median(ratios) / a_ratio - 1):+.2f}% from all-9 at {c}' if cc == c else '')
                + (f'; left out as one of the 9: {excl}' if excl else ''))
    with open(RESULT_CSV, 'w', newline='') as f:
        wr = csv.DictWriter(f, fieldnames=list(out[0]))
        wr.writeheader()
        wr.writerows(out)
    print('wrote', RESULT_CSV)

    # pictures: new plants at the chosen cutoff, after photos at the chosen cutoff
    nr = {(r['set'], r['outline'] if r['set'] == '33' else r['outline'], r['cutoff']): r for r in nrows}
    panels = []
    for s in sheet:
        msk = s['masks'][c] & s['cellm']
        r = nr[(s['rowkey'][0], s['rowkey'][1], c)]
        iou = f"IoU {r['iou']:.2f}" if r['iou'] != '' else 'IoU -'
        panels.append(dict(img=draw_panel(s['rgb'], s['cellm'], msk, s['out']),
                           l1=s['label'], l2=s['sub'], l3=f"ratio {r['ratio']:.2f}   {iou}",
                           l4='one of the 9 (earlier date): left out' if s['among'] else ''))
    mask_sheet(panels, f'New plants, rig cutoff {c} with speck removal, only inside the cell',
               ['Pink = mask. Yellow line = hand outline (section 24, pass 1) or corrected truth (section 33,',
                'restricted to the cell). Darkened = outside the cell opening. Not turned; north is up in the photo.',
                'The 9 plants the cutoff was chosen on (12 November) all sit on blue mats, laid 6 November.'],
               f'{OUTDIR}/new_plants.jpg')
    panels = []
    for tray, cell in S.CHOSEN:
        for pic in ('rig_before', 'rig_after'):
            it = items[(tray, cell, pic)]
            msk = np.unpackbits(it['packed'][c], count=it['cellmask'].size).reshape(it['cellmask'].shape).astype(bool)
            r = [q for q in rows if q['picture'] == pic and q['tray'] == tray and q['cell'] == cell
                 and q['cutoff'] == c][0]
            img = draw_panel(it['rgb'], it['cellmask'], msk, it['outline'])
            img = np.ascontiguousarray(np.rot90(img, 2)) if (pic == 'rig_after' and S.after_man[(tray, cell)]['turn_deg'] == 180) else img
            panels.append(dict(img=img, l1=f"tray {tray} {cell}, {'before' if pic == 'rig_before' else 'after'}",
                               l2=f"ratio {r['ratio']:.2f}   IoU {r['iou']:.2f}",
                               l3='20 mm test square' if (tray, cell) == S.SQUARE else ''))
    mask_sheet(panels, f'12 November rig photos, before and after, cutoff {c} with speck removal',
               ['Pink = mask, only inside the cell. Yellow line = hand outline drawn on that same picture.',
                'Each pair: before on the left, after on the right. Darkened = outside the cell opening.',
                'After panels turned as they were outlined (tray 5 C3 and tray 7 C3 half a turn).'],
               f'{OUTDIR}/after_photos.jpg', ncol=4)


if __name__ == '__main__':
    main()
