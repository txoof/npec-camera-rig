"""S1: decode Wout's Helios export (read only) into plain CSVs.

Outputs (in --out): helios_export_check.csv, helios_scale.csv, helios_cell_map.csv,
helios_areas.csv.  Needs cv2 + numpy (the project venv).  No openpyxl: the xlsx is read
with zipfile + XML.  Reuses round3-helios/helios_grid.py for tag detection and grid placement.

    python experiments/668-iphonotype/helios_export.py --export <ME_2026_000_Wout dir> --out <dir>
"""
import argparse, csv, datetime as dt, glob, os, re, sys, zipfile
import xml.etree.ElementTree as ET
import cv2, numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'round3-helios'))
import helios_grid as hg  # noqa: E402  (frozen Helios tag settings, TAG_MM, grid placement)

NS = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
STEM = re.compile(r'^\d+_(\d+)_(\d{4}-\d{2}-\d{2})_(\d{2}-\d{2}-\d{2})_PS_Tray_(\d+)$')
HELIOS_UTC_OFFSET_H = 1          # file times are UTC+1 (PLAN.md, log 35.1)
MM_TOL_REL = 1e-6                # AREA_MM vs AREA_PX*psx*psy: relative tolerance
MAP_TOL_FRAC = 0.35              # nearest grid centre must be within this fraction of the pitch
SCALE_DIFF_FLAG = 0.05           # not used for pass/fail, recorded only


def read_xlsx(path):
    """Return list of dicts keyed by header text, from the first sheet."""
    z = zipfile.ZipFile(path)
    ss = [''.join(t.text or '' for t in si.iter(NS + 't'))
          for si in ET.fromstring(z.read('xl/sharedStrings.xml'))]
    rows = ET.fromstring(z.read('xl/worksheets/sheet1.xml')).iter(NS + 'row')
    table = []
    for r in rows:
        cells = {}
        for c in r:
            col = re.match(r'[A-Z]+', c.get('r')).group()
            v = c.find(NS + 'v')
            if v is None:
                continue
            cells[col] = ss[int(v.text)] if c.get('t') == 's' else float(v.text)
        table.append(cells)
    head = table[0]
    return [{head[k]: row.get(k) for k in head} for row in table[1:]]


def read_xsel(path):
    root = ET.parse(path).getroot()
    polys = {p.get('name'): np.array([[float(q.get('x')), float(q.get('y'))] for q in p.iter('point')])
             for p in root.iter('TPolygonShape')}
    return float(root.get('psx')), float(root.get('psy')), (int(root.get('width')), int(root.get('height'))), polys


def excel_to_dt(serial):
    return dt.datetime(1899, 12, 30) + dt.timedelta(days=serial)


def mask_bool(path):
    m = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    if m.ndim == 3:
        m = m[:, :, 0]
    return m > 0


def detect(path):
    """Return (tag_id, corners 4x2) from the frozen Helios settings, or None."""
    img = cv2.imread(path)
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    det = cv2.aruco.ArucoDetector(cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_APRILTAG_36h11), hg.params())
    corners, ids, _ = det.detectMarkers(g)
    if ids is None or len(ids) != 1:
        return None, None
    return int(ids.flatten()[0]), corners[0].reshape(4, 2)


def tag_numbers(c):
    side = float(np.mean([np.linalg.norm(c[j] - c[(j + 1) % 4]) for j in range(4)]))
    area = float(cv2.contourArea(c.astype(np.float32)))
    return side, area


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--export', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--date', default=None, help='only this measuring date, YYYY-MM-DD (three-way, #668)')
    a = ap.parse_args()
    root = os.path.join(a.export, 'RGB2')
    ana, meas = os.path.join(root, 'Analysis'), os.path.join(root, 'Measurement')
    os.makedirs(a.out, exist_ok=True)

    morpho = read_xlsx(os.path.join(ana, 'Rgb_Morpho_Plant.xlsx'))
    cpath = os.path.join(ana, 'Rgb_Color_Plant.xlsx')
    colour = read_xlsx(cpath) if os.path.exists(cpath) else []   # the December export has no colour table
    by_key = {}
    morpho = [r for r in morpho if r.get('Round Order') is not None]   # the December sheet has blank rows below the data
    for r in morpho:
        by_key[(int(r['Round Order']), r['Tray ID'], r['Position'])] = r
    print(f'morpho rows {len(morpho)}, colour rows {len(colour)}')

    scans = []
    for p in sorted(glob.glob(os.path.join(ana, 'PlantMask', '*_PlantMask.xsel'))):
        stem = os.path.basename(p).split('_RGB2_')[0]
        m = STEM.match(stem)
        rnd, date, hms, tray = int(m[1]), m[2], m[3], m[4]
        if a.date and date != a.date:
            continue
        local = dt.datetime.strptime(f'{date} {hms}', '%Y-%m-%d %H-%M-%S')
        scans.append(dict(stem=stem, round=rnd, date=date, helios_tray=tray, local=local,
                          utc=local - dt.timedelta(hours=HELIOS_UTC_OFFSET_H)))

    check_rows, scale_rows, map_rows, area_rows = [], [], [], []
    for s in scans:
        stem, tray = s['stem'], s['helios_tray']
        pm_x = glob.glob(os.path.join(ana, 'PlantMask', stem + '_RGB2_PlantMask.xsel'))[0]
        tm_x = glob.glob(os.path.join(ana, 'TrayMask', stem + '_RGB2_*_TrayMask.xsel'))[0]
        psx, psy, _, _ = read_xsel(pm_x)
        _, _, _, tpolys = read_xsel(tm_x)
        pmask = mask_bool(os.path.join(ana, 'PlantMask', stem + '_RGB2_PlantMask.png'))
        scan_id = f'{tray}_{s["date"]}'

        # --- 2. checks, per row
        for pos, poly in tpolys.items():
            row = by_key.get((s['round'], f'PS_Tray_{tray}', pos))
            fill = np.zeros(pmask.shape, np.uint8)
            cv2.fillPoly(fill, [np.round(poly).astype(np.int32)], 1)
            n_in = int((pmask & (fill > 0)).sum())
            if row is None:
                check_rows.append(dict(scan=scan_id, position=pos, status='fail', note='no xlsx row'))
                continue
            apx, amm = row['AREA_PX'], row['AREA_MM']
            if not isinstance(apx, float) or apx != apx:      # 'NaN' text: Helios found no object (three-way, #668)
                check_rows.append(dict(
                    scan=scan_id, position=pos, mask_px_in_tray_polygon=n_in, area_px_xlsx='NaN', diff_px='',
                    px_ok='', status='nan_row_mask_empty' if n_in == 0 else 'fail',
                    note='plant_info=' + str(row.get('Plant Info'))))
                continue
            d_px = n_in - apx
            exp_mm = apx * psx * psy
            rel = abs(exp_mm - amm) / amm if amm else (0.0 if exp_mm == 0 else 1.0)
            t = excel_to_dt(row['Measuring Date'])
            check_rows.append(dict(
                scan=scan_id, position=pos, mask_px_in_tray_polygon=n_in, area_px_xlsx=int(apx), diff_px=int(d_px),
                px_ok=int(d_px == 0), area_mm_xlsx=amm, area_mm_from_px=round(exp_mm, 6),
                diff_mm=round(exp_mm - amm, 9), rel_diff_mm=f'{rel:.3e}', mm_ok=int(rel <= MM_TOL_REL),
                xlsx_time_matches_filename=int(abs((t - s['local']).total_seconds()) <= 60),
                status='pass' if d_px == 0 and rel <= MM_TOL_REL else 'fail', note=''))

        # --- 3. tags, both image variants
        vs = {}
        for variant in ('FishEyeCorrected', 'Original'):
            ip = os.path.join(meas, f'{stem}_RGB2_{variant}.png')
            tid, c = detect(ip)
            if tid is None:
                scale_rows.append(dict(scan=scan_id, tray_tag='', date=s['date'], psx=psx, psy=psy,
                                       own_px_per_mm=round(1 / psx, 5), image_variant=variant, note='tag not found'))
                continue
            side, area = tag_numbers(c)
            vs[variant] = (tid, c, side, area)
            scale_rows.append(dict(
                scan=scan_id, tray_tag=tid, date=s['date'], psx=psx, psy=psy,
                own_px_per_mm=round(1 / psx, 5), tag_side_px=round(side, 3), tag_area_px=round(area, 1),
                tag_px_per_mm=round(side / hg.TAG_MM, 5), image_variant=variant,
                corners=';'.join(f'{x:.1f},{y:.1f}' for x, y in c), note=''))
        if 'FishEyeCorrected' not in vs:
            map_rows.append(dict(scan=scan_id, helios_pos='*', cell='', uncertain=1, note='tag not found'))
            continue
        tag, corners, side, area = vs['FishEyeCorrected']
        if 'Original' in vs and vs['Original'][0] != tag:
            print(f'WARN {scan_id}: tag differs between variants')

        # --- 4. position -> rig cell. grid() places 20 rig cell centres from the tag.
        note_scan = ''
        try:
            _, gtag, cells, gside, _, _ = hg.grid(os.path.join(meas, f'{stem}_RGB2_FishEyeCorrected.png'))
        except SystemExit as e:
            gtag, cells, gside, note_scan = tag, None, side, f'grid failed: {e}'
        pitch = hg.PITCH_SIDES * side
        used = {}
        for pos, poly in tpolys.items():
            cen = poly.mean(axis=0)
            if cells is None:
                map_rows.append(dict(scan=scan_id, helios_pos=pos, cell='', uncertain=1, note=note_scan)); continue
            dists = sorted((float(np.hypot(*(cen - np.array(p)))), n) for n, p in cells.items())
            (d1, n1), (d2, n2) = dists[0], dists[1]
            used.setdefault(n1, []).append(pos)
            unc = int(d1 > MAP_TOL_FRAC * pitch or d1 > 0.6 * d2)
            map_rows.append(dict(scan=scan_id, helios_pos=pos, cell=n1, tray_tag=tag,
                                 centre_dist_px=round(d1, 1), second_dist_px=round(d2, 1),
                                 pitch_px=round(pitch, 1), identity=int(pos == n1), uncertain=unc,
                                 note=''))
        dup = {c: p for c, p in used.items() if len(p) > 1}
        if dup or (cells is not None and len(used) != 20):
            for r in map_rows:
                if r['scan'] == scan_id:
                    r['uncertain'] = 1; r['note'] = f'not one-to-one: {dup}'
        if gtag != tag:
            print(f'WARN {scan_id}: grid tag {gtag} vs {tag}')

        # --- 5. areas, two scales
        cellof = {r['helios_pos']: r for r in map_rows if r['scan'] == scan_id}
        ppm_tag = side / hg.TAG_MM
        for pos in tpolys:
            row = by_key.get((s['round'], f'PS_Tray_{tray}', pos))
            if row is None:
                continue
            nan_row = not isinstance(row['AREA_PX'], float) or row['AREA_PX'] != row['AREA_PX']
            no_pot = str(row.get('Plant Info')) == 'Reanalyse generated plant'
            m = cellof.get(pos, {})
            cell = m.get('cell', '')
            flags = []
            if cell == 'A1':
                flags.append('tag_cell_excluded')
            if m.get('uncertain'):
                flags.append('map_uncertain')
            if nan_row:
                flags.append('helios_nan')
                if no_pot:
                    flags.append('no_pot')      # position with no pot: left out
            elif row['AREA_PX'] == 0:
                flags.append('zero_area')
            apx_row = 0 if nan_row else row['AREA_PX']   # a planted NaN counts as 0 only after the mask there is checked to be empty
            for src, mm2px in (('own', psx * psy), ('tag', 1 / ppm_tag ** 2)):
                area_rows.append(dict(
                    source='helios', method='exg_helios', scale_source=src, date=s['date'],
                    view_id=f'helios_{scan_id}', view_time_utc=s['utc'].strftime('%Y-%m-%dT%H:%M:%S+00:00'),
                    role='helios', tray_tag=tag, cell=cell, area_px=int(apx_row),
                    mm2_per_px=f'{mm2px:.8g}', area_mm2=f'{apx_row * mm2px:.4f}',
                    flags=';'.join(flags), helios_pos=pos))

    def write(name, rows):
        keys = []
        for r in rows:
            for k in r:
                if k not in keys:
                    keys.append(k)
        with open(os.path.join(a.out, name), 'w', newline='') as f:
            w = csv.DictWriter(f, keys); w.writeheader(); w.writerows(rows)
        print(name, len(rows))

    write('helios_export_check.csv', check_rows)
    write('helios_scale.csv', scale_rows)
    write('helios_cell_map.csv', map_rows)
    write('helios_areas.csv', area_rows)
    ok = sum(r['status'] == 'pass' for r in check_rows)
    print(f'scans {len(scans)}; checks pass {ok}/{len(check_rows)}; '
          f'px ok {sum(r.get("px_ok", 0) or 0 for r in check_rows)}, mm ok {sum(r.get("mm_ok", 0) or 0 for r in check_rows)}')
    print(f'map uncertain rows {sum(r["uncertain"] for r in map_rows)}, '
          f'identity rows {sum(r.get("identity", 0) for r in map_rows)}')
    ppm = [r['tag_px_per_mm'] for r in scale_rows if 'tag_px_per_mm' in r]
    print(f'tag px/mm min {min(ppm)} max {max(ppm)} n {len(ppm)}')


if __name__ == '__main__':
    main()
