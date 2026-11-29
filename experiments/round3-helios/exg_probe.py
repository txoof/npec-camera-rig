"""Excess green of leaf pixels against mat pixels, per camera, using the hand outlines."""
import csv, sys, os
import numpy as np, cv2, roifile
KEY, IMGS, ROIS = sys.argv[1:4]
key = {r['blind_file'][:-4]: r for r in csv.DictReader(open(KEY))}

def exg(a):
    a = a.astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    return (2 * g - r - b) / (r + g + b + 1e-6)

rows = {'rig': {'leaf': [], 'mat': []}, 'helios': {'leaf': [], 'mat': []}}
for stem, k in key.items():
    if (int(k['tray_tag']), k['cell']) == (7, 'C3'):
        continue                      # the known-area square, not a plant
    bgr = cv2.imread(f'{IMGS}/{stem}.png')
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    roi = roifile.ImagejRoi.fromfile(f'{ROIS}/{stem}.roi')
    m = np.zeros(rgb.shape[:2], np.uint8)
    cv2.fillPoly(m, [np.round(roi.coordinates()).astype(np.int32)], 1)
    e = exg(rgb)
    leaf = e[m.astype(bool)]
    # mat: blue pixels outside the outline
    outside = ~m.astype(bool)
    blue = (rgb[..., 2] > rgb[..., 0]) & (rgb[..., 2] > rgb[..., 1]) & outside
    rows[k['camera']]['leaf'].append(float(np.median(leaf)))
    rows[k['camera']]['mat'].append(float(np.median(e[blue])))

print(f"{'camera':>7} {'leaf exg (median of 9)':>24} {'mat exg':>22} {'separated?':>12}")
for cam in ('rig', 'helios'):
    L = np.array(rows[cam]['leaf']); M = np.array(rows[cam]['mat'])
    print(f'{cam:>7}   median {np.median(L):+.3f}  ({L.min():+.3f} to {L.max():+.3f})'
          f'   median {np.median(M):+.3f}  ({M.min():+.3f} to {M.max():+.3f})'
          f'   {"yes, leaf above mat" if L.min() > M.max() else "NO -- they overlap"}')
print()
print('per plant, leaf exg minus mat exg (positive means the leaf is greener than the mat):')
for cam in ('rig', 'helios'):
    d = np.array(rows[cam]['leaf']) - np.array(rows[cam]['mat'])
    print(f'  {cam:>7}: median {np.median(d):+.3f}  range {d.min():+.3f} to {d.max():+.3f}  '
          f'{(d > 0).sum()}/{len(d)} leaves greener than their mat')
