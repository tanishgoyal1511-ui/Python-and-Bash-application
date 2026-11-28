"""Python <-> Bash integration: run helper scripts safely and parse their output."""
import os
import subprocess

from .logger import ROOT, get_logger
from .scheduler import Process
from .validation import InputError, to_int

log = get_logger("bashbridge")
SCRIPTS = os.path.join(ROOT, "scripts")


class BridgeError(RuntimeError):
    pass


def run_script(name, *args, timeout=10):
    path = os.path.join(SCRIPTS, name)
    if not os.path.isfile(path):
        raise BridgeError(f"Script not found: {name}")
    try:
        proc = subprocess.run(["bash", name, *map(str, args)], capture_output=True,
                              text=True, timeout=timeout, cwd=SCRIPTS)
    except FileNotFoundError:
        raise BridgeError("bash is not available on this system") from None
    except subprocess.TimeoutExpired:
        log.error("script %s timed out", name)
        raise BridgeError(f"Script {name} timed out after {timeout}s") from None
    if proc.returncode != 0:
        log.error("script %s failed rc=%s: %s", name, proc.returncode, proc.stderr.strip())
        raise BridgeError(f"Script {name} failed: {proc.stderr.strip() or proc.returncode}")
    log.info("script %s %s ok", name, " ".join(map(str, args)))
    return proc.stdout


def system_summary():
    info = {}
    for line in run_script("sysinfo.sh", "summary").splitlines():
        key, _, val = line.partition("=")
        info[key] = val
    return info


def live_processes(limit=8):
    """Turn the host's largest processes into a scheduling workload.
    arrival = rank (staggered), burst = RSS scaled to 1..20, priority = nice + 20."""
    limit = to_int(limit, "process count", 1, 50)
    lines = run_script("sysinfo.sh", "procs", limit + 1).strip().splitlines()[1:]
    procs = []
    for idx, line in enumerate(lines[:limit]):
        pid, nice, rss = (line.split(",") + ["0", "0", "0"])[:3]
        try:
            nice_v, rss_v = int(nice), int(rss)
        except ValueError:
            nice_v, rss_v = 0, 0
        procs.append(Process.create(f"PID{pid}", idx, max(1, min(20, rss_v // 20000 + 1)),
                                    max(0, nice_v + 20)))
    if not procs:
        raise InputError("No live processes could be read")
    return procs


def log_summary():
    return run_script("log_summary.sh")
