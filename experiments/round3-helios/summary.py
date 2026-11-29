import json, statistics as st, sys
r = json.load(open(sys.argv[1]))
SQ_KNOWN_MM2 = 398.0   # 20 mm square, mean of the four 20 mm squares, metrology log 18.5
sq = [p for p in r['plants'] if (p['tray_tag'], p['cell']) == (7, 'C3')][0]
pl = [p for p in r['plants'] if (p['tray_tag'], p['cell']) != (7, 'C3')]
print('--- the 20 mm green square, tray 7 cell C3 (known area about 398 mm2) ---')
for lab, v in (('rig outline', sq['rig_outline_mm2']), ('helios outline', sq['helios_outline_mm2']),
               ('grow from leaf cores', sq['grown_mm2']), ('fixed green cutoff', sq['cutoff_mm2'])):
    print(f'  {lab:<22}{v:8.1f} mm2  {100*(v/SQ_KNOWN_MM2-1):+6.1f}% against the known area')
print(f"  helios / rig outline  {sq['helios_over_rig']:.3f}")
print()
print('--- the 9 real plants ---')
for k, lab in (('helios_over_rig', 'helios / rig outline'),
               ('grown_over_outline', 'grow from leaf cores / outline'),
               ('cutoff_over_outline', 'fixed green cutoff / outline')):
    v = [p[k] for p in pl if p[k] is not None]
    print(f'  {lab:<32} n {len(v)}  median {st.median(v):.3f}  range {min(v):.3f} to {max(v):.3f}  sd {st.stdev(v):.3f}')
m = st.median([p['helios_over_rig'] for p in pl])
print()
print(f'  Helios reads {100*(m-1):+.1f}% against the rig on real plants, '
      f'{100*(sq["helios_over_rig"]-1):+.1f}% on the flat square at mat height.')
print(f'  Difference {100*(m - sq["helios_over_rig"]):+.1f} points: what the plants standing above the mat add.')
