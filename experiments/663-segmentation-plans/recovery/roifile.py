"""ImageJ/Fiji .roi files read from raw disk blocks (#715): the true length of a file, its header.

A file found by `scan_roi.py` is a copy of 64 KiB from the disk: the .roi file followed by whatever lay after it.
`true_len` gives the length ImageJ wrote (header, coordinates or shape array, header 2, name, properties,
counters), so the copy can be cut back to the file itself. Checked on every surviving draft of the #663
packages and on the 20 entries of the recovered exp 5 zip (metrology log 65.18).
"""
import struct


def true_len(b):
    """Bytes ImageJ's RoiEncoder wrote for the .roi file that starts at b[0]."""
    if b[:4] != b"Iout":
        raise ValueError("not an ImageJ ROI")
    typ, n = b[6], struct.unpack(">H", b[16:18])[0]
    opts = struct.unpack(">h", b[50:52])[0]
    shape_floats = struct.unpack(">i", b[36:40])[0]
    hdr2 = struct.unpack(">i", b[60:64])[0]
    if typ == 1 and shape_floats > 0:                      # composite (ShapeRoi): an array of floats
        length = 64 + 4 * shape_floats
    else:                                                  # polygon-like: short x, y; float x, y if sub-pixel
        length = 64 + 4 * n + (8 * n if opts & 128 else 0)
    if hdr2 > 0:
        length = max(length, hdr2 + 64)
        name_off, name_len = struct.unpack(">ii", b[hdr2 + 16:hdr2 + 24])
        props_off, props_len = struct.unpack(">ii", b[hdr2 + 40:hdr2 + 48])
        counters_off = struct.unpack(">i", b[hdr2 + 48:hdr2 + 52])[0]
        if name_off > 0:
            length = max(length, name_off + 2 * name_len)
        if props_off > 0:
            length = max(length, props_off + 2 * props_len)
        if counters_off > 0:
            length = max(length, counters_off + 4 * n)
    return length


def name(b):
    """The ROI's own name (as Fiji's ROI Manager saved it), or ''."""
    hdr2 = struct.unpack(">i", b[60:64])[0]
    if hdr2 <= 0:
        return ""
    off, ln = struct.unpack(">ii", b[hdr2 + 16:hdr2 + 24])
    return b[off:off + 2 * ln].decode("utf-16-be") if off > 0 else ""
