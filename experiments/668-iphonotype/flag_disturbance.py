"""#668 stage plants: disturbance flags (log 66.7). Writes plants/flags_disturbance.csv.
Noise per plant: its rig area (pixel forest, own scale, cell rule) in the lit, non-excluded photos of the 30 minutes before
its before-photo (plants/rig_areas_noise.csv), taken in time order. Ratio r_i = area(i+1) / area(i) for consecutive photos, both areas
>= 1 mm2. Noise band = 95th percentile (numpy linear) of |r_i - 1| over the plant's own ratios; needs >= 10 ratios, else 'no_noise'.
Disturbed: |after / before - 1| > band (rig own scale, mm2).
Helios out of range (raw): Helios < min(before, after) * (1 - band) or > max(before, after) * (1 + band).
Helios out of range (adjusted): the same after dividing Helios by k, the median of Helios / mean(before, after) over that tray and date's
plants with both >= 20 mm2 and not disturbed (k removes the standing offset between the two instruments; it is the tray-date median gap).
Also recorded, not used for the flag: range of the plant's area over the 30 min, (max - min) / mean."""
import csv, os
from collections import defaultdict
import numpy as np
HOME = os.path.expanduser("~"); D = f"{HOME}/temp.nobackup/npec-668-data/plants"
MIN_MM2, MIN_RATIOS, PCT = 1.0, 10, 95


def main():
    pa = list(csv.DictReader(open(f"{D}/plant_areas.csv")))
    series = defaultdict(list)       # (date, tray, cell) -> [(time, area)]
    for r in csv.DictReader(open(f"{D}/rig_areas_noise.csv")):
        if r["scale_source"] != "own": continue
        series[(r["date"], r["tray_tag"], r["cell"])].append((r["view_time_utc"], float(r["area_mm2"]), r["view_id"]))
    import json
    br = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "round3-helios", "bracket.json")))
    btime = {(b["date"], str(b["tray_tag"])): b["before_at"] for b in br}
    from datetime import datetime, timedelta
    out = []
    for r in pa:
        key = (r["date"], r["tray_tag"], r["cell"])
        t0 = datetime.fromisoformat(btime[(r["date"], r["tray_tag"])])
        s = sorted(x for x in series[key] if t0 - timedelta(minutes=30) <= datetime.fromisoformat(x[0]) < t0)
        a = [x[1] for x in s]
        ratios = [a[i + 1] / a[i] for i in range(len(a) - 1) if a[i] >= MIN_MM2 and a[i + 1] >= MIN_MM2]
        band = float(np.percentile(np.abs(np.array(ratios) - 1), PCT)) if len(ratios) >= MIN_RATIOS else None
        b, af, h = float(r["rig_before_mm2_own"]), float(r["rig_after_mm2_own"]), float(r["helios_mm2_own"])
        ok = b >= MIN_MM2 and af >= MIN_MM2
        ratio = af / b if b > 0 else None
        mean = np.mean(a) if a else 0
        out.append(dict(date=r["date"], tray_tag=r["tray_tag"], cell=r["cell"], n_noise_photos=len(a), n_ratios=len(ratios),
                        noise_band=band, noise_range=(max(a) - min(a)) / mean if len(a) > 1 and mean > 0 else None,
                        before_mm2=b, after_mm2=af, helios_mm2=h, after_over_before=ratio,
                        disturbed=(int(abs(ratio - 1) > band) if band is not None and ok else ("" if band is None or not ok else 0)),
                        status="ok" if band is not None and ok else ("no_noise" if band is None else "too_small_for_ratio")))
    # Helios against [before, after]
    g = defaultdict(list)
    for o in out:
        if o["before_mm2"] >= 20 and o["helios_mm2"] >= 20 and o["after_mm2"] >= 20 and o["disturbed"] != 1:
            g[(o["date"], o["tray_tag"])].append(o["helios_mm2"] / ((o["before_mm2"] + o["after_mm2"]) / 2))
    for o in out:
        k = float(np.median(g[(o["date"], o["tray_tag"])])) if g[(o["date"], o["tray_tag"])] else None
        o["helios_offset_k"] = k
        bd = o["noise_band"]
        if bd is None or o["status"] != "ok":
            o["helios_out_raw"] = o["helios_out_adj"] = ""; continue
        lo, hi = min(o["before_mm2"], o["after_mm2"]), max(o["before_mm2"], o["after_mm2"])
        h = o["helios_mm2"]
        o["helios_out_raw"] = int(h < lo * (1 - bd) or h > hi * (1 + bd))
        ha = h / k if k else h
        o["helios_out_adj"] = int(ha < lo * (1 - bd) or ha > hi * (1 + bd)) if k else ""
    w = csv.DictWriter(open(f"{D}/flags_disturbance.csv", "w", newline=""), list(out[0])); w.writeheader(); w.writerows(out)
    n = len(out); ok = [o for o in out if o["status"] == "ok"]
    print("plants", n, "ok", len(ok), "disturbed", sum(o["disturbed"] == 1 for o in ok), "helios raw out", sum(o["helios_out_raw"] == 1 for o in ok),
          "adj out", sum(o["helios_out_adj"] == 1 for o in ok), "no_noise", sum(o["status"] == "no_noise" for o in out))


if __name__ == "__main__":
    main()
