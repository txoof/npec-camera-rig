"""Figure: the Helios outline area against the rig outline area, per plant.

Two panels of the same comparison. Left answers "do the two cameras track each other";
right answers "by how much do they differ, and does it depend on plant size", which the
left panel cannot show because a 5% difference is invisible beside a four-fold size range.
"""
import json, sys, statistics as st
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

RES, OUT = sys.argv[1], sys.argv[2]
PLANT, SQUARE = '#257de0', '#f47230'        # categorical slots 1 and 2
INK, INK2, GRID = '#191919', '#666666', '#d8d8d8'

r = json.load(open(RES))
sq = [p for p in r['plants'] if (p['tray_tag'], p['cell']) == (7, 'C3')][0]
pl = [p for p in r['plants'] if (p['tray_tag'], p['cell']) != (7, 'C3')]
med = st.median([p['helios_over_rig'] for p in pl])

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 5.0), dpi=200)
fig.patch.set_facecolor('white')

def dress(ax):
    ax.set_facecolor('white')
    ax.grid(True, color=GRID, linewidth=0.8, zorder=0)
    ax.set_axisbelow(True)
    for side in ('top', 'right'):
        ax.spines[side].set_visible(False)
    for side in ('left', 'bottom'):
        ax.spines[side].set_color(GRID)
    ax.tick_params(colors=INK2, labelsize=9)

# --- left: the two areas against each other
lim = (0, max([p['rig_outline_mm2'] for p in r['plants']] +
              [p['helios_outline_mm2'] for p in r['plants']]) * 1.12)
ax1.plot(lim, lim, color=INK2, linewidth=2, linestyle=(0, (5, 4)), zorder=1,
         label='the two cameras equal')
ax1.scatter([p['rig_outline_mm2'] for p in pl], [p['helios_outline_mm2'] for p in pl],
            s=110, color=PLANT, edgecolor='white', linewidth=2, zorder=3, label='plant (9)')
ax1.scatter([sq['rig_outline_mm2']], [sq['helios_outline_mm2']], s=150, marker='s',
            color=SQUARE, edgecolor='white', linewidth=2, zorder=4,
            label='20 mm square, known area')
ax1.set_xlim(lim); ax1.set_ylim(lim)
ax1.set_xlabel('rig camera, hand outline (mm²)', color=INK, fontsize=10)
ax1.set_ylabel('Helios camera, hand outline (mm²)', color=INK, fontsize=10)
ax1.set_title('The same plant, measured by each camera', color=INK, fontsize=11.5, loc='left')
dress(ax1)
ax1.legend(loc='upper left', frameon=False, fontsize=9, labelcolor=INK2)

# --- right: the ratio, which is what the left panel hides
ax2.axhline(1.0, color=INK2, linewidth=2, linestyle=(0, (5, 4)), zorder=1)
ax2.axhline(med, color=PLANT, linewidth=2, linestyle=(0, (1, 2.5)), zorder=2)
ax2.scatter([p['rig_outline_mm2'] for p in pl], [p['helios_over_rig'] for p in pl],
            s=110, color=PLANT, edgecolor='white', linewidth=2, zorder=3)
ax2.scatter([sq['rig_outline_mm2']], [sq['helios_over_rig']], s=150, marker='s',
            color=SQUARE, edgecolor='white', linewidth=2, zorder=4)
ax2.set_xlim(0, lim[1])
ax2.set_xlabel('rig camera, hand outline (mm²)', color=INK, fontsize=10)
ax2.set_ylabel('Helios area ÷ rig area', color=INK, fontsize=10)
ax2.set_title('How far apart they are', color=INK, fontsize=11.5, loc='left')
dress(ax2)
# both line labels on the left, where no marker sits
x_t = lim[1] * 0.015
ax2.annotate(f'median of the 9 plants, {med:.3f}', (x_t, med), color=INK2, fontsize=9,
             ha='left', va='bottom', xytext=(0, 5), textcoords='offset points')
ax2.annotate('the cameras equal, 1.000', (x_t, 1.0), color=INK2, fontsize=9,
             ha='left', va='top', xytext=(0, -6), textcoords='offset points')
ax2.annotate(f'the flat square, {sq["helios_over_rig"]:.3f}',
             (sq['rig_outline_mm2'], sq['helios_over_rig']), color=INK2, fontsize=9,
             ha='center', va='top', xytext=(0, -12), textcoords='offset points')

fig.tight_layout()
fig.savefig(OUT, facecolor='white')
print('written', OUT)
print(f'plants n={len(pl)} median {med:.3f}; square {sq["helios_over_rig"]:.3f}')
