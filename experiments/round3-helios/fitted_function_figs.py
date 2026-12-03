"""Figure for metrology log 35.11, from fitted_function_per_plant.csv and heldout_cutoff.csv.

left_out.png  per plant, left out: IoU and area ratio, rig and Helios, 35.11 (fitted function, filled)
              beside 35.10 (fixed rule, cutoff tuned, hollow)

Needs matplotlib (the worktree's .venv has none): python3 fitted_function_figs.py
"""
import csv
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.expanduser('~/temp.nobackup/scratch/589-camera-comparison/fitted-function')
INK, MUTED, GRID = '#1a1a1a', '#5c5c5c', '#e3e3e3'
COL = {'rig': '#257de0', 'helios': '#f47230'}
MARK = {'rig': 'o', 'helios': 's'}
NAME = {'rig': 'Rig', 'helios': 'Helios'}

new = {}
for r in csv.DictReader(open(os.path.join(HERE, 'fitted_function_per_plant.csv'))):
    if r['fit'] == 'left out':
        new[(r['camera'], (int(r['tray']), r['cell']))] = dict(iou=float(r['iou']), ratio=float(r['ratio']))
old = {}
for r in csv.DictReader(open(os.path.join(HERE, 'heldout_cutoff.csv'))):
    if r['step'] == '2 per plant':
        t, c = r['what'].split()[1:3]
        parts = r['note'].split(';')[0].split()
        old[(r['camera'], (int(t), c))] = dict(iou=float(parts[2]), ratio=float(parts[4]))
plants = sorted({p for _, p in new}, key=lambda p: (p[1], p[0]))

plt.rcParams.update({'font.size': 13, 'axes.edgecolor': MUTED, 'axes.labelcolor': INK,
                     'xtick.color': MUTED, 'ytick.color': INK, 'axes.spines.top': False,
                     'axes.spines.right': False})
fig, axes = plt.subplots(1, 2, figsize=(13, 6.2), sharey=True)
for ax, key, xlabel in ((axes[0], 'iou', 'IoU with the hand outline (higher is better)'),
                        (axes[1], 'ratio', 'Mask area ÷ outline area (1.0 = same area)')):
    for i, p in enumerate(plants):
        for cam, dy in (('rig', -0.17), ('helios', 0.17)):
            y = i + dy
            a, b = old[(cam, p)][key], new[(cam, p)][key]
            ax.plot([a, b], [y, y], color=GRID, lw=2, zorder=1)
            ax.scatter([a], [y], s=70, marker=MARK[cam], facecolor='white', edgecolor=COL[cam], lw=2, zorder=3)
            ax.scatter([b], [y], s=95, marker=MARK[cam], color=COL[cam], edgecolor='white', lw=1.5, zorder=4)
    if key == 'ratio':
        ax.axvline(1.0, color=MUTED, lw=1, ls='--', zorder=0)
    ax.set_xlabel(xlabel)
    ax.grid(axis='x', color=GRID, lw=1)
    ax.set_axisbelow(True)
axes[0].set_yticks(range(len(plants)))
axes[0].set_yticklabels([f'tray {t} {c}' for t, c in plants])
axes[0].invert_yaxis()
handles = []
for cam in ('rig', 'helios'):
    handles.append(Line2D([], [], ls='', marker=MARK[cam], ms=9, color=COL[cam], label=f'{NAME[cam]}, 35.11 fitted function'))
    handles.append(Line2D([], [], ls='', marker=MARK[cam], ms=9, mfc='white', mec=COL[cam], mew=2,
                          label=f'{NAME[cam]}, 35.10 fixed rule'))
fig.legend(handles=handles, loc='upper center', ncol=4, frameon=False, fontsize=12, bbox_to_anchor=(0.5, 0.995))
fig.suptitle('Each plant scored with the function fitted on the other 8 (12 Nov 2026, 9 plants)',
             y=0.93, fontsize=14, color=INK)
fig.tight_layout(rect=(0, 0, 1, 0.89))
os.makedirs(OUT, exist_ok=True)
fig.savefig(os.path.join(OUT, 'left_out.png'), dpi=110)
print('wrote', os.path.join(OUT, 'left_out.png'))
