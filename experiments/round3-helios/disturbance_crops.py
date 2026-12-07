"""Disturbance check, tray 1, cells D3 and D5, 6 Nov 2026: the before photo against the after photo.

Aaron (owner) saw the mat move in cells D3 and D5 between the two photos. Each cell is cropped
from the rig photo with the app's own tray outline and cell code (place_cells), with a margin of
half a cell round it. The tray's own tag sets the turn of each photo (turn_for_tag, the same rule
as tray1_turned.py): the before photo is not turned, the after photo is turned half a turn when
its tag lies top-right. Turning is by 180 degrees only, never mirrored, never 90 degrees.
Output: 2 rows (D3, D5) by 2 columns (before, after), written to the path in OUT.
"""
import sys, json
from datetime import datetime, timedelta
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W = '/home/txoof/temp.nobackup/wt/npec-589-camera-comparison'
ROUND3 = f'{W}/experiments/round3-helios'
sys.path.insert(0, f'{W}/src'); sys.path.insert(0, ROUND3)
from helios_grid import TAG_MM
from npec_rig.tags import detect_tags
from npec_rig.tray_placement import find_outlines, name_trays, place_cells
from npec_rig.calibration import ScaleField

RIGDIR = '/home/txoof/temp.nobackup/helios-411/rigphotos'
OUT = '/home/txoof/temp.nobackup/scratch/589-camera-comparison/disturbance_tray1_D3_D5.jpg'
CELLS = ('D3', 'D5')
PITCH_MM, OPENING_MM = 69.7, 59.5
HALF_MM = OPENING_MM / 2 + PITCH_MM / 2       # opening half-width plus half a cell
FINDER_FACTOR = 4
UTC_OFFSET = 1                                 # CET, 6 Nov 2026 (summer time ended 25 Oct)
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FONT_BIG = ImageFont.truetype(FONT, 26)
GAP = 30
SCALE = 1.0


def turn_for_tag(dx, dy):
    if dx < 0 and dy > 0:
        return None, 'not turned'
    if dx > 0 and dy < 0:
        return Image.Transpose.ROTATE_180, 'turned half a turn'
    raise SystemExit(f'tag 1 is neither bottom-left nor top-right (offset {dx:.0f}, {dy:.0f})')


def photo(stem):
    path = f'{RIGDIR}/{stem}.jpg'
    rgb = cv2.cvtColor(cv2.imread(path), cv2.COLOR_BGR2RGB)
    dets = detect_tags(rgb)
    def tppm(d):
        c = np.array(d.corners, float)
        return np.mean([np.linalg.norm(c[(i + 1) % 4] - c[i]) for i in range(4)]) / TAG_MM
    ppm = float(np.mean([tppm(d) for d in dets if 0 <= d.tag_id < 300]))
    sf = ScaleField(_coeffs=(1.0, 0.0, 0.0), _mean_px_per_mm=ppm, residual_std_pct=0.0)
    with Image.open(path) as im:
        wdt = im.size[0]
        im.draft('RGB', (im.size[0] // FINDER_FACTOR, im.size[1] // FINDER_FACTOR))
        small = np.asarray(im.convert('RGB'))
    pls = name_trays(find_outlines(small, sf, wdt / small.shape[1]), dets)
    tags = {d.tag_id: d for d in dets}
    pl = next(p for p in pls if p.tray_id == 1)
    own = [d for d in dets if d.tag_id == 1]
    assert len(own) == 1, f'{len(own)} tag 1 in {stem}'
    xs = [c[0] for c in pl.outline]; ys = [c[1] for c in pl.outline]
    cx, cy = float(np.mean(xs)), float(np.mean(ys))
    off = (own[0].centre[0] - cx, own[0].centre[1] - cy)
    cells = {c.name: c for c in place_cells(pl, tags[1], sf) if c.holds != 'tag'}
    return rgb, ppm, cells, off


def stem_of(path):
    return path.split('stills/')[1].replace('/', '_')


def local(utc_iso):
    return (datetime.fromisoformat(utc_iso) + timedelta(hours=UTC_OFFSET)).strftime('%H:%M')


bracket = json.load(open(f'{ROUND3}/bracket.json'))
entry = next(b for b in bracket if b['tray_tag'] == 1 and b['date'] == '2026-11-06')
stems = {'before': stem_of(entry['before_path']), 'after': stem_of(entry['after_path'])}
times = {'before': local(entry['before_at']), 'after': local(entry['after_at'])}

grid = {}
for role in ('before', 'after'):
    rgb, ppm, cells, off = photo(stems[role])
    t, words = turn_for_tag(*off)
    print(role, stems[role], 'ppm', round(ppm, 3), 'turn', words, 'cells', sorted(cells)[:3], '...', flush=True)
    half = HALF_MM * ppm
    for name in CELLS:
        c = cells[name]
        x, y = c.centre
        x0, y0, x1, y1 = int(round(x - half)), int(round(y - half)), int(round(x + half)), int(round(y + half))
        im = Image.fromarray(rgb[y0:y1, x0:x1].copy())
        if t is not None:
            im = im.transpose(t)
        grid[(name, role)] = (im, [f'tray 1, cell {name}, {role}', f'{times[role]} local time, {words}'])

pw = max(im.width for im, _ in grid.values())
ph = max(im.height for im, _ in grid.values())
TITLE_H = 78
canvas = Image.new('RGB', (2 * pw + GAP, 2 * (TITLE_H + ph) + GAP), 'white')
for row, name in enumerate(CELLS):
    for col, role in enumerate(('before', 'after')):
        im, label = grid[(name, role)]
        top = row * (TITLE_H + ph + GAP)
        x = col * (pw + GAP)
        d = ImageDraw.Draw(canvas)
        for k, line in enumerate(label):
            d.text((x + 4, top + 6 + 34 * k), line, fill='black', font=FONT_BIG)
        canvas.paste(im, (x + (pw - im.width) // 2, top + TITLE_H + (ph - im.height) // 2))
canvas = canvas.resize((round(canvas.width * SCALE), round(canvas.height * SCALE)), Image.LANCZOS)
canvas.save(OUT, quality=85)
print('wrote', OUT, canvas.size, flush=True)
