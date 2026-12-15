"""Report of the exp 18 group-bias test (#663): reads runs/exp18test/items_<m>.csv, writes results.md, per_item.csv, result.png, draft-pull table.
Claim: all 15 pairs of the 6 groups: 90% bootstrap interval (resample plants within group, 10 000, numpy default_rng seed 20261215) of the
ratio of group mean r (r = mask px / outline px) inside 0.95 to 1.05. Groups are by Soil only (nutrient and bacteria treatments pooled).
    python report18.py   (any python with numpy, matplotlib, cv2)"""
import csv, itertools, os, sys
import numpy as np
from common18 import *
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
METHODS = [("p2v1", "Plan 2 v1 (primary)"), ("f1", "Form 1"), ("f2", "Form 2"), ("grow", "Grow from cores"), ("margin20", "Blue margin 20"),
           ("margin10", "Blue margin 10"), ("ruleA", "Rule A"), ("sam3", "SAM 3 plant")]
PAIRS = list(itertools.combinations(GROUPS, 2)); NB = 10000; BSEED = SEED
LO, HI = 0.95, 1.05


def load(m):
    return [dict(r, r_=float(r["r"]), iou_=float(r["iou"]), mp=float(r["method_px"]), rp=float(r["ref_px"])) for r in csv.DictReader(open(f"{RUN}/items_{m}.csv"))]


def analyse(rows):
    A = {g: (np.array([r["r_"] for r in rows if r["group"] == g])) for g in GROUPS}
    rng = np.random.default_rng(BSEED)
    idx = {g: rng.integers(0, len(A[g]), (NB, len(A[g]))) for g in GROUPS}
    bm = {g: A[g][idx[g]].mean(1) for g in GROUPS}
    out = dict(n={g: len(A[g]) for g in GROUPS}, mean={g: A[g].mean() for g in GROUPS}, pair={})
    for a, b in PAIRS:
        est = A[a].mean() / A[b].mean(); lo, hi = np.percentile(bm[a] / bm[b], [5, 95])
        out["pair"][(a, b)] = (est, lo, hi, bool(lo >= LO and hi <= HI))
    out["pass"] = all(v[3] for v in out["pair"].values())
    out["worst"] = max(PAIRS, key=lambda p: max(abs(np.log(out["pair"][p][1])), abs(np.log(out["pair"][p][2]))))
    out["npass"] = sum(v[3] for v in out["pair"].values())
    return out


def main():
    key = {r["item"]: r for r in csv.DictReader(open(f"{RUN}/key.csv"))}
    res, per = {}, {}
    for m, _ in METHODS:
        rows = load(m); per[m] = rows
        res[m] = (analyse(rows), analyse([r for r in rows if "log61" not in r["in_training"]]))
    L = ["# Exp 18 group-bias test: results (#663)", "",
         "Scored once, frozen methods, 60 plants of capture 33918 (13 Nov 2026), cell rule, outlines = Aaron's corrected SAM 3 drafts (item numbers in `per_item.csv`). "
         "r = method pixels / outline pixels. Groups by Soil column only (nutrient and bacteria treatments pooled): a deviation from a full 6-group treatment test. "
         f"90% bootstrap by plant within group, {NB} resamples, seed {BSEED}, interval of the ratio of group mean r; pass = interval inside {LO} to {HI}; all 15 pairs must pass. "
         "Retrained models (plan 2 v1, forms 1 and 2) left out all 60 test plants; models sha256-verified before use.", "",
         "Ingest: 70 of 70 ROIs present, all inside their crops and on their cells, areas 3468 to 17184 px (median 7924). Item40 (planned blank, SAM 3 found nothing) came back with an outline (7948 px, on the plant) and is scored as a plant.", ""]
    L += ["## Verdict per method", "", "| Method | All 60: pairs passing | Verdict | Worst pair (est, 90% interval) | -C / Fl43 (est, interval) | Excl. log 61 (n): pairs passing | worst pair | -C/Fl43 |", "|---|---|---|---|---|---|---|---|"]
    for m, name in METHODS:
        a, b = res[m]
        def row(x):
            w = x["worst"]; p = x["pair"][w]; c = x["pair"][("-C", "Fl43")]
            return f"{x['npass']}/15", "PASS" if x["pass"] else "FAIL", f"{w[0]}/{w[1]} {p[0]:.3f} ({p[1]:.3f} to {p[2]:.3f})", f"{c[0]:.3f} ({c[1]:.3f} to {c[2]:.3f})"
        ra, rb = row(a), row(b)
        nb = sum(b["n"].values())
        L.append(f"| {name} | {ra[0]} | {ra[1]} | {ra[2]} | {ra[3]} | {rb[0]} ({nb}), {rb[1]} | {rb[2]} | {rb[3]} |")
    L += ["", "Group sizes, all: " + ", ".join(f"{g} {res['p2v1'][0]['n'][g]}" for g in GROUPS) + "; excluding log 61 plants: " + ", ".join(f"{g} {res['p2v1'][1]['n'][g]}" for g in GROUPS) + ".", "",
          "## Group mean r", "", "| Method | " + " | ".join(GROUPS) + " |", "|---|" + "---|" * 6]
    for m, name in METHODS:
        L.append(f"| {name} | " + " | ".join(f"{res[m][0]['mean'][g]:.3f}" for g in GROUPS) + " |")
    L += ["", "Excluding log 61 plants:", "", "| Method | " + " | ".join(GROUPS) + " |", "|---|" + "---|" * 6]
    for m, name in METHODS:
        L.append(f"| {name} | " + " | ".join(f"{res[m][1]['mean'][g]:.3f}" for g in GROUPS) + " |")
    L += ["", "## All 15 pairs (ratio of group mean r, 90% interval; * = outside 0.95 to 1.05)", ""]
    for m, name in METHODS:
        L += [f"### {name}", "", "| Pair | all 60 | excl. log 61 |", "|---|---|---|"]
        for p in PAIRS:
            f = lambda x: f"{x[0]:.3f} ({x[1]:.3f} to {x[2]:.3f}){'' if x[3] else ' *'}"
            L.append(f"| {p[0]} / {p[1]} | {f(res[m][0]['pair'][p])} | {f(res[m][1]['pair'][p])} |")
        L.append("")
    L += ["## Per-item summary", "", "| Method | mean r | median r | mean IoU |", "|---|---|---|---|"]
    for m, name in METHODS:
        r = per[m]; L.append(f"| {name} | {np.mean([x['r_'] for x in r]):.3f} | {np.median([x['r_'] for x in r]):.3f} | {np.nanmean([x['iou_'] for x in r]):.3f} |")
    # draft pull
    import score18 as S18
    its = {i.item_id: i for i in S18.outline_items(("draft", "blank_twin"))}
    pulls = []
    for k in key.values():
        if k["kind"] != "blank_twin": continue
        t, d = its[k["item"]].outline, its[k["twin_item"]].outline
        sam = np.load(f"{RUN}/sam3/{k['tray']}_{k['cell']}.npy")
        iou = lambda a, b: (a & b).sum() / max((a | b).sum(), 1)
        pulls.append(dict(twin=k["item"], draft_item=k["twin_item"], group=k["group"], twin_px=int(t.sum()), draft_px=int(d.sum()), sam3_px=int(sam.sum()),
                          r_draft_over_twin=d.sum() / t.sum(), iou_twin_draft=iou(t, d), iou_twin_sam3=iou(t, sam), iou_draft_sam3=iou(d, sam),
                          r_twin_over_sam3=t.sum() / max(sam.sum(), 1), r_draft_over_sam3=d.sum() / max(sam.sum(), 1)))
    with open(f"{RUN}/draft_pull.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(pulls[0])); w.writeheader(); w.writerows(pulls)
    P = lambda c: np.array([p[c] for p in pulls])
    L += ["", "## Draft pull (10 twins: outline drawn from scratch vs corrected SAM 3 draft of the same plant)", "",
          "| Twin | Draft item | Group | scratch px | corrected-draft px | draft / scratch | IoU scratch vs draft | IoU scratch vs SAM 3 | IoU draft vs SAM 3 |", "|---|---|---|---|---|---|---|---|---|"]
    for p in pulls:
        L.append(f"| {p['twin']} | {p['draft_item']} | {p['group']} | {p['twin_px']} | {p['draft_px']} | {p['r_draft_over_twin']:.3f} | {p['iou_twin_draft']:.3f} | {p['iou_twin_sam3']:.3f} | {p['iou_draft_sam3']:.3f} |")
    rr = P("r_draft_over_twin"); lo, hi = np.percentile(np.random.default_rng(BSEED).choice(rr, (NB, len(rr))).mean(1), [5, 95])
    pooled = sum(p["draft_px"] for p in pulls) / sum(p["twin_px"] for p in pulls)
    toward = int((P("iou_draft_sam3") > P("iou_twin_sam3")).sum())
    L += ["", f"Mean draft / scratch area {rr.mean():.3f} (90% bootstrap {lo:.3f} to {hi:.3f}), pooled {pooled:.3f}; mean IoU scratch vs draft {P('iou_twin_draft').mean():.3f}. "
          f"Mean IoU with the SAM 3 mask: scratch {P('iou_twin_sam3').mean():.3f}, corrected draft {P('iou_draft_sam3').mean():.3f}; the draft is closer to SAM 3 in {toward} of 10 twins. "
          f"Mean area / SAM 3 area: scratch {P('r_twin_over_sam3').mean():.3f}, draft {P('r_draft_over_sam3').mean():.3f}. "
          "SAM 3 reads about 9% large, so a pull toward it makes the outlines larger and the tested methods read lower (against the methods)."]
    open(f"{RUN}/results.md", "w").write("\n".join(L) + "\n")
    # per item csv
    with open(f"{RUN}/per_item.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["item", "group", "tray", "cell", "in_training", "ref_px"] + [f"{m}_{c}" for m, _ in METHODS for c in ("r", "iou")])
        base = per["p2v1"]
        for i, r0 in enumerate(base):
            w.writerow([r0["item"], r0["group"], r0["tray"], r0["cell"], r0["in_training"], r0["ref_px"]] + [v for m, _ in METHODS for v in (round(per[m][i]["r_"], 4), round(per[m][i]["iou_"], 4))])
    # picture
    fig, axs = plt.subplots(2, 4, figsize=(20, 10), sharex=True)
    for ax, (m, name) in zip(axs.ravel(), METHODS):
        x = res[m][0]; ys = np.arange(len(PAIRS))[::-1]
        for y, p in zip(ys, PAIRS):
            e, lo_, hi_, ok = x["pair"][p]
            ax.plot([lo_, hi_], [y, y], color="#1b7837" if ok else "#b2182b", lw=2.5); ax.plot(e, y, "o", color="k", ms=4)
        ax.axvspan(LO, HI, color="#999", alpha=.25); ax.axvline(1, color="k", lw=.5)
        ax.set_yticks(ys); ax.set_yticklabels([f"{a} / {b}" for a, b in PAIRS], fontsize=7)
        ax.set_title(f"{name}: {'PASS' if x['pass'] else 'FAIL'} ({x['npass']}/15)"); ax.set_xlim(0.6, 1.5)
    for ax in axs[1]: ax.set_xlabel("ratio of group mean r, 90% interval (grey band 0.95 to 1.05)")
    fig.tight_layout(); fig.savefig(f"{PKGROOT}/result.png", dpi=80)


main()
