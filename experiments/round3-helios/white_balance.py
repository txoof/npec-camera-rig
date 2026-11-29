"""Put a Helios picture on the rig's colour response, per tray (metrology log 35.4).

The rig is the set point: its code is tuned to its own camera. Two references are used, both
physically the same object in both pictures and neither clipped in either:

  * the tray tag's black pattern -- a dark neutral;
  * the blue mat of the tray's cells -- a saturated mid-tone, and the colour that misleads the
    rig's green cutoff on an uncorrected Helios picture.

One gain and one offset per channel, fitted through those two points. The tag's white plate is
left out of the fit on purpose: it reads 254 or more on the rig for some trays, so it is clipped
and cannot be fitted through. It is kept as a check instead.

The fit is per tray, because the rig's own lighting falls off across the table: its mat reads 141
to 181 in blue between trays while Helios reads 118 to 119 for all of them.
"""
import numpy as np

LUM = np.array([0.299, 0.587, 0.114])


def _patch(rgb, corners):
    poly = np.round(np.asarray(corners)).astype(np.int32)
    x0, y0 = poly.min(axis=0)
    x1, y1 = poly.max(axis=0)
    h, w = rgb.shape[:2]
    return rgb[max(0, y0):min(h, y1 + 1), max(0, x0):min(w, x1 + 1)].reshape(-1, 3).astype(np.float64)


def tag_black_white(rgb, corners):
    """The tag square's darkest and brightest deciles, as (black, white) R G B."""
    sub = _patch(rgb, corners)
    lum = sub @ LUM
    lo, hi = np.percentile(lum, 10), np.percentile(lum, 90)
    return sub[lum <= lo].mean(axis=0), sub[lum >= hi].mean(axis=0)


def mat_colour(rgb, cells):
    """The cells' commonest blue: pixels where blue beats red and green, middle half by brightness
    so a highlight or a shadow does not drag it."""
    out = []
    for c in cells:
        sub = _patch(rgb, c)
        blue = sub[(sub[:, 2] > sub[:, 0]) & (sub[:, 2] > sub[:, 1])]
        if len(blue) < 100:
            continue
        lum = blue @ LUM
        lo, hi = np.percentile(lum, 25), np.percentile(lum, 75)
        out.append(blue[(lum >= lo) & (lum <= hi)].mean(axis=0))
    if not out:
        raise ValueError("no mat found to fit the colour on")
    return np.mean(out, axis=0)


def fit(src_black, src_mat, dst_black, dst_mat):
    """Gain and offset per channel taking the source camera onto the destination's response."""
    gain = (dst_mat - dst_black) / (src_mat - src_black)
    offset = dst_black - gain * src_black
    return gain, offset


def apply(rgb, gain, offset):
    out = rgb.astype(np.float32) * gain.astype(np.float32) + offset.astype(np.float32)
    return np.clip(out, 0, 255).astype(np.uint8)


def exg(c):
    """Excess green of one R G B colour, as `ExGSegmenter` works it out."""
    r, g, b = (float(v) for v in c)
    return (2 * g - r - b) / (r + g + b + 1e-6)
