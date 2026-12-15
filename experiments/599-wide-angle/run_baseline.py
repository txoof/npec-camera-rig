"""Baseline: the app's own code, unchanged, on t2-extreme photos. Saves detections + outlines JSON."""
import os
import json, sys, time, math
from pathlib import Path
import numpy as np
from PIL import Image
from npec_rig import images
from npec_rig.tags import detect_tags, grayscale_uint8, tag_side_px, TRAY_ID_RANGE, CORNER_ID_RANGE, CALIBRATION_ID_RANGE
from npec_rig.calibration_store import load_calibration
from npec_rig.tray_placement import find_outlines, recut_short_blocks, name_trays
from npec_rig.tray_readings import FINDER_FACTOR

OUT = Path(".")  # writes in the folder it is run from
cal = load_calibration(Path(os.environ.get("T2_EXTREME_DATA", ".")) / "current.json")  # the rig's desk calibration
sf = cal.scale_field

def small_copy(file):
    with Image.open(file) as image:
        width = image.size[0]
        image.draft("RGB", (image.size[0] // FINDER_FACTOR, image.size[1] // FINDER_FACTOR))
        small = np.asarray(image.convert("RGB"))
    return small, width / small.shape[1]

for path in sys.argv[1:]:
    path = Path(path)
    t0 = time.time()
    frame = images.decode_full(path)
    h, w = frame.shape[:2]
    gray = grayscale_uint8(frame); del frame
    dets = detect_tags(gray)
    t1 = time.time()
    cx, cy = w / 2, h / 2
    rows = []
    for d in dets:
        kind = "tray" if d.tag_id in TRAY_ID_RANGE else "corner" if d.tag_id in CORNER_ID_RANGE else "sheet" if d.tag_id in CALIBRATION_ID_RANGE else "other"
        rows.append(dict(id=d.tag_id, kind=kind, corners=d.corners, centre=d.centre,
                         r=math.hypot(d.centre[0] - cx, d.centre[1] - cy), side_px=tag_side_px(d.corners)))
    small, factor = small_copy(path)
    outlines = find_outlines(small, sf, factor)
    recut = recut_short_blocks(outlines, dets, small, sf, factor)
    placed = name_trays(recut, dets)
    res = dict(photo=str(path), size=[w, h], detect_s=t1 - t0, factor=factor, tags=rows,
               outlines_raw=[dict(corners=o.corners, centre=o.centre, tilt=o.tilt_deg, edge=o.edge, block=o.block) for o in outlines],
               outlines_recut=[dict(corners=o.corners, centre=o.centre, block=o.block) for o in recut],
               placed=[dict(tray_id=p.tray_id, centre=p.centre, outline=p.outline, found=p.found, warnings=p.warnings, status=p.status) for p in placed])
    (OUT / f"{path.stem}.baseline.json").write_text(json.dumps(res, indent=1))
    kinds = {}
    for r in rows: kinds.setdefault(r["kind"], []).append(r["id"])
    print(path.name, f"{t1-t0:.1f}s", {k: len(v) for k, v in kinds.items()})
    print("  tray ids:", sorted(kinds.get("tray", [])), " corner ids:", sorted(kinds.get("corner", [])))
    print("  outlines raw", len(outlines), "recut", len(recut), "placed", [(p.tray_id, p.found, p.warnings) for p in placed])
