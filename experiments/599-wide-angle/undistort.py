"""Undistortion maps for a fitted radial model, and moving points between the photo and the
undistorted image. Output pixel q <-> ideal pixel p_u = c + (q - oc) / zoom."""
import time
import numpy as np
import cv2

from models import make


class Undistorter:
    def __init__(self, kind, params, zoom, out_size, oc):
        self.m = make(kind, params)
        self.zoom = float(zoom)
        self.out_size = tuple(int(v) for v in out_size)  # (w, h)
        self.oc = np.array(oc, float)
        self.c = np.array(self.m.c)

    def to_out(self, pts_photo):
        pu = self.m.undistort(np.asarray(pts_photo, float))
        return self.oc + (pu - self.c) * self.zoom

    def to_photo(self, pts_out):
        pu = self.c + (np.asarray(pts_out, float) - self.oc) / self.zoom
        return self.m.distort(pu)

    def maps(self):
        """float32 maps for cv2.remap, from a 1-D lookup of r_d(r_u)."""
        w, h = self.out_size
        xs = (np.arange(w, dtype=np.float32) - self.oc[0]) / self.zoom
        ys = (np.arange(h, dtype=np.float32) - self.oc[1]) / self.zoom
        r_max = float(np.hypot(max(abs(xs[0]), abs(xs[-1])), max(abs(ys[0]), abs(ys[-1])))) + 2
        ru = np.linspace(0, r_max, 20000)
        rd = self.m.distort(np.column_stack([ru + 1e-6, np.zeros_like(ru)]) + self.c)[:, 0] - self.c[0]
        ratio = (rd / np.maximum(ru, 1e-6)).astype(np.float32)
        ratio[0] = ratio[1]
        X, Y = np.meshgrid(xs, ys)
        R = np.sqrt(X * X + Y * Y)
        k = np.interp(R.ravel(), ru.astype(np.float32), ratio).reshape(R.shape).astype(np.float32)
        mx = (X * k + np.float32(self.c[0])).astype(np.float32)
        my = (Y * k + np.float32(self.c[1])).astype(np.float32)
        return mx, my


def remap(img, mx, my, interp=cv2.INTER_LINEAR):
    return cv2.remap(img, mx, my, interp, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
