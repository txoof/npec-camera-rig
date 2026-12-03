"""The hue band grown from cores, rig against Helios (issue 589, metrology log 35.17).

Carries out the method of 35.17, written before the run. It is 35.15 (hue_all_plants.py) plus one step: of the
cell-restricted hue band mask, keep only the 8-connected pieces that hold at least one core pixel, core =
(4G - 3B - R) / (R + G + B) > c inside the cell opening (R, G, B scaled 0 to 1, 1e-6 added to the denominator).
Everything else (pictures, scales, cell placement, outlines, exclusions, speck removal, scoring, the band) is
35.15's own code, imported. Modes, in order:

  tune    Steps 2 and 3. 35.15's per-fold bands recomputed with 35.15's code and checked against its reported
          ranges; the reproduction check on the 9 outlined plants (no core requirement = 35.15's masks); then the
          core cutoff c on the grid -0.10 to +1.00 in 0.02 steps, all-9 and leave-one-out (each fold with 35.15's
          band for that fold). Writes cores_hue_tune.csv and cores_hue_choice.csv (read by `run`).
  run     Steps 2 and 4. Every plant of 35.12 / 35.15 with each camera's all-9 band and core cutoff. Checks that
          the no-core masks give hue_all_plants.csv's pixel counts on all three pictures. Writes cores_hue.csv;
          crops with both masks go to TMP for the pictures.
  stats   Steps 4 to 6. cores_hue_results.csv.
  sheets  Pictures 1, 2 and 3 (mask sheets). Pictures 4 and 5 come from cores_hue_figs.py (system python3).

    PYTHONPATH=<worktree>/src .venv/bin/python experiments/round3-helios/cores_hue.py <mode>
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

import hue_all_plants as H15  # noqa: E402  35.15: hue_of, band_mask, pick, NEW_GRID, the CSVs

HOME = os.path.expanduser('~')
OUTDIR = f'{HOME}/temp.nobackup/scratch/589-camera-comparison/cores-hue'
TMP = f'{HOME}/temp.nobackup/tmp-589'
TUNE_CSV = os.path.join(HERE, 'cores_hue_tune.csv')
CHOICE_CSV = os.path.join(HERE, 'cores_hue_choice.csv')
PLANT_CSV = os.path.join(HERE, 'cores_hue.csv')
RESULT_CSV = os.path.join(HERE, 'cores_hue_results.csv')

C_GRID = [round(k / 100, 2) for k in range(-10, 101, 2)]   # -0.10 to +1.00, 56 values
assert len(C_GRID) == 56 and C_GRID[0] == -0.10 and C_GRID[-1] == 1.00
# 35.15's reported fold ranges (metrology log 35.15 results), checked in `tune`
FOLD_RANGES_3515 = {'rig': ((22, 38), (210, 212)), 'helios': ((52, 60), (194, 194))}
PICS = ('rig_before', 'helios', 'rig_after')
SENS_C = -0.10   # sensitivity reading asked for after the tune (NOT part of the pre-set method): both cameras at c = -0.10


def core_index(rgb_u8):
    """(4G - 3B - R) / (R + G + B + 1e-6), R, G, B scaled 0 to 1, float32, pointwise."""
    s = rgb_u8.astype(np.float32) / np.float32(255.0)
    r, g, b = s[..., 0], s[..., 1], s[..., 2]
    return (4 * g - 3 * b - r) / (r + g + b + np.float32(1e-6))


def pieces(mask_a, idx):
    """8-connected pieces of mask_a; for each piece the highest core index on it. Returns (labels, peak), peak[0]
    = -inf (background). A piece holds a core pixel at cutoff c exactly when peak > c."""
    n, lab = cv2.connectedComponents(mask_a.astype(np.uint8), connectivity=8)
    peak = np.full(n, -np.inf, dtype=np.float32)
    if n > 1:
        on = lab > 0
        np.maximum.at(peak, lab[on], idx[on])
    peak[0] = -np.inf
    return lab, peak


def grow(lab, peak, c, cellmask):
    """Step 1(c): the pieces that hold at least one core pixel (index > c inside the cell opening). mask_a is
    already inside the cell opening, so every piece pixel is."""
    keep = peak > c
    keep[0] = False
    return keep[lab] & cellmask


def grow_mask(mask_a, idx, c, cellmask):
    lab, peak = pieces(mask_a, idx)
    return grow(lab, peak, c, cellmask)


# ---------------------------------------------------------------- tune (steps 2 and 3)

def pick_c(table, plants):
    """table[p][i] = measures at C_GRID[i]. Highest median IoU over plants; ties to the highest c."""
    meds = [float(np.median([table[p][i]['iou'] for p in plants])) for i in range(len(C_GRID))]
    top = max(meds)
    i = max(i for i, m in enumerate(meds) if m == top)
    return i, top, meds


def edge_c(c):
    return 'on grid edge' if c in (C_GRID[0], C_GRID[-1]) else ''


def tune_main():
    import fitted_function as F
    import score_own_outlines as S
    items = F.load_items()
    plants = F.PLANTS
    cells = plants + [S.SQUARE]
    rows, choice, LO = [], [], {}
    bands15 = {r['camera']: (int(r['low']), int(r['high'])) for r in csv.DictReader(open(H15.BANDS_CSV))}
    per15 = {}
    for r in csv.DictReader(open(H15.TUNE_CSV)):
        if r['step'] == 'per plant' and r['grid'] == 'new':
            t, c = r['what'].split()[1:]
            a = r['value'].split()
            lo = r['note'].split()
            per15[(r['camera'], (int(t), c))] = dict(iou=float(a[2]), ratio=float(a[4]), lo_iou=float(lo[2]),
                                                    lo_ratio=float(lo[4]))
    whole15 = {(int(r['tray']), r['cell']): r for r in csv.DictReader(open(H15.PLANT_CSV)) if r['date'] == '2026-11-12'}

    def add(step, camera, what, value, note=''):
        rows.append(dict(step=step, camera=camera, what=what, value=value, note=note))
        print(f'{step:>8} {camera:7s} {what:52s} {value}  {note}', flush=True)

    for camera, picture in F.PIC.items():
        hues, mins = {}, {}
        for c in cells:
            it = items[(c[0], c[1], picture)]
            hues[c] = H15.hue_of(it['rgb'])
            mins[c] = S.MIN_BLOB_MM2 * it['ppm'] ** 2

        def mask_a(c, band):
            it = items[(c[0], c[1], picture)]
            return S.discard_small(H15.band_mask(hues[c], band), mins[c]) & it['cellmask']

        # 35.15's band table on its new grid, with 35.15's own scoring and choosing rule -> its fold bands
        table = {c: [F.measures(mask_a(c, b), items[(c[0], c[1], picture)]) for b in H15.NEW_GRID] for c in plants}
        i9, _ = H15.pick(table, plants, H15.NEW_GRID)
        b9 = H15.NEW_GRID[i9]
        folds = {}
        for p in plants:
            i8, _ = H15.pick(table, [q for q in plants if q != p], H15.NEW_GRID)
            folds[p] = H15.NEW_GRID[i8]
        del table
        lows, highs = [f[0] for f in folds.values()], [f[1] for f in folds.values()]
        ok_fold = ((min(lows), max(lows)), (min(highs), max(highs))) == FOLD_RANGES_3515[camera]
        add('2 folds', camera, '35.15 all-9 band recomputed / stored', f'[{b9[0]}, {b9[1]}] / {list(bands15[camera])}',
            'same' if tuple(b9) == bands15[camera] else 'DIFFERENT')
        add('2 folds', camera, '35.15 fold bands: low range / high range',
            f'{min(lows)} to {max(lows)} / {min(highs)} to {max(highs)}',
            'same as 35.15 results' if ok_fold else 'DIFFERENT from 35.15 results')
        for p in plants:
            add('fold band', camera, f'left out tray {p[0]} {p[1]}', f'[{folds[p][0]}, {folds[p][1]}]')
        assert tuple(b9) == bands15[camera] and ok_fold, 'fold bands do not reproduce 35.15'

        # reproduction check: no core requirement = 35.15's mask, all-9 band and fold bands
        n_same = 0
        n_chk = 0
        col = 'rig_before_px' if camera == 'rig' else 'helios_px'
        for p in plants:
            it = items[(p[0], p[1], picture)]
            me = F.measures(mask_a(p, b9), it)
            lo = F.measures(mask_a(p, folds[p]), it)
            ref = per15[(camera, p)]
            same = (me['mask_px'] == int(whole15[p][col]) and round(me['iou'], 4) == ref['iou']
                    and round(me['ratio'], 4) == ref['ratio'] and round(lo['iou'], 4) == ref['lo_iou']
                    and round(lo['ratio'], 4) == ref['lo_ratio'])
            n_same += same
            n_chk += 1
            add('2 repro', camera, f'tray {p[0]} {p[1]} no-core: px / IoU / ratio / left-out IoU / ratio',
                f"{me['mask_px']} / {me['iou']:.4f} / {me['ratio']:.4f} / {lo['iou']:.4f} / {lo['ratio']:.4f}",
                f"35.15: {whole15[p][col]} / {ref['iou']:.4f} / {ref['ratio']:.4f} / {ref['lo_iou']:.4f} / "
                f"{ref['lo_ratio']:.4f}" + ('' if same else '  DIFFERENT'))
        add('2 repro', camera, 'no-core masks equal to 35.15 (9 plants)', f'{n_same} of {n_chk}')
        assert n_same == n_chk, 'reproduction check failed'

        # step 3: core cutoff grid, all-9 band
        def ctable(band, cs):
            out = {}
            for c in cs:
                it = items[(c[0], c[1], picture)]
                ma = mask_a(c, band)
                lab, peak = pieces(ma, core_index(it['rgb']))
                out[c] = [F.measures(grow(lab, peak, cc, it['cellmask']), it) for cc in C_GRID]
            return out
        t9 = ctable(b9, cells)
        ic, top, meds = pick_c(t9, plants)
        c9 = C_GRID[ic]
        sc = {p: t9[p][ic] for p in cells}
        a_iou = float(np.median([sc[p]['iou'] for p in plants]))
        a_rat = float(np.median([sc[p]['ratio'] for p in plants]))
        nocore = {p: F.measures(mask_a(p, b9), items[(p[0], p[1], picture)]) for p in cells}
        add('3', camera, 'all-9 core cutoff c', f'{c9:+.2f}', edge_c(c9))
        add('3', camera, 'median IoU, all 9', f'{a_iou:.4f}',
            f"range {min(sc[p]['iou'] for p in plants):.4f} to {max(sc[p]['iou'] for p in plants):.4f}")
        add('3', camera, 'median ratio, all 9', f'{a_rat:.4f}',
            f"range {min(sc[p]['ratio'] for p in plants):.4f} to {max(sc[p]['ratio'] for p in plants):.4f}")
        add('3', camera, '20 mm square: ratio / IoU', f"{sc[S.SQUARE]['ratio']:.4f} / {sc[S.SQUARE]['iou']:.4f}",
            f"no core rule: {nocore[S.SQUARE]['ratio']:.4f} / {nocore[S.SQUARE]['iou']:.4f}")
        ties = [C_GRID[i] for i, m in enumerate(meds) if m == top]
        add('3', camera, 'cutoffs tied at the top median IoU', f'{min(ties):+.2f} to {max(ties):+.2f}',
            f'{len(ties)} of {len(C_GRID)} values')
        for i, cc in enumerate(C_GRID):
            add('curve', camera, f'c {cc:+.2f}', f'{meds[i]:.5f}',
                f"median ratio {float(np.median([t9[p][i]['ratio'] for p in plants])):.5f}")
        # leave-one-out: fold band of 35.15, c chosen on the other 8 with that band
        lo, fold_c = {}, {}
        for p in plants:
            others = [q for q in plants if q != p]
            tf = ctable(folds[p], plants)
            i8, _, _ = pick_c(tf, others)
            fold_c[p] = C_GRID[i8]
            lo[p] = tf[p][i8]
            add('fold c', camera, f'left out tray {p[0]} {p[1]}', f'{fold_c[p]:+.2f}',
                f'band [{folds[p][0]}, {folds[p][1]}]; {edge_c(fold_c[p])}')
        l_iou = float(np.median([lo[p]['iou'] for p in plants]))
        l_rat = float(np.median([lo[p]['ratio'] for p in plants]))
        nedge = sum(1 for p in plants if edge_c(fold_c[p]))
        add('3 left-out', camera, 'fold cutoffs: range', f"{min(fold_c.values()):+.2f} to {max(fold_c.values()):+.2f}",
            f'{nedge} of 9 folds on a grid edge')
        add('3 left-out', camera, 'left-out median IoU', f'{l_iou:.4f}',
            f"range {min(lo[p]['iou'] for p in plants):.4f} to {max(lo[p]['iou'] for p in plants):.4f}; "
            f'change from all 9 {l_iou - a_iou:+.4f}')
        add('3 left-out', camera, 'left-out median ratio', f'{l_rat:.4f}',
            f"range {min(lo[p]['ratio'] for p in plants):.4f} to {max(lo[p]['ratio'] for p in plants):.4f}; "
            f'change from all 9 {100 * (l_rat / a_rat - 1):+.2f}%')
        verdict = 'optimistic' if (a_iou - l_iou > 0.02 or abs(l_rat / a_rat - 1) > 0.03) else 'holds'
        add('rule', camera, 'decision rule (IoU fall > 0.02 or ratio move > 3%)', verdict,
            f'IoU fall {a_iou - l_iou:+.4f}, ratio move {100 * (l_rat / a_rat - 1):+.2f}%')
        for p in plants:
            rows.append(dict(step='per plant', camera=camera, what=f'tray {p[0]} {p[1]}',
                             value=f"all-9 IoU {sc[p]['iou']:.4f} ratio {sc[p]['ratio']:.4f} px {sc[p]['mask_px']}",
                             note=f"left-out IoU {lo[p]['iou']:.4f} ratio {lo[p]['ratio']:.4f}; "
                                  f"no-core px {nocore[p]['mask_px']}"))
        choice.append(dict(camera=camera, low=b9[0], high=b9[1], core_cutoff=c9, edge=edge_c(c9),
                           all9_iou=round(a_iou, 4), all9_ratio=round(a_rat, 4), leftout_iou=round(l_iou, 4),
                           leftout_ratio=round(l_rat, 4), fold_c_low=min(fold_c.values()),
                           fold_c_high=max(fold_c.values()), folds_on_edge=nedge, verdict=verdict))
        with open(f'{TMP}/cores_nine_{camera}.pkl', 'wb') as f:
            pickle.dump({p: grow_mask(mask_a(p, b9), core_index(items[(p[0], p[1], picture)]['rgb']), c9,
                                      items[(p[0], p[1], picture)]['cellmask']) for p in cells}, f, protocol=4)
        LO[camera] = lo
    for path, rr in ((TUNE_CSV, rows), (CHOICE_CSV, choice)):   # written first; the gap lines are appended below
        with open(path, 'w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(rr[0]))
            w.writeheader()
            w.writerows(rr)
    # a left-out plant can read zero (no core pixel above the fold's cutoff): left out of the area gap, and counted
    both = [p for p in plants if LO['rig'][p]['ratio'] > 0 and LO['helios'][p]['ratio'] > 0]
    g = [LO['rig'][p]['ratio'] / LO['helios'][p]['ratio'] - 1 for p in both]
    gi = [LO['rig'][p]['iou'] - LO['helios'][p]['iou'] for p in plants]
    add('gap', 'rig vs helios', 'area rig / Helios - 1, left out, median (range)', f'{100 * np.median(g):+.1f}%',
        f'{100 * min(g):+.1f}% to {100 * max(g):+.1f}%; {len(both)} of 9 plants (the others read zero on a camera: '
        f'{[p for p in plants if p not in both]})')
    add('gap', 'rig vs helios', 'IoU rig - Helios, left out, median (range)', f'{np.median(gi):+.3f}',
        f'{min(gi):+.3f} to {max(gi):+.3f}')
    for path, rr in ((TUNE_CSV, rows), (CHOICE_CSV, choice)):
        with open(path, 'w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(rr[0]))
            w.writeheader()
            w.writerows(rr)
        print('wrote', path)


# ---------------------------------------------------------------- run (steps 2 and 4)

def run_main():
    import all_plants as A
    S = A.S
    ch = {r['camera']: r for r in csv.DictReader(open(CHOICE_CSV))}
    bands = {k: (int(v['low']), int(v['high'])) for k, v in ch.items()}
    cut = {k: float(v['core_cutoff']) for k, v in ch.items()}
    print('bands', bands, 'core cutoffs', cut)
    excl = A.read_exclusions()
    rows, crops = {}, {}
    for kind, stem, jobs in A.pictures():
        print('run', kind, stem, flush=True)
        rgb, ppm, res = A.load(kind, stem, jobs)
        cam = 'rig' if kind == 'rig' else 'helios'
        mask = S.discard_small(H15.band_mask(H15.hue_of(rgb), bands[cam]), S.MIN_BLOB_MM2 * ppm ** 2)
        for key, cells in res.items():
            if len(key) == 4:
                crops[key] = cells
                continue
            date, tray, pic = key
            cells = {k: v for k, v in cells.items() if (date, tray, k) not in excl}
            g = A.grab(rgb, cells, mask)
            for name, gd in g.items():
                idx = core_index(gd['rgb'])
                core = (idx > cut[cam]) & gd['cellmask']
                lab, peak = pieces(gd['mask'], idx)
                m = grow(lab, peak, cut[cam], gd['cellmask'])
                m_sens = grow(lab, peak, SENS_C, gd['cellmask'])   # sensitivity reading, not the pre-set method
                assert not (m & ~gd['mask']).any()
                px0, px = int(gd['mask'].sum()), int(m.sum())
                n_pieces = cv2.connectedComponents(gd['mask'].astype(np.uint8), connectivity=8)[0] - 1
                n_kept = cv2.connectedComponents(m.astype(np.uint8), connectivity=8)[0] - 1
                rows.setdefault((date, tray, name), {})[pic] = dict(
                    px=px, px0=px0, px_sens=int(m_sens.sum()), ppm=ppm, core_px=int(core.sum()), pieces=n_pieces,
                    kept=n_kept,
                    source=os.path.basename(stem))
                crops[key + (name,)] = dict(rgb=gd['rgb'], cellmask=gd['cellmask'], mask15=gd['mask'], mask17=m)
        del rgb, mask
        S._rig.clear()
    old = {(r['date'], int(r['tray']), r['cell']): r for r in csv.DictReader(open(H15.PLANT_CSV))}
    assert set(old) == set(rows), 'plant list differs from 35.15'
    out, n_same, n_chk = [], 0, 0
    for k in sorted(rows):
        o, p = old[k], rows[k]
        for pic in PICS:
            n_chk += 1
            n_same += p[pic]['px0'] == int(o[f'{pic}_px'])
            if p[pic]['px0'] != int(o[f'{pic}_px']):
                print('DIFFERENT from 35.15', k, pic, p[pic]['px0'], o[f'{pic}_px'])
        r = dict(date=k[0], tray=k[1], cell=k[2], tuning_plant=o['tuning_plant'], size_group_3512=o['size_group_3512'])
        for pic in PICS:
            q = p[pic]
            r[f'{pic}_px'] = q['px']
            r[f'{pic}_px_per_mm'] = round(q['ppm'], 4)
            r[f'{pic}_mm2'] = round(q['px'] / q['ppm'] ** 2, 2)
            r[f'{pic}_px_3515_repro'] = q['px0']
            r[f'{pic}_mm2_3515_repro'] = round(q['px0'] / q['ppm'] ** 2, 2)
            r[f'{pic}_mm2_sens_c_m010'] = round(q['px_sens'] / q['ppm'] ** 2, 2)
            r[f'{pic}_core_px'] = q['core_px']
            r[f'{pic}_pieces'] = q['pieces']
            r[f'{pic}_pieces_kept'] = q['kept']
        r.update(hue3515_rig_before_mm2=o['rig_before_mm2'], hue3515_helios_mm2=o['helios_mm2'],
                 hue3515_rig_after_mm2=o['rig_after_mm2'], hue3515_diff_before_pct=o['diff_before_pct'],
                 hue3515_diff_after_pct=o['diff_after_pct'], rule3512_rig_before_mm2=o['old_rig_before_mm2'],
                 rule3512_helios_mm2=o['old_helios_mm2'], rule3512_rig_after_mm2=o['old_rig_after_mm2'],
                 rule3512_diff_before_pct=o['old_diff_before_pct'], rule3512_diff_after_pct=o['old_diff_after_pct'])
        out.append(r)
    print(f'reproduction check, 240 plants x 3 pictures, no-core pixels against hue_all_plants.csv: '
          f'{n_same} of {n_chk} equal')
    with open(PLANT_CSV, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print('wrote', len(out), 'rows')
    with open(f'{TMP}/crops_cores.pkl', 'wb') as f:
        pickle.dump(crops, f, protocol=4)


# ---------------------------------------------------------------- stats (steps 4 to 6)

def loadrows():
    rows = []
    for r in csv.DictReader(open(PLANT_CSV)):
        d = {}
        for k, v in r.items():
            d[k] = v if k in ('date', 'cell') else float(v)
        d['tray'] = int(d['tray'])
        h = d['helios_mm2']
        for p in ('before', 'after'):
            d[f'diff_{p}_pct'] = 100 * (d[f'rig_{p}_mm2'] / h - 1) if h > 0 else float('nan')
            d[f'diff_{p}_mm2'] = d[f'rig_{p}_mm2'] - h
        d['mean_before_mm2'] = (d['rig_before_mm2'] + h) / 2
        hs = d['helios_mm2_sens_c_m010']
        for p in ('before', 'after'):
            d[f'sens_diff_{p}_pct'] = 100 * (d[f'rig_{p}_mm2_sens_c_m010'] / hs - 1) if hs > 0 else float('nan')
        rows.append(d)
    return rows


def summ(vals):
    v = np.asarray([x for x in vals if x == x], float)
    return dict(n=len(v), median=round(float(np.median(v)), 2), low=round(float(v.min()), 2),
                high=round(float(v.max()), 2))


SRC = {'rule3512': lambda p: f'rule3512_diff_{p}_pct', 'hue3515': lambda p: f'hue3515_diff_{p}_pct',
       'cores3517': lambda p: f'diff_{p}_pct',
       'sensitivity_c_m010_not_preset': lambda p: f'sens_diff_{p}_pct'}


def stats_main():
    rows = loadrows()
    res = []

    def put(**kw):
        res.append(kw)

    d6 = [r for r in rows if r['date'] == '2026-11-06']
    d12 = [r for r in rows if r['date'] == '2026-11-12']
    subsets = [('6 Nov', d6), ('12 Nov', d12), ('both dates', rows),
               ('both dates without the 9 tuning plants', [r for r in rows if not r['tuning_plant']]),
               ('the 9 tuning plants', [r for r in rows if r['tuning_plant']])]
    for gi in range(1, 5):
        sub = [r for r in rows if int(r['size_group_3512']) == gi]
        subsets.append((f'size group {gi}', sub))
    for src, key in SRC.items():
        for label, sub in subsets:
            for p in ('before', 'after'):
                put(rule=src, group='difference', subset=label, rig_photo=p, unit='pct', **summ([r[key(p)] for r in sub]))
                if src == 'cores3517':
                    put(rule=src, group='difference', subset=label, rig_photo=p, unit='mm2',
                        **summ([r[f'diff_{p}_mm2'] for r in sub]))
        for p in ('before', 'after'):
            # a plant whose Helios area is zero has no ratio (NaN): left out of every percent median, and counted
            allm = float(np.nanmedian([r[key(p)] for r in rows]))
            for label, sub in (('without the 9 tuning plants', [r for r in rows if not r['tuning_plant']]),
                               ('6 Nov alone', d6)):
                v = [r[key(p)] for r in sub if r[key(p)] == r[key(p)]]
                m = float(np.median(v))
                put(rule=src, group='tuning check', subset=label, rig_photo=p, unit='pct', n=len(v),
                    median=round(m, 2), low=round(allm, 2), high=round(m - allm, 2))
            put(rule=src, group='rig lower than Helios', subset='both dates', rig_photo=p, unit='plants',
                n=sum(1 for r in rows if r[key(p)] == r[key(p)]),
                median=sum(1 for r in rows if r[key(p)] < 0), low='', high='')
            for label, sub in (('6 Nov', d6), ('12 Nov', d12), ('both dates', rows)):
                put(rule=src, group='plants above +25%', subset=label, rig_photo=p, unit='plants', n=len(sub),
                    median=sum(1 for r in sub if r[key(p)] > 25), low='', high='')
    # area removed by the core rule, and cells with no core
    for pic in PICS:
        for label, sub in (('6 Nov', d6), ('12 Nov', d12), ('both dates', rows)):
            rem = [r[f'{pic}_mm2_3515_repro'] - r[f'{pic}_mm2'] for r in sub]
            pct = [100 * (r[f'{pic}_mm2_3515_repro'] - r[f'{pic}_mm2']) / r[f'{pic}_mm2_3515_repro'] for r in sub
                   if r[f'{pic}_mm2_3515_repro'] > 0]
            put(rule='cores3517', group='area removed by the core rule', subset=label, rig_photo=pic, unit='mm2',
                **summ(rem))
            put(rule='cores3517', group='area removed by the core rule', subset=label, rig_photo=pic,
                unit='pct of 35.15 area', **summ(pct))
            put(rule='cores3517', group='cells with no core pixel', subset=label, rig_photo=pic, unit='cells',
                n=len(sub), median=sum(1 for r in sub if r[f'{pic}_core_px'] == 0), low='', high='')
            put(rule='cores3517', group='cells reading zero', subset=label, rig_photo=pic, unit='cells',
                n=len(sub), median=sum(1 for r in sub if r[f'{pic}_px'] == 0), low='', high='')
            put(rule='cores3517', group='pieces of the hue mask, per cell', subset=label, rig_photo=pic, unit='pieces',
                **summ([r[f'{pic}_pieces'] for r in sub]))
            put(rule='cores3517', group='pieces kept, per cell', subset=label, rig_photo=pic, unit='pieces',
                **summ([r[f'{pic}_pieces_kept'] for r in sub]))
    # second size reading: the 35.12 mm2 edges on the mean areas under this rule
    for gi, (lo, hi) in enumerate(H15.EDGES, 1):
        sub = [r for r in rows if lo <= r['mean_before_mm2'] < hi]
        for p in ('before', 'after'):
            if sub:
                put(rule='cores3517', group='size (35.12 mm2 edges on 35.17 areas)', subset=f'group {gi}',
                    rig_photo=p, unit='pct', **summ([r[f'diff_{p}_pct'] for r in sub]))
    for pic in PICS:
        put(rule='cores3517', group='median area', subset='both dates', rig_photo=pic, unit='mm2',
            **summ([r[f'{pic}_mm2'] for r in rows]))
    for label, sub in (('6 Nov', d6), ('12 Nov', d12), ('both dates', rows)):
        for p in ('before', 'after'):
            rz = [r[f'rig_{p}_mm2'] == 0 for r in sub]
            hz = [r['helios_mm2'] == 0 for r in sub]
            for what, n in (('Helios zero, rig not', sum(h and not z for z, h in zip(rz, hz))),
                            ('rig zero, Helios not (reads -100%)', sum(z and not h for z, h in zip(rz, hz))),
                            ('both zero', sum(z and h for z, h in zip(rz, hz))),
                            ('ratio undefined (Helios zero)', sum(hz))):
                put(rule='cores3517', group='zero areas', subset=label, rig_photo=p, unit=what, n=len(sub), median=n,
                    low='', high='')
    with open(RESULT_CSV, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['rule', 'group', 'subset', 'rig_photo', 'unit', 'n', 'median', 'low', 'high'])
        w.writeheader()
        w.writerows(res)
    for r in res:
        print(r)
    for pic in PICS:
        print('no core pixel', pic, [(r['date'], r['tray'], r['cell']) for r in rows if r[f'{pic}_core_px'] == 0])
        print('reads zero', pic, [(r['date'], r['tray'], r['cell']) for r in rows if r[f'{pic}_px'] == 0])
    for p in ('before', 'after'):
        q = np.nanpercentile([r[f'diff_{p}_pct'] for r in rows], [25, 50, 75])
        print('quartiles', p, np.round(q, 1))
        print('above +25%', p, [(r['date'], r['tray'], r['cell'], round(r[f'diff_{p}_pct'], 1)) for r in rows
                                if r[f'diff_{p}_pct'] > 25])


# ---------------------------------------------------------------- sheets (pictures 1 to 3)

SPAN = {'2026-11-06': '6 Nov', '2026-11-12': '12 Nov'}
def pct(v):
    return f'{v:+.0f}%' if v == v else 'no ratio (Helios 0 mm2)'


TRIO = (('rig_before', 'rig before'), ('helios', 'Helios'), ('rig_after', 'rig after'))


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


def sheet_compare(crops, rows, ch, A, S):
    """Picture 1: the 12 plants of Figure 35.15c, 35.15's hue band above, this rule below."""
    old = list(csv.DictReader(open(H15.PLANT_CSV)))
    old.sort(key=lambda r: -abs(float(r['diff_before_pct'])))
    top = [(r['date'], int(r['tray']), r['cell']) for r in old[:12]]
    byk = {(r['date'], r['tray'], r['cell']): r for r in rows}
    font, small, lab = (ImageFont.truetype(A.FONT_B, 21), ImageFont.truetype(A.FONT_R, 16),
                        ImageFont.truetype(A.FONT_B, 17))
    P, GAP = 250, 8
    BW = 3 * P + 2 * GAP
    ROWH = 26 + P + 24
    BH = 30 + 2 * ROWH + 10
    ncol, nrow = 2, 6
    HEAD = 150
    im = Image.new('RGB', (ncol * (BW + 50) + 20, HEAD + nrow * (BH + 20)), 'white')
    d = ImageDraw.Draw(im)
    d.text((10, 6), "35.17 picture 1: the 12 plants of Figure 35.15c (35.15's largest differences), "
                    'before and after the core rule', fill='black', font=font)
    d.text((10, 38), f"Upper row, \"35.15 hue band\": hue from {ch['rig']['low']} to {ch['rig']['high']} degrees on the "
                     f"rig, {ch['helios']['low']} to {ch['helios']['high']} degrees on Helios, blobs under 1 mm2 removed.",
           fill='black', font=small)
    d.text((10, 60), "Lower row, \"35.17 hue band grown from cores\": the same mask, keeping only the pieces that touch "
                     f"a core pixel, (4G-3B-R)/(R+G+B) above {float(ch['rig']['core_cutoff']):+.2f} on the rig, "
                     f"above {float(ch['helios']['core_cutoff']):+.2f} on Helios.", fill='black', font=small)
    d.text((10, 82), 'Red = mask. Darkened = outside the cell opening. Each row of three: rig before, Helios, rig after, '
                     "turned to face alike. Area in mm2 from each camera's own scale.", fill='black', font=small)
    d.text((10, 104), 'The heading of each plant gives rig before / Helios - 1 under each rule.', fill='black', font=small)
    for i, (date, tray, cell) in enumerate(top):
        r = byk[(date, tray, cell)]
        ref = S.axes_of(crops[(date, tray, 'rig_before', 'all')])
        x = 10 + (i % ncol) * (BW + 50)
        y = HEAD + (i // ncol) * (BH + 20)
        d.rectangle((x - 4, y - 4, x + BW + 4, y + BH - 6), outline=(150, 150, 150), width=2)
        d.text((x, y), f"{i + 1}. tray {tray}, cell {cell}, {SPAN[date]}: rig before / Helios "
                       f"{r['hue3515_diff_before_pct']:+.0f}% (35.15), {pct(r['diff_before_pct'])} (35.17)",
               fill='black', font=lab)
        for rr_i, (key, title, sfx) in enumerate((('mask15', '35.15 hue band', '_3515_repro'),
                                                   ('mask17', '35.17 hue band grown from cores', ''))):
            yy = y + 30 + rr_i * ROWH
            d.text((x, yy), title, fill=(0, 0, 0) if rr_i == 0 else (0, 0, 140), font=lab)
            for j, (pic, name) in enumerate(TRIO):
                g = crops[(date, tray, pic, cell)]
                rr, cc = S.axes_of(crops[(date, tray, pic, 'all')])
                k, mirrored = S.turns_to_match(rr, cc, *ref)
                px = x + j * (P + GAP)
                im.paste(Image.fromarray(mask_panel(g, key, k, P, A)), (px, yy + 24))
                d.text((px, yy + 24 + P + 2), f"{name}: {r[f'{pic}_mm2{sfx}']:.0f} mm2" + ('  MIRRORED' if mirrored else ''),
                       fill='black', font=small)
    path = f'{OUTDIR}/compare_3515_worst12.jpg'
    im.save(path, quality=90)
    print('wrote', path, im.size, top)


def sheet_largest(crops, rows, ch, A, S, n_plants=12):
    """Picture 2: the 12 plants with the largest |rig before / Helios - 1| under this rule."""
    rows = sorted(rows, key=lambda r: -abs(r['diff_before_pct']) if r['diff_before_pct'] == r['diff_before_pct'] else 1e9)  # no ratio: last
    top = rows[:n_plants]
    font, small = ImageFont.truetype(A.FONT_B, 19), ImageFont.truetype(A.FONT_R, 16)
    P, GAP, TXT = 270, 8, 46
    BW = 3 * P + 2 * GAP
    ncol = 2
    nrow = (n_plants + ncol - 1) // ncol
    BH = 30 + P + TXT
    im = Image.new('RGB', (ncol * (BW + 40) + 20, 120 + nrow * (BH + 14)), 'white')
    d = ImageDraw.Draw(im)
    d.text((10, 6), 'The 12 plants where the rig before area differs most from the Helios area under the hue band grown '
                    'from cores (rig before / Helios - 1), largest first', fill='black', font=font)
    d.text((10, 34), f"Red = mask: hue from {ch['rig']['low']} to {ch['rig']['high']} degrees on the rig, "
                     f"{ch['helios']['low']} to {ch['helios']['high']} degrees on Helios, blobs under 1 mm2 removed, then only "
                     f"pieces touching a core pixel ((4G-3B-R)/(R+G+B) above {float(ch['rig']['core_cutoff']):+.2f} rig, "
                     f"{float(ch['helios']['core_cutoff']):+.2f} Helios).", fill='black', font=small)
    d.text((10, 58), "Each row of three: rig before, Helios, rig after, turned to face alike. Outside the cell opening "
                     "darkened. Area in mm2 from each camera's own scale.", fill='black', font=small)
    d.text((10, 82), 'Each label also gives the 35.12 and 35.15 differences for the same plant.', fill='black', font=small)
    for i, r in enumerate(top):
        date, tray, cell = r['date'], r['tray'], r['cell']
        ref = S.axes_of(crops[(date, tray, 'rig_before', 'all')])
        x = 10 + (i % ncol) * (BW + 40)
        y = 120 + (i // ncol) * (BH + 14)
        d.text((x, y), f"{i + 1}. tray {tray}, cell {cell}, {SPAN[date]}: rig before / Helios {r['diff_before_pct']:+.0f}%"
                       f" (35.12: {r['rule3512_diff_before_pct']:+.0f}%, 35.15: {r['hue3515_diff_before_pct']:+.0f}%), "
                       f"rig after {pct(r['diff_after_pct'])}", fill='black', font=small)
        for j, (pic, name) in enumerate(TRIO):
            g = crops[(date, tray, pic, cell)]
            rr, cc = S.axes_of(crops[(date, tray, pic, 'all')])
            k, mirrored = S.turns_to_match(rr, cc, *ref)
            px = x + j * (P + GAP)
            im.paste(Image.fromarray(mask_panel(g, 'mask17', k, P, A)), (px, y + 24))
            d.text((px, y + 24 + P + 2), f"{name}: {r[f'{pic}_mm2']:.0f} mm2" + ('  MIRRORED' if mirrored else ''),
                   fill='black', font=small)
    path = f'{OUTDIR}/mask_sheet_largest_differences.jpg'
    im.save(path, quality=90)
    print('wrote', path, im.size)
    print([(r['date'], r['tray'], r['cell'], round(r['diff_before_pct'], 1)) for r in top])


def sheet_nine(ch):
    """Picture 3: the 9 outlined plants and the 20 mm square under this rule, hand outline in yellow."""
    import fitted_function as F
    import score_own_outlines as S
    import colour_spaces as C
    items = F.load_items()
    keep = {cam: pickle.load(open(f'{TMP}/cores_nine_{cam}.pkl', 'rb')) for cam in F.PIC}
    P = S.PANEL
    font, small = ImageFont.truetype(S.FONT_B, 18), ImageFont.truetype(S.FONT_R, 16)
    GAP, TXT = 12, 46
    cells = F.PLANTS + [S.SQUARE]
    HEAD = 100
    ncol = 2   # two cells side by side, each rig then Helios
    nrow = (len(cells) + 1) // 2
    W = GAP + 2 * ncol * (P + GAP) + 30
    im = Image.new('RGB', (W, HEAD + nrow * (P + TXT + GAP)), 'white')
    d = ImageDraw.Draw(im)
    d.text((GAP, 8), '35.17: the 9 outlined plants and the 20 mm square, hue band grown from cores, 12 Nov 2026',
           fill='black', font=ImageFont.truetype(S.FONT_B, 24))
    d.text((GAP, 42), f"Red = mask (rig hue {ch['rig']['low']} to {ch['rig']['high']} degrees, core above "
                      f"{float(ch['rig']['core_cutoff']):+.2f}; Helios hue {ch['helios']['low']} to {ch['helios']['high']} "
                      f"degrees, core above {float(ch['helios']['core_cutoff']):+.2f}). Yellow line = hand outline.",
           fill='black', font=small)
    d.text((GAP, 66), 'Darkened = outside the cell opening. Turned to face alike. Each pair: rig before photo, then Helios.',
           fill='black', font=small)
    for j, c in enumerate(cells):
        y = HEAD + (j // ncol) * (P + TXT + GAP)
        for k, (cam, pic, cname) in enumerate((('rig', 'rig_before', 'rig'), ('helios', 'helios', 'Helios'))):
            it = items[(c[0], c[1], pic)]
            m = keep[cam][c]
            me = F.measures(m, it)
            x = GAP + (j % ncol) * (2 * (P + GAP) + 30) + k * (P + GAP)
            im.paste(Image.fromarray(C.panel_red(it, m)), (x, y))
            d.text((x, y + P + 2), ('20 mm square' if c == S.SQUARE else f'tray {c[0]} {c[1]}') + f', {cname}',
                   fill='black', font=font)
            d.text((x, y + P + 24), f"IoU {me['iou']:.3f}  ratio {me['ratio']:.3f}" + ('  MIRRORED' if it['mirrored'] else ''),
                   fill='black', font=small)
    path = f'{OUTDIR}/mask_sheet_nine_outlined.jpg'
    im.save(path, quality=88)
    print('wrote', path, im.size)


def sheets_main():
    import all_plants as A
    S = A.S
    os.makedirs(OUTDIR, exist_ok=True)
    ch = {r['camera']: r for r in csv.DictReader(open(CHOICE_CSV))}
    rows = loadrows()
    crops = pickle.load(open(f'{TMP}/crops_cores.pkl', 'rb'))
    sheet_compare(crops, rows, ch, A, S)
    sheet_largest(crops, rows, ch, A, S)
    del crops
    sheet_nine(ch)


if __name__ == '__main__':
    {'tune': tune_main, 'run': run_main, 'stats': stats_main, 'sheets': sheets_main}[sys.argv[1]]()
