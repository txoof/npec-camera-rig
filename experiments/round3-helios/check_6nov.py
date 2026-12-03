"""The masks checked against the hand outlines of 6 November (issue 589, metrology log 35.19).

Carries out the method of 35.19, written before the run. Nothing is tuned: three fixed rules are scored against
each picture's own hand outline, on the 9 plants and the 20 mm square, rig before photo and Helios FishEyeCorrected.

  rule A    35.18's rule A: 35.15's hue band (rig [38, 212], Helios [60, 194]), blobs under 1 mm2 removed, in the
            cell opening, pieces kept that touch a core pixel (4G - 3B - R) / (R + G + B) > -0.10 (cores_hue.py).
            Made as cores_compare.nine_main makes it (on the crop window).
  rule B    npec_rig.segmentation.grow_from_cores, unchanged, run on the whole tray box as in 35.18
            (cores_compare.rig_trays / helios_trays / grow_each), then restricted to the cell opening.
  rule 3512 35.12's rule: (4G - 3B - R) / (R + G + B) above -0.10 on the rig and +0.03 on Helios, blobs under
            1 mm2 removed on the whole picture (heldout_cutoff.clean_mask, as 35.10's sweep), in the cell opening.

Each picture's crop window, cell opening and outline come from score_own_outlines.build, unchanged; for 6 November
its module tables (manifest, blind key, Helios files, package images, ROI folder) are pointed at the 6 November
set. build() rebuilds each crop and checks it pixel for pixel against the image that was outlined, and rasterises
the ImageJ ROI the same way (score_own_outlines.raster_roi).

Before 6 November is scored, the same code runs on the 12 November set and must give 35.18's all-9 scores for rules
A and B (cores_compare_nine.csv, pixel for pixel) and 35.10's for the 35.12 rule (heldout_cutoff_sweep.csv at -0.10
and +0.03). If not, it stops.

Modes:
  run    reproduction check on 12 November, then 6 November. Writes check_6nov.csv (every plant, picture, rule,
         both dates), check_6nov_checks.csv, check_6nov_results.csv (medians, ranges, step 3, step 4 verdicts),
         and the masks for picture 1 to TMP.
  sheet  Picture 1 (mask sheet of 6 November). Picture 2 comes from check_6nov_figs.py (system python3).

    PYTHONPATH=<worktree>/src .venv/bin/python experiments/round3-helios/check_6nov.py run
"""
import csv
import json
import os
import pickle
import sys
import zipfile

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import fitted_function as F  # noqa: E402  (installs heldout_cutoff's recording hooks on score_own_outlines)
S, H = F.S, F.H
import default_formula as D  # noqa: E402
import cores_compare as CC  # noqa: E402  rule B placement and calls, 35.18
C17, H15 = CC.C17, CC.H15

HOME = os.path.expanduser('~')
OUTDIR = f'{HOME}/temp.nobackup/scratch/589-camera-comparison/check-6nov'
FIGDIR = os.path.normpath(os.path.join(HERE, '..', '..', 'docs', 'figures', '35.19'))
TMP = f'{HOME}/temp.nobackup/tmp-589/3519'
SET6 = os.path.join(HERE, 'outlines_6nov')
PKG6 = f'{HOME}/temp.nobackup/scratch/589-camera-comparison/npec-589-outlines-6nov/images'
ROIS6 = f'{TMP}/rois_6nov'
PLANT_CSV = os.path.join(HERE, 'check_6nov.csv')
CHECK_CSV = os.path.join(HERE, 'check_6nov_checks.csv')
RESULT_CSV = os.path.join(HERE, 'check_6nov_results.csv')
D6, D12 = '2026-11-06', '2026-11-12'
CUT3512 = {'rig': -0.10, 'helios': 0.03}
C_A = CC.C_A
RULES = ('A', 'B', '3512')
RULE_WORDS = {'A': 'rule A', 'B': 'rule B', '3512': "35.12's rule"}
PIC = F.PIC                                        # rig -> rig_before, helios -> helios
PLANTS = F.PLANTS
CELLS = PLANTS + [S.SQUARE]
os.makedirs(TMP, exist_ok=True)

# ---------------------------------------------------------------- the two outline sets

ORIG12 = dict(manifest=S.manifest, before_key=S.before_key, HELIOS_FILE=S.HELIOS_FILE, PKG=S.PKG, ROIS=S.ROIS)


def set6():
    with zipfile.ZipFile(f'{SET6}/returned/rois.zip') as z:
        names = z.namelist()
        assert sorted(names) == [f'plant{i:02d}.roi' for i in range(1, 21)], names
        os.makedirs(ROIS6, exist_ok=True)
        for n in names:
            with open(f'{ROIS6}/{n}', 'wb') as f:
                f.write(z.read(n))
    man = {(m['tray_tag'], m['cell']): m for m in json.load(open(f'{SET6}/manifest.json'))}
    key = {(int(r['tray_tag']), r['cell'], r['camera']): r for r in csv.DictReader(open(f'{SET6}/key.csv'))}
    assert all(r['date'] == D6 for r in key.values())
    hel = {t: D.HELIOS_FILE[(t, D6)] for t in range(1, 8)}
    for t, c in CELLS:
        assert man[(t, c)]['helios_source'] == f'{hel[t]}_RGB2_FishEyeCorrected.png'
        assert man[(t, c)]['rig_capture_id'] == 23610
    return dict(manifest=man, before_key=key, HELIOS_FILE=hel, PKG=PKG6, ROIS=ROIS6)


def use(tables):
    for k, v in tables.items():
        setattr(S, k, v)


# ---------------------------------------------------------------- pictures, outlines and the three masks

GRID = {}
_orig_grid = S.grid


def _rec_grid(path):
    GRID['last'] = out = _orig_grid(path)
    return out


S.grid = _rec_grid
CC.hook_rig_tags(S)


def load(date):
    """Every crop, outline and cell opening of the 10 cells, rig before photo and Helios, with the three masks."""
    use(ORIG12 if date == D12 else set6())
    bands = {r['camera']: (int(r['low']), int(r['high'])) for r in csv.DictReader(open(H15.BANDS_CSV))}
    assert bands == {'rig': (38, 212), 'helios': (60, 194)}, bands
    order = []
    for tray, cell in CELLS:
        order.append((S.manifest[(tray, cell)]['rig_source'], tray, cell, 'rig_before'))
        order.append(('helios' + str(tray), tray, cell, 'helios'))
    items, full_cache, b_cache = {}, {}, {}
    for src, tray, cell, picture in sorted(order):
        print(date, 'building', picture, tray, cell, flush=True)
        it = S.build(tray, cell, picture)
        x0, y0, w, h = H._LAST['win']
        cam = 'helios' if picture == 'helios' else 'rig'
        if picture == 'helios':
            rgb, ppm = H._LAST['full']['rgb'], H._LAST['full']['ppm']
            ck = it['source']
        else:
            stem = it['source'][:-4]
            rgb, ppm = S._rig[stem]['rgb'], S._rig[stem]['ppm']
            ck = stem
        assert np.array_equal(rgb[y0:y0 + h, x0:x0 + w], it['rgb']), 'crop window not found'
        it['ppm'], it['win'], it['camera'], it['date'] = ppm, (x0, y0, w, h), cam, date
        cm = it['cellmask']
        # 35.12's rule, whole picture (35.10's sweep: index_map, discard_small on the whole picture)
        if ck not in full_cache:
            full_cache.clear()
            full_cache[ck] = H.clean_mask(S.index_map(rgb), CUT3512[cam], ppm)
        it['mask3512'] = full_cache[ck][y0:y0 + h, x0:x0 + w] & cm
        # rule A (cores_compare.nine_main)
        hue = H15.hue_of(it['rgb'])
        idx = C17.core_index(it['rgb'])
        ma = S.discard_small(H15.band_mask(hue, bands[cam]), S.MIN_BLOB_MM2 * ppm ** 2) & cm
        it['maskA'] = C17.grow_mask(ma, idx, C_A, cm)
        # rule B (cores_compare.nine_main)
        bk = (ck, tray)
        if bk not in b_cache:
            if picture == 'helios':
                bgr, htag, hc, side, a, b = GRID['last']
                assert htag == tray
                cells35, _o, ppm35 = D.helios_cells(hc, side, a, b)
                assert abs(ppm35 - ppm) < 1e-9
                trays, info = CC.helios_trays(rgb, ppm, tray, cells35)
                b_cache[bk] = (CC.grow_each(rgb, [t for t in trays if t['tray_id'] == tray])[0], info['path'])
            else:
                trays, _p = CC.rig_trays(S, stem)
                b_cache[bk] = (CC.grow_each(rgb, [t for t in trays if t['tray_id'] == tray])[0],
                               "35.12's placement")
        t, path = b_cache[bk]
        bx0, by0, bx1, by1 = t['box']
        fullB = np.zeros(rgb.shape[:2], dtype=bool)
        fullB[by0:by1, bx0:bx1] = t['grown'].mask
        it['maskB'] = fullB[y0:y0 + h, x0:x0 + w] & cm
        it['placement_B'], it['lower_cutoff_B'] = path, t['grown'].lower_cutoff
        del fullB
        it.pop('masks', None)
        items[(tray, cell, picture)] = it
        if picture == 'helios':
            H._LAST.pop('full', None)
            GRID.clear()
    S._rig.clear()
    for tray, cell in CELLS:
        ref_row, ref_col = S.axes_of(items[(tray, cell, 'rig_before')]['centres'])
        for picture in PIC.values():
            it = items[(tray, cell, picture)]
            row, col = S.axes_of(it['centres'])
            it['k'], it['mirrored'] = S.turns_to_match(row, col, ref_row, ref_col)
    return items


def score_rows(items, date):
    rows = []
    for camera, picture in PIC.items():
        for c in CELLS:
            it = items[(c[0], c[1], picture)]
            o_px = int(it['outline'].sum())
            r = dict(date=date, camera=camera, picture=picture, tray=c[0], cell=c[1], is_square=int(c == S.SQUARE),
                     outline_file=it['blind'] + '.roi', outline_px=o_px,
                     outline_px_outside_cell=o_px - int((it['outline'] & it['cellmask']).sum()),
                     key_mm2_per_px=it['mm2_per_px'], outline_mm2_key=round(o_px * it['mm2_per_px'], 2),
                     px_per_mm_3512=it['ppm'], outline_mm2_3512=round(o_px / it['ppm'] ** 2, 2))
            for rule in RULES:
                m = F.measures(it[f'mask{rule}'], it)
                r.update({f'{rule}_px': m['mask_px'], f'{rule}_iou': round(m['iou'], 6),
                          f'{rule}_ratio': round(m['ratio'], 6)})
            r.update(B_lower_cutoff=it['lower_cutoff_B'], B_placement=it['placement_B'], source=it['source'])
            rows.append(r)
    return rows


# ---------------------------------------------------------------- reproduction checks

def check12(rows):
    """12 November: rules A and B against cores_compare_nine.csv, the 35.12 rule against heldout_cutoff_sweep.csv."""
    out = []
    nine = {(r['camera'], int(r['tray']), r['cell']): r for r in csv.DictReader(open(CC.NINE_CSV))}
    sweep = {(r['picture'], int(r['tray']), r['cell'], float(r['cutoff'])): r
             for r in csv.DictReader(open(H.SWEEP_CSV))}
    sq = {(r['pairing'], int(r['tray']), r['cell'], r['picture']): r for r in csv.DictReader(open(S.OUT_CSV))}
    nA = nB = n35 = no = nmm = 0
    for r in rows:
        q = nine[(r['camera'], r['tray'], r['cell'])]
        okA = int(q['A_px']) == r['A_px'] and float(q['A_iou']) == r['A_iou'] and int(q['outline_px']) == r['outline_px']
        okB = int(q['B_px']) == r['B_px'] and float(q['B_iou']) == r['B_iou']
        s = sweep[(r['picture'], r['tray'], r['cell'], CUT3512[r['camera']])]
        ok35 = int(s['mask_px']) == r['3512_px'] and int(s['outline_px']) == r['outline_px'] and \
            abs(float(s['iou']) - r['3512_iou']) < 1e-5
        so = sq[('own_speck', r['tray'], r['cell'], r['picture'])]
        oko = int(so['outline_px']) == r['outline_px']
        okm = abs(float(so['outline_mm2']) - r['outline_mm2_key']) < 0.051
        for ok, what in ((okA, 'A'), (okB, 'B'), (ok35, '3512'), (oko, 'outline'), (okm, 'outline mm2')):
            if not ok:
                print('DIFFERENT', what, r, flush=True)
        nA += okA
        nB += okB
        n35 += ok35
        no += oko
        nmm += okm
    n = len(rows)
    out.append(dict(check='12 Nov: rule A pixels, IoU = cores_compare_nine.csv (35.18)', result=f'{nA} of {n} equal'))
    out.append(dict(check='12 Nov: rule B pixels, IoU = cores_compare_nine.csv (35.18)', result=f'{nB} of {n} equal'))
    out.append(dict(check="12 Nov: 35.12 rule at -0.10 / +0.03 pixels, IoU = heldout_cutoff_sweep.csv (35.10)",
                    result=f'{n35} of {n} equal'))
    out.append(dict(check='12 Nov: outline pixels = score_own_outlines.csv (35.9)', result=f'{no} of {n} equal'))
    out.append(dict(check='12 Nov: outline mm2 (key scale) = score_own_outlines.csv outline_mm2 (to 0.05)',
                    result=f'{nmm} of {n} equal'))
    # the all-9 medians as reported
    ref = {('rig', 'A'): ('0.89054', '0.94161'), ('helios', 'A'): ('0.94160', '0.98379'),
           ('rig', 'B'): ('0.7809', '0.7897'), ('helios', 'B'): ('0.8511', '0.9078'),
           ('rig', '3512'): ('0.867', '0.936'), ('helios', '3512'): ('0.916', '1.021')}
    for (camera, rule), (ri, rr) in ref.items():
        sub = [r for r in rows if r['camera'] == camera and not r['is_square']]
        mi = float(np.median([r[f'{rule}_iou'] for r in sub]))
        mr = float(np.median([r[f'{rule}_ratio'] for r in sub]))
        nd = len(ri.split('.')[1])
        same = f'{mi:.{nd}f}' == ri and f'{mr:.{nd}f}' == rr
        out.append(dict(check=f'12 Nov: {camera} {RULE_WORDS[rule]} all-9 median IoU / ratio', result=(
            f'{mi:.{nd}f} / {mr:.{nd}f} against reported {ri} / {rr}: ' + ('same' if same else 'DIFFERENT'))))
    return out


def check6(rows):
    """6 November: the crop-window pixels against the 240-plant run's whole-picture counts for the same cells
    (cores_compare.csv: rules A and B in pixels, 35.12's rule in mm2 at 35.12's scale)."""
    run = {(r['date'], int(r['tray']), r['cell']): r for r in csv.DictReader(open(CC.PLANT_CSV))}
    n = nA = nB = n35 = 0
    for r in rows:
        if r['is_square']:
            continue
        q = run[(D6, r['tray'], r['cell'])]
        p = r['picture']
        n += 1
        nA += int(q[f'{p}_px_A']) == r['A_px']
        nB += int(q[f'{p}_px_B']) == r['B_px']
        mm = round(r['3512_px'] / r['px_per_mm_3512'] ** 2, 2)
        n35 += abs(float(q[f'rule3512_{p}_mm2']) - mm) < 0.011
        if int(q[f'{p}_px_A']) != r['A_px'] or int(q[f'{p}_px_B']) != r['B_px']:
            print('6 Nov crop vs 240 run DIFFERENT', r['camera'], r['tray'], r['cell'], q[f'{p}_px_A'], r['A_px'],
                  q[f'{p}_px_B'], r['B_px'], flush=True)
    return [dict(check='6 Nov: crop-window pixels = 240-plant run (cores_compare.csv), rule A', result=f'{nA} of {n} equal'),
            dict(check='6 Nov: crop-window pixels = 240-plant run (cores_compare.csv), rule B', result=f'{nB} of {n} equal'),
            dict(check="6 Nov: crop-window area = 240-plant run (cores_compare.csv), 35.12's rule, mm2 to 0.01",
                 result=f'{n35} of {n} equal')]


# ---------------------------------------------------------------- results

def med_range(v):
    v = np.asarray(v, float)
    return float(np.median(v)), float(v.min()), float(v.max())


def results(rows):
    res = []

    def put(group, what, date='', camera='', rule='', median='', low='', high='', note=''):
        res.append(dict(group=group, what=what, date=date, camera=camera, rule=rule,
                        median=median if median == '' else round(median, 6), low=low if low == '' else round(low, 6),
                        high=high if high == '' else round(high, 6), note=note))
    by = {(r['date'], r['camera'], r['tray'], r['cell']): r for r in rows}
    meds = {}
    for date in (D6, D12):
        for camera in PIC:
            sub = [by[(date, camera, t, c)] for t, c in PLANTS]
            sq = by[(date, camera, *S.SQUARE)]
            for rule in RULES:
                for m in ('iou', 'ratio'):
                    md, lo, hi = med_range([r[f'{rule}_{m}'] for r in sub])
                    meds[(date, camera, rule, m)] = md
                    put('step 2: 9 plants', f'median {m}', date, camera, rule, md, lo, hi)
                put('step 2: 20 mm square', 'ratio / IoU', date, camera, rule, sq[f'{rule}_ratio'], note=f"IoU {sq[f'{rule}_iou']}")
            md, lo, hi = med_range([r['outline_mm2_key'] for r in sub])
            put('outline area, mm2 (key scale)', '9 plants', date, camera, '', md, lo, hi)
            put('outline area, mm2 (key scale)', '20 mm square', date, camera, '', sq['outline_mm2_key'])
            md, lo, hi = med_range([r['outline_mm2_3512'] for r in sub])
            put("outline area, mm2 (35.12's scale)", '9 plants', date, camera, '', md, lo, hi)
            put("outline area, mm2 (35.12's scale)", '20 mm square', date, camera, '', sq['outline_mm2_3512'])
    # step 3
    gaps = {}
    for date in (D6, D12):
        for rule in RULES:
            g = [by[(date, 'rig', t, c)][f'{rule}_ratio'] / by[(date, 'helios', t, c)][f'{rule}_ratio'] - 1
                 for t, c in PLANTS]
            md, lo, hi = med_range(g)
            gaps[(date, rule)] = md
            put('step 3: (rig ratio / Helios ratio) - 1', '9 plants', date, '', rule, md, lo, hi)
            a = [by[(date, 'rig', t, c)][f'{rule}_px'] * by[(date, 'rig', t, c)]['key_mm2_per_px'] /
                 (by[(date, 'helios', t, c)][f'{rule}_px'] * by[(date, 'helios', t, c)]['key_mm2_per_px']) - 1
                 for t, c in PLANTS]
            md, lo, hi = med_range(a)
            put('mask area rig / Helios - 1 (key scales), not pre-set', '9 plants', date, '', rule, md, lo, hi)
            a = [by[(date, 'rig', t, c)][f'{rule}_px'] / by[(date, 'rig', t, c)]['px_per_mm_3512'] ** 2 /
                 (by[(date, 'helios', t, c)][f'{rule}_px'] / by[(date, 'helios', t, c)]['px_per_mm_3512'] ** 2) - 1
                 for t, c in PLANTS]
            md, lo, hi = med_range(a)
            put("mask area rig / Helios - 1 (35.12's scales), not pre-set", '9 plants', date, '', rule, md, lo, hi)
        for sc in ('key', '3512'):
            o = [by[(date, 'rig', t, c)][f'outline_mm2_{sc}'] / by[(date, 'helios', t, c)][f'outline_mm2_{sc}'] - 1
                 for t, c in PLANTS]
            md, lo, hi = med_range(o)
            put(f'step 3: outline rig / Helios - 1 ({"key" if sc == "key" else "35.12"} scales)', '9 plants', date, '',
                '', md, lo, hi, note='pre-set' if sc == 'key' else 'not pre-set')
            s = by[(date, 'rig', *S.SQUARE)][f'outline_mm2_{sc}'] / by[(date, 'helios', *S.SQUARE)][f'outline_mm2_{sc}'] - 1
            put(f'step 3: outline rig / Helios - 1 ({"key" if sc == "key" else "35.12"} scales)', '20 mm square', date,
                '', '', s)
    # step 4, rule A, pre-set
    for camera in PIC:
        r6, r12 = meds[(D6, camera, 'A', 'ratio')], meds[(D12, camera, 'A', 'ratio')]
        i6, i12 = meds[(D6, camera, 'A', 'iou')], meds[(D12, camera, 'A', 'iou')]
        rel = r6 / r12 - 1
        di = i6 - i12
        same = abs(rel) <= 0.03 and abs(di) <= 0.02
        if same:
            v = 'the same on both dates'
        else:
            parts = []
            if abs(rel) > 0.03:
                parts.append(f"ratio {'higher' if rel > 0 else 'lower'} on 6 Nov by {100 * rel:+.1f}%")
            if abs(di) > 0.02:
                parts.append(f"IoU {'higher' if di > 0 else 'lower'} on 6 Nov by {di:+.3f}")
            v = 'different: ' + '; '.join(parts)
        put('step 4 verdict, rule A: mask error per camera', '6 Nov median ratio / 12 Nov - 1 (within 3%); '
            'IoU 6 Nov - 12 Nov (within 0.02)', '', camera, 'A', rel, di, '', note=v)
    d = gaps[(D6, 'A')] - gaps[(D12, 'A')]
    if d >= 0.03:
        v = 'mask error (6 Nov mask gap higher by 3 points or more, the direction that makes 6 Nov read closer)'
    elif d <= -0.03:
        v = 'not mask error (differs by 3 points or more, but in the direction that would make 6 Nov read further from Helios)'
    else:
        v = 'not mask error (less than 3 points)'
    put('step 4 verdict, rule A: date difference', 'median (rig ratio / Helios ratio - 1), 6 Nov minus 12 Nov', '', '',
        'A', d, gaps[(D6, 'A')], gaps[(D12, 'A')], note=v)
    with open(RESULT_CSV, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(res[0]))
        w.writeheader()
        w.writerows(res)
    for r in res:
        print(r)


# ---------------------------------------------------------------- run

def run_main():
    checks = []
    items12 = load(D12)
    rows12 = score_rows(items12, D12)
    del items12
    checks += check12(rows12)
    for c in checks:
        print(c, flush=True)
    def passed(res):
        if res.endswith(': same'):
            return True
        if res.endswith(' equal') and ' of ' in res:
            a, b = res[:-len(' equal')].split(' of ')
            return a == b
        return False
    bad = [c for c in checks if not passed(c['result'])]
    if bad:
        with open(CHECK_CSV, 'w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=['check', 'result'])
            w.writeheader()
            w.writerows(checks)
        sys.exit(f'reproduction check failed on 12 November: {bad}; stopping before 6 November is scored')
    items6 = load(D6)
    rows6 = score_rows(items6, D6)
    checks += check6(rows6)
    with open(CHECK_CSV, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['check', 'result'])
        w.writeheader()
        w.writerows(checks)
    for c in checks:
        print(c, flush=True)
    rows = rows6 + rows12
    with open(PLANT_CSV, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print('wrote', PLANT_CSV, len(rows))
    keep = {(it['camera'], k[0], k[1]): dict(rgb=it['rgb'], cellmask=it['cellmask'], outline=it['outline'], k=it['k'],
                                             mirrored=it['mirrored'], maskA=it['maskA'], maskB=it['maskB'],
                                             mask3512=it['mask3512'])
            for k, it in items6.items()}
    with open(f'{TMP}/nine_6nov.pkl', 'wb') as f:
        pickle.dump(keep, f, protocol=4)
    results(rows)


# ---------------------------------------------------------------- sheet (picture 1)

def save_both(im, name, quality=88):
    for d in (OUTDIR, FIGDIR):
        os.makedirs(d, exist_ok=True)
        im.save(os.path.join(d, name), quality=quality)
    print('wrote', name, im.size)


def sheet_main():
    import colour_spaces as C
    keep = pickle.load(open(f'{TMP}/nine_6nov.pkl', 'rb'))
    rows = {(r['camera'], int(r['tray']), r['cell']): r for r in csv.DictReader(open(PLANT_CSV)) if r['date'] == D6}
    P = S.PANEL
    font, small = ImageFont.truetype(S.FONT_B, 18), ImageFont.truetype(S.FONT_R, 16)
    head = ImageFont.truetype(S.FONT_B, 17)
    GAP, TXT, HEAD, COLH = 14, 50, 126, 66
    cells = sorted(CELLS, key=lambda c: (c == S.SQUARE, c))
    cols = (('rig', 'A', 'rig before photo,', CC.NAME_A), ('rig', 'B', 'rig before photo,', CC.NAME_B),
            ('helios', 'A', 'Helios,', CC.NAME_A), ('helios', 'B', 'Helios,', CC.NAME_B))
    W = GAP + 4 * (P + GAP) + 20
    im = Image.new('RGB', (W, HEAD + COLH + len(cells) * (P + TXT + GAP)), 'white')
    d = ImageDraw.Draw(im)
    d.text((GAP, 8), '35.19 picture 1: the 9 outlined plants and the 20 mm square, 6 Nov 2026, rule A and rule B',
           fill='black', font=ImageFont.truetype(S.FONT_B, 24))
    d.text((GAP, 42), 'Red = mask. Yellow line = hand outline drawn on that picture (3 December 2026). Darkened = '
                      'outside the cell opening. Turned to face alike.', fill='black', font=small)
    d.text((GAP, 64), 'Rule A: hue 38 to 212 degrees (rig), 60 to 194 (Helios), blobs under 1 mm² removed, pieces '
                      'kept that touch (4G−3B−R)/(R+G+B) > −0.10.', fill='black', font=small)
    d.text((GAP, 86), 'Rule B: npec_rig grow_from_cores, unchanged, run on the whole tray. Both rules fixed in 35.18, '
                      'nothing tuned on these plants.', fill='black', font=small)
    d.text((GAP, 106), 'IoU and ratio (mask ÷ outline pixels) in each label.', fill='black', font=small)
    for k, (cam, rule, l1, l2) in enumerate(cols):
        x = GAP + k * (P + GAP)
        d.text((x, HEAD), l1, fill='black', font=head)
        d.text((x, HEAD + 22), l2 if len(l2) < 36 else l2.replace('grown from cores, ', 'grown from cores,\n'),
               fill=(0, 0, 140), font=ImageFont.truetype(S.FONT_B, 14))
    for j, c in enumerate(cells):
        y = HEAD + COLH + j * (P + TXT + GAP)
        for k, (cam, rule, _l1, _l2) in enumerate(cols):
            g = keep[(cam, c[0], c[1])]
            r = rows[(cam, c[0], c[1])]
            x = GAP + k * (P + GAP)
            it = dict(rgb=g['rgb'], cellmask=g['cellmask'], outline=g['outline'], k=g['k'])
            im.paste(Image.fromarray(C.panel_red(it, g[f'mask{rule}'])), (x, y))
            d.text((x, y + P + 2), ('20 mm square' if c == S.SQUARE else f'tray {c[0]} {c[1]}') +
                   f", {'rig' if cam == 'rig' else 'Helios'}, rule {rule}", fill='black', font=font)
            d.text((x, y + P + 24), f"IoU {float(r[f'{rule}_iou']):.3f}  ratio {float(r[f'{rule}_ratio']):.3f}" +
                   ('  MIRRORED' if g['mirrored'] else ''), fill='black', font=small)
    save_both(im, 'mask_sheet_nine_outlined_6nov.jpg')


if __name__ == '__main__':
    {'run': run_main, 'sheet': sheet_main}[sys.argv[1]]()
