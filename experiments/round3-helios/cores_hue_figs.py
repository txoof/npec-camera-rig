"""Figures of 35.17 (pictures 4 and 5) from cores_hue.csv and cores_hue_tune.csv (system python3, matplotlib).
    python3 cores_hue_figs.py
Writes difference_plot.png, difference_by_size.png and iou_against_core_cutoff.png in the scratch folder.
"""
import csv
import os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.expanduser('~/temp.nobackup/scratch/589-camera-comparison/cores-hue')
os.makedirs(OUT, exist_ok=True)
rows = list(csv.DictReader(open(f'{HERE}/cores_hue.csv')))
for r in rows:
    for k in list(r):
        if k not in ('date', 'cell'):
            r[k] = float(r[k])
    h = r['helios_mm2']
    for p in ('before', 'after'):
        r[f'd_{p}'] = 100 * (r[f'rig_{p}_mm2'] / h - 1) if h > 0 else float('nan')
    r['mean'] = (r['rig_before_mm2'] + h) / 2
    r['g'] = int(r['size_group_3512'])
ch = {r['camera']: r for r in csv.DictReader(open(f'{HERE}/cores_hue_choice.csv'))}
STYLE = {'2026-11-06': ('#d55e00', 'o', '6 November'), '2026-11-12': ('#0072b2', 's', '12 November')}
YLO, YHI = -70, 130

# ---- picture 4a: difference plot, as Figure 35.15a
fig, axs = plt.subplots(1, 2, figsize=(15, 6.5), sharey=True)
for ax, p, title in zip(axs, ('before', 'after'), ('Rig before photo against Helios', 'Rig after photo against Helios')):
    k = f'd_{p}'
    for d, (c, m, lab) in STYLE.items():
        sub = [r for r in rows if r['date'] == d and r[k] == r[k]]
        ax.scatter([r['mean'] for r in sub], [np.clip(r[k], YLO, YHI) for r in sub], c=c, marker=m, s=34, alpha=.8,
                   label=f'{lab} ({len(sub)} plants)')
    t = [r for r in rows if r['tuning_plant']]
    ax.scatter([r['mean'] for r in t], [r[k] for r in t], s=190, facecolors='none', edgecolors='black',
               linewidths=1.8, label='ringed: the 9 plants the band and cutoff were tuned on')
    off = sum(1 for r in rows if r[k] > YHI)
    low = sum(1 for r in rows if r[k] < YLO)
    med = np.nanmedian([r[k] for r in rows])
    nn = sum(1 for r in rows if r[k] == r[k])
    ax.axhline(0, color='grey', lw=1)
    ax.axhline(med, color='black', ls='--', lw=1.2, label=f'median of the {nn} plants with a Helios area above 0: {med:.1f}%')
    ax.set_ylim(YLO - 8, YHI + 8)
    note = []
    if off:
        note.append(f'{off} above +{YHI}% drawn at the top edge')
    if low:
        note.append(f'{low} below {YLO}% drawn at the bottom edge')
    ax.set_title(title + (f" ({'; '.join(note)})" if note else ''), fontsize=12)
    ax.set_xlabel('mean of rig before and Helios area of the plant, hue band grown from cores (mm2)', fontsize=12)
    ax.grid(alpha=.3)
axs[0].set_ylabel('rig area / Helios area - 1  (percent)', fontsize=12)
axs[0].legend(loc='lower right', fontsize=10)
fig.suptitle('35.17: difference between the rig and Helios under the hue band grown from cores, plant by plant, '
             f'240 plants ({240 - nn} with Helios area 0 have no ratio and are not drawn)', fontsize=14)
fig.tight_layout()
fig.savefig(f'{OUT}/difference_plot.png', dpi=130)
plt.close(fig)

# ---- picture 4b: per-size plot, 35.12 and 35.15 beside
SRCS = (('35.12: rule (4G - 3B - R) / (R + G + B)', lambda r, p: r[f'rule3512_diff_{p}_pct']),
        ('35.15: hue band', lambda r, p: r[f'hue3515_diff_{p}_pct']),
        ('35.17: hue band grown from cores', lambda r, p: r[f'd_{p}']))
fig, axs = plt.subplots(2, 3, figsize=(20, 9.5), gridspec_kw={'height_ratios': [3, 1.5]})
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
    ax.set_xticks(range(4)); ax.set_xticklabels([f'size group {g}' for g in range(1, 5)])
    ax.set_title(title, fontsize=13); ax.grid(alpha=.3, axis='y'); ax.legend(fontsize=10, loc='upper right')
    if col == 0:
        ax.set_ylabel('rig area / Helios area - 1 (percent)\nbar: median; line: lowest to highest (clipped to the axis)')
    tx.axis('off')
    tb = tx.table(cellText=cells, colLabels=['size group\n(35.12 plants)', 'plants with\na ratio', 'rig before:\nmedian (range), %',
                                              'rig after:\nmedian (range), %'], loc='center', cellLoc='center')
    tb.auto_set_font_size(False); tb.set_fontsize(10); tb.scale(1, 2.0)
fig.suptitle('Difference by plant size: the same 4 groups of 60 plants under each rule (groups fixed in 35.12)',
             fontsize=14)
fig.tight_layout()
fig.savefig(f'{OUT}/difference_by_size.png', dpi=120)
plt.close(fig)

# ---- picture 5: median IoU on the 9 plants against the core cutoff c
curve = {}
for r in csv.DictReader(open(f'{HERE}/cores_hue_tune.csv')):
    if r['step'] == 'curve':
        curve.setdefault(r['camera'], []).append((float(r['what'].split()[1]), float(r['value']),
                                                  float(r['note'].split()[-1])))
nocore = {}
for r in csv.DictReader(open(f'{HERE}/hue_all_plants_bands.csv')):
    nocore[r['camera']] = float(r['all9_iou'])
COL = {'rig': '#d55e00', 'helios': '#0072b2'}
NAME = {'rig': 'rig (before photo)', 'helios': 'Helios'}
fig, axs = plt.subplots(1, 2, figsize=(15, 6), sharex=True)
for cam, v in curve.items():
    v.sort()
    c, iou, rat = (np.array(x) for x in zip(*v))
    cc = float(ch[cam]['core_cutoff'])
    axs[0].plot(c, iou, color=COL[cam], marker='o', ms=4, label=f'{NAME[cam]}: band grown from cores')
    axs[0].axhline(nocore[cam], color=COL[cam], ls=':', lw=1.5, label=f'{NAME[cam]}: 35.15 band, no core rule '
                                                                        f'({nocore[cam]:.3f})')
    axs[0].axvline(cc, color=COL[cam], ls='--', lw=1.2, label=f'{NAME[cam]}: chosen c = {cc:+.2f}')
    axs[1].plot(c, rat, color=COL[cam], marker='o', ms=4, label=NAME[cam])
    axs[1].axvline(cc, color=COL[cam], ls='--', lw=1.2)
axs[0].set_ylabel('median IoU against the hand outlines, 9 plants', fontsize=12)
axs[1].set_ylabel('median ratio, mask pixels / outline pixels, 9 plants', fontsize=12)
axs[1].axhline(1, color='grey', lw=1)
for ax in axs:
    ax.set_xlabel('core cutoff c on (4G - 3B - R) / (R + G + B)', fontsize=12)
    ax.grid(alpha=.3)
axs[0].legend(fontsize=9, loc='lower left')
axs[1].legend(fontsize=10, loc='lower left')
fig.suptitle("35.17: the 9 outlined plants (12 Nov) against the core cutoff, each camera's all-9 hue band of 35.15",
             fontsize=14)
fig.tight_layout()
fig.savefig(f'{OUT}/iou_against_core_cutoff.png', dpi=130)
print('wrote figures in', OUT)
