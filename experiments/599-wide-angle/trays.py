"""Run the app's tray chain (detect_tags -> scale field from sheet tag spacing -> find_outlines on
a quarter-size copy -> recut_short_blocks -> name_trays) on the raw photo and on the undistorted
photo. Usage: trays.py model.json key zoom photo out_prefix"""
import sys, json, time, pickle
import numpy as np, cv2
from PIL import Image
from npec_rig.tags import detect_tags, TRAY_ID_RANGE, CALIBRATION_ID_RANGE, tag_side_px
from npec_rig.calibration import build_scale_field, tag_spacing_scales
from npec_rig.tray_placement import find_outlines, recut_short_blocks, name_trays, TRAY_SIZE_MM
from common import DATA, W, H
from undistort import Undistorter, remap

mfile, key, zoom, photo, prefix = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4], sys.argv[5]
info = json.load(open(mfile))[key]
kind, params = info["kind"], info["params"]
SIZES = {i: 30.0 for i in CALIBRATION_ID_RANGE}

# Canvas: the trays' box in zoom-1 undistorted coordinates relative to the distortion centre,
# read off the zoom 0.5 preview, plus a margin; scaled by zoom.
BOX = np.array([[-3300.0, -2050.0], [3700.0, 1750.0]])


def chain(rgb, label):
    t = time.time()
    tags = detect_tags(rgb)
    t_det = time.time() - t
    field = build_scale_field(tags, SIZES)
    scales = tag_spacing_scales(tags, SIZES)
    small = cv2.resize(rgb, (rgb.shape[1] // 4, rgb.shape[0] // 4), interpolation=cv2.INTER_AREA)
    factor = rgb.shape[1] / small.shape[1]
    outlines = find_outlines(small, field, factor)
    outlines = recut_short_blocks(outlines, tags, small, field, factor)
    placed = name_trays(outlines, tags)
    tray_tags = sorted(t.tag_id for t in tags if t.tag_id in TRAY_ID_RANGE)
    ppm = np.array([s for _, s in scales])
    xy = np.array([t.centre for t, _ in scales])
    pred = np.array([field.px_per_mm(*p) for p in xy])
    resid = 100 * (ppm / pred - 1)
    print(f"[{label}] detect {t_det:.1f}s, tags {len(tags)}, tray tags {tray_tags}, sheet tags with a spacing scale {len(ppm)}")
    print(f"[{label}] px/mm from tag spacing: min {ppm.min():.3f} max {ppm.max():.3f} (max/min {ppm.max()/ppm.min():.3f}), "
          f"after the scale field plane: residual sd {resid.std():.2f}% p95|.| {np.percentile(np.abs(resid),95):.2f}% max|.| {np.abs(resid).max():.2f}%  (field residual_std_pct {field.residual_std_pct:.2f})")
    print(f"[{label}] outlines {len(outlines)}; trays:")
    for p in placed:
        print(f"   tray {p.tray_id} found={p.found} centre=({p.centre[0]:.0f},{p.centre[1]:.0f}) warnings={list(p.warnings)}")
    return {"tags": tags, "field": field, "outlines": outlines, "placed": placed, "ppm": ppm, "xy": xy, "resid": resid, "tray_tags": tray_tags}


rgb = np.asarray(Image.open(DATA / (photo + ".jpg")).convert("RGB"))
before = chain(rgb, "before")

z = zoom
lo, hi = BOX * z
size = (int(hi[0] - lo[0]), int(hi[1] - lo[1]))
u = Undistorter(kind, params, z, size, -lo)
t = time.time(); mx, my = u.maps(); t_maps = time.time() - t
t = time.time(); und = remap(rgb, mx, my); t_remap = time.time() - t
mx16, my16 = cv2.convertMaps(mx, my, cv2.CV_16SC2)
t = time.time(); und2 = cv2.remap(rgb, mx16, my16, cv2.INTER_LINEAR); t_remap16 = time.time() - t
print(f"[after] zoom {z} canvas {size} ({size[0]*size[1]/1e6:.1f} Mpx); maps {t_maps:.2f}s, remap float maps {t_remap:.3f}s, fixed-point maps {t_remap16:.3f}s")
after = chain(und, "after")

# Every tray outline of the undistorted image, mapped back to the photo for the before/after picture
pickle.dump({"before": before, "after": after, "zoom": z, "size": size, "oc": (-lo).tolist(), "kind": kind, "params": params,
             "timing": {"maps": t_maps, "remap": t_remap, "remap16": t_remap16}}, open(prefix + ".pkl", "wb"))
cv2.imwrite(prefix + "_und.jpg", cv2.cvtColor(und, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])
