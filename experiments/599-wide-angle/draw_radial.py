import json, numpy as np
from PIL import Image, ImageDraw, ImageFont
M = json.load(open("142825_886606.measure.json")); T = M["tags"]
F = lambda n, b=False: ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/DejaVuSans{'-Bold' if b else ''}.ttf", n)
W, H = 1720, 1000; L, R, TOP, BOT = 140, 1320, 120, 860
im = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(im)
XMAX, YMAX = 2600, 4.5
X = lambda r: L + (R - L) * r / XMAX; Y = lambda v: BOT - (BOT - TOP) * v / YMAX
INK, SUB, GRID = (30, 30, 30), (100, 100, 100), (225, 225, 225)
for v in np.arange(0, 4.51, 0.5):
    d.line((L, Y(v), R, Y(v)), fill=GRID, width=1); d.text((L - 10, Y(v)), f"{v:.1f}", font=F(18), fill=SUB, anchor="rm")
for r in range(0, 2601, 500):
    d.line((X(r), TOP, X(r), BOT), fill=GRID, width=1); d.text((X(r), BOT + 12), str(r), font=F(18), fill=SUB, anchor="ma")
d.line((L, BOT, R, BOT), fill=SUB, width=2); d.line((L, TOP, L, BOT), fill=SUB, width=2)
d.text((L + (R - L) / 2, BOT + 45), "distance of the tag's centre from the image centre (px)", font=F(20), fill=INK, anchor="ma")
d.multiline_text((45, TOP + (BOT - TOP) / 2), "px\nper\nmm", font=F(20), fill=INK, anchor="mm", align="center")
# reference lines: half width, image corner
for r, txt in ((2028, "left/right edge of photo"), (2535, "photo corner")):
    d.line((X(r), TOP, X(r), BOT), fill=SUB, width=2); d.text((X(r) - 6, TOP + 6), txt, font=F(15), fill=SUB, anchor="ra")
# where tray tags were missed
for r in (1637, 1797, 1845):
    d.polygon([(X(r), BOT - 4), (X(r) - 9, BOT - 22), (X(r) + 9, BOT - 22)], fill=(200, 30, 30))
d.text((X(1740), BOT - 30), "missed tray tags", font=F(15, True), fill=(200, 30, 30), anchor="md")
series = [("ppm_tan", "#f47230", "tri", "across the radius (tangential)"),
          ("ppm_side", "#00b894", "sq", "mean of the 4 tag\nedges / 30 mm"),
          ("ppm_rad", "#257de0", "dot", "along the radius (radial)")]
def mark(x, y, c, shape, s=6):
    if shape == "dot": d.ellipse((x - s, y - s, x + s, y + s), fill=c, outline="white")
    elif shape == "sq": d.rectangle((x - s, y - s, x + s, y + s), fill=c, outline="white")
    else: d.polygon([(x, y - s - 1), (x - s - 1, y + s), (x + s + 1, y + s)], fill=c, outline="white")
for key, c, shape, _ in series:
    for t in T: mark(X(t["r"]), Y(t[key]), c, shape)
# bin medians, joined
bins = [(300, 700), (700, 900), (900, 1100), (1100, 1300), (1300, 1500), (1500, 1700)]
for key, c, shape, name in series:
    pts = []
    for lo, hi in bins:
        s = [t for t in T if lo <= t["r"] < hi]
        if len(s) >= 3: pts.append((X(np.median([t["r"] for t in s])), Y(np.median([t[key] for t in s]))))
    d.line(pts, fill=c, width=3)
    d.text((pts[-1][0] + 12, pts[-1][1]), name.split(" (")[0] if "(" in name else "edge mean", font=F(16, True), fill=INK, anchor="lm")
# legend
lx, ly = 1340, 140
d.text((lx, ly), "each mark = one sheet tag", font=F(16, True), fill=INK); ly += 34
for key, c, shape, name in series:
    mark(lx + 10, ly + 10, c, shape, 8); d.multiline_text((lx + 28, ly), name.replace(" (", "\n(") if "(" in name else name, font=F(15), fill=INK); ly += 60
d.multiline_text((lx, ly + 10), "line = median per\n200 px band\n\n187 tags, 8 Dec\n14:28 UTC photo.\n11 Dec photo agrees\nto within 3%.\n\nNo sheet tag read\nbeyond 1640 px.", font=F(15), fill=SUB)
d.text((L, 30), "t2-extreme wide-angle lens: measured scale of 30.0 mm sheet tags against distance from the image centre", font=F(22, True), fill=INK)
d.text((L, 66), "A flat table seen by a lens without distortion would give one flat line. Here the scale along the radius falls from 3.5 to 1.0 px/mm.", font=F(17), fill=SUB)
im.save("radial-plot.png")
