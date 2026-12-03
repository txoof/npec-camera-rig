"""One tray, three panels: rig before (cropped to the tray), Helios original (uncropped), rig after
(cropped to the tray). Tray finding is the same pipeline full_run.py uses: find_outlines (blue
plastic) + name_trays (tag inside outline), with the same draft-mode downscale and flat scale from
the tray tags. Not committed.

Usage: python tray_triptych.py TRAY DATE   (e.g. 1 2026-11-06)
"""
import sys, json, os
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

ROUND3 = '/home/txoof/temp.nobackup/wt/npec-589-camera-comparison/experiments/round3-helios'
sys.path.insert(0, '/home/txoof/temp.nobackup/wt/npec-589-camera-comparison/src')
sys.path.insert(0, ROUND3)
from helios_grid import TAG_MM
from npec_rig.tags import detect_tags as _project_detect_tags
from npec_rig.tray_placement import find_outlines, name_trays
from npec_rig.calibration import ScaleField

RIGDIR = '/home/txoof/temp.nobackup/helios-411/rigphotos'
HELDIR = '/home/txoof/temp.nobackup/helios-411/data/RGB2/Measurement'
OUTDIR = '/home/txoof/temp.nobackup/scratch/589-camera-comparison/tray-triptychs'
FINDER_FACTOR = 4   # full_run.py / tray_readings.py: the blue finder runs at 1/4 scale
MARGIN = 150
PANEL_H = 1400
GAP = 40
TITLE_H = 110
TOP_TITLE_H = 80
UTC_OFFSET = 1      # Dutch local time in November (CET)
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FONT_BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

HELIOS_FILE = {
 (1, '2026-11-06'): '138_1_2026-11-06_10-49-49_PS_Tray_2688', (1, '2026-11-12'): '138_2_2026-11-12_11-34-14_PS_Tray_2688',
 (2, '2026-11-06'): '138_1_2026-11-06_10-50-27_PS_Tray_2689', (2, '2026-11-12'): '138_2_2026-11-12_11-31-38_PS_Tray_2689',
 (3, '2026-11-06'): '138_1_2026-11-06_10-52-15_PS_Tray_2690', (3, '2026-11-12'): '138_2_2026-11-12_11-36-34_PS_Tray_2690',
 (4, '2026-11-06'): '138_1_2026-11-06_11-10-14_PS_Tray_2691', (4, '2026-11-12'): '138_2_2026-11-12_11-35-26_PS_Tray_2691',
 (5, '2026-11-06'): '138_1_2026-11-06_10-54-48_PS_Tray_2692', (5, '2026-11-12'): '138_2_2026-11-12_11-29-50_PS_Tray_2692',
 (6, '2026-11-06'): '138_1_2026-11-06_10-56-05_PS_Tray_2693', (6, '2026-11-12'): '138_2_2026-11-12_11-29-11_PS_Tray_2693',
 (7, '2026-11-06'): '138_1_2026-11-06_11-11-26_PS_Tray_2694', (7, '2026-11-12'): '138_2_2026-11-12_11-40-10_PS_Tray_2694',
}

# PIL transpose for each turn, and where an offset (dx, dy) from the centre goes (image y points down).
TURNS = [
    (None, 'not turned', lambda dx, dy: (dx, dy)),
    (Image.Transpose.ROTATE_270, 'turned 90° clockwise', lambda dx, dy: (-dy, dx)),
    (Image.Transpose.ROTATE_180, 'turned 180°', lambda dx, dy: (-dx, -dy)),
    (Image.Transpose.ROTATE_90, 'turned 90° counter-clockwise', lambda dx, dy: (dy, -dx)),
]


def turn_for_tag(dx, dy):
    """The one turn that puts the tray's own tag in the top-left quarter. (dx, dy): tag centre
    minus tray centre, in unturned picture pixels."""
    for transpose, words, move in TURNS:
        x, y = move(dx, dy)
        if x < 0 and y < 0:
            return transpose, words
    raise SystemExit(f'no turn puts the tag top-left from offset {dx:.0f}, {dy:.0f}')

tray = int(sys.argv[1]) if len(sys.argv) > 1 else 1
date = sys.argv[2] if len(sys.argv) > 2 else '2026-11-06'

bracket = json.load(open(f'{ROUND3}/bracket.json'))
entry = next(b for b in bracket if b['tray_tag'] == tray and b['date'] == date)


def stem_of(path):
    return path.split('stills/')[1].replace('/', '_')


def tray_crop(stem, tray_tag):
    """Full-size rig photo, cropped to the tray's outline bounding box plus MARGIN on each side."""
    path = f'{RIGDIR}/{stem}.jpg'
    bgr = cv2.imread(path)
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    dets = _project_detect_tags(rgb)
    tray_dets = [d for d in dets if 0 <= d.tag_id < 300]
    sides = []
    for d in tray_dets:
        c = np.array(d.corners, dtype=np.float64)
        side = (np.linalg.norm(c[1] - c[0]) + np.linalg.norm(c[2] - c[1])
                + np.linalg.norm(c[3] - c[2]) + np.linalg.norm(c[0] - c[3])) / 4
        sides.append(side / TAG_MM)  # same px/mm as full_run.py's _tag_ppm
    ppm = float(np.mean(sides))
    scale_field = ScaleField(_coeffs=(1.0, 0.0, 0.0), _mean_px_per_mm=ppm, residual_std_pct=0.0)
    with Image.open(path) as im:
        width = im.size[0]
        im.draft('RGB', (im.size[0] // FINDER_FACTOR, im.size[1] // FINDER_FACTOR))
        small = np.asarray(im.convert('RGB'))
    factor = width / small.shape[1]
    outlines = find_outlines(small, scale_field, factor)
    placements = name_trays(outlines, dets)
    p = next((p for p in placements if p.tray_id == tray_tag), None)
    if p is None or p.outline is None:
        raise SystemExit(f'tray {tray_tag} outline not found in {stem}')
    xs = [c[0] for c in p.outline]
    ys = [c[1] for c in p.outline]
    x0 = max(0, int(min(xs)) - MARGIN); y0 = max(0, int(min(ys)) - MARGIN)
    x1 = min(rgb.shape[1], int(max(xs)) + MARGIN); y1 = min(rgb.shape[0], int(max(ys)) + MARGIN)
    own = [d for d in dets if d.tag_id == tray_tag
           and cv2.pointPolygonTest(np.array(p.outline, dtype=np.float32), tuple(map(float, d.centre)), False) >= 0]
    if len(own) != 1:
        raise SystemExit(f'tray {tray_tag}: {len(own)} own tags inside the outline in {stem}')
    cx, cy = float(np.mean(xs)), float(np.mean(ys))
    dx, dy = own[0].centre[0] - cx, own[0].centre[1] - cy
    crop = Image.fromarray(rgb[y0:y1, x0:x1].copy())
    del rgb, bgr
    return crop, (x0, y0, x1, y1), p.status, (dx, dy)


def scale_to_h(im, h):
    w = round(im.size[0] * h / im.size[1])
    return im.resize((w, h), Image.LANCZOS)


def label(lines, width):
    """Two-line title for a panel. Each line is drawn at the largest size (36 px down to 22 px)
    that fits the panel width, so no text is cut off. The turn is on the second line."""
    strip = Image.new('RGB', (width, TITLE_H), 'white')
    d = ImageDraw.Draw(strip)
    y = 4
    for text in lines:
        size = 36
        while size > 22 and d.textlength(text, font=ImageFont.truetype(FONT, size)) > width - 8:
            size -= 2
        f = ImageFont.truetype(FONT, size)
        d.text((4, y), text, fill='black', font=f)
        y += size + 6
    return strip


def local(utc_iso):
    from datetime import datetime, timedelta
    t = datetime.fromisoformat(utc_iso)
    return (t + timedelta(hours=UTC_OFFSET)).strftime('%H:%M:%S')


before_img, before_box, before_status, before_off = tray_crop(stem_of(entry['before_path']), tray)
after_img, after_box, after_status, after_off = tray_crop(stem_of(entry['after_path']), tray)
print('before crop', before_box, before_status, 'after crop', after_box, after_status)

hel_stem = HELIOS_FILE[(tray, date)]
hel_full = Image.open(f'{HELDIR}/{hel_stem}_RGB2_Original.png').convert('RGB')

# Each panel is turned so the tray's own tag is top-left. The rig crops are turned after cropping.
# Helios is uncropped: the tray fills the picture, so its centre is the picture centre.
b_t, b_words = turn_for_tag(*before_off)
a_t, a_words = turn_for_tag(*after_off)
hel_rgb = np.asarray(hel_full)
hel_tag = [d for d in _project_detect_tags(hel_rgb) if d.tag_id == tray]
del hel_rgb
if len(hel_tag) != 1:
    raise SystemExit(f'Helios: {len(hel_tag)} tags {tray} found in {hel_stem}')
h_t, h_words = turn_for_tag(hel_tag[0].centre[0] - hel_full.width / 2, hel_tag[0].centre[1] - hel_full.height / 2)
print('turns before', b_words, 'helios', h_words, 'after', a_words)
if b_t is not None:
    before_img = before_img.transpose(b_t)
if a_t is not None:
    after_img = after_img.transpose(a_t)
if h_t is not None:
    hel_full = hel_full.transpose(h_t)

p1 = scale_to_h(before_img, PANEL_H)
p2 = scale_to_h(hel_full, PANEL_H)
p3 = scale_to_h(after_img, PANEL_H)
del before_img, after_img, hel_full
for name, panel in (('before', p1), ('Helios', p2), ('after', p3)):
    print(name, 'panel', panel.size, 'portrait' if panel.height > panel.width else 'landscape')

font = ImageFont.truetype(FONT, 36)
font_big = ImageFont.truetype(FONT_BOLD, 44)

rig_before_name = stem_of(entry['before_path'])
rig_after_name = stem_of(entry['after_path'])
t_before = local(entry['before_at'])
t_after = local(entry['after_at'])
hel_time = hel_stem.split('_')[3]  # 10-49-49 (Dutch local time, already)
hel_time = hel_time.replace('-', ':')

labels = [
    [f'before — rig photo {rig_before_name}', f'{t_before} local time, {b_words}'],
    [f'Helios — {hel_stem}_RGB2_Original.png', f'{hel_time} local time, {h_words}'],
    [f'after — rig photo {rig_after_name}', f'{t_after} local time, {a_words}'],
]
widths = [p1.size[0], p2.size[0], p3.size[0]]
total_w = sum(widths) + 2 * GAP
canvas_h = TOP_TITLE_H + TITLE_H + PANEL_H
canvas = Image.new('RGB', (total_w, canvas_h), 'white')

top = Image.new('RGB', (total_w, TOP_TITLE_H), 'white')
helios_tag = 2688 + tray - 1
ImageDraw.Draw(top).text((10, 16), f'Tray {tray} (Helios tray {helios_tag}), scan {date}', fill='black', font=font_big)
canvas.paste(top, (0, 0))

x = 0
for panel, text, w in zip((p1, p2, p3), labels, widths):
    strip = label(text, w)
    canvas.paste(strip, (x, TOP_TITLE_H))
    canvas.paste(panel, (x, TOP_TITLE_H + TITLE_H))
    x += w + GAP

os.makedirs(OUTDIR, exist_ok=True)
out = f'{OUTDIR}/tray{tray}_{date}.jpg'
canvas.save(out, 'JPEG', quality=90)
print('wrote', out, canvas.size)
