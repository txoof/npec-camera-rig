"""Picture of tray 2, cell C3, rig before photo (12 Nov 2026), cutoffs -0.15 / -0.10 / -0.05.
Uses heldout_cutoff / score_own_outlines functions unchanged. Display only: the crop, colours and text."""
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

WT = os.path.expanduser('~/temp.nobackup/wt/npec-589-camera-comparison')
R = f'{WT}/experiments/round3-helios'
sys.path[:0] = [R, f'{WT}/src', f'{WT}/experiments/352-green-threshold/code']
os.chdir(R)
import heldout_cutoff as H  # noqa: E402
S = H.S

TRAY, CELL = 2, 'C3'
CUTS = [(-0.15, 'cutoff −0.15 (chosen by the other 8 when this plant was left out)'),
        (-0.10, 'cutoff −0.10 (chosen on all 9)'),
        (-0.05, 'cutoff −0.05 (the old rig cutoff)')]
OUT = os.path.expanduser('~/temp.nobackup/scratch/589-camera-comparison/heldout/tray2_C3.jpg')
ZOOM = 3
PINK, ORANGE, CYAN, YELLOW = (255, 60, 170), (255, 140, 0), (0, 255, 255), (255, 255, 0)
FONT_R = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FONT_B = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

# ---- the picture, exactly as the sweep builds it
it = S.build(TRAY, CELL, 'rig_before')
assert it['picture'] == 'rig_before' and it['blind'] == 'plant17', it['blind']
x0, y0, w, h = H._LAST['win']
p = S._rig[it['source'][:-4]]
full_rgb, ppm = p['rgb'], p['ppm']
idx = S.index_map(full_rgb)
cellm, outline, mm2 = it['cellmask'], it['outline'], it['mm2_per_px']
print('blind', it['blind'], 'source', it['source'], 'ppm', round(ppm, 4), 'mm2/px', mm2)
side_px = float(np.sqrt(cellm.sum()))
print('cell opening side mm (should be 59.5):', round(side_px * np.sqrt(mm2), 2))

# ---- masks per cutoff, same as heldout_cutoff.sweep_rows
masks = {}
for cut, _ in CUTS:
    cm = H.clean_mask(idx, cut, ppm)
    masks[cut] = cm[y0:y0 + h, x0:x0 + w] & cellm
    m, o, inter, union = H.score(masks[cut], outline)
    masks[cut] = (masks[cut], dict(mask=m, outline=o, inter=inter, union=union,
                                   ratio=round(m / o, 5), iou=round(inter / union, 5)))

# ---- check against the sweep csv
import csv  # noqa: E402
sweep = {}
for r in csv.DictReader(open(f'{R}/heldout_cutoff_sweep.csv')):
    if r['picture'] == 'rig_before' and r['tray'] == '2' and r['cell'] == 'C3':
        sweep[float(r['cutoff'])] = r
for cut, _ in CUTS:
    mine = masks[cut][1]
    s = sweep[cut]
    ok = (int(s['mask_px']) == mine['mask'] and int(s['outline_px']) == mine['outline'] and
          int(s['inter_px']) == mine['inter'] and int(s['union_px']) == mine['union'])
    print(f'cut {cut:+.2f}: mine mask {mine["mask"]} outline {mine["outline"]} inter {mine["inter"]} '
          f'union {mine["union"]} IoU {mine["iou"]} ratio {mine["ratio"]} | csv IoU {s["iou"]} '
          f'ratio {s["ratio"]} match={ok}')
    assert ok, 'does not match sweep csv'

# ---- display crop: cell opening plus 15% of the cell width on each side, same for all panels
ys, xs = np.nonzero(cellm)
mg = int(round(0.15 * side_px))
bx0, by0 = max(xs.min() - mg, 0), max(ys.min() - mg, 0)
bx1, by1 = min(xs.max() + 1 + mg, w), min(ys.max() + 1 + mg, h)
print('crop (window coords)', bx0, by0, bx1, by1, 'clipped by window:',
      xs.min() - mg < 0 or ys.min() - mg < 0 or xs.max() + 1 + mg > w or ys.max() + 1 + mg > h)
crop = (slice(by0, by1), slice(bx0, bx1))
rgb_c = it['rgb'][crop]
out_c = outline[crop]
cellm_c = cellm[crop]
print('outline pixels outside the display crop:', int(outline.sum() - out_c.sum()))


def zoom(img):
    return cv2.resize(img, None, fx=ZOOM, fy=ZOOM, interpolation=cv2.INTER_NEAREST)


def contour_pts(mask):
    cs, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    return [c.astype(np.int32) * ZOOM + 1 for c in cs]


def panel_photo():
    img = zoom(rgb_c).copy()
    cv2.polylines(img, contour_pts(out_c), True, YELLOW, 2, lineType=cv2.LINE_8)
    return img


def panel_colour(mask_c):
    img = rgb_c.copy()
    pink = mask_c & out_c
    orange = mask_c & ~out_c
    cyan = out_c & ~mask_c
    img[pink] = PINK
    img[orange] = ORANGE
    img[cyan] = CYAN
    counts = dict(pink=int(pink.sum()), orange=int(orange.sum()), cyan=int(cyan.sum()))
    img = zoom(img).copy()
    cv2.polylines(img, contour_pts(out_c), True, YELLOW, 1, lineType=cv2.LINE_8)
    return img, counts


def wrap(draw, text, font, width):
    words, lines, line = text.split(), [], ''
    for word in words:
        trial = (line + ' ' + word).strip()
        if draw.textlength(trial, font=font) <= width:
            line = trial
        else:
            lines.append(line)
            line = word
    lines.append(line)
    return lines


font = ImageFont.truetype(FONT_R, 22)
font_b = ImageFont.truetype(FONT_B, 22)
font_t = ImageFont.truetype(FONT_B, 30)
pw, ph = (bx1 - bx0) * ZOOM, (by1 - by0) * ZOOM
GAP, M = 30, 30
scratch = Image.new('RGB', (10, 10))
dr = ImageDraw.Draw(scratch)
label_h = 3 * 28 + 10
stats_h = 2 * 28 + 10
title = 'Tray 2, cell C3, rig before photo, 12 November 2026'
W = 5 * pw + 4 * GAP + 2 * M
H_ = 60 + label_h + ph + stats_h + M
canvas = Image.new('RGB', (W, H_), (255, 255, 255))
d = ImageDraw.Draw(canvas)
d.text((M, M), title, font=font_t, fill=(0, 0, 0))

panels = []
panels.append(('photo', panel_photo(), None))
for cut, label in CUTS:
    mask_c = masks[cut][0][(slice(None), slice(None))][by0 - 0:by1 - 0, bx0:bx1] if False else None
    # masks are in window coords: slice with the same display crop
    mc = masks[cut][0][crop]
    img, counts = panel_colour(mc)
    st = masks[cut][1]
    stats = (f'IoU {st["iou"]:.2f}, area ÷ outline {st["ratio"]:.2f}, '
             f'extra {counts["orange"] * mm2:.1f} mm², missed {counts["cyan"] * mm2:.1f} mm²')
    print(label, counts, 'extra mm2', round(counts['orange'] * mm2, 1), 'missed mm2', round(counts['cyan'] * mm2, 1))
    panels.append((label, img, stats))
key_lines = [('pink: counted, inside your outline', PINK),
             ('orange: counted, outside your outline (extra)', ORANGE),
             ('cyan: inside your outline, not counted (missed)', CYAN),
             ('yellow line: your outline', YELLOW)]
key_img = Image.new('RGB', (pw, ph), (255, 255, 255))
kd = ImageDraw.Draw(key_img)
y = 20
kd.text((10, y), 'Key', font=font_b, fill=(0, 0, 0))
y += 50
for text, col in key_lines:
    kd.rectangle([10, y + 4, 10 + 28, y + 4 + 28], fill=col, outline=(0, 0, 0))
    for ln in wrap(kd, text, font, pw - 60):
        kd.text((52, y), ln, font=font, fill=(0, 0, 0))
        y += 30
    y += 26
panels.append(('key', np.asarray(key_img), None))

for i, (label, img, stats) in enumerate(panels):
    x = M + i * (pw + GAP)
    lines = wrap(d, label, font_b if i else font, pw) if label else []
    ly = 60 + 4
    for ln in lines:
        d.text((x, ly), ln, font=font_b if i else font, fill=(0, 0, 0))
        ly += 28
    pil = Image.fromarray(img) if isinstance(img, np.ndarray) else img
    canvas.paste(pil, (x, 60 + label_h))
    if stats:
        sy = 60 + label_h + ph + 10
        for ln in wrap(d, stats, font, pw):
            d.text((x, sy), ln, font=font, fill=(0, 0, 0))
            sy += 28

os.makedirs(os.path.dirname(OUT), exist_ok=True)
canvas.save(OUT, 'JPEG', quality=92)
print('saved', OUT, canvas.size)
