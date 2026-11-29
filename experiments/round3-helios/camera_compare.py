"""One segmenter, two cameras (metrology log 35.3).

The rig's own segmenters are run unchanged on both cameras' pictures of the same tray. Nothing
here decides which camera is right: neither is a known answer.

    python camera_compare.py rig.db calib.json rigphotos/ helios/ bracket.json out.csv
"""
import csv, json, pathlib, sqlite3, sys, os
import numpy as np
import cv2

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from npec_rig import segmentation
from npec_rig.calibration import scale_field_from_dict
from npec_rig.tray_placement import Cell
from helios_grid import grid, TAG_MM, PITCH_SIDES

# Set when run as a script; left empty when imported for its helpers (mask_look.py).
DB = CALDIR = RIGDIR = HELDIR = BRACKET = OUT = ''
if len(sys.argv) >= 7:
    DB, CALDIR, RIGDIR, HELDIR, BRACKET, OUT = sys.argv[1:7]
COLS, ROWS = 'ABCD', '12345'
# the tray lip reaches this far beyond the outermost cell centres (reference/trays.md:
# cell opening 59.5 mm, lip 5.2 mm beyond the grid east-west and 2.9 mm north-south)
CELL_OPENING_MM = 59.5
LIP_MM = (CELL_OPENING_MM / 2 + 5.2, CELL_OPENING_MM / 2 + 2.9)

HELIOS_FILE = {
 (1,'2026-11-06'):'138_1_2026-11-06_10-49-49_PS_Tray_2688', (1,'2026-11-12'):'138_2_2026-11-12_11-34-14_PS_Tray_2688',
 (2,'2026-11-06'):'138_1_2026-11-06_10-50-27_PS_Tray_2689', (2,'2026-11-12'):'138_2_2026-11-12_11-31-38_PS_Tray_2689',
 (3,'2026-11-06'):'138_1_2026-11-06_10-52-15_PS_Tray_2690', (3,'2026-11-12'):'138_2_2026-11-12_11-36-34_PS_Tray_2690',
 (4,'2026-11-06'):'138_1_2026-11-06_11-10-14_PS_Tray_2691', (4,'2026-11-12'):'138_2_2026-11-12_11-35-26_PS_Tray_2691',
 (5,'2026-11-06'):'138_1_2026-11-06_10-54-48_PS_Tray_2692', (5,'2026-11-12'):'138_2_2026-11-12_11-29-50_PS_Tray_2692',
 (6,'2026-11-06'):'138_1_2026-11-06_10-56-05_PS_Tray_2693', (6,'2026-11-12'):'138_2_2026-11-12_11-29-11_PS_Tray_2693',
 (7,'2026-11-06'):'138_1_2026-11-06_11-11-26_PS_Tray_2694', (7,'2026-11-12'):'138_2_2026-11-12_11-40-10_PS_Tray_2694',
}


class FlatScale:
    """Helios: one scale over the picture, from the tray tag. The rig's field is fitted over a
    table of twelve trays; Helios frames one tray from above its middle, and nothing here measures
    how its scale varies across that much smaller field, so it is taken as constant and said so."""
    def __init__(self, px_per_mm): self._s = float(px_per_mm)
    def px_per_mm(self, x=0.0, y=0.0): return self._s
    def mm_per_px(self, x=0.0, y=0.0): return 1.0 / self._s


def tags_in(img, params_fn):
    det = cv2.aruco.ArucoDetector(
        cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_APRILTAG_36h11), params_fn())
    corners, ids, _ = det.detectMarkers(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY))
    return {int(i): c.reshape(4, 2) for i, c in zip(ids.flatten(), corners)} if ids is not None else {}


def one_tray(rgb, outline, tag_corners, cells, scale, forced_cutoff):
    """The three method variants for one tray. `rgb` is R G B; `cells` are Cell objects."""
    out = {}
    exg = segmentation.ExGSegmenter()
    mask = exg.segment(rgb)
    out['fixed green cutoff'] = (segmentation.measure_cells(mask, cells, scale, outline_px=outline), None)

    cell_corners = [np.asarray(c.corners, dtype=np.float64) for c in cells if c.holds != 'tag']
    grown, levels = segmentation.grow_trays(rgb, [(outline, tag_corners)], cells=[cell_corners])
    out['grow from leaf cores, threshold per image'] = (
        segmentation.measure_cells(grown, cells, scale, outline_px=outline), levels[0][1])

    # The same, with the cutoff forced, so the decision is identical on both cameras.
    # `grow_trays` takes no cutoff, so its few lines are repeated here with one passed.
    forced = np.zeros(rgb.shape[:2], dtype=bool)
    poly = np.asarray(outline, dtype=np.float64)
    h, w = rgb.shape[:2]
    x0, y0 = np.clip(np.floor(poly.min(axis=0)).astype(int), 0, [w, h])
    x1, y1 = np.clip(np.ceil(poly.max(axis=0)).astype(int) + 1, 0, [w, h])
    if forced_cutoff is not None and x1 > x0 and y1 > y0:
        inside = np.zeros((y1 - y0, x1 - x0), dtype=np.uint8)
        cv2.fillPoly(inside, [np.round(poly - [x0, y0]).astype(np.int32).reshape(-1, 1, 2)], 1)
        g = segmentation.grow_from_cores(
            rgb[y0:y1, x0:x1], inside.astype(bool),
            [np.asarray(c, dtype=np.float64) - [x0, y0] for c in tag_corners],
            lower_cutoff=forced_cutoff,
            cells=[c - [x0, y0] for c in cell_corners])
        forced[y0:y1, x0:x1] |= g.mask
    out['grow from leaf cores, one threshold'] = (
        segmentation.measure_cells(forced, cells, scale, outline_px=outline), forced_cutoff)
    return out


def twin_of(stem):
    """The calibration whose scale the app actually used for a photo taken under `stem`: the
    newest one rebuilt from it, else `stem` itself (`calibration_store.twin_of`, #286). Reading
    the original instead makes every rig area about 2.8% large, which is how this was found."""
    twins = []
    for f in sorted(pathlib.Path(CALDIR).glob('*.json')):
        if f.name == 'current.json':
            continue
        try:
            d = json.loads(f.read_text())
        except ValueError:
            continue
        if d.get('rebuilt_from') == stem:
            twins.append(f)
    return twins[-1] if twins else pathlib.Path(CALDIR) / f'{stem}.json'


def main():
    c0 = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
    stems = {r[0] for r in c0.execute(
        'select distinct calibration from capture where experiment_id=18 and calibration is not null')}
    assert len(stems) == 1, stems
    path = twin_of(next(iter(stems)))
    print(f'calibration: {path.name} (the twin the app used)', flush=True)
    calib = json.loads(path.read_text())
    rig_scale = scale_field_from_dict(calib['scale_field'])
    c = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
    brackets = json.load(open(BRACKET))
    rows = []

    # ---- the rig, one photo at a time
    want = {}
    for b in brackets:
        for role in ('before', 'after'):
            want.setdefault((b[f'{role}_id'], b[f'{role}_path']), []).append((b['tray_tag'], b['date'], role))
    cutoffs = {}
    for (cid, path), jobs in sorted(want.items()):
        stem = path.split('stills/')[1].replace('/', '_')
        bgr = cv2.imread(f'{RIGDIR}/{stem}.jpg')
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        tags = tags_in(bgr, _tray_params)
        print(f'rig capture {cid}: {len(jobs)} trays', flush=True)
        for tag, date, role in jobs:
            tr = c.execute('select outline, grown_lower_cutoff from tray_reading '
                           'where capture_id=? and tray_id=?', (cid, tag)).fetchone()
            if tr is None or tr[0] is None:
                continue
            outline = [tuple(p) for p in json.loads(tr[0])]
            cells = [Cell(name, (x, y), tuple(tuple(p) for p in json.loads(co)), holds)
                     for name, x, y, co, holds in c.execute(
                         'select cell,centre_x_px,centre_y_px,corners,holds from cell_reading '
                         'where capture_id=? and tray_id=?', (cid, tag))]
            if not cells:
                continue
            cutoffs[(tag, date)] = tr[1]
            res = one_tray(rgb, outline, [tags[tag]] if tag in tags else [], cells, rig_scale, tr[1])
            for method, (measures, cutoff) in res.items():
                for cell, m in zip(cells, measures, strict=True):
                    if cell.holds == 'tag':
                        continue
                    rows.append({'date': date, 'tray_tag': tag, 'cell': cell.name, 'camera': 'rig',
                                 'role': role, 'method': method, 'capture_id': cid,
                                 'area_mm2': round(m.area_mm2, 3), 'plant_px': m.plant_px,
                                 'over_other_cells': int(m.over_other_cells),
                                 'lower_cutoff': cutoff})
        del rgb, bgr

    # ---- Helios, one picture at a time
    for (tag, date), stem in sorted(HELIOS_FILE.items()):
        f = f'{HELDIR}/{stem}_RGB2_FishEyeCorrected.png'
        bgr, htag, hcells, side, a, b = grid(f)
        assert htag == tag, (htag, tag)
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        px_per_mm = side / TAG_MM
        cells = []
        for col in COLS:
            for row in ROWS:
                cx, cy = hcells[col + row]
                half = (CELL_OPENING_MM / 2) * px_per_mm
                corners = tuple((cx + sx * half * a[0] + sy * half * b[0],
                                 cy + sx * half * a[1] + sy * half * b[1])
                                for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)))
                cells.append(Cell(col + row, (cx, cy), corners, 'tag' if col + row == 'A1' else 'plant'))
        o = np.asarray(hcells['A1'], dtype=np.float64)
        ex, ey = np.asarray(a, dtype=np.float64), np.asarray(b, dtype=np.float64)
        step = PITCH_SIDES * side
        far = o + ex * (4 * step) + ey * (3 * step)
        lx, ly = LIP_MM[0] * px_per_mm, LIP_MM[1] * px_per_mm
        outline = [tuple(o - ex * lx - ey * ly), tuple(far + ex * lx - ey * ly),
                   tuple(far + ex * lx + ey * ly), tuple(o - ex * lx + ey * ly)]
        print(f'helios {date} tray {tag}', flush=True)
        htags = tags_in(bgr, _tray_params)
        res = one_tray(rgb, outline, [htags[tag]] if tag in htags else [], cells,
                       FlatScale(px_per_mm), cutoffs.get((tag, date)))
        for method, (measures, cutoff) in res.items():
            for cell, m in zip(cells, measures, strict=True):
                if cell.holds == 'tag':
                    continue
                rows.append({'date': date, 'tray_tag': tag, 'cell': cell.name, 'camera': 'helios',
                             'role': 'scan', 'method': method, 'capture_id': '',
                             'area_mm2': round(m.area_mm2, 3), 'plant_px': m.plant_px,
                             'over_other_cells': int(m.over_other_cells),
                             'lower_cutoff': cutoff})
        del rgb, bgr

    w = csv.DictWriter(open(OUT, 'w', newline=''), fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
    print(f'{len(rows)} rows -> {OUT}')


def _tray_params():
    from npec_rig import tags as _t
    return _t._tray_detector_parameters()


if __name__ == '__main__':
    main()
