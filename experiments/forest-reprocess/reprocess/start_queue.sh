#!/bin/bash
# Starts the queue detached (exp 18, then D6 when prod/D6_READY exists). Safe to repeat after stop.sh: finished jobs are skipped.
cd "${FOREST_ROOT:-/home/txoof/temp.nobackup/forest-reprocess}" || exit 1
pgrep -f '^/bin/bash ./queue.sh' >/dev/null && { echo "already running"; exit 1; }
echo "queue started $(date -u +%FT%TZ)" >> logs/queue.log
setsid nohup ./queue.sh >> logs/queue.out 2>&1 < /dev/null &
