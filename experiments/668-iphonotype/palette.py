"""Names, colours and markers for every #668 figure. Every figure imports this; none sets its own.

Colour = method (one colour per method across all figures, same as #663 where the method is shared,
experiments/663-segmentation-plans/harness/names.py). Marker shape = when the picture was taken.
Fill = scale: filled for each instrument's own scale, hollow for the tray-tag scale (decision 2, log 66).
"""

NAME = {
    "pixel_forest": "Pixel forest (rig)",
    "exg_helios": "Excess green, Helios's own analysis",
    "exg_helios_original": "Helios, uncorrected (fisheye) image",
    "ruleA": "Hue band + green cores (rule A)",
    "grow": "Grow (app)",
    "iphonotype": "iPhonotype",
    "calliper": "Callipers (39.95 mm tag)",
}

COLOR = {
    "pixel_forest": "#d62728",  # = #663 p2v1
    "exg_helios": "#006d77",
    "exg_helios_original": "#7fb8bd",  # filled; lighter than exg_helios
    "ruleA": "#ff7f0e",         # = #663 ruleA
    "grow": "#8a8a8a",          # = #663 grow
    "iphonotype": "#b15928",
    "calliper": "#000000",
}

ROLE_NAME = {"before": "Rig, before Helios", "helios": "Helios", "after": "Rig, after Helios", "iphon": "iPhonotype"}
ROLE_MARKER = {"before": "o", "helios": "D", "after": "s", "iphon": "^"}
ROLE_ORDER = ["before", "helios", "after"]

SCALE_NAME = {"own": "instrument's own scale", "tag": "tray-tag scale"}


def marker_kw(role, method, scale="own", size=7):
    """Matplotlib keyword arguments for one point: colour by method, shape by role, hollow for the tag scale."""
    c = COLOR[method]
    face = c if scale == "own" else "none"
    return dict(marker=ROLE_MARKER[role], markersize=size, markeredgecolor=c, markerfacecolor=face,
                linestyle="none", markeredgewidth=1.5)
