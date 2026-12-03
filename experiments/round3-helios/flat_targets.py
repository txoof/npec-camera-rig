"""Flat targets in tray 7, rig against Helios (issue 589, metrology log 35.14). Carries out the method
of 35.14, written before the run.

Modes (run in this order):
  run     masks of the 12 targets on rig before, Helios and rig after, both dates; flat_targets.csv
  stats   size class, known areas, differences, medians and ranges: flat_targets_results.csv
  sheet   the mask sheet (pure red masks)

    PYTHONPATH=<worktree>/src .venv/bin/python experiments/round3-helios/flat_targets.py <mode>
"""
import csv
import os
import pickle
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import all_plants as A  # noqa: E402

S = A.S
HOME = os.path.expanduser('~')
OUTDIR = f'{HOME}/temp.nobackup/scratch/589-camera-comparison/flat-targets'
TMP = A.TMP
CSV = os.path.join(HERE, 'flat_targets.csv')
RES = os.path.join(HERE, 'flat_targets_results.csv')
TRAY = 7
CELLS = ['D2', 'A3', 'B3', 'C3', 'D3', 'A4', 'B4', 'C4', 'D4', 'A5', 'B5', 'C5']
DATES = A.DATES
PICS = ('rig_before', 'helios', 'rig_after')
# calliper means of each size class (log 18.5; the D and F letter swap changes no mean)
KNOWN = {10: np.mean([98.60, 98.97, 98.87, 98.93]), 20: np.mean([397.40, 397.74, 399.27, 398.80]),
         40: np.mean([1599.87, 1596.00]), 55: np.mean([3018.77, 3023.17])}


def fill_largest(m):
    """Holes filled, then the target blob kept (8-connected). The target is the largest blob that is
    close to a rectangle: area at least 0.85 of its minimum-area rectangle and a side ratio of at most
    1.35. If no blob is, the largest blob is kept (the first run used the largest blob alone and
    picked a stray piece on 4 pictures of cell A4; 35.14 Results, deviation 1)."""
    m = ndimage.binary_fill_holes(m)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=8)
    if n <= 1:
        return np.zeros_like(m)
    best = None
    for i in sorted(range(1, n), key=lambda i: -st[i, cv2.CC_STAT_AREA]):
        pts = cv2.findNonZero((lab == i).astype(np.uint8))
        (_, _), (rw, rh), _ = cv2.minAreaRect(pts)
        if min(rw, rh) > 0 and st[i, cv2.CC_STAT_AREA] >= 0.85 * rw * rh and max(rw, rh) / min(rw, rh) <= 1.35:
            best = i
            break
    if best is None:
        best = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    return lab == best


def disk(r):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def measure(idx_crop, plant_crop, cellmask, ppm):
    """plant_crop: rule 1 mask in the crop (specks already removed on the whole picture)."""
    m1 = plant_crop & cellmask
    k1 = fill_largest(m1)
    out = dict(px1=int(k1.sum()), stray1_px=int(m1.sum() - (m1 & k1).sum()), mask1=k1)
    # rule 2: midpoint between the target's level and its background, from this picture alone
    core = cv2.erode(k1.astype(np.uint8), disk(3)).astype(bool)
    near = cv2.dilate(m1.astype(np.uint8), disk(15)).astype(bool)
    bgpix = cellmask & ~near
    lv = float(np.median(idx_crop[core])) if core.sum() else None
    if core.sum() >= 30 and bgpix.sum() >= 30:
        bg = float(np.median(idx_crop[bgpix]))
        mid = (lv + bg) / 2
        raw = (idx_crop > mid) & cellmask
        raw = S.discard_small(raw, S.MIN_BLOB_MM2 * ppm ** 2)
        k2 = fill_largest(raw)
        out.update(px2=int(k2.sum()), mid=mid, level=lv, bg=bg, mask2=k2)
    else:
        out.update(px2=None, mid=None, level=lv, bg=None, mask2=None)
    return out


def run_main():
    rows, crops = {}, {}
    for kind, stem, jobs in A.pictures():
        jobs = [j for j in jobs if j[1] == TRAY]
        if not jobs:
            continue
        print('run', kind, stem, flush=True)
        rgb, ppm, res = A.load(kind, stem, jobs)
        cam = 'rig' if kind == 'rig' else 'helios'
        idx = S.index_map(rgb)
        mask = S.discard_small(idx > A.CUT[cam], S.MIN_BLOB_MM2 * ppm ** 2)
        H, W = rgb.shape[:2]
        half_diag = float(np.hypot(W, H)) / 2
        for key, cells in res.items():
            if len(key) == 4:
                crops[key] = cells
                continue
            date, tray, pic = key
            cen = res[key + ('all',)]
            for name in CELLS:
                corners, centre = cells[name]
                x0, y0, w, h = A.window_of(corners, rgb.shape)
                cm = S.poly_mask((h, w), [(x - x0, y - y0) for x, y in corners])
                ic = idx[y0:y0 + h, x0:x0 + w]
                r = measure(ic, mask[y0:y0 + h, x0:x0 + w], cm, ppm)
                cx, cy = np.asarray(centre, float)
                rows.setdefault((date, name), {})[pic] = dict(
                    r, ppm=ppm, cell_px=int(cm.sum()),
                    dist=float(np.hypot(cx - W / 2, cy - H / 2)) / half_diag,
                    source=os.path.basename(stem))
                crops[key + (name,)] = dict(rgb=rgb[y0:y0 + h, x0:x0 + w].copy(), cellmask=cm,
                                            mask1=r['mask1'], mask2=r['mask2'])
        del rgb, mask, idx
        S._rig.clear()
    with open(f'{TMP}/flat_crops.pkl', 'wb') as f:
        pickle.dump(crops, f, protocol=4)
    out = []
    for (date, cell), pics in sorted(rows.items()):
        d = dict(date=date, cell=cell)
        for p in PICS:
            q = pics[p]
            d.update({f'{p}_photo': q['source'], f'{p}_px_per_mm': round(q['ppm'], 4),
                      f'{p}_px1': q['px1'], f'{p}_mm2_1': round(q['px1'] / q['ppm'] ** 2, 2),
                      f'{p}_stray_mm2_1': round(q['stray1_px'] / q['ppm'] ** 2, 2),
                      f'{p}_px2': q['px2'] if q['px2'] is not None else '',
                      f'{p}_mm2_2': round(q['px2'] / q['ppm'] ** 2, 2) if q['px2'] is not None else '',
                      f'{p}_cell_px': q['cell_px'], f'{p}_cell_mm2': round(q['cell_px'] / q['ppm'] ** 2, 1),
                      f'{p}_dist_from_centre': round(q['dist'], 3)})
        out.append(d)
    with open(CSV, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print('wrote', len(out), 'rows')


def load_rows():
    rows = []
    for r in csv.DictReader(open(CSV)):
        for k, v in list(r.items()):
            if k not in ('date', 'cell') and not k.endswith('_photo'):
                r[k] = float(v) if v != '' else float('nan')
        rows.append(r)
    return rows


def derive(rows):
    # size class from the rig before area (rule 1), median over both dates, nearest class in log area
    med = {}
    for c in CELLS:
        med[c] = float(np.median([r['rig_before_mm2_1'] for r in rows if r['cell'] == c]))
    cls = {c: min(KNOWN, key=lambda k: abs(np.log(med[c] / KNOWN[k]))) for c in CELLS}
    counts = {k: sum(1 for c in CELLS if cls[c] == k) for k in KNOWN}
    assert counts == {10: 4, 20: 4, 40: 2, 55: 2} and cls['C3'] == 20, (counts, cls, med)
    for r in rows:
        r['size_class_mm'] = cls[r['cell']]
        r['known_mm2'] = KNOWN[cls[r['cell']]]
        r['col'], r['row'] = r['cell'][0], int(r['cell'][1])
        for rule in ('1', '2'):
            for p in PICS:
                r[f'{p}_vs_known_{rule}_pct'] = 100 * (r[f'{p}_mm2_{rule}'] / r['known_mm2'] - 1)
            for p in ('rig_before', 'rig_after'):
                r[f'{p}_over_helios_{rule}_pct'] = 100 * (r[f'{p}_mm2_{rule}'] / r[f'helios_mm2_{rule}'] - 1)
                share = {q: r[f'{q}_px{rule}'] / r[f'{q}_cell_px'] for q in (p, 'helios')}
                r[f'{p}_share_over_helios_{rule}_pct'] = 100 * (share[p] / share['helios'] - 1)
        for p in ('rig_before', 'rig_after'):
            r[f'{p}_cell_over_helios_pct'] = 100 * (r[f'{p}_cell_mm2'] / r['helios_cell_mm2'] - 1)
    return rows, cls, med


def summ(v):
    v = np.asarray([x for x in v if x == x], float)
    return (len(v), float(np.median(v)), float(v.min()), float(v.max())) if len(v) else (0, np.nan, np.nan, np.nan)


QUANT = ([f'{p}_over_helios_{r}_pct' for r in '12' for p in ('rig_before', 'rig_after')] +
         [f'{p}_share_over_helios_{r}_pct' for r in '12' for p in ('rig_before', 'rig_after')] +
         [f'{p}_vs_known_{r}_pct' for r in '12' for p in PICS] +
         ['rig_before_cell_over_helios_pct', 'rig_after_cell_over_helios_pct'])


def stats_main():
    rows, cls, med = derive(load_rows())
    res = []
    for label, sub in (('6 Nov', [r for r in rows if r['date'] == DATES[0]]),
                       ('12 Nov', [r for r in rows if r['date'] == DATES[1]]), ('both dates', rows)):
        for q in QUANT:
            n, m, lo, hi = summ([r[q] for r in sub])
            res.append(dict(subset=label, quantity=q, n=n, median=round(m, 2), low=round(lo, 2), high=round(hi, 2)))
    # a look at the sheets, after the run (35.14 Results, deviation 2): targets that fill the 59.5 mm cell
    # (the two 55 mm squares) and the 6 Nov B5 Helios mask, which holds a flap of non-target pixels
    clean = [r for r in rows if r['cell'] not in ('A3', 'B4') and not (r['cell'] == 'B5' and r['date'] == DATES[0])]
    sets = [('both dates, 19 targets without A3, B4 and 6 Nov B5', clean)]
    for k in (10, 20, 40, 55):
        sets.append((f'size {k} mm, both dates', [r for r in rows if r['size_class_mm'] == k]))
    for c in 'ABCD':
        sets.append((f'column {c}, both dates', [r for r in rows if r['col'] == c]))
    for n in (2, 3, 4, 5):
        sets.append((f'row {n}, both dates', [r for r in rows if r['row'] == n]))
    for label, sub in sets:
        for q in QUANT:
            n, m, lo, hi = summ([r[q] for r in sub])
            res.append(dict(subset=label, quantity=q, n=n, median=round(m, 2), low=round(lo, 2), high=round(hi, 2)))
    for q in ('rig_before_share_over_helios_1_pct', 'rig_before_over_helios_1_pct'):
        for dist in ('helios_dist_from_centre', 'rig_before_dist_from_centre'):
            print('corr', q, dist, round(float(np.corrcoef([r[q] for r in clean], [r[dist] for r in clean])[0, 1]), 2))
    with open(RES, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(res[0]))
        w.writeheader()
        w.writerows(res)
    keys = ['date', 'cell', 'size_class_mm', 'known_mm2'] + [k for k in rows[0] if k not in ('date', 'cell', 'size_class_mm', 'known_mm2', 'col', 'row')]
    with open(CSV, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=keys, extrasaction='ignore')
        w.writeheader()
        for r in rows:
            w.writerow({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()})
    print('class', cls, 'median rig before mm2', {c: round(m, 1) for c, m in med.items()})
    for r in res:
        print(r)


RED = np.array([255, 0, 0], dtype=np.float32)


def panel(g, k, size, rule):
    img = g['rgb'].astype(np.float32).copy()
    cm, m = g['cellmask'], g[f'mask{rule}']
    img[~cm] *= 0.45
    if m is not None:
        img[m] = RED                                  # pure red
    ys, xs = np.nonzero(cm)
    pad = 6
    y0, y1 = max(ys.min() - pad, 0), min(ys.max() + pad + 1, cm.shape[0])
    x0, x1 = max(xs.min() - pad, 0), min(xs.max() + pad + 1, cm.shape[1])
    return A.fit_panel(np.ascontiguousarray(np.rot90(img[y0:y1, x0:x1], k)), size)


def sheet_main(rule='1'):
    crops = pickle.load(open(f'{TMP}/flat_crops.pkl', 'rb'))
    rows, cls, _ = derive(load_rows())
    font = ImageFont.truetype(S.FONT_B, 18)
    small = ImageFont.truetype(S.FONT_R, 15)
    P, GAP = 230, 6
    BW = 3 * P + 2 * GAP
    BH = 24 + P + 22
    ncol = 2
    lines = ['Flat targets in tray 7 (12 cells), each date in its own sheet half; red = mask (plant rule of 35.10, holes filled, largest blob),',
             'outside the cell opening darkened. Each row: rig before, Helios, rig after, turned to face alike. Area in mm2.']
    for date in DATES:
        sub = [r for r in rows if r['date'] == date]
        nrow = (len(sub) + ncol - 1) // ncol
        im = Image.new('RGB', (ncol * (BW + 30) + 20, 70 + nrow * (BH + 8)), 'white')
        d = ImageDraw.Draw(im)
        d.text((10, 6), f'Flat targets in tray 7, {date}: rig before, Helios and rig after', fill='black', font=font)
        d.text((10, 34), lines[0][lines[0].index('red'):] + ' ' + lines[1], fill='black', font=small)
        for i, r in enumerate(sub):
            cell = r['cell']
            ref = S.axes_of(crops[(date, TRAY, 'rig_before', 'all')])
            x = 10 + (i % ncol) * (BW + 30)
            y = 70 + (i // ncol) * (BH + 8)
            d.text((x, y), f"cell {cell}, {r['size_class_mm']} mm square, {date}: known {r['known_mm2']:.0f} mm2", fill='black', font=small)
            for j, (pic, nm) in enumerate((('rig_before', 'rig before'), ('helios', 'Helios'), ('rig_after', 'rig after'))):
                g = crops[(date, TRAY, pic, cell)]
                rr, cc = S.axes_of(crops[(date, TRAY, pic, 'all')])
                k, mirrored = S.turns_to_match(rr, cc, *ref)
                px = x + j * (P + GAP)
                im.paste(Image.fromarray(panel(g, k, P, rule)), (px, y + 22))
                d.text((px, y + 22 + P + 2), f"{nm}: {r[f'{pic}_mm2_{rule}']:.0f} mm2" + ('  MIRRORED' if mirrored else ''), fill='black', font=small)
        path = f'{OUTDIR}/mask_sheet_{date}.jpg'
        os.makedirs(OUTDIR, exist_ok=True)
        im.save(path, quality=90)
        print('wrote', path, im.size)


if __name__ == '__main__':
    {'run': run_main, 'stats': stats_main, 'sheet': sheet_main}[sys.argv[1]]()
