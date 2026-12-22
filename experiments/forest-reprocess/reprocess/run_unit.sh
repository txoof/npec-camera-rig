#!/bin/bash
# usage: run_unit.sh PHOTO_ID     env: RESULTS_DIR (relative; default results/exp18)
# Runs one photo through unit.py with this host's settings. On media-server (local job, files are in place) the
# paths are absolute; on a Pi the parallel workdir holds in/<id>.jpg and in/<id>.json, and results/ is returned.
id=$1
RESULTS_DIR=${RESULTS_DIR:-results/exp18}
IN_DIR=${IN_DIR:-in}
if [ "$(hostname)" = "media-server" ]; then
  ROOT=${FOREST_ROOT:-/home/txoof/temp.nobackup/forest-reprocess}
  cd "$ROOT" || exit 1
  # the copy in the results folder is the one that counts: skip when it exists
  [ -e "$RESULTS_DIR/$id.csv" ] && { echo "$id: exists, skipped"; exit 0; }
  export FOREST_JOBS=14
  exec taskset -c 0-6,8-14 nice -n 10 "$ROOT/venv/bin/python" -W ignore -B "$ROOT/code/unit.py" "$IN_DIR/$id.jpg" "$IN_DIR/$id.json" "$RESULTS_DIR"
else
  FR=$HOME/forest-reprocess
  ulimit -v 3145728          # 3 GiB of address space
  export FOREST_JOBS=4
  exec nice -n 10 "$FR/venv/bin/python" -W ignore -B "$FR/code/unit.py" "$IN_DIR/$id.jpg" "$IN_DIR/$id.json" "$RESULTS_DIR"
fi
