"""Figure: the 4G-3B-R mask on all four image sets, for one plant (#589), masked and unmasked.

Uses the same 12 November capture the hand outline was drawn from (manifest.json's
rig_capture_id), not whichever date comes first -- the earlier date-mismatch bug (Aaron,
2026-11-30). The Helios panels are turned to lie the same way up as the rig panel, the same
quarter-turn correction as overlay.py (view_angles.py: the two cameras differ by a quarter turn
to within 1.3 degrees, so this is lossless `np.rot90`, not a resample).

    python fig_default_formula.py rig.db calib.json rigphotos/ helios/ bracket.json \
        crops/manifest.json <tag> <cell> out.png
"""
import json
import sqlite3
import sys
import os

import numpy as np
import cv2

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from helios_grid import grid, TAG_MM, PITCH_SIDES
from default_formula import default_formula_mask, HELIOS_FILE, CELL_OPENING_MM, nearest_role

DB, CALDIR, RIGDIR, HELDIR, BRACKET, MANIFEST, PAIRS, TAG, CELL, OUT = sys.argv[1:11]
TAG = int(TAG)
PANEL = 440
# quarter turns, anticlockwise, to bring the Helios view onto the rig view (view_angles.py,
# overlay.py); keyed by tray tag as a string, same table as overlay.py's TURNS.
HELIOS_TURNS = {'1': 1, '2': 1, '3': 3, '4': 3, '5': 3, '6': 3, '7': 3}


def draw_quad(img, quad, color=(0, 0, 255)):
    """quad: the scored cell box's own 4 corners, in this image's current pixel frame. Drawn
    before any resize/rotate so it travels with the crop through both, instead of re-deriving
    the point transform `np.rot90` applies to the array."""
    pts = np.round(np.asarray(quad)).astype(np.int32)
    cv2.polylines(img, [pts.reshape(-1, 1, 2)], True, color, 3)


def build_panel(crop, mask, quad, label, turn=0):
    """quad: the scored cell box, in crop-local pixel coords, pre-rotation. Box is drawn onto
    both the unmasked and masked versions before any resize or rotate, so it travels correctly
    through both without re-deriving `np.rot90`'s point transform."""
    unmasked = crop.copy()
    draw_quad(unmasked, quad)
    overlay = crop.copy()
    overlay[mask] = (0, 255, 0)
    masked = cv2.addWeighted(overlay, 0.45, crop, 0.55, 0)
    draw_quad(masked, quad)
    if turn:
        unmasked, masked = np.rot90(unmasked, turn).copy(), np.rot90(masked, turn).copy()
        mask = np.rot90(mask, turn).copy()
    frac = mask.mean() if mask.size else 0.0
    unmasked = cv2.resize(unmasked, (PANEL, PANEL), interpolation=cv2.INTER_AREA)
    masked = cv2.resize(masked, (PANEL, PANEL), interpolation=cv2.INTER_AREA)
    cv2.rectangle(unmasked, (0, 0), (PANEL, 30), (0, 0, 0), -1)
    cv2.putText(unmasked, label, (8, 21), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)
    cv2.rectangle(masked, (0, PANEL - 22), (PANEL, PANEL), (0, 0, 0), -1)
    cv2.putText(masked, f'plant fraction (whole crop) {frac:.3f}', (8, PANEL - 6),
                cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 255, 0), 1)
    return np.hstack([unmasked, np.full((PANEL, 6, 3), 255, np.uint8), masked])


def main():
    man = next(m for m in json.load(open(MANIFEST)) if m['tray_tag'] == TAG and m['cell'] == CELL)
    c = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
    brackets = json.load(open(BRACKET))
    pairs = json.load(open(PAIRS))
    rig_cid = man['rig_capture_id']
    b = next(x for x in brackets if x['tray_tag'] == TAG and rig_cid in (x['before_id'], x['after_id']))
    date = b['date']
    nearest, sec_before, sec_after = nearest_role(TAG, date, pairs, brackets)
    panels = []

    # ---- rig: before and after, same date the outline came from; red box = the cell as scored
    for role in ('before', 'after'):
        path_ = b[f'{role}_path']
        stem = path_.split('stills/')[1].replace('/', '_')
        bgr = cv2.imread(f'{RIGDIR}/{stem}.jpg')
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        mask = default_formula_mask(rgb)
        cid = b[f'{role}_id']
        row = c.execute('select corners from cell_reading where capture_id=? and tray_id=? and cell=?',
                        (cid, TAG, CELL)).fetchone()
        poly = np.array(json.loads(row[0]), dtype=float)
        ctr = poly.mean(axis=0)
        side_px = float(np.mean([np.linalg.norm(poly[i] - poly[(i + 1) % 4]) for i in range(4)]))
        rad = 0.70 * (69.7 / 59.5) * side_px
        x0, y0 = int(ctr[0] - rad), int(ctr[1] - rad)
        x1, y1 = int(ctr[0] + rad), int(ctr[1] + rad)
        crop = bgr[max(0, y0):y1, max(0, x0):x1]
        m = mask[max(0, y0):y1, max(0, x0):x1]
        quad = poly - [x0, y0]
        tag_flag = ' *nearest*' if role == nearest else ''
        panels.append(build_panel(crop, m, quad, f'rig - {role} ({date}, capture {cid}){tag_flag}'))

    # ---- helios: raw and corrected, same date, turned to match the rig's orientation
    turn = HELIOS_TURNS[str(TAG)]
    for variant, suffix in (('corrected', '_RGB2_FishEyeCorrected.png'), ('raw', '_RGB2_Original.png')):
        stem = HELIOS_FILE[(TAG, date)]
        img, htag, hcells, side, a, b2 = grid(f'{HELDIR}/{stem}{suffix}')
        assert htag == TAG, (htag, TAG)
        rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        mask = default_formula_mask(rgb)
        cx, cy = hcells[CELL]
        half = 0.70 * PITCH_SIDES * side
        x0, y0 = int(cx - half), int(cy - half)
        x1, y1 = int(cx + half), int(cy + half)
        crop = img[max(0, y0):y1, max(0, x0):x1]
        m = mask[max(0, y0):y1, max(0, x0):x1]
        cell_half = (CELL_OPENING_MM / 2) * (side / TAG_MM)
        a_, b_ = np.asarray(a, dtype=float), np.asarray(b2, dtype=float)
        quad = np.array([(cx + sx * cell_half * a_[0] + sy * cell_half * b_[0] - x0,
                          cy + sx * cell_half * a_[1] + sy * cell_half * b_[1] - y0)
                         for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        panels.append(build_panel(crop, m, quad, f'helios - {variant} ({date}, turned to match)', turn=turn))

    gap = np.full((8, panels[0].shape[1], 3), 255, np.uint8)
    sheet = np.vstack(sum(([p, gap] for p in panels), [])[:-1])
    foot = np.full((28, sheet.shape[1], 3), 0, np.uint8)
    cv2.putText(foot, f'tray {TAG}, cell {CELL}: red box = the cell as scored. '
                       f'green = "plant" under 4G-3B-R > 0.1 (fraction is of the whole wider crop, not the box)',
                (8, 19), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1)
    cv2.imwrite(OUT, np.vstack([sheet, foot]))
    print(f'wrote {OUT}  (nearest to scan: {nearest}, {sec_before:.0f}s before / {sec_after:.0f}s after)')


if __name__ == '__main__':
    main()
