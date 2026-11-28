#!/usr/bin/env bash
# Summarise the simulator activity log (levels + latest warnings/errors).
set -eu
LOG="${OSIM_LOG_DIR:-$(dirname "$0")/../logs}/osim.log"
[ -f "$LOG" ] || { echo "No log file yet ($LOG)"; exit 0; }
echo "Log file : $LOG"
echo "Entries  : $(wc -l < "$LOG")"
awk -F' \\| ' '{gsub(/ /,"",$2); c[$2]++} END{for(k in c) printf "  %-8s %d\n",k,c[k]}' "$LOG" | sort
echo "Per module:"
awk -F' \\| ' '{gsub(/ /,"",$3); m[$3]++} END{for(k in m) printf "  %-10s %d\n",k,m[k]}' "$LOG" | sort
echo "Latest warnings/errors:"
grep -E '\| (WARNING|ERROR)' "$LOG" | tail -n 5 || echo "  (none)"
