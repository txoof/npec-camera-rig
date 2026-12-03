"""Crops for the 6 November set (issue 589): same 10 cells as make_crops.py, rig BEFORE photo and
Helios FishEyeCorrected picture, then shuffled and named plant01..plant20 (blind).

The crop code is make_crops.py itself, run with only its PAIRS table swapped for the 6 November
captures (bracket.json, HELIOS_FILE in default_formula.py). Nothing else differs.

usage: make_crops_6nov.py DB HELIOS_DIR RIG_DIR WORK_DIR IMAGES_DIR KEY_DIR
  WORK_DIR   real-named crops and manifest (not in the package)
  IMAGES_DIR the blind images/ folder of the package
  KEY_DIR    key.csv and manifest copy (outlines_6nov/)
"""
import csv, json, os, random, re, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__))
DB, HEL, RIG, WORK, IMAGES, KEYDIR = sys.argv[1:7]
SEED = 589

bracket = {b['tray_tag']: b for b in json.load(open(f'{HERE}/bracket.json')) if b['date'] == '2026-11-06'}
src = open(f'{HERE}/default_formula.py').read()
hfile = {}
for m in re.finditer(r"\((\d), '2026-11-06'\): '([^']+)'", src):
    hfile[int(m.group(1))] = m.group(2)
pairs = {}
for tag in range(1, 8):
    b = bracket[tag]
    stem = os.path.basename(b['before_path']).replace('stills/', '')
    rstem = '2026-11-06_' + stem          # 092753_629904 -> 2026-11-06_092753_629904
    pairs[tag] = (hfile[tag], rstem, b['before_id'], b['helios_tray'])
print('PAIRS', pairs)

code = open(f'{HERE}/make_crops.py').read()
code = re.sub(r"PAIRS = \{.*?\n\}\n", f"PAIRS = {pairs!r}\n", code, count=1, flags=re.S)
assert repr(pairs) in code
sys.argv = ['make_crops.py', DB, HEL, RIG, WORK]
sys.path.insert(0, HERE)
exec(compile(code, f'{HERE}/make_crops.py', 'exec'), {'__name__': '__main__', '__file__': f'{HERE}/make_crops.py'})

# ---- blind names
man = json.load(open(f'{WORK}/manifest.json'))
items = []
for m in man:
    for cam in ('rig', 'helios'):
        items.append((m, cam))
random.Random(SEED).shuffle(items)
os.makedirs(IMAGES, exist_ok=True); os.makedirs(KEYDIR, exist_ok=True)
rows = []
for i, (m, cam) in enumerate(items, 1):
    blind = f'plant{i:02d}.png'
    shutil.copy(f'{WORK}/{m[cam + "_file"]}', f'{IMAGES}/{blind}')
    rows.append({'blind_file': blind, 'camera': cam, 'tray_tag': m['tray_tag'], 'cell': m['cell'],
                 'date': '2026-11-06', 'real_file': m[cam + '_file'], 'source_file': m[cam + '_source'],
                 'scale': (f"{m['helios_px_per_mm']} px/mm" if cam == 'helios' else
                           f"{m['rig_mm2_per_px']} mm2/px"),
                 'helios_px_per_mm': m['helios_px_per_mm'] if cam == 'helios' else '',
                 'rig_mm2_per_px': m['rig_mm2_per_px'] if cam == 'rig' else '',
                 'crop_px': 'x'.join(map(str, reversed(m[cam + '_crop_px'])))})
with open(f'{KEYDIR}/key.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
shutil.copy(f'{WORK}/manifest.json', f'{KEYDIR}/manifest.json')
print('wrote', len(rows), 'blind crops, seed', SEED)
