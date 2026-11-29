import sqlite3, sys, json, os, cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from helios_grid import grid, PITCH_SIDES
DB, HEL, RIG = sys.argv[1], sys.argv[2], sys.argv[3]
HS = '138_2_2026-11-12_11-40-10_PS_Tray_2694'; RS = '2026-11-12_101653_622476'; CID = 32300; TAG = 7
W = 900

himg, _, hc, hside, _, _ = grid(f'{HEL}/{HS}_RGB2_FishEyeCorrected.png')
half = int(PITCH_SIDES*hside*0.5)
cx, cy = (int(v) for v in hc['C3'])
cv2.rectangle(himg, (cx-half, cy-half), (cx+half, cy+half), (0, 0, 255), 10)
hs = W/himg.shape[1]; hvis = cv2.resize(himg, None, fx=hs, fy=hs, interpolation=cv2.INTER_AREA)

rimg = cv2.imread(f'{RIG}/{RS}.jpg')
c = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
rc = {cell: (x, y, json.loads(co)) for cell, x, y, co in c.execute(
      'select cell,centre_x_px,centre_y_px,corners from cell_reading where capture_id=? and tray_id=?', (CID, TAG))}
xs = [p[0] for p in rc.values()]; ys = [p[1] for p in rc.values()]
x0, y0 = max(0, int(min(xs)-320)), max(0, int(min(ys)-320))
sub = rimg[y0:int(max(ys)+320), x0:int(max(xs)+320)].copy()
poly = np.array(rc['C3'][2], np.int32) - [x0, y0]
cv2.polylines(sub, [poly], True, (0, 0, 255), 10)
rs = W/sub.shape[1]; rvis = cv2.resize(sub, None, fx=rs, fy=rs, interpolation=cv2.INTER_AREA)

h = max(hvis.shape[0], rvis.shape[0]) + 46
def pad(im, text):
    out = np.full((h, W, 3), 255, np.uint8)
    out[46:46+im.shape[0], :im.shape[1]] = im
    cv2.putText(out, text, (8, 32), cv2.FONT_HERSHEY_SIMPLEX, 0.95, (0, 0, 0), 2)
    return out
sheet = np.hstack([pad(rvis, 'rig camera - cell C3 in red box'),
                   np.full((h, 14, 3), 255, np.uint8),
                   pad(hvis, 'Helios camera - cell C3 in red box')])
cv2.imwrite(sys.argv[4], sheet)
print('written', sheet.shape)
