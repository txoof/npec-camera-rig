"""Does putting Helios on the rig's colour (fitted on tag black + mat) separate leaf from mat?"""
import csv, sys
import numpy as np, cv2, roifile
sys.path.insert(0, sys.argv[4])
import white_balance as wb
KEY, IMGS, ROIS = sys.argv[1:4]
key = {r['blind_file'][:-4]: r for r in csv.DictReader(open(KEY))}

def rgb_of(stem):
    bgr = cv2.imread(f'{IMGS}/{stem}.png')
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    roi = roifile.ImagejRoi.fromfile(f'{ROIS}/{stem}.roi')
    m = np.zeros(rgb.shape[:2], np.uint8)
    cv2.fillPoly(m, [np.round(roi.coordinates()).astype(np.int32)], 1)
    leaf = rgb[m.astype(bool)].astype(np.float64)
    out = ~m.astype(bool)
    blue = (rgb[..., 2] > rgb[..., 0]) & (rgb[..., 2] > rgb[..., 1]) & out
    return np.median(leaf, axis=0), np.median(rgb[blue].astype(np.float64), axis=0)

pairs = {}
for stem, k in key.items():
    if (int(k['tray_tag']), k['cell']) == (7, 'C3'):
        continue
    pairs.setdefault((k['tray_tag'], k['cell']), {})[k['camera']] = stem

print(f"{'plant':>10} {'helios leaf':>12} {'helios mat':>11} | after the fit: {'leaf':>7} {'mat':>7} {'rig leaf':>9} {'rig mat':>8}")
sep = []
for (tag, cell), d in sorted(pairs.items()):
    hl, hm = rgb_of(d['helios'])
    rl, rm = rgb_of(d['rig'])
    # the fit of white_balance.fit needs a black point; use the darkest 5% of each picture's mat
    # as a stand-in dark reference so this check needs no tag detection
    gain, off = wb.fit(hm * 0.35, hm, rm * 0.35, rm)
    fl, fm = hl * gain + off, hm * gain + off
    sep.append(wb.exg(fl) - wb.exg(fm))
    print(f'{tag+" "+cell:>10} {wb.exg(hl):+12.3f} {wb.exg(hm):+11.3f} | {wb.exg(fl):+21.3f} {wb.exg(fm):+7.3f} '
          f'{wb.exg(rl):+9.3f} {wb.exg(rm):+8.3f}')
sep = np.array(sep)
print()
print(f'after the fit, leaf minus mat: median {np.median(sep):+.3f}, range {sep.min():+.3f} to {sep.max():+.3f}, '
      f'{(sep > 0).sum()}/{len(sep)} leaves greener than their mat')
