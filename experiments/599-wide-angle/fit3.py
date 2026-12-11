"""Fit candidate models on training sheets and test them on held-out sheets.
Observations: tag centres (mean of the 4 corners), printed centres from the manifest.
Splits: (A) inner sheets (centroid < R_SPLIT px from the image centre) -> outer sheets;
(B) one arrangement (142825) -> another arrangement (134319, trays and sheets moved);
(C) all sheets of three arrangements -> final model, reported with its own residual."""
import json, pickle, sys
import numpy as np
from common import sheets, centre_points, LAYOUT, W, H
from models import fit, make, sheet_residuals

M = pickle.load(open("det_more.pkl", "rb"))
R_SPLIT = 1150.0


def sheet_set(photos, min_tags=6):
    out = []
    for ph in photos:
        for g in sheets(M[ph]["merged"]):
            if len(g) < min_tags:
                continue
            obj, img, side = centre_points(g)
            r = float(np.hypot(*(img.mean(0) - [W / 2, H / 2])))
            out.append({"photo": ph, "obj": obj, "img": img, "side": side, "r": r, "page": LAYOUT[g[0].tag_id][0], "n": len(g)})
    return out


def score(kind, x, S, fc=False):
    m = make(kind, x, fc)
    e_all, pct_all = [], []
    for s in S:
        r = sheet_residuals(m, [(s["obj"], s["img"])]).reshape(-1, 2)
        e = np.hypot(*r.T)
        e_all.append(e); pct_all.append(100 * e / s["side"])
    e, p = np.concatenate(e_all), np.concatenate(pct_all)
    return {"rms_px": float(np.sqrt(np.mean(e ** 2))), "p95_px": float(np.percentile(e, 95)), "max_px": float(e.max()),
            "rms_pct_side": float(np.sqrt(np.mean(p ** 2))), "n_tags": int(e.size), "n_sheets": len(S)}


CANDS = [
    ("none", "division", [0.0], True, False),
    ("equisolid c-fixed (f)", "phys-equisolid", [1800.0], True, True),
    ("equidistant (c,f)", "phys-equidistant", [1963, 1590, 1675.0], False, True),
    ("equisolid (c,f)", "phys-equisolid", [1963, 1590, 1800.0], False, True),
    ("stereographic (c,f)", "phys-stereographic", [1963, 1590, 1405.0], False, True),
    ("division1 (c,l1)", "division", [1963, 1590, -0.5], False, True),
    ("division2 (c,l1,l2)", "division", [1963, 1590, -0.46, -0.07], False, True),
    ("fisheye (c,f,k1,k2)", "fisheye", [1963, 1590, 1700, 0.0, 0.0], False, True),
    ("fisheye (c,f,k1..k4)", "fisheye", [1963, 1590, 1700, 0.0, 0.0, 0.0, 0.0], False, True),
]


def run(split, train, test):
    print(f"\n== {split}: train {len(train)} sheets / {sum(s['n'] for s in train)} tags (r {min(s['r'] for s in train):.0f}-{max(s['r'] for s in train):.0f}),"
          f" test {len(test)} sheets / {sum(s['n'] for s in test)} tags (r {min(s['r'] for s in test):.0f}-{max(s['r'] for s in test):.0f})", flush=True)
    res = {}
    for name, kind, x0, fc, do_fit in CANDS:
        SL = [(s["obj"], s["img"]) for s in train]
        x = np.array(x0, float) if not do_fit else fit(kind, x0, SL, fc)[0]
        a, b = score(kind, x, train, fc), score(kind, x, test, fc)
        res[name] = {"kind": kind, "fixed_centre": fc, "params": x.tolist(), "train": a, "test": b}
        print(f"{name:24s} train rms {a['rms_px']:.3f}px ({a['rms_pct_side']:.3f}% side) p95 {a['p95_px']:.2f} | "
              f"test rms {b['rms_px']:.3f}px ({b['rms_pct_side']:.3f}%) p95 {b['p95_px']:.2f} max {b['max_px']:.2f}  params {np.round(x, 5).tolist()}", flush=True)
    return res


ARR = ["exp/142825_886606", "rig-1208/134319_026148", "rig-1208/134604_553906"]
allS = sheet_set(ARR)
out = {}
out["A inner->outer"] = run("A inner->outer", [s for s in allS if s["r"] < R_SPLIT], [s for s in allS if s["r"] >= R_SPLIT])
out["B 142825->134319"] = run("B 142825->134319", sheet_set(ARR[:1]), sheet_set(ARR[1:2]))
out["C all three -> 135125 repeat"] = run("C all three -> 135125 repeat", allS, sheet_set(["exp/135125_893513"]))
json.dump(out, open("fit3.json", "w"), indent=1)
