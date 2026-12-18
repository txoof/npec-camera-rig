"""Figures for flag_mats.py: 66_mats_change_map.png and 66_mats_flagged.png (reads mat_flags.csv, cells.pkl)."""
import csv, json, pickle, shutil
from pathlib import Path
import cv2, numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

OUT = Path.home() / 'temp.nobackup/npec-668-data/mats'
FIG = Path(__file__).resolve().parents[2] / 'docs/figures/66'
SCR = Path.home() / 'temp.nobackup/scratch/668-iphonotype'
FIG.mkdir(parents=True, exist_ok=True); SCR.mkdir(parents=True, exist_ok=True)
rows = list(csv.DictReader(open(OUT / 'mat_flags.csv')))
floor = json.load(open(OUT / 'floor.json'))['floor']
move = {(r['date'], int(r['tray']), r['cell']): r for r in rows if r['kind'] == 'move'}
SHORT = {'square': 'square', 'empty_pot': 'empty pot'}
DATES = ['2026-11-06', '2026-11-12']
DNAME = {'2026-11-06': '6 Nov', '2026-11-12': '12 Nov'}
COLS, ROWS = 'ABCD', '12345'


def save(fig, name):
    p = FIG / name
    fig.savefig(p, dpi=130, bbox_inches='tight')
    shutil.copy(p, SCR / name)
    plt.close(fig)


# ---- change map ----
fig, axs = plt.subplots(2, 7, figsize=(17, 6.6))
cmap = plt.get_cmap('viridis')
for ri, d in enumerate(DATES):
    for t in range(1, 8):
        ax = axs[ri, t - 1]
        for ci, c in enumerate(COLS):
            for rj, r in enumerate(ROWS):
                cell = c + r
                rec = move[(d, t, cell)]
                x, y = ci, rj
                if cell == 'A1':
                    ax.add_patch(Rectangle((x, y), 1, 1, fc='#dddddd', ec='white', lw=1))
                    ax.text(x + .5, y + .5, 'tag', ha='center', va='center', fontsize=9, color='#333')
                    continue
                if rec['cell_content'] in SHORT:
                    ax.add_patch(Rectangle((x, y), 1, 1, fc='#dddddd', ec='white', lw=1, hatch='//'))
                    ax.text(x + .5, y + .5, SHORT[rec['cell_content']] + (f"\n{float(rec['iou']):.2f}" if rec['iou'] else ''), ha='center', va='center', fontsize=7.5, color='#333')
                    continue
                v = float(rec['iou']) if rec['iou'] != '' else np.nan
                col = cmap(np.clip((v - 0.2) / 0.8, 0, 1)) if v == v else '#ffffff'
                ax.add_patch(Rectangle((x, y), 1, 1, fc=col, ec='white', lw=1))
                lum = 1 if (v == v and (v - 0.2) / 0.8 < 0.55) else 0
                ax.text(x + .5, y + .5, f'{v:.2f}' + ('*' if rec['flag'] == '1' else ''), ha='center', va='center',
                        fontsize=8.5, color='white' if lum else 'black', fontweight='bold' if rec['flag'] == '1' else 'normal')
                if rec['flag'] == '1':
                    ax.add_patch(Rectangle((x + .04, y + .04), .92, .92, fc='none', ec='#d62728', lw=2.8))
        ax.set_xlim(0, 4); ax.set_ylim(5, 0); ax.set_aspect('equal')
        ax.set_xticks(np.arange(4) + .5); ax.set_xticklabels(list(COLS), fontsize=8)
        ax.set_yticks(np.arange(5) + .5); ax.set_yticklabels(list(ROWS), fontsize=8)
        ax.tick_params(length=0)
        for s in ax.spines.values(): s.set_visible(False)
        ax.set_title(f'tray {t}, {DNAME[d]}', fontsize=10)
sm = plt.cm.ScalarMappable(cmap=cmap, norm=plt.Normalize(0.2, 1.0))
cb = fig.colorbar(sm, ax=axs, orientation='horizontal', fraction=0.035, pad=0.12, aspect=50)
cb.set_label('Overlap of the blue-mat area, before and after the trip to Helios (IoU: 1 = identical, 0 = no overlap; values below 0.2 shown as the darkest colour)')
fig.suptitle('Did the blue mats move between the rig photo before Helios and the photo after? Each tray cell, 6 Nov (top) and 12 Nov (bottom)', fontsize=12, y=0.97)
fig.text(0.5, -0.07, f'Red box and * = flagged plant cell: overlap below {floor:.3f}, the lowest overlap found between two undisturbed photos taken one minute apart just before the before-photo '
         f'(240 plant-cell comparisons). Grey hatched = tray 7 flat square or empty pot, not plants, not flagged (value shown). "tag" = cell A1, holds the tray tag (not compared). Columns A to D, rows 1 to 5; each tray in its own frame.',
         ha='center', fontsize=8.5, wrap=True)
save(fig, '66_mats_change_map.png')

# ---- flagged contact sheet ----
keep = pickle.load(open(OUT / 'cells.pkl', 'rb'))
flagged = sorted([k for k, r in move.items() if r['flag'] == '1'], key=lambda k: float(move[k]['iou']))
CAP = 24
shown = flagged[:CAP]
ncol = 3
nrow = max(1, int(np.ceil(len(shown) / ncol)))
fig = plt.figure(figsize=(ncol * 7.0, nrow * 3.1 + 1.0))
gs = fig.add_gridspec(nrow, ncol, hspace=0.12, wspace=0.12)
for i, (d, t, cell) in enumerate(shown):
    sub = gs[i // ncol, i % ncol].subgridspec(1, 3, width_ratios=[1, 1, .75], wspace=0.04)
    rec = move[(d, t, cell)]
    for j, role in enumerate(('before', 'after')):
        w, m = keep[(d, t, role)][cell]
        im = cv2.cvtColor(w, cv2.COLOR_BGR2RGB).copy()
        cs, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
        cs = [c for c in cs if cv2.contourArea(c) > 150]
        cv2.drawContours(im, cs, -1, (255, 255, 0), 1)
        ax = fig.add_subplot(sub[0, j]); ax.imshow(im); ax.set_xticks([]); ax.set_yticks([])
        ax.set_title(role, fontsize=10)
    ax = fig.add_subplot(sub[0, 2]); ax.set_xlim(0, 4); ax.set_ylim(5, 0); ax.set_aspect('equal')
    for ci, c in enumerate(COLS):
        for rj, r in enumerate(ROWS):
            ax.add_patch(Rectangle((ci, rj), 1, 1, fc='#c00' if c + r == cell else '#eee', ec='white'))
    ax.text(.5, .5, 'tag', ha='center', va='center', fontsize=6)
    ax.axis('off')
    ax.set_title(f'tray {t}, {DNAME[d]}\ncell {cell}\noverlap {float(rec["iou"]):.2f}\nmat {rec["mat_mm2_first"]}\u2192{rec["mat_mm2_second"]} mm\u00b2', fontsize=7.5, loc='left')
omit = len(flagged) - len(shown)
fig.suptitle(f'Plant cells where the blue mat overlap fell below the lowest overlap between undisturbed photos: before the trip to Helios (left), after (right), yellow line = mat outline\n'
             f'{len(shown)} of {len(flagged)} flagged plant cells shown (the lowest overlaps), {omit} omitted (cap {CAP}). Each cell is shown in the tray\'s own frame, same way up in both pictures; small map marks the cell (red), A1 = tag.',
             fontsize=10, y=0.97)
save(fig, '66_mats_flagged.png')
print('flagged', len(flagged), 'shown', len(shown))
