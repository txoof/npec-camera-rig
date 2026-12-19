"""The single 'after Helios' rig photo per date (#668), written to ~/temp.nobackup/npec-668-data/after_photos.csv.

Rule: the first lit, non-excluded still in which all 7 trays are back AND no tray's tag moves more than
5 mm between it and the next lit, non-excluded still.

"Lit, non-excluded" = a capture with no exclusion reason in the reprocess rig.db. "Back" = the tray's
own tag (IDs 1 to 7) is detected. Movement = distance between the tag centres in the two stills, converted
to mm with the rig's own calibration scale at the tag (the calibration of the photo). Search starts at
the earliest bracket after-photo of the date.

Usage: PYTHONPATH=<worktree>/src python after_photo.py
"""
import csv
import json
import math
import sqlite3
from datetime import datetime
from multiprocessing import Pool
from pathlib import Path

import tag_compare as tc
from npec_rig.calibration_store import load_calibration

MAX_MOVE_MM = 5.0
BATCH = 12
OUT = Path.home() / "temp.nobackup/npec-668-data/after_photos.csv"


def main():
    db = sqlite3.connect(f"file:{tc.APP / 'rig.db'}?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    cache = json.loads(tc.CACHE.read_text()) if tc.CACHE.exists() else {}
    scales = {}
    out = []
    for date in sorted({b["date"] for b in tc.BRACKET}):
        start = min(b["after_at"] for b in tc.BRACKET if b["date"] == date)
        stills = [dict(r) for r in db.execute(
            "select c.id,c.path,c.taken_at,c.calibration from capture c left join exclusion e on e.capture_id=c.id "
            "where c.purpose='capture' and c.taken_at>=? and c.taken_at<? and e.name is null order by c.taken_at",
            (start, date + "T23:59:59"))]
        i = 0
        found = None
        while found is None and i < len(stills) - 1:
            chunk = stills[i:i + BATCH + 1]
            todo = [s["path"] for s in chunk if s["path"] not in cache]
            if todo:
                with Pool(4) as pool:
                    for p, res in pool.imap_unordered(tc.detect_one, todo):
                        cache[p] = res
                tc.CACHE.write_text(json.dumps(cache))
            for a, b in zip(chunk, chunk[1:]):
                da, dbb = cache[a["path"]], cache[b["path"]]
                if not all(str(t) in da for t in range(1, 8)):
                    continue
                cal = a["calibration"]
                if cal not in scales:
                    scales[cal] = load_calibration(tc.APP / "calibration" / f"{cal}.json").scale_field
                sf = scales[cal]
                moves = {}
                for t in range(1, 8):
                    if str(t) not in dbb:
                        moves[t] = float("inf")
                        continue
                    ca = [sum(x) / 4 for x in zip(*da[str(t)])]
                    cb = [sum(x) / 4 for x in zip(*dbb[str(t)])]
                    moves[t] = math.dist(ca, cb) * sf.mm_per_px(*ca)
                print(date, a["taken_at"][11:19], {t: round(m, 1) for t, m in moves.items()}, flush=True)
                if max(moves.values()) <= MAX_MOVE_MM:
                    found = (a, moves)
                    break
            i += BATCH
        assert found, f"no photo found for {date}"
        a, moves = found
        out.append(dict(date=date, capture_id=a["id"], photo_path=a["path"], time_utc=a["taken_at"],
                        calibration=a["calibration"], **{f"move_mm_tray{t}": round(m, 2) for t, m in moves.items()}))
    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)
    print(open(OUT).read())


if __name__ == "__main__":
    main()
