"""A colour function fitted per camera from the hand outlines (issue 589, metrology log 35.11).

The method is 35.11, written before this run. This script only carries it out.

Per camera (rig: 12 November before photos; Helios: FishEyeCorrected), on the 9 plants:
- colour shares r, g, b = R, G, B over (R + G + B + 1e-6);
- fitting pixels inside the cell opening, plant = inside the hand outline, background = outside it,
  pixels within 0.5 mm of the outline's edge not used for fitting;
- Fisher's linear discriminant on (r, g), each plant weighted equally per class;
- written as (wR R + wG G + wB B) / (R + G + B), weights adding to 0 with sizes adding to 8;
- cutoff: highest median IoU over the fitting plants, 101 cutoffs from the background mean score to
  the plant mean score; speck removal (under 1 mm2, 8-connected) on the crop window; mask in the cell.
Steps: 1 all 9; 2 leave-one-out; 3 the step 1 rig function on the rig after photos.
Check first: the crop-window speck removal reproduces heldout_cutoff_sweep.csv at 35.10's cutoffs.

    PYTHONPATH=<worktree>/src .venv/bin/python experiments/round3-helios/fitted_function.py
Writes fitted_function.csv (results), fitted_function_folds.csv (weights and cutoff of every fit) and
fitted_function_per_plant.csv (every plant, picture and fit), and masks.jpg in the scratch folder.
Figures: python3 fitted_function_figs.py (needs matplotlib).
"""
import csv
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import heldout_cutoff as H  # noqa: E402  (importing it installs its recording hooks on S)
import score_own_outlines as S  # noqa: E402

OUTDIR = os.path.expanduser('~/temp.nobackup/scratch/589-camera-comparison/fitted-function')
RESULT_CSV = os.path.join(HERE, 'fitted_function.csv')
FOLDS_CSV = os.path.join(HERE, 'fitted_function_folds.csv')
PLANT_CSV = os.path.join(HERE, 'fitted_function_per_plant.csv')
EDGE_MM = 0.5
NCUT = 101
PLANTS = sorted(S.PLANTS)
PIC = {'rig': 'rig_before', 'helios': 'helios'}
CHOSEN_3510 = {'rig': -0.10, 'helios': 0.03}


# ---------------------------------------------------------------- pictures

def load_items():
    """Every crop, outline and cell opening of the 10 cells x 3 pictures, with its speck scale."""
    order = []
    for tray, cell in S.CHOSEN:
        order.append((S.manifest[(tray, cell)]['rig_source'], tray, cell, 'rig_before'))
        order.append((S.after_man[(tray, cell)]['rig_source'], tray, cell, 'rig_after'))
        order.append(('helios' + str(tray), tray, cell, 'helios'))
    items = {}
    for src, tray, cell, picture in sorted(order):
        print('building', picture, tray, cell, flush=True)
        it = S.build(tray, cell, picture)
        if picture == 'helios':
            it['ppm'] = H._LAST['full']['ppm']
        else:
            it['ppm'] = S._rig[it['source'][:-4]]['ppm']
        it.pop('masks', None)
        items[(tray, cell, picture)] = it
        if picture != 'helios' and len(S._rig) > 1:
            for k in [k for k in S._rig if k != it['source'][:-4]]:
                del S._rig[k]
    S._rig.clear()
    for tray, cell in S.CHOSEN:
        ref_row, ref_col = S.axes_of(items[(tray, cell, 'rig_before')]['centres'])
        for picture in S.PICTURES:
            it = items[(tray, cell, picture)]
            row, col = S.axes_of(it['centres'])
            it['k'], it['mirrored'] = S.turns_to_match(row, col, ref_row, ref_col)
    for it in items.values():
        rgb = it['rgb'].astype(np.float64)
        it['shares'] = rgb / (rgb.sum(axis=2, keepdims=True) + 1e-6)
        band = EDGE_MM * it['ppm']
        o = it['outline'].astype(np.uint8)
        d_in = cv2.distanceTransform(o, cv2.DIST_L2, 5)
        d_out = cv2.distanceTransform(1 - o, cv2.DIST_L2, 5)
        it['fit_plant'] = it['outline'] & it['cellmask'] & (d_in > band)
        it['fit_bg'] = ~it['outline'] & it['cellmask'] & (d_out > band)
    return items


# ---------------------------------------------------------------- fitting

def fit(items, picture, plants):
    """Fisher direction on (r, g), each plant weighted equally per class. Returns the normalised
    RGB weights (sum 0, sum of sizes 8) and the class mean scores on that scale."""
    stats = {}
    for cls in ('fit_plant', 'fit_bg'):
        xs, ws = [], []
        for p in plants:
            it = items[(p[0], p[1], picture)]
            x = it['shares'][it[cls]][:, :2]
            xs.append(x)
            ws.append(np.full(len(x), 1.0 / len(x)))
        x, w = np.concatenate(xs), np.concatenate(ws)
        w = w / w.sum()
        mu = (w[:, None] * x).sum(axis=0)
        d = x - mu
        cov = (w[:, None, None] * d[:, :, None] * d[:, None, :]).sum(axis=0)
        stats[cls] = (mu, cov)
    (mp, cp), (mb, cb) = stats['fit_plant'], stats['fit_bg']
    a, c = np.linalg.solve((cp + cb) / 2, mp - mb)
    raw = np.array([a, c, 0.0])
    m = raw.mean()
    wts = raw - m
    k = 8.0 / np.abs(wts).sum()
    wts = wts * k
    # score = wts . (r, g, b); with r + g + b = 1 the shift by m is a constant
    def mean_score(mu2):
        r, g = mu2
        return float(wts @ np.array([r, g, 1 - r - g]))
    return wts, mean_score(mp), mean_score(mb)


def score_map(it, wts):
    return (it['shares'] @ wts).astype(np.float32)


def masks_at(it, sc, cuts):
    out = {}
    min_px = S.MIN_BLOB_MM2 * it['ppm'] ** 2
    for c in cuts:
        out[c] = S.discard_small(sc > c, min_px) & it['cellmask']
    return out


def measures(msk, it):
    o = it['outline']
    m, op = int(msk.sum()), int(o.sum())
    inter, union = int((msk & o).sum()), int((msk | o).sum())
    return dict(mask_px=m, outline_px=op, inter_px=inter, union_px=union,
                ratio=m / op, iou=inter / union)


def choose(items, picture, wts, plants, cuts):
    """Cutoff with the highest median IoU over `plants`; lowest among exact ties."""
    per = {}
    for p in plants:
        it = items[(p[0], p[1], picture)]
        ms = masks_at(it, score_map(it, wts), cuts)
        per[p] = {c: measures(ms[c], it)['iou'] for c in cuts}
    meds = [(float(np.median([per[p][c] for p in plants])), i) for i, c in enumerate(cuts)]
    top = max(m for m, _ in meds)
    i = min(i for m, i in meds if m == top)
    return float(cuts[i]), top, i


# ---------------------------------------------------------------- check against 35.10

def check(items):
    ref = {}
    for r in csv.DictReader(open(H.SWEEP_CSV)):
        ref[(r['picture'], int(r['tray']), r['cell'], round(float(r['cutoff']), 2))] = r
    worst, n_exact, n = 0.0, 0, 0
    for (tray, cell, picture), it in items.items():
        cam = 'helios' if picture == 'helios' else 'rig'
        c = CHOSEN_3510[cam]
        idx = S.index_map(it['rgb'])
        msk = H.clean_mask(idx, c, it['ppm']) & it['cellmask']
        got = measures(msk, it)
        q = ref[(picture, tray, cell, c)]
        exact = all(int(q[k]) == got[k] for k in ('mask_px', 'outline_px', 'inter_px', 'union_px'))
        n_exact += exact
        n += 1
        worst = max(worst, abs(float(q['iou']) - got['iou']))
        if not exact:
            print(f'  differs: {picture} tray {tray} {cell}: mask {q["mask_px"]} vs {got["mask_px"]}, '
                  f'IoU {float(q["iou"]):.5f} vs {got["iou"]:.5f}')
    print(f'check against 35.10: {n_exact} of {n} pictures exact, largest IoU difference {worst:.5f}')
    assert worst <= 0.002, 'crop-window speck removal is not close enough; method says use the whole photo'
    return n_exact, n, worst


# ---------------------------------------------------------------- main

def fmtw(w):
    return f'({w[0]:+.2f} R {w[1]:+.2f} G {w[2]:+.2f} B) / (R + G + B)'


def main():
    os.makedirs(OUTDIR, exist_ok=True)
    items = load_items()
    n_exact, n_chk, worst = check(items)
    out, folds, per_plant = [], [], []

    def add(step, camera, what, value, note=''):
        out.append(dict(step=step, camera=camera, what=what, value=value, note=note))
        print(f'{step:>4} {camera:7s} {what:52s} {value}  {note}')

    add('check', 'both', 'crop-window speck removal vs heldout_cutoff_sweep.csv at 35.10 cutoffs',
        f'{n_exact} of {n_chk} exact', f'largest IoU difference {worst:.5f}')
    chosen, lo_scores = {}, {}
    for camera, picture in PIC.items():
        # step 1: all 9
        wts, sp, sb = fit(items, picture, PLANTS)
        cuts = np.linspace(sb, sp, NCUT)
        cut, top, i = choose(items, picture, wts, PLANTS, cuts)
        chosen[camera] = (wts, cut)
        folds.append(dict(camera=camera, fold='all 9', wR=round(wts[0], 4), wG=round(wts[1], 4),
                          wB=round(wts[2], 4), cutoff=round(cut, 4), cutoff_index=i,
                          bg_mean_score=round(sb, 4), plant_mean_score=round(sp, 4),
                          median_iou_fitting=round(top, 5)))
        scores = {}
        pics = [picture] + (['rig_after'] if camera == 'rig' else [])
        for pic in pics:
            for tray, cell in S.CHOSEN:
                it = items[(tray, cell, pic)]
                msk = masks_at(it, score_map(it, wts), [cut])[cut]
                me = measures(msk, it)
                scores[(tray, cell, pic)] = me
                per_plant.append(dict(camera=camera, picture=pic, fit='all 9', tray=tray, cell=cell,
                                      is_square=int((tray, cell) == S.SQUARE),
                                      **{k: (round(v, 5) if isinstance(v, float) else v) for k, v in me.items()}))
                if pic == picture:
                    it.setdefault('fitmask', {})['all9'] = msk
                elif pic == 'rig_after':
                    it.setdefault('fitmask', {})['all9'] = msk
        a_iou = float(np.median([scores[(p[0], p[1], picture)]['iou'] for p in PLANTS]))
        a_rat = float(np.median([scores[(p[0], p[1], picture)]['ratio'] for p in PLANTS]))
        rng = lambda k, pic=picture: (min(scores[(p[0], p[1], pic)][k] for p in PLANTS),
                                      max(scores[(p[0], p[1], pic)][k] for p in PLANTS))
        add('1', camera, 'weights, all 9', fmtw(wts))
        add('1', camera, 'cutoff, all 9', f'{cut:.4f}', f'grid {sb:.3f} to {sp:.3f}, index {i} of 0..100')
        add('1', camera, 'median IoU, all 9', f'{a_iou:.3f}', 'range {:.3f} to {:.3f}'.format(*rng('iou')))
        add('1', camera, 'median ratio, all 9', f'{a_rat:.3f}', 'range {:.3f} to {:.3f}'.format(*rng('ratio')))
        sq = scores[(S.SQUARE[0], S.SQUARE[1], picture)]
        add('1', camera, '20 mm square: ratio / IoU', f"{sq['ratio']:.3f} / {sq['iou']:.3f}")

        # step 2: leave-one-out
        lo = {}
        for p in PLANTS:
            others = [q for q in PLANTS if q != p]
            w8, sp8, sb8 = fit(items, picture, others)
            cuts8 = np.linspace(sb8, sp8, NCUT)
            c8, top8, i8 = choose(items, picture, w8, others, cuts8)
            it = items[(p[0], p[1], picture)]
            msk = masks_at(it, score_map(it, w8), [c8])[c8]
            me = measures(msk, it)
            lo[p] = me
            it.setdefault('fitmask', {})['lo'] = msk
            folds.append(dict(camera=camera, fold=f'left out tray {p[0]} {p[1]}', wR=round(w8[0], 4),
                              wG=round(w8[1], 4), wB=round(w8[2], 4), cutoff=round(c8, 4), cutoff_index=i8,
                              bg_mean_score=round(sb8, 4), plant_mean_score=round(sp8, 4),
                              median_iou_fitting=round(top8, 5)))
            per_plant.append(dict(camera=camera, picture=picture, fit='left out', tray=p[0], cell=p[1],
                                  is_square=0,
                                  **{k: (round(v, 5) if isinstance(v, float) else v) for k, v in me.items()}))
        lo_scores[camera] = lo
        l_iou = float(np.median([lo[p]['iou'] for p in PLANTS]))
        l_rat = float(np.median([lo[p]['ratio'] for p in PLANTS]))
        f8 = [f for f in folds if f['camera'] == camera and f['fold'] != 'all 9']
        add('2', camera, 'left-out cutoffs (range)', f"{min(f['cutoff'] for f in f8):.4f} to {max(f['cutoff'] for f in f8):.4f}")
        add('2', camera, 'left-out weights wR / wG / wB (ranges)',
            ' / '.join(f"{min(f[k] for f in f8):+.2f} to {max(f[k] for f in f8):+.2f}" for k in ('wR', 'wG', 'wB')))
        add('2', camera, 'left-out median IoU', f'{l_iou:.3f}',
            f"range {min(lo[p]['iou'] for p in PLANTS):.3f} to {max(lo[p]['iou'] for p in PLANTS):.3f}; "
            f'change from all 9 {l_iou - a_iou:+.4f}')
        add('2', camera, 'left-out median ratio', f'{l_rat:.3f}',
            f"range {min(lo[p]['ratio'] for p in PLANTS):.3f} to {max(lo[p]['ratio'] for p in PLANTS):.3f}; "
            f'change from all 9 {100 * (l_rat / a_rat - 1):+.2f}%')
        verdict = 'optimistic' if (a_iou - l_iou > 0.02 or abs(l_rat / a_rat - 1) > 0.03) else 'holds'
        add('rule', camera, 'decision rule (IoU fall > 0.02 or ratio move > 3%)', verdict)

        if camera == 'rig':
            sa = {p: scores[(p[0], p[1], 'rig_after')] for p in PLANTS}
            i3 = float(np.median([sa[p]['iou'] for p in PLANTS]))
            r3 = float(np.median([sa[p]['ratio'] for p in PLANTS]))
            add('3', 'rig', 'after photos, step 1 function: median IoU', f'{i3:.3f}', f'change from all 9 {i3 - a_iou:+.4f}')
            add('3', 'rig', 'after photos, step 1 function: median ratio', f'{r3:.3f}',
                f'change from all 9 {100 * (r3 / a_rat - 1):+.2f}%')

    # comparison, per plant, left out
    old = {}
    for r in csv.DictReader(open(H.RESULT_CSV)):
        if r['step'] == '2 per plant':
            t, c = r['what'].split()[1:3]
            parts = r['note'].split(';')[0].split()
            old[(r['camera'], (int(t), c))] = dict(iou=float(parts[2]), ratio=float(parts[4]))
    gaps, gaps_old = [], []
    for p in PLANTS:
        rr, hh = lo_scores['rig'][p], lo_scores['helios'][p]
        g = dict(area=rr['ratio'] / hh['ratio'] - 1, iou=rr['iou'] - hh['iou'])
        go = dict(area=old[('rig', p)]['ratio'] / old[('helios', p)]['ratio'] - 1,
                  iou=old[('rig', p)]['iou'] - old[('helios', p)]['iou'])
        gaps.append(g)
        gaps_old.append(go)
        out.append(dict(step='compare per plant', camera='rig vs helios', what=f'tray {p[0]} {p[1]}',
                        value=f"area {100 * g['area']:+.1f}%, IoU {g['iou']:+.3f}",
                        note=f"35.10 left out: area {100 * go['area']:+.1f}%, IoU {go['iou']:+.3f}; "
                             f"35.11 rig IoU {rr['iou']:.3f} ratio {rr['ratio']:.3f}, "
                             f"Helios IoU {hh['iou']:.3f} ratio {hh['ratio']:.3f}"))
    for name, gs in (('35.11 fitted, left out', gaps), ('35.10 fixed rule, left out', gaps_old)):
        a = [g['area'] for g in gs]
        i = [g['iou'] for g in gs]
        add('compare', 'rig vs helios', f'{name}: area rig / Helios - 1, median (range)',
            f'{100 * np.median(a):+.1f}%', f'{100 * min(a):+.1f}% to {100 * max(a):+.1f}%')
        add('compare', 'rig vs helios', f'{name}: IoU rig - Helios, median (range)',
            f'{np.median(i):+.3f}', f'{min(i):+.3f} to {max(i):+.3f}')

    for path, rows in ((RESULT_CSV, out), (FOLDS_CSV, folds), (PLANT_CSV, per_plant)):
        with open(path, 'w', newline='') as f:
            wr = csv.DictWriter(f, fieldnames=list(rows[0]))
            wr.writeheader()
            wr.writerows(rows)
        print('wrote', path)

    mask_sheet(items, lo_scores, chosen)


# ---------------------------------------------------------------- mask sheet

def mask_sheet(items, lo_scores, chosen):
    P = S.PANEL
    font, small = ImageFont.truetype(S.FONT_B, 20), ImageFont.truetype(S.FONT_R, 18)
    GAP, TXT = 16, 60
    cells = PLANTS + [S.SQUARE]
    cols = [('rig_before', 'Rig before'), ('helios', 'Helios')]
    W = GAP + 2 * len(cols) * (P + GAP)
    lines = ['Pink = counted by the fitted colour function, inside the cell. Yellow line = hand outline on that picture.',
             'Darkened = outside the cell opening. Each plant: rig on the left, Helios on the right, turned to face alike.',
             'Plants scored with the function fitted on the other 8 plants. The 20 mm square: the all-9 function.']
    HEAD = 46 + 26 * len(lines) + 10
    nrow = (len(cells) + 1) // 2
    im = Image.new('RGB', (W, HEAD + nrow * (P + TXT + GAP)), 'white')
    d = ImageDraw.Draw(im)
    d.text((GAP, 8), '35.11: colour function fitted per camera from the hand outlines, 12 Nov 2026',
           fill='black', font=ImageFont.truetype(S.FONT_B, 26))
    for n, line in enumerate(lines):
        d.text((GAP, 46 + 26 * n), line, fill='black', font=small)
    for j, (tray, cell) in enumerate(cells):
        for k, (pic, name) in enumerate(cols):
            it = items[(tray, cell, pic)]
            cam = 'helios' if pic == 'helios' else 'rig'
            key = 'all9' if (tray, cell) == S.SQUARE else 'lo'
            it['masks'] = {'fit': it['fitmask'][key]}
            x = GAP + ((j % 2) * len(cols) + k) * (P + GAP)
            y = HEAD + (j // 2) * (P + TXT + GAP)
            im.paste(Image.fromarray(S.panel(it, 'fit')), (x, y))
            me = measures(it['fitmask'][key], it) if key == 'all9' else lo_scores[cam][(tray, cell)]
            label = (f'20 mm square, {name}' if (tray, cell) == S.SQUARE else f'tray {tray} {cell}, {name}')
            d.text((x, y + P + 4), label, fill='black', font=font)
            d.text((x, y + P + 30), f"ratio {me['ratio']:.2f}   IoU {me['iou']:.2f}"
                   + ('  MIRRORED' if it['mirrored'] else ''), fill='black', font=small)
    path = f'{OUTDIR}/masks.jpg'
    im.save(path, quality=88)
    print('picture', path, im.size)


if __name__ == '__main__':
    main()
