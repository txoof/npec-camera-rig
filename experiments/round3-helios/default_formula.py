"""Helios's own default plant/background rule, run on both cameras (#589, the mirror of 35.3).

Helios's default rule for "Potato Plants v001" (Aaron, issue #589, 2026-11-30): 4*G - 3*B - R,
threshold 0.1. Not hand-tuned per experiment -- the default Wout's scan used. The same class of
tool as the rig's own excess-green index (segmentation.EXG_MIN, 2G-R-B), different weights.

Normalisation is assumed, not confirmed: a threshold of 0.1 only makes sense on a fractional
index (channels divided by their sum, as the rig's own ExG is), not raw 0-255 counts. This is a
decision, not a measurement, and is named as one in the write-up.

Run on four image sets, not one: the rig's own "before" and "after" photos bracketing each scan
(bracket.json), and Helios's own raw and distortion-corrected image (_Original / _FishEyeCorrected).
This is a camera-setup comparison, not a method-transfer attempt: the question is whether the one
rule behaves consistently across what each camera/correction step hands it, scored against the
hand outlines of 35.2.

    python default_formula.py rig.db calib.json rigphotos/ helios/ bracket.json out.csv
"""
import csv
import json
import pathlib
import sqlite3
import sys
import os

from datetime import datetime, timedelta, timezone

import numpy as np
import cv2

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from npec_rig.calibration import scale_field_from_dict
from npec_rig.tray_placement import Cell
from helios_grid import grid, TAG_MM, PITCH_SIDES

# Dutch local time is UTC+1 from the last Sunday of October (25 Oct 2026) to the last Sunday of
# March -- both scan dates here (6 and 12 Nov 2026) fall in that window (CLAUDE.md, Facts).
LOCAL_UTC_OFFSET = timedelta(hours=1)


def nearest_role(tray_tag, date, pairs, brackets):
    """Which rig photo -- 'before' or 'after' -- is closer in time to the actual Helios scan of
    this tray on this date, not just whichever the hand outline happened to be drawn from
    (Aaron, 2026-11-30: "use the photos as close as possible to when the trays went through
    Helios"). Returns (role, seconds_before, seconds_after)."""
    pair = next(p for p in pairs if p['tag'] == tray_tag and p['scan_local'].startswith(date))
    scan_utc = datetime.fromisoformat(pair['scan_local']) - LOCAL_UTC_OFFSET
    scan_utc = scan_utc.replace(tzinfo=timezone.utc)
    b = next(x for x in brackets if x['tray_tag'] == tray_tag and x['date'] == date)
    before_dt = datetime.fromisoformat(b['before_at'])
    after_dt = datetime.fromisoformat(b['after_at'])
    sec_before = abs((scan_utc - before_dt).total_seconds())
    sec_after = abs((scan_utc - after_dt).total_seconds())
    return ('before' if sec_before <= sec_after else 'after', sec_before, sec_after)

DB = CALDIR = RIGDIR = HELDIR = BRACKET = OUT = ''
if len(sys.argv) >= 7:
    DB, CALDIR, RIGDIR, HELDIR, BRACKET, OUT = sys.argv[1:7]

COLS, ROWS = 'ABCD', '12345'
CELL_OPENING_MM = 59.5
LIP_MM = (CELL_OPENING_MM / 2 + 5.2, CELL_OPENING_MM / 2 + 2.9)
THRESHOLD = 0.1
METHOD = f'helios default (4G-3B-R, {THRESHOLD:g})'

HELIOS_FILE = {
 (1, '2026-11-06'): '138_1_2026-11-06_10-49-49_PS_Tray_2688', (1, '2026-11-12'): '138_2_2026-11-12_11-34-14_PS_Tray_2688',
 (2, '2026-11-06'): '138_1_2026-11-06_10-50-27_PS_Tray_2689', (2, '2026-11-12'): '138_2_2026-11-12_11-31-38_PS_Tray_2689',
 (3, '2026-11-06'): '138_1_2026-11-06_10-52-15_PS_Tray_2690', (3, '2026-11-12'): '138_2_2026-11-12_11-36-34_PS_Tray_2690',
 (4, '2026-11-06'): '138_1_2026-11-06_11-10-14_PS_Tray_2691', (4, '2026-11-12'): '138_2_2026-11-12_11-35-26_PS_Tray_2691',
 (5, '2026-11-06'): '138_1_2026-11-06_10-54-48_PS_Tray_2692', (5, '2026-11-12'): '138_2_2026-11-12_11-29-50_PS_Tray_2692',
 (6, '2026-11-06'): '138_1_2026-11-06_10-56-05_PS_Tray_2693', (6, '2026-11-12'): '138_2_2026-11-12_11-29-11_PS_Tray_2693',
 (7, '2026-11-06'): '138_1_2026-11-06_11-11-26_PS_Tray_2694', (7, '2026-11-12'): '138_2_2026-11-12_11-40-10_PS_Tray_2694',
}


class FlatScale:
    """Helios: one scale over the picture, from the tray tag (camera_compare.py)."""
    def __init__(self, px_per_mm):
        self._s = float(px_per_mm)

    def px_per_mm(self, x=0.0, y=0.0):
        return self._s

    def mm_per_px(self, x=0.0, y=0.0):
        return 1.0 / self._s


def tags_in(img, params_fn):
    det = cv2.aruco.ArucoDetector(
        cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_APRILTAG_36h11), params_fn())
    corners, ids, _ = det.detectMarkers(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY))
    return {int(i): c.reshape(4, 2) for i, c in zip(ids.flatten(), corners)} if ids is not None else {}


def _tray_params():
    from npec_rig import tags as _t
    return _t._tray_detector_parameters()


def twin_of(stem):
    """The calibration the app actually used for a photo under `stem` (camera_compare.py)."""
    twins = []
    for f in sorted(pathlib.Path(CALDIR).glob('*.json')):
        if f.name == 'current.json':
            continue
        try:
            d = json.loads(f.read_text())
        except ValueError:
            continue
        if d.get('rebuilt_from') == stem:
            twins.append(f)
    return twins[-1] if twins else pathlib.Path(CALDIR) / f'{stem}.json'


_CLOSE_KERNEL = np.ones((5, 5), np.uint8)


def fill_holes(mask):
    """A naive hole filler: a small morphological closing, for gaps "just a few px each"
    (Aaron, 2026-11-30). Not border-seeded flood fill -- tried first, and abandoned: the raw
    formula is unstable on very dark pixels (dividing by R+G+B near zero), so a rig photo's
    corner (outside the lit tray area) can itself read as "plant" by chance, leaving the flood
    fill no background to anchor to and filling the *entire* photo. A 5x5 closing is local and
    cannot cascade that way; the kernel size is a decision, not a measurement."""
    return cv2.morphologyEx(mask.astype(np.uint8), cv2.MORPH_CLOSE, _CLOSE_KERNEL).astype(bool)


def default_formula_mask(rgb):
    """4G-3B-R > 0.1, each channel normalised by R+G+B (assumed; see module docstring), with
    small enclosed holes filled."""
    mask = np.empty(rgb.shape[:2], dtype=bool)
    for top in range(0, rgb.shape[0], 512):
        r, g, b = (rgb[top:top + 512, :, i].astype(np.float32) for i in range(3))
        total = r + g + b + 1e-6
        idx = (4 * g - 3 * b - r) / total
        mask[top:top + 512] = idx > THRESHOLD
    return fill_holes(mask)


def helios_cells(hcells, side, a, b):
    """Cell objects for one Helios tray photo, from its grid (camera_compare.py)."""
    px_per_mm = side / TAG_MM
    cells = []
    for col in COLS:
        for row in ROWS:
            cx, cy = hcells[col + row]
            half = (CELL_OPENING_MM / 2) * px_per_mm
            corners = tuple((cx + sx * half * a[0] + sy * half * b[0],
                             cy + sx * half * a[1] + sy * half * b[1])
                            for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)))
            cells.append(Cell(col + row, (cx, cy), corners, 'tag' if col + row == 'A1' else 'plant'))
    o = np.asarray(hcells['A1'], dtype=np.float64)
    ex, ey = np.asarray(a, dtype=np.float64), np.asarray(b, dtype=np.float64)
    step = PITCH_SIDES * side
    far = o + ex * (4 * step) + ey * (3 * step)
    lx, ly = LIP_MM[0] * px_per_mm, LIP_MM[1] * px_per_mm
    outline = [tuple(o - ex * lx - ey * ly), tuple(far + ex * lx - ey * ly),
               tuple(far + ex * lx + ey * ly), tuple(o - ex * lx + ey * ly)]
    return cells, outline, px_per_mm


def main():
    c0 = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
    stems = {r[0] for r in c0.execute(
        'select distinct calibration from capture where experiment_id=18 and calibration is not null')}
    assert len(stems) == 1, stems
    path = twin_of(next(iter(stems)))
    print(f'calibration: {path.name} (the twin the app used)', flush=True)
    calib = json.loads(path.read_text())
    rig_scale = scale_field_from_dict(calib['scale_field'])
    c = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
    brackets = json.load(open(BRACKET))
    rows = []

    # ---- the rig, before and after, one photo at a time
    want = {}
    for b in brackets:
        for role in ('before', 'after'):
            want.setdefault((b[f'{role}_id'], b[f'{role}_path']), []).append((b['tray_tag'], b['date'], role))
    for (cid, path_), jobs in sorted(want.items()):
        stem = path_.split('stills/')[1].replace('/', '_')
        bgr = cv2.imread(f'{RIGDIR}/{stem}.jpg')
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        mask = default_formula_mask(rgb)
        print(f'rig capture {cid}: {len(jobs)} trays', flush=True)
        for tag, date, role in jobs:
            tr = c.execute('select outline from tray_reading where capture_id=? and tray_id=?',
                           (cid, tag)).fetchone()
            if tr is None or tr[0] is None:
                continue
            outline = [tuple(p) for p in json.loads(tr[0])]
            cells = [Cell(name, (x, y), tuple(tuple(p) for p in json.loads(co)), holds)
                     for name, x, y, co, holds in c.execute(
                         'select cell,centre_x_px,centre_y_px,corners,holds from cell_reading '
                         'where capture_id=? and tray_id=?', (cid, tag))]
            if not cells:
                continue
            from npec_rig.segmentation import measure_cells
            measures = measure_cells(mask, cells, rig_scale, outline_px=outline)
            for cell, m in zip(cells, measures, strict=True):
                if cell.holds == 'tag':
                    continue
                rows.append({'date': date, 'tray_tag': tag, 'cell': cell.name, 'camera': 'rig',
                             'role': role, 'method': METHOD, 'capture_id': cid,
                             'area_mm2': round(m.area_mm2, 3), 'plant_px': m.plant_px,
                             'over_other_cells': int(m.over_other_cells)})
        del rgb, bgr, mask

    # ---- Helios, raw and corrected, one picture at a time
    from npec_rig.segmentation import measure_cells
    for variant, suffix in (('corrected', '_RGB2_FishEyeCorrected.png'), ('raw', '_RGB2_Original.png')):
        for (tag, date), stem in sorted(HELIOS_FILE.items()):
            f = f'{HELDIR}/{stem}{suffix}'
            bgr, htag, hcells, side, a, b = grid(f)
            assert htag == tag, (htag, tag)
            rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
            cells, outline, px_per_mm = helios_cells(hcells, side, a, b)
            print(f'helios {variant} {date} tray {tag}', flush=True)
            mask = default_formula_mask(rgb)
            measures = measure_cells(mask, cells, FlatScale(px_per_mm), outline_px=outline)
            for cell, m in zip(cells, measures, strict=True):
                if cell.holds == 'tag':
                    continue
                rows.append({'date': date, 'tray_tag': tag, 'cell': cell.name, 'camera': 'helios',
                             'role': variant, 'method': METHOD, 'capture_id': '',
                             'area_mm2': round(m.area_mm2, 3), 'plant_px': m.plant_px,
                             'over_other_cells': int(m.over_other_cells)})
            del rgb, bgr, mask

    w = csv.DictWriter(open(OUT, 'w', newline=''), fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
    print(f'{len(rows)} rows -> {OUT}')


if __name__ == '__main__':
    main()
