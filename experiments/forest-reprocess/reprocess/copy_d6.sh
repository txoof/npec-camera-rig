#!/bin/bash
# Copies the lit, not excluded D6 photos (with tray readings) from production, read only: the remote side is
# `sudo -n nice -n 19 ionice -c3 rsync` as sender and `sha256sum`; nothing is written on d6-daylight.
# Then verifies sha256 against the source, fills the manifest's sha256 and size columns, builds the bundles in
# in_d6/ and touches prod/D6_READY. Run from media-server only.
set -e
export FOREST_ROOT="${FOREST_ROOT:-/home/txoof/temp.nobackup/forest-reprocess}"; cd "$FOREST_ROOT" || exit 1
free_gb=$(df --output=avail -BG /home | tail -1 | tr -dc 0-9)
[ "$free_gb" -gt 80 ] || { echo "only $free_gb GB free: stop"; exit 1; }
mkdir -p prod/photos
date -u +%FT%TZ > prod/copy_start.txt
rsync -t --files-from=prod/d6_files.txt --bwlimit=20000 --partial-dir=.rsync-partial \
  --rsync-path="sudo -n nice -n 19 ionice -c3 rsync" pi@d6-daylight:/var/lib/npec-rig/ prod/photos/
date -u +%FT%TZ > prod/copy_end.txt
echo "copied: $(du -sh prod/photos | cut -f1), $(wc -l < prod/d6_files.txt) files"
# remote sha256 of the same files (sender side, low priority), local sha256 of the copies
ssh pi@d6-daylight "cd /var/lib/npec-rig && sudo -n nice -n 19 ionice -c3 xargs -d '\n' sha256sum" < prod/d6_files.txt > prod/remote_sha256.txt
( cd prod/photos && xargs -d '\n' sha256sum < ../d6_files.txt ) > prod/local_sha256.txt
cmp prod/remote_sha256.txt prod/local_sha256.txt || { echo "sha256 MISMATCH between production and the copies: stop" >&2; exit 1; }
echo "sha256 of all copies match the source"
venv/bin/python -I - <<'P'
import csv, os
R = os.environ.get("FOREST_ROOT", "/home/txoof/temp.nobackup/forest-reprocess") + "/"
sha = {l.split("  ", 1)[1].strip(): l.split("  ", 1)[0] for l in open(R + "prod/local_sha256.txt")}
rows = list(csv.DictReader(open(R + "manifest/d6_15min.csv"))); fields = list(rows[0])
base = R + "prod/photos/"
for r in rows:
    k = r["path"][len(base):]
    if k in sha:
        r["file_sha256"] = sha[k]; r["file_bytes"] = os.path.getsize(r["path"])
with open(R + "manifest/d6_15min.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fields); w.writeheader(); w.writerows(rows)
P
venv/bin/python -I code/build_bundles.py manifest/d6_ids.txt d6 | tail -1
touch prod/D6_READY; date -u +%FT%TZ > prod/ready_at.txt
