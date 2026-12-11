"""Radial lens models for #599, fitted by variable projection: the outer least squares runs over
the few lens parameters, each sheet's homography (page mm -> undistorted px) is solved inside.
Residuals are in the photo's own (distorted) pixels. No scipy on this box: a small LM here."""
import numpy as np
import cv2

from common import W, H, CORNER_OFFSETS, sheet_points

R0 = 2000.0  # px, normalises r for the division model's coefficients
CORNERS = [(1, -1), (-1, -1), (-1, 1), (1, 1)]  # detector corner order in page (x right, y up); test_order


def _newton(fun, dfun, y, x0, it=60):
    x = x0.copy()
    for _ in range(it):
        step = (fun(x) - y) / dfun(x)
        x = x - step
        if not np.all(np.isfinite(step)) or np.max(np.abs(step)) < 1e-12:
            break
    return x


class Radial:
    """p_u = c + (p_d - c) * r_u(r_d) / r_d. Subclasses give r_u(r_d) and its derivative."""

    names: tuple = ()

    def __init__(self, params, fixed_centre=False):
        self.p = np.asarray(params, float)
        self.fixed_centre = fixed_centre

    @property
    def c(self):
        return (W / 2 - 0.5, H / 2 - 0.5) if self.fixed_centre else (self.p[0], self.p[1])

    @property
    def k(self):
        return self.p if self.fixed_centre else self.p[2:]

    def undistort(self, pts):
        c = np.array(self.c)
        d = pts - c
        rd = np.hypot(d[:, 0], d[:, 1])
        rd = np.maximum(rd, 1e-9)
        ru = self.ru(rd)
        return c + d * (ru / rd)[:, None]

    def distort(self, pts):
        c = np.array(self.c)
        u = pts - c
        ru = np.maximum(np.hypot(u[:, 0], u[:, 1]), 1e-9)
        rd = _newton(self.ru, self.dru, ru, self.rd_guess(ru))
        return c + u * (rd / ru)[:, None]

    def rd_guess(self, ru):
        # bisection-free start: a coarse table inversion
        grid = np.linspace(1e-6, 3500, 20000)
        g = self.ru(grid)
        bad = ~np.isfinite(g) | (np.diff(g, prepend=-1.0) <= 0)
        n = int(np.argmax(bad)) if bad.any() else len(g)
        if n < 2:
            return ru.copy()
        return np.interp(ru, g[:n], grid[:n])

    def dru(self, rd, h=1e-3):
        return (self.ru(rd + h) - self.ru(rd - h)) / (2 * h)


class Division(Radial):
    """r_u = r_d / (1 + l1 (r_d/R0)^2 + l2 (r_d/R0)^4 ...) (Fitzgibbon's division model)."""

    def ru(self, rd):
        s = (rd / R0) ** 2
        den = 1.0 + sum(l * s ** (i + 1) for i, l in enumerate(self.k))
        return rd / den


class Fisheye(Radial):
    """OpenCV fisheye: theta_d = theta (1 + k1 th^2 + k2 th^4 + k3 th^6 + k4 th^8), r_d = f theta_d,
    r_u = f tan(theta). Params: cx, cy, f, k1..k4 (any trailing k may be absent = 0)."""

    def ru(self, rd):
        f = self.k[0]
        ks = self.k[1:]
        thd = rd / f
        poly = lambda th: th * (1 + sum(kk * th ** (2 * (i + 1)) for i, kk in enumerate(ks)))
        dpoly = lambda th: 1 + sum((2 * i + 3) * kk * th ** (2 * (i + 1)) for i, kk in enumerate(ks))
        th = _newton(poly, dpoly, thd, thd.copy())
        th = np.clip(th, 0, 1.55)
        return f * np.tan(th)


class Physical(Radial):
    """One-parameter projection r_d = f g(theta), r_u = f tan(theta). kind: equidistant (g=th),
    equisolid (2 sin th/2), stereographic (2 tan th/2), orthographic (sin th)."""

    kind = "equidistant"

    def ru(self, rd):
        f = self.k[0]
        x = rd / f
        if self.kind == "equidistant":
            th = x
        elif self.kind == "equisolid":
            th = 2 * np.arcsin(np.clip(x / 2, 0, 1))
        elif self.kind == "stereographic":
            th = 2 * np.arctan(x / 2)
        elif self.kind == "orthographic":
            th = np.arcsin(np.clip(x, 0, 1))
        return f * np.tan(np.clip(th, 0, 1.55))


def make(kind, params, fixed_centre=False):
    if kind.startswith("phys-"):
        m = Physical(params, fixed_centre)
        m.kind = kind[5:]
        return m
    return {"division": Division, "fisheye": Fisheye}[kind](params, fixed_centre)


def sheet_residuals(model, sheet_list, return_h=False):
    """Residual vector (px, distorted image) over every corner of every sheet, each sheet with its
    own homography fitted to the undistorted points."""
    res, hs = [], []
    for obj, img in sheet_list:
        und = model.undistort(img)
        Hm, _ = cv2.findHomography(obj, und, 0)
        pred_u = cv2.perspectiveTransform(obj[None], Hm)[0]
        pred = model.distort(pred_u)
        res.append((pred - img).ravel())
        hs.append(Hm)
    r = np.concatenate(res)
    return (r, hs) if return_h else r


def lm(fun, x0, steps, iters=80, lam=1e-3, rel=1e-9):
    x = np.asarray(x0, float)
    steps = np.asarray(steps, float)
    r = fun(x)
    cost = r @ r
    for _ in range(iters):
        J = np.empty((r.size, x.size))
        for i in range(x.size):
            h = steps[i]
            xp = x.copy(); xp[i] += h
            xm = x.copy(); xm[i] -= h
            J[:, i] = (fun(xp) - fun(xm)) / (2 * h)
        A = J.T @ J
        g = J.T @ r
        improved = False
        for _ in range(12):
            step = np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-12), -g)
            xn = x + step
            try:
                rn = fun(xn)
            except Exception:
                rn = None
            if rn is not None and np.all(np.isfinite(rn)) and rn @ rn < cost:
                done = (cost - rn @ rn) < rel * cost
                x, r, cost = xn, rn, rn @ rn
                lam = max(lam / 5, 1e-9)
                improved = True
                break
            lam *= 8
        if not improved or done:
            break
    return x, r


def fit(kind, x0, sheet_list, fixed_centre=False):
    f = lambda p: sheet_residuals(make(kind, p, fixed_centre), sheet_list)
    n_c = 0 if fixed_centre else 2
    steps = [0.05] * n_c + ([0.5] if kind != "division" else []) 
    steps += [1e-5] * (len(x0) - len(steps))
    x, r = lm(f, x0, steps)
    return x, r
