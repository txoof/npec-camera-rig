"""Figures 1 and 2 of 35.12 from all_plants.csv and all_plants_results.csv (system python3, matplotlib).
    python3 all_plants_figs.py
"""
import csv
import os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.expanduser('~/temp.nobackup/scratch/589-camera-comparison/all-plants')
rows = list(csv.DictReader(open(f'{HERE}/all_plants.csv')))
for r in rows:
    for k in ('mean_before_mm2', 'diff_before_pct', 'diff_after_pct', 'diff_before_mm2', 'diff_after_mm2'):
        r[k] = float(r[k])
    r['tuning_plant'] = int(r['tuning_plant']); r['size_group'] = int(r['size_group'])
STYLE = {'2026-11-06': ('#d55e00', 'o', '6 November'), '2026-11-12': ('#0072b2', 's', '12 November')}

fig, axs = plt.subplots(1, 2, figsize=(15, 6.5), sharey=True)
for ax, p, title in zip(axs, ('before', 'after'), ('Rig before photo against Helios', 'Rig after photo against Helios')):
    for d, (c, m, lab) in STYLE.items():
        sub = [r for r in rows if r['date'] == d]
        ax.scatter([r['mean_before_mm2'] for r in sub], [r[f'diff_{p}_pct'] for r in sub], c=c, marker=m, s=34,
                   alpha=.8, label=f'{lab} ({len(sub)} plants)')
    t = [r for r in rows if r['tuning_plant']]
    ax.scatter([r['mean_before_mm2'] for r in t], [r[f'diff_{p}_pct'] for r in t], s=190, facecolors='none',
               edgecolors='black', linewidths=1.8, label='ringed: the 9 plants the cutoffs were tuned on')
    med = np.median([r[f'diff_{p}_pct'] for r in rows])
    ax.axhline(0, color='grey', lw=1)
    ax.axhline(med, color='black', ls='--', lw=1.2, label=f'median of all 240: {med:.1f}%')
    ax.set_title(title, fontsize=13)
    ax.set_xlabel('mean of rig before and Helios area of the plant (mm2)', fontsize=12)
    ax.grid(alpha=.3)
axs[0].set_ylabel('rig area / Helios area - 1  (percent)', fontsize=12)
axs[0].legend(loc='lower right', fontsize=10)
fig.suptitle('35.12: difference between the rig and Helios, plant by plant, 240 plants', fontsize=14)
fig.tight_layout()
fig.savefig(f'{OUT}/difference_plot.png', dpi=130)

# per size
groups = sorted({r['size_group'] for r in rows})
fig, (ax, tx) = plt.subplots(2, 1, figsize=(11, 9), gridspec_kw={'height_ratios': [3, 1.6]})
w = 0.38
cells = []
for i, g in enumerate(groups):
    sub = [r for r in rows if r['size_group'] == g]
    lo, hi = min(r['mean_before_mm2'] for r in sub), max(r['mean_before_mm2'] for r in sub)
    row = [f'{g}', f'{lo:.0f} to {hi:.0f}', f'{len(sub)}']
    for j, (p, col, lab) in enumerate((('before', '#d55e00', 'rig before'), ('after', '#009e73', 'rig after'))):
        v = np.array([r[f'diff_{p}_pct'] for r in sub])
        x = i + (j - .5) * w
        ax.bar(x, np.median(v), w * .9, color=col, label=lab if i == 0 else None)
        ax.vlines(x, v.min(), v.max(), color='black', lw=1.5)
        ax.scatter([x] * len(v), v, s=8, color='black', alpha=.4, zorder=3)
        row.append(f'{np.median(v):.1f}  ({v.min():.0f} to {v.max():.0f})')
    cells.append(row)
ax.axhline(0, color='grey', lw=1)
ax.set_xticks(range(len(groups))); ax.set_xticklabels([f'size group {g}' for g in groups], fontsize=12)
ax.set_ylabel('rig area / Helios area - 1  (percent)\nbar: median; line: lowest to highest', fontsize=11)
ax.set_title('35.12: difference by plant size (groups of 60 plants, by mean area of rig before and Helios)', fontsize=13)
ax.legend(fontsize=11); ax.grid(alpha=.3, axis='y')
tx.axis('off')
tb = tx.table(cellText=cells, colLabels=['size group', 'mean area (mm2)', 'plants', 'rig before:\nmedian (range), %',
                                          'rig after:\nmedian (range), %'], loc='center', cellLoc='center')
tb.auto_set_font_size(False); tb.set_fontsize(11); tb.scale(1, 2.4)
fig.tight_layout()
fig.savefig(f'{OUT}/difference_by_size.png', dpi=130)
