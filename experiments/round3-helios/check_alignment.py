"""Independent check of the cell mapping: the pattern of green across a tray's 20 cells,
measured in each camera, compared under my grid and under the three other rotations."""
import sqlite3, sys, json, os, cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from helios_grid import PITCH_SIDES, params
DB, HEL, RIG = sys.argv[1], sys.argv[2], sys.argv[3]
COLS, ROWS = 'ABCD', '12345'
PAIRS = {
 1:('138_2_2026-11-12_11-34-14_PS_Tray_2688','2026-11-12_101653_622476',32300),
 2:('138_2_2026-11-12_11-31-38_PS_Tray_2689','2026-11-12_100153_637089',32285),
 3:('138_2_2026-11-12_11-36-34_PS_Tray_2690','2026-11-12_101653_622476',32300),
 4:('138_2_2026-11-12_11-35-26_PS_Tray_2691','2026-11-12_101653_622476',32300),
 5:('138_2_2026-11-12_11-29-50_PS_Tray_2692','2026-11-12_100153_637089',32285),
 6:('138_2_2026-11-12_11-29-11_PS_Tray_2693','2026-11-12_100153_637089',32285),
 7:('138_2_2026-11-12_11-40-10_PS_Tray_2694','2026-11-12_101653_622476',32300),
}
def green_px(img, cx, cy, half):
    h, w = img.shape[:2]
    x0, y0, x1, y1 = int(cx-half), int(cy-half), int(cx+half), int(cy+half)
    sub = img[max(0,y0):min(h,y1), max(0,x0):min(w,x1)].astype(np.int16)
    if sub.size == 0: return 0
    b, g, r = sub[:,:,0], sub[:,:,1], sub[:,:,2]
    return int(((g > r) & (g > b)).sum())
c = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
det = cv2.aruco.ArucoDetector(cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_APRILTAG_36h11), params())
rigcache = {}
print(f"{'tray':>4} {'best rotation':>14} {'corr(mine)':>11} {'corr(best)':>11} {'match':>6}")
for tag,(hstem, rstem, cid) in PAIRS.items():
    if rstem not in rigcache: rigcache[rstem] = cv2.imread(f'{RIG}/{rstem}.jpg')
    rimg = rigcache[rstem]
    rig = {}
    for cell, cx, cy, corners in c.execute(
            'select cell,centre_x_px,centre_y_px,corners from cell_reading where capture_id=? and tray_id=?', (cid, tag)):
        poly = np.array(json.loads(corners), float)
        side = float(np.mean([np.linalg.norm(poly[i]-poly[(i+1)%4]) for i in range(4)]))
        rig[cell] = green_px(rimg, cx, cy, side*0.45) / (side*0.45)**2
    himg = cv2.imread(f'{HEL}/{hstem}_RGB2_FishEyeCorrected.png')
    corners, ids, _ = det.detectMarkers(cv2.cvtColor(himg, cv2.COLOR_BGR2GRAY))
    tc = corners[0].reshape(4,2); o = tc.mean(axis=0)
    ex = (tc[1]-tc[0]+tc[2]-tc[3])/2.0; ey = (tc[3]-tc[0]+tc[2]-tc[1])/2.0
    side = (np.linalg.norm(ex)+np.linalg.norm(ey))/2.0
    ex, ey = ex/np.linalg.norm(ex), ey/np.linalg.norm(ey)
    scores = {}
    for k in range(4):
        a = [ex, ey, -ex, -ey][k]; b = [ey, -ex, -ey, ex][k]
        hel, ok = {}, True
        for ci, col in enumerate(COLS):
            for ri, row in enumerate(ROWS):
                p = o + a*(ri*PITCH_SIDES*side) + b*(ci*PITCH_SIDES*side)
                m = PITCH_SIDES*side*0.5
                if not (m <= p[0] <= himg.shape[1]-m and m <= p[1] <= himg.shape[0]-m): ok = False
                hel[col+row] = green_px(himg, p[0], p[1], side*PITCH_SIDES*0.45)/(side*PITCH_SIDES*0.45)**2
        if not ok: continue
        names = [cl+rw for cl in COLS for rw in ROWS if cl+rw != 'A1']
        v1 = np.array([rig[n] for n in names]); v2 = np.array([hel[n] for n in names])
        scores[k] = float(np.corrcoef(v1, v2)[0,1])
    best = max(scores, key=scores.get)
    mine = 0
    print(f'{tag:>4} {best:>14} {scores.get(mine, float("nan")):11.3f} {scores[best]:11.3f} '
          f'{"yes" if best == mine else "NO -- rotation " + str(best):>6}')
