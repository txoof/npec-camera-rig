"""Before / after picture: raw photo with the app's tray outlines and tray tags (left), undistorted
photo with the same chain's outlines and tags (right). Usage: draw.py tr.pkl photo out.jpg"""
import sys, pickle
import numpy as np, cv2
from common import DATA
from npec_rig.tags import TRAY_ID_RANGE

R = pickle.load(open(sys.argv[1], "rb"))
photo, out = sys.argv[2], sys.argv[3]
raw = cv2.imread(str(DATA / (photo + ".jpg")))
und = cv2.imread(sys.argv[1].replace(".pkl", "_und.jpg"))


def paint(img, res, scale_txt):
    img = img.copy()
    th = max(4, img.shape[1] // 600)
    for p in res["placed"]:
        if p.outline is None:
            continue
        col = (0, 200, 255) if p.tray_id is None else (0, 255, 0)
        cv2.polylines(img, [np.int32(p.outline)], True, col, th * 2)
    for t in res["tags"]:
        if t.tag_id in TRAY_ID_RANGE:
            cv2.polylines(img, [np.int32(t.corners)], True, (255, 0, 255), th * 2)
            c = np.int32(t.centre)
            cv2.circle(img, tuple(c), th * 6, (255, 0, 255), -1)
    return img


a = paint(raw, R["before"], "")
b = paint(und, R["after"], "")
H = 1100
a = cv2.resize(a, (int(a.shape[1] * H / a.shape[0]), H), interpolation=cv2.INTER_AREA)
b = cv2.resize(b, (int(b.shape[1] * H / b.shape[0]), H), interpolation=cv2.INTER_AREA)
gap = np.full((H, 30, 3), 255, np.uint8)
img = np.hstack([a, gap, b])
band = np.full((110, img.shape[1], 3), 255, np.uint8)
cv2.putText(band, "before: photo as taken", (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.4, (0, 0, 0), 3)
cv2.putText(band, "after: lens corrected (equisolid model), zoom %.2f" % R["zoom"], (a.shape[1] + 50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.4, (0, 0, 0), 3)
nb = sum(p.outline is not None for p in R["before"]["placed"]); na = sum(p.outline is not None for p in R["after"]["placed"])
cv2.putText(band, f"{len(R['before']['tray_tags'])} tray tags read, {nb} tray outlines", (20, 95), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 0), 2)
cv2.putText(band, f"{len(R['after']['tray_tags'])} tray tags read, {na} tray outlines", (a.shape[1] + 50, 95), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 0), 2)
key = np.full((60, img.shape[1], 3), 255, np.uint8)
cv2.putText(key, "green box: tray outline named by a tag   orange box: tray outline, no tag read   magenta square and dot: tray tag read",
            (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 0), 2)
cv2.imwrite(out, np.vstack([band, img, key]), [cv2.IMWRITE_JPEG_QUALITY, 88])
