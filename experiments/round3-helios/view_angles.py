"""How far each tray's cell grid is turned in one camera against the other."""
import sqlite3, sys, json, os, math, cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from helios_grid import grid
DB, HEL, RIG = sys.argv[1], sys.argv[2], sys.argv[3]
PAIRS = {
 1:('138_2_2026-11-12_11-34-14_PS_Tray_2688','2026-11-12_101653_622476',32300),
 2:('138_2_2026-11-12_11-31-38_PS_Tray_2689','2026-11-12_100153_637089',32285),
 3:('138_2_2026-11-12_11-36-34_PS_Tray_2690','2026-11-12_101653_622476',32300),
 4:('138_2_2026-11-12_11-35-26_PS_Tray_2691','2026-11-12_101653_622476',32300),
 5:('138_2_2026-11-12_11-29-50_PS_Tray_2692','2026-11-12_100153_637089',32285),
 6:('138_2_2026-11-12_11-29-11_PS_Tray_2693','2026-11-12_100153_637089',32285),
 7:('138_2_2026-11-12_11-40-10_PS_Tray_2694','2026-11-12_101653_622476',32300),
}
c = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
print(f"{'tray':>4} {'rig A1->A2':>11} {'helios A1->A2':>14} {'difference':>11} {'nearest 90':>11}")
out = []
for tag, (hstem, rstem, cid) in PAIRS.items():
    cells = {cell: (x, y) for cell, x, y in c.execute(
        'select cell,centre_x_px,centre_y_px from cell_reading where capture_id=? and tray_id=?', (cid, tag))}
    v = np.array(cells['A2']) - np.array(cells['A1'])
    rig_a = math.degrees(math.atan2(v[1], v[0])) % 360
    _, _, hc, _, a, _ = grid(f'{HEL}/{hstem}_RGB2_FishEyeCorrected.png')
    hv = np.array(hc['A2']) - np.array(hc['A1'])
    hel_a = math.degrees(math.atan2(hv[1], hv[0])) % 360
    d = (hel_a - rig_a) % 360
    k = round(d / 90) % 4
    out.append((tag, d, k))
    print(f'{tag:>4} {rig_a:10.1f}° {hel_a:13.1f}° {d:10.1f}° {k*90:10d}°')
res = [d - round(d/90)*90 for _, d, _ in out]
print(f'\nturns needed: { {t: k*90 for t, _, k in out} }')
print(f'left over after the nearest quarter turn: {min(res):+.1f}° to {max(res):+.1f}°')
