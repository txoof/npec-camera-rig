"""Draw each hand outline back on its crop, and check its pixel count against ImageJ's.

For viewing only, the Helios panel is turned a quarter turn so it lies the same way up as the
rig panel. The two cameras differ by a quarter turn to within 1.3 degrees (`view_angles.py`), so
this is `np.rot90` and loses nothing. The crops the outlines were drawn on are never turned:
straightening an image resamples it and blurs the very edge the outline follows.
"""
import csv, sys, cv2, numpy as np, roifile
KEY, IMGS, ROIS, RES, OUT = sys.argv[1:6]
# quarter turns, anticlockwise, to bring the Helios view onto the rig view (view_angles.py)
TURNS = {'1': 1, '2': 1, '3': 3, '4': 3, '5': 3, '6': 3, '7': 3}
key = {r['blind_file'][:-4]: r for r in csv.DictReader(open(KEY))}
area = {r['Label']: float(r['Area']) for r in csv.DictReader(open(RES))}
want = [('1', 'C3'), ('5', 'C3'), ('3', 'B2')]
panels, checks = [], []
for tag, cell in want:
    pair = {}
    for stem, k in key.items():
        if (k['tray_tag'], k['cell']) == (tag, cell):
            pair[k['camera']] = stem
    for cam in ('rig', 'helios'):
        stem = pair[cam]
        img = cv2.imread(f'{IMGS}/{stem}.png')
        roi = roifile.ImagejRoi.fromfile(f'{ROIS}/{stem}.roi')
        poly = np.round(roi.coordinates()).astype(np.int32)
        mask = np.zeros(img.shape[:2], np.uint8)
        cv2.fillPoly(mask, [poly], 255)
        checks.append((stem, cam, area[stem], int((mask > 0).sum())))
        vis = img.copy()
        cv2.polylines(vis, [poly], True, (255, 0, 255), 3)
        if cam == 'helios':
            vis = np.rot90(vis, TURNS[tag]).copy()
        vis = cv2.resize(vis, (460, 460), interpolation=cv2.INTER_AREA)
        label = 'rig camera' if cam == 'rig' else 'Helios camera, turned to match'
        cv2.putText(vis, f'{label} - tray {tag} cell {cell}', (10, 28),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 0, 255), 2)
        pair[cam + '_vis'] = vis
    panels.append(np.hstack([pair['rig_vis'], np.full((460, 12, 3), 255, np.uint8), pair['helios_vis']]))
sheet = np.vstack([np.vstack([p, np.full((12, p.shape[1], 3), 255, np.uint8)]) for p in panels])
cv2.imwrite(OUT, sheet)
print(f"{'crop':>9} {'camera':>7} {'ImageJ px':>10} {'filled px':>10} {'diff %':>7}")
for stem, cam, a, f in checks:
    print(f'{stem:>9} {cam:>7} {a:10.0f} {f:10d} {100*(f-a)/a:7.2f}')
