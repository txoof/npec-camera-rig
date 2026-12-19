"""#668 three-way step 9b: side-by-side crops (plan section 9, F5 [UU]), in time order: iPhonotype close still (09:36), rig headline photo, Helios scan.
Same 60 mm square on all three (the square of iPhonotype's primary.npz; carried into the rig and Helios pictures by the affine map of aperture_three.py), the mask outline
of the rig (4 mm2 pixel forest) and of Helios in each system's own colour, a 10 mm scale bar, the time (UTC). The iPhonotype close-still masks are not in the downloaded
files, so that panel shows the still with the square only. Panels are turned by whole quarter turns only (never mirrored) so the tag cell A1 lies on the same side:
the row direction (A1 towards A2) points down in every panel. Selection rule, fixed in the plan: per category the 2 largest gaps beyond noise (largest of the three pair gaps
inside the square, own scale, among plants with at least one pair beyond its threshold) and the 2 that agree best (smallest largest pair gap); 6 plants per sheet.
No new outlines are drawn.   Output: three-way/figs/UU_F5_crops_<n>.png, figs/crops_selection.csv."""
import csv, glob, json, math, os, sqlite3, sys
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import palette as PL
from aperture_three import affine, apply, load_mask, PRIMARY, EXPORT
from helios_export import read_xsel, mask_bool
H = os.path.expanduser("~/temp.nobackup/npec-668-data"); OUT = f"{H}/three-way"; FIG = f"{OUT}/figs"
R = lambda p: list(csv.DictReader(open(p)))
BANDS = ["<10", "10-50", "50-100", "100-200", "200-500", ">500"]
NM = {"R": PL.NAME["pixel_forest"], "H": "Helios", "I": "iPhonotype"}
COL = {"R": PL.COLOR["pixel_forest"], "H": PL.COLOR["exg_helios"], "I": PL.COLOR["iphonotype"]}
SES = f"{H}/iphonotype-dec16/New/1337BCEF-0D6F-4818-A3A2-5E8799607E97.ft2dphenosession"
fl = lambda r, k: float(r[k]) if r.get(k, "") not in ("", None) else float("nan")


def rot_to_down(img, v):
    f = lambda a: (a[1], -a[0])
    for k in range(4):
        if abs(v[0]) < abs(v[1]) and v[1] > 0: return np.rot90(img, k)
        v = f(v)
    return img


def main():
    S = R(f"{OUT}/stats.csv"); headline = "0940" if any(r["photo"] == "0940" for r in S) else "0935"
    cap = {"0935": 5740, "0940": 5741}[headline]; rig_t = {"0935": "09:35:50", "0940": "09:40:50"}[headline]
    L = R(f"{OUT}/three_long.csv"); C = {r["name"]: r for r in R(f"{OUT}/categories.csv")}
    LAB = {r["name"]: r for r in R(f"{OUT}/three_way_labels.csv") if r["rig_photo"] == headline}
    noise = {r["band_mm2"]: (float(r["rig_5min_p95"]), float(r["iphonotype_view_to_view_p95"])) for r in R(f"{OUT}/noise.csv")}
    growth = {(r["gap"], r["band_mm2"]): float(r["abs_p95"]) for r in R(f"{OUT}/growth.csv")}
    thr = {"R-I": lambda b: math.hypot(*noise[b]), "R-H": lambda b: noise[b][0] + growth[("iph_to_helios" if headline != "1000" else "rig10_to_helios", b)], "H-I": lambda b: noise[b][1] + growth[("iph_to_helios", b)]}
    cand = []
    for r in L:
        n = r["name"]
        if n not in LAB or LAB[n].get("R", "") in ("", None): continue
        lb = LAB[n]; v = {"R": float(lb["R"]), "H": float(lb["H"]), "I": float(lb["I"])}; b = lb["band"]
        gaps = {p: abs(v[p[0]] / v[p[2]] - 1) for p in thr}; beyond = [gaps[p] > thr[p](b) for p in thr]
        cand.append(dict(name=n, r=r, max_gap=max(gaps.values()), beyond=any(beyond), band=b))
    cats = [("leaves into the next cell", lambda c: c["C1"] == "1"), ("rig image centre", lambda c: c["C3_rig_centre"] == "1"), ("iPhonotype leaf colour, top quarter", lambda c: c["C4_iph"] == "1"),
            ("soil share, top quarter", lambda c: c["C5_5741"] == "1"), ("flagged at 09:35:50", lambda c: c["C7_flag0935"] == "1"), ("size over 500 mm2", lambda c: c["band"] == ">500" if "band" in c else False),
            ("size 10 to 50 mm2", lambda c: c["band"] == "10-50")]
    sel = []
    for lab, fn in cats:
        pool = [c for c in cand if fn({**C[c["name"]], "band": c["band"]})]
        big = sorted([c for c in pool if c["beyond"]], key=lambda c: -c["max_gap"])[:2]
        best = sorted([c for c in pool if c not in big], key=lambda c: c["max_gap"])[:2]
        sel += [(lab, "largest gap beyond noise", c) for c in big] + [(lab, "agree best", c) for c in best]
    # images and geometry
    z = np.load(PRIMARY, allow_pickle=False); box = {}
    for i, n in enumerate(z["name"]):
        t, c = str(n).split("-"); ys, xs = np.nonzero(z["area_mm2"][i] > 0)
        box[(int(t), c)] = cv2.boxPoints(cv2.minAreaRect(np.c_[xs + z["xy0"][i][0], ys + z["xy0"][i][1]].astype(np.float32)))
    con = sqlite3.connect(f"file:{H}/prod/rig.db?mode=ro", uri=True)
    cen = {}
    for cc in (5740, cap):
        for t, c, x, y in con.execute("select tray_id,cell,centre_x_px,centre_y_px from cell_reading where capture_id=? and tray_id is not null", (cc,)):
            cen.setdefault(cc, {}).setdefault(t, {})[c] = np.array([x, y])
    rimg = cv2.cvtColor(cv2.imread(f"{H}/prod/experiments/2026-11-26_0d21bcf9/stills/2026-12-16/{ {5740: '093550_147349', 5741: '094050_161642'}[cap] }.jpg"), cv2.COLOR_BGR2RGB)
    rmask = load_mask(cap, "4.0")
    hs = {r["scan"]: r for r in R(f"{OUT}/s1/helios_scale.csv") if r["image_variant"] == "FishEyeCorrected"}
    hel = {}
    for scan, r in hs.items():
        tray = int(r["tray_tag"]); hsn, date = scan.split("_")
        stem = os.path.basename(glob.glob(f"{EXPORT}/Analysis/PlantMask/141_*_{date}_*_PS_Tray_{hsn}_RGB2_PlantMask.xsel")[0]).split("_RGB2_")[0]
        _, _, _, polys = read_xsel(glob.glob(f"{EXPORT}/Analysis/TrayMask/{stem}_RGB2_*_TrayMask.xsel")[0])
        psx, _, _, _ = read_xsel(f"{EXPORT}/Analysis/PlantMask/{stem}_RGB2_PlantMask.xsel")
        hel[tray] = dict(stem=stem, polys={k: v.mean(0) for k, v in polys.items()}, ppm=1 / psx, time=glob.glob(f"{EXPORT}/Measurement/{stem}_RGB2_Original.png") and stem.split("_")[2:4])
        hel[tray]["utc"] = (lambda d, t: f"{(int(t.split('-')[0]) - 1):02d}:{t.split('-')[1]}:{t.split('-')[2]}")(*stem.split("_")[2:4])
    hcache = {}
    inv = json.load(open(f"{H}/iphonotype-site/Overheads/inventory.json"))
    cover = {(int(r["tray"]), r["name"].split("-")[1]): r for r in R(f"{H}/iphonotype-site/Overheads/coverage.csv") if r["close"] == "True"}
    pos = {r["name"]: r for r in R(f"{H}/iphonotype-site/Evidence/positions.csv")}
    icache = {}
    PAD = 25

    def crop(img, poly, pad=PAD):
        x0, y0 = np.floor(poly.min(0)).astype(int) - pad; x1, y1 = np.ceil(poly.max(0)).astype(int) + pad
        x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, img.shape[1]), min(y1, img.shape[0])
        return img[y0:y1, x0:x1], np.array([x0, y0])

    def outline(img, m, off, poly, colour):
        img = np.ascontiguousarray(img).copy()
        cs, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        cv2.drawContours(img, cs, -1, colour, 2)
        cv2.polylines(img, [np.round(poly - off).astype(np.int32).reshape(-1, 1, 2)], True, (255, 255, 255), 1)
        return img

    panels = []
    for lab, kind, c in sel:
        r = c["r"]; t, cell = int(r["tray"]), r["cell"]; bx = box[(t, cell)]
        # rig
        common = [k for k in cen[5740][t] if k in cen[cap][t] and k != "A1"]
        M, _ = affine(np.array([cen[5740][t][k] for k in common]), np.array([cen[cap][t][k] for k in common])); p = apply(M, bx) if cap != 5740 else bx
        a0 = cen[cap][t]["A2"] - cen[cap][t]["A1"]
        im, off = crop(rimg, p); m = rmask[off[1]:off[1] + im.shape[0], off[0]:off[0] + im.shape[1]]
        rp = rot_to_down(outline(im, m, off, p, tuple(int(x * 255) for x in matplotlib_rgb(COL["R"]))), a0)
        rppm = 1 / math.sqrt(fl(r, f"rig_{headline}_4.0_cell_own") / max(fl(r, f"rig_{headline}_4.0_cell_px"), 1))
        # Helios
        h = hel[t]
        if t not in hcache:
            hcache[t] = (cv2.cvtColor(cv2.imread(f"{EXPORT}/Measurement/{h['stem']}_RGB2_FishEyeCorrected.png"), cv2.COLOR_BGR2RGB), mask_bool(f"{EXPORT}/Analysis/PlantMask/{h['stem']}_RGB2_PlantMask.png"))
        himg, hm = hcache[t]
        common = [k for k in cen[5740][t] if k in h["polys"] and k != "A1"]
        Mh, _ = affine(np.array([cen[5740][t][k] for k in common]), np.array([h["polys"][k] for k in common])); hp = apply(Mh, bx)
        hv = Mh[:2].T @ (cen[5740][t]["A2"] - cen[5740][t]["A1"])
        him, hoff = crop(himg, hp); hmm = hm[hoff[1]:hoff[1] + him.shape[0], hoff[0]:hoff[0] + him.shape[1]]
        hpn = rot_to_down(outline(him, hmm, hoff, hp, tuple(int(x * 255) for x in matplotlib_rgb(COL["H"]))), hv)
        # iPhonotype close still
        cv = cover[(t, cell)]; still = pos[r["name"]]["still"]
        if still not in icache: icache[still] = cv2.cvtColor(cv2.imread(f"{SES}/{inv[still]['rgb_original']}", cv2.IMREAD_COLOR | cv2.IMREAD_IGNORE_ORIENTATION), cv2.COLOR_BGR2RGB)
        x0, y0, x1, y1 = (int(cv[k]) for k in ("x0", "y0", "x1", "y1")); ip = icache[still][max(y0 - PAD, 0):y1 + PAD, max(x0 - PAD, 0):x1 + PAD].copy()
        cv2.rectangle(ip, (min(PAD, x0), min(PAD, y0)), (min(PAD, x0) + x1 - x0, min(PAD, y0) + y1 - y0), (255, 255, 255), 1)
        ip = np.rot90(ip, 3)    # rows run right in the phone still; turned a quarter turn clockwise so they run down
        ippm = math.sqrt(float(cv["aperture_px"]) / float(cv["aperture_mm2"]))
        panels.append((lab, kind, c, [(NM["I"], "09:36", ip, ippm, COL["I"], "no outline (not in the downloaded files)"), (NM["R"], rig_t, rp, rppm, COL["R"], "outline of the pixel forest mask"),
                                      ("Helios", h["utc"], hpn, h["ppm"], COL["H"], "outline of Helios's mask")]))
    with open(f"{FIG}/crops_selection.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["sheet", "category", "why", "position", "largest_pair_gap", "size_mm2"])
        for i, (lab, kind, c, _) in enumerate(panels): w.writerow([i // 3 + 1, lab, kind, c["name"], f"{c['max_gap']:.3f}", c["band"]])
    n_sheets = math.ceil(len(panels) / 3)
    for s in range(n_sheets):
        part = panels[s * 3:(s + 1) * 3]
        fig, axs = plt.subplots(len(part), 3, figsize=(16, 9), dpi=120)
        axs = np.atleast_2d(axs)
        for i, (lab, kind, c, ps) in enumerate(part):
            for j, (nm, tm, im, ppm, colr, note) in enumerate(ps):
                ax = axs[i, j]; ax.imshow(im); ax.axis("off")
                bar = 10 * ppm; ax.plot([8, 8 + bar], [im.shape[0] - 10] * 2, color="white", lw=4); ax.text(8, im.shape[0] - 18, "10 mm", color="white", fontsize=12, va="bottom")
                ax.set_title(f"{nm}, {tm} UTC", fontsize=14, color=colr)
            import textwrap as _tw; axs[i, 0].text(-0.06, 0.5, f"tray {c['name'].split('-')[0]}, cell {c['name'].split('-')[1]}\n" + _tw.fill(lab, 22) + "\n(" + kind + ")", transform=axs[i, 0].transAxes, ha="right", va="center", fontsize=13)
        fig.suptitle(f"The same 60 mm square seen by three systems, in time order (sheet {s + 1} of {n_sheets})", fontsize=22)
        import textwrap; fig.text(0.5, 0.012, "\n".join(textwrap.wrap("16 December 2026, chamber D6 (potato). White box: the 60 mm square. Coloured line: the plant outline of that system (iPhonotype's outlines are not available). The tray's tag cell is at the top of every picture. White bar: 10 mm. Pictures are turned in quarter turns only, never mirrored.", 120)), fontsize=14, ha="center", va="bottom")
        fig.subplots_adjust(top=0.90, bottom=0.16, left=0.19, right=0.99, wspace=0.03, hspace=0.18); fig.savefig(f"{FIG}/UU_F5_crops_{s + 1}.png"); plt.close(fig)
    print("sheets", n_sheets, "panels", len(panels))
    # figure list into results/three_way.md (before the Reading section); rerun-safe
    mdp = f"{OUT}/results/three_way.md"; md = open(mdp).read()
    md = md.split("## Figures")[0].split("## Reading (pending review)")[0]
    idx = open(f"{FIG}/INDEX.md").read().split("\n\n", 1)[1].strip().split("\n")
    idx += [f"- `UU_F5_crops_{i + 1}.png`: F5 [UU]: side-by-side crops, sheet {i + 1} of {n_sheets} (selection in crops_selection.csv); rig 11:15:50 crops not made (log only)." for i in range(n_sheets)]
    md += ("## Figures (three-way/figs/; [UU] = marked for the UU presentation)\n\n" + "\n".join(idx) + "\n\n"
           "## Method notes\n\n- C6 (height) dropped (decision D2); both scales shown (D1); Helios noise not measured (D3); smallest rig piece 4 mm2 headline (D4); headline photo against iPhonotype set by the 09:35:50 check (D5): see the check result above.\n"
           "- iPhonotype per-position masks of the close stills are not in the downloaded files, so no iPhonotype outlines are drawn; its values are its reference column.\n"
           "- The rig photos of 15 and 17 Dec were copied read only from production; list with SHA-256 in copied_sha256.txt.\n\n"
           "## Reading (pending review)\n\nNot written: the interpretation waits for review. Numbers above are as computed.\n")
    open(mdp, "w").write(md)


def matplotlib_rgb(h):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))


if __name__ == "__main__":
    main()
