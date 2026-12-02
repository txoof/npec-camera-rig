"""Figures of 35.16 from otsu_cells.csv (system python3, matplotlib).  python3 otsu_cells_figs.py"""
import csv
import os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.expanduser('~/temp.nobackup/scratch/589-camera-comparison/otsu')
os.makedirs(OUT, exist_ok=True)
rows = list(csv.DictReader(open(f'{HERE}/otsu_cells.csv')))
for r in rows:
    for k in list(r):
        if k not in ('date', 'cell'):
            r[k] = float(r[k]) if r[k] != '' else float('nan')
    r['g'] = int(r['size_group_3512'])
    for n in 'ah':
        for p in ('before', 'after'):
            r[f'd_{p}_{n}'] = 100 * (r[f'rig_{p}_mm2_{n}'] / r[f'helios_mm2_{n}'] - 1)
        r[f'mean_{n}'] = (r[f'rig_before_mm2_{n}'] + r[f'helios_mm2_{n}']) / 2
STYLE = {'2026-11-06': ('#d55e00', 'o', '6 November'), '2026-11-12': ('#0072b2', 's', '12 November')}
NAME = {'a': '(4G - 3B - R) / (R + G + B)', 'h': 'HSV hue'}
YLO, YHI = -100, 130

for n in 'ah':
    fig, axs = plt.subplots(1, 2, figsize=(15, 6.5), sharey=True)
    for ax, p, title in zip(axs, ('before', 'after'), ('Rig before photo against Helios', 'Rig after photo against Helios')):
        k = f'd_{p}_{n}'
        for d, (c, m, lab) in STYLE.items():
            sub = [r for r in rows if r['date'] == d]
            ax.scatter([r[f'mean_{n}'] for r in sub], [min(r[k], YHI) for r in sub], c=c, marker=m, s=34, alpha=.8,
                       label=f'{lab} ({len(sub)} plants)')
        t = [r for r in rows if r['tuning_plant'] == 1]
        ax.scatter([r[f'mean_{n}'] for r in t], [min(r[k], YHI) for r in t], s=190, facecolors='none', edgecolors='black',
                   linewidths=1.8, label='ringed: the 9 outlined plants (12 Nov)')
        off = sum(1 for r in rows if r[k] > YHI)
        med = np.median([r[k] for r in rows])
        ax.axhline(0, color='grey', lw=1)
        ax.axhline(med, color='black', ls='--', lw=1.2, label=f'median of all 240: {med:.1f}%')
        ax.set_ylim(YLO, YHI + 8)
        ax.set_xscale('log')
        ax.set_title(title + (f' ({off} plants above +{YHI}% drawn at the top edge)' if off else ''), fontsize=12)
        ax.set_xlabel('mean of rig before and Helios area of the plant, this number (mm2, log scale)', fontsize=12)
        ax.grid(alpha=.3)
    axs[0].set_ylabel('rig area / Helios area - 1  (percent)', fontsize=12)
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h, l, loc='lower center', ncol=4, fontsize=10)
    fig.suptitle(f'35.16: rig against Helios, plant by plant, 240 plants, Otsu cutoff per cell on {NAME[n]}', fontsize=14)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(f'{OUT}/difference_plot_{n}.png', dpi=130)
    plt.close(fig)

SRCS = (('rule3512', '35.12: tuned rule', lambda r, p: r[f'rule3512_diff_{p}_pct']),
        ('hue3515', '35.15: tuned hue band', lambda r, p: r[f'hue3515_diff_{p}_pct']),
        ('a', '35.16: Otsu on (4G-3B-R)/(R+G+B)', lambda r, p: r[f'd_{p}_a']),
        ('h', '35.16: Otsu on hue', lambda r, p: r[f'd_{p}_h']))
fig, axs = plt.subplots(2, 4, figsize=(22, 9.5), gridspec_kw={'height_ratios': [3, 1.5]})
for col, (src, title, fn) in enumerate(SRCS):
    ax, tx = axs[0][col], axs[1][col]
    cells = []
    for g in range(1, 5):
        sub = [r for r in rows if r['g'] == g]
        row = [f'{g}']
        for j, (p, c, lab) in enumerate((('before', '#d55e00', 'rig before'), ('after', '#009e73', 'rig after'))):
            v = np.array([fn(r, p) for r in sub])
            x = g - 1 + (j - .5) * .38
            ax.bar(x, np.median(v), .34, color=c, label=lab if g == 1 else None)
            ax.vlines(x, max(v.min(), YLO), min(v.max(), YHI), color='black', lw=1.5)
            ax.scatter([x] * len(v), np.clip(v, YLO, YHI), s=8, color='black', alpha=.4, zorder=3)
            row.append(f'{np.median(v):.1f} ({v.min():.0f} to {v.max():.0f})')
        cells.append(row)
    ax.axhline(0, color='grey', lw=1)
    ax.set_ylim(YLO, YHI)
    ax.set_xticks(range(4)); ax.set_xticklabels([f'group {g}' for g in range(1, 5)])
    ax.set_title(title, fontsize=12); ax.grid(alpha=.3, axis='y'); ax.legend(fontsize=9, loc='upper right')
    if col == 0:
        ax.set_ylabel('rig area / Helios area - 1 (percent)\nbar: median; line: lowest to highest (clipped)')
    tx.axis('off')
    tb = tx.table(cellText=cells, colLabels=['group', 'rig before:\nmedian (range), %', 'rig after:\nmedian (range), %'],
                  loc='center', cellLoc='center')
    tb.auto_set_font_size(False); tb.set_fontsize(9); tb.scale(1, 2.0)
fig.suptitle('Difference by plant size: the same 4 groups of 60 plants (35.12 groups) under four rules', fontsize=14)
fig.tight_layout()
fig.savefig(f'{OUT}/difference_by_size.png', dpi=110)
