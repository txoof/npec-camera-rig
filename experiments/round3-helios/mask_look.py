"""What each method marks as plant, on each camera, for one tray."""
import json, sqlite3, sys, os
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from npec_rig import segmentation
from npec_rig.tray_placement import Cell
from helios_grid import grid, TAG_MM, PITCH_SIDES
import camera_compare as cc   # reuse one_tray's pieces
import white_balance as wb

DB, CALDIR, RIGDIR, HELDIR, OUT = sys.argv[1:6]
TAG, DATE = 5, '2026-11-12'
HSTEM = '138_2_2026-11-12_11-29-50_PS_Tray_2692'
CID = 32285

def panel(rgb, masks, titles, width=560):
    outs = []
    for m, t in zip(masks, titles):
        vis = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR).copy()
        vis[m] = (0.35 * vis[m] + 0.65 * np.array([255, 0, 255])).astype(np.uint8)
        s = width / vis.shape[1]
        vis = cv2.resize(vis, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
        cv2.putText(vis, t, (8, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 3)
        cv2.putText(vis, t, (8, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1)
        outs.append(vis)
    h = max(o.shape[0] for o in outs)
    return np.hstack([np.vstack([o, np.full((h - o.shape[0], o.shape[1], 3), 255, np.uint8)]) for o in outs])

def masks_for(rgb, outline, tag_corners, cells, forced):
    exg = segmentation.ExGSegmenter().segment(rgb)
    cell_corners = [np.asarray(c.corners, dtype=np.float64) for c in cells if c.holds != 'tag']
    grown, _ = segmentation.grow_trays(rgb, [(outline, tag_corners)], cells=[cell_corners])
    poly = np.asarray(outline, dtype=np.float64); h, w = rgb.shape[:2]
    x0, y0 = np.clip(np.floor(poly.min(axis=0)).astype(int), 0, [w, h])
    x1, y1 = np.clip(np.ceil(poly.max(axis=0)).astype(int) + 1, 0, [w, h])
    ins = np.zeros((y1 - y0, x1 - x0), np.uint8)
    cv2.fillPoly(ins, [np.round(poly - [x0, y0]).astype(np.int32).reshape(-1, 1, 2)], 1)
    f = np.zeros(rgb.shape[:2], bool)
    g = segmentation.grow_from_cores(rgb[y0:y1, x0:x1], ins.astype(bool),
                                     [np.asarray(c, float) - [x0, y0] for c in tag_corners],
                                     lower_cutoff=forced, cells=[c - [x0, y0] for c in cell_corners])
    f[y0:y1, x0:x1] |= g.mask
    box = (slice(y0, y1), slice(x0, x1))
    return [exg[box], grown[box], f[box]], rgb[box]

c = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
tr = c.execute('select outline, grown_lower_cutoff from tray_reading where capture_id=? and tray_id=?', (CID, TAG)).fetchone()
outline = [tuple(p) for p in json.loads(tr[0])]
cells = [Cell(n, (x, y), tuple(tuple(p) for p in json.loads(co)), hl) for n, x, y, co, hl in c.execute(
    'select cell,centre_x_px,centre_y_px,corners,holds from cell_reading where capture_id=? and tray_id=?', (CID, TAG))]
bgr = cv2.imread(f'{RIGDIR}/2026-11-12_100153_637089.jpg'); rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
tags = cc.tags_in(bgr, cc._tray_params)
rm, rsub = masks_for(rgb, outline, [tags[TAG]], cells, tr[1])
rig_row = panel(rsub, rm, ['rig: fixed green cutoff', 'rig: grow, threshold per image', 'rig: grow, one threshold'])

hbgr, htag, hcells, side, a, b = grid(f'{HELDIR}/{HSTEM}_RGB2_FishEyeCorrected.png')
hrgb = cv2.cvtColor(hbgr, cv2.COLOR_BGR2RGB); px = side / TAG_MM
hc = []
for col in 'ABCD':
    for row in '12345':
        cx, cy = hcells[col + row]; half = (59.5 / 2) * px
        hc.append(Cell(col + row, (cx, cy),
                       tuple((cx + sx * half * a[0] + sy * half * b[0], cy + sx * half * a[1] + sy * half * b[1])
                             for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))),
                       'tag' if col + row == 'A1' else 'plant'))
hc_poly = [list(c.corners) for c in hc if c.holds != 'tag']
o = np.asarray(hcells['A1'], float); ex, ey = np.asarray(a, float), np.asarray(b, float)
step = PITCH_SIDES * side; far = o + ex * 4 * step + ey * 3 * step
lx, ly = cc.LIP_MM[0] * px, cc.LIP_MM[1] * px
houtline = [tuple(o - ex*lx - ey*ly), tuple(far + ex*lx - ey*ly), tuple(far + ex*lx + ey*ly), tuple(o - ex*lx + ey*ly)]
htags = cc.tags_in(hbgr, cc._tray_params)
hm, hsub = masks_for(hrgb, houtline, [htags[TAG]], hc, tr[1])
hel_row = panel(hsub, hm, ['Helios as it comes: fixed green cutoff',
                           'Helios as it comes: grow, per image', 'Helios as it comes: grow, one threshold'])

# --- the same Helios picture put on the rig's colour response
rig_cells = [list(c.corners) for c in cells if c.holds != 'tag']
rb, rw = wb.tag_black_white(rgb, tags[TAG]); rmat = wb.mat_colour(rgb, rig_cells)
hb, hw = wb.tag_black_white(hrgb, htags[TAG]); hmat = wb.mat_colour(hrgb, hc_poly)
gain, off = wb.fit(hb, hmat, rb, rmat)
print('gain', gain.round(3), 'offset', off.round(1))
print('mat   helios', hmat.round(1), '-> corrected', (hmat*gain+off).round(1), ' rig', rmat.round(1))
print('white helios', hw.round(1), '-> corrected', (hw*gain+off).round(1), ' rig', rw.round(1), '(check, not fitted)')
print('mat excess green: helios', round(wb.exg(hmat),3), '-> corrected', round(wb.exg(hmat*gain+off),3),
      ' rig', round(wb.exg(rmat),3), ' (cutoff 0.1)')
# Same method, each camera's cutoff set the same distance above its own mat.
RIG_CUTOFF = 0.1
margin = RIG_CUTOFF - wb.exg(rmat)
hel_cut = wb.exg(hmat) + margin
print(f'rig mat exg {wb.exg(rmat):+.3f}, cutoff {RIG_CUTOFF} -> margin {margin:.3f}')
print(f'helios mat exg {wb.exg(hmat):+.3f} -> helios cutoff {hel_cut:.3f}')
hexg = segmentation.ExGSegmenter(hel_cut).segment(hrgb)
cellc = [np.asarray(c.corners, float) for c in hc if c.holds != 'tag']
hgrown, _ = segmentation.grow_trays(hrgb, [(houtline, [htags[TAG]])], cells=[cellc])
poly = np.asarray(houtline, float); H, W = hrgb.shape[:2]
x0, y0 = np.clip(np.floor(poly.min(axis=0)).astype(int), 0, [W, H])
x1, y1 = np.clip(np.ceil(poly.max(axis=0)).astype(int) + 1, 0, [W, H])
bx = (slice(y0, y1), slice(x0, x1))
fix_row = panel(hrgb[bx], [hexg[bx], hgrown[bx], hexg[bx]],
                [f'Helios, cutoff {hel_cut:.2f} (same margin above its mat)',
                 'Helios, grow from cores (unchanged)', ''])

w = max(rig_row.shape[1], hel_row.shape[1])
def padw(x): return np.hstack([x, np.full((x.shape[0], w - x.shape[1], 3), 255, np.uint8)])
w = max(w, fix_row.shape[1])
cv2.imwrite(OUT, np.vstack([padw(rig_row), np.full((10, w, 3), 255, np.uint8),
                            padw(hel_row), np.full((10, w, 3), 255, np.uint8), padw(fix_row)]))
print('written', OUT)
