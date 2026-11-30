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
def frac(img, cx, cy, half, kind='green'):
    h, w = img.shape[:2]
    sub = img[max(0,int(cy-half)):min(h,int(cy+half)), max(0,int(cx-half)):min(w,int(cx+half))].astype(np.int16)
    if sub.size == 0: return 0.0
    b, g, r = sub[:,:,0], sub[:,:,1], sub[:,:,2]
    return float(((g > r) & (g > b)).sum()) / sub[:,:,0].size
c = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
det = cv2.aruco.ArucoDetector(cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_APRILTAG_36h11), params())
rigcache = {}
for tag,(hstem, rstem, cid) in PAIRS.items():
    if rstem not in rigcache: rigcache[rstem] = cv2.imread(f'{RIG}/{rstem}.jpg')
    rimg = rigcache[rstem]
    rig = {}
    for cell, cx, cy, corners in c.execute(
            'select cell,centre_x_px,centre_y_px,corners from cell_reading where capture_id=? and tray_id=?', (cid, tag)):
        poly = np.array(json.loads(corners), float)
        s = float(np.mean([np.linalg.norm(poly[i]-poly[(i+1)%4]) for i in range(4)]))
        rig[cell] = frac(rimg, cx, cy, s*0.45)
    himg = cv2.imread(f'{HEL}/{hstem}_RGB2_FishEyeCorrected.png')
    cs, ids, _ = det.detectMarkers(cv2.cvtColor(himg, cv2.COLOR_BGR2GRAY))
    if ids is None or len(ids) != 1:
        raise SystemExit(f'{hstem}: expected one tag, got {ids}')
    tc = cs[0].reshape(4,2); o = tc.mean(axis=0)
    ex = (tc[1]-tc[0]+tc[2]-tc[3])/2.0; ey = (tc[3]-tc[0]+tc[2]-tc[1])/2.0
    side = (np.linalg.norm(ex)+np.linalg.norm(ey))/2.0
    ex, ey = ex/np.linalg.norm(ex), ey/np.linalg.norm(ey)
    names = [cl+rw for cl in COLS for rw in ROWS if cl+rw != 'A1']
    res = {}
    chosen = None; best_inside = None
    for k in range(4):
        a = [ex, ey, -ex, -ey][k]; b = [ey, -ex, -ey, ex][k]
        hel = {}; inside = 0
        m = PITCH_SIDES*side*0.5
        for ci, col in enumerate(COLS):
            for ri, row in enumerate(ROWS):
                p = o + a*(ri*PITCH_SIDES*side) + b*(ci*PITCH_SIDES*side)
                if m <= p[0] <= himg.shape[1]-m and m <= p[1] <= himg.shape[0]-m: inside += 1
                hel[col+row] = frac(himg, p[0], p[1], side*PITCH_SIDES*0.45)
        # replicate helios_grid.py's choice exactly: first rotation with the most cells inside
        if best_inside is None or inside > best_inside:
            best_inside = inside; chosen = k
        res[k] = (inside, float(np.corrcoef([rig[n] for n in names], [hel[n] for n in names])[0,1]), hel)
    corrs = {k: v[1] for k, v in res.items()}
    truth = max(corrs, key=lambda k: corrs[k])
    print(f'tray tag {tag}: script chose rotation {chosen} (cells inside '
          f'{ {k: res[k][0] for k in res} }), correlations '
          f'{ {k: round(corrs[k],3) for k in corrs} } -> correct is {truth}'
          f'{"  OK" if chosen == truth else "   *** WRONG ***"}')
