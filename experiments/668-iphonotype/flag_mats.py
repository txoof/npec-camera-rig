"""#668 output D (mats): were the blue mats moved or changed by taking the trays to Helios and back?

Method (written before any flag was looked at):
- Pairing: experiments/round3-helios/bracket.json (rig before and after photo of each tray and date).
- Each cell opening is cut out of the full photo with the four corners the app saved for it
  (cell_reading.corners in the reprocess rig.db) and warped to a 240 x 240 px square in the
  tray's own frame, so a tray that moved or turned on the table still lines up cell by cell.
- Mat mask in a cell: OpenCV HSV hue 95 to 125 (of 180), saturation >= 90, value >= 50, then a
  9 x 9 px closing (fills the mesh holes of the mat, about 2 mm). Fixed here, not tuned afterwards.
- Per cell: mat area in mm^2 (mask fraction x the 59.5 x 59.5 mm opening of reference/trays.md),
  change after - before, and IoU of the two masks (NaN if neither has any mat).
- Noise floor: the same numbers for the two consecutive photos just before the before-photo that are
  lit and not excluded (no row in `exclusion`) and show the tray. The floor is the lowest IoU found in
  those pairs over all plant cells (A1 holds the tag and is left out) of all trays.
- Flag: IoU(before, after) below that lowest noise IoU. Plant cells only.

Usage: PYTHONPATH=<worktree>/src python flag_mats.py
"""
import csv, json, math, sqlite3
from pathlib import Path
import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
OUT = Path.home() / 'temp.nobackup/npec-668-data/mats'
DB = Path.home() / 'temp.nobackup/444-reprocess-app/rig.db'
STILLS = Path.home() / 'temp.nobackup/444-reprocess-app/experiments/2026-10-22_df206967/stills/'
N = 240
OPENING_MM = 59.5
HUE = (95, 125); SAT_MIN = 90; VAL_MIN = 50; CLOSE = 9
DST = np.array([[N, 0], [0, 0], [0, N], [N, N]], np.float32)

con = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
bracket = json.loads((HERE.parent / 'round3-helios/bracket.json').read_text())
# after-photo rule (rerun): one after-photo per date, from after_photos.csv, used for every tray of that date
AFTER = {r['date']: int(r['capture_id']) for r in csv.DictReader(open(OUT.parent / 'after_photos.csv'))}
for b in bracket:
    b['after_id'] = AFTER[b['date']]


def mat_mask(bgr):
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    m = cv2.inRange(hsv, (HUE[0], SAT_MIN, VAL_MIN), (HUE[1], 255, 255))
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (CLOSE, CLOSE))
    return cv2.morphologyEx(m, cv2.MORPH_CLOSE, k) > 0


def tray_in(cid, tray):
    return con.execute("select count(*) from cell_reading where capture_id=? and tray_id=?", (cid, tray)).fetchone()[0] > 0


def clean(cid):
    return con.execute("select count(*) from exclusion where capture_id=? and name is not null", (cid,)).fetchone()[0] == 0


def noise_pair(before_id, tray):
    """Closest consecutive pair of captures before before_id: lit, not excluded, tray visible in both."""
    for hi in range(before_id - 1, before_id - 40, -1):
        lo = hi - 1
        if all(clean(i) and tray_in(i, tray) for i in (lo, hi)):
            return lo, hi
    raise RuntimeError(f'no noise pair for tray {tray} before {before_id}')


_cache = {}


def cell_images(cid, tray):
    """{cell: (warped colour crop, mat mask)} for one tray in one capture. Photo loaded once per call."""
    key = (cid, tray)
    if key in _cache:
        return _cache[key]
    path = con.execute("select path from capture where id=?", (cid,)).fetchone()[0].split('stills/')[1]
    if cid not in _photo:
        _photo.clear()
        _photo[cid] = cv2.imread(str(STILLS / (path + '.jpg')))
    img = _photo[cid]
    out = {}
    for cell, corners in con.execute("select cell,corners from cell_reading where capture_id=? and tray_id=?", (cid, tray)):
        M = cv2.getPerspectiveTransform(np.array(json.loads(corners), np.float32), DST)
        w = cv2.warpPerspective(img, M, (N, N), flags=cv2.INTER_AREA)
        out[cell] = (w, mat_mask(w))
    _cache[key] = out
    return out


_photo = {}


def compare(a, b):
    ma, mb = a[1], b[1]
    inter, union = int((ma & mb).sum()), int((ma | mb).sum())
    mm = (OPENING_MM / N) ** 2
    return ma.sum() * mm, mb.sum() * mm, (inter / union if union else float('nan'))


rows = []
# group by photo so each big photo is read once
jobs = sorted(bracket, key=lambda b: (b['date'], b['before_id'], b['after_id']))
by_before = {}
for b in jobs:
    by_before.setdefault((b['date'], b['before_id']), []).append(b)
for (date, bid), bs in by_before.items():
    pairs = {b['tray_tag']: noise_pair(bid, b['tray_tag']) for b in bs}
    for kind, cid_of in (('before', lambda b: b['before_id']), ('noise_first', lambda b: pairs[b['tray_tag']][0]),
                         ('noise_second', lambda b: pairs[b['tray_tag']][1])):
        for b in bs:
            cell_images(cid_of(b), b['tray_tag'])
    for b in bs:
        cell_images(b['after_id'], b['tray_tag'])
    print('done', date, bid, flush=True)
# second pass uses the cache (images kept in memory: ~3 MB per tray and photo)
for b in jobs:
    t, date = b['tray_tag'], b['date']
    pair = noise_pair(b['before_id'], t)
    sets = {'move': (b['before_id'], b['after_id']), 'noise': pair}
    for kind, (c1, c2) in sets.items():
        i1, i2 = cell_images(c1, t), cell_images(c2, t)
        for cell in sorted(set(i1) & set(i2)):
            m1, m2, iou = compare(i1[cell], i2[cell])
            rows.append(dict(kind=kind, date=date, tray=t, helios_tray=b['helios_tray'], cell=cell,
                             first_capture=c1, second_capture=c2, mat_mm2_first=round(m1, 1), mat_mm2_second=round(m2, 1),
                             delta_mm2=round(m2 - m1, 1), iou=iou, tag_cell=int(cell == 'A1')))

PLANT7 = {'A2', 'B1', 'B2', 'C1', 'C2', 'D1'}   # tray 7: plants (coordinator correction); D5 empty pot; other cells flat squares


def content(r):
    if r['cell'] == 'A1':
        return 'tag'
    if r['tray'] != 7:
        return 'plant'
    return 'plant' if r['cell'] in PLANT7 else ('empty_pot' if r['cell'] == 'D5' else 'square')


for r in rows:
    r['cell_content'] = content(r)
plant = [r for r in rows if r['cell_content'] == 'plant']
noise_iou = [r['iou'] for r in plant if r['kind'] == 'noise' and not math.isnan(r['iou'])]
floor = min(noise_iou)   # plant cells only, all trays
floor_all = min(float(r['iou']) for r in rows if r['kind'] == 'noise' and not r['tag_cell'] and not math.isnan(r['iou']))
for r in rows:
    r['noise_floor_iou'] = round(floor, 4)
    ok = r['kind'] == 'move' and not math.isnan(r['iou'])
    r['flag'] = int(ok and r['cell_content'] == 'plant' and r['iou'] < floor)          # plant cells, plant-only floor
    r['flag_before_correction'] = int(ok and not r['tag_cell'] and r['iou'] < floor_all)  # earlier rule: all non-tag cells, floor from all cells
    r['iou'] = '' if math.isnan(r['iou']) else round(r['iou'], 4)
with open(OUT / 'mat_flags.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader(); w.writerows(rows)
json.dump({str(k): v for k, v in {'floor': floor, 'floor_all_cells': floor_all, 'n_noise': len(noise_iou)}.items()}, open(OUT / 'floor.json', 'w'))
print('noise floor (lowest IoU)', floor, 'n noise cells', len(noise_iou))

# keep warped images of flagged cells and every move cell for the figures
import pickle
keep = {}
for b in jobs:
    t = b['tray_tag']
    for role, cid in (('before', b['before_id']), ('after', b['after_id'])):
        keep[(b['date'], t, role)] = {k: v for k, v in cell_images(cid, t).items()}
pickle.dump(keep, open(OUT / 'cells.pkl', 'wb'))
