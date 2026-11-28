#!/usr/bin/env bash
# Live host data for the simulator.  Usage: sysinfo.sh summary | procs [N]
set -eu
mode="${1:-summary}"
case "$mode" in
  summary)
    echo "cpus=$(nproc 2>/dev/null || echo 1)"
    awk '/^MemTotal/{printf "mem_total_mb=%d\n",$2/1024} /^MemAvailable/{printf "mem_free_mb=%d\n",$2/1024}' /proc/meminfo
    echo "disk_used_pct=$(df -P / | awk 'NR==2{gsub("%","",$5);print $5}')"
    echo "load_avg=$(cut -d' ' -f1 /proc/loadavg)"
    ;;
  procs)
    n="${2:-8}"
    case "$n" in (*[!0-9]*|'') echo "N must be a positive integer" >&2; exit 2;; esac
    echo "pid,nice,rss_kb"
    ps -eo pid=,ni=,rss= --sort=-rss | awk -v n="$n" 'NR<=n{print $1","$2","$3}'
    ;;
  *) echo "usage: $0 summary | procs [N]" >&2; exit 2 ;;
esac
