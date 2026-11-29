"""The tag's white plate and black pattern, and the blue mat, in each camera."""
import json, sqlite3, sys, os
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from helios_grid import grid
import camera_compare as cc

DB, CALDIR, RIGDIR, HELDIR = sys.argv[1:5]
PAIRS = {1:('138_2_2026-11-12_11-34-14_PS_Tray_2688',32300), 3:('138_2_2026-11-12_11-36-34_PS_Tray_2690',32300),
         5:('138_2_2026-11-12_11-29-50_PS_Tray_2692',32285), 6:('138_2_2026-11-12_11-29-11_PS_Tray_2693',32285)}
RIGJPG = {32300:'2026-11-12_101653_622476.jpg', 32285:'2026-11-12_100153_637089.jpg'}

def tag_colours(rgb, corners):
    """Inside the tag square: the brightest decile is white, the darkest decile is black."""
    poly = np.round(np.asarray(corners)).astype(np.int32)
    x0, y0 = poly.min(axis=0); x1, y1 = poly.max(axis=0)
    sub = rgb[max(0,y0):y1+1, max(0,x0):x1+1].reshape(-1, 3).astype(np.float64)
    lum = sub @ np.array([0.299, 0.587, 0.114])
    lo, hi = np.percentile(lum, 10), np.percentile(lum, 90)
    return sub[lum >= hi].mean(axis=0), sub[lum <= lo].mean(axis=0)

def mat_colour(rgb, cells):
    """The commonest blue of the cells: pixels where blue beats red and green, middle 50% by
    brightness so highlights and shadow are left out."""
    out = []
    for c in cells:
        poly = np.round(np.asarray(c)).astype(np.int32)
        x0, y0 = poly.min(axis=0); x1, y1 = poly.max(axis=0)
        sub = rgb[max(0,y0):y1+1, max(0,x0):x1+1].reshape(-1, 3).astype(np.float64)
        blue = sub[(sub[:, 2] > sub[:, 0]) & (sub[:, 2] > sub[:, 1])]
        if len(blue) < 100: continue
        lum = blue @ np.array([0.299, 0.587, 0.114])
        lo, hi = np.percentile(lum, 25), np.percentile(lum, 75)
        out.append(blue[(lum >= lo) & (lum <= hi)].mean(axis=0))
    return np.mean(out, axis=0)

c = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
print(f"{'tray':>4} {'camera':>7}  {'tag white (R,G,B)':>22} {'tag black':>20} {'mat':>20}")
for tag, (hstem, cid) in sorted(PAIRS.items()):
    bgr = cv2.imread(f'{RIGDIR}/{RIGJPG[cid]}'); rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    tags = cc.tags_in(bgr, cc._tray_params)
    cells = [json.loads(co) for co, in c.execute(
        'select corners from cell_reading where capture_id=? and tray_id=? and holds=?', (cid, tag, 'plant'))]
    w, b = tag_colours(rgb, tags[tag]); m = mat_colour(rgb, cells)
    print(f'{tag:>4} {"rig":>7}  {str(np.round(w,1)):>22} {str(np.round(b,1)):>20} {str(np.round(m,1)):>20}')
    del rgb, bgr
    hbgr, htag, hcells, side, a, bb = grid(f'{HELDIR}/{hstem}_RGB2_FishEyeCorrected.png')
    hrgb = cv2.cvtColor(hbgr, cv2.COLOR_BGR2RGB); px = side / 39.95
    hc = []
    for col in 'ABCD':
        for row in '12345':
            if col + row == 'A1': continue
            cx, cy = hcells[col + row]; half = (59.5 / 2) * px
            hc.append([(cx + sx*half*a[0] + sy*half*bb[0], cy + sx*half*a[1] + sy*half*bb[1])
                       for sx, sy in ((-1,-1),(1,-1),(1,1),(-1,1))])
    ht = cc.tags_in(hbgr, cc._tray_params)
    w, b = tag_colours(hrgb, ht[tag]); m = mat_colour(hrgb, hc)
    print(f'{"":>4} {"helios":>7}  {str(np.round(w,1)):>22} {str(np.round(b,1)):>20} {str(np.round(m,1)):>20}')
    del hrgb, hbgr
