"""Text presentation of each module's results (shared by menu, demo and analysis)."""
from . import deadlock as D
from . import memory as M
from . import scheduler as S
from . import storage as T
from .report import table


def scheduling_view(procs, quantum=2, gantt=True):
    results = S.compare_all(procs, quantum)
    out = [table(["PID", "Arrival", "Burst", "Priority"],
                 [[p.pid, p.arrival, p.burst, p.priority] for p in procs], "Input workload")]
    rows = [[r.algorithm, r.avg("waiting"), r.avg("turnaround"), r.avg("response"),
             r.cpu_utilization, r.throughput, r.context_switches] for r in results]
    out.append(table(["Algorithm", "Avg WT", "Avg TAT", "Avg RT", "CPU %", "Thrpt/unit", "Ctx sw"],
                     rows, f"Scheduling comparison (RR quantum = {quantum})"))
    if gantt:
        out += [f"{r.algorithm}\n{S.gantt_text(r)}" for r in results]
    return "\n\n".join(out)


def page_view(refs, frames, steps=False):
    results = M.compare_page_algorithms(refs, frames)
    out = [table(["Algorithm", "Frames", "Faults", "Hits", "Fault rate"],
                 [[r.algorithm, r.frames, r.faults, r.hits, f"{r.fault_rate:.1%}"] for r in results],
                 f"Page replacement on {len(refs)} references")]
    if steps:
        for r in results:
            rows = [[i + 1, pg, " ".join("-" if f is None else str(f) for f in fr),
                     "FAULT" if flt else "hit", "" if v is None else v]
                    for i, (pg, fr, flt, v) in enumerate(r.steps)]
            out.append(table(["Step", "Page", "Frames", "Result", "Evicted"], rows, f"{r.algorithm} trace"))
    return "\n\n".join(out)


def fit_view(partitions, requests):
    results = M.compare_fits(partitions, requests)
    names = [n for n, _ in requests]
    rows = []
    for r in results:
        place = ", ".join(f"{n}->{'none' if r.assignment[n] is None else 'part' + str(r.assignment[n])}"
                          for n in names)
        rows.append([r.strategy, place, r.internal_frag, r.external_frag, r.utilization,
                     ",".join(r.unallocated) or "-"])
    return table(["Strategy", "Placement", "Int.frag", "Ext.frag", "Util %", "Unallocated"], rows,
                 f"Partitions: {partitions}")


def banker_view(bank):
    need = bank.need
    rows = [[bank.names[i], bank.allocation[i], bank.maximum[i], need[i]] for i in range(bank.n)]
    out = [table(["Process", "Allocation", "Max", "Need"], rows, f"Available = {bank.available}")]
    safe, seq, steps = bank.safety()
    out.append(table(["Run", "Work before", "Work after"], [[a, b, c] for a, b, c in steps],
                     "Safety algorithm steps"))
    out.append(f"System is {'SAFE' if safe else 'UNSAFE'}" + (f": {' -> '.join(seq)}" if safe else ""))
    return "\n\n".join(out)


def detection_view(available, allocation, request, names=None):
    dead = D.detect_deadlock(available, allocation, request, names)
    cyc = D.find_cycle(D.wait_for_graph(allocation, request, names))
    lines = [f"Deadlocked processes: {', '.join(dead) if dead else 'none'}"]
    if cyc:
        lines.append("Wait-for cycle (indicative only, multi-instance resources): " + " -> ".join(cyc))
    return "\n".join(lines)


def disk_view(reqs, head, size, direction="up"):
    results = T.compare_disk(reqs, head, size, direction)
    rows = [[r.algorithm, r.total_movement, r.avg_seek, " ".join(map(str, r.path))] for r in results]
    return table(["Algorithm", "Total movement", "Avg seek", "Service path"], rows,
                 f"Head={head}, cylinders=0..{size - 1}, direction={direction}")
