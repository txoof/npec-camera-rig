"""66_mats_iou_sheet_p1/_p2.png: plant cells, trays 1-7 (tray 7 squares and empty pot left out) with before-after mat IoU > 0.8, lowest IoU first, cap 40."""
import csv, pickle, shutil
from pathlib import Path
import cv2, numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

OUT = Path.home() / 'temp.nobackup/npec-668-data/mats'
FIG = Path(__file__).resolve().parents[2] / 'docs/figures/66'
SCR = Path.home() / 'temp.nobackup/scratch/668-iphonotype'
DN = {'2026-11-06': '6 Nov', '2026-11-12': '12 Nov'}
keep = pickle.load(open(OUT / 'cells.pkl', 'rb'))
rows = [r for r in csv.DictReader(open(OUT / 'mat_flags.csv')) if r['kind'] == 'move' and r['tag_cell'] == '0'
        and r['cell_content'] == 'plant' and r['iou'] != '' and float(r['iou']) > 0.8]
rows.sort(key=lambda r: float(r['iou']))
CAP, PER = 40, 20
total = len(rows); shown = rows[:CAP]; omit = total - len(shown)
lo, hi = float(shown[0]['iou']), float(shown[-1]['iou'])


def crop(d, t, role, cell):
    w, m = keep[(d, t, role)][cell]
    im = cv2.cvtColor(w, cv2.COLOR_BGR2RGB).copy()
    cs, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
    cv2.drawContours(im, [c for c in cs if cv2.contourArea(c) > 150], -1, (255, 255, 0), 1)
    return im


pages = [shown[i:i + PER] for i in range(0, len(shown), PER)]
for pi, pg in enumerate(pages, 1):
    fig, axs = plt.subplots(len(pg), 3, figsize=(8.6, len(pg) * 1.75 + 1.3), gridspec_kw=dict(width_ratios=[1, 1, 2.1], wspace=0.04, hspace=0.18))
    for i, r in enumerate(pg):
        d, t, cell = r['date'], int(r['tray']), r['cell']
        for j, role in enumerate(('before', 'after')):
            ax = axs[i, j]; ax.imshow(crop(d, t, role, cell)); ax.set_xticks([]); ax.set_yticks([])
            if i == 0: ax.set_title(role, fontsize=11)
        ax = axs[i, 2]; ax.axis('off')
        ax.text(0, .5, f'IoU {float(r["iou"]):.3f} \u2014 tray {t}, cell {cell}, {DN[d]}', fontsize=14, fontweight='bold', va='center')
    fig.suptitle(f'Blue-mat plant cells (trays 1 to 7; the flat-square cells of tray 7 and empty pot D5 left out: not plants) with overlap before and after the trip to Helios above 0.8, lowest first\n'
                 f'Page {pi} of {len(pages)}: {len(pg)} cells; {len(shown)} of {total} cells shown (the {CAP} lowest), {omit} omitted. IoU range shown {lo:.3f} to {hi:.3f}.\n'
                 f'Each cell in the tray\'s own frame, same way up in both pictures (no flips); yellow line = mat outline.', fontsize=9.5, y=0.995, va='top')
    H = len(pg) * 1.75 + 1.3
    fig.subplots_adjust(top=1 - 1.1 / H, bottom=0.01)
    name = f'66_mats_iou_sheet_p{pi}.png'
    fig.savefig(FIG / name, dpi=90, bbox_inches='tight'); shutil.copy(FIG / name, SCR / name); plt.close(fig)
print(total, len(shown), omit, lo, hi)
