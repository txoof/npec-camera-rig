"""Sweep the 4G-3B-R threshold, with small-connected-component discarding instead of closing,
scored against the 9 hand outlines, per camera. No cv2/scipy.ndimage... actually scipy is
available in this run. Pure numpy for the formula, scipy.ndimage.label for components.
"""
import json
import csv
import numpy as np
from PIL import Image
from scipy import ndimage

CROPS = '/home/txoof/temp.nobackup/scratch/411-helios/crops'
MANIFEST = 'experiments/round3-helios/crops/manifest.json'
TRUTH_CSV = 'experiments/round3-helios/outlines/imagej_results.csv'
BLIND_KEY = 'experiments/round3-helios/crops/blind_key.csv'

MIN_BLOB_MM2 = 1.0
THRESHOLDS = [-0.10, -0.05, 0.00, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30]

# truth areas, by plant label
truth = {}
for row in csv.DictReader(open(TRUTH_CSV)):
    truth[row['Label']] = float(row['Area'])

# blind name -> (tray, cell, camera)
blind = {}
for row in csv.DictReader(open(BLIND_KEY)):
    label = row['blind_file'][:-4]
    blind[(int(row['tray_tag']), row['cell'], row['camera'])] = (label, row['real_file'])

manifest = {(m['tray_tag'], m['cell']): m for m in json.load(open(MANIFEST))}

REAL_PLANTS = [(1, 'C3'), (2, 'C3'), (3, 'C3'), (4, 'C3'), (5, 'C3'), (6, 'C3'),
               (1, 'B2'), (2, 'B2'), (3, 'B2')]


def idx_map(rgb):
    r = rgb[..., 0].astype(np.float32); g = rgb[..., 1].astype(np.float32); b = rgb[..., 2].astype(np.float32)
    return (4 * g - 3 * b - r) / (r + g + b + 1e-6)


def discard_small(mask, min_px):
    labeled, n = ndimage.label(mask, structure=np.ones((3, 3)))
    if n == 0:
        return mask
    sizes = ndimage.sum(mask, labeled, range(1, n + 1))
    keep_ids = np.where(sizes >= min_px)[0] + 1
    return np.isin(labeled, keep_ids)


results = {'rig': {t: [] for t in THRESHOLDS}, 'helios': {t: [] for t in THRESHOLDS}}

for tray, cell in REAL_PLANTS:
    m = manifest[(tray, cell)]
    for cam, px_per_mm2 in (('rig', 1.0 / m['rig_mm2_per_px']), ('helios', m['helios_px_per_mm'] ** 2)):
        label, fname = blind[(tray, cell, cam)]
        img = Image.open(f'{CROPS}/{fname}').convert('RGB')
        rgb = np.array(img)
        idx = idx_map(rgb)
        truth_px = truth[label]
        min_px = MIN_BLOB_MM2 * px_per_mm2
        for t in THRESHOLDS:
            mask = discard_small(idx > t, min_px)
            results[cam][t].append(mask.sum() / truth_px)

print(f'min blob size: {MIN_BLOB_MM2} mm^2 (converted per camera/crop)\n')
print(f'{"threshold":>10} | {"rig median":>11} {"rig range":>18} | {"helios median":>14} {"helios range":>18}')
for t in THRESHOLDS:
    rr = np.array(results['rig'][t]); hr = np.array(results['helios'][t])
    print(f'{t:>10.2f} | {np.median(rr):>11.3f} {f"{rr.min():.2f}-{rr.max():.2f}":>18} | '
          f'{np.median(hr):>14.3f} {f"{hr.min():.2f}-{hr.max():.2f}":>18}')

print()
for cam in ('rig', 'helios'):
    best_t = min(THRESHOLDS, key=lambda t: abs(np.median(results[cam][t]) - 1.0))
    print(f'{cam}: closest-to-1.0 median at threshold {best_t}')
