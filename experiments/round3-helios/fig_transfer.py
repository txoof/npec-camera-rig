"""Figure: our green cutoff on our camera, on Helios as it comes, and on Helios re-tuned."""
import json, sqlite3, sys, os
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from npec_rig import segmentation
from npec_rig.tray_placement import Cell
from helios_grid import grid, TAG_MM, PITCH_SIDES
import camera_compare as cc
import white_balance as wb

DB, CALDIR, RIGDIR, HELDIR, OUT = sys.argv[1:6]
TAG, CID = 5, 32285
HSTEM = '138_2_2026-11-12_11-29-50_PS_Tray_2692'
W = 760

def mark(rgb, mask, title, sub):
    vis = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR).copy()
    vis[mask] = (0.3 * vis[mask] + 0.7 * np.array([255, 0, 255])).astype(np.uint8)
    s = W / vis.shape[1]
    vis = cv2.resize(vis, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    bar = np.full((58, vis.shape[1], 3), 255, np.uint8)
    cv2.putText(bar, title, (10, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.62, (25, 25, 25), 2)
    cv2.putText(bar, sub, (10, 46), cv2.FONT_HERSHEY_SIMPLEX, 0.52, (100, 100, 100), 1)
    return np.vstack([bar, vis])

c = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
tr = c.execute('select outline from tray_reading where capture_id=? and tray_id=?', (CID, TAG)).fetchone()
outline = [tuple(p) for p in json.loads(tr[0])]
cells = [Cell(n, (x, y), tuple(tuple(p) for p in json.loads(co)), hl) for n, x, y, co, hl in c.execute(
    'select cell,centre_x_px,centre_y_px,corners,holds from cell_reading where capture_id=? and tray_id=?', (CID, TAG))]
bgr = cv2.imread(f'{RIGDIR}/2026-11-12_100153_637089.jpg'); rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
tags = cc.tags_in(bgr, cc._tray_params)
poly = np.asarray(outline, float); H, Wd = rgb.shape[:2]
x0, y0 = np.clip(np.floor(poly.min(axis=0)).astype(int), 0, [Wd, H])
x1, y1 = np.clip(np.ceil(poly.max(axis=0)).astype(int) + 1, 0, [Wd, H])
box = (slice(y0, y1), slice(x0, x1))
rmat = wb.mat_colour(rgb, [list(cc_.corners) for cc_ in cells if cc_.holds != 'tag'])
# a whole quarter turn (lossless) so our tray lies the same way as Helios's -- see 35.1
rsub = np.rot90(rgb[box], 1).copy()
rmask = np.rot90(segmentation.ExGSegmenter().segment(rgb)[box], 1).copy()
p1 = mark(rsub, rmask,
          'our camera, our green cutoff (0.10)',
          f'works: every plant marked, no mat. mat excess green {wb.exg(rmat):+.3f}')
del rgb, bgr

hbgr, htag, hcells, side, a, b = grid(f'{HELDIR}/{HSTEM}_RGB2_FishEyeCorrected.png')
hrgb = cv2.cvtColor(hbgr, cv2.COLOR_BGR2RGB); px = side / TAG_MM
hc = []
for col in 'ABCD':
    for row in '12345':
        cx, cy = hcells[col + row]; half = (59.5 / 2) * px
        hc.append(Cell(col + row, (cx, cy), tuple(
            (cx + sx*half*a[0] + sy*half*b[0], cy + sx*half*a[1] + sy*half*b[1])
            for sx, sy in ((-1,-1),(1,-1),(1,1),(-1,1))), 'tag' if col+row == 'A1' else 'plant'))
o = np.asarray(hcells['A1'], float); ex, ey = np.asarray(a, float), np.asarray(b, float)
step = PITCH_SIDES * side; far = o + ex*4*step + ey*3*step
lx, ly = cc.LIP_MM[0]*px, cc.LIP_MM[1]*px
ho = [tuple(o - ex*lx - ey*ly), tuple(far + ex*lx - ey*ly), tuple(far + ex*lx + ey*ly), tuple(o - ex*lx + ey*ly)]
hpoly = np.asarray(ho, float); hH, hW = hrgb.shape[:2]
hx0, hy0 = np.clip(np.floor(hpoly.min(axis=0)).astype(int), 0, [hW, hH])
hx1, hy1 = np.clip(np.ceil(hpoly.max(axis=0)).astype(int) + 1, 0, [hW, hH])
hbox = (slice(hy0, hy1), slice(hx0, hx1))
hmat = wb.mat_colour(hrgb, [list(x.corners) for x in hc if x.holds != 'tag'])
p2 = mark(hrgb[hbox], segmentation.ExGSegmenter().segment(hrgb)[hbox],
          'Helios, our green cutoff (0.10)',
          f'the whole mat is marked as plant. mat excess green {wb.exg(hmat):+.3f}')
cut = wb.exg(hmat) + (0.1 - wb.exg(rmat))
p3 = mark(hrgb[hbox], segmentation.ExGSegmenter(cut).segment(hrgb)[hbox],
          f'Helios, cutoff re-tuned to {cut:.2f}',
          'nothing is marked: no cutoff separates leaf from mat here')

h = max(p.shape[0] for p in (p1, p2, p3))
def pad(p): return np.vstack([p, np.full((h - p.shape[0], p.shape[1], 3), 255, np.uint8)])
cv2.imwrite(OUT, np.hstack([pad(p1), np.full((h, 12, 3), 255, np.uint8),
                            pad(p2), np.full((h, 12, 3), 255, np.uint8), pad(p3)]))
print('written', OUT)
