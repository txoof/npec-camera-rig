"""Residual plot (b-residuals.png) from plotdata.npz; run with a Python that has matplotlib."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
BLUE, ORANGE, INK, GREY = "#257de0", "#f47230", "#191919", "#666666"
W, H = 4056, 3040
d = np.load("plotdata.npz")
r0, e0, ri, ei, ro, eo, eF, xyF, vF = (d[k] for k in ["r0", "e0", "ri", "ei", "ro", "eo", "eF", "xyF", "vF"])
class _M: pass
mF = _M(); mF.c = d["cF"]
af = {"resid": d["res_a"]}; bf = {"resid": d["res_b"]}; rad_a = d["rad_a"]
fig, ax = plt.subplots(2, 2, figsize=(15, 10.5))
for a in ax.ravel():
    a.spines[["top", "right"]].set_visible(False)
    a.grid(color="#e6e6e6", lw=0.8); a.set_axisbelow(True)

# (a) no lens model
a = ax[0, 0]
a.scatter(r0, e0, s=10, color=ORANGE)
a.set_title("1. No lens model: each sheet fitted with its own straight-line (homography) map\n"
            f"rms {np.sqrt(np.mean(e0**2)):.2f} px, worst {e0.max():.1f} px", loc="left", fontsize=11, color=INK)
a.set_xlabel("distance of the tag from the image centre (px)"); a.set_ylabel("tag centre misfit (px)")

# (b) equisolid fitted on inner sheets, held out on outer sheets
a = ax[0, 1]
a.scatter(ri, ei, s=10, color=BLUE, label=f"sheets used for the fit (rms {np.sqrt(np.mean(ei**2)):.2f} px)")
a.scatter(ro, eo, s=10, color=ORANGE, label=f"held-out outer sheets (rms {np.sqrt(np.mean(eo**2)):.2f} px)")
a.axhline(0.1, color=GREY, lw=1, ls="--"); a.text(1250, 1.0, "dashed line: scatter of one tag centre\nbetween repeat photos, about 0.1 px", color=GREY, fontsize=9)
a.set_title("2. Equisolid lens model (3 numbers), fitted on the inner sheets only\n"
            "the outer sheets were not used for the fit", loc="left", fontsize=11, color=INK)
a.set_xlabel("distance of the tag from the distortion centre (px)"); a.set_ylabel("tag centre misfit (px)")
a.set_ylim(0, 1.6); a.legend(frameon=False, loc="upper left")

# (c) residual arrows over the frame, final model
a = ax[1, 0]
K = 300
a.quiver(xyF[:, 0], xyF[:, 1], vF[:, 0] * K, vF[:, 1] * K, angles="xy", scale_units="xy", scale=1, color=BLUE, width=0.0025)
a.plot(*mF.c, marker="+", ms=14, color=INK); a.text(mF.c[0] - 60, mF.c[1] + 150, "distortion centre (+)", fontsize=9, color=INK, ha="right")
a.plot(W / 2, H / 2, marker="x", ms=10, color=GREY); a.text(W / 2 + 60, H / 2 - 60, "image centre (x)", fontsize=9, color=GREY)
a.quiver([150], [2900], [1.0 * K], [0], angles="xy", scale_units="xy", scale=1, color=INK, width=0.0025)
a.text(150, 2820, "1 px", fontsize=9)
a.set_xlim(0, W); a.set_ylim(H, 0); a.set_aspect("equal")
a.set_title(f"3. Final model (all three sheet layouts), misfit of every tag as an arrow, x{K}\n"
            f"rms {np.sqrt(np.mean(eF**2)):.2f} px; arrows within one sheet that point one way = sheet not flat", loc="left", fontsize=11, color=INK)
a.set_xlabel("photo x (px)"); a.set_ylabel("photo y (px)")

# (d) scale after correction: tag-spacing px/mm against the app's scale-field plane
a = ax[1, 1]
a.scatter(rad_a, af["resid"], s=12, color=BLUE)
a.axhline(0, color=GREY, lw=1)
a.set_ylim(-3, 3)
a.set_title("4. After correction: each tag's px/mm (tag spacing) against the app's scale-field plane\n"
            f"sd {af['resid'].std():.2f}%, worst {np.abs(af['resid']).max():.1f}%   "
            f"(before correction: sd {bf['resid'].std():.1f}%, worst {np.abs(bf['resid']).max():.0f}%)",
            loc="left", fontsize=11, color=INK)
a.set_xlabel("distance of the tag from the distortion centre in the photo (px)"); a.set_ylabel("deviation from the plane (% of length)")

fig.suptitle("t2-extreme wide-angle lens, photo 8 Dec 14:28 UTC: how well the lens model fits the printed tag sheets", fontsize=13, x=0.01, ha="left")
fig.tight_layout()
fig.savefig("residuals.png", dpi=110)
