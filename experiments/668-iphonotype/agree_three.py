"""#668 three-way step 8: statistics, three-way labels, category shares, scorecard -> results/three_way.md (numbers as computed; the interpretation is a separate section).
Reads three_long.csv, categories.csv, noise.csv, growth.csv, flag0935.csv, noise_growth.md results. Writes (in three-way/) stats.csv, per_plant.csv, tray_medians.csv,
three_way_labels.csv, category_shares.csv, empty_floor.csv, scorecard.csv and ../three-way/results/three_way.md.
Pairs (A first: ratio = A/B - 1): R-I rig vs iPhonotype; R-H rig vs Helios; H-I Helios vs iPhonotype. Rig photo for R-I: the headline set by the 09:35:50 check (flag0935), 09:35:50 beside;
for R-H: 10:00:50, 11:15:50 beside (the trays moved 37 to 96 mm and were handled in between). Smallest rig piece 4 mm2 headline, 0.5 mm2 beside.
Plant sets: R-I and H-I the 193 primary positions; R-H those plus the 5 partly imaged. Analysed = both values > 0 and geometric mean >= 10 mm2; the rest counted, kept out of medians.
Resampling: 11 trays with replacement, 10,000 times, seed 16. Threshold of a pair per size band: R-I sqrt(nR^2+nI^2); R-H nR + g(rig10_to_helios); H-I nI + g(iph_to_helios);
nR rig 5-minute 95th percentile, nI iPhonotype view to view, g the 95th percentile of |change| over the gap (growth not corrected), Helios noise not measured."""
import csv, os, collections, math
import numpy as np
from scipy.stats import spearmanr
H = os.path.expanduser("~/temp.nobackup/npec-668-data"); OUT = f"{H}/three-way"
EDGES = [10, 50, 100, 200, 500]; BANDS = ["<10", "10-50", "50-100", "100-200", "200-500", ">500"]
band = lambda v: BANDS[int(np.searchsorted(EDGES, v, side="right"))]
R = lambda p: list(csv.DictReader(open(p)))
rng = np.random.default_rng(16)
TRAYS = [1, 2, 3, 4, 5, 6, 7, 10, 19, 21, 27]
IDX = rng.integers(0, 11, size=(10000, 11))


def fl(r, k):
    v = r.get(k, "")
    return float(v) if v not in ("", None) else float("nan")


def boot_median(vals_by_tray):
    ts = [np.asarray(vals_by_tray.get(t, []), float) for t in TRAYS]
    meds = [np.median(np.concatenate([ts[i] for i in ix])) if sum(len(ts[i]) for i in ix) else np.nan for ix in IDX]
    return np.nanpercentile(meds, [2.5, 97.5])


def pct(x): return f"{x*100:+.1f}%"


def main():
    L = R(f"{OUT}/three_long.csv"); C = {r["name"]: r for r in R(f"{OUT}/categories.csv")}
    noise = {r["band_mm2"]: (float(r["rig_5min_p95"]), float(r["iphonotype_view_to_view_p95"])) for r in R(f"{OUT}/noise.csv")}
    growth = {(r["gap"], r["band_mm2"]): float(r["abs_p95"]) for r in R(f"{OUT}/growth.csv")}
    nflag = open(f"{OUT}/noise_growth.md").read()
    headline_photo = "0940" if "Headline photo against iPhonotype: 09:40:50" in nflag else "0935"
    beside_photo = "0935" if headline_photo == "0940" else "0940"
    plants = [r for r in L if r["group"] in ("plant", "partial", "plant_no_clear_leaf")]
    prim = [r for r in plants if r["iph_primary"] == "1"]
    # R-H growth term: the change over the gap the rig photo actually spans: 10:00:50 -> Helios; for the 09:40:50 photo (replacing 09:35:50) the measured 09:35:50 -> Helios change (review fix, 2026-12-19)
    thr = lambda pair, b, rphoto="1000": {"R-I": math.hypot(noise[b][0], noise[b][1]), "R-H": noise[b][0] + growth[(("iph_to_helios" if rphoto != "1000" else "rig10_to_helios"), b)], "H-I": noise[b][1] + growth[("iph_to_helios", b)]}[pair]
    def getv(r, s, cut, sc, photo=None, mn="4.0"):
        if s == "R":
            k = f"rig_{photo}_{mn}_{cut}_{sc}"
            return fl(r, k)
        if s == "H": return fl(r, f"helios_{cut}_{sc}")
        return fl(r, f"iph_ref_{sc if sc != 'ip' else 'own'}")
    stats_rows, per_plant = [], []
    md = []
    def run(pair, photo, mn, cut, sc, label):
        A, B = pair.split("-")
        pop = prim if pair != "R-H" else plants
        pr = []
        tiny = 0
        for r in pop:
            a = getv(r, A, cut, "ip" if sc == "ip" and A == "R" else sc, photo, mn); b = getv(r, B, cut, "own" if sc == "ip" else sc, photo, mn)
            if not (a == a and b == b) or a <= 0 or b <= 0 or (a * b) ** .5 < 10: tiny += 1; continue
            pr.append((r, a, b))
        ratio = np.array([a / b - 1 for _, a, b in pr]); trays = np.array([int(r["tray"]) for r, _, _ in pr])
        byt = {t: ratio[trays == t] for t in TRAYS}
        q = np.percentile(ratio, [5, 25, 50, 75, 95]); ci = boot_median(byt)
        la = np.log([a for _, a, _ in pr]); lb = np.log([b for _, _, b in pr]); d = la - lb; gm = (la + lb) / 2
        ba_med = float(np.median(d)); ba_lo, ba_hi = np.percentile(d, [2.5, 97.5])
        A_ = np.array([a for _, a, _ in pr]); B_ = np.array([b for _, _, b in pr])
        rho = float(spearmanr(A_, B_).correlation)
        per_tray_rho = {t: (float(spearmanr(A_[trays == t], B_[trays == t]).correlation) if (trays == t).sum() >= 5 else float("nan")) for t in TRAYS}
        qa = np.digitize(A_, np.percentile(A_, [25, 50, 75])); qb = np.digitize(B_, np.percentile(B_, [25, 50, 75]))
        row = dict(pair=pair, photo=photo, min_piece=mn, cut=cut, scale=sc, label=label, n=len(pr), n_excluded_tiny_or_zero=tiny,
                   median=q[2], q1=q[1], q3=q[3], p5=q[0], p95=q[4], ci_lo=ci[0], ci_hi=ci[1], ba_bias=math.exp(ba_med) - 1, ba_lo=math.exp(ba_lo) - 1, ba_hi=math.exp(ba_hi) - 1,
                   spearman=rho, same_quarter=float((qa == qb).mean()), spearman_per_tray_min=np.nanmin(list(per_tray_rho.values())), spearman_per_tray_max=np.nanmax(list(per_tray_rho.values())))
        for b in BANDS:
            m = [(x) for x, (r, a, bb) in zip(d, pr) if band(math.exp((np.log(a) + np.log(bb)) / 2)) == b]
            row[f"ba_median_{b}"] = (math.exp(np.median(m)) - 1) if m else float("nan"); row[f"n_{b}"] = len(m)
        stats_rows.append(row)
        tm = []
        for t in TRAYS:
            idx = trays == t
            if idx.sum(): tm.append(dict(pair=pair, photo=photo, min_piece=mn, cut=cut, scale=sc, tray=t, n=int(idx.sum()), median_ratio_minus1=float(np.median(ratio[idx])),
                                          total_ratio_minus1=float(A_[idx].sum() / B_[idx].sum() - 1)))
        tray_rows.extend(tm)
        for r, a, b in pr:
            per_plant.append(dict(pair=pair, photo=photo, min_piece=mn, cut=cut, scale=sc, name=r["name"], tray=r["tray"], A=a, B=b, ratio_minus1=a / b - 1))
        return row
    tray_rows = []
    combos = []
    for pair, photos in (("R-I", (headline_photo, beside_photo)), ("R-H", ("1000", "1115")), ("H-I", (None,))):
        for photo in photos:
            for mn in (("4.0", "0.5") if pair != "H-I" else ("4.0",)):
                for cut in ("cell", "sq"):
                    for sc in ("own", "tag") + (("ip",) if (pair == "R-I" and photo == "0935" and cut == "sq") else ()):
                        combos.append((pair, photo, mn, cut, sc))
    res = {}
    for c in combos:
        res[c] = run(*c, label="headline" if (c[2] == "4.0" and c[0] != "H-I" and c[1] in (headline_photo, "1000")) or c[0] == "H-I" else "beside")
    w = csv.DictWriter(open(f"{OUT}/stats.csv", "w", newline=""), list(stats_rows[0])); w.writeheader(); w.writerows(stats_rows)
    w = csv.DictWriter(open(f"{OUT}/tray_medians.csv", "w", newline=""), list(tray_rows[0])); w.writeheader(); w.writerows(tray_rows)
    w = csv.DictWriter(open(f"{OUT}/per_plant.csv", "w", newline=""), list(per_plant[0])); w.writeheader(); w.writerows(per_plant)
    # smallest-piece rule D4
    d4 = []
    for pair, photo in (("R-I", headline_photo), ("R-H", "1000")):
        a, b = res[(pair, photo, "4.0", "cell", "own")], res[(pair, photo, "0.5", "cell", "own")]
        d4.append((pair, photo, a["median"], b["median"], abs(a["median"] - b["median"])))
    # three-way
    labels = []
    for rphoto in (headline_photo, "1000"):
        for r in prim:
            v = {"R": getv(r, "R", "sq", "own", rphoto, "4.0"), "H": getv(r, "H", "sq", "own"), "I": getv(r, "I", "sq", "own")}
            if any(not (x == x) or x <= 0 for x in v.values()): labels.append(dict(rig_photo=rphoto, name=r["name"], label="zero_in_a_system", odd="", size=""));  continue
            med = float(np.median(list(v.values()))); gm = float(np.exp(np.mean(np.log(list(v.values())))))
            if gm < 10: labels.append(dict(rig_photo=rphoto, name=r["name"], label="tiny", odd="", size=gm)); continue
            b = band(gm)
            exceed = {p: abs(v[p[0]] / v[p[2]] - 1) > thr(p, b, rphoto) for p in ("R-I", "R-H", "H-I")}
            n_ex = sum(exceed.values())
            odd = ""
            if n_ex == 0: lab = "all agree"
            elif n_ex == 3: lab = "all differ"
            elif n_ex == 2:
                lab = "one differs"; odd = ({"R-I", "R-H"} == {p for p, e in exceed.items() if e} and "R") or ({"R-I", "H-I"} == {p for p, e in exceed.items() if e} and "I") or "H"
            else: lab = "one pair differs"; odd = ""
            labels.append(dict(rig_photo=rphoto, name=r["name"], label=lab, odd=odd, size=gm, R_over_med=v["R"] / med, H_over_med=v["H"] / med, I_over_med=v["I"] / med,
                               R=v["R"], H=v["H"], I=v["I"], band=b))
    keys = []
    for r in labels:
        for k in r:
            if k not in keys: keys.append(k)
    w = csv.DictWriter(open(f"{OUT}/three_way_labels.csv", "w", newline=""), keys); w.writeheader(); w.writerows(labels)
    # categories
    cats = [("C1 leaves into neighbouring cells", "C1"), ("C3 rig image centre (< 1500 px)", "C3_rig_centre"), ("C3 Helios, far quarter from picture centre", "C3_helios_far"),
            ("C3 iPhonotype, far quarter from still centre", "C3_iph_far"), ("C4 iPhonotype leaf colour, top quarter", "C4_iph"), ("C4 Helios share near cutoff, top quarter", "C4_helios"),
            ("C5 soil share, top quarter", "C5"), ("C7 flagged at 09:35:50", "C7_flag0935")] + [(f"C2 size {b} mm2", f"band:{b}") for b in BANDS]
    shares = []
    for pair, photo, cap in (("R-I", headline_photo, "5741"), ("R-I", "0935", "5741"), ("R-H", "1000", "5745"), ("H-I", None, "5745")):
        pop = prim if pair != "R-H" else plants
        pp = []
        for r in pop:
            a = getv(r, pair[0], "cell", "own", photo); b = getv(r, pair[2], "cell", "own", photo)
            if not (a == a and b == b) or a <= 0 or b <= 0 or (a * b) ** .5 < 10: continue
            bd = band(float(C[r["name"]]["size_mm2"])) if C[r["name"]]["size_mm2"] not in ("", "nan") else None
            if bd is None: continue
            pp.append((r, abs(a / b - 1) > thr(pair, bd), a / b - 1, bd))
        for lab, key in cats:
            ins = []
            for r, bey, rt, bd in pp:
                c = C[r["name"]]
                if key.startswith("band:"): flag = bd == key[5:]
                elif key == "C5": flag = c[f"C5_{cap}"] == "1"
                else: flag = c[key] == "1"
                ins.append(flag)
            ins = np.array(ins); bey = np.array([x[1] for x in pp]); rt = np.array([x[2] for x in pp]); tr = np.array([int(x[0]["tray"]) for x in pp])
            if ins.sum() == 0 or (~ins).sum() == 0: shares.append(dict(pair=pair, photo=photo, category=lab, n_in=int(ins.sum()), n_out=int((~ins).sum()))); continue
            if ins.sum() < 5 or (~ins).sum() < 5: shares.append(dict(pair=pair, photo=photo, category=lab, n_in=int(ins.sum()), n_out=int((~ins).sum()), share_beyond_in=float(bey[ins].mean()), share_beyond_out=float(bey[~ins].mean()), median_ratio_in=float(np.median(rt[ins])), in_lo=float("nan"), in_hi=float("nan"), median_ratio_out=float(np.median(rt[~ins])), out_lo=float("nan"), out_hi=float("nan"), intervals_apart=0)); continue
            ci_in = boot_median({t: rt[(tr == t) & ins] for t in TRAYS}); ci_out = boot_median({t: rt[(tr == t) & ~ins] for t in TRAYS})
            shares.append(dict(pair=pair, photo=photo, category=lab, n_in=int(ins.sum()), n_out=int((~ins).sum()), share_beyond_in=float(bey[ins].mean()), share_beyond_out=float(bey[~ins].mean()),
                               median_ratio_in=float(np.median(rt[ins])), in_lo=ci_in[0], in_hi=ci_in[1], median_ratio_out=float(np.median(rt[~ins])), out_lo=ci_out[0], out_hi=ci_out[1],
                               intervals_apart=int(ci_in[1] < ci_out[0] or ci_out[1] < ci_in[0])))
    keys = []
    for r in shares:
        for k in r:
            if k not in keys: keys.append(k)
    w = csv.DictWriter(open(f"{OUT}/category_shares.csv", "w", newline=""), keys); w.writeheader(); w.writerows(shares)
    # empty openings floor
    emp = [r for r in L if r["group"] in ("empty_opening", "plant_no_clear_leaf")]
    ef = [dict(name=r["name"], group=r["group"], rig_cell_4mm2=fl(r, f"rig_{headline_photo}_4.0_cell_own"), rig_cell_0p5=fl(r, f"rig_{headline_photo}_0.5_cell_own"), rig1000_cell_4mm2=fl(r, "rig_1000_4.0_cell_own"),
               rig1000_sq_px_0p5=fl(r, "rig_1000_0.5_sq_px"), helios_sq_px=fl(r, "helios_sq_px"), helios_cell_own=fl(r, "helios_cell_own"), iph_reference=fl(r, "iph_ref_own")) for r in emp]
    w = csv.DictWriter(open(f"{OUT}/empty_floor.csv", "w", newline=""), list(ef[0])); w.writeheader(); w.writerows(ef)
    # scorecard
    lab = [x for x in labels if x["rig_photo"] == headline_photo and "R" in x]
    cnt = collections.Counter(x["label"] for x in lab); odd = collections.Counter(x["odd"] for x in lab if x["label"] == "one differs")
    sc_rows = []
    for s, nm in (("R", "Pixel forest (rig)"), ("H", "Helios"), ("I", "iPhonotype")):
        med = float(np.median([x[f"{s}_over_med"] for x in lab])); q1, q3 = np.percentile([x[f"{s}_over_med"] for x in lab], [25, 75])
        others = [o for o in "RHI" if o != s]
        rhos = [float(spearmanr([x[s] for x in lab], [x[o] for x in lab]).correlation) for o in others]
        sc_rows.append(dict(system=nm, median_over_median_of_three=med, q1=q1, q3=q3, rank_agreement_others=";".join(f"{o}:{r:.3f}" for o, r in zip(others, rhos)),
                            share_one_differs=odd[s] / len(lab), n_one_differs=odd[s], n_labelled=len(lab)))
    w = csv.DictWriter(open(f"{OUT}/scorecard.csv", "w", newline=""), list(sc_rows[0])); w.writeheader(); w.writerows(sc_rows)
    # ---- markdown
    out = ["# Three-way comparison, 16 Dec 2026: pixel forest (rig), Helios, iPhonotype (issue #668, log 66.9)", "",
           "Label: reference comparison. Values as computed; none of the three systems is truth. Own scale is the headline, tray-tag scale beside it. Interpretation is only in the last section.", "",
           f"Rig photo against iPhonotype: {headline_photo[:2]}:{headline_photo[2:]}:50 (headline set by the 09:35:50 check, see below); the other beside it. Rig photo against Helios: 10:00:50 (headline), 11:15:50 beside. Smallest rig piece 4 mm2 headline, 0.5 mm2 beside.", ""]
    out += ["## Matching", open(f"{OUT}/match_checks.md").read().split("\n")[1], "",
            "Note: the minimum of 10 positions was the script's, not the method's; it failed on tray 27 (8 pots), and was set to 5 after that failure was seen (2026-12-19). The choice of orientation is unchanged on every tray. The first run is kept as match_checks_first_run.md.", "",
            "Helios rule check (helios_rule_check.md): " + " ".join(open(f"{OUT}/s1/helios_rule_check.md").read().split("\n")[2:8]), ""]
    out += ["## Noise, change over time, check on 09:35:50", open(f"{OUT}/noise_growth.md").read().split("\n", 2)[2], ""]
    sh = [r for r in R(f"{OUT}/tray_shift.csv")]
    for cap in ("5741", "5745", "5760"):
        v = [float(r["shift_mm"]) for r in sh if r["capture"] == cap]
        out.append(f"Tray shift 09:35:50 to capture {cap}: median {np.median(v):.2f} mm, range {min(v):.2f} to {max(v):.2f} mm over {len(v)} trays.")
    out += ["", "## Statistics per pair (ratio - 1 = first system / second - 1; analysed plants only: both values > 0, geometric mean >= 10 mm2)", "",
            "| pair | rig photo | piece mm2 | cut | scale | n (tiny/zero out) | median | middle half | 5th to 95th | 95% interval of median (11 trays) | log-ratio bias, 2.5 to 97.5 limits | Spearman (per tray min to max) | same size quarter |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    only4 = all(dd < noise["10-50"][0] for *_, dd in d4)
    out.insert(len(out) - 3, f"Decision D4: the 4 mm2 and 0.5 mm2 medians differ by less than the rig's 5-minute noise ({'yes' if only4 else 'no'}), so {'only 4 mm2 is shown here; 0.5 mm2 rows are in stats.csv' if only4 else 'both are shown'}.")
    for r in stats_rows:
        if only4 and r["min_piece"] == "0.5": continue
        out.append(f"| {r['pair']} | {r['photo'] or ''} | {r['min_piece'] if r['pair']!='H-I' else ''} | {r['cut']} | {r['scale']} | {r['n']} ({r['n_excluded_tiny_or_zero']}) | {pct(r['median'])} | {pct(r['q1'])} to {pct(r['q3'])} | {pct(r['p5'])} to {pct(r['p95'])} | {pct(r['ci_lo'])} to {pct(r['ci_hi'])} | {pct(r['ba_bias'])}, {pct(r['ba_lo'])} to {pct(r['ba_hi'])} | {r['spearman']:.3f} ({r['spearman_per_tray_min']:.3f} to {r['spearman_per_tray_max']:.3f}) | {100*r['same_quarter']:.0f}% |")
    out += ["", "Log ratio per size band (median bias, own cell, headline photos, 4 mm2): "]
    for pair, photo in (("R-I", headline_photo), ("R-H", "1000"), ("H-I", None)):
        r = res[(pair, photo, "4.0", "cell", "own")]
        out.append(f"- {pair}: " + "; ".join(f"{b} {pct(r['ba_median_'+b])} (n {r['n_'+b]})" for b in BANDS))
    out += ["", "Smallest-piece rule (decision D4): median ratio - 1, own cell: " + "; ".join(f"{p} {ph}: 4 mm2 {pct(a)}, 0.5 mm2 {pct(b)}, difference {abs(a-b)*100:.2f} points vs rig 5-minute noise in the 10-50 mm2 band {noise['10-50'][0]*100:.1f}% (the lowest-noise bands are smaller still)" for p, ph, a, b, _ in d4), ""]
    out += ["### Per tray medians (ratio - 1), headline pairs, own cell, own scale; ratio of tray totals in brackets", "", "| tray | R-I | R-H | H-I |", "|---|---|---|---|"]
    tm = {(r["pair"], r["tray"]): r for r in tray_rows if r["cut"] == "cell" and r["scale"] == "own" and r["min_piece"] == "4.0" and (r["photo"] in (headline_photo, "1000", None))}
    for t in TRAYS:
        out.append(f"| {t} | " + " | ".join((f"{pct(tm[(p, t)]['median_ratio_minus1'])} ({pct(tm[(p, t)]['total_ratio_minus1'])})" if (p, t) in tm else "") for p in ("R-I", "R-H", "H-I")) + " |")
    out += ["", f"## Three-way labels (inside the square, own scale, rig photo {headline_photo}; thresholds per size band)", ""]
    for rphoto in (headline_photo, "1000"):
        lb = [x for x in labels if x["rig_photo"] == rphoto]
        c2 = collections.Counter(x["label"] for x in lb); od = collections.Counter(x["odd"] for x in lb if x["label"] == "one differs")
        out.append(f"- rig photo {rphoto}: " + ", ".join(f"{k} {v}" for k, v in sorted(c2.items())) + f"; the one that differs: " + ", ".join(f"{k} {v}" for k, v in sorted(od.items())))
    out += ["", "Pair thresholds (fraction) per size band: " + "; ".join(f"{b}: R-I {thr('R-I', b):.3f}, R-H {thr('R-H', b):.3f}, H-I {thr('H-I', b):.3f}" for b in BANDS[1:]), ""]
    out += ["## Disagreement categories (own cell, own scale; share of plants beyond the pair threshold inside and outside the category)", "",
            "| pair (rig photo) | category | n in / out | share beyond, in | share beyond, out | median ratio in (95% interval) | median ratio out (95% interval) | intervals apart |", "|---|---|---|---|---|---|---|---|"]
    for s in shares:
        if "share_beyond_in" not in s: out.append(f"| {s['pair']} ({s['photo'] or ''}) | {s['category']} | {s['n_in']} / {s['n_out']} | n/a | n/a | | | |"); continue
        out.append(f"| {s['pair']} ({s['photo'] or ''}) | {s['category']} | {s['n_in']} / {s['n_out']} | {100*s['share_beyond_in']:.0f}% | {100*s['share_beyond_out']:.0f}% | {pct(s['median_ratio_in'])} ({pct(s['in_lo'])} to {pct(s['in_hi'])}) | {pct(s['median_ratio_out'])} ({pct(s['out_lo'])} to {pct(s['out_hi'])}) | {'yes' if s['intervals_apart'] else 'no'} |")
    out += ["", "## False-area floor: the 11 empty openings (tray 27) and 19-D5 (planted, no clear leaf)", "", "| position | rig cell 4 mm2 (mm2) | rig cell 0.5 mm2 | rig 10:00:50 cell 4 mm2 | Helios mask px in square | Helios cell | iPhonotype reference |", "|---|---|---|---|---|---|---|"]
    for e in ef: out.append(f"| {e['name']} | {e['rig_cell_4mm2']:.2f} | {e['rig_cell_0p5']:.2f} | {e['rig1000_cell_4mm2']:.2f} | {e['helios_sq_px']:.0f} | {e['helios_cell_own']:.2f} | {e['iph_reference']:.2f} |")
    # scorecard
    out += ["", "## Scorecard (inside the square, own scale, three-way set, rig photo " + headline_photo + ")", "", "| system | median / median of three (middle half) | rank agreement with the other two | plants where it is the one that differs | tag reading against 39.95 mm (tray-tag scale / own scale - 1, cell values) |", "|---|---|---|---|---|"]
    tg = {}
    for s in sc_rows: pass
    rigtag = float(np.median([fl(r, f"rig_{headline_photo}_4.0_cell_tag") / fl(r, f"rig_{headline_photo}_4.0_cell_own") - 1 for r in prim if fl(r, f"rig_{headline_photo}_4.0_cell_own") > 0]))
    helt = float(np.median([fl(r, "helios_cell_tag") / fl(r, "helios_cell_own") - 1 for r in prim if fl(r, "helios_cell_own") > 0]))
    ipt = (39.95 / 40.3) ** 2 - 1
    for s, tgv in zip(sc_rows, (rigtag, helt, ipt)):
        out.append(f"| {s['system']} | {s['median_over_median_of_three']:.3f} ({s['q1']:.3f} to {s['q3']:.3f}) | {s['rank_agreement_others']} | {s['n_one_differs']} of {s['n_labelled']} | {pct(tgv)} |")
    smallest = {s: min([getv(r, s, "sq", "own", headline_photo) for r in prim if getv(r, s, "sq", "own", headline_photo) > 0]) for s in "RHI"}
    tiny_set = [r for r in prim if float(np.median([getv(r, s, "sq", "own", headline_photo) for s in "RHI"])) < 10]
    out += ["", f"Smallest nonzero plant inside the square: rig {smallest['R']:.2f} mm2, Helios {smallest['H']:.2f} mm2, iPhonotype {smallest['I']:.2f} mm2. Tiny plants (median of the three under 10 mm2): {len(tiny_set)}; with a nonzero value: " + ", ".join(f"{nm} {sum(getv(r, s, 'sq', 'own', headline_photo) > 0 for r in tiny_set)}" for s, nm in (("R", "rig"), ("H", "Helios"), ("I", "iPhonotype"))) + ".",
            "Noise: rig 5-minute change per band (table above); iPhonotype view to view, not a repeat (table above); Helios not measured. Height sensitivity: rig 0.145% per mm (about 2.2% at 15 mm), iPhonotype up to about 9% (its own planes at +10 and +20 mm), Helios unknown. The plants are at most 15 mm tall (grower's estimate); height is not a category and not corrected.", ""]
    out += ["## Reading (pending review)", "", "Not written: the interpretation waits for review. Numbers above are as computed."]
    os.makedirs(f"{H}/three-way/results", exist_ok=True)
    open(f"{H}/three-way/results/three_way.md", "w").write("\n".join(out) + "\n")
    print("\n".join(out[:70]))


if __name__ == "__main__":
    main()
