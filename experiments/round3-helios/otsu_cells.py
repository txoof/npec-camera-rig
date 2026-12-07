"""Otsu's cutoff per cell, rig against Helios (issue 589, metrology log 35.16).

Carries out the method of 35.16, written before the run. Modes:

  check   numpy Otsu against cv2.threshold(THRESH_OTSU) on 8-bit data (before the run).
  nine    Step 3. The 9 outlined plants (+ the 20 mm square), rig before and Helios, both numbers.
          Writes otsu_cells_nine.csv, otsu_cells_nine_summary.csv; masks to TMP for the small sheet.
  run     Steps 2, 4, 5. All 240 plants. Writes otsu_cells.csv; crops to TMP for the mask sheet.
  stats   Steps 4, 5. otsu_cells_results.csv (every median and range) and otsu_cells_cutoffs.csv.
  sheet   Mask sheet of the 12 largest |rig before / Helios - 1| for the better number.
  sheet9  Mask sheet of the 9 outlined plants with the hand outline.

    PYTHONPATH=<worktree>/src .venv/bin/python experiments/round3-helios/otsu_cells.py <mode>
Numbers: 'a' = (4G - 3B - R) / (R + G + B), plant above the cutoff; 'h' = HSV hue (degrees), plant at or below it.
"""
import csv
import os
import pickle
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
HOME = os.path.expanduser('~')
OUTDIR = f'{HOME}/temp.nobackup/scratch/589-camera-comparison/otsu'
TMP = f'{HOME}/temp.nobackup/tmp-589'
NINE_CSV = os.path.join(HERE, 'otsu_cells_nine.csv')
NINE_SUM = os.path.join(HERE, 'otsu_cells_nine_summary.csv')
PLANT_CSV = os.path.join(HERE, 'otsu_cells.csv')
RESULT_CSV = os.path.join(HERE, 'otsu_cells_results.csv')
CUT_CSV = os.path.join(HERE, 'otsu_cells_cutoffs.csv')
HUE_CSV = os.path.join(HERE, 'hue_all_plants.csv')
NUMS = ('a', 'h')
NAME = {'a': '(4G - 3B - R) / (R + G + B)', 'h': 'HSV hue'}
NBINS = 256


def otsu(values, nbins=NBINS):
    """numpy copy of skimage.filters.threshold_otsu(values, nbins=256): bins equal in width between the lowest
    and highest value, cutoff = the centre of the bin after which the between-group variance is largest."""
    v = np.asarray(values, dtype=np.float64).ravel()
    lo, hi = float(v.min()), float(v.max())
    if lo == hi:
        return None
    counts, edges = np.histogram(v, bins=nbins, range=(lo, hi))
    centres = (edges[:-1] + edges[1:]) / 2
    counts = counts.astype(np.float64)
    w1 = np.cumsum(counts)
    w2 = np.cumsum(counts[::-1])[::-1]
    m1 = np.cumsum(counts * centres) / w1
    m2 = (np.cumsum((counts * centres)[::-1]) / w2[::-1])[::-1]
    var = w1[:-1] * w2[1:] * (m1[:-1] - m2[1:]) ** 2
    return float(centres[:-1][np.argmax(var)])


def numbers(rgb_u8):
    s = rgb_u8.astype(np.float32) / 255.0
    d = s.astype(np.float64)
    a = (4 * d[..., 1] - 3 * d[..., 2] - d[..., 0]) / (d.sum(axis=2) + 1e-6)
    h = cv2.cvtColor(s, cv2.COLOR_RGB2HSV)[..., 0]
    return {'a': a, 'h': h}


def split(vals, cm, num):
    """Otsu on the pixels inside the cell opening only. Returns (raw mask inside the opening, cutoff or None)."""
    t = otsu(vals[cm])
    if t is None:
        return np.zeros_like(cm), None
    raw = vals > t if num == 'a' else vals <= t
    return raw & cm, t


# ---------------------------------------------------------------- check

def check_main():
    rng = np.random.default_rng(0)
    n_ok = 0
    for i in range(20):
        mix = rng.random(2000)
        x = np.where(mix < rng.uniform(.1, .9), rng.normal(70, 18, 2000), rng.normal(170, 25, 2000))
        x = np.clip(np.round(x), 0, 255).astype(np.uint8)
        x[0], x[1] = 0, 255
        t = otsu(x)
        c, _ = cv2.threshold(x.reshape(1, -1), 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        same = int(((x > t) == (x > c)).sum())
        print(f'set {i}: mine {t:.2f}, cv2 {c:.0f}, pixels on the same side {same} of {x.size}')
        n_ok += same == x.size
    print(f'masks identical on {n_ok} of 20 sets')


# ---------------------------------------------------------------- nine

def nine_main():
    import fitted_function as F
    import score_own_outlines as S
    items = F.load_items()
    rows, keep = [], {}
    for cam, pic in F.PIC.items():
        for c in F.PLANTS + [S.SQUARE]:
            it = items[(c[0], c[1], pic)]
            vals = numbers(it['rgb'])
            for num in NUMS:
                raw, t = split(vals[num], it['cellmask'], num)
                m = S.discard_small(raw, S.MIN_BLOB_MM2 * it['ppm'] ** 2) & it['cellmask']
                me = F.measures(m, it)
                keep[(cam, num, c)] = m
                rows.append(dict(camera=cam, number=num, tray=c[0], cell=c[1], square=int(c == S.SQUARE),
                                 cutoff=round(t, 4), mask_px=me['mask_px'], outline_px=me['outline_px'],
                                 ratio=round(me['ratio'], 4), iou=round(me['iou'], 4),
                                 cover_of_cell=round(me['mask_px'] / int(it['cellmask'].sum()), 4)))
    with open(NINE_CSV, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    summ = []
    for cam in F.PIC:
        for num in NUMS:
            r9 = [r for r in rows if r['camera'] == cam and r['number'] == num and not r['square']]
            sq = next(r for r in rows if r['camera'] == cam and r['number'] == num and r['square'])
            iou, rat = [r['iou'] for r in r9], [r['ratio'] for r in r9]
            cu = [r['cutoff'] for r in r9]
            s = dict(camera=cam, number=num, median_iou=round(float(np.median(iou)), 3), iou_low=min(iou), iou_high=max(iou),
                     median_ratio=round(float(np.median(rat)), 3), ratio_low=min(rat), ratio_high=max(rat),
                     square_ratio=sq['ratio'], square_iou=sq['iou'], cutoff_median=round(float(np.median(cu)), 3),
                     cutoff_low=min(cu), cutoff_high=max(cu),
                     max_cover=max(r['cover_of_cell'] for r in r9))
            summ.append(s)
            print(s)
    with open(NINE_SUM, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(summ[0]))
        w.writeheader()
        w.writerows(summ)
    for r in rows:
        print(r)
    with open(f'{TMP}/nine_masks.pkl', 'wb') as f:
        pickle.dump(keep, f, protocol=4)


# ---------------------------------------------------------------- run

def run_main():
    import all_plants as A
    S = A.S
    excl = A.read_exclusions()
    rows, crops = {}, {}
    for kind, stem, jobs in A.pictures():
        print('run', kind, stem, flush=True)
        rgb, ppm, res = A.load(kind, stem, jobs)
        min_px = S.MIN_BLOB_MM2 * ppm ** 2
        for key, cells in res.items():
            if len(key) == 4:
                crops[key] = cells
                continue
            date, tray, pic = key
            cells = {k: v for k, v in cells.items() if (date, tray, k) not in excl}
            full = {n: np.zeros(rgb.shape[:2], bool) for n in NUMS}
            cut = {}
            for name, (corners, _c) in cells.items():
                x0, y0, w, h = A.window_of(corners, rgb.shape)
                cm = S.poly_mask((h, w), [(x - x0, y - y0) for x, y in corners])
                vals = numbers(rgb[y0:y0 + h, x0:x0 + w])
                for n in NUMS:
                    raw, t = split(vals[n], cm, n)
                    full[n][y0:y0 + h, x0:x0 + w] |= raw
                    cut[(name, n)] = t
            g = {n: A.grab(rgb, cells, S.discard_small(full[n], min_px)) for n in NUMS}
            for name in cells:
                d = dict(ppm=ppm, source=os.path.basename(stem), cm_px=int(g['a'][name]['cellmask'].sum()))
                for n in NUMS:
                    px = int(g[n][name]['mask'].sum())
                    d[n] = dict(px=px, mm2=px / ppm ** 2, cut=cut[(name, n)], cover=px / d['cm_px'])
                rows.setdefault((date, tray, name), {})[pic] = d
                crops[key + (name,)] = dict(rgb=g['a'][name]['rgb'], cellmask=g['a'][name]['cellmask'],
                                            mask_a=g['a'][name]['mask'], mask_h=g['h'][name]['mask'])
            del full, g
        del rgb
        S._rig.clear()
    old = {(r['date'], int(r['tray']), r['cell']): r for r in csv.DictReader(open(HUE_CSV))}
    assert set(old) == set(rows), 'plant list differs from 35.12'
    out = []
    for k in sorted(rows):
        o, p = old[k], rows[k]
        r = dict(date=k[0], tray=k[1], cell=k[2], tuning_plant=o['tuning_plant'], size_group_3512=o['size_group_3512'],
                 cell_px_rig_before=p['rig_before']['cm_px'], cell_px_helios=p['helios']['cm_px'])
        for n in NUMS:
            for pic in ('rig_before', 'helios', 'rig_after'):
                r[f'{pic}_px_{n}'] = p[pic][n]['px']
                r[f'{pic}_mm2_{n}'] = round(p[pic][n]['mm2'], 2)
                r[f'{pic}_cutoff_{n}'] = round(p[pic][n]['cut'], 4) if p[pic][n]['cut'] is not None else ''
                r[f'{pic}_cover_{n}'] = round(p[pic][n]['cover'], 4)
        for pic in ('rig_before', 'helios', 'rig_after'):
            r[f'{pic}_px_per_mm'] = round(p[pic]['ppm'], 4)
        r.update(rule3512_rig_before_mm2=o['old_rig_before_mm2'], rule3512_helios_mm2=o['old_helios_mm2'],
                 rule3512_rig_after_mm2=o['old_rig_after_mm2'], rule3512_diff_before_pct=o['old_diff_before_pct'],
                 rule3512_diff_after_pct=o['old_diff_after_pct'], hue3515_rig_before_mm2=o['rig_before_mm2'],
                 hue3515_helios_mm2=o['helios_mm2'], hue3515_rig_after_mm2=o['rig_after_mm2'],
                 hue3515_diff_before_pct=o['diff_before_pct'], hue3515_diff_after_pct=o['diff_after_pct'])
        out.append(r)
    with open(PLANT_CSV, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print('wrote', len(out), 'rows')
    with open(f'{TMP}/crops_otsu.pkl', 'wb') as f:
        pickle.dump(crops, f, protocol=4)


# ---------------------------------------------------------------- stats

def loadrows():
    rows = []
    for r in csv.DictReader(open(PLANT_CSV)):
        d = {}
        for k, v in r.items():
            if k in ('date', 'cell'):
                d[k] = v
            else:
                try:
                    d[k] = float(v)
                except ValueError:
                    d[k] = float('nan')
        for n in NUMS:
            h = d[f'helios_mm2_{n}']
            for p in ('before', 'after'):
                rig = d[f'rig_{p}_mm2_{n}']
                d[f'diff_{p}_pct_{n}'] = 100 * (rig / h - 1) if h > 0 else float('nan')
                d[f'diff_{p}_mm2_{n}'] = rig - h
            d[f'mean_before_mm2_{n}'] = (d[f'rig_before_mm2_{n}'] + h) / 2
        rows.append(d)
    return rows


def summ(vals):
    v = np.asarray([x for x in vals if x == x], float)
    return dict(n=len(v), median=round(float(np.median(v)), 2), low=round(float(v.min()), 2),
                high=round(float(v.max()), 2))


SRC = {'rule3512': ('35.12 rule', lambda p: f'rule3512_diff_{p}_pct'),
       'hue3515': ('35.15 hue band', lambda p: f'hue3515_diff_{p}_pct'),
       'a': ('Otsu (4G-3B-R)/(R+G+B)', lambda p: f'diff_{p}_pct_a'),
       'h': ('Otsu hue', lambda p: f'diff_{p}_pct_h')}


def stats_main():
    rows = loadrows()
    res = []
    subsets = [('6 Nov', [r for r in rows if r['date'] == '2026-11-06']),
               ('12 Nov', [r for r in rows if r['date'] == '2026-11-12']), ('both dates', rows)]
    for gi in range(1, 5):
        subsets.append((f'size group {gi}', [r for r in rows if int(r['size_group_3512']) == gi]))
    for src, (lab, key) in SRC.items():
        for label, sub in subsets:
            for p in ('before', 'after'):
                res.append(dict(source=src, subset=label, rig_photo=p, unit='pct', **summ([r[key(p)] for r in sub])))
                if src in NUMS:
                    res.append(dict(source=src, subset=label, rig_photo=p, unit='mm2',
                                    **summ([r[f'diff_{p}_mm2_{src}'] for r in sub])))
        for p in ('before', 'after'):
            res.append(dict(source=src, subset='plants where the rig reads lower', rig_photo=p, unit='plants', n=len(rows),
                            median=sum(1 for r in rows if r[key(p)] < 0), low='', high=''))
            res.append(dict(source=src, subset='median of |difference|', rig_photo=p, unit='pct', n=len(rows),
                            median=round(float(np.median([abs(r[key(p)]) for r in rows])), 2), low='', high=''))
            above = sum(1 for r in rows if r[key(p)] > 25)
            res.append(dict(source=src, subset='plants above +25%', rig_photo=p, unit='plants', n=len(rows),
                            median=above, low='', high=''))
    with open(RESULT_CSV, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(res[0]))
        w.writeheader()
        w.writerows(res)
    # cutoffs and cells where the mask covers more than half of the opening
    cut = []
    over = []
    for n in NUMS:
        for pic, cam in (('rig_before', 'rig'), ('rig_after', 'rig'), ('helios', 'helios')):
            for label, sub in subsets[:3]:
                v = [r[f'{pic}_cutoff_{n}'] for r in sub if r[f'{pic}_cutoff_{n}'] == r[f'{pic}_cutoff_{n}']]
                cv = [r[f'{pic}_cover_{n}'] for r in sub]
                nb = sum(1 for c in cv if c > .5)
                cut.append(dict(number=n, picture=pic, subset=label, n=len(v), cutoff_median=round(float(np.median(v)), 4),
                                cutoff_low=round(min(v), 4), cutoff_high=round(max(v), 4),
                                cover_median=round(float(np.median(cv)), 3), cells_cover_over_half=nb))
            for r in rows:
                if r[f'{pic}_cover_{n}'] > .5:
                    over.append((n, pic, r['date'], int(r['tray']), r['cell'], round(r[f'{pic}_cover_{n}'], 2),
                                 round(r[f'{pic}_cutoff_{n}'], 3)))
        # cutoff against plant size (spearman by hand)
    with open(CUT_CSV, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(cut[0]))
        w.writeheader()
        w.writerows(cut)
    for r in res:
        print(r)
    for r in cut:
        print(r)
    print('cells covering more than half the opening:', len(over))
    for o in over:
        print(o)
    # better number
    m = {n: float(np.median([abs(r[f'diff_before_pct_{n}']) for r in rows])) for n in NUMS}
    print('median |rig before / Helios - 1| per number', m, '-> better:', min(m, key=m.get))
    for n in NUMS:
        print('zero Helios area', n, [(r['date'], r['tray'], r['cell']) for r in rows if r[f'helios_mm2_{n}'] == 0])
        print('zero rig before area', n, [(r['date'], r['tray'], r['cell']) for r in rows if r[f'rig_before_mm2_{n}'] == 0])
    # cutoff against Helios plant size
    for n in NUMS:
        for pic in ('rig_before', 'helios'):
            x = np.array([r[f'{pic}_mm2_{n}'] for r in rows])
            y = np.array([r[f'{pic}_cutoff_{n}'] for r in rows])
            rx, ry = np.argsort(np.argsort(x)), np.argsort(np.argsort(y))
            print('rank correlation cutoff vs area', n, pic, round(float(np.corrcoef(rx, ry)[0, 1]), 2))


# ---------------------------------------------------------------- sheets

SPAN = {'2026-11-06': '6 Nov', '2026-11-12': '12 Nov'}


def mask_panel(g, key, k, size, A):
    img = g['rgb'].astype(np.float32).copy()
    cm, m = g['cellmask'], g[key]
    img[~cm] *= 0.45
    img[m] = (255, 0, 0)
    ys, xs = np.nonzero(cm)
    pad = 6
    y0, y1 = max(ys.min() - pad, 0), min(ys.max() + pad + 1, cm.shape[0])
    x0, x1 = max(xs.min() - pad, 0), min(xs.max() + pad + 1, cm.shape[1])
    return A.fit_panel(np.ascontiguousarray(np.rot90(img[y0:y1, x0:x1], k)), size)


def sheet_main(num=None, n_plants=12):
    import all_plants as A
    S = A.S
    os.makedirs(OUTDIR, exist_ok=True)
    rows = loadrows()
    if num is None:
        m = {n: float(np.median([abs(r[f'diff_before_pct_{n}']) for r in rows])) for n in NUMS}
        num = min(m, key=m.get)
    crops = pickle.load(open(f'{TMP}/crops_otsu.pkl', 'rb'))
    rows.sort(key=lambda r: -abs(r[f'diff_before_pct_{num}']))
    top = rows[:n_plants]
    font, small = ImageFont.truetype(A.FONT_B, 19), ImageFont.truetype(A.FONT_R, 16)
    P, GAP, TXT = 270, 8, 50
    BW = 3 * P + 2 * GAP
    ncol, nrow = 2, (n_plants + 1) // 2
    BH = 30 + P + TXT
    im = Image.new('RGB', (ncol * (BW + 40) + 20, 120 + nrow * (BH + 14)), 'white')
    d = ImageDraw.Draw(im)
    d.text((10, 6), f'The 12 plants where the rig before area differs most from the Helios area, Otsu cutoff on {NAME[num]} '
                    '(rig before / Helios - 1), largest first', fill='black', font=font)
    d.text((10, 34), "Red = mask: the cell's own Otsu cutoff, "
                     + ('above it.' if num == 'a' else 'hue at or below it.')
                     + ' Blobs under 1 mm2 removed; outside the cell opening darkened.', fill='black', font=small)
    d.text((10, 58), 'Each row of three: rig before, Helios, rig after, turned to face alike. Area in mm2 from each '
                     "camera's own scale. The cutoff of each picture is in its label.", fill='black', font=small)
    for i, r in enumerate(top):
        date, tray, cell = r['date'], int(r['tray']), r['cell']
        ref = S.axes_of(crops[(date, tray, 'rig_before', 'all')])
        x = 10 + (i % ncol) * (BW + 40)
        y = 120 + (i // ncol) * (BH + 14)
        d.text((x, y), f"{i + 1}. tray {tray}, cell {cell}, {SPAN[date]}: rig before / Helios "
                       f"{r[f'diff_before_pct_{num}']:+.0f}%, rig after / Helios {r[f'diff_after_pct_{num}']:+.0f}%",
               fill='black', font=small)
        for j, (pic, name) in enumerate((('rig_before', 'rig before'), ('helios', 'Helios'), ('rig_after', 'rig after'))):
            g = crops[(date, tray, pic, cell)]
            rr, cc = S.axes_of(crops[(date, tray, pic, 'all')])
            k, mirrored = S.turns_to_match(rr, cc, *ref)
            px = x + j * (P + GAP)
            im.paste(Image.fromarray(mask_panel(g, f'mask_{num}', k, P, A)), (px, y + 24))
            d.text((px, y + 24 + P + 2), f"{name}: {r[f'{pic}_mm2_{num}']:.0f} mm2" + ('  MIRRORED' if mirrored else ''),
                   fill='black', font=small)
            d.text((px, y + 24 + P + 22), f"cutoff {r[f'{pic}_cutoff_{num}']:.2f}, mask {100 * r[f'{pic}_cover_{num}']:.0f}% of cell",
                   fill='black', font=small)
    path = f'{OUTDIR}/mask_sheet_largest_differences_{num}.jpg'
    im.save(path, quality=90)
    print('wrote', path, im.size, 'number', num)
    print([(r['date'], int(r['tray']), r['cell'], round(r[f'diff_before_pct_{num}'], 1)) for r in top])


def sheet9_main():
    import fitted_function as F
    import score_own_outlines as S
    import colour_spaces as C
    items = F.load_items()
    keep = pickle.load(open(f'{TMP}/nine_masks.pkl', 'rb'))
    rows = {(r['camera'], r['number'], int(r['tray']), r['cell']): {k: (float(v) if k in ('iou', 'ratio', 'cutoff') else v) for k, v in r.items()}
            for r in csv.DictReader(open(NINE_CSV))}
    P = S.PANEL
    font, small = ImageFont.truetype(S.FONT_B, 18), ImageFont.truetype(S.FONT_R, 16)
    GAP, TXT = 12, 46
    cells = F.PLANTS + [S.SQUARE]
    nums = [('a', 'a'), ('h', 'h')]
    cols = [('rig', 'rig_before', 'rig', n) for n in NUMS] + [('helios', 'helios', 'Helios', n) for n in NUMS]
    W = GAP + len(cols) * (P + GAP)
    HEAD = 100
    im = Image.new('RGB', (W, HEAD + len(cells) * (P + TXT + GAP)), 'white')
    d = ImageDraw.Draw(im)
    d.text((GAP, 8), '35.16: the 9 outlined plants and the 20 mm square, Otsu cutoff per cell, 12 Nov 2026', fill='black',
           font=ImageFont.truetype(S.FONT_B, 24))
    d.text((GAP, 42), 'Red = mask. Yellow line = hand outline on that picture. Darkened = outside the cell opening. '
                      'Turned to face alike.', fill='black', font=small)
    d.text((GAP, 66), 'Columns: rig with (4G-3B-R)/(R+G+B), rig with hue, Helios with (4G-3B-R)/(R+G+B), Helios with hue.',
           fill='black', font=small)
    for j, c in enumerate(cells):
        y = HEAD + j * (P + TXT + GAP)
        for k, (cam, pic, cname, n) in enumerate(cols):
            it = items[(c[0], c[1], pic)]
            x = GAP + k * (P + GAP)
            im.paste(Image.fromarray(C.panel_red(it, keep[(cam, n, c)])), (x, y))
            r = rows[(cam, n, c[0], c[1])]
            lab = ('20 mm square' if c == S.SQUARE else f'tray {c[0]} {c[1]}') + f', {cname}, {"formula" if n == "a" else "hue"}'
            d.text((x, y + P + 2), lab, fill='black', font=font)
            d.text((x, y + P + 24), f"IoU {r['iou']:.2f}  ratio {r['ratio']:.2f}  cutoff {r['cutoff']:.2f}"
                   + ('  MIRRORED' if it['mirrored'] else ''), fill='black', font=small)
    path = f'{OUTDIR}/mask_sheet_nine_outlined.jpg'
    im.save(path, quality=88)
    print('wrote', path, im.size)


if __name__ == '__main__':
    {'check': check_main, 'nine': nine_main, 'run': run_main, 'stats': stats_main, 'sheet': lambda: sheet_main(sys.argv[2] if len(sys.argv) > 2 else None),
     'sheet9': sheet9_main}[sys.argv[1]]()
