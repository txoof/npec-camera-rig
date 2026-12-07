"""Every plant, rig against Helios (issue 589, metrology log 35.12). Carries out the method of 35.12,
written before the run.

Modes (run in this order):

  contact   Step 1. A contact sheet per tray and date (rig before and Helios side by side, every
            cell but A1) for the exclusions by eye. No area is computed. Sheets go to OUTDIR/contact.
            Then the exclusions are written by hand to all_plants_exclusions.csv.
  run       Steps 2 and 3. Reads the exclusions, makes the masks of 35.10 (rig 4G-3B-R over R+G+B
            above -0.10, Helios above +0.03, blobs under 1 mm2 removed on the whole picture, mask
            restricted to the cell opening) on rig before, Helios and rig after, checks the 9
            outlined plants against heldout_cutoff_sweep.csv (stops if the mask pixel counts
            differ), then writes all_plants.csv, one row per plant cell.
  stats     Steps 4, 5 and 7: all_plants_results.csv from all_plants.csv.
  sheet     The mask sheet of the 12 plants with the largest |rig before / Helios - 1|.

    PYTHONPATH=<worktree>/src .venv/bin/python experiments/round3-helios/all_plants.py <mode>
"""
import csv
import json
import os
import pickle
import sys
from datetime import datetime, timedelta, timezone

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import score_own_outlines as S  # noqa: E402
import default_formula as D  # noqa: E402
from helios_grid import grid  # noqa: E402

S.run_masks = lambda rgb, camera, ppm: {}      # the four fixed pairings are not needed here

HOME = os.path.expanduser('~')
OUTDIR = f'{HOME}/temp.nobackup/scratch/589-camera-comparison/all-plants'
TMP = f'{HOME}/temp.nobackup/tmp-589'
EXCL_CSV = os.path.join(HERE, 'all_plants_exclusions.csv')
PLANT_CSV = os.path.join(HERE, 'all_plants.csv')
RESULT_CSV = os.path.join(HERE, 'all_plants_results.csv')
SWEEP_CSV = os.path.join(HERE, 'heldout_cutoff_sweep.csv')
CUT = {'rig': -0.10, 'helios': 0.03}
DATES = ('2026-11-06', '2026-11-12')
TRAYS = range(1, 8)
CELLS = [c + r for c in 'ABCD' for r in '12345' if c + r != 'A1']
NINE = set(S.PLANTS)
bracket = json.load(open(os.path.join(HERE, 'bracket.json')))
pairs = json.load(open(os.path.join(HERE, 'pairs.json')))
BR = {(b['tray_tag'], b['date']): b for b in bracket}


def stem_of(path):
    return path.split('stills/')[1].replace('/', '_')


def rig_stem(tray, date, role):
    return stem_of(BR[(tray, date)][f'{role}_path'])


def window_of(corners, shape, pad_frac=0.08):
    c = np.asarray(corners, float)
    side = np.linalg.norm(c[0] - c[1])
    pad = int(side * pad_frac) + 2
    x0, y0 = max(int(c[:, 0].min()) - pad, 0), max(int(c[:, 1].min()) - pad, 0)
    x1, y1 = min(int(c[:, 0].max()) + pad + 1, shape[1]), min(int(c[:, 1].max()) + pad + 1, shape[0])
    return x0, y0, x1 - x0, y1 - y0


def grab(rgb, cells, mask=None):
    """cells: {name: (corners, centre)}. Per cell: rgb crop, cell mask, mask crop (or None)."""
    out = {}
    for name, (corners, _centre) in cells.items():
        x0, y0, w, h = window_of(corners, rgb.shape)
        cm = S.poly_mask((h, w), [(x - x0, y - y0) for x, y in corners])
        out[name] = dict(rgb=rgb[y0:y0 + h, x0:x0 + w].copy(), cellmask=cm,
                         mask=None if mask is None else (mask[y0:y0 + h, x0:x0 + w] & cm))
    return out


def pictures():
    """Yield (picture, date, [trays], loader) one photo at a time."""
    rig = {}
    for role in ('before', 'after'):
        for tray in TRAYS:
            for date in DATES:
                rig.setdefault(rig_stem(tray, date, role), []).append((date, tray, 'rig_' + role))
    for stem, jobs in sorted(rig.items()):
        yield 'rig', stem, jobs
    for (tray, date), name in sorted(D.HELIOS_FILE.items(), key=lambda kv: (kv[0][1], kv[0][0])):
        yield 'helios', name, [(date, tray, 'helios')]


def load(kind, stem, jobs):
    """rgb, ppm and {(date, tray, picture): {cell: (corners, centre)}} for one photo."""
    if kind == 'rig':
        p = S.rig_photo(stem[:-4] if stem.endswith('.jpg') else stem)
        res = {}
        for date, tray, pic in jobs:
            cells = S.rig_cells(stem, tray)
            res[(date, tray, pic)] = {k: (c.corners, c.centre) for k, c in cells.items() if k != 'A1'}
            res[(date, tray, pic, 'all')] = {k: c.centre for k, c in cells.items()}
        return p['rgb'], p['ppm'], res
    date, tray, pic = jobs[0]
    bgr, htag, hc, side, a, b = grid(f'{S.HELDIR}/{stem}_RGB2_FishEyeCorrected.png')
    assert htag == tray, (htag, tray)
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    cells, _outline, ppm = D.helios_cells(hc, side, a, b)
    res = {(date, tray, pic): {c.name: (c.corners, c.centre) for c in cells if c.name != 'A1'},
           (date, tray, pic, 'all'): {c.name: c.centre for c in cells}}
    return rgb, ppm, res


# ---------------------------------------------------------------- contact sheets (step 1)

PANEL = 190
FONT_B = S.FONT_B
FONT_R = S.FONT_R


def face(crop, cellmask, k):
    img = crop.astype(np.float32).copy()
    img[~cellmask] *= 0.45
    ys, xs = np.nonzero(cellmask)
    pad = 6
    y0, y1 = max(ys.min() - pad, 0), min(ys.max() + pad + 1, cellmask.shape[0])
    x0, x1 = max(xs.min() - pad, 0), min(xs.max() + pad + 1, cellmask.shape[1])
    return np.ascontiguousarray(np.rot90(img[y0:y1, x0:x1], k)), (y0, y1, x0, x1)


def fit_panel(img, size):
    s = size / max(img.shape[:2])
    small = cv2.resize(img.clip(0, 255).astype(np.uint8), (round(img.shape[1] * s), round(img.shape[0] * s)),
                       interpolation=cv2.INTER_AREA)
    canvas = np.full((size, size, 3), 255, np.uint8)
    canvas[:small.shape[0], :small.shape[1]] = small
    return canvas


def contact_main():
    os.makedirs(f'{OUTDIR}/contact', exist_ok=True)
    got = {}
    for kind, stem, jobs in pictures():
        if kind == 'rig' and all(j[2] == 'rig_after' for j in jobs):
            continue
        jobs_used = [j for j in jobs if j[2] != 'rig_after']
        print('contact', kind, stem, flush=True)
        rgb, ppm, res = load(kind, stem, jobs_used)
        for key, cells in res.items():
            if len(key) == 3:
                got[key] = dict(crops=grab(rgb, cells), centres=res[key + ('all',)])
        del rgb
        S._rig.clear()
    font = ImageFont.truetype(FONT_B, 17)
    small = ImageFont.truetype(FONT_R, 15)
    for date in DATES:
        for tray in TRAYS:
            rb, he = got[(date, tray, 'rig_before')], got[(date, tray, 'helios')]
            rr, rc = S.axes_of(rb['centres'])
            hr, hcol = S.axes_of(he['centres'])
            k, mirrored = S.turns_to_match(hr, hcol, rr, rc)
            cw, ch = 2 * PANEL + 14, PANEL + 26
            im = Image.new('RGB', (4 * cw + 20, 54 + 5 * ch), 'white')
            d = ImageDraw.Draw(im)
            d.text((10, 6), f'tray {tray}, {date}: rig before (left) and Helios (right) of each cell; '
                            'outside the cell darkened', fill='black', font=font)
            d.text((10, 30), f'Helios turned {k} quarter turns to face like the rig' +
                   ('  MIRRORED' if mirrored else ''), fill='black', font=small)
            for ci, col in enumerate('ABCD'):
                for ri, row in enumerate('12345'):
                    name = col + row
                    x, y = 10 + ci * cw, 54 + ri * ch
                    d.text((x, y), name, fill='black', font=font)
                    if name == 'A1':
                        d.text((x + 40, y + 60), 'tag cell', fill='black', font=small)
                        continue
                    a, _ = face(rb['crops'][name]['rgb'], rb['crops'][name]['cellmask'], 0)
                    b, _ = face(he['crops'][name]['rgb'], he['crops'][name]['cellmask'], k)
                    im.paste(Image.fromarray(fit_panel(a, PANEL)), (x, y + 22))
                    im.paste(Image.fromarray(fit_panel(b, PANEL)), (x + PANEL + 6, y + 22))
            im.save(f'{OUTDIR}/contact/contact_{date}_tray{tray}.jpg', quality=90)
            print('sheet', date, tray, k, mirrored, flush=True)


# ---------------------------------------------------------------- run (steps 2, 3)

def read_exclusions():
    return {(r['date'], int(r['tray']), r['cell']): r for r in csv.DictReader(open(EXCL_CSV))
            if r['decision'] in ('excluded',)}


def run_main():
    excl = read_exclusions()
    rows = {}
    crops = {}
    ppms = {}
    for kind, stem, jobs in pictures():
        print('run', kind, stem, flush=True)
        rgb, ppm, res = load(kind, stem, jobs)
        cam = 'rig' if kind == 'rig' else 'helios'
        idx = S.index_map(rgb)
        mask = S.discard_small(idx > CUT[cam], S.MIN_BLOB_MM2 * ppm ** 2)
        del idx
        for key, cells in res.items():
            if len(key) == 4:
                crops[key] = cells
                continue
            date, tray, pic = key
            cells = {k: v for k, v in cells.items() if (date, tray, k) not in excl}
            g = grab(rgb, cells, mask)
            ppms[key] = ppm
            for name, gd in g.items():
                px = int(gd['mask'].sum())
                rows.setdefault((date, tray, name), {})[pic] = dict(
                    px=px, ppm=ppm, mm2=px / ppm ** 2, source=os.path.basename(stem))
                crops[key + (name,)] = gd
        del rgb, mask
        S._rig.clear()
    # ---- reproduction check against heldout_cutoff_sweep.csv, before anything is reported
    sweep = {(r['picture'], int(r['tray']), r['cell'], float(r['cutoff'])): r
             for r in csv.DictReader(open(SWEEP_CSV))}
    n = 0
    for (tray, cell) in sorted(NINE):
        for pic in ('rig_before', 'helios', 'rig_after'):
            cam = 'helios' if pic == 'helios' else 'rig'
            q = sweep[(pic, tray, cell, CUT[cam])]
            mine = rows[('2026-11-12', tray, cell)][pic]
            ok = int(q['mask_px']) == mine['px'] and abs(float(q['ppm']) - mine['ppm']) < 1e-3
            print('check', pic, tray, cell, 'sweep', q['mask_px'], 'mine', mine['px'], 'OK' if ok else 'DIFFERENT')
            n += 1
            if not ok:
                sys.exit('reproduction check failed; stopping')
    print(f'reproduction check passed on {n} pictures (9 plants x 3)')
    # ---- time from each photo to the scan
    out = []
    for (date, tray, cell), pics in sorted(rows.items()):
        pr = next(p for p in pairs if p['tag'] == tray and p['scan_local'].startswith(date))
        scan = (datetime.fromisoformat(pr['scan_local']) - timedelta(hours=1)).replace(tzinfo=timezone.utc)
        b = BR[(tray, date)]
        before_min = (scan - datetime.fromisoformat(b['before_at'])).total_seconds() / 60
        after_min = (datetime.fromisoformat(b['after_at']) - scan).total_seconds() / 60
        rb, he, ra = pics['rig_before'], pics['helios'], pics['rig_after']
        out.append(dict(
            date=date, tray=tray, cell=cell, tuning_plant=int((tray, cell) in NINE and date == '2026-11-12'),
            rig_before_photo=rb['source'], helios_photo=he['source'], rig_after_photo=ra['source'],
            rig_before_px=rb['px'], helios_px=he['px'], rig_after_px=ra['px'],
            rig_before_px_per_mm=round(rb['ppm'], 4), helios_px_per_mm=round(he['ppm'], 4),
            rig_after_px_per_mm=round(ra['ppm'], 4),
            rig_before_mm2=round(rb['mm2'], 2), helios_mm2=round(he['mm2'], 2), rig_after_mm2=round(ra['mm2'], 2),
            before_minutes_before_scan=round(before_min, 1), after_minutes_after_scan=round(after_min, 1)))
    with open(PLANT_CSV, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print('wrote', len(out), 'rows to', PLANT_CSV)
    with open(f'{TMP}/crops_run.pkl', 'wb') as f:
        pickle.dump(crops, f, protocol=4)


# ---------------------------------------------------------------- stats (steps 4, 5, 7)

def loadrows():
    rows = []
    for r in csv.DictReader(open(PLANT_CSV)):
        r = dict(r)
        for k in ('rig_before_mm2', 'helios_mm2', 'rig_after_mm2', 'before_minutes_before_scan',
                  'after_minutes_after_scan'):
            r[k] = float(r[k])
        r['tray'] = int(r['tray'])
        r['tuning_plant'] = int(r['tuning_plant'])
        rows.append(r)
    return rows


def derived(rows):
    for r in rows:
        h = r['helios_mm2']
        r['mean_before_mm2'] = (r['rig_before_mm2'] + h) / 2
        for p in ('before', 'after'):
            r[f'diff_{p}_pct'] = 100 * (r[f'rig_{p}_mm2'] / h - 1) if h > 0 else float('nan')
            r[f'diff_{p}_mm2'] = r[f'rig_{p}_mm2'] - h
    return rows


def summ(vals):
    v = np.asarray([x for x in vals if x == x], float)
    if not len(v):
        return dict(n=0, median='', low='', high='')
    return dict(n=len(v), median=round(float(np.median(v)), 2), low=round(float(v.min()), 2),
                high=round(float(v.max()), 2))


def stats_main():
    rows = derived(loadrows())
    res = []

    def add(group, subset, label):
        for p in ('before', 'after'):
            for unit in ('pct', 'mm2'):
                s = summ([r[f'diff_{p}_{unit}'] for r in subset])
                res.append(dict(group=group, subset=label, rig_photo=p, unit=unit, **s))
    subsets = (('6 Nov', [r for r in rows if r['date'] == '2026-11-06']),
               ('12 Nov', [r for r in rows if r['date'] == '2026-11-12']),
               ('both dates', rows),
               ('both dates without the 9 tuning plants', [r for r in rows if not r['tuning_plant']]),
               ('the 9 tuning plants', [r for r in rows if r['tuning_plant']]))
    for label, sub in subsets:
        add('date', sub, label)
    # size groups: fixed from the mean of rig before and Helios areas alone (35.12 step 5)
    order = sorted(range(len(rows)), key=lambda i: rows[i]['mean_before_mm2'])
    n = len(rows)
    edges = [round(n * k / 4) for k in range(5)]
    for gi in range(4):
        for i in order[edges[gi]:edges[gi + 1]]:
            rows[i]['size_group'] = gi + 1
    for gi in range(1, 5):
        sub = [r for r in rows if r['size_group'] == gi]
        lo = min(r['mean_before_mm2'] for r in sub)
        hi = max(r['mean_before_mm2'] for r in sub)
        add('size', sub, f'group {gi} ({lo:.0f} to {hi:.0f} mm2, {len(sub)} plants)')
    # tuning check (step 8): 3 percentage points from the all-plants median
    for p in ('before', 'after'):
        allm = float(np.median([r[f'diff_{p}_pct'] for r in rows]))
        for label, sub in (('without the 9 tuning plants', [r for r in rows if not r['tuning_plant']]),
                           ('6 Nov alone', [r for r in rows if r['date'] == '2026-11-06'])):
            m = float(np.median([r[f'diff_{p}_pct'] for r in sub]))
            res.append(dict(group='tuning check', subset=label, rig_photo=p, unit='pct',
                            n=len(sub), median=round(m, 2), low=round(allm, 2),
                            high=round(m - allm, 2)))
    for p, key in (('before', 'before_minutes_before_scan'), ('after', 'after_minutes_after_scan')):
        for label, sub in subsets[:3]:
            s = summ([r[key] for r in sub])
            res.append(dict(group='minutes between rig photo and scan', subset=label, rig_photo=p,
                            unit='min', **s))
    with open(RESULT_CSV, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(res[0]))
        w.writeheader()
        w.writerows(res)
    with open(PLANT_CSV, 'w', newline='') as f:
        cols = ['date', 'tray', 'cell', 'tuning_plant', 'size_group', 'rig_before_photo', 'helios_photo',
                'rig_after_photo', 'rig_before_px', 'helios_px', 'rig_after_px', 'rig_before_px_per_mm',
                'helios_px_per_mm', 'rig_after_px_per_mm', 'rig_before_mm2', 'helios_mm2', 'rig_after_mm2',
                'mean_before_mm2', 'diff_before_pct', 'diff_after_pct', 'diff_before_mm2', 'diff_after_mm2',
                'before_minutes_before_scan', 'after_minutes_after_scan']
        w = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore')
        w.writeheader()
        for r in rows:
            w.writerow({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()})
    for r in res:
        print(r)
    print('zero Helios area:', [r for r in rows if r['helios_mm2'] == 0])
    print('zero rig area:', [(r['date'], r['tray'], r['cell']) for r in rows
                             if r['rig_before_mm2'] == 0 or r['rig_after_mm2'] == 0])


# ---------------------------------------------------------------- mask sheet

RED = np.array([255, 0, 0], dtype=np.float32)
SPAN = {'2026-11-06': '6 Nov', '2026-11-12': '12 Nov'}


def mask_panel(g, k, size):
    img = g['rgb'].astype(np.float32).copy()
    cm, m = g['cellmask'], g['mask']
    img[~cm] *= 0.45
    img[m] = 0.3 * img[m] + 0.7 * RED
    ys, xs = np.nonzero(cm)
    pad = 6
    y0, y1 = max(ys.min() - pad, 0), min(ys.max() + pad + 1, cm.shape[0])
    x0, x1 = max(xs.min() - pad, 0), min(xs.max() + pad + 1, cm.shape[1])
    return fit_panel(np.ascontiguousarray(np.rot90(img[y0:y1, x0:x1], k)), size)


def sheet_main(n_plants=12):
    crops = pickle.load(open(f'{TMP}/crops_run.pkl', 'rb'))
    rows = derived(loadrows())
    rows.sort(key=lambda r: -abs(r['diff_before_pct']))
    top = rows[:n_plants]
    font = ImageFont.truetype(FONT_B, 19)
    small = ImageFont.truetype(FONT_R, 16)
    P, GAP, TXT = 270, 8, 46
    BW = 3 * P + 2 * GAP
    ncol = 2
    nrow = (n_plants + ncol - 1) // ncol
    BH = 30 + P + TXT
    im = Image.new('RGB', (ncol * (BW + 40) + 20, 92 + nrow * (BH + 14)), 'white')
    d = ImageDraw.Draw(im)
    d.text((10, 6), 'The 12 plants where the rig before area differs most from the Helios area '
                    '(rig before / Helios - 1), largest first', fill='black', font=font)
    d.text((10, 34), 'Red = mask (rig above -0.10, Helios above +0.03, blobs under 1 mm2 removed); '
                     'outside the cell opening darkened.', fill='black', font=small)
    d.text((10, 58), 'Each row of three: rig before, Helios, rig after, turned to face alike. '
                     'Area in mm2 from each camera\'s own scale.', fill='black', font=small)
    for i, r in enumerate(top):
        date, tray, cell = r['date'], r['tray'], r['cell']
        ref = S.axes_of(crops[(date, tray, 'rig_before', 'all')])
        x = 10 + (i % ncol) * (BW + 40)
        y = 92 + (i // ncol) * (BH + 14)
        d.text((x, y), f"{i + 1}. tray {tray}, cell {cell}, {SPAN[date]}: rig before / Helios "
                       f"{r['diff_before_pct']:+.0f}%, rig after / Helios {r['diff_after_pct']:+.0f}%",
               fill='black', font=small)
        for j, (pic, name, key) in enumerate((('rig_before', 'rig before', 'rig_before_mm2'),
                                              ('helios', 'Helios', 'helios_mm2'),
                                              ('rig_after', 'rig after', 'rig_after_mm2'))):
            g = crops[(date, tray, pic, cell)]
            rr, cc = S.axes_of(crops[(date, tray, pic, 'all')])
            k, mirrored = S.turns_to_match(rr, cc, *ref)
            px = x + j * (P + GAP)
            im.paste(Image.fromarray(mask_panel(g, k, P)), (px, y + 24))
            d.text((px, y + 24 + P + 2), f'{name}: {r[key]:.0f} mm2' + ('  MIRRORED' if mirrored else ''),
                   fill='black', font=small)
    path = f'{OUTDIR}/mask_sheet_largest_differences.jpg'
    im.save(path, quality=90)
    print('wrote', path, im.size)


if __name__ == '__main__':
    mode = sys.argv[1]
    {'contact': contact_main, 'run': run_main, 'stats': stats_main, 'sheet': sheet_main}[mode]()
