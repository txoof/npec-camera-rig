"""More sheet tags for the fit: the raw photo's green channel, upscaled x2 and sharpened (unsharp
mask, sigma 3 px, amount 1), detected with the app's frozen parameters. Merged with the app's own
detections: a tag both read keeps the app's reading. Research only; not the app's detector."""
import sys, pickle
import numpy as np, cv2
from npec_rig.tags import _detect, _detector_parameters, TagDetection
from common import DATA, load_dets

photos = sys.argv[1].split(",")
D = load_dets()
out = {}
for ph in photos:
    img = cv2.imread(str(DATA / (ph + ".jpg")))
    up = cv2.resize(img[:, :, 1], None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    sh = cv2.addWeighted(up, 2.0, cv2.GaussianBlur(up, (0, 0), 3), -1.0, 0)
    extra = []
    for d in _detect(sh, _detector_parameters()):
        c = (np.array(d.corners) + 0.5) / 2 - 0.5
        extra.append(TagDetection(d.tag_id, tuple(map(tuple, c.tolist())), tuple(c.mean(0).tolist())))
    base = list(D[ph])
    added = 0
    for e in extra:
        if not any(b.tag_id == e.tag_id and np.hypot(*np.subtract(b.centre, e.centre)) < 15 for b in base):
            base.append(e); added += 1
    print(ph, "app", len(D[ph]), "sharp-x2", len(extra), "added", added, flush=True)
    out[ph] = {"merged": base, "sharp": extra}
pickle.dump(out, open(sys.argv[2], "wb"))
