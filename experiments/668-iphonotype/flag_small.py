"""#668 stage plants: small-plant flags (log 66.7). Writes plants/flags_small.csv (per plant) and plants/small_bins.csv.
Per plant and per rig photo (before, after) against Helios (own scale, mm2): found = area >= 1 mm2.
class: both | rig_only | helios_only | neither. Bins (mm2) by the area of the tool that finds the plant:
  share Helios finds, among plants the rig finds in the bin; share the rig finds, among plants Helios finds in the bin.
Helios MinSize is 2000 px (about 21 mm2): its delivered setting."""
import csv, os
HOME = os.path.expanduser("~"); D = f"{HOME}/temp.nobackup/npec-668-data/plants"
FOUND = 1.0
BINS = [(1, 5), (5, 10), (10, 21), (21, 50), (50, 100), (100, 200), (200, 1e9)]


def cls(r, h):
    return "both" if r >= FOUND and h >= FOUND else "rig_only" if r >= FOUND else "helios_only" if h >= FOUND else "neither"


def main():
    pa = list(csv.DictReader(open(f"{D}/plant_areas.csv")))
    out = []
    for r in pa:
        h = float(r["helios_mm2_own"]); o = dict(date=r["date"], tray_tag=r["tray_tag"], cell=r["cell"], helios_mm2=h)
        for role in ("before", "after"):
            a = float(r[f"rig_{role}_mm2_own"]); o[f"rig_{role}_mm2"] = a; o[f"class_{role}"] = cls(a, h)
        out.append(o)
    w = csv.DictWriter(open(f"{D}/flags_small.csv", "w", newline=""), list(out[0])); w.writeheader(); w.writerows(out)
    rows = []
    for role in ("before", "after"):
        for lo, hi in BINS:
            for who in ("rig", "helios"):
                sel = [o for o in out if lo <= o[f"{who}_mm2" if who == "helios" else f"rig_{role}_mm2"] < hi]
                other = "helios" if who == "rig" else "rig"
                n = len(sel)
                found = sum((o["helios_mm2"] if other == "helios" else o[f"rig_{role}_mm2"]) >= FOUND for o in sel)
                rows.append(dict(rig_photo=role, size_by=who, bin_lo=lo, bin_hi=hi if hi < 1e8 else "", n_plants=n, other_tool_finds=found,
                                 share=found / n if n else ""))
    w = csv.DictWriter(open(f"{D}/small_bins.csv", "w", newline=""), list(rows[0])); w.writeheader(); w.writerows(rows)
    for role in ("before", "after"):
        c = {k: sum(o[f"class_{role}"] == k for o in out) for k in ("both", "rig_only", "helios_only", "neither")}
        print(role, c)


if __name__ == "__main__":
    main()
