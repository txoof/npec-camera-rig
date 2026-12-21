"""usage: make_d6_lists.py MANIFEST.csv OUT_DIR   (FOREST_ROOT as for the other scripts)
Writes OUT_DIR/d6_ids.txt (photo ids) and OUT_DIR/d6_files.txt (photo paths relative to production's /var/lib/npec-rig/, the list
copy_d6.sh gives rsync) for the D6 photos that are lit, not excluded and have tray geometry (the manifest's excluded_or_dark = 0
and has_tray_readings = 1). Experiment 18's manifest/exp18_rest_ids.txt is the lit, not excluded ids of its manifest minus the 100 ids
of the test slice (manifest/slice100_ids.txt)."""
import csv, os, sys
FR = os.environ.get("FOREST_ROOT", "/home/txoof/temp.nobackup/forest-reprocess")
base = FR + "/prod/photos/"
rows = [r for r in csv.DictReader(open(sys.argv[1])) if r["excluded_or_dark"] == "0" and r["has_tray_readings"] == "1"]
open(f"{sys.argv[2]}/d6_ids.txt", "w").write("".join(r["photo_id"] + "\n" for r in rows))
open(f"{sys.argv[2]}/d6_files.txt", "w").write("".join(r["path"][len(base):] + "\n" for r in rows))
print(len(rows), "photos")
