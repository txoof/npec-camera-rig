"""Metrology log 35.21: rule A with each rig tray scaled from its own tag.

Rig area per plant = rule A pixel count (cores_compare.csv, 35.18's run) / (tray's own tag px/mm)^2, the tag scale
being the mean side of the tray's cell A1 tag in that photo (tray_positions.csv, tag_side_px) / helios_grid.TAG_MM.
Helios unchanged. Masks not made again. Statistics as cores_compare.stats_main for rule A.

Check (method step 5): with the flat scale (the stored rig_*_mm2_A), the same statistics must equal the ruleA rows
of cores_compare_results.csv.

Writes per_tray_scale.csv (per plant) and per_tray_scale_results.csv (scale, group, subset, rig_photo, unit, n,
median, low, high); prints the check.
"""
import csv
import os

import numpy as np

from helios_grid import TAG_MM

HERE = os.path.dirname(os.path.abspath(__file__))
D6, D12 = '2026-11-06', '2026-11-12'


def summ(vals):
    v = np.asarray([x for x in vals if x == x], float)
    if not len(v):
        return dict(n=0, median='', low='', high='')
    return dict(n=len(v), median=round(float(np.median(v)), 2), low=round(float(v.min()), 2),
                high=round(float(v.max()), 2))


def load():
    tags = {(r['date'], int(r['tray']), r['photo_role']): r
            for r in csv.DictReader(open(os.path.join(HERE, 'tray_positions.csv')))}
    rows = []
    for r in csv.DictReader(open(os.path.join(HERE, 'cores_compare.csv'))):
        d = dict(date=r['date'], tray=int(r['tray']), cell=r['cell'], tuning_plant=int(float(r['tuning_plant'])),
                 helios_mm2=float(r['helios_mm2_A']))
        for p in ('before', 'after'):
            t = tags[(r['date'], d['tray'], p)]
            assert t['photo'] == r[f'rig_{p}_source'], (r['date'], d['tray'], p)
            assert abs(float(t['flat_px_per_mm']) - float(r[f'rig_{p}_px_per_mm'])) < 1e-3
            own = float(t['tag_side_px']) / TAG_MM
            d[f'{p}_flat_ppm'] = float(r[f'rig_{p}_px_per_mm'])
            d[f'{p}_own_ppm'] = own
            d[f'{p}_flat_mm2'] = float(r[f'rig_{p}_mm2_A'])
            d[f'{p}_own_mm2'] = float(r[f'rig_{p}_px_A']) / own ** 2
        rows.append(d)
    return rows


def stats(rows, scale):
    out = []

    def put(**kw):
        out.append(dict(scale=scale, **kw))
    for r in rows:
        for p in ('before', 'after'):
            a, h = r[f'{p}_{scale}_mm2'], r['helios_mm2']
            r[f'{scale}_{p}_pct'] = 100 * (a / h - 1) if h > 0 else float('nan')
            r[f'{scale}_{p}_mm2'] = a - h
    d6 = [r for r in rows if r['date'] == D6]
    d12 = [r for r in rows if r['date'] == D12]
    dates = (('6 Nov', d6), ('12 Nov', d12), ('both dates', rows))
    subsets = list(dates) + [('both dates without the 9 tuning plants', [r for r in rows if not r['tuning_plant']]),
                             ('the 9 tuning plants', [r for r in rows if r['tuning_plant']])]
    for p in ('before', 'after'):
        k = f'{scale}_{p}_pct'
        for label, sub in subsets:
            put(group='difference', subset=label, rig_photo=p, unit='pct', **summ([r[k] for r in sub]))
            put(group='difference', subset=label, rig_photo=p, unit='mm2', **summ([r[f'{scale}_{p}_mm2'] for r in sub]))
        for label, sub in dates:
            put(group='median |difference|', subset=label, rig_photo=p, unit='pct', **summ([abs(r[k]) for r in sub]))
            put(group='plants above +25%', subset=label, rig_photo=p, unit='plants', n=len(sub),
                median=sum(1 for r in sub if r[k] > 25), low='', high='')
            put(group='plants below -25%', subset=label, rig_photo=p, unit='plants', n=len(sub),
                median=sum(1 for r in sub if r[k] < -25), low='', high='')
            put(group='plants beyond +-25%', subset=label, rig_photo=p, unit='plants', n=len(sub),
                median=sum(1 for r in sub if abs(r[k]) > 25), low='', high='')
            put(group='rig lower than Helios', subset=label, rig_photo=p, unit='plants',
                n=sum(1 for r in sub if r[k] == r[k]), median=sum(1 for r in sub if r[k] < 0), low='', high='')
        allm = float(np.nanmedian([r[k] for r in rows]))
        for label, sub in (('without the 9 tuning plants', [r for r in rows if not r['tuning_plant']]),
                           ('6 Nov alone', d6), ('12 Nov alone', d12)):
            v = [r[k] for r in sub if r[k] == r[k]]
            m = float(np.median(v))
            put(group='tuning check', subset=label, rig_photo=p, unit='pct', n=len(v),
                median=round(m, 2), low=round(allm, 2), high=round(m - allm, 2))
    return out


def check(flat):
    old = {(r['group'], r['subset'], r['rig_photo'], r['unit']): r
           for r in csv.DictReader(open(os.path.join(HERE, 'cores_compare_results.csv'))) if r['rule'] == 'ruleA'}
    same = diff = 0
    for r in flat:
        o = old[(r['group'], r['subset'], r['rig_photo'], r['unit'])]
        ok = all(str(r[f]) == o[f] or (o[f] != '' and r[f] != '' and abs(float(r[f]) - float(o[f])) < 1e-9)
                 for f in ('n', 'median', 'low', 'high'))
        same += ok
        diff += not ok
        if not ok:
            print('CHECK DIFFERS', r, o)
    return same, diff


def main():
    rows = load()
    flat, own = stats(rows, 'flat'), stats(rows, 'own')
    same, diff = check(flat)
    print(f'check, flat scale against cores_compare_results.csv ruleA: {same} equal, {diff} differ')
    with open(os.path.join(HERE, 'per_tray_scale_results.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['scale', 'group', 'subset', 'rig_photo', 'unit', 'n', 'median', 'low', 'high'])
        w.writeheader()
        w.writerows(flat + own)
    cols = ['date', 'tray', 'cell', 'tuning_plant', 'helios_mm2']
    for p in ('before', 'after'):
        cols += [f'{p}_flat_ppm', f'{p}_own_ppm', f'{p}_flat_mm2', f'{p}_own_mm2', f'flat_{p}_pct', f'own_{p}_pct']
    with open(os.path.join(HERE, 'per_tray_scale.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore')
        w.writeheader()
        for r in rows:
            w.writerow({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()})


if __name__ == '__main__':
    main()
