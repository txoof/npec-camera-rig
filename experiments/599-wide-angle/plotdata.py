"""Residual plot for the lens model (b-residuals.png)."""
import json, pickle
import numpy as np
from common import sheets, centre_points, W, H
from models import make, sheet_residuals
from undistort import Undistorter

BLUE, ORANGE, INK, GREY = "#257de0", "#f47230", "#191919", "#666666"
M = pickle.load(open("det_more.pkl", "rb"))
fit3 = json.load(open("fit3.json"))
final = json.load(open("lens_model.json"))["equisolid"]


def sheet_set(photos):
    out = []
    for ph in photos:
        for g in sheets(M[ph]["merged"]):
            if len(g) >= 6:
                obj, img, side = centre_points(g)
                out.append((obj, img, float(np.hypot(*(img.mean(0) - [W / 2, H / 2])))))
    return out


ARR = ["exp/142825_886606", "rig-1208/134319_026148", "rig-1208/134604_553906"]
S = sheet_set(ARR)


def resid(model, S):
    rad, err, xy, vec = [], [], [], []
    for obj, img, _ in S:
        r = sheet_residuals(model, [(obj, img)]).reshape(-1, 2)
        rad.append(np.hypot(*(img - model.c).T)); err.append(np.hypot(*r.T)); xy.append(img); vec.append(r)
    return np.concatenate(rad), np.concatenate(err), np.concatenate(xy), np.concatenate(vec)



r0, e0, _, _ = resid(make("division", [0.0], True), S)
A = fit3["A inner->outer"]["equisolid (c,f)"]
mA = make("phys-equisolid", A["params"])
inner = [s for s in S if s[2] < 1150]; outer = [s for s in S if s[2] >= 1150]
ri, ei, _, _ = resid(mA, inner); ro, eo, _, _ = resid(mA, outer)
mF = make("phys-equisolid", final["params"])
_, eF, xyF, vF = resid(mF, S)
T = pickle.load(open("tr_z075.pkl", "rb"))
u = Undistorter(T["kind"], T["params"], T["zoom"], T["size"], T["oc"])
rad_a = np.hypot(*(u.to_photo(T["after"]["xy"]) - u.c).T)
np.savez("plotdata.npz", r0=r0, e0=e0, ri=ri, ei=ei, ro=ro, eo=eo, eF=eF, xyF=xyF, vF=vF, cF=np.array(mF.c),
         rad_a=rad_a, res_a=T["after"]["resid"], res_b=T["before"]["resid"])
