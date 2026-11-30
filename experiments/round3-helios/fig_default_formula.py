"""Figure: the 4G-3B-R mask on all four image sets, for one plant (#589).

A crop around the cell from each source, the mask drawn as a translucent overlay, labelled in
plain words on the image itself (not just a filename). No ROI/outline overlay: the hand outlines
live in the crop pixel space of a different, earlier crop and are not re-derived here.

    python fig_default_formula.py rig.db calib.json rigphotos/ helios/ bracket.json <tag> <cell> out.png
"""
import json
import sqlite3
import sys
import os

import numpy as np
import cv2

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from npec_rig.tray_placement import Cell
from helios_grid import grid, TAG_MM, PITCH_SIDES
from default_formula import (
    default_formula_mask, helios_cells, HELIOS_FILE, CELL_OPENING_MM,
)

DB, CALDIR, RIGDIR, HELDIR, BRACKET, TAG, CELL, OUT = sys.argv[1:9]
TAG = int(TAG)
PANEL = 520


def crop_with_mask(bgr, mask, cx, cy, half, label):
    x0, y0 = int(cx - half), int(cy - half)
    x1, y1 = int(cx + half), int(cy + half)
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(bgr.shape[1], x1), min(bgr.shape[0], y1)
    crop = bgr[y0:y1, x0:x1].copy()
    m = mask[y0:y1, x0:x1]
    overlay = crop.copy()
    overlay[m] = (0, 255, 0)
    crop = cv2.addWeighted(overlay, 0.45, crop, 0.55, 0)
    crop = cv2.resize(crop, (PANEL, PANEL), interpolation=cv2.INTER_AREA)
    frac = m.mean() if m.size else 0.0
    cv2.rectangle(crop, (0, 0), (PANEL, 56), (0, 0, 0), -1)
    cv2.putText(crop, label, (10, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 255, 255), 2)
    cv2.putText(crop, f'plant fraction {frac:.3f}', (10, 48), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 0), 1)
    return crop


def main():
    c = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
    brackets = json.load(open(BRACKET))
    b = next(x for x in brackets if x['tray_tag'] == TAG)
    panels = []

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
        panels.append(crop_with_mask(bgr, mask, ctr[0], ctr[1], rad, f'rig - {role} (capture {cid})'))

    for variant, suffix in (('corrected', '_RGB2_FishEyeCorrected.png'), ('raw', '_RGB2_Original.png')):
        stem = HELIOS_FILE[(TAG, '2026-11-12')]
        img, htag, hcells, side, a, b2 = grid(f'{HELDIR}/{stem}{suffix}')
        assert htag == TAG, (htag, TAG)
        rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        mask = default_formula_mask(rgb)
        cx, cy = hcells[CELL]
        half = 0.70 * PITCH_SIDES * side
        panels.append(crop_with_mask(img, mask, cx, cy, half, f'helios - {variant}'))

    top = np.hstack(panels[:2])
    bot = np.hstack(panels[2:])
    grid_img = np.vstack([top, bot])
    cv2.rectangle(grid_img, (0, grid_img.shape[0] - 30), (grid_img.shape[1], grid_img.shape[0]), (0, 0, 0), -1)
    cv2.putText(grid_img, f'tray {TAG}, cell {CELL}: green = "plant" under 4G-3B-R > 0.1',
                (10, grid_img.shape[0] - 9), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)
    cv2.imwrite(OUT, grid_img)
    print(f'wrote {OUT}')


if __name__ == '__main__':
    main()
