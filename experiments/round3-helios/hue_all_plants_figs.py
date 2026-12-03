"""Figures of 35.15 from hue_all_plants.csv (system python3, matplotlib).
    python3 hue_all_plants_figs.py
Writes difference_plot.png and difference_by_size.png in the scratch folder.
"""
import csv
import os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.expanduser('~/temp.nobackup/scratch/589-camera-comparison/hue-all-plants')
os.makedirs(OUT, exist_ok=True)
rows = list(csv.DictReader(open(f'{HERE}/hue_all_plants.csv')))
for r in rows:
    for k in ('rig_before_mm2', 'helios_mm2', 'diff_before_pct', 'diff_after_pct', 'old_diff_before_pct',
              'old_diff_after_pct'):
        r[k] = float(r[k])
    r['mean'] = (r['rig_before_mm2'] + r['helios_mm2']) / 2
    r['tuning_plant'] = int(r['tuning_plant'])
    r['g'] = int(r['size_group_3512'])
STYLE = {'2026-11-06': ('#d55e00', 'o', '6 November'), '2026-11-12': ('#0072b2', 's', '12 November')}
YLO, YHI = -70, 130

fig, axs = plt.subplots(1, 2, figsize=(15, 6.5), sharey=True)
for ax, p, title in zip(axs, ('before', 'after'), ('Rig before photo against Helios', 'Rig after photo against Helios')):
    k = f'diff_{p}_pct'
    for d, (c, m, lab) in STYLE.items():
        sub = [r for r in rows if r['date'] == d]
        ax.scatter([r['mean'] for r in sub], [min(r[k], YHI) for r in sub], c=c, marker=m, s=34, alpha=.8,
                   label=f'{lab} ({len(sub)} plants)')
    t = [r for r in rows if r['tuning_plant']]
    ax.scatter([r['mean'] for r in t], [r[k] for r in t], s=190, facecolors='none', edgecolors='black',
               linewidths=1.8, label='ringed: the 9 plants the bands were tuned on')
    off = sum(1 for r in rows if r[k] > YHI)
    med = np.median([r[k] for r in rows])
    ax.axhline(0, color='grey', lw=1)
    ax.axhline(med, color='black', ls='--', lw=1.2, label=f'median of all 240: {med:.1f}%')
    ax.set_ylim(YLO, YHI + 8)
    ax.set_title(f'{title}' + (f' ({off} plants above +{YHI}% drawn at the top edge)' if off else ''), fontsize=12)
    ax.set_xlabel('mean of rig before and Helios area of the plant, hue band (mm2)', fontsize=12)
    ax.grid(alpha=.3)
axs[0].set_ylabel('rig area / Helios area - 1  (percent)', fontsize=12)
axs[0].legend(loc='lower right', fontsize=10)
fig.suptitle('35.15: difference between the rig and Helios under the hue band, plant by plant, 240 plants', fontsize=14)
fig.tight_layout()
fig.savefig(f'{OUT}/difference_plot.png', dpi=130)

fig, axs = plt.subplots(2, 2, figsize=(15, 9.5), gridspec_kw={'height_ratios': [3, 1.5]})
for col, (src, title) in enumerate((('old', '35.12: rule (4G - 3B - R) / (R + G + B)'), ('new', '35.15: hue band'))):
    ax, tx = axs[0][col], axs[1][col]
    cells = []
    for g in range(1, 5):
        sub = [r for r in rows if r['g'] == g]
        lo, hi = min(r['mean'] for r in sub), max(r['mean'] for r in sub)
        row = [f'{g}', f'{len(sub)}']
        for j, (p, c, lab) in enumerate((('before', '#d55e00', 'rig before'), ('after', '#009e73', 'rig after'))):
            v = np.array([r[f'diff_{p}_pct'] if src == 'new' else r[f'old_diff_{p}_pct'] for r in sub])
            x = g - 1 + (j - .5) * .38
            ax.bar(x, np.median(v), .34, color=c, label=lab if g == 1 else None)
            ax.vlines(x, max(v.min(), YLO), min(v.max(), YHI), color='black', lw=1.5)
            ax.scatter([x] * len(v), np.clip(v, YLO, YHI), s=8, color='black', alpha=.4, zorder=3)
            row.append(f'{np.median(v):.1f}  ({v.min():.0f} to {v.max():.0f})')
        cells.append(row)
    ax.axhline(0, color='grey', lw=1)
    ax.set_ylim(YLO, YHI)
    ax.set_xticks(range(4)); ax.set_xticklabels([f'size group {g}' for g in range(1, 5)])
    ax.set_title(title, fontsize=13); ax.grid(alpha=.3, axis='y'); ax.legend(fontsize=10, loc='upper right')
    ax.set_ylabel('rig area / Helios area - 1 (percent)\nbar: median; line: lowest to highest (clipped to the axis)')
    tx.axis('off')
    tb = tx.table(cellText=cells, colLabels=['size group\n(35.12 plants)', 'plants', 'rig before:\nmedian (range), %',
                                              'rig after:\nmedian (range), %'], loc='center', cellLoc='center')
    tb.auto_set_font_size(False); tb.set_fontsize(10); tb.scale(1, 2.0)
fig.suptitle('Difference by plant size: the same 4 groups of 60 plants under each rule (groups fixed in 35.12)', fontsize=14)
fig.tight_layout()
fig.savefig(f'{OUT}/difference_by_size.png', dpi=130)
