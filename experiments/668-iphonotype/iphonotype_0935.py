"""#668 iPhonotype stage: pixel forest (frozen, as prod_trips.py) on the production 09:35:50 and 10:00:50 UTC stills of 16 Dec,
against iPhonotype's own 'reference' area. Writes iphonotype/forest_vs_reference.csv, the figure, results/iphonotype.md."""
import csv, os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import rig_forest as RF
import geometry as G
from pathlib import Path
from scipy.stats import spearmanr
H = os.path.expanduser("~/temp.nobackup/npec-668-data")
P = f"{H}/prod"; OUT = f"{H}/iphonotype"; os.makedirs(OUT, exist_ok=True)
G.DBS["R444"] = Path(P) / "rig.db"; G.BASES["R444"] = Path(P); G._conns.pop("R444", None)
RF.R444 = P; RF.OUT = OUT; os.makedirs(f"{OUT}/masks", exist_ok=True)
CAPS = {"0935": 5740, "1000": 5745}
TRAYS = {1, 2, 3, 4, 5, 6, 7, 10, 19, 21, 27}

def forest():
    fn = RF.model(); res = {}
    for k, cap in CAPS.items():
        rows, info = RF.run_photo(fn, cap, "prod", TRAYS, save_mask=True)
        print(k, info, flush=True)
        res[k] = {(int(r["tray_tag"]), r["cell"]): float(r["area_mm2"]) for r in rows if r["scale_source"] == "own" and r["cell"] != "A1"}
    return res

def ref(k):
    out = {}
    for r in csv.DictReader(open(f"{H}/iphonotype-site/Evidence/{k}/comparison.csv")):
        if all(r[c] == "True" for c in ("pot_present", "still_complete", "camera_complete", "primary")):
            t, c = r["name"].split("-"); out[(int(t), c)] = (float(r["reference"]), float(r["aaron"]) if r["aaron"] else np.nan, int(r["tray"]))
    return out

def stat(a, b):
    d = np.array(a) / np.array(b) - 1
    return dict(n=len(d), med=float(np.median(d)), q1=float(np.percentile(d, 25)), q3=float(np.percentile(d, 75)))

if __name__ == "__main__":
    f = forest(); R = {k: ref(k) for k in CAPS}
    keys = sorted(R["0935"]); miss = [k for k in keys if k not in f["0935"]]
    md = [f"# iPhonotype vs pixel forest\n", f"Positions used (pot, still, camera complete, primary): 0935 {len(R['0935'])}, 1000 {len(R['1000'])}. Not in forest output: {len(miss)} {miss[:10]}"]
    keys = [k for k in keys if k in f["0935"]]
    fo = [f["0935"][k] for k in keys]; rf = [R["0935"][k][0] for k in keys]; ar = [R["0935"][k][1] for k in keys]
    ok = ~np.isnan(ar)
    sp = spearmanr(np.array(fo)[ok], np.array(ar)[ok]).correlation
    md.append(f"Spearman forest vs site 'aaron' mask (same photo, n={ok.sum()}): {sp:.3f}")
    print("spearman", sp)
    with open(f"{OUT}/forest_vs_reference.csv", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow("tray cell forest_mm2_0935 reference_mm2 aaron_mm2 forest_mm2_1000 reference_1000".split())
        for k in keys:
            w.writerow([k[0], k[1], f["0935"][k], R["0935"][k][0], R["0935"][k][1], f["1000"].get(k, ""), R["1000"].get(k, ("",))[0]])
    s = stat(fo, rf); sa = stat(np.array(ar)[ok], np.array(rf)[ok])
    md.append(f"0935 forest/reference-1: median {s['med']:+.3f}, middle half {s['q1']:+.3f} to {s['q3']:+.3f}, n={s['n']}")
    md.append(f"0935 site mask/reference-1: median {sa['med']:+.3f}, middle half {sa['q1']:+.3f} to {sa['q3']:+.3f}, n={sa['n']}")
    k2 = [k for k in keys if k in f["1000"] and k in R["1000"]]
    s2 = stat([f["1000"][k] for k in k2], [R["1000"][k][0] for k in k2])
    md.append(f"1000 repeat forest/reference-1: median {s2['med']:+.3f}, middle half {s2['q1']:+.3f} to {s2['q3']:+.3f}, n={s2['n']}")
    md.append("Per tray median forest/reference-1 (0935):")
    for t in sorted({k[0] for k in keys}):
        kk = [k for k in keys if k[0] == t]
        sv = stat([f["0935"][k] for k in kk], [R["0935"][k][0] for k in kk]); md.append(f"- tray tag {t}: {sv['med']:+.3f} (n={sv['n']})")
    apd = {}
    for r in csv.DictReader(open(f"{H}/iphonotype-site/Evidence/0935/comparison.csv")):
        t, c = r["name"].split("-"); apd[(int(t), c)] = float(r["camera_aperture"])
    apv = np.array([apd[k] for k in keys])  # numeric, only the positions used
    md.append(f"iPhonotype camera_aperture over the {len(apv)} positions used (mm2, numeric): min {apv.min():.1f}, median {np.median(apv):.1f}, max {apv.max():.1f}")
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    import palette as PL
    fig, ax = plt.subplots(figsize=(16, 9), dpi=110)
    ax.scatter(rf, fo, s=28, color=PL.COLOR["pixel_forest"], alpha=.75, label=f"{PL.NAME['pixel_forest']} vs {PL.NAME['iphonotype']} (one dot per plant)")
    m = max(max(rf), max(fo)) * 1.05; ax.plot([0, m], [0, m], "k--", lw=1, label="1:1 line")
    ax.set_xlim(0, m); ax.set_ylim(0, m); ax.set_aspect("equal")
    ax.set_xlabel("iPhonotype plant area, mm² (seen from above, phone photos)"); ax.set_ylabel("Pixel forest plant area, mm² (rig photo, own scale)")
    side = "larger" if s["med"] > 0 else "smaller"
    ax.set_title(f"Pixel forest reads a median {abs(s['med'])*100:.0f}% {side} than iPhonotype (middle half {s['q1']*100:+.0f}% to {s['q3']*100:+.0f}%)")
    ax.legend(loc="upper left"); ax.grid(alpha=.3)
    fig.text(0.01, 0.01, f"Rig photo 16 Dec 09:35:50 UTC, production rig chamber D6 (potato), {len(keys)} plants, iPhonotype 'reference' column, no Helios scans for this date.", fontsize=10)
    os.makedirs(os.path.expanduser("~/temp.nobackup/scratch/668-iphonotype"), exist_ok=True)
    fig.savefig(os.path.expanduser("~/temp.nobackup/scratch/668-iphonotype/66_iphonotype_forest_vs_reference.png"))
    open(f"{H}/results/iphonotype.md", "w").write("\n".join(md) + "\n"); print("\n".join(md))
