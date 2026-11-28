"""CPU scheduling: FCFS, SJF, SRTF, Priority (NP / preemptive), Round Robin.

All algorithms return a ScheduleResult so they can be compared uniformly.
Time is simulated in integer units; the CPU starts at t=0.
"""
from collections import deque
from dataclasses import dataclass, field

from .logger import get_logger
from .validation import InputError, to_int

log = get_logger("scheduler")
MAX_PROCESSES = 500
MAX_BURST = 10_000


@dataclass(frozen=True)
class Process:
    pid: str
    arrival: int
    burst: int
    priority: int = 0  # lower number = higher priority

    @staticmethod
    def create(pid, arrival, burst, priority=0):
        pid = str(pid).strip()
        if not pid:
            raise InputError("PID must not be empty")
        return Process(
            pid,
            to_int(arrival, f"{pid} arrival", 0, 1_000_000),
            to_int(burst, f"{pid} burst", 1, MAX_BURST),
            to_int(priority, f"{pid} priority", 0, 1000),
        )


def check_processes(procs):
    if not procs:
        raise InputError("At least one process is required")
    if len(procs) > MAX_PROCESSES:
        raise InputError(f"At most {MAX_PROCESSES} processes are supported")
    seen = set()
    for p in procs:
        if p.pid in seen:
            raise InputError(f"Duplicate PID {p.pid!r}")
        seen.add(p.pid)


@dataclass
class ScheduleResult:
    algorithm: str
    timeline: list                      # [(pid | 'IDLE', start, end)]
    stats: dict                         # pid -> completion/turnaround/waiting/response
    total_time: int
    busy_time: int
    context_switches: int
    extra: dict = field(default_factory=dict)

    def avg(self, key):
        return sum(s[key] for s in self.stats.values()) / len(self.stats)

    @property
    def cpu_utilization(self):
        return 100.0 * self.busy_time / self.total_time if self.total_time else 0.0

    @property
    def throughput(self):
        return len(self.stats) / self.total_time if self.total_time else 0.0


def _append(timeline, pid, start, end):
    """Add a segment, merging it with the previous one if contiguous and same pid."""
    if timeline and timeline[-1][0] == pid and timeline[-1][2] == start:
        timeline[-1] = (pid, timeline[-1][1], end)
    else:
        timeline.append((pid, start, end))


def _finish(name, procs, timeline, first_run, completion):
    stats = {}
    for p in procs:
        tat = completion[p.pid] - p.arrival
        stats[p.pid] = {
            "completion": completion[p.pid],
            "turnaround": tat,
            "waiting": tat - p.burst,
            "response": first_run[p.pid] - p.arrival,
        }
    busy = sum(e - s for pid, s, e in timeline if pid != "IDLE")
    runs = [seg[0] for seg in timeline if seg[0] != "IDLE"]
    switches = sum(1 for a, b in zip(runs, runs[1:]) if a != b)
    total = max(completion.values())
    return ScheduleResult(name, timeline, stats, total, busy, switches)


def _simulate(name, procs, key, preemptive):
    """Unit-time simulation; `key(process, remaining)` picks the next process."""
    check_processes(procs)
    rem = {p.pid: p.burst for p in procs}
    order = {p.pid: i for i, p in enumerate(procs)}
    t, done, cur = 0, 0, None
    timeline, first_run, completion = [], {}, {}
    while done < len(procs):
        ready = [p for p in procs if p.arrival <= t and rem[p.pid] > 0]
        if not ready:
            _append(timeline, "IDLE", t, t + 1)
            t += 1
            continue
        if preemptive or cur is None:
            cur = min(ready, key=lambda p: (key(p, rem), p.arrival, order[p.pid]))
        first_run.setdefault(cur.pid, t)
        _append(timeline, cur.pid, t, t + 1)
        rem[cur.pid] -= 1
        t += 1
        if rem[cur.pid] == 0:
            completion[cur.pid] = t
            done += 1
            cur = None
    return _finish(name, procs, timeline, first_run, completion)


def fcfs(procs):
    return _simulate("FCFS", procs, lambda p, r: p.arrival, False)


def sjf(procs):
    return _simulate("SJF (non-preemptive)", procs, lambda p, r: p.burst, False)


def srtf(procs):
    return _simulate("SRTF (preemptive SJF)", procs, lambda p, r: r[p.pid], True)


def priority_np(procs):
    return _simulate("Priority (non-preemptive)", procs, lambda p, r: p.priority, False)


def priority_p(procs):
    return _simulate("Priority (preemptive)", procs, lambda p, r: p.priority, True)


def round_robin(procs, quantum=2):
    check_processes(procs)
    quantum = to_int(quantum, "time quantum", 1, 10_000)
    arrivals = sorted(procs, key=lambda p: p.arrival)
    rem = {p.pid: p.burst for p in procs}
    queue, i, t, done = deque(), 0, 0, 0
    timeline, first_run, completion = [], {}, {}
    n = len(procs)

    def admit(now):
        nonlocal i
        while i < n and arrivals[i].arrival <= now:
            queue.append(arrivals[i])
            i += 1

    while done < n:
        admit(t)
        if not queue:                       # CPU idle until next arrival
            nxt = arrivals[i].arrival
            _append(timeline, "IDLE", t, nxt)
            t = nxt
            continue
        p = queue.popleft()
        run = min(quantum, rem[p.pid])
        first_run.setdefault(p.pid, t)
        _append(timeline, p.pid, t, t + run)
        t += run
        rem[p.pid] -= run
        admit(t)                            # arrivals during the slice go first
        if rem[p.pid] > 0:
            queue.append(p)
        else:
            completion[p.pid] = t
            done += 1
    return _finish(f"Round Robin (q={quantum})", procs, timeline, first_run, completion)


def compare_all(procs, quantum=2):
    """Run every algorithm on the same workload."""
    log.info("compare_all: %d processes, quantum=%s", len(procs), quantum)
    return [fcfs(procs), sjf(procs), srtf(procs), priority_np(procs),
            priority_p(procs), round_robin(procs, quantum)]


def gantt_text(result):
    """ASCII Gantt chart with a time axis."""
    segs = result.timeline
    widths = [max(len(pid) + 2, len(str(e)) + 1) for pid, _, e in segs]
    bar = "|" + "|".join(pid.center(w) for (pid, _, _), w in zip(segs, widths)) + "|"
    axis, pos = str(segs[0][1]), 0
    for (_, _, e), w in zip(segs, widths):
        pos += w + 1
        axis = axis.ljust(pos) + str(e)
    return bar + "\n" + axis
