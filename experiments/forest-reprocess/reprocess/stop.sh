#!/bin/bash
# Clean stop: the queue first (so no next driver starts), then the driver, whose trap stops GNU parallel, waits for
# it and removes any photos left in the Pis' transfer folders. Finished CSVs are kept; start again with ./start_queue.sh.
cd "${FOREST_ROOT:-/home/txoof/temp.nobackup/forest-reprocess}" || exit 1
pkill -TERM -f '^/bin/bash ./queue.sh' ; sleep 1
pkill -TERM -f '^/bin/bash ./run_slice.sh'
for i in $(seq 1 60); do pgrep -f '^perl .*tools/parallel' >/dev/null || break; sleep 1; done
pgrep -af 'tools/parallel|run_slice|queue.sh' || echo "stopped"
echo "stopped by hand $(date -u +%FT%TZ)" >> logs/queue.log
