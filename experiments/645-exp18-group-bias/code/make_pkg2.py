import csv, json, os, random, sqlite3, zipfile, shutil
import cv2, numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data')
DB = '/home/txoof/temp.nobackup/444-reprocess-app/rig.db'
RIG = '/home/txoof/temp.nobackup/helios-411/rigphotos'
OUT = '/home/txoof/temp.nobackup/scratch/exp18-group-bias'
PKG = 'exp18-group-bias-outlines-2'
SEED = 185892
CELL_PITCH_MM, CELL_OPENING_MM = 69.7, 59.5
CAP = {2: (32285, '2026-11-12_100153_637089'), 5: (32285, '2026-11-12_100153_637089'),
       6: (32285, '2026-11-12_100153_637089'), 1: (32300, '2026-11-12_101653_622476'),
       3: (32300, '2026-11-12_101653_622476'), 4: (32300, '2026-11-12_101653_622476'),
       7: (32300, '2026-11-12_101653_622476')}
DONE = {('5', 'C3'), ('1', 'C3'), ('3', 'B2'), ('4', 'C3')} | {(r['tray'], r['cell']) for r in csv.DictReader(open(f'{DATA}/key.csv'))}
WANT = {g: 3 for g in ['+C', '-C', 'Gld12', 'Fl43', 'Fl55', 'Ze96']}
rows = [r for r in csv.DictReader(open(f'{DATA}/treatment.csv')) if r['Nutrients'] == 'C' and r['Bacteria'] == 'C']
db = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
rng = random.Random(SEED)
chosen = []
for soil in ['+C', '-C', 'Gld12', 'Fl43', 'Fl55', 'Ze96']:
    cand = sorted([(int(r['Tray_number']), r['Position']) for r in rows if r['Soil'] == soil
                   and (r['Tray_number'], r['Position']) not in DONE])
    for t, c in rng.sample(cand, WANT[soil]):
        chosen.append((soil, t, c))
assert len(chosen) == 18
rng.shuffle(chosen)
img_dir = f'{HERE}/{PKG}/images'; os.makedirs(img_dir, exist_ok=True)
cache = {}; keyrows = []; thumbs = []
for i, (soil, t, cell) in enumerate(chosen, 1):
    cid, stem = CAP[t]
    if stem not in cache:
        cache = {stem: cv2.imread(f'{RIG}/{stem}.jpg')}
    img = cache[stem]
    row = db.execute('select corners,holds,plant_px from cell_reading where capture_id=? and tray_id=? and cell=?',
                     (cid, t, cell)).fetchone()
    assert row, (t, cell)
    poly = np.array(json.loads(row[0]), float); ctr = poly.mean(axis=0)
    side = float(np.mean([np.linalg.norm(poly[k] - poly[(k + 1) % 4]) for k in range(4)]))
    rad = 0.70 * (CELL_PITCH_MM / CELL_OPENING_MM) * side
    x0, y0, x1, y1 = int(ctr[0] - rad), int(ctr[1] - rad), int(ctr[0] + rad), int(ctr[1] + rad)
    crop = img[max(0, y0):min(img.shape[0], y1), max(0, x0):min(img.shape[1], x1)]
    short = crop.shape[0] < y1 - y0 or crop.shape[1] < x1 - x0
    name = f'gb{i + 38:02d}.png'
    cv2.imwrite(f'{img_dir}/{name}', crop)
    keyrows.append({'blind_file': name, 'group': soil, 'tray': t, 'cell': cell, 'capture_id': cid,
                    'photo_file': stem + '.jpg', 'crop_origin_x': max(0, x0), 'crop_origin_y': max(0, y0),
                    'crop_size': f'{crop.shape[1]}x{crop.shape[0]}', 'rotation': 0,
                    'holds': row[1], 'plant_px_in_db': row[2], 'runs_off_frame': int(short), 'seed': SEED})
    thumbs.append((name, crop))
with open(f'{DATA}/key2.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(keyrows[0])); w.writeheader(); w.writerows(keyrows)
# contact sheet
T = 200; cols = 8; rws = 3
sheet = Image.new('RGB', (cols * T, rws * (T + 18)), 'white'); d = ImageDraw.Draw(sheet)
for k, (n, c) in enumerate(thumbs):
    im = Image.fromarray(cv2.cvtColor(c, cv2.COLOR_BGR2RGB)).resize((T, T))
    x, y = (k % cols) * T, (k // cols) * (T + 18)
    sheet.paste(im, (x, y + 18)); d.text((x + 4, y + 3), n, fill='black')
os.makedirs(OUT, exist_ok=True)
sheet.save(f'{OUT}/exp18-group-bias-contact-sheet-2.png')
print(*[(r['blind_file'], r['group'], r['tray'], r['cell'], r['crop_size'], r['holds'], r['plant_px_in_db'], r['runs_off_frame']) for r in keyrows], sep='\n')
