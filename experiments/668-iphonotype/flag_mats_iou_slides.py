"""66_mats_iou_below08_s<k>.png: every cell (all trays, all contents, A1 tag excluded) with before-after mat IoU < 0.8,
lowest first, 6 pairs per 16:9 slide."""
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
WORD = {'plant': 'plant', 'square': 'flat square', 'empty_pot': 'empty pot'}
keep = pickle.load(open(OUT / 'cells.pkl', 'rb'))
rows = [r for r in csv.DictReader(open(OUT / 'mat_flags.csv')) if r['kind'] == 'move' and r['cell_content'] != 'tag'
        and r['iou'] != '' and float(r['iou']) < 0.8]
rows.sort(key=lambda r: float(r['iou']))
for f in FIG.glob('66_mats_iou_below08_s*.png'): f.unlink()


def crop(d, t, role, cell):
    w, m = keep[(d, t, role)][cell]
    im = cv2.cvtColor(w, cv2.COLOR_BGR2RGB).copy()
    cs, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
    cv2.drawContours(im, [c for c in cs if cv2.contourArea(c) > 150], -1, (255, 255, 0), 1)
    return im


PER = 6
pages = [rows[i:i + PER] for i in range(0, len(rows), PER)]
for k, pg in enumerate(pages, 1):
    fig = plt.figure(figsize=(19.2, 10.8), dpi=100)
    fig.suptitle(f'Cells whose blue-mat overlap before and after the trip to Helios is below 0.8 (IoU < 0.8), lowest first \u2014 slide {k} of {len(pages)}',
                 fontsize=22, y=0.975)
    gs = fig.add_gridspec(2, 3, left=0.02, right=0.98, top=0.9, bottom=0.02, hspace=0.18, wspace=0.06)
    for i, r in enumerate(pg):
        d, t, cell = r['date'], int(r['tray']), r['cell']
        sub = gs[i // 3, i % 3].subgridspec(2, 2, height_ratios=[1, .26], wspace=0.04, hspace=0.02)
        for j, role in enumerate(('before', 'after')):
            ax = fig.add_subplot(sub[0, j]); ax.imshow(crop(d, t, role, cell)); ax.set_xticks([]); ax.set_yticks([])
            ax.set_title(role, fontsize=18)
        ax = fig.add_subplot(sub[1, :]); ax.axis('off')
        ax.text(0.5, 0.65, f'IoU {float(r["iou"]):.3f} \u2014\ntray {t}, cell {cell}, {DN[d]} \u2014 {WORD[r["cell_content"]]}',
                ha='center', va='center', fontsize=17, linespacing=1.3, fontweight='bold')
    name = f'66_mats_iou_below08_s{k}.png'
    fig.savefig(FIG / name); shutil.copy(FIG / name, SCR / name); plt.close(fig)
print(len(rows), len(pages), rows[0]['iou'], rows[-1]['iou'])
import collections; print(collections.Counter(r['cell_content'] for r in rows))
