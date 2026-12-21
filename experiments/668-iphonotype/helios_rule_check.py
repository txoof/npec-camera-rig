"""#668 three-way step 2: Helios's stated rule against its delivered masks (plan section 3, H1 to H5), 16 Dec only.
Reads the Helios export (untrusted data, read only) and s1/helios_export_check.csv. Writes <out>/helios_rule_check.csv
(one row per position) and <out>/helios_rule_check.md (counts as computed; no interpretation).
H1 mask pixels in each position outline = AREA_PX (from helios_export_check.csv); H2 every NaN row has 0 mask px;
H3 non-black pixels of FishEyeMasked = PlantMask; H4 excess green 4G-3B-R >= 0.05 recomputed on FishEyeCorrected (RGB/255),
box median 10 x 10 on the binary mask, objects < 250 px and holes < 250 px removed, erosion 1 (3x3), border objects < 500 px
removed; compared with PlantMask per position (overlap = share of the delivered mask also found, IoU). Glare reduction is not
reproduced, so this shows whether the masks follow the stated rule, not an exact match. H5 area per position in objects of
250 to 2000 px (whole-picture connected objects), with those removed beside the delivered value.
    python helios_rule_check.py --export <dir> --s1 <dir> --out <dir> --date 2026-12-16"""
import argparse, csv, glob, os, sys
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from helios_export import read_xsel, mask_bool, read_xlsx


def remove_small(m, n, holes=False):
    src = (~m if holes else m).astype(np.uint8)
    k, lab, st, _ = cv2.connectedComponentsWithStats(src, connectivity=8)
    keep = np.zeros(k, bool); keep[1:] = st[1:, cv2.CC_STAT_AREA] >= n
    out = keep[lab]
    return (~out if holes else out) if not holes else ~(src.astype(bool) & ~out) & True


def border_filter(m, n):
    k, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=8)
    h, w = m.shape
    keep = np.ones(k, bool); keep[0] = False
    for i in range(1, k):
        x, y, ww, hh, a = st[i]
        if (x == 0 or y == 0 or x + ww == w or y + hh == h) and a < n: keep[i] = False
    return keep[lab]


def recompute(img_bgr):
    f = img_bgr.astype(np.float32) / 255.0
    b, g, r = f[:, :, 0], f[:, :, 1], f[:, :, 2]
    m = (4 * g - 3 * b - r) >= 0.05
    m = cv2.blur(m.astype(np.float32), (10, 10)) >= 0.5          # binary median, 10 x 10
    m = remove_small(m, 250)
    holes = remove_small(m, 250, holes=True)                       # fill holes < 250 px
    m = ~(~m & ~holes) if False else (m | ~holes)
    m = remove_small(m, 250)
    m = cv2.erode(m.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    return border_filter(m, 500)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--export', required=True); ap.add_argument('--s1', required=True)
    ap.add_argument('--out', required=True); ap.add_argument('--date', required=True)
    a = ap.parse_args()
    ana = os.path.join(a.export, 'RGB2', 'Analysis'); meas = os.path.join(a.export, 'RGB2', 'Measurement')
    chk = {(r['scan'], r['position']): r for r in csv.DictReader(open(os.path.join(a.s1, 'helios_export_check.csv')))}
    rows, h3 = [], []
    for p in sorted(glob.glob(os.path.join(ana, 'PlantMask', f'*_{a.date}_*_PlantMask.xsel'))):
        stem = os.path.basename(p).split('_RGB2_')[0]; tray = stem.split('_Tray_')[1]
        scan = f'{tray}_{a.date}'
        _, _, _, tpolys = read_xsel(glob.glob(os.path.join(ana, 'TrayMask', stem + '_RGB2_*_TrayMask.xsel'))[0])
        pm = mask_bool(os.path.join(ana, 'PlantMask', stem + '_RGB2_PlantMask.png'))
        fm = cv2.imread(os.path.join(meas, stem + '_RGB2_FishEyeMasked.png'))
        nonblack = (fm.max(axis=2) > 0)
        h3.append(dict(scan=scan, plantmask_px=int(pm.sum()), masked_nonblack_px=int(nonblack.sum()), differ_px=int((pm != nonblack).sum())))
        mine = recompute(cv2.imread(os.path.join(meas, stem + '_RGB2_FishEyeCorrected.png')))
        k, lab, st, _ = cv2.connectedComponentsWithStats(pm.astype(np.uint8), connectivity=8)
        size = np.zeros(k, int); size[:] = st[:, cv2.CC_STAT_AREA]
        mid = (size >= 250) & (size <= 2000); mid[0] = False
        for pos, poly in tpolys.items():
            fill = np.zeros(pm.shape, np.uint8); cv2.fillPoly(fill, [np.round(poly).astype(np.int32)], 1); fill = fill > 0
            c = chk[(scan, pos)]
            d = int(pm[fill].sum()); mine_px = int(mine[fill].sum()); inter = int((pm & mine & fill).sum()); uni = int(((pm | mine) & fill).sum())
            in_mid = int((pm & fill & mid[lab]).sum())
            rows.append(dict(scan=scan, position=pos, helios_area_px_xlsx=c['area_px_xlsx'], mask_px_in_outline=d,
                             h1_diff_px=c['diff_px'], h2_nan_row=int(c['area_px_xlsx'] == 'NaN'),
                             mine_px=mine_px, overlap_of_delivered=(inter / d if d else ''), iou=(inter / uni if uni else ''),
                             px_in_objects_250_2000=in_mid, px_without_those=d - in_mid))
    keys = list(rows[0])
    w = csv.DictWriter(open(os.path.join(a.out, 'helios_rule_check.csv'), 'w', newline=''), keys); w.writeheader(); w.writerows(rows)
    num = [r for r in rows if r['helios_area_px_xlsx'] != 'NaN']; nan = [r for r in rows if r['helios_area_px_xlsx'] == 'NaN']
    iou = np.array([r['iou'] for r in rows if r['iou'] != ''], float); ov = np.array([r['overlap_of_delivered'] for r in rows if r['overlap_of_delivered'] != ''], float)
    big = [r for r in num if r['mask_px_in_outline'] >= 1000]
    md = ['# Helios stated rule against delivered masks, ' + a.date, '',
          f"H1: positions with a number {len(num)}; mask px in outline = AREA_PX on {sum(r['h1_diff_px'] == '0' for r in num)}; largest absolute difference {max(abs(int(r['h1_diff_px'])) for r in num)} px.",
          f"H2: NaN rows {len(nan)}; with 0 mask px in the outline {sum(r['mask_px_in_outline'] == 0 for r in nan)}.",
          f"H3: scans {len(h3)}; FishEyeMasked non-black = PlantMask on {sum(r['differ_px'] == 0 for r in h3)}; largest difference {max(r['differ_px'] for r in h3)} px (of {max(r['plantmask_px'] for r in h3)} max mask px).",
          'H3 per scan: ' + '; '.join(f"{r['scan'].split('_')[0]} {r['differ_px']}" for r in h3),
          f"H4: recomputed rule vs delivered mask, all {len(iou)} positions with either mask non-empty: IoU median {np.median(iou):.3f}, middle half {np.percentile(iou,25):.3f} to {np.percentile(iou,75):.3f}; overlap of the delivered mask median {np.median(ov):.3f}. Positions with at least 1000 delivered px ({len(big)}): IoU median {np.median([r['iou'] for r in big]):.3f}. Total px: delivered {sum(r['mask_px_in_outline'] for r in rows)}, recomputed {sum(r['mine_px'] for r in rows)}.",
          f"H5: delivered px in objects of 250 to 2000 px: {sum(r['px_in_objects_250_2000'] for r in rows)} of {sum(r['mask_px_in_outline'] for r in rows)} px ({100*sum(r['px_in_objects_250_2000'] for r in rows)/sum(r['mask_px_in_outline'] for r in rows):.1f}%); positions where the value drops by more than 10% without them: {sum(1 for r in num if r['mask_px_in_outline'] and r['px_in_objects_250_2000'] > 0.1 * r['mask_px_in_outline'])} of {len(num)}.",
          'Pixel size AREA_MM / AREA_PX is one constant (0.010711 mm2 per px) on all rows with a number (helios_export_check.csv, mm_ok).']
    open(os.path.join(a.out, 'helios_rule_check.md'), 'w').write('\n'.join(md) + '\n'); print('\n'.join(md))


if __name__ == '__main__':
    main()
