"""The rig's own spread: its area for each cell over the lit, not excluded photos of the
30 minutes before the paired photo (metrology log 35, *The rig's own spread*)."""
import json, sqlite3, statistics as st, sys
from datetime import datetime, timedelta
DB, MAN, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
c = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
rows = []
for m in json.load(open(MAN)):
    cid, tag, cell = m['rig_capture_id'], m['tray_tag'], m['cell']
    t0 = c.execute('select taken_at from capture where id=?', (cid,)).fetchone()[0]
    # Both bounds as the same ISO text the column holds, so the comparison is like for like:
    # SQLite's datetime() rewrites the format and the string compare then lets the whole day in.
    t_lo = (datetime.fromisoformat(t0) - timedelta(minutes=30)).isoformat()
    q = c.execute("""select cr.grown_area_mm2, cr.area_mm2 from cell_reading cr
                     join capture c on c.id = cr.capture_id
                     left join exclusion e on e.capture_id = c.id
                     where c.experiment_id = 18 and cr.tray_id = ? and cr.cell = ?
                       and e.name is null
                       and c.taken_at <= ? and c.taken_at >= ?
                  """, (tag, cell, t0, t_lo)).fetchall()
    g = [r[0] for r in q if r[0] is not None]
    f = [r[1] for r in q if r[1] is not None]
    if len(g) < 3:
        continue
    rows.append({'tray_tag': tag, 'cell': cell, 'n_photos': len(g),
                 'grown_mean': st.mean(g), 'grown_sd': st.stdev(g),
                 'grown_cv_pct': 100 * st.stdev(g) / st.mean(g),
                 'cutoff_cv_pct': 100 * st.stdev(f) / st.mean(f) if len(f) > 2 and st.mean(f) else None})
json.dump(rows, open(OUT, 'w'), indent=1)
print(f"{'tag':>4} {'cell':>5} {'photos':>7} {'grown mean':>11} {'grown sd':>9} {'cv %':>6} {'cutoff cv %':>12}")
for r in rows:
    print(f"{r['tray_tag']:>4} {r['cell']:>5} {r['n_photos']:>7} {r['grown_mean']:11.1f} "
          f"{r['grown_sd']:9.2f} {r['grown_cv_pct']:6.2f} "
          + (f"{r['cutoff_cv_pct']:12.2f}" if r['cutoff_cv_pct'] is not None else f"{'-':>12}"))
cv = [r['grown_cv_pct'] for r in rows]
print(f"\ngrow from leaf cores, photo to photo over 30 min: median {st.median(cv):.2f}% , "
      f"range {min(cv):.2f}% to {max(cv):.2f}%")
cvf = [r['cutoff_cv_pct'] for r in rows if r['cutoff_cv_pct'] is not None]
print(f"fixed green cutoff: median {st.median(cvf):.2f}% , range {min(cvf):.2f}% to {max(cvf):.2f}%")
