"""Figure 35.14a from flat_targets.csv (metrology log 35.14). Needs the system python3 (matplotlib)."""
import csv
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(HERE, 'flat_targets.csv'))))
for r in rows:
    for k in r:
        if k not in ('date', 'cell') and not k.endswith('_photo'):
            r[k] = float(r[k]) if r[k] != '' else float('nan')
ORDER = ['D2', 'A3', 'B3', 'C3', 'D3', 'A4', 'B4', 'C4', 'D4', 'A5', 'B5', 'C5']
SIZE = {r['cell']: int(r['size_class_mm']) for r in rows}
STYLE = {'2026-11-06': ('#d95f02', 'o', '6 Nov'), '2026-11-12': ('#1b4f9c', 's', '12 Nov')}
CLIPPED = {'A3', 'B4'}
xs = {c: i for i, c in enumerate(ORDER)}
fig, ax = plt.subplots(1, 3, figsize=(17, 5.4))
for a, (key, title) in zip(ax[:2], (('over_helios_1_pct', 'Area in mm2: rig / Helios - 1 (%)'),
                                      ('share_over_helios_1_pct', 'Share of the cell opening: rig / Helios - 1 (%)'))):
    for d, (col, mk, lab) in STYLE.items():
        sub = [r for r in rows if r['date'] == d]
        off = -0.12 if d == '2026-11-06' else 0.12
        a.scatter([xs[r['cell']] + off for r in sub], [r['rig_before_' + key] for r in sub], c=col, marker=mk, s=60,
                  label=f'{lab}, rig before')
        a.scatter([xs[r['cell']] + off for r in sub], [r['rig_after_' + key] for r in sub], facecolors='none',
                  edgecolors=col, marker=mk, s=60, linewidths=1.6, label=f'{lab}, rig after')
    a.axhline(0, color='k', lw=0.8)
    if key == 'over_helios_1_pct':
        a.axhline(-14.6, color='gray', ls='--', lw=1.2)
        a.text(11.4, -14.0, 'plants, rig before: median -14.6% (35.12)', ha='right', va='bottom', fontsize=9, color='gray')
    a.set_ylim(-20, 20)
    a.set_xticks(range(len(ORDER)))
    a.set_xticklabels([f'{c}\n{SIZE[c]}' + ('*' if c in CLIPPED else '') for c in ORDER], fontsize=9)
    a.set_xlabel('cell, and size of the square in mm (* fills the cell opening)', fontsize=9)
    a.set_title(title, fontsize=11)
    a.set_ylabel('percent')
    a.grid(axis='y', alpha=0.3)
ax[0].legend(fontsize=8, loc='lower left', ncol=2)
ax[0].text(0.01, 0.97, 'B5, 6 Nov: the Helios mask holds a flap of non-target pixels (see mask sheet)', transform=ax[0].transAxes,
           fontsize=7.5, va='top')
a = ax[2]
for d, (col, mk, lab) in STYLE.items():
    sub = [r for r in rows if r['date'] == d]
    a.scatter([r['rig_before_dist_from_centre'] for r in sub], [r['rig_before_share_over_helios_1_pct'] for r in sub], c=col,
              marker=mk, s=60, label=f'{lab}, rig before')
    for r in sub:
        a.annotate(r['cell'], (r['rig_before_dist_from_centre'], r['rig_before_share_over_helios_1_pct']), fontsize=7,
                   xytext=(3, 3), textcoords='offset points')
a.axhline(0, color='k', lw=0.8)
a.set_ylim(-20, 20)
a.set_xlabel('distance of the cell centre from the rig picture centre\n(fraction of half the diagonal)')
a.set_title('Share of the cell, rig before / Helios - 1 (%), by rig-picture distance', fontsize=11)
a.legend(fontsize=8)
a.grid(alpha=0.3)
fig.suptitle('Flat targets in tray 7: rig / Helios - 1, plant rule of 35.10 (filled = rig before, open = rig after)', fontsize=12)
fig.tight_layout()
out = os.path.expanduser('~/temp.nobackup/scratch/589-camera-comparison/flat-targets/rig_over_helios_by_position.png')
fig.savefig(out, dpi=110)
print(out)
