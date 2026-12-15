"""Step 1: the app's own tag reading (`tags.detect_tags`) of each photo, unchanged, to det_raw.pkl.
Usage: make_det_raw.py <photo key>,... <out.pkl>; a key is a path under DATA without .jpg."""
import pickle, sys
from PIL import Image
import numpy as np
from npec_rig.tags import detect_tags
from common import DATA

out = {k: detect_tags(np.asarray(Image.open(DATA / (k + ".jpg")).convert("RGB"))) for k in sys.argv[1].split(",")}
pickle.dump(out, open(sys.argv[2], "wb"))
