"""Pictures for metrology log 35.10, from heldout_cutoff_sweep.csv and heldout_cutoff.csv.

sweep.png          median IoU and median area ratio against the cutoff, rig and Helios, each plant faint
leave_one_out.png  per plant: scored with the all-9 cutoff and with the cutoff chosen on the other 8

Needs matplotlib (the worktree's .venv has none): python3 heldout_cutoff_figs.py
"""
import csv
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.ticker import FuncFormatter, MultipleLocator  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.expanduser('~/temp.nobackup/scratch/589-camera-comparison/heldout')
rows = list(csv.DictReader(open(os.path.join(HERE, 'heldout_cutoff_sweep.csv'))))
res = list(csv.DictReader(open(os.path.join(HERE, 'heldout_cutoff.csv'))))
CUTS = sorted({float(r['cutoff']) for r in rows})
PIC = {'rig': 'rig_before', 'helios': 'helios'}
NAME = {'rig': 'Rig (12 Nov before photos)', 'helios': 'Helios (FishEyeCorrected)'}
OLD = {'rig': [(-0.05, 'old rig cutoff: −0.05'), (0.10, 'shared cutoff: 0.10')], 'helios': [(0.10, 'old Helios cutoff: 0.10')]}
chosen = {r['camera']: float(r['value']) for r in res if r['step'] == '1' and r['what'].startswith('chosen')}
INK, MUTED, MED, PLANT = '#1a1a1a', '#5c5c5c', '#1f4e9c', '#b9bec7'

plt.rcParams.update({'font.size': 13, 'axes.edgecolor': MUTED, 'axes.labelcolor': INK,
                     'xtick.color': MUTED, 'ytick.color': MUTED, 'axes.spines.top': False,
                     'axes.spines.right': False})


def per_plant(camera):
    d = {}
    for r in rows:
        if r['picture'] == PIC[camera] and r['is_square'] == '0':
            d.setdefault((int(r['tray']), r['cell']), {})[float(r['cutoff'])] = (float(r['iou']), float(r['ratio']))
    return d


def best(d, plants):
    meds = [(np.median([d[p][c][0] for p in plants]), c) for c in CUTS]
    top = max(m for m, _ in meds)
    return [c for m, c in meds if m == top][0]


# ---------------------------------------------------------------- sweep_v2.png
MINUS = '−'
XLABEL = 'cutoff on (4G − 3B − R) / (R + G + B)'
TICK = FuncFormatter(lambda v, _: f'{(0.0 if abs(v) < 1e-9 else v):.1f}'.replace('-', MINUS))
SPOTS = [(x, y, ha, va) for y, va in ((0.98, 'top'), (0.75, 'center'), (0.5, 'center'), (0.25, 'center'), (0.02, 'bottom'))
         for x, ha in ((0.98, 'right'), (0.02, 'left'), (0.5, 'center'))]


def signed(v, fmt):
    return f'{v:{fmt}}'.replace('-', MINUS)


def touches_line(box, line):
    """True if any part of the line (or its marker) lies inside the box, in display pixels."""
    p = line.get_transform().transform(line.get_xydata())
    if len(p) == 1:
        dense = p
    else:
        t = np.linspace(0, 1, 80)[:, None, None]
        dense = (p[:-1][None] * (1 - t) + p[1:][None] * t).reshape(-1, 2)
    return bool(np.any((dense[:, 0] >= box.x0) & (dense[:, 0] <= box.x1)
                       & (dense[:, 1] >= box.y0) & (dense[:, 1] <= box.y1)))


def place_clear(ax, note):
    """Move a label to the first spot where its box (white box if it has one) covers no line and no other text."""
    fig = ax.figure
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    others = [t.get_window_extent(r) for t in ax.texts if t is not note]
    for x, y, ha, va in SPOTS:
        note.set_position((x, y))
        note.set_ha(ha)
        note.set_va(va)
        fig.canvas.draw()
        box = (note.get_bbox_patch() or note).get_window_extent(r)
        if any(touches_line(box, ln) for ln in ax.lines):
            continue
        if any(box.overlaps(o) for o in others):
            continue
        return
    raise SystemExit(f'no clear spot for {note.get_text()!r}')


fig, axes = plt.subplots(2, 2, figsize=(14, 12), sharex=True, dpi=110)
notes = []
for j, cam in enumerate(('rig', 'helios')):
    d = per_plant(cam)
    plants = sorted(d)
    c0 = chosen[cam]
    for i, (k, lab) in enumerate(((0, 'IoU with the hand outline'), (1, 'mask area / outline area'))):
        ax = axes[i, j]
        for p in plants:
            ax.plot(CUTS, [d[p][c][k] for c in CUTS], color=PLANT, lw=1)
        medv = [np.median([d[p][c][k] for p in plants]) for c in CUTS]
        ax.plot(CUTS, medv, color=MED, lw=2.5)
        y0 = medv[CUTS.index(c0)]
        ax.axvline(c0, color=INK, lw=1.5)
        ax.plot([c0], [y0], 'o', color=MED, ms=9, mec='white', mew=2, zorder=5)
        for c, _ in OLD[cam]:
            ax.axvline(c, color=MUTED, lw=1.2, ls='--')
        if k == 1:
            ax.axhline(1.0, color=MUTED, lw=0.8)
        ax.set_ylabel(lab)
        if cam == 'helios' and k == 0:
            ax.set_ylim(top=1.15)  # headroom for the median note, above the curves (max about 0.94)
        ax.grid(axis='y', color='#e6e6e6', lw=0.8)
        ax.grid(axis='x', which='both', color='#ebebeb', lw=0.6)
        ax.set_axisbelow(True)
        ax.xaxis.set_major_locator(MultipleLocator(0.1))
        ax.xaxis.set_minor_locator(MultipleLocator(0.05))
        ax.xaxis.set_major_formatter(TICK)
        ax.tick_params(axis='x', which='both', labelbottom=True)
        ax.tick_params(axis='x', which='minor', length=3)
        ax.set_xlabel(XLABEL)
        # direct labels
        note = ax.text(0, 0, f'median of 9: {y0:.3f}\nat chosen {signed(c0, "+.2f")}', color=INK, fontsize=12,
                       zorder=6, transform=ax.transAxes,
                       bbox=dict(boxstyle='round,pad=0.35', fc='white', ec='none'))
        notes.append((ax, note))
        ax.text(CUTS[-1], medv[-1], '  median', color=MED, va='center', fontsize=12, clip_on=False)
        if k == 0:
            grey = ax.text(0, 0, 'each plant (grey)', transform=ax.transAxes, color=MUTED, fontsize=11)
            notes.append((ax, grey))
    axes[0, j].set_title(NAME[cam], loc='left', fontsize=15, color=INK)
    for i in range(2):
        tr = axes[i, j].get_xaxis_transform()
        for c, txt in OLD[cam]:
            axes[i, j].text(c + 0.004, 0.03, txt, transform=tr, rotation=90, ha='left', va='bottom',
                            fontsize=11, color=MUTED)
        axes[i, j].text(c0 - 0.004, 0.03, f'chosen cutoff: {signed(c0, "+.2f")}', transform=tr, rotation=90,
                        ha='right', va='bottom', fontsize=12, color=INK, fontweight='bold')
    if cam == 'helios':
        axes[1, j].set_ylim(0, 2.0)
        axes[1, j].text(0.32, 1.93, 'below -0.15 the curves rise to 12, off the chart', fontsize=11,
                        color=MUTED, va='top', ha='right')
fig.suptitle('Cutoff sweep, 9 plants, speck removal, mask only inside the cell (metrology log 35.10, step 1)',
             x=0.01, ha='left', fontsize=15, color=INK)
fig.text(0.01, 0.005, 'Solid line: chosen cutoff (highest median IoU). Dashed: cutoffs used in 35.9. '
         'Tray 7 C3 (the test square) is not included.', fontsize=11, color=MUTED)
fig.tight_layout(rect=(0, 0.02, 1, 0.95))
for ax, note in notes:
    place_clear(ax, note)
fig.savefig(os.path.join(OUT, 'sweep_v2.png'), dpi=110)
print('sweep_v2.png')

# ---------------------------------------------------------------- leave_one_out.png
fig, axes = plt.subplots(2, 2, figsize=(14, 9), sharex='col')
for j, cam in enumerate(('rig', 'helios')):
    d = per_plant(cam)
    plants = sorted(d, key=lambda p: (p[1] != 'C3', p[0]))
    c0 = chosen[cam]
    lo = {}
    for p in plants:
        lo[p] = best(d, [q for q in plants if q != p])
    # check against heldout_cutoff.csv
    for r in res:
        if r['step'] == '2 per plant' and r['camera'] == cam:
            t, c = r['what'].split()[1:]
            assert abs(lo[(int(t), c)] - float(r['value'])) < 1e-9
    x = np.arange(len(plants))
    for i, (k, lab) in enumerate(((0, 'IoU with the hand outline'), (1, 'mask area / outline area'))):
        ax = axes[i, j]
        a = [d[p][c0][k] for p in plants]
        b = [d[p][lo[p]][k] for p in plants]
        for xx, aa, bb in zip(x, a, b):
            ax.plot([xx, xx], [aa, bb], color=PLANT, lw=2)
        ax.plot(x, b, 'D', mfc='white', mec=INK, mew=1.8, ms=13, zorder=3,
                label='left out: cutoff chosen on the other 8')
        ax.plot(x, a, 'o', color=MED, ms=7, zorder=4, label=f'all 9: cutoff {c0:+.2f}')
        ma, mb = np.median(a), np.median(b)
        ax.axhline(ma, color=MED, lw=1, ls=':')
        ax.axhline(mb, color=INK, lw=1, ls='--')
        ax.text(len(plants) - 0.5, ma, f' median, all 9: {ma:.3f}', color=MED, fontsize=11,
                va='bottom' if ma >= mb else 'top')
        ax.text(len(plants) - 0.5, mb, f' median, left out: {mb:.3f}', color=INK, fontsize=11,
                va='bottom' if mb > ma else 'top')
        if k == 1:
            ax.axhline(1.0, color=MUTED, lw=0.8)
        ax.set_ylabel(lab)
        ax.grid(axis='y', color='#e6e6e6', lw=0.8)
        ax.set_axisbelow(True)
        ax.set_xlim(-0.5, len(plants) + 2.0)
    axes[0, j].set_title(NAME[cam], loc='left', fontsize=15, color=INK, pad=40)
    axes[0, j].legend(loc='lower left', bbox_to_anchor=(0.0, 0.99), ncol=2, fontsize=11, frameon=False)
    axes[1, j].set_xticks(x)
    axes[1, j].set_xticklabels([f'{p[0]} {p[1]}\n{lo[p]:.2f}' for p in plants], fontsize=11)
    axes[1, j].set_xlabel('tray and cell; under it, the cutoff the other 8 plants chose')
fig.suptitle('Leave-one-out: each plant scored with the cutoff chosen without it (metrology log 35.10, step 2)',
             x=0.01, ha='left', fontsize=15, color=INK)
fig.tight_layout(rect=(0, 0, 1, 0.95))
fig.savefig(os.path.join(OUT, 'leave_one_out.png'), dpi=110)
print('leave_one_out.png')
