"""Find the green paper square in each camera and say which cell it lands in."""
import sqlite3, sys, json, os, cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from helios_grid import grid
DB, HEL, RIG = sys.argv[1], sys.argv[2], sys.argv[3]
HSTEM = '138_2_2026-11-12_11-40-10_PS_Tray_2694'
RSTEM = '2026-11-12_101653_622476'; CID = 32300; TAG = 7

def square_mask(img):
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    # the paper square is a pale, strongly saturated yellow-green; leaves are darker
    m = cv2.inRange(hsv, (30, 60, 140), (75, 255, 255))
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
    n, lab, stats, cent = cv2.connectedComponentsWithStats(m)
    blobs = [(stats[i, cv2.CC_STAT_AREA], cent[i]) for i in range(1, n) if stats[i, cv2.CC_STAT_AREA] > 2000]
    blobs.sort(reverse=True, key=lambda t: t[0])
    return blobs

# Helios
himg = cv2.imread(f'{HEL}/{HSTEM}_RGB2_FishEyeCorrected.png')
_, htag, hcells, hside, _, _ = grid(f'{HEL}/{HSTEM}_RGB2_FishEyeCorrected.png')
hb = square_mask(himg)
print(f'Helios tray 2694 (tag {htag}): {len(hb)} pale-green blob(s) over 2000 px')
for a, (cx, cy) in hb[:3]:
    cell = min(hcells, key=lambda k: (hcells[k][0]-cx)**2 + (hcells[k][1]-cy)**2)
    print(f'   blob {a:7.0f} px at ({cx:.0f},{cy:.0f}) -> cell {cell}')

# Rig: crop the tray, use the app's own cells
rimg = cv2.imread(f'{RIG}/{RSTEM}.jpg')
c = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
rc = {cell: (x, y) for cell, x, y in c.execute(
    'select cell,centre_x_px,centre_y_px from cell_reading where capture_id=? and tray_id=?', (CID, TAG))}
xs = [p[0] for p in rc.values()]; ys = [p[1] for p in rc.values()]
x0, y0 = max(0, int(min(xs)-300)), max(0, int(min(ys)-300))
sub = rimg[y0:int(max(ys)+300), x0:int(max(xs)+300)]
rb = square_mask(sub)
print(f'Rig photo, tray tag {TAG}: {len(rb)} pale-green blob(s) over 2000 px')
for a, (cx, cy) in rb[:3]:
    gx, gy = cx + x0, cy + y0
    cell = min(rc, key=lambda k: (rc[k][0]-gx)**2 + (rc[k][1]-gy)**2)
    print(f'   blob {a:7.0f} px at ({gx:.0f},{gy:.0f}) -> cell {cell}')
