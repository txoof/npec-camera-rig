#!/bin/bash
# Read only. usage: ./status.sh
cd "${FOREST_ROOT:-/home/txoof/temp.nobackup/forest-reprocess}" || exit 1
now=$(date +%s)
echo "== $(date -u +%FT%TZ)  queue: $(pgrep -f 'forest-reprocess/queue.sh|^/bin/bash ./queue.sh' >/dev/null && echo running || echo 'not running')  driver: $(pgrep -f '^perl .*tools/parallel' >/dev/null && echo running || echo 'not running')"
tail -3 logs/queue.log 2>/dev/null | sed 's/^/   log: /'
rep() {  # NAME IDS RESULTS
  local name=$1 ids=$2 res=$3 total done
  [ -f "$ids" ] || { echo "-- $name: not ready (no $ids)"; return; }
  total=$(wc -l < "$ids"); done=$(while read -r i; do [ -e "$res/$i.csv" ] && echo 1; done < "$ids" | wc -l)
  echo "-- $name: done $done / $total, to do $((total-done))"
  local jl=logs/$name.joblog
  [ -f "$jl" ] || { echo "   (no joblog yet)"; return; }
  awk -F'\t' 'NR>1{h[$2]++; if($7!=0||$8!=0)f++} END{for(k in h)printf "   host %-18s jobs logged %d\n", (k==":"?"media-server":k), h[k]; printf "   failed jobs in joblog: %d\n", f+0}' "$jl"
  # rate over the last 30 min of joblog start times (all hosts together)
  awk -F'\t' -v now="$now" -v rest=$((total-done)) 'NR>1{ if(min==""||$3<min)min=$3; if($3>now-1800){c++; if(w==""||$3<w)w=$3} }
    END{ if(c>5){ span=now-w; if(span<60)span=60; r=c/span*3600; printf "   rate %.0f photos/h (last %.0f min), ETA %.1f h\n", r, span/60, rest/r } }' "$jl"
}
rep exp18 manifest/exp18_rest_ids.txt results/exp18
echo "   (exp18: +100 earlier slice in results/exp18, 2006 lit photos in all)"
rep d6 manifest/d6_ids.txt results/d6
[ -e prod/D6_READY ] || echo "   d6 photos: copy not finished ($(du -sh prod/photos 2>/dev/null | cut -f1) so far)"
for h in testpi-02 ac-testing; do
  echo "-- $h strays: $(ssh -o BatchMode=yes -o ConnectTimeout=8 pi@$h 'ls ~/.parallel/tmp/media-server-*/in 2>/dev/null | wc -l; echo " files in transfer folders (in flight: at most 2 per host while running)"' 2>&1 | tr -d '\n')"
done
