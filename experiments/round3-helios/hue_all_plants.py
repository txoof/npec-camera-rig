"""The hue band on every plant, rig against Helios (issue 589, metrology log 35.15).

Carries out the method of 35.15, written before the run. Modes, in order:

  tune    Steps 1 to 3. The reproduction check on 35.13's grid, then the new grid (low 0 to 120 deg, high 120
          to 300 deg, 2 deg steps, both cameras), all-9 band and leave-one-out. Writes hue_all_plants_tune.csv
          and hue_all_plants_bands.csv (the all-9 band per camera, read by `run`).
  run     Step 4. The all-9 band on every plant of 35.12 (same exclusions, pictures, scales, whole-picture
          speck removal, cell restriction). Writes hue_all_plants.csv; crops go to TMP for the mask sheet.
  stats   Steps 5 to 7. hue_all_plants_results.csv and hue_all_plants.csv with the differences.
  sheet   The mask sheet of the 12 plants with the largest |rig before / Helios - 1| under the hue band.

    PYTHONPATH=<worktree>/src .venv/bin/python experiments/round3-helios/hue_all_plants.py <mode>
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
OUTDIR = f'{HOME}/temp.nobackup/scratch/589-camera-comparison/hue-all-plants'
TMP = f'{HOME}/temp.nobackup/tmp-589'
TUNE_CSV = os.path.join(HERE, 'hue_all_plants_tune.csv')
BANDS_CSV = os.path.join(HERE, 'hue_all_plants_bands.csv')
PLANT_CSV = os.path.join(HERE, 'hue_all_plants.csv')
RESULT_CSV = os.path.join(HERE, 'hue_all_plants_results.csv')
OLD_CSV = os.path.join(HERE, 'all_plants.csv')

NEW_LOW = list(range(0, 121, 2))
NEW_HIGH = list(range(120, 301, 2))
NEW_GRID = [(lo, hi) for lo in NEW_LOW for hi in NEW_HIGH if hi > lo]
OLD_GRID = [(lo, hi) for lo in range(30, 151, 5) for hi in range(60, 211, 5) if hi > lo]


def hue_of(rgb_u8):
    """Hue in degrees (0 to 360), pointwise, so the same on a crop or a whole picture; strips keep memory low."""
    out = np.empty(rgb_u8.shape[:2], dtype=np.float32)
    for top in range(0, rgb_u8.shape[0], 512):
        s = rgb_u8[top:top + 512].astype(np.float32) / 255.0
        out[top:top + 512] = cv2.cvtColor(s, cv2.COLOR_RGB2HSV)[..., 0]
    return out


def band_mask(h, band):
    return (h >= band[0]) & (h <= band[1])


# ---------------------------------------------------------------- tune (steps 1 to 3)

def pick(table, plants, grid):
    meds = [float(np.median([table[p][i]['iou'] for p in plants])) for i in range(len(grid))]
    top = max(meds)
    return meds.index(top), top


def edge_note(band, low_grid, high_grid):
    e = []
    if band[0] in (low_grid[0], low_grid[-1]):
        e.append('low on grid edge')
    if band[1] in (high_grid[0], high_grid[-1]):
        e.append('high on grid edge')
    return ', '.join(e)


def tune_main():
    import fitted_function as F
    import score_own_outlines as S
    items = F.load_items()
    n_exact, n_chk, worst = F.check(items)
    rows, bands = [], []

    def add(step, camera, grid, what, value, note=''):
        rows.append(dict(step=step, camera=camera, grid=grid, what=what, value=value, note=note))
        print(f'{step:>6} {camera:7s} {grid:5s} {what:42s} {value}  {note}', flush=True)

    add('check', 'both', '-', 'crop-window masks vs heldout_cutoff_sweep.csv', f'{n_exact} of {n_chk} exact',
        f'largest IoU difference {worst:.5f}')
    plants = F.PLANTS
    cells = plants + [S.SQUARE]
    res = {}
    for gname, grid, lowg, highg in (('35.13', OLD_GRID, [c[0] for c in OLD_GRID], [c[1] for c in OLD_GRID]),
                                     ('new', NEW_GRID, NEW_LOW, NEW_HIGH)):
        lowg, highg = sorted(set(lowg)), sorted(set(highg))
        for camera, picture in F.PIC.items():
            table, hues = {}, {}
            for c in cells:
                it = items[(c[0], c[1], picture)]
                h = hue_of(it['rgb'])
                hues[c] = h
                min_px = S.MIN_BLOB_MM2 * it['ppm'] ** 2
                table[c] = [F.measures(S.discard_small(band_mask(h, b), min_px) & it['cellmask'], it) for b in grid]
            print('  tabled', gname, camera, flush=True)
            i9, top9 = pick(table, plants, grid)
            b9 = grid[i9]
            sc9 = {p: table[p][i9] for p in cells}
            a_iou = float(np.median([sc9[p]['iou'] for p in plants]))
            a_rat = float(np.median([sc9[p]['ratio'] for p in plants]))
            add('1', camera, gname, 'all-9 band [low, high] deg', f'[{b9[0]}, {b9[1]}]',
                edge_note(b9, lowg, highg))
            add('1', camera, gname, 'median IoU, all 9', f'{a_iou:.3f}',
                f"range {min(sc9[p]['iou'] for p in plants):.3f} to {max(sc9[p]['iou'] for p in plants):.3f}")
            add('1', camera, gname, 'median ratio, all 9', f'{a_rat:.3f}',
                f"range {min(sc9[p]['ratio'] for p in plants):.3f} to {max(sc9[p]['ratio'] for p in plants):.3f}")
            add('1', camera, gname, '20 mm square: ratio / IoU',
                f"{sc9[S.SQUARE]['ratio']:.3f} / {sc9[S.SQUARE]['iou']:.3f}")
            lo, folds = {}, []
            for p in plants:
                i8, _ = pick(table, [q for q in plants if q != p], grid)
                lo[p] = table[p][i8]
                folds.append(grid[i8])
            l_iou = float(np.median([lo[p]['iou'] for p in plants]))
            l_rat = float(np.median([lo[p]['ratio'] for p in plants]))
            edges = [edge_note(f, lowg, highg) for f in folds]
            add('2', camera, gname, 'left-out bands: low range / high range',
                f"{min(f[0] for f in folds)} to {max(f[0] for f in folds)} / "
                f"{min(f[1] for f in folds)} to {max(f[1] for f in folds)}",
                f"{sum(1 for e in edges if e)} of 9 folds on a grid edge")
            add('2', camera, gname, 'left-out median IoU', f'{l_iou:.3f}',
                f"range {min(lo[p]['iou'] for p in plants):.3f} to {max(lo[p]['iou'] for p in plants):.3f}; "
                f'change from all 9 {l_iou - a_iou:+.4f}')
            add('2', camera, gname, 'left-out median ratio', f'{l_rat:.3f}',
                f"range {min(lo[p]['ratio'] for p in plants):.3f} to {max(lo[p]['ratio'] for p in plants):.3f}; "
                f'change from all 9 {100 * (l_rat / a_rat - 1):+.2f}%')
            verdict = 'optimistic' if (a_iou - l_iou > 0.02 or abs(l_rat / a_rat - 1) > 0.03) else 'holds'
            add('rule', camera, gname, 'decision rule (IoU fall > 0.02 or ratio move > 3%)', verdict,
                f'IoU fall {a_iou - l_iou:+.4f}, ratio move {100 * (l_rat / a_rat - 1):+.2f}%')
            for p in plants:
                rows.append(dict(step='per plant', camera=camera, grid=gname, what=f'tray {p[0]} {p[1]}',
                                 value=f"all-9 IoU {sc9[p]['iou']:.4f} ratio {sc9[p]['ratio']:.4f}",
                                 note=f"left-out IoU {lo[p]['iou']:.4f} ratio {lo[p]['ratio']:.4f}"))
            res[(gname, camera)] = dict(band=b9, lo=lo)
            if gname == 'new':
                bands.append(dict(camera=camera, low=b9[0], high=b9[1], edge=edge_note(b9, lowg, highg),
                                  all9_iou=round(a_iou, 4), all9_ratio=round(a_rat, 4),
                                  leftout_iou=round(l_iou, 4), leftout_ratio=round(l_rat, 4)))
    for camera in F.PIC:
        r = res[('new', camera)]['lo']
    # left-out gap per plant, new grid
    g = [res[('new', 'rig')]['lo'][p]['ratio'] / res[('new', 'helios')]['lo'][p]['ratio'] - 1 for p in plants]
    gi = [res[('new', 'rig')]['lo'][p]['iou'] - res[('new', 'helios')]['lo'][p]['iou'] for p in plants]
    add('gap', 'rig vs helios', 'new', 'area rig / Helios - 1, left out, median (range)', f'{100 * np.median(g):+.1f}%',
        f'{100 * min(g):+.1f}% to {100 * max(g):+.1f}%')
    add('gap', 'rig vs helios', 'new', 'IoU rig - Helios, left out, median (range)', f'{np.median(gi):+.3f}',
        f'{min(gi):+.3f} to {max(gi):+.3f}')
    for path, rr in ((TUNE_CSV, rows), (BANDS_CSV, bands)):
        with open(path, 'w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(rr[0]))
            w.writeheader()
            w.writerows(rr)
        print('wrote', path)


# ---------------------------------------------------------------- run (step 4)

def run_main():
    import all_plants as A
    S = A.S
    bands = {r['camera']: (int(r['low']), int(r['high'])) for r in csv.DictReader(open(BANDS_CSV))}
    print('bands', bands)
    excl = A.read_exclusions()
    rows, crops = {}, {}
    for kind, stem, jobs in A.pictures():
        print('run', kind, stem, flush=True)
        rgb, ppm, res = A.load(kind, stem, jobs)
        cam = 'rig' if kind == 'rig' else 'helios'
        mask = S.discard_small(band_mask(hue_of(rgb), bands[cam]), S.MIN_BLOB_MM2 * ppm ** 2)
        for key, cells in res.items():
            if len(key) == 4:
                crops[key] = cells
                continue
            date, tray, pic = key
            cells = {k: v for k, v in cells.items() if (date, tray, k) not in excl}
            g = A.grab(rgb, cells, mask)
            for name, gd in g.items():
                px = int(gd['mask'].sum())
                rows.setdefault((date, tray, name), {})[pic] = dict(px=px, ppm=ppm, mm2=px / ppm ** 2,
                                                                   source=os.path.basename(stem))
                crops[key + (name,)] = gd
        del rgb, mask
        S._rig.clear()
    old = {(r['date'], int(r['tray']), r['cell']): r for r in csv.DictReader(open(OLD_CSV))}
    assert set(old) == set(rows), 'plant list differs from 35.12'
    out = []
    for k in sorted(rows):
        o = old[k]
        pics = rows[k]
        assert pics['helios']['source'] == o['helios_photo'] and pics['rig_before']['source'] == o['rig_before_photo']
        out.append(dict(
            date=k[0], tray=k[1], cell=k[2], tuning_plant=o['tuning_plant'], size_group_3512=o['size_group'],
            rig_before_px=pics['rig_before']['px'], helios_px=pics['helios']['px'], rig_after_px=pics['rig_after']['px'],
            rig_before_px_per_mm=round(pics['rig_before']['ppm'], 4), helios_px_per_mm=round(pics['helios']['ppm'], 4),
            rig_after_px_per_mm=round(pics['rig_after']['ppm'], 4),
            rig_before_mm2=round(pics['rig_before']['mm2'], 2), helios_mm2=round(pics['helios']['mm2'], 2),
            rig_after_mm2=round(pics['rig_after']['mm2'], 2),
            old_rig_before_mm2=o['rig_before_mm2'], old_helios_mm2=o['helios_mm2'], old_rig_after_mm2=o['rig_after_mm2'],
            old_mean_before_mm2=o['mean_before_mm2'], old_diff_before_pct=o['diff_before_pct'],
            old_diff_after_pct=o['diff_after_pct']))
    with open(PLANT_CSV, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print('wrote', len(out), 'rows')
    with open(f'{TMP}/crops_hue.pkl', 'wb') as f:
        pickle.dump(crops, f, protocol=4)


def check_main():
    """Step 4: whole-picture mask pixels of the 9 plants (hue_all_plants.csv) against the crop-window pixels of step 1."""
    import fitted_function as F
    import score_own_outlines as S
    bands = {r['camera']: (int(r['low']), int(r['high'])) for r in csv.DictReader(open(BANDS_CSV))}
    items = F.load_items()
    whole = {(int(r['tray']), r['cell']): r for r in csv.DictReader(open(PLANT_CSV)) if r['date'] == '2026-11-12'}
    n = same = 0
    worst = 0
    for cam, pic, col in (('rig', 'rig_before', 'rig_before_px'), ('helios', 'helios', 'helios_px')):
        for p in F.PLANTS:
            it = items[(p[0], p[1], pic)]
            m = S.discard_small(band_mask(hue_of(it['rgb']), bands[cam]), S.MIN_BLOB_MM2 * it['ppm'] ** 2) & it['cellmask']
            a, b = int(m.sum()), int(whole[p][col])
            n += 1
            same += a == b
            worst = max(worst, abs(a - b))
            print('check', cam, p, 'crop', a, 'whole', b, 'OK' if a == b else 'DIFFERENT', flush=True)
    print(f'whole-picture against crop-window hue masks: {same} of {n} equal, largest difference {worst} px')


# ---------------------------------------------------------------- stats (steps 5 to 7)

def loadrows():
    rows = []
    for r in csv.DictReader(open(PLANT_CSV)):
        d = dict(r)
        for k in list(d):
            if k not in ('date', 'cell'):
                d[k] = float(d[k]) if '.' in d[k] or 'e' in d[k] else int(d[k])
        h = d['helios_mm2']
        d['mean_before_mm2'] = (d['rig_before_mm2'] + h) / 2
        for p in ('before', 'after'):
            d[f'diff_{p}_pct'] = 100 * (d[f'rig_{p}_mm2'] / h - 1) if h > 0 else float('nan')
            d[f'diff_{p}_mm2'] = d[f'rig_{p}_mm2'] - h
        d['old_diff_before_pct'] = float(d['old_diff_before_pct'])
        rows.append(d)
    return rows


def summ(vals):
    v = np.asarray([x for x in vals if x == x], float)
    return dict(n=len(v), median=round(float(np.median(v)), 2), low=round(float(v.min()), 2),
                high=round(float(v.max()), 2))


EDGES = [(0, 134), (134, 191.5), (191.5, 254), (254, 1e9)]   # 35.12 mm2 edges (44-134, 134-191, 192-253, 255-538)


def stats_main():
    rows = loadrows()
    res = []

    def add(group, label, sub, src):
        for p in ('before', 'after'):
            key = f'diff_{p}_pct' if src == 'new' else f'old_diff_{p}_pct'
            for unit in ('pct', 'mm2'):
                if unit == 'mm2' and src == 'old':
                    continue
                k = key if unit == 'pct' else f'diff_{p}_mm2'
                s = summ([r[k] for r in sub])
                res.append(dict(rule=src, group=group, subset=label, rig_photo=p, unit=unit, **s))
    subsets = (('6 Nov', [r for r in rows if r['date'] == '2026-11-06']),
               ('12 Nov', [r for r in rows if r['date'] == '2026-11-12']),
               ('both dates', rows),
               ('both dates without the 9 tuning plants', [r for r in rows if not r['tuning_plant']]),
               ('the 9 tuning plants', [r for r in rows if r['tuning_plant']]))
    for src in ('old', 'new'):
        for label, sub in subsets:
            add('date', label, sub, src)
        for gi in range(1, 5):
            sub = [r for r in rows if r['size_group_3512'] == gi]
            lo = min(r['old_mean_before_mm2'] for r in sub) if False else min(float(r['old_mean_before_mm2']) for r in sub)
            hi = max(float(r['old_mean_before_mm2']) for r in sub)
            add('size (35.12 plants)', f'group {gi} ({len(sub)} plants, 35.12 mean area {lo:.0f} to {hi:.0f} mm2)', sub, src)
    for gi, (lo, hi) in enumerate(EDGES, 1):
        sub = [r for r in rows if lo <= r['mean_before_mm2'] < hi]
        if sub:
            add('size (35.12 mm2 edges on hue areas)', f'group {gi} ({len(sub)} plants)', sub, 'new')
    for src in ('old', 'new'):
        for p in ('before', 'after'):
            k = f'diff_{p}_pct' if src == 'new' else f'old_diff_{p}_pct'
            allm = float(np.median([r[k] for r in rows]))
            for label, sub in (('without the 9 tuning plants', [r for r in rows if not r['tuning_plant']]),
                               ('6 Nov alone', [r for r in rows if r['date'] == '2026-11-06'])):
                m = float(np.median([r[k] for r in sub]))
                res.append(dict(rule=src, group='tuning check', subset=label, rig_photo=p, unit='pct', n=len(sub),
                                median=round(m, 2), low=round(allm, 2), high=round(m - allm, 2)))
            res.append(dict(rule=src, group='rig lower than Helios', subset='both dates', rig_photo=p, unit='plants',
                            n=len(rows), median=sum(1 for r in rows if r[k] < 0), low='', high=''))
    # the 12 largest, and zero-area report
    for p in ('before',):
        pass
    with open(RESULT_CSV, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(res[0]))
        w.writeheader()
        w.writerows(res)
    cols = ['date', 'tray', 'cell', 'tuning_plant', 'size_group_3512', 'rig_before_px', 'helios_px', 'rig_after_px',
            'rig_before_px_per_mm', 'helios_px_per_mm', 'rig_after_px_per_mm', 'rig_before_mm2', 'helios_mm2',
            'rig_after_mm2', 'mean_before_mm2', 'diff_before_pct', 'diff_after_pct', 'diff_before_mm2',
            'diff_after_mm2', 'old_rig_before_mm2', 'old_helios_mm2', 'old_rig_after_mm2', 'old_diff_before_pct',
            'old_diff_after_pct']
    with open(PLANT_CSV, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore')
        w.writeheader()
        for r in rows:
            w.writerow({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()})
    for r in res:
        print(r)
    print('zero Helios area:', [(r['date'], r['tray'], r['cell']) for r in rows if r['helios_mm2'] == 0])
    print('zero rig area:', [(r['date'], r['tray'], r['cell']) for r in rows
                             if r['rig_before_mm2'] == 0 or r['rig_after_mm2'] == 0])


# ---------------------------------------------------------------- mask sheet

SPAN = {'2026-11-06': '6 Nov', '2026-11-12': '12 Nov'}


def mask_panel(g, k, size, A):
    img = g['rgb'].astype(np.float32).copy()
    cm, m = g['cellmask'], g['mask']
    img[~cm] *= 0.45
    img[m] = (255, 0, 0)
    ys, xs = np.nonzero(cm)
    pad = 6
    y0, y1 = max(ys.min() - pad, 0), min(ys.max() + pad + 1, cm.shape[0])
    x0, x1 = max(xs.min() - pad, 0), min(xs.max() + pad + 1, cm.shape[1])
    return A.fit_panel(np.ascontiguousarray(np.rot90(img[y0:y1, x0:x1], k)), size)


def sheet_main(n_plants=12):
    import all_plants as A
    S = A.S
    os.makedirs(OUTDIR, exist_ok=True)
    crops = pickle.load(open(f'{TMP}/crops_hue.pkl', 'rb'))
    rows = loadrows()
    rows.sort(key=lambda r: -abs(r['diff_before_pct']))
    top = rows[:n_plants]
    bands = {r['camera']: (r['low'], r['high']) for r in csv.DictReader(open(BANDS_CSV))}
    font, small = ImageFont.truetype(A.FONT_B, 19), ImageFont.truetype(A.FONT_R, 16)
    P, GAP, TXT = 270, 8, 46
    BW = 3 * P + 2 * GAP
    ncol = 2
    nrow = (n_plants + ncol - 1) // ncol
    BH = 30 + P + TXT
    im = Image.new('RGB', (ncol * (BW + 40) + 20, 120 + nrow * (BH + 14)), 'white')
    d = ImageDraw.Draw(im)
    d.text((10, 6), 'The 12 plants where the rig before area differs most from the Helios area under the hue band '
                    '(rig before / Helios - 1), largest first', fill='black', font=font)
    d.text((10, 34), f"Red = mask: hue from {bands['rig'][0]} to {bands['rig'][1]} degrees on the rig, "
                     f"{bands['helios'][0]} to {bands['helios'][1]} degrees on Helios; blobs under 1 mm2 removed; "
                     'outside the cell opening darkened.', fill='black', font=small)
    d.text((10, 58), "Each row of three: rig before, Helios, rig after, turned to face alike. "
                     "Area in mm2 from each camera's own scale.", fill='black', font=small)
    d.text((10, 82), 'Each label also gives the 35.12 difference (rule (4G - 3B - R) / (R + G + B)) for the same plant.',
           fill='black', font=small)
    for i, r in enumerate(top):
        date, tray, cell = r['date'], r['tray'], r['cell']
        ref = S.axes_of(crops[(date, tray, 'rig_before', 'all')])
        x = 10 + (i % ncol) * (BW + 40)
        y = 120 + (i // ncol) * (BH + 14)
        d.text((x, y), f"{i + 1}. tray {tray}, cell {cell}, {SPAN[date]}: rig before / Helios {r['diff_before_pct']:+.0f}%"
                       f" (35.12: {r['old_diff_before_pct']:+.0f}%), rig after / Helios {r['diff_after_pct']:+.0f}%",
               fill='black', font=small)
        for j, (pic, name, key) in enumerate((('rig_before', 'rig before', 'rig_before_mm2'),
                                              ('helios', 'Helios', 'helios_mm2'),
                                              ('rig_after', 'rig after', 'rig_after_mm2'))):
            g = crops[(date, tray, pic, cell)]
            rr, cc = S.axes_of(crops[(date, tray, pic, 'all')])
            k, mirrored = S.turns_to_match(rr, cc, *ref)
            px = x + j * (P + GAP)
            im.paste(Image.fromarray(mask_panel(g, k, P, A)), (px, y + 24))
            d.text((px, y + 24 + P + 2), f'{name}: {r[key]:.0f} mm2' + ('  MIRRORED' if mirrored else ''),
                   fill='black', font=small)
    path = f'{OUTDIR}/mask_sheet_largest_differences.jpg'
    im.save(path, quality=90)
    print('wrote', path, im.size)
    print([(r['date'], r['tray'], r['cell'], round(r['diff_before_pct'], 1)) for r in top])


if __name__ == '__main__':
    {'tune': tune_main, 'run': run_main, 'stats': stats_main, 'check': check_main, 'sheet': sheet_main}[sys.argv[1]]()
