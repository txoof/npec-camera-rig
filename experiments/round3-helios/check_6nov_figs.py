"""Figure of 35.19 (picture 2) from check_6nov.csv (system python3, matplotlib).
    python3 check_6nov_figs.py
Per-plant ratio (mask pixels / hand-outline pixels) under rule A, 6 November against 12 November, rig before photo
and Helios. Writes ratio_6nov_vs_12nov_rule_a.png in the scratch folder and in docs/figures/35.19/.
"""
import csv
import os
import shutil

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.expanduser('~/temp.nobackup/scratch/589-camera-comparison/check-6nov')
FIG = os.path.normpath(os.path.join(HERE, '..', '..', 'docs', 'figures', '35.19'))
for d in (OUT, FIG):
    os.makedirs(d, exist_ok=True)
STYLE = {'2026-11-06': ('#d55e00', 'o', '6 November'), '2026-11-12': ('#0072b2', 's', '12 November')}
INK, GRID = '#222222', '#d9d9d9'

rows = [r for r in csv.DictReader(open(f'{HERE}/check_6nov.csv')) if r['is_square'] == '0']
plants = sorted({(int(r['tray']), r['cell']) for r in rows}, key=lambda p: (p[1], p[0]))
val = {(r['date'], r['camera'], int(r['tray']), r['cell']): float(r['A_ratio']) for r in rows}

fig, axes = plt.subplots(1, 2, figsize=(11, 5.6), sharey=True)
for ax, (camera, title) in zip(axes, (('rig', 'rig before photo'), ('helios', 'Helios'))):
    y = np.arange(len(plants))
    v6 = np.array([val[('2026-11-06', camera, *p)] for p in plants])
    v12 = np.array([val[('2026-11-12', camera, *p)] for p in plants])
    m12 = float(np.median(v12))
    ax.axvspan(0.97 * m12, 1.03 * m12, color='#eeeeee', zorder=0,
               label='within 3% of the 12 November median')
    for yy, a, b in zip(y, v6, v12):
        ax.plot([a, b], [yy, yy], color='#9a9a9a', lw=1.2, zorder=1)
    for date, v in (('2026-11-12', v12), ('2026-11-06', v6)):
        c, mk, lab = STYLE[date]
        ax.scatter(v, y, s=64, marker=mk, color=c, edgecolor='white', linewidth=1.5, zorder=3, label=lab)
        md = float(np.median(v))
        ax.axvline(md, color=c, ls='--', lw=1.5, zorder=2)
    ax.axvline(1.0, color=INK, lw=1.0, zorder=2)
    title += f'\nmedian: 6 November {np.median(v6):.3f}, 12 November {m12:.3f}'
    ax.set_yticks(y, [f'tray {t} {c}' for t, c in plants])
    ax.set_ylim(-0.6, len(plants) - 0.4)
    ax.set_title(title, fontsize=12, color=INK)
    ax.set_xlabel('mask pixels ÷ hand-outline pixels (rule A)', color=INK)
    ax.grid(axis='x', color=GRID, lw=0.6, zorder=0)
    ax.set_axisbelow(True)
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)
    ax.tick_params(colors=INK)
h, l = axes[0].get_legend_handles_labels()
fig.legend(h, l, loc='lower center', ncol=3, fontsize=10, frameon=False)
lo = min(min(val.values()), 0.85)
hi = max(max(val.values()), 1.05)
for ax in axes:
    ax.set_xlim(lo - 0.02, hi + 0.02)
fig.suptitle('35.19 picture 2: rule A, mask ÷ hand outline per plant, 6 November against 12 November\n'
             '9 plants, each scored against the outline drawn on its own picture; dashed lines are the medians; '
             'the thin black line is 1.0', fontsize=11, color=INK)
fig.tight_layout(rect=(0, 0.06, 1, 0.92))
name = 'ratio_6nov_vs_12nov_rule_a.png'
fig.savefig(f'{OUT}/{name}', dpi=130)
shutil.copy(f'{OUT}/{name}', f'{FIG}/{name}')
print('wrote', name)
