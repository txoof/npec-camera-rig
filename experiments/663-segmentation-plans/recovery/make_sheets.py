"""Contact sheets of the recovered hand outlines on their package photos (#715, metrology log 65.18).

Yellow: the recovered outline. Light blue: the surviving SAM 3 draft it started from, where there is one.
The package photos are not in the repo: they are the `images/` folders of the #663 packages in
~/temp.nobackup/scratch/663-segmentation-plans/ on media-server. Usage: python make_sheets.py OUTDIR
"""
import glob, os, sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "645-exp18-group-bias", "code"))
import roi  # noqa: E402

OUT = os.path.join(HERE, "..", "outlines")
PKG = os.path.expanduser("~/temp.nobackup/scratch/663-segmentation-plans/")
SETS = [("exp5", PKG + "exp5-test-plants/npec-663-outlines"),
        ("corrections1", PKG + "plan2-corrections/npec-663-corrections"),
        ("exp18-setB", PKG + "exp18-test/npec-663-exp18")]
FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
TILE, COLS = 240, 10


def draw(dr, fn, colour, width):
    for q in roi.polys(fn)[0]:
        dr.line(q + [q[0]], fill=colour, width=width)


for name, pkg in SETS:
    tiles = []
    for fn in sorted(glob.glob(os.path.join(OUT, name, "*.roi"))):
        stem = os.path.basename(fn)[:-4]
        img = Image.open(glob.glob(f"{pkg}/images/{stem}.*")[0]).convert("RGB")
        dr = ImageDraw.Draw(img)
        draft = os.path.join(OUT, name, "drafts", stem + ".roi")
        if os.path.exists(draft):
            draw(dr, draft, (90, 200, 255), 2)
        draw(dr, fn, (255, 230, 0), 3)
        img = img.resize((TILE, TILE * img.size[1] // img.size[0]))
        t = Image.new("RGB", (TILE, img.size[1] + 26), "white")
        t.paste(img, (0, 26))
        ImageDraw.Draw(t).text((4, 2), stem, fill="black", font=FONT)
        tiles.append(t)
    h = max(t.size[1] for t in tiles)
    rows = (len(tiles) + COLS - 1) // COLS
    sheet = Image.new("RGB", (COLS * (TILE + 8), rows * (h + 8)), "white")
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % COLS) * (TILE + 8), (i // COLS) * (h + 8)))
    path = os.path.join(sys.argv[1], f"recovered_{name}.jpg")
    sheet.save(path, quality=75)
    print(path, len(tiles), sheet.size)
