"""Per-plant gap between the rig and Helios, from the held-out cutoff sweep (issue 589, metrology log 35.10).

Reads heldout_cutoff_sweep.csv (written by heldout_cutoff.py) and writes camera_gap.csv.
Only the 9 plants of the camera comparison are used (tray 7 C3, the 20 mm square, is excluded).
Only the before pictures are compared: rig_before against the Helios picture of the same plant.

Two scenarios, as in 35.10:
  all9       each camera at its own chosen cutoff (highest median IoU over the 9 plants, lowest cutoff
             on an exact tie, as heldout_cutoff.py does).
  leftout    each plant scored at the cutoff that the other 8 plants chose, per camera.

Per plant: area gap = (rig mask / rig outline) / (Helios mask / Helios outline) - 1, in percent;
IoU gap = rig IoU - Helios IoU. The summary rows give the median, the lowest and the highest of
each over the 9 plants.

The script checks its chosen cutoffs against heldout_cutoff.csv and stops if they differ.

    python3 experiments/round3-helios/camera_gap.py
"""
import csv
import os
import statistics

HERE = os.path.dirname(os.path.abspath(__file__))
SWEEP = os.path.join(HERE, 'heldout_cutoff_sweep.csv')
RESULT = os.path.join(HERE, 'heldout_cutoff.csv')
OUT = os.path.join(HERE, 'camera_gap.csv')

CUTS = [round(k / 100, 2) for k in range(-20, 31)]


def load():
    t = {'rig': {}, 'helios': {}}
    for r in csv.DictReader(open(SWEEP)):
        if r['is_square'] != '0':
            continue
        cam = 'helios' if r['picture'] == 'helios' else 'rig'
        if cam == 'rig' and r['picture'] != 'rig_before':
            continue
        plant = (r['tray'], r['cell'])
        t[cam].setdefault(round(float(r['cutoff']), 2), {})[plant] = r
    return t


def best(t, plants):
    meds = [(statistics.median(float(t[c][p]['iou']) for p in plants), c) for c in CUTS]
    top = max(m for m, _ in meds)
    return min(c for m, c in meds if m == top)


def main():
    t = load()
    plants = sorted(t['rig'][CUTS[0]].keys(), key=lambda p: (int(p[0]), p[1]))
    assert len(plants) == 9, plants

    chosen = {cam: best(t[cam], plants) for cam in ('rig', 'helios')}
    res = {r['camera'] + '|' + r['what']: r['value'] for r in csv.DictReader(open(RESULT))
           if r['step'] == '1' and r['what'].startswith('chosen cutoff')}
    assert float(res['rig|chosen cutoff (highest median IoU, 9 plants)']) == chosen['rig'], chosen
    assert float(res['helios|chosen cutoff (highest median IoU, 9 plants)']) == chosen['helios'], chosen

    rows = []

    def add(scenario, plant, rc, hc):
        r = t['rig'][rc][plant]
        h = t['helios'][hc][plant]
        rig_ratio = float(r['mask_px']) / float(r['outline_px'])
        hel_ratio = float(h['mask_px']) / float(h['outline_px'])
        rows.append(dict(
            scenario=scenario, tray=plant[0], cell=plant[1],
            rig_cutoff=f'{rc:.2f}', helios_cutoff=f'{hc:.2f}',
            rig_area_ratio=f'{rig_ratio:.4f}', helios_area_ratio=f'{hel_ratio:.4f}',
            area_gap_pct=f'{100 * (rig_ratio / hel_ratio - 1):.2f}',
            rig_iou=f"{float(r['iou']):.4f}", helios_iou=f"{float(h['iou']):.4f}",
            iou_gap=f"{float(r['iou']) - float(h['iou']):.4f}"))

    for p in plants:
        add('all9', p, chosen['rig'], chosen['helios'])
    lo_cut = {}
    for p in plants:
        others = [q for q in plants if q != p]
        lo_cut[p] = (best(t['rig'], others), best(t['helios'], others))
        add('leftout', p, *lo_cut[p])

    # the leave-one-out cutoffs must match heldout_cutoff.csv step 2
    listed = {(r['camera'], r['what']): float(r['value']) for r in csv.DictReader(open(RESULT))
              if r['step'] == '2 per plant'}
    for p in plants:
        assert listed[('rig', f'tray {p[0]} {p[1]}')] == lo_cut[p][0], (p, lo_cut[p])
        assert listed[('helios', f'tray {p[0]} {p[1]}')] == lo_cut[p][1], (p, lo_cut[p])

    summary = []
    for scen in ('all9', 'leftout'):
        sub = [r for r in rows if r['scenario'] == scen]
        for key, label in (('area_gap_pct', 'area gap %'), ('iou_gap', 'IoU gap')):
            v = [float(r[key]) for r in sub]
            summary.append(dict(scenario=scen, tray='ALL', cell='', rig_cutoff='', helios_cutoff='',
                                rig_area_ratio='', helios_area_ratio='',
                                area_gap_pct=f'median {statistics.median(v):.2f}; low {min(v):.2f}; '
                                             f'high {max(v):.2f}' if key == 'area_gap_pct' else '',
                                rig_iou='', helios_iou='',
                                iou_gap=f'median {statistics.median(v):.4f}; low {min(v):.4f}; '
                                        f'high {max(v):.4f}' if key == 'iou_gap' else ''))

    with open(OUT, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
        w.writerows(summary)

    print('chosen: rig', chosen['rig'], 'helios', chosen['helios'])
    for s in summary:
        print(s['scenario'], s['area_gap_pct'] or '', s['iou_gap'] or '')
    print('wrote', OUT)


if __name__ == '__main__':
    main()
