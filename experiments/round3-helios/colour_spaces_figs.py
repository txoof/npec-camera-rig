"""Figure for metrology log 35.13, from colour_spaces_per_plant.csv.

left_out.png  per plant, left out: IoU and area ratio, four rules, rig (top row) and Helios (bottom row).
Needs matplotlib (the worktree's .venv has none): python3 colour_spaces_figs.py
"""
import csv
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.expanduser('~/temp.nobackup/scratch/589-camera-comparison/colour-spaces')
INK, MUTED, GRID = '#1a1a1a', '#5c5c5c', '#e3e3e3'
RULES = ['reference', 'lab_a', 'hue', 'cr']
NAME = {'reference': '(4G-3B-R)/(R+G+B)', 'lab_a': 'CIELAB a*', 'hue': 'HSV hue band', 'cr': 'YCrCb Cr'}
COL = {'reference': '#1a1a1a', 'lab_a': '#d1495b', 'hue': '#2e8b57', 'cr': '#8a5cc2'}
MARK = {'reference': 'o', 'lab_a': 's', 'hue': '^', 'cr': 'D'}
CAM = {'rig': 'Rig (12 Nov before photos)', 'helios': 'Helios (FishEyeCorrected)'}

d = {}
for r in csv.DictReader(open(os.path.join(HERE, 'colour_spaces_per_plant.csv'))):
    if r['fit'] == 'left out':
        d[(r['camera'], r['rule'], (int(r['tray']), r['cell']))] = dict(iou=float(r['iou']), ratio=float(r['ratio']))
plants = sorted({k[2] for k in d}, key=lambda p: (p[1], p[0]))

plt.rcParams.update({'font.size': 13, 'axes.edgecolor': MUTED, 'axes.labelcolor': INK, 'xtick.color': MUTED,
                     'ytick.color': INK, 'axes.spines.top': False, 'axes.spines.right': False})
fig, axes = plt.subplots(2, 2, figsize=(13, 11), sharey=True)
for row, cam in enumerate(('rig', 'helios')):
    for col, (key, xlabel) in enumerate((('iou', 'IoU with the hand outline (higher is better)'),
                                         ('ratio', 'Mask area ÷ outline area (1.0 = same area), log scale'))):
        ax = axes[row][col]
        for i, p in enumerate(plants):
            for j, rule in enumerate(RULES):
                y = i + (j - 1.5) * 0.17
                ax.scatter([d[(cam, rule, p)][key]], [y], s=60, marker=MARK[rule], color=COL[rule],
                           edgecolor='white', lw=1, zorder=3)
        if key == 'ratio':
            ax.set_xscale('log')
            ax.axvline(1.0, color=MUTED, lw=1, ls='--', zorder=0)
            ax.set_xticks([0.25, 0.5, 1, 2, 4, 8, 16, 32])
            ax.get_xaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())
            ax.minorticks_off()
        ax.set_xlabel(xlabel)
        ax.set_title(CAM[cam] if col == 0 else '', loc='left', fontsize=13, color=INK)
        ax.grid(axis='x', color=GRID, lw=1)
        ax.set_axisbelow(True)
    axes[row][0].set_yticks(range(len(plants)))
    axes[row][0].set_yticklabels([f'tray {t} {c}' for t, c in plants])
axes[0][0].invert_yaxis()
handles = [Line2D([], [], ls='', marker=MARK[r], ms=9, color=COL[r], label=NAME[r]) for r in RULES]
fig.legend(handles=handles, loc='upper center', ncol=4, frameon=False, fontsize=12, bbox_to_anchor=(0.5, 0.995))
fig.suptitle('Each plant scored with the cutoff or band chosen on the other 8 (12 Nov 2026, 9 plants)',
             y=0.955, fontsize=14, color=INK)
fig.tight_layout(rect=(0, 0, 1, 0.93))
os.makedirs(OUT, exist_ok=True)
fig.savefig(os.path.join(OUT, 'left_out.png'), dpi=110)
print('wrote', os.path.join(OUT, 'left_out.png'))
