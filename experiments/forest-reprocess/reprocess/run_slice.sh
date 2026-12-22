#!/bin/bash
# usage: run_slice.sh IDS.txt NAME RESULTS_DIR IN_DIR
# One id per line; IN_DIR holds <id>.jpg and <id>.json. Hosts: media-server (1 slot, 14 threads, taskset/nice),
# testpi-02 and ac-testing (1 slot each, 4 threads, nice, ulimit -v 3 GiB; see code/run_unit.sh). Re-running with the
# same arguments resumes: finished jobs are skipped through the joblog (--resume-failed) and the worker skips a photo
# whose CSV exists in the results folder on media-server. Photos are copied to a Pi, the CSV comes back, both are
# deleted on the Pi. Cleanup step: on exit (also on SIGTERM/SIGINT) and before starting, transfer folders this
# driver family left on the Pis (~/.parallel/tmp/media-server-*) are removed. One driver at a time.
cd "${FOREST_ROOT:-/home/txoof/temp.nobackup/forest-reprocess}" || exit 1
ids=$1; name=$2; export RESULTS_DIR=${3:-results/exp18}; export IN_DIR=${4:-in}
export PARALLEL_HOME=$PWD/tools/parhome
mkdir -p "$RESULTS_DIR" logs
clean() { for h in testpi-02 ac-testing; do ssh -o BatchMode=yes -o ConnectTimeout=10 pi@$h 'rm -rf ~/.parallel/tmp/media-server-*' 2>/dev/null; done; }
clean
tools/parallel --will-cite -S 1/:,1/pi@testpi-02,1/pi@ac-testing --jobs 1 \
  --joblog logs/$name.joblog --resume-failed --retries 3 --results logs/$name.results \
  --workdir ... --env RESULTS_DIR --env IN_DIR \
  --transferfile "$IN_DIR/{}.jpg" --transferfile "$IN_DIR/{}.json" --return '{= $_="$ENV{RESULTS_DIR}/$_.csv" =}' --cleanup \
  "bash -c 'FR=\$HOME/forest-reprocess; [ -d \"\$FR/code\" ] || FR=\${FOREST_ROOT:-/home/txoof/temp.nobackup/forest-reprocess}; exec bash \$FR/code/run_unit.sh {}'" \
  :::: "$ids" &
pp=$!
trap 'kill -TERM $pp 2>/dev/null' TERM INT
wait $pp; rc=$?
wait $pp 2>/dev/null
clean
exit $rc
