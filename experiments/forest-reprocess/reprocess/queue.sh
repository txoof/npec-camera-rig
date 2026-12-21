#!/bin/bash
# Runs exp 18 (the lit, not excluded photos not yet done), then D6 as soon as prod/D6_READY exists. Detached by start_queue.sh.
cd "${FOREST_ROOT:-/home/txoof/temp.nobackup/forest-reprocess}" || exit 1
for i in 1 2 3; do   # a driver that ends with failures is run again; resume skips the finished jobs
  ./run_slice.sh manifest/exp18_rest_ids.txt exp18 results/exp18 in && break
done
echo "exp18 driver finished $(date -u +%FT%TZ)" >> logs/queue.log
while [ ! -e prod/D6_READY ]; do sleep 30; done
for i in 1 2 3; do
  ./run_slice.sh manifest/d6_ids.txt d6 results/d6 in_d6 && break
done
echo "d6 driver finished $(date -u +%FT%TZ)" >> logs/queue.log
