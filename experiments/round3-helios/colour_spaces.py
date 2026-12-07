"""Three other colour spaces against the reference rule (issue 589, metrology log 35.13).

The method is 35.13, written before this run. This script only carries it out.
Rules (RGB / 255 in float): reference (4G - 3B - R) / (R + G + B + 1e-6) above a cutoff; CIELAB a* below a
cutoff; HSV hue inside a band [low, high]; YCrCb Cr below a cutoff. Reuses fitted_function's loading, check
and measures. Speck removal on the crop window, mask inside the cell opening.

    PYTHONPATH=<worktree>/src .venv/bin/python experiments/round3-helios/colour_spaces.py
Writes colour_spaces.csv (results), colour_spaces_per_plant.csv (every plant, rule, camera, fit) and
colour_spaces_choices.csv (cutoff or band of every fit); masks.jpg in the scratch folder.
Figures: python3 colour_spaces_figs.py (needs matplotlib).
"""
import csv
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fitted_function as F  # noqa: E402
import score_own_outlines as S  # noqa: E402

OUTDIR = os.path.expanduser('~/temp.nobackup/scratch/589-camera-comparison/colour-spaces')
RESULT_CSV = os.path.join(HERE, 'colour_spaces.csv')
PLANT_CSV = os.path.join(HERE, 'colour_spaces_per_plant.csv')
CHOICE_CSV = os.path.join(HERE, 'colour_spaces_choices.csv')
PLANTS = F.PLANTS
PIC = F.PIC
RULES = ['reference', 'lab_a', 'hue', 'cr']
RNAME = {'reference': '(4G-3B-R)/(R+G+B)', 'lab_a': 'CIELAB a*', 'hue': 'HSV hue band', 'cr': 'YCrCb Cr'}

# candidate lists: reference/lab_a/cr are cutoffs, hue is (low, high)
CANDS = {
    'reference': [round(v, 2) for v in np.arange(-60, 61) / 100.0],
    'lab_a': [round(v, 1) for v in np.arange(-80, 21) / 2.0],
    'cr': [round(v, 3) for v in np.arange(40, 121) / 200.0],
    'hue': [(lo, hi) for lo in range(30, 151, 5) for hi in range(60, 211, 5) if hi > lo],
}


def values(it, rule):
    """One number per pixel."""
    rgb = it['rgb'].astype(np.float32) / 255.0
    if rule == 'reference':
        s = rgb.astype(np.float64)
        return ((4 * s[..., 1] - 3 * s[..., 2] - s[..., 0]) / (s.sum(axis=2) + 1e-6))
    if rule == 'lab_a':
        return cv2.cvtColor(rgb, cv2.COLOR_RGB2Lab)[..., 1]
    if rule == 'hue':
        return cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)[..., 0]
    if rule == 'cr':
        return cv2.cvtColor(rgb, cv2.COLOR_RGB2YCrCb)[..., 1]


def raw_mask(v, rule, cand):
    if rule == 'reference':
        return v > cand
    if rule in ('lab_a', 'cr'):
        return v < cand
    return (v >= cand[0]) & (v <= cand[1])


def mask_at(it, v, rule, cand):
    return S.discard_small(raw_mask(v, rule, cand), S.MIN_BLOB_MM2 * it['ppm'] ** 2) & it['cellmask']


def pick(table, plants, rule):
    """Candidate index with the highest median IoU over plants; first in grid order on a tie."""
    cands = CANDS[rule]
    meds = [float(np.median([table[p][i]['iou'] for p in plants])) for i in range(len(cands))]
    top = max(meds)
    i = meds.index(top)
    return i, top


def edge_note(rule, cand):
    cands = CANDS[rule]
    if rule == 'hue':
        los = sorted({c[0] for c in cands})
        his = sorted({c[1] for c in cands})
        e = []
        if cand[0] in (los[0], los[-1]):
            e.append('low on grid edge')
        if cand[1] in (his[0], his[-1]):
            e.append('high on grid edge')
        return ', '.join(e)
    return 'ON GRID EDGE' if cand in (cands[0], cands[-1]) else ''


def fmtc(rule, c):
    return f'[{c[0]}, {c[1]}] deg' if rule == 'hue' else f'{c}'


def main():
    os.makedirs(OUTDIR, exist_ok=True)
    items = F.load_items()
    n_exact, n_chk, worst = F.check(items)
    out, choices, per_plant = [], [], []

    def add(step, camera, rule, what, value, note=''):
        out.append(dict(step=step, camera=camera, rule=rule, what=what, value=value, note=note))
        print(f'{step:>7} {camera:7s} {rule:10s} {what:46s} {value}  {note}', flush=True)

    add('check', 'both', 'reference', 'crop-window masks vs heldout_cutoff_sweep.csv', f'{n_exact} of {n_chk} exact',
        f'largest IoU difference {worst:.5f}')

    lo_scores, masks_keep = {}, {}
    for camera, picture in F.PIC.items():
        for rule in RULES:
            cands = CANDS[rule]
            table = {}
            vals = {}
            pics = [picture] + (['rig_after'] if camera == 'rig' else [])
            cells = PLANTS + [S.SQUARE]
            for c in cells:
                it = items[(c[0], c[1], picture)]
                v = values(it, rule)
                vals[c] = v
                table[c] = [F.measures(mask_at(it, v, rule, cd), it) for cd in cands]
            print('  tabled', camera, rule, flush=True)
            # step 1
            i9, top9 = pick(table, PLANTS, rule)
            c9 = cands[i9]
            sc9 = {p: table[p][i9] for p in PLANTS + [S.SQUARE]}
            a_iou = float(np.median([sc9[p]['iou'] for p in PLANTS]))
            a_rat = float(np.median([sc9[p]['ratio'] for p in PLANTS]))
            for p in PLANTS + [S.SQUARE]:
                per_plant.append(dict(camera=camera, rule=rule, fit='all 9', tray=p[0], cell=p[1],
                                      is_square=int(p == S.SQUARE),
                                      **{k: (round(x, 5) if isinstance(x, float) else x) for k, x in sc9[p].items()}))
            choices.append(dict(camera=camera, rule=rule, fold='all 9', cutoff=fmtc(rule, c9), median_iou_fitting=round(top9, 5),
                                edge=edge_note(rule, c9)))
            add('1', camera, rule, 'chosen cutoff / band, all 9', fmtc(rule, c9), edge_note(rule, c9))
            add('1', camera, rule, 'median IoU, all 9', f'{a_iou:.3f}',
                f"range {min(sc9[p]['iou'] for p in PLANTS):.3f} to {max(sc9[p]['iou'] for p in PLANTS):.3f}")
            add('1', camera, rule, 'median ratio, all 9', f'{a_rat:.3f}',
                f"range {min(sc9[p]['ratio'] for p in PLANTS):.3f} to {max(sc9[p]['ratio'] for p in PLANTS):.3f}")
            add('1', camera, rule, '20 mm square: ratio / IoU', f"{sc9[S.SQUARE]['ratio']:.3f} / {sc9[S.SQUARE]['iou']:.3f}")
            if rule == 'reference' and camera in F.CHOSEN_3510:
                add('1', camera, rule, 'cutoff vs 35.10 (rig -0.10, Helios +0.03)',
                    'same' if abs(c9 - F.CHOSEN_3510[camera]) < 1e-9 else 'DIFFERENT')
            # step 2
            lo = {}
            for p in PLANTS:
                others = [q for q in PLANTS if q != p]
                i8, top8 = pick(table, others, rule)
                lo[p] = table[p][i8]
                lo[p]['cand'] = cands[i8]
                choices.append(dict(camera=camera, rule=rule, fold=f'left out tray {p[0]} {p[1]}',
                                    cutoff=fmtc(rule, cands[i8]), median_iou_fitting=round(top8, 5),
                                    edge=edge_note(rule, cands[i8])))
                per_plant.append(dict(camera=camera, rule=rule, fit='left out', tray=p[0], cell=p[1], is_square=0,
                                      **{k: (round(x, 5) if isinstance(x, float) else x)
                                         for k, x in lo[p].items() if k != 'cand'}))
            lo_scores[(camera, rule)] = lo
            l_iou = float(np.median([lo[p]['iou'] for p in PLANTS]))
            l_rat = float(np.median([lo[p]['ratio'] for p in PLANTS]))
            fold_c = [lo[p]['cand'] for p in PLANTS]
            if rule == 'hue':
                add('2', camera, rule, 'left-out bands: low / high ranges',
                    f"{min(c[0] for c in fold_c)}-{max(c[0] for c in fold_c)} / {min(c[1] for c in fold_c)}-{max(c[1] for c in fold_c)} deg")
            else:
                add('2', camera, rule, 'left-out cutoffs (range)', f'{min(fold_c)} to {max(fold_c)}')
            add('2', camera, rule, 'left-out median IoU', f'{l_iou:.3f}',
                f"range {min(lo[p]['iou'] for p in PLANTS):.3f} to {max(lo[p]['iou'] for p in PLANTS):.3f}; "
                f'change from all 9 {l_iou - a_iou:+.4f}')
            add('2', camera, rule, 'left-out median ratio', f'{l_rat:.3f}',
                f"range {min(lo[p]['ratio'] for p in PLANTS):.3f} to {max(lo[p]['ratio'] for p in PLANTS):.3f}; "
                f'change from all 9 {100 * (l_rat / a_rat - 1):+.2f}%')
            verdict = 'optimistic' if (a_iou - l_iou > 0.02 or abs(l_rat / a_rat - 1) > 0.03) else 'holds'
            add('rule', camera, rule, 'decision rule (IoU fall > 0.02 or ratio move > 3%)', verdict,
                f'IoU fall {a_iou - l_iou:+.4f}, ratio move {100 * (l_rat / a_rat - 1):+.2f}%')
            # keep masks for the sheet: left-out masks of plants, all-9 mask of the square
            mk = {}
            for p in PLANTS:
                it = items[(p[0], p[1], picture)]
                mk[p] = mask_at(it, vals[p], rule, lo[p]['cand'])
            it = items[(S.SQUARE[0], S.SQUARE[1], picture)]
            mk[S.SQUARE] = mask_at(it, vals[S.SQUARE], rule, c9)
            masks_keep[(camera, rule)] = mk
            masks_keep[(camera, rule, 'sq')] = sc9[S.SQUARE]
            masks_keep[(camera, rule, 'l_iou')] = l_iou

    # best rule per camera
    best = {}
    for camera in F.PIC:
        best[camera] = max(RULES, key=lambda r: masks_keep[(camera, r, 'l_iou')])
        add('best', camera, best[camera], 'highest left-out median IoU', f"{masks_keep[(camera, best[camera], 'l_iou')]:.3f}")

    # gaps, per plant, left out
    old = {}
    for r in csv.DictReader(open(F.H.RESULT_CSV)):
        if r['step'] == '2 per plant':
            t, c = r['what'].split()[1:3]
            parts = r['note'].split(';')[0].split()
            old[(r['camera'], (int(t), c))] = dict(iou=float(parts[2]), ratio=float(parts[4]))
    for rule in RULES:
        gs = []
        for p in PLANTS:
            rr, hh = lo_scores[('rig', rule)][p], lo_scores[('helios', rule)][p]
            g = dict(area=rr['ratio'] / hh['ratio'] - 1, iou=rr['iou'] - hh['iou'])
            gs.append(g)
            out.append(dict(step='gap per plant', camera='rig vs helios', rule=rule, what=f'tray {p[0]} {p[1]}',
                            value=f"area {100 * g['area']:+.1f}%, IoU {g['iou']:+.3f}",
                            note=f"rig IoU {rr['iou']:.3f} ratio {rr['ratio']:.3f}, Helios IoU {hh['iou']:.3f} ratio {hh['ratio']:.3f}"))
        a = [g['area'] for g in gs]
        i = [g['iou'] for g in gs]
        add('gap', 'rig vs helios', rule, 'area rig / Helios - 1, median (range)', f'{100 * np.median(a):+.1f}%',
            f'{100 * min(a):+.1f}% to {100 * max(a):+.1f}%')
        add('gap', 'rig vs helios', rule, 'IoU rig - Helios, median (range)', f'{np.median(i):+.3f}',
            f'{min(i):+.3f} to {max(i):+.3f}')

    for path, rows in ((RESULT_CSV, out), (CHOICE_CSV, choices), (PLANT_CSV, per_plant)):
        with open(path, 'w', newline='') as f:
            wr = csv.DictWriter(f, fieldnames=list(rows[0]))
            wr.writeheader()
            wr.writerows(rows)
        print('wrote', path)

    mask_sheet(items, lo_scores, masks_keep, best)


# ---------------------------------------------------------------- mask sheet (pure red)

def panel_red(it, mask):
    P = S.PANEL
    rgb = it['rgb'].astype(np.float32)
    cm = it['cellmask']
    ys, xs = np.nonzero(cm)
    pad = 8
    y0, y1 = max(ys.min() - pad, 0), min(ys.max() + pad + 1, cm.shape[0])
    x0, x1 = max(xs.min() - pad, 0), min(xs.max() + pad + 1, cm.shape[1])
    img = rgb.copy()
    img[~cm] *= 0.45
    img[mask & cm] = (255, 0, 0)
    img = img[y0:y1, x0:x1]
    out = it['outline'][y0:y1, x0:x1]
    k = it['k']
    img = np.ascontiguousarray(np.rot90(img, k))
    out = np.ascontiguousarray(np.rot90(out, k)).astype(np.uint8)
    s = P / max(img.shape[:2])
    small = cv2.resize(img.clip(0, 255).astype(np.uint8), (round(img.shape[1] * s), round(img.shape[0] * s)),
                       interpolation=cv2.INTER_AREA)
    contours, _ = cv2.findContours(out, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    scaled = [np.round((c.astype(np.float32) + 0.5) * s - 0.5).astype(np.int32) for c in contours]
    cv2.polylines(small, scaled, True, (255, 255, 0), 2, lineType=cv2.LINE_AA)
    canvas = np.full((P, P, 3), 255, np.uint8)
    canvas[:small.shape[0], :small.shape[1]] = small
    return canvas


def mask_sheet(items, lo_scores, masks_keep, best):
    P = S.PANEL
    font, small = ImageFont.truetype(S.FONT_B, 20), ImageFont.truetype(S.FONT_R, 18)
    GAP, TXT = 16, 60
    cells = PLANTS + [S.SQUARE]
    cols = [('rig', 'rig_before', 'Rig before'), ('helios', 'helios', 'Helios')]
    W = GAP + 2 * len(cols) * (P + GAP)
    lines = [f"Red = counted by the best rule per camera. Rig: {RNAME[best['rig']]}. Helios: {RNAME[best['helios']]}.",
             'Yellow line = hand outline on that picture. Darkened = outside the cell opening.',
             'Each plant: rig on the left, Helios on the right, turned to face alike. Plants scored with the cutoff chosen on the other 8;',
             'the 20 mm square with the all-9 cutoff.']
    HEAD = 46 + 26 * len(lines) + 10
    nrow = (len(cells) + 1) // 2
    im = Image.new('RGB', (W, HEAD + nrow * (P + TXT + GAP)), 'white')
    d = ImageDraw.Draw(im)
    d.text((GAP, 8), '35.13: best colour rule per camera, 12 Nov 2026', fill='black', font=ImageFont.truetype(S.FONT_B, 26))
    for n, line in enumerate(lines):
        d.text((GAP, 46 + 26 * n), line, fill='black', font=small)
    for j, (tray, cell) in enumerate(cells):
        for k, (cam, pic, name) in enumerate(cols):
            it = items[(tray, cell, pic)]
            rule = best[cam]
            msk = masks_keep[(cam, rule)][(tray, cell)]
            x = GAP + ((j % 2) * len(cols) + k) * (P + GAP)
            y = HEAD + (j // 2) * (P + TXT + GAP)
            im.paste(Image.fromarray(panel_red(it, msk)), (x, y))
            me = F.measures(msk, it)
            label = (f'20 mm square, {name}' if (tray, cell) == S.SQUARE else f'tray {tray} {cell}, {name}')
            d.text((x, y + P + 4), label, fill='black', font=font)
            d.text((x, y + P + 30), f"ratio {me['ratio']:.2f}   IoU {me['iou']:.2f}"
                   + ('  MIRRORED' if it['mirrored'] else ''), fill='black', font=small)
    path = f'{OUTDIR}/masks.jpg'
    im.save(path, quality=88)
    print('picture', path, im.size)


if __name__ == '__main__':
    main()
