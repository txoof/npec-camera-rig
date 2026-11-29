"""The two rig photos that bracket each Helios scan: the last lit one before the tray's tag
stops being seen, and the first lit one after it is seen again (metrology log 35.3)."""
import sqlite3, sys, json
from datetime import datetime
DB = sys.argv[1]
c = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
SCANS = [  # (helios tray, rig tag, date, scan time in the file name, local)
 (2688,1,'2026-11-06'),(2689,2,'2026-11-06'),(2690,3,'2026-11-06'),(2691,4,'2026-11-06'),
 (2692,5,'2026-11-06'),(2693,6,'2026-11-06'),(2694,7,'2026-11-06'),
 (2688,1,'2026-11-12'),(2689,2,'2026-11-12'),(2690,3,'2026-11-12'),(2691,4,'2026-11-12'),
 (2692,5,'2026-11-12'),(2693,6,'2026-11-12'),(2694,7,'2026-11-12'),
]
out = []
for helios, tag, day in SCANS:
    rows = c.execute("""select c.id, c.taken_at, c.path,
                          (select 1 from tray_reading r where r.capture_id=c.id and r.tray_id=?) seen
                        from capture c left join exclusion e on e.capture_id=c.id
                        where c.experiment_id=18 and c.taken_at between ? and ? and e.name is null
                        order by c.taken_at""",
                     (tag, day+'T06:00', day+'T14:00')).fetchall()
    gap = None
    for i, r in enumerate(rows):
        tail = rows[i:i+10]
        if r[3] is None and len(tail) == 10 and all(x[3] is None for x in tail):
            gap = i
            break
    assert gap is not None, (helios, day)
    before = next(r for r in reversed(rows[:gap]) if r[3] is not None)
    after = next(r for r in rows[gap:] if r[3] is not None)
    out.append({'helios_tray': helios, 'tray_tag': tag, 'date': day,
                'before_id': before[0], 'before_at': before[1], 'before_path': before[2],
                'after_id': after[0], 'after_at': after[1], 'after_path': after[2],
                'out_minutes': round((datetime.fromisoformat(after[1]) -
                                      datetime.fromisoformat(before[1])).total_seconds()/60, 1)})
json.dump(out, open(sys.argv[2], 'w'), indent=1)
for d in out:
    print(f"{d['date']} tray {d['tray_tag']:>2}  before {d['before_at'][11:19]} (#{d['before_id']})"
          f"  after {d['after_at'][11:19]} (#{d['after_id']})  out {d['out_minutes']:5.1f} min")
print()
print('distinct rig photos needed:', sorted({d['before_path'] for d in out} | {d['after_path'] for d in out}))
