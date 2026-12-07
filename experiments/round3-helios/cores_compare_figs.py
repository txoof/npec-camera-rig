"""Figures of 35.18 (picture 4) from cores_compare.csv (system python3, matplotlib).
    python3 cores_compare_figs.py
Writes difference_plot_rule_a.png, difference_plot_rule_b.png and difference_by_size.png in the scratch folder and in
docs/figures/35.18/.
"""
import csv
import os
import shutil

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.expanduser('~/temp.nobackup/scratch/589-camera-comparison/cores-compare')
FIG = os.path.normpath(os.path.join(HERE, '..', '..', 'docs', 'figures', '35.18'))
for d in (OUT, FIG):
    os.makedirs(d, exist_ok=True)
NAME = {'A': 'rule A: hue band grown from cores, c = −0.10', 'B': 'rule B: app grow from leaf cores'}
rows = list(csv.DictReader(open(f'{HERE}/cores_compare.csv')))
for r in rows:
    for k in list(r):
        if k not in ('date', 'cell') and not k.endswith('_source'):
            r[k] = float(r[k])
    for s in ('A', 'B'):
        h = r[f'helios_mm2_{s}']
        for p in ('before', 'after'):
            r[f'd{s}_{p}'] = 100 * (r[f'rig_{p}_mm2_{s}'] / h - 1) if h > 0 else float('nan')
        r[f'mean{s}'] = (r[f'rig_before_mm2_{s}'] + h) / 2
    r['g'] = int(r['size_group_3512'])
STYLE = {'2026-11-06': ('#d55e00', 'o', '6 November'), '2026-11-12': ('#0072b2', 's', '12 November')}
YLO, YHI = -70, 130


def save(fig, name, dpi):
    fig.savefig(f'{OUT}/{name}', dpi=dpi)
    shutil.copy(f'{OUT}/{name}', f'{FIG}/{name}')
    plt.close(fig)


# ---- picture 4a: difference plot for each rule, as Figure 35.15a
for s in ('A', 'B'):
    fig, axs = plt.subplots(1, 2, figsize=(15, 6.5), sharey=True)
    for ax, p, title in zip(axs, ('before', 'after'), ('Rig before photo against Helios',
                                                       'Rig after photo against Helios')):
        k = f'd{s}_{p}'
        for d, (c, m, lab) in STYLE.items():
            sub = [r for r in rows if r['date'] == d and r[k] == r[k]]
            ax.scatter([r[f'mean{s}'] for r in sub], [np.clip(r[k], YLO, YHI) for r in sub], c=c, marker=m, s=34,
                       alpha=.8, label=f'{lab} ({len(sub)} plants)')
        t = [r for r in rows if r['tuning_plant'] and r[k] == r[k]]
        ax.scatter([r[f'mean{s}'] for r in t], [np.clip(r[k], YLO, YHI) for r in t], s=190, facecolors='none',
                   edgecolors='black', linewidths=1.8,
                   label='ringed: the 9 outlined plants' + (' (rule A tuned on them)' if s == 'A' else
                                                            ' (rule B tunes nothing on them)'))
        off = sum(1 for r in rows if r[k] > YHI)
        low = sum(1 for r in rows if r[k] < YLO)
        nn = sum(1 for r in rows if r[k] == r[k])
        med = np.nanmedian([r[k] for r in rows])
        ax.axhline(0, color='grey', lw=1)
        ax.axhline(med, color='black', ls='--', lw=1.2,
                   label=f'median of the {nn} plants with a Helios area above 0: {med:.1f}%')
        ax.set_ylim(YLO - 8, YHI + 8)
        note = []
        if off:
            note.append(f'{off} above +{YHI}% drawn at the top edge')
        if low:
            note.append(f'{low} below {YLO}% drawn at the bottom edge')
        ax.set_title(title + (f"\n({'; '.join(note)})" if note else ''), fontsize=12)
        ax.set_xlabel(f'mean of rig before and Helios area of the plant under rule {s} (mm²)', fontsize=12)
        ax.grid(alpha=.3)
    axs[0].set_ylabel('rig area / Helios area − 1  (percent)', fontsize=12)
    axs[0].legend(loc='lower right', fontsize=10)
    fig.suptitle(f'35.18: difference between the rig and Helios plant by plant, {NAME[s]}, 240 plants'
                 + (f' ({240 - nn} with Helios area 0 not drawn)' if nn < 240 else ''), fontsize=14)
    fig.tight_layout()
    save(fig, f'difference_plot_rule_{s.lower()}.png', 130)

# ---- picture 4b: per-size plot with 35.12, 35.15, rule A and rule B
SRCS = (('35.12: rule (4G − 3B − R) / (R + G + B)', lambda r, p: r[f'rule3512_diff_{p}_pct']),
        ('35.15: hue band', lambda r, p: r[f'hue3515_diff_{p}_pct']),
        (NAME['A'], lambda r, p: r[f'dA_{p}']),
        (NAME['B'], lambda r, p: r[f'dB_{p}']))
fig, axs = plt.subplots(2, 4, figsize=(26, 9.5), gridspec_kw={'height_ratios': [3, 1.5]})
for col, (title, fn) in enumerate(SRCS):
    ax, tx = axs[0][col], axs[1][col]
    cells = []
    for g in range(1, 5):
        sub = [r for r in rows if r['g'] == g]
        row = [f'{g}', f"{sum(1 for r in sub if fn(r, 'before') == fn(r, 'before'))} of {len(sub)}"]
        for j, (p, c, lab) in enumerate((('before', '#d55e00', 'rig before'), ('after', '#009e73', 'rig after'))):
            v = np.array([fn(r, p) for r in sub])
            v = v[v == v]
            x = g - 1 + (j - .5) * .38
            ax.bar(x, np.median(v), .34, color=c, label=lab if g == 1 else None)
            ax.vlines(x, max(v.min(), YLO), min(v.max(), YHI), color='black', lw=1.5)
            ax.scatter([x] * len(v), np.clip(v, YLO, YHI), s=8, color='black', alpha=.4, zorder=3)
            row.append(f'{np.median(v):.1f}  ({v.min():.0f} to {v.max():.0f})')
        cells.append(row)
    ax.axhline(0, color='grey', lw=1)
    ax.set_ylim(YLO, YHI)
    ax.set_xticks(range(4))
    ax.set_xticklabels([f'size group {g}' for g in range(1, 5)])
    ax.set_title(title, fontsize=13)
    ax.grid(alpha=.3, axis='y')
    ax.legend(fontsize=10, loc='upper right')
    if col == 0:
        ax.set_ylabel('rig area / Helios area − 1 (percent)\nbar: median; line: lowest to highest (clipped to the axis)')
    tx.axis('off')
    tb = tx.table(cellText=cells, colLabels=['size group\n(35.12 plants)', 'plants with\na ratio',
                                              'rig before:\nmedian (range), %', 'rig after:\nmedian (range), %'],
                  loc='center', cellLoc='center')
    tb.auto_set_font_size(False)
    tb.set_fontsize(10)
    tb.scale(1, 2.0)
fig.suptitle('35.18: difference by plant size, the same 4 groups of 60 plants under each rule (groups fixed in 35.12)',
             fontsize=14)
fig.tight_layout()
save(fig, 'difference_by_size.png', 110)
print('wrote figures in', OUT, 'and', FIG)
