"""Rule A (35.17's hue band grown from cores, c = -0.10) beside rule B (the app's grow from leaf cores, unchanged),
rig against Helios (issue 589, metrology log 35.18).

Carries out the method of 35.18, written before the run.

Rule A is 35.17's code (cores_hue.py, and through it 35.15's and 35.12's), imported, with the core cutoff fixed at
c = -0.10 on both cameras and 35.15's bands (rig [38, 212], Helios [60, 194]; left out, 35.15's band of each fold).

Rule B is npec_rig.segmentation.grow_from_cores, imported and run with its own constants, one tray box at a time, as
segmentation.grow_trays runs it: inside = the tray outline, tag_corners = every detection of the tray's tag, cells =
the tray's cells with the tag's cell left out (as tray_readings._blue_coverage_cells). No blob is removed. The mask is
then restricted to 35.12's cell opening for the area.
  Rig photos: the tray outlines are 35.12's placement (score_own_outlines.rig_photo: find_outlines + name_trays on the
  draft-decoded quarter-size photo, flat scale from the tray tags) and the cells place_cells on it.
  Helios pictures: the same placement on the Helios picture: detect_tags, find_outlines on the picture reduced 4 times
  (cv2.INTER_AREA, as the PNG has no JPEG draft), recut_short_blocks and name_trays, scale = 35.12's Helios scale (its
  tag); cells by place_cells. If the tray is not found, inside = the outer edge of 35.12's cell openings (recorded).
The Helios PNGs are 8-bit, so no 16-bit division is needed (checked in `run`).

Modes, in order:
  run     Step 1 reproduction checks, then step 3's areas. Rule A against cores_hue.csv's c = -0.10 areas on 240 plants
          x 3 pictures; rule B: grow_trays (the app's call) against this run's tray-by-tray calls, on every photo.
          Writes cores_compare.csv (per plant), cores_compare_trays.csv (rule B per tray and picture) and
          cores_compare_checks.csv; crops for the pictures go to TMP.
  nine    Step 2: the 9 outlined plants and the 20 mm square, both rules, rig before photo and Helios, scored against
          each picture's own hand outline. Writes cores_compare_nine.csv; masks for picture 1 to TMP.
  stats   Steps 3 and 4: cores_compare_results.csv (every median, range and count, for 35.12, 35.15, 35.17 as run,
          rule A and rule B, and the pre-set verdicts).
  sheets  Pictures 1 to 3 (mask sheets). Picture 4 comes from cores_compare_figs.py (system python3).

    PYTHONPATH=<worktree>/src .venv/bin/python experiments/round3-helios/cores_compare.py <mode>
"""
import csv
import os
import pickle
import sys
from collections import Counter

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import cores_hue as C17  # noqa: E402  35.17: core_index, pieces, grow, its CSVs
from npec_rig.calibration import ScaleField  # noqa: E402
from npec_rig.segmentation import grow_from_cores, grow_trays  # noqa: E402  rule B, unchanged
from npec_rig.tags import detect_tags  # noqa: E402
from npec_rig.tray_placement import find_outlines, name_trays, place_cells, recut_short_blocks  # noqa: E402

H15 = C17.H15
HOME = os.path.expanduser('~')
OUTDIR = f'{HOME}/temp.nobackup/scratch/589-camera-comparison/cores-compare'
FIGDIR = os.path.normpath(os.path.join(HERE, '..', '..', 'docs', 'figures', '35.18'))
TMP = f'{HOME}/temp.nobackup/tmp-589/3518'
PLANT_CSV = os.path.join(HERE, 'cores_compare.csv')
TRAY_CSV = os.path.join(HERE, 'cores_compare_trays.csv')
CHECK_CSV = os.path.join(HERE, 'cores_compare_checks.csv')
NINE_CSV = os.path.join(HERE, 'cores_compare_nine.csv')
NINE_SUMMARY_CSV = os.path.join(HERE, 'cores_compare_nine_summary.csv')
RESULT_CSV = os.path.join(HERE, 'cores_compare_results.csv')
C_A = -0.10                     # rule A's core cutoff, both cameras (35.18 method)
PICS = C17.PICS                 # rig_before, helios, rig_after
SMALL_FACTOR = 4                # Helios: picture reduced this many times for find_outlines (the app's FINDER_FACTOR)
NAME_A = 'rule A: hue band grown from cores, c = −0.10'
NAME_B = 'rule B: app grow from leaf cores'

os.makedirs(TMP, exist_ok=True)


# ---------------------------------------------------------------- rule B, one tray box at a time

def box_of(shape, outline):
    """The tray box around `outline`, x0, y0, x1, y1, clipped to the picture (as segmentation.grow_trays)."""
    h, w = shape
    c = np.asarray(outline, dtype=np.float64)
    x0, y0 = np.clip(np.floor(c.min(axis=0)).astype(int), 0, [w, h])
    x1, y1 = np.clip(np.ceil(c.max(axis=0)).astype(int) + 1, 0, [w, h])
    if x1 <= x0 or y1 <= y0:
        return None
    return int(x0), int(y0), int(x1), int(y1)


def inside_of(box, outline):
    x0, y0, x1, y1 = box
    m = np.zeros((y1 - y0, x1 - x0), dtype=np.uint8)
    c = np.asarray(outline, dtype=np.float64)
    cv2.fillPoly(m, [np.round(c - [x0, y0]).astype(np.int32).reshape(-1, 1, 2)], 1)
    return m.astype(bool)


def coverage_cells(p, dets, scale):
    """The tray's cells for blue coverage, the tag's cell left out: tray_readings._blue_coverage_cells."""
    if p.tray_id is None or Counter(t.tag_id for t in dets)[p.tray_id] != 1:
        return []
    tag = next(t for t in dets if t.tag_id == p.tray_id)
    return [c.corners for c in place_cells(p, tag, scale) if c.holds != 'tag']


def trays_of(placements, dets, scale):
    """(tray_id, outline, tag corners, cells) for every placement with an outline, as tray_readings._segment."""
    out = []
    for p in placements:
        if p.outline is None:
            continue
        corners = [t.corners for t in dets if p.tray_id is not None and t.tag_id == p.tray_id]
        out.append(dict(tray_id=p.tray_id, outline=p.outline, tag_corners=corners,
                        cells=coverage_cells(p, dets, scale), placement=p))
    return out


def grow_each(rgb, trays):
    """grow_from_cores per tray box; adds box and the GrownPlant to each tray dict."""
    for t in trays:
        box = box_of(rgb.shape[:2], t['outline'])
        t['box'] = box
        if box is None:
            t['grown'] = None
            continue
        x0, y0, x1, y1 = box
        own = [np.asarray(c, dtype=np.float64) - [x0, y0] for c in t['tag_corners']]
        own_cells = [np.asarray(c, dtype=np.float64) - [x0, y0] for c in t['cells']]
        t['grown'] = grow_from_cores(rgb[y0:y1, x0:x1], inside_of(box, t['outline']), own, cells=own_cells)
    return trays


def full_mask(shape, t):
    m = np.zeros(shape, dtype=bool)
    if t['grown'] is not None:
        x0, y0, x1, y1 = t['box']
        m[y0:y1, x0:x1] = t['grown'].mask
    return m


def check_grow_trays(rgb, trays):
    """The app's call against this run's tray-by-tray calls: masks equal, and every soil level, cutoff, coverage."""
    app, levels = grow_trays(rgb, [(t['outline'], t['tag_corners']) for t in trays], cells=[t['cells'] for t in trays])
    mine = np.zeros(rgb.shape[:2], dtype=bool)
    for t in trays:
        if t['grown'] is not None:
            x0, y0, x1, y1 = t['box']
            mine[y0:y1, x0:x1] |= t['grown'].mask
    same_mask = bool(np.array_equal(app, mine))
    mine_levels = [(None, None, None) if t['grown'] is None else
                   (t['grown'].soil_level, t['grown'].lower_cutoff, t['grown'].blue_coverage) for t in trays]
    return same_mask, levels == mine_levels, int((app != mine).sum()), app


# ---- placement on the two cameras

DETS = {}


def hook_rig_tags(S):
    """Keep every tag detection of each rig photo (score_own_outlines.rig_photo keeps one per ID)."""
    orig = S.detect_tags

    def rec(rgb):
        d = orig(rgb)
        DETS['last'] = d
        return d
    S.detect_tags = rec
    orig_photo = S.rig_photo

    def photo(stem):
        new = stem not in S._rig
        out = orig_photo(stem)
        if new:
            DETS[stem] = DETS['last']
        return out
    S.rig_photo = photo


def rig_trays(S, stem):
    p = S.rig_photo(stem)
    return trays_of(p['placements'], DETS[stem], p['scale']), p


def rig_recut_changes(S, stem):
    """Whether the app's recut_short_blocks (not in 35.12's placement) would change any outline of this photo."""
    from PIL import Image as _I
    p = S.rig_photo(stem)
    path = f'{S.RIGDIR}/{stem}.jpg'
    with _I.open(path) as image:
        width = image.size[0]
        image.draft('RGB', (image.size[0] // S.FINDER_FACTOR, image.size[1] // S.FINDER_FACTOR))
        small = np.asarray(image.convert('RGB'))
    outs = find_outlines(small, p['scale'], width / small.shape[1])
    rec = recut_short_blocks(outs, DETS[stem], small, p['scale'], width / small.shape[1])
    return [o.corners for o in outs] != [o.corners for o in rec]


def helios_trays(rgb, ppm, tray, cells35):
    """The app's placement on one Helios picture, at 35.12's Helios scale. Falls back to the outer edge of 35.12's
    cell openings when the tray is not found and named."""
    dets = detect_tags(rgb)
    scale = ScaleField(_coeffs=(1.0, 0.0, 0.0), _mean_px_per_mm=ppm, residual_std_pct=0.0)
    h, w = rgb.shape[:2]
    small = cv2.resize(rgb, (w // SMALL_FACTOR, h // SMALL_FACTOR), interpolation=cv2.INTER_AREA)
    factor = w / small.shape[1]
    outs = find_outlines(small, scale, factor)
    rec = recut_short_blocks(outs, dets, small, scale, factor)
    placed = name_trays(rec, dets)
    info = dict(tags=[d.tag_id for d in dets], outlines=len(outs), recut_changed=[o.corners for o in outs] !=
                [o.corners for o in rec], edge=[o.edge for o in rec],
                placements=[(p.tray_id, p.found, p.status) for p in placed])
    trays = trays_of(placed, dets, scale)
    mine = [t for t in trays if t['tray_id'] == tray]
    if len(mine) == 1:
        info['path'] = 'app placement (find_outlines, recut_short_blocks, name_trays, place_cells)'
        cells = {c.name: c for c in place_cells(mine[0]['placement'], next(d for d in dets if d.tag_id == tray), scale)}
        d35 = {c.name: c for c in cells35}
        off = [np.linalg.norm(np.subtract(cells[k].centre, d35[k].centre)) / ppm for k in d35]
        info['cell_offset_mm_median'], info['cell_offset_mm_max'] = float(np.median(off)), float(max(off))
        return trays, info
    # fallback written in the method: inside = outer edge of 35.12's cell openings, cells = 35.12's
    pts = np.array([q for c in cells35 for q in c.corners], dtype=np.float32)
    hull = cv2.convexHull(pts).reshape(-1, 2)
    corners = [t.corners for t in dets if t.tag_id == tray]
    info['path'] = 'fallback: outer edge of 35.12 cell openings'
    info['cell_offset_mm_median'] = info['cell_offset_mm_max'] = ''
    return [dict(tray_id=tray, outline=tuple(map(tuple, hull)), tag_corners=corners,
                 cells=[c.corners for c in cells35 if c.name != 'A1'], placement=None)], info


# ---------------------------------------------------------------- run (steps 1 and 3)

def run_main():
    import all_plants as A
    S = A.S
    hook_rig_tags(S)
    import default_formula as D
    bands = {r['camera']: (int(r['low']), int(r['high'])) for r in csv.DictReader(open(H15.BANDS_CSV))}
    print('rule A bands', bands, 'core cutoff', C_A, flush=True)
    # bit depth per channel of the Helios pictures, from the PNG header (IHDR byte 24); PIL's mode reads 'RGB'
    # for 16-bit PNGs too, so it cannot show this. cv2.imread, as in 35.12, assumes 8 bits per channel.
    depth = {}
    for name in D.HELIOS_FILE.values():
        with open(f'{S.HELDIR}/{name}_RGB2_FishEyeCorrected.png', 'rb') as fh:
            head = fh.read(26)
        assert head[:8] == b'\x89PNG\r\n\x1a\n' and head[12:16] == b'IHDR', name
        depth[name] = ('RGB' if head[25] == 2 else f'colour type {head[25]}', head[24])
    excl = A.read_exclusions()
    rows, crops, trays_out, checks = {}, {}, [], []
    for kind, stem, jobs in A.pictures():
        print('run', kind, stem, flush=True)
        rgb, ppm, res = A.load(kind, stem, jobs)
        assert rgb.dtype == np.uint8
        cam = 'rig' if kind == 'rig' else 'helios'
        hue_mask = S.discard_small(H15.band_mask(H15.hue_of(rgb), bands[cam]), S.MIN_BLOB_MM2 * ppm ** 2)
        if kind == 'rig':
            trays, _p = rig_trays(S, stem)
            hinfo = dict(path="35.12's placement (find_outlines, name_trays, place_cells)",
                         recut_changed=rig_recut_changes(S, stem))
        else:
            date, tray, _pic = jobs[0]
            bgr, htag, hc, side, a, b = A.grid(f'{S.HELDIR}/{stem}_RGB2_FishEyeCorrected.png')
            cells35, _o, ppm35 = D.helios_cells(hc, side, a, b)
            assert abs(ppm35 - ppm) < 1e-9
            trays, hinfo = helios_trays(rgb, ppm, tray, cells35)
            del bgr
        grow_each(rgb, trays)
        same_mask, same_levels, n_diff, app_mask = check_grow_trays(rgb, trays)
        checks.append(dict(check='rule B: grow_trays mask = tray-by-tray masks', picture=os.path.basename(stem),
                           trays=len(trays), result='equal' if same_mask else f'DIFFERENT ({n_diff} px)',
                           levels='equal' if same_levels else 'DIFFERENT'))
        print('  rule B check', checks[-1], flush=True)
        named = [t for t in trays if t['tray_id'] is not None]
        by_id = {t['tray_id']: t for t in named}
        assert len(by_id) == len(named), 'two outlines carry one tray ID'
        for key, cells in res.items():
            if len(key) == 4:
                crops[key] = cells
                continue
            date, tray, pic = key
            t = by_id[tray]
            g = t['grown']
            trays_out.append(dict(date=date, tray=tray, picture=pic, source=os.path.basename(stem),
                                  placement=hinfo['path'], recut_would_change=int(hinfo['recut_changed']),
                                  helios_cell_offset_mm_median=('' if hinfo.get('cell_offset_mm_median', '') == ''
                                                                else round(hinfo['cell_offset_mm_median'], 2))
                                  if kind == 'helios' else '',
                                  helios_cell_offset_mm_max=('' if hinfo.get('cell_offset_mm_max', '') == ''
                                                                else round(hinfo['cell_offset_mm_max'], 2))
                                  if kind == 'helios' else '',
                                  soil_level=g.soil_level, lower_cutoff=g.lower_cutoff,
                                  blue_coverage=round(g.blue_coverage, 4), soil_hidden=int(g.soil_hidden),
                                  soil_green=int(g.soil_green), coverage_cells=len(t['cells']),
                                  tag_detections=len(t['tag_corners']),
                                  outline=';'.join(f'{x:.1f},{y:.1f}' for x, y in t['outline'])))
            if kind == 'helios':
                trays_out[-1].update(helios_tags=str(hinfo['tags']), helios_outlines=hinfo['outlines'],
                                     helios_outline_edge=str(hinfo['edge']), helios_mode=depth[stem][0])
            fullB = full_mask(rgb.shape[:2], t)
            cells = {k: v for k, v in cells.items() if (date, tray, k) not in excl}
            gd_all = A.grab(rgb, cells, hue_mask)
            for name, gd in gd_all.items():
                x0, y0, w, h = A.window_of(cells[name][0], rgb.shape)
                mB = fullB[y0:y0 + h, x0:x0 + w] & gd['cellmask']
                mBu = app_mask[y0:y0 + h, x0:x0 + w] & gd['cellmask']
                idx = C17.core_index(gd['rgb'])
                lab, peak = C17.pieces(gd['mask'], idx)
                mA = C17.grow(lab, peak, C_A, gd['cellmask'])
                rows.setdefault((date, tray, name), {})[pic] = dict(
                    px15=int(gd['mask'].sum()), pxA=int(mA.sum()), pxB=int(mB.sum()), pxB_union=int(mBu.sum()),
                    ppm=ppm, source=os.path.basename(stem), lower_cutoff=g.lower_cutoff)
                crops[key + (name,)] = dict(rgb=gd['rgb'], cellmask=gd['cellmask'], mask15=gd['mask'], maskA=mA,
                                            maskB=mB)
            del fullB
        del rgb, hue_mask, app_mask
        S._rig.clear()
    # ---- reproduction check, rule A, against 35.17's sensitivity areas and 35.15's no-core pixels
    old = {(r['date'], int(r['tray']), r['cell']): r for r in csv.DictReader(open(C17.PLANT_CSV))}
    assert set(old) == set(rows), 'plant list differs from 35.17'
    nA = n15 = n = 0
    for k in sorted(rows):
        for pic in PICS:
            q = rows[k][pic]
            n += 1
            okA = round(q['pxA'] / q['ppm'] ** 2, 2) == float(old[k][f'{pic}_mm2_sens_c_m010'])
            ok15 = q['px15'] == int(old[k][f'{pic}_px_3515_repro'])
            nA += okA
            n15 += ok15
            if not (okA and ok15):
                print('DIFFERENT', k, pic, q, old[k][f'{pic}_mm2_sens_c_m010'], old[k][f'{pic}_px_3515_repro'])
    checks.append(dict(check='rule A: area at c = -0.10 = cores_hue.csv sensitivity area', picture='240 plants x 3',
                       trays='', result=f'{nA} of {n} equal', levels=''))
    checks.append(dict(check='rule A: no-core pixels = 35.15 pixels (cores_hue.csv)', picture='240 plants x 3',
                       trays='', result=f'{n15} of {n} equal', levels=''))
    for name, (mode, bits) in sorted(depth.items()):
        checks.append(dict(check='Helios picture bits per channel (PNG header)', picture=name, trays='',
                           result=f'{mode}, {bits}-bit', levels=''))
    with open(CHECK_CSV, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['check', 'picture', 'trays', 'result', 'levels'])
        w.writeheader()
        w.writerows(checks)
    for c in checks:
        print(c)
    okB = all(c['result'] == 'equal' and c['levels'] == 'equal' for c in checks if c['check'].startswith('rule B'))
    if nA != n or n15 != n or not okB:
        sys.exit('reproduction check failed; stopping before any area is written')
    out = []
    for k in sorted(rows):
        o, p = old[k], rows[k]
        r = dict(date=k[0], tray=k[1], cell=k[2], tuning_plant=int(float(o['tuning_plant'])),
                 size_group_3512=int(float(o['size_group_3512'])))
        for pic in PICS:
            q = p[pic]
            r[f'{pic}_px_per_mm'] = round(q['ppm'], 4)
            r[f'{pic}_px_A'] = q['pxA']
            r[f'{pic}_mm2_A'] = round(q['pxA'] / q['ppm'] ** 2, 2)
            r[f'{pic}_px_B'] = q['pxB']
            r[f'{pic}_mm2_B'] = round(q['pxB'] / q['ppm'] ** 2, 2)
            r[f'{pic}_mm2_B_whole_photo_mask'] = round(q['pxB_union'] / q['ppm'] ** 2, 2)
            r[f'{pic}_lower_cutoff_B'] = q['lower_cutoff']
            r[f'{pic}_mm2_3515'] = round(q['px15'] / q['ppm'] ** 2, 2)
            r[f'{pic}_source'] = q['source']
        r.update(cores3517_rig_before_mm2=o['rig_before_mm2'], cores3517_helios_mm2=o['helios_mm2'],
                 cores3517_rig_after_mm2=o['rig_after_mm2'], hue3515_diff_before_pct=o['hue3515_diff_before_pct'],
                 hue3515_diff_after_pct=o['hue3515_diff_after_pct'],
                 rule3512_rig_before_mm2=o['rule3512_rig_before_mm2'], rule3512_helios_mm2=o['rule3512_helios_mm2'],
                 rule3512_rig_after_mm2=o['rule3512_rig_after_mm2'],
                 rule3512_diff_before_pct=o['rule3512_diff_before_pct'],
                 rule3512_diff_after_pct=o['rule3512_diff_after_pct'])
        out.append(r)
    for path, rr in ((PLANT_CSV, out), (TRAY_CSV, trays_out)):
        keys = list(dict.fromkeys(k for x in rr for k in x))
        with open(path, 'w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=keys)
            w.writeheader()
            w.writerows(rr)
        print('wrote', path, len(rr))
    with open(f'{TMP}/crops_compare.pkl', 'wb') as f:
        pickle.dump(crops, f, protocol=4)


# ---------------------------------------------------------------- nine (step 2)

def nine_main():
    import fitted_function as F
    S = F.S
    import default_formula as D
    hook_rig_tags(S)   # all_plants is not imported before load_items: it replaces heldout_cutoff's run_masks hook
    WIN, GRID = {}, {}
    orig_window, orig_grid, orig_build = S.window, S.grid, S.build

    def window(img, x0, y0, w, h):
        if img.ndim == 3 and 'crop' not in WIN:
            WIN['crop'] = (x0, y0, w, h)
        return orig_window(img, x0, y0, w, h)

    def grid(path):
        GRID['last'] = out = orig_grid(path)
        return out
    S.window, S.grid = window, grid
    cache = {}

    def build(tray, cell, picture):
        WIN.clear()
        it = orig_build(tray, cell, picture)
        x0, y0, w, h = WIN['crop']
        if picture == 'helios':
            bgr, htag, hc, side, a, b = GRID['last']
            rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
            cells35, _o, ppm = D.helios_cells(hc, side, a, b)
            ck = ('helios', tray)
            if ck not in cache:
                trays, info = helios_trays(rgb, ppm, tray, cells35)
                cache[ck] = (grow_each(rgb, [t for t in trays if t['tray_id'] == tray])[0], info['path'])
        else:
            stem = it['source'][:-4]
            rgb = S._rig[stem]['rgb']
            ck = (stem, tray)
            if ck not in cache:
                trays, _p = rig_trays(S, stem)
                cache[ck] = (grow_each(rgb, [t for t in trays if t['tray_id'] == tray])[0], "35.12's placement")
        assert np.array_equal(rgb[y0:y0 + h, x0:x0 + w], it['rgb']), 'crop window not found'
        t, path = cache[ck]
        full = np.zeros(rgb.shape[:2], dtype=bool)
        bx0, by0, bx1, by1 = t['box']
        full[by0:by1, bx0:bx1] = t['grown'].mask
        it['maskB'] = full[y0:y0 + h, x0:x0 + w] & it['cellmask']
        it['placement_B'] = path
        it['lower_cutoff_B'] = t['grown'].lower_cutoff
        return it
    S.build = build
    items = F.load_items()
    import all_plants as A
    for (tray, cell, picture), it in items.items():
        if picture == 'rig_before':
            it['run_stem'] = A.rig_stem(tray, '2026-11-12', 'before')
    bands = {r['camera']: (int(r['low']), int(r['high'])) for r in csv.DictReader(open(H15.BANDS_CSV))}
    folds = {}
    for r in csv.DictReader(open(C17.TUNE_CSV)):
        if r['step'] == 'fold band':
            t, c = r['what'].split()[-2:]
            lo, hi = (int(x) for x in r['value'].strip('[]').split(','))
            folds[(r['camera'], (int(t), c))] = (lo, hi)
    curve = {r['camera']: (float(r['value']), float(r['note'].split()[-1])) for r in csv.DictReader(open(C17.TUNE_CSV))
             if r['step'] == 'curve' and r['what'] == 'c -0.10'}
    plants, cells = F.PLANTS, F.PLANTS + [S.SQUARE]
    rows, keep = [], {}
    for camera, picture in F.PIC.items():
        for c in cells:
            it = items[(c[0], c[1], picture)]
            hue = H15.hue_of(it['rgb'])
            idx = C17.core_index(it['rgb'])

            def rule_a(band):
                ma = S.discard_small(H15.band_mask(hue, band), S.MIN_BLOB_MM2 * it['ppm'] ** 2) & it['cellmask']
                return C17.grow_mask(ma, idx, C_A, it['cellmask'])
            mA = rule_a(bands[camera])
            mA_lo = rule_a(folds[(camera, c)]) if c in plants else mA
            sA, sA_lo, sB = F.measures(mA, it), F.measures(mA_lo, it), F.measures(it['maskB'], it)
            rows.append(dict(camera=camera, picture=picture, tray=c[0], cell=c[1], is_square=int(c == S.SQUARE),
                             outline_px=sA['outline_px'],
                             A_band=str(list(bands[camera])), A_px=sA['mask_px'], A_iou=round(sA['iou'], 6),
                             A_ratio=round(sA['ratio'], 6),
                             A_leftout_band=str(list(folds[(camera, c)])) if c in plants else '',
                             A_leftout_px=sA_lo['mask_px'], A_leftout_iou=round(sA_lo['iou'], 6),
                             A_leftout_ratio=round(sA_lo['ratio'], 6),
                             B_px=sB['mask_px'], B_iou=round(sB['iou'], 6), B_ratio=round(sB['ratio'], 6),
                             B_lower_cutoff=it['lower_cutoff_B'], B_placement=it['placement_B'],
                             source=it['source'], run_stem=it.get('run_stem', '')))
            keep[(camera, c)] = dict(rgb=it['rgb'], cellmask=it['cellmask'], outline=it['outline'], k=it['k'],
                                     mirrored=it['mirrored'], maskA=mA, maskB=it['maskB'])
    # cross-check: rule B in the crop window against the 240-plant run's whole-picture count for the same cell
    run = {(r['date'], int(r['tray']), r['cell']): r for r in csv.DictReader(open(PLANT_CSV))}
    lines = []
    for r in rows:
        if r['is_square']:
            continue
        pr = run[('2026-11-12', r['tray'], r['cell'])]
        pic = r['picture']
        lines.append((r['B_px'] == int(pr[f'{pic}_px_B']), r['A_px'] == int(pr[f'{pic}_px_A'])))
    summary = []

    def add(camera, what, value, note=''):
        summary.append(dict(camera=camera, what=what, value=value, note=note))
        print(f'{camera:7s} {what:60s} {value}  {note}', flush=True)
    for camera in F.PIC:
        sub = [r for r in rows if r['camera'] == camera and not r['is_square']]
        sq = next(r for r in rows if r['camera'] == camera and r['is_square'])
        for lab, key in (('rule A all 9', 'A'), ('rule A left out', 'A_leftout'), ('rule B (all 9 = left out)', 'B')):
            iou = [r[f'{key}_iou'] for r in sub]
            rat = [r[f'{key}_ratio'] for r in sub]
            add(camera, f'{lab}: median IoU (range)', f'{np.median(iou):.4f}', f'{min(iou):.4f} to {max(iou):.4f}')
            add(camera, f'{lab}: median ratio (range)', f'{np.median(rat):.4f}', f'{min(rat):.4f} to {max(rat):.4f}')
        add(camera, '20 mm square, rule A: ratio / IoU', f"{sq['A_ratio']:.4f} / {sq['A_iou']:.4f}")
        add(camera, '20 mm square, rule B: ratio / IoU', f"{sq['B_ratio']:.4f} / {sq['B_iou']:.4f}")
        iou_a = float(np.median([r['A_iou'] for r in sub]))
        rat_a = float(np.median([r['A_ratio'] for r in sub]))
        add(camera, "check: rule A all-9 median IoU / ratio = 35.17's curve at c = -0.10",
            f'{iou_a:.5f} / {rat_a:.5f}', f'35.17: {curve[camera][0]:.5f} / {curve[camera][1]:.5f} ' +
            ('same' if (round(iou_a, 5), round(rat_a, 5)) == curve[camera] else 'DIFFERENT'))
    add('both', 'check: crop-window pixels = 240-plant run pixels (rule B, rule A)',
        f'{sum(a for a, _ in lines)} of {len(lines)}, {sum(b for _, b in lines)} of {len(lines)}')
    # left-out gap rig / Helios - 1 on the 9 plants, both rules
    for key in ('A_leftout', 'B'):
        rr = {(r['tray'], r['cell']): r for r in rows if r['camera'] == 'rig' and not r['is_square']}
        hh = {(r['tray'], r['cell']): r for r in rows if r['camera'] == 'helios' and not r['is_square']}
        g = [rr[p][f'{key}_ratio'] / hh[p][f'{key}_ratio'] - 1 for p in rr if hh[p][f'{key}_ratio'] > 0]
        gi = [rr[p][f'{key}_iou'] - hh[p][f'{key}_iou'] for p in rr]
        add('rig vs helios', f'{key}: area (ratio) rig / Helios - 1, median (range)', f'{100 * np.median(g):+.1f}%',
            f'{100 * min(g):+.1f}% to {100 * max(g):+.1f}%, {len(g)} plants')
        add('rig vs helios', f'{key}: IoU rig - Helios, median (range)', f'{np.median(gi):+.3f}',
            f'{min(gi):+.3f} to {max(gi):+.3f}')
    with open(NINE_CSV, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    with open(NINE_SUMMARY_CSV, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(summary[0]))
        w.writeheader()
        w.writerows(summary)
    print('wrote', NINE_CSV, NINE_SUMMARY_CSV)
    with open(f'{TMP}/nine_compare.pkl', 'wb') as f:
        pickle.dump(keep, f, protocol=4)


# ---------------------------------------------------------------- stats (steps 3 and 4)

RULES = ('rule3512', 'hue3515', 'cores3517', 'ruleA', 'ruleB')
RULE_WORDS = {'rule3512': "35.12's rule", 'hue3515': "35.15's hue band", 'cores3517': '35.17 as run',
              'ruleA': 'rule A', 'ruleB': 'rule B'}
D6, D12 = '2026-11-06', '2026-11-12'


def loadrows():
    rows = []
    for r in csv.DictReader(open(PLANT_CSV)):
        d = {}
        for k, v in r.items():
            if k in ('date', 'cell') or k.endswith('_source'):
                d[k] = v
            else:
                d[k] = float(v)
        d['tray'] = int(d['tray'])

        def pct(a, h):
            return 100 * (a / h - 1) if h > 0 else float('nan')
        for p in ('before', 'after'):
            for rule, sfx in (('ruleA', 'A'), ('ruleB', 'B')):
                h = d[f'helios_mm2_{sfx}']
                d[f'{rule}_diff_{p}_pct'] = pct(d[f'rig_{p}_mm2_{sfx}'], h)
                d[f'{rule}_diff_{p}_mm2'] = d[f'rig_{p}_mm2_{sfx}'] - h
            h = d['cores3517_helios_mm2']
            d[f'cores3517_diff_{p}_pct'] = pct(d[f'cores3517_rig_{p}_mm2'], h)
        for rule, sfx in (('ruleA', 'A'), ('ruleB', 'B')):
            d[f'{rule}_mean_before_mm2'] = (d[f'rig_before_mm2_{sfx}'] + d[f'helios_mm2_{sfx}']) / 2
        rows.append(d)
    return rows


def key_of(rule, p):
    return f'{rule}_diff_{p}_pct'


def summ(vals):
    v = np.asarray([x for x in vals if x == x], float)
    if not len(v):
        return dict(n=0, median='', low='', high='')
    return dict(n=len(v), median=round(float(np.median(v)), 2), low=round(float(v.min()), 2),
                high=round(float(v.max()), 2))


def stats_main():
    rows = loadrows()
    res = []

    def put(**kw):
        res.append(kw)
    d6 = [r for r in rows if r['date'] == D6]
    d12 = [r for r in rows if r['date'] == D12]
    dates = (('6 Nov', d6), ('12 Nov', d12), ('both dates', rows))
    subsets = list(dates) + [('both dates without the 9 tuning plants', [r for r in rows if not r['tuning_plant']]),
                             ('the 9 tuning plants', [r for r in rows if r['tuning_plant']])]
    for gi in range(1, 5):
        subsets.append((f'size group {gi}', [r for r in rows if int(r['size_group_3512']) == gi]))
    for rule in RULES:
        for p in ('before', 'after'):
            k = key_of(rule, p)
            for label, sub in subsets:
                put(rule=rule, group='difference', subset=label, rig_photo=p, unit='pct', **summ([r[k] for r in sub]))
                if rule in ('ruleA', 'ruleB'):
                    put(rule=rule, group='difference', subset=label, rig_photo=p, unit='mm2',
                        **summ([r[f'{rule}_diff_{p}_mm2'] for r in sub]))
            for label, sub in dates:
                put(rule=rule, group='median |difference|', subset=label, rig_photo=p, unit='pct',
                    **summ([abs(r[k]) for r in sub]))
                put(rule=rule, group='plants above +25%', subset=label, rig_photo=p, unit='plants', n=len(sub),
                    median=sum(1 for r in sub if r[k] > 25), low='', high='')
                put(rule=rule, group='plants below -25%', subset=label, rig_photo=p, unit='plants', n=len(sub),
                    median=sum(1 for r in sub if r[k] < -25), low='', high='')
                put(rule=rule, group='plants beyond +-25%', subset=label, rig_photo=p, unit='plants', n=len(sub),
                    median=sum(1 for r in sub if abs(r[k]) > 25), low='', high='')
                put(rule=rule, group='rig lower than Helios', subset=label, rig_photo=p, unit='plants',
                    n=sum(1 for r in sub if r[k] == r[k]), median=sum(1 for r in sub if r[k] < 0), low='', high='')
            allm = float(np.nanmedian([r[k] for r in rows]))
            for label, sub in (('without the 9 tuning plants', [r for r in rows if not r['tuning_plant']]),
                               ('6 Nov alone', d6), ('12 Nov alone', d12)):
                v = [r[k] for r in sub if r[k] == r[k]]
                m = float(np.median(v))
                put(rule=rule, group='tuning check', subset=label, rig_photo=p, unit='pct', n=len(v),
                    median=round(m, 2), low=round(allm, 2), high=round(m - allm, 2))
    for rule, sfx in (('ruleA', 'A'), ('ruleB', 'B')):
        for pic in PICS:
            for label, sub in dates:
                put(rule=rule, group='cells reading zero', subset=label, rig_photo=pic, unit='cells', n=len(sub),
                    median=sum(1 for r in sub if r[f'{pic}_px_{sfx}'] == 0), low='', high='')
            put(rule=rule, group='median area', subset='both dates', rig_photo=pic, unit='mm2',
                **summ([r[f'{pic}_mm2_{sfx}'] for r in rows]))
            put(rule=rule, group='area / 35.15 area - 1', subset='both dates', rig_photo=pic, unit='pct',
                **summ([100 * (r[f'{pic}_mm2_{sfx}'] / r[f'{pic}_mm2_3515'] - 1) for r in rows
                        if r[f'{pic}_mm2_3515'] > 0]))
        for label, sub in dates:
            put(rule=rule, group='Helios zero (no ratio)', subset=label, rig_photo='', unit='plants', n=len(sub),
                median=sum(1 for r in sub if r[f'helios_mm2_{sfx}'] == 0), low='', high='')
    # rule B: whole-photo mask (grow_trays, trays OR-ed) against the tray's own mask, cell by cell
    for pic in PICS:
        nd = sum(1 for r in rows if r[f'{pic}_mm2_B'] != r[f'{pic}_mm2_B_whole_photo_mask'])
        put(rule='ruleB', group="cells where the whole-photo mask differs from the tray's own", subset='both dates',
            rig_photo=pic, unit='cells', n=len(rows), median=nd, low='', high='')
        per_tray = {(r['date'], r['tray']): r[f'{pic}_lower_cutoff_B'] for r in rows}
        put(rule='ruleB', group='lower cutoff per tray', subset='both dates', rig_photo=pic, unit='greenness',
            **summ(list(per_tray.values())))
    # second size reading: the 35.12 mm2 edges on each rule's own mean areas
    for rule in ('ruleA', 'ruleB'):
        for gi, (lo, hi) in enumerate(H15.EDGES, 1):
            sub = [r for r in rows if lo <= r[f'{rule}_mean_before_mm2'] < hi]
            for p in ('before', 'after'):
                put(rule=rule, group='size (35.12 mm2 edges on this rule\'s areas)', subset=f'group {gi}',
                    rig_photo=p, unit='pct', **summ([r[key_of(rule, p)] for r in sub]))
    # ---- step 4: pre-set verdicts, rule A against rule B
    nine = [r for r in csv.DictReader(open(NINE_CSV)) if r['is_square'] == '0']
    for camera in ('rig', 'helios'):
        a = float(np.median([float(r['A_leftout_iou']) for r in nine if r['camera'] == camera]))
        b = float(np.median([float(r['B_iou']) for r in nine if r['camera'] == camera]))
        v = 'no difference' if abs(a - b) < 0.02 else ('rule A better' if a > b else 'rule B better')
        put(rule='A vs B', group='verdict: 9 plants, left-out median IoU (step 0.02)', subset=camera, rig_photo='',
            unit='IoU', n=9, median=round(a - b, 4), low=round(a, 4), high=f'{b:.4f}; {v}')
    for p in ('before', 'after'):
        for label, sub in dates:
            for what, fa in (('median', lambda s, rl: abs(float(np.nanmedian([r[key_of(rl, p)] for r in s])))),
                             ('median |difference|',
                              lambda s, rl: float(np.nanmedian([abs(r[key_of(rl, p)]) for r in s])))):
                a, b = fa(sub, 'ruleA'), fa(sub, 'ruleB')
                v = 'no difference' if abs(a - b) < 3 else ('rule A better' if a < b else 'rule B better')
                put(rule='A vs B', group=f'verdict: 240 plants, {what} (|value|, step 3 points)', subset=label,
                    rig_photo=p, unit='points', n=len(sub), median=round(a - b, 2), low=round(a, 2),
                    high=f'{b:.2f}; {v}')
            ca = sum(1 for r in sub if abs(r[key_of('ruleA', p)]) > 25)
            cb = sum(1 for r in sub if abs(r[key_of('ruleB', p)]) > 25)
            v = 'no difference' if abs(ca - cb) < 5 else ('rule A better' if ca < cb else 'rule B better')
            put(rule='A vs B', group='verdict: 240 plants, plants beyond +-25% (step 5 plants)', subset=label,
                rig_photo=p, unit='plants', n=len(sub), median=ca - cb, low=ca, high=f'{cb}; {v}')
    with open(RESULT_CSV, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['rule', 'group', 'subset', 'rig_photo', 'unit', 'n', 'median', 'low', 'high'])
        w.writeheader()
        w.writerows(res)
    for r in res:
        print(r)
    for rule, sfx in (('ruleA', 'A'), ('ruleB', 'B')):
        for pic in PICS:
            for label, sub in dates[:2]:
                print('reads zero', rule, pic, label, [f"{r['tray']} {r['cell']}" for r in sub if r[f'{pic}_px_{sfx}'] == 0])
        for p in ('before', 'after'):
            k = key_of(rule, p)
            print('quartiles', rule, p, np.round(np.nanpercentile([r[k] for r in rows], [25, 50, 75]), 1))
            for label, sub in dates[:2]:
                print('above +25%', rule, p, label, [(r['tray'], r['cell'], round(r[k], 1)) for r in sub if r[k] > 25])
                print('below -25%', rule, p, label, [(r['tray'], r['cell'], round(r[k], 1)) for r in sub if r[k] < -25])
        print('Helios zero', rule, [(r['date'], r['tray'], r['cell']) for r in rows if r[f'helios_mm2_{sfx}'] == 0])


# ---------------------------------------------------------------- sheets (pictures 1 to 3)

SPAN = {D6: '6 Nov', D12: '12 Nov'}
TRIO = (('rig_before', 'rig before'), ('helios', 'Helios'), ('rig_after', 'rig after'))


def pct(v):
    return f'{v:+.0f}%' if v == v else 'no ratio (Helios 0 mm²)'


def save_both(im, name, quality=90):
    for d in (OUTDIR, FIGDIR):
        os.makedirs(d, exist_ok=True)
        im.save(os.path.join(d, name), quality=quality)
    print('wrote', name, im.size)


def sheet_nine():
    """Picture 1: the 9 outlined plants and the 20 mm square, four columns."""
    import score_own_outlines as S
    import colour_spaces as C
    keep = pickle.load(open(f'{TMP}/nine_compare.pkl', 'rb'))
    nine = {(r['camera'], int(r['tray']), r['cell']): r for r in csv.DictReader(open(NINE_CSV))}
    P = S.PANEL
    font, small = ImageFont.truetype(S.FONT_B, 18), ImageFont.truetype(S.FONT_R, 16)
    head = ImageFont.truetype(S.FONT_B, 17)
    GAP, TXT, HEAD, COLH = 14, 50, 104, 66
    cells = sorted({k[1] for k in keep if k[0] == 'rig'}, key=lambda c: (c == S.SQUARE, c))
    cols = (('rig', 'A', 'rig before photo,', NAME_A), ('rig', 'B', 'rig before photo,', NAME_B),
            ('helios', 'A', 'Helios,', NAME_A), ('helios', 'B', 'Helios,', NAME_B))
    W = GAP + 4 * (P + GAP) + 20
    im = Image.new('RGB', (W, HEAD + COLH + len(cells) * (P + TXT + GAP)), 'white')
    d = ImageDraw.Draw(im)
    d.text((GAP, 8), '35.18 picture 1: the 9 outlined plants and the 20 mm square, 12 Nov 2026, rule A and rule B',
           fill='black', font=ImageFont.truetype(S.FONT_B, 24))
    d.text((GAP, 42), 'Red = mask. Yellow line = hand outline drawn on that picture. Darkened = outside the cell opening. '
                      'Turned to face alike.', fill='black', font=small)
    d.text((GAP, 64), 'Rule A: hue 38 to 212 degrees (rig), 60 to 194 (Helios), blobs under 1 mm² removed, pieces '
                      'kept that touch (4G−3B−R)/(R+G+B) > −0.10.', fill='black', font=small)
    d.text((GAP, 84), "Rule B: npec_rig grow_from_cores, unchanged, run on the whole tray. IoU and ratio (mask ÷ "
                      'outline pixels) in each label; rule A at its all-9 band.', fill='black', font=small)
    for k, (cam, rule, l1, l2) in enumerate(cols):
        x = GAP + k * (P + GAP)
        d.text((x, HEAD), l1, fill='black', font=head)
        d.text((x, HEAD + 22), l2 if len(l2) < 36 else l2.replace('grown from cores, ', 'grown from cores,\n'),
               fill=(0, 0, 140), font=ImageFont.truetype(S.FONT_B, 14))
    for j, c in enumerate(cells):
        y = HEAD + COLH + j * (P + TXT + GAP)
        for k, (cam, rule, _l1, _l2) in enumerate(cols):
            g = keep[(cam, c)]
            r = nine[(cam, c[0], c[1])]
            x = GAP + k * (P + GAP)
            it = dict(rgb=g['rgb'], cellmask=g['cellmask'], outline=g['outline'], k=g['k'])
            im.paste(Image.fromarray(C.panel_red(it, g[f'mask{rule}'])), (x, y))
            d.text((x, y + P + 2), ('20 mm square' if c == S.SQUARE else f'tray {c[0]} {c[1]}') +
                   f", {'rig' if cam == 'rig' else 'Helios'}, rule {rule}", fill='black', font=font)
            d.text((x, y + P + 24), f"IoU {float(r[f'{rule}_iou']):.3f}  ratio {float(r[f'{rule}_ratio']):.3f}" +
                   ('  MIRRORED' if g['mirrored'] else ''), fill='black', font=small)
    save_both(im, 'mask_sheet_nine_outlined.jpg', 88)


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


def sheet_compare(crops, rows, A, S):
    """Picture 2: the 12 plants of Figure 35.15c, three rows each: 35.15's hue band, rule A, rule B."""
    old = list(csv.DictReader(open(H15.PLANT_CSV)))
    old.sort(key=lambda r: -abs(float(r['diff_before_pct'])))
    top = [(r['date'], int(r['tray']), r['cell']) for r in old[:12]]
    byk = {(r['date'], r['tray'], r['cell']): r for r in rows}
    font, small, lab = (ImageFont.truetype(A.FONT_B, 21), ImageFont.truetype(A.FONT_R, 16),
                        ImageFont.truetype(A.FONT_B, 17))
    P, GAP = 230, 8
    BW = 3 * P + 2 * GAP
    ROWH = 24 + P + 22
    BH = 30 + 3 * ROWH + 8
    ncol, nrow, HEAD = 2, 6, 150
    im = Image.new('RGB', (ncol * (BW + 50) + 20, HEAD + nrow * (BH + 20)), 'white')
    d = ImageDraw.Draw(im)
    d.text((10, 6), "35.18 picture 2: the 12 plants of Figure 35.15c (35.15's largest differences) under three rules",
           fill='black', font=font)
    d.text((10, 38), 'Top row, "35.15 hue band": hue 38 to 212 degrees on the rig, 60 to 194 on Helios, blobs under '
                     '1 mm² removed.', fill='black', font=small)
    d.text((10, 60), f'Middle row, "{NAME_A}": the same mask, keeping only pieces that touch a pixel with '
                     '(4G−3B−R)/(R+G+B) above −0.10.', fill='black', font=small)
    d.text((10, 82), f'Bottom row, "{NAME_B}": npec_rig grow_from_cores unchanged, run on the whole tray, then '
                     'restricted to the cell opening.', fill='black', font=small)
    d.text((10, 104), 'Red = mask. Darkened = outside the cell opening. Each row: rig before, Helios, rig after, turned '
                      "to face alike. Area in mm² from each camera's own scale. Heading: rig before ÷ Helios "
                      '− 1.', fill='black', font=small)
    for i, (date, tray, cell) in enumerate(top):
        r = byk[(date, tray, cell)]
        ref = S.axes_of(crops[(date, tray, 'rig_before', 'all')])
        x = 10 + (i % ncol) * (BW + 50)
        y = HEAD + (i // ncol) * (BH + 20)
        d.rectangle((x - 4, y - 4, x + BW + 4, y + BH - 6), outline=(150, 150, 150), width=2)
        d.text((x, y), f"{i + 1}. tray {tray}, cell {cell}, {SPAN[date]}: 35.15 {float(r['hue3515_diff_before_pct']):+.0f}%,"
                       f" A {pct(r['ruleA_diff_before_pct'])}, B {pct(r['ruleB_diff_before_pct'])}",
               fill='black', font=lab)
        for rr_i, (key, title, sfx) in enumerate((('mask15', '35.15 hue band', '_3515'), ('maskA', NAME_A, '_A'),
                                                   ('maskB', NAME_B, '_B'))):
            yy = y + 30 + rr_i * ROWH
            d.text((x, yy), title, fill=((0, 0, 0), (0, 0, 140), (120, 0, 90))[rr_i], font=lab)
            for j, (pic, name) in enumerate(TRIO):
                g = crops[(date, tray, pic, cell)]
                rr, cc = S.axes_of(crops[(date, tray, pic, 'all')])
                k, mirrored = S.turns_to_match(rr, cc, *ref)
                px = x + j * (P + GAP)
                im.paste(Image.fromarray(mask_panel(g, key, k, P, A)), (px, yy + 22))
                d.text((px, yy + 22 + P + 1), f"{name}: {r[f'{pic}_mm2{sfx}']:.0f} mm²" +
                       ('  MIRRORED' if mirrored else ''), fill='black', font=small)
    save_both(im, 'compare_3515_worst12.jpg')
    print(top)


def sheet_largest(crops, rows, A, S, rule, n_plants=12):
    """Picture 3: the 12 plants with the largest |rig before / Helios - 1| under one rule."""
    k_ = f'{rule}_diff_before_pct'
    sfx = '_A' if rule == 'ruleA' else '_B'
    rows = sorted(rows, key=lambda r: -abs(r[k_]) if r[k_] == r[k_] else 1e9)
    top = rows[:n_plants]
    font, small = ImageFont.truetype(A.FONT_B, 19), ImageFont.truetype(A.FONT_R, 16)
    P, GAP, TXT = 270, 8, 46
    BW = 3 * P + 2 * GAP
    ncol = 2
    nrow = (n_plants + ncol - 1) // ncol
    BH = 30 + P + TXT
    name = NAME_A if rule == 'ruleA' else NAME_B
    im = Image.new('RGB', (ncol * (BW + 40) + 20, 120 + nrow * (BH + 14)), 'white')
    d = ImageDraw.Draw(im)
    d.text((10, 6), f'35.18 picture 3: the 12 plants where the rig before area differs most from the Helios area, '
                    f'{name}', fill='black', font=font)
    d.text((10, 34), 'Largest |rig before ÷ Helios − 1| first. Red = mask' +
           (': hue band 38 to 212 degrees rig, 60 to 194 Helios, blobs under 1 mm² removed, pieces touching '
            '(4G−3B−R)/(R+G+B) > −0.10.' if rule == 'ruleA' else
            ': npec_rig grow_from_cores unchanged, on the whole tray, then restricted to the cell opening.'),
           fill='black', font=small)
    d.text((10, 58), "Each row of three: rig before, Helios, rig after, turned to face alike. Outside the cell opening "
                     "darkened. Area in mm² from each camera's own scale.", fill='black', font=small)
    other = 'ruleB' if rule == 'ruleA' else 'ruleA'
    d.text((10, 82), f"Each label also gives the 35.15 difference and rule {'B' if rule == 'ruleA' else 'A'}'s for the "
                     'same plant.', fill='black', font=small)
    for i, r in enumerate(top):
        date, tray, cell = r['date'], r['tray'], r['cell']
        ref = S.axes_of(crops[(date, tray, 'rig_before', 'all')])
        x = 10 + (i % ncol) * (BW + 40)
        y = 120 + (i // ncol) * (BH + 14)
        d.text((x, y), f"{i + 1}. tray {tray}, cell {cell}, {SPAN[date]}: rig before / Helios {pct(r[k_])}"
                       f" (35.15: {r['hue3515_diff_before_pct']:+.0f}%, rule {'B' if rule == 'ruleA' else 'A'}: "
                       f"{pct(r[f'{other}_diff_before_pct'])}), rig after {pct(r[f'{rule}_diff_after_pct'])}",
               fill='black', font=small)
        for j, (pic, nm) in enumerate(TRIO):
            g = crops[(date, tray, pic, cell)]
            rr, cc = S.axes_of(crops[(date, tray, pic, 'all')])
            k, mirrored = S.turns_to_match(rr, cc, *ref)
            px = x + j * (P + GAP)
            im.paste(Image.fromarray(mask_panel(g, 'mask' + sfx[1], k, P, A)), (px, y + 24))
            d.text((px, y + 24 + P + 2), f"{nm}: {r[f'{pic}_mm2{sfx}']:.0f} mm²" + ('  MIRRORED' if mirrored else ''),
                   fill='black', font=small)
    save_both(im, f"mask_sheet_largest_differences_rule_{'a' if rule == 'ruleA' else 'b'}.jpg")
    print(rule, [(r['date'], r['tray'], r['cell'], round(r[k_], 1)) for r in top])


def sheets_main():
    import all_plants as A
    S = A.S
    rows = loadrows()
    crops = pickle.load(open(f'{TMP}/crops_compare.pkl', 'rb'))
    sheet_compare(crops, rows, A, S)
    sheet_largest(crops, rows, A, S, 'ruleA')
    sheet_largest(crops, rows, A, S, 'ruleB')
    del crops
    sheet_nine()


if __name__ == '__main__':
    {'run': run_main, 'nine': nine_main, 'stats': stats_main, 'sheets': sheets_main, 'sheet_nine': sheet_nine}[sys.argv[1]]()
