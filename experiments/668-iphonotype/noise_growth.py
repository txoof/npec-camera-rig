"""#668 three-way step 6: noise, change over clock time, and the check on the 09:35:50 photo (plan sections 2 and 5, log 66.9).
Rig noise: per size band, the 95th percentile of |a/b - 1| between consecutive photos 5 minutes apart on the same plants (cell value, own scale, smallest piece 4 mm2),
pooled over 16 Dec 09:40:50 to 10:00:50 (5741 to 5745) and 15 and 17 Dec 09:35:50 to 10:55:50; photos excluded in rig.db are skipped.
iPhonotype 'view to view, not a repeat': overview minus close green area (repeats.csv, matched, primary close, complete overview), median offset removed per band, per band 95th percentile.
Helios: not measured. Change over a gap (growth is not corrected): per band, median, middle half and 95th percentile of |change| of the same plants on 15 and 17 Dec:
 'iph_to_helios' = 09:35:50 -> the photo nearest each tray's Helios clock time; 'rig10_to_helios' = 10:00:50 -> that photo; 'rig09_to_rig10' = 09:35:50 -> 10:00:50 (also on 16 Dec).
Check on 09:35:50: a plant outside the range of its values at 09:40:50..10:00:50 by more than the band's 5-minute noise is flagged.
Writes noise.csv, growth.csv, flag0935.csv, noise_growth.md in three-way/."""
import csv, datetime as dt, os, sqlite3, collections
import numpy as np
H = os.path.expanduser("~/temp.nobackup/npec-668-data"); OUT = f"{H}/three-way"
EDGES = [10, 50, 100, 200, 500]; BANDS = ["<10", "10-50", "50-100", "100-200", "200-500", ">500"]
band = lambda v: BANDS[int(np.searchsorted(EDGES, v, side="right"))]
R = lambda p: list(csv.DictReader(open(p)))


def main():
    con = sqlite3.connect(f"file:{H}/prod/rig.db?mode=ro", uri=True)
    excl = {r[0] for r in con.execute("select capture_id from exclusion where name is not null")}
    L = R(f"{OUT}/three_long.csv")
    keep = {(int(r["tray"]), r["cell"]) for r in L if r["group"] in ("plant", "partial", "plant_no_clear_leaf")}
    val = collections.defaultdict(dict)    # capture -> {(tray, cell): own value}
    when = {}
    for r in csv.DictReader(open(f"{OUT}/rig_areas.csv")):
        if r["min_piece_mm2"] == "4.0" and r["scale_source"] == "own" and (int(r["tray_tag"]), r["cell"]) in keep:
            val[int(r["capture"])][(int(r["tray_tag"]), r["cell"])] = float(r["area_mm2"]); when[int(r["capture"])] = dt.datetime.fromisoformat(r["taken_at"])
    day = lambda c: when[c].date().isoformat()
    caps = sorted(c for c in val if c not in excl)
    # 5-minute pairs
    pairs = []
    for a, b in zip(caps, caps[1:]):
        gap = (when[b] - when[a]).total_seconds()
        if abs(gap - 300) <= 15 and day(a) == day(b) and day(a) in ("2026-12-15", "2026-12-16", "2026-12-17"):
            if day(a) == "2026-12-16" and not (5741 <= a and b <= 5745): continue
            pairs.append((a, b))
    ch = collections.defaultdict(list); n_tiny = 0
    for a, b in pairs:
        for k in val[a]:
            x, y = val[a][k], val.get(b, {}).get(k)
            if y is None or x <= 0 or y <= 0: continue
            g = (x * y) ** .5
            ch[band(g)].append(abs(y / x - 1))
    noise = {bd: (float(np.percentile(ch[bd], 95)) if ch[bd] else float("nan"), len(ch[bd])) for bd in BANDS}
    # iPhonotype view to view
    rp = [r for r in R(f"{H}/iphonotype-site/Overheads/repeats.csv") if r["matched"] == "True" and r["primary_close"] == "True" and r["overview_aperture"] == "complete"]
    rel = [(float(r["close_green_mm2"]), float(r["overview_green_mm2"]) / float(r["close_green_mm2"]) - 1) for r in rp if float(r["close_green_mm2"]) > 0]
    off = float(np.median([x[1] for x in rel]))                   # pooled, for the text only
    byb = collections.defaultdict(list)
    for c, x in rel: byb[band(c)].append(x)
    offb = {bd: float(np.median(v)) for bd, v in byb.items()}      # the overview's loss depends on size: offset removed per size band (review fix, 2026-12-19)
    ib = collections.defaultdict(list)
    for c, x in rel: ib[band(c)].append(abs(x - offb[band(c)]))
    inoise = {bd: (float(np.percentile(ib[bd], 95)) if ib[bd] else float("nan"), len(ib[bd])) for bd in BANDS}
    w = csv.writer(open(f"{OUT}/noise.csv", "w", newline="")); w.writerow(["band_mm2", "rig_5min_p95", "rig_n", "iphonotype_view_to_view_p95", "iphonotype_n", "helios"])
    for bd in BANDS: w.writerow([bd, f"{noise[bd][0]:.4f}", noise[bd][1], f"{inoise[bd][0]:.4f}", inoise[bd][1], "not measured"])
    # change over gaps
    hel_clock = {}
    for r in R(f"{OUT}/s1/helios_areas.csv"):
        if r["scale_source"] == "own": hel_clock[int(r["tray_tag"])] = dt.datetime.fromisoformat(r["view_time_utc"][:19])
    gr = {"iph_to_helios": collections.defaultdict(list), "rig10_to_helios": collections.defaultdict(list), "rig09_to_rig10": collections.defaultdict(list)}
    bydt = {}
    for c in caps: bydt[when[c].replace(tzinfo=None)] = c
    for d in ("2026-12-15", "2026-12-16", "2026-12-17"):
        t09, t10 = dt.datetime.fromisoformat(d + "T09:35:50"), dt.datetime.fromisoformat(d + "T10:00:50")
        c09, c10 = next((c for t, c in bydt.items() if abs((t - t09).total_seconds()) < 5), None), next((c for t, c in bydt.items() if abs((t - t10).total_seconds()) < 5), None)
        if c09 is None or c10 is None: continue
        for k in val[c09]:
            x, y = val[c09][k], val[c10].get(k)
            if y and x > 0 and y > 0: gr["rig09_to_rig10"][band((x * y) ** .5)].append(y / x - 1)
        if d == "2026-12-16": continue
        for tray, th in hel_clock.items():
            tt = dt.datetime.fromisoformat(d + "T" + th.strftime("%H:%M:%S"))
            cn = min((c for t, c in bydt.items() if t.date().isoformat() == d), key=lambda c: abs((when[c].replace(tzinfo=None) - tt).total_seconds()))
            for k in val[c09]:
                if k[0] != tray: continue
                for nm, base in (("iph_to_helios", c09), ("rig10_to_helios", c10)):
                    x, y = val[base][k], val.get(cn, {}).get(k)
                    if y and x > 0 and y > 0: gr[nm][band((x * y) ** .5)].append(y / x - 1)
    w = csv.writer(open(f"{OUT}/growth.csv", "w", newline="")); w.writerow(["gap", "band_mm2", "n", "median", "q1", "q3", "abs_p95"])
    growth = {}
    for nm, dd in gr.items():
        for bd in BANDS:
            v = np.array(dd.get(bd, []))
            if len(v): q1, m, q3 = np.percentile(v, [25, 50, 75]); a95 = float(np.percentile(np.abs(v), 95))
            else: q1 = m = q3 = a95 = float("nan")
            growth[(nm, bd)] = a95; w.writerow([nm, bd, len(v), f"{m:+.4f}", f"{q1:+.4f}", f"{q3:+.4f}", f"{a95:.4f}"])
    # 09:35:50 check
    prim = [r for r in L if r["iph_primary"] == "1"]
    out, nflag, nelig, ntiny = [], 0, 0, 0
    for r in prim:
        k = (int(r["tray"]), r["cell"])
        v09 = val[5740][k]; others = [val[c][k] for c in (5741, 5742, 5743, 5744, 5745)]
        g = (v09 * np.mean(others)) ** .5 if v09 > 0 and min(others) > 0 else 0
        if g < 10 or min(others) <= 0 or v09 <= 0: ntiny += 1; out.append(dict(name=r["name"], v0935=v09, lo=min(others), hi=max(others), flag="tiny_or_zero")); continue
        nelig += 1; n = noise[band(g)][0]
        fl = v09 < min(others) * (1 - n) or v09 > max(others) * (1 + n)
        nflag += int(fl); out.append(dict(name=r["name"], v0935=v09, lo=min(others), hi=max(others), noise=n, flag=int(fl)))
    keys = []
    for o in out:
        for k in o:
            if k not in keys: keys.append(k)
    w = csv.DictWriter(open(f"{OUT}/flag0935.csv", "w", newline=""), keys); w.writeheader(); w.writerows(out)
    headline = "09:40:50" if nflag > nelig / 20 else "09:35:50"
    md = ["# Noise, change over time, and the 09:35:50 check", "",
          f"Rig 5-minute pairs: {len(pairs)} photo pairs (16 Dec 09:40:50 to 10:00:50 and 15 and 17 Dec); excluded captures skipped.", "",
          "| size band, mm2 | rig 5-min change, 95th pct | n | iPhonotype view to view (offset removed per band), 95th pct | n | Helios |", "|---|---|---|---|---|---|"]
    md += [f"| {bd} | {noise[bd][0]*100:.1f}% | {noise[bd][1]} | {inoise[bd][0]*100:.1f}% | {inoise[bd][1]} | not measured |" for bd in BANDS]
    md += ["", f"iPhonotype overview minus close: pooled median {off*100:+.1f}% (n {len(rel)}); median offset removed per size band: " + ", ".join(f"{bd} {offb[bd]*100:+.0f}%" for bd in BANDS if bd in offb) + ". The number bounds the lower-resolution overview, not the close still. View to view within one session, not a repeat session.", "",
           "Change of the same rig plants over the clock gaps (signed median, middle half; |change| 95th percentile), 15 and 17 Dec for the Helios gaps, 15, 16 and 17 Dec for rig 09:35:50 to 10:00:50:", "",
           "| gap | band | n | median | middle half | abs 95th pct |", "|---|---|---|---|---|---|"]
    for row in R(f"{OUT}/growth.csv"):
        md.append(f"| {row['gap']} | {row['band_mm2']} | {row['n']} | {float(row['median'])*100:+.1f}% | {float(row['q1'])*100:+.1f}% to {float(row['q3'])*100:+.1f}% | {float(row['abs_p95'])*100:.1f}% |")
    md += ["", f"Check on 09:35:50 (rig capture 5740): plants analysed {nelig} (tiny, under 10 mm2 or zero in any photo: {ntiny}); flagged {nflag} = {100*nflag/nelig:.1f}% of analysed ({100*nflag/len(prim):.1f}% of all {len(prim)}). More than 1 in 20 flagged: {'yes' if nflag > nelig/20 else 'no'}. Headline photo against iPhonotype: {headline}."]
    open(f"{OUT}/noise_growth.md", "w").write("\n".join(md) + "\n"); print("\n".join(md))


if __name__ == "__main__":
    main()
