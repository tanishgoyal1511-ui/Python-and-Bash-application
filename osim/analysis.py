"""Phase-3 analysis: common datasets -> metric tables, CSV/JSON, charts, observations."""
import os
import random

from . import charts, dataio
from . import deadlock as D
from . import memory as M
from . import scheduler as S
from . import storage as T
from .logger import ROOT, get_logger
from .report import table, write_csv, write_json

log = get_logger("analysis")
METRICS = ["Avg WT", "Avg TAT", "Avg RT", "CPU %", "Thrpt/unit", "Ctx sw"]


def stress_workload(seed=42, n=20):
    rng = random.Random(seed)
    return [S.Process.create(f"P{i + 1}", rng.randint(0, 30), rng.randint(1, 15), rng.randint(0, 9))
            for i in range(n)]


def locality_refs(seed=7, length=200, pages=30):
    """Reference string with a drifting working set (more realistic than uniform random)."""
    rng, refs, base = random.Random(seed), [], 0
    for i in range(length):
        if i % 40 == 0:
            base = rng.randint(0, pages - 8)
        refs.append(base + rng.randint(0, 7) if rng.random() < 0.9 else rng.randint(0, pages - 1))
    return refs


def _scheduling(out, rows_csv, obs, outdir):
    sets = {"small (classic)": dataio.load_processes(dataio.sample("processes_small.json")),
            "mixed (with idle gap)": dataio.load_processes(dataio.sample("processes_mixed.json")),
            "stress (20 random)": stress_workload()}
    quantum = 3
    for label, procs in sets.items():
        res = S.compare_all(procs, quantum)
        rows = [[r.algorithm, r.avg("waiting"), r.avg("turnaround"), r.avg("response"),
                 r.cpu_utilization, r.throughput, r.context_switches] for r in res]
        out.append(table(["Algorithm"] + METRICS, rows, f"[CPU] Dataset: {label}  (RR q={quantum})"))
        for r in res:
            rows_csv.append([label, r.algorithm] + [round(v, 3) if isinstance(v, float) else v
                                                    for v in rows[res.index(r)][1:]])
        slug = label.split()[0]
        charts.bar_groups(f"{outdir}/charts/sched_{slug}_metrics.png", f"Scheduling metrics - {label}",
                          [r.algorithm for r in res],
                          {"Avg waiting": [r.avg("waiting") for r in res],
                           "Avg turnaround": [r.avg("turnaround") for r in res],
                           "Avg response": [r.avg("response") for r in res]}, "Time units")
        if slug != "stress":
            charts.gantt_chart(f"{outdir}/charts/sched_{slug}_gantt.png", f"Gantt charts - {label}", res)
        best_wt = min(res, key=lambda r: r.avg("waiting"))
        best_rt = min(res, key=lambda r: r.avg("response"))
        worst_wt = max(res, key=lambda r: r.avg("waiting"))
        obs.append(f"CPU/{label}: lowest avg waiting = {best_wt.algorithm} ({best_wt.avg('waiting'):.2f}); "
                   f"highest = {worst_wt.algorithm} ({worst_wt.avg('waiting'):.2f}); "
                   f"best response = {best_rt.algorithm} ({best_rt.avg('response'):.2f}).")
        if label.startswith("mixed"):
            obs.append(f"CPU/{label}: utilisation is {res[0].cpu_utilization:.1f}% for every algorithm because "
                       "the CPU idles during the arrival gap; utilisation depends on the workload, not the policy.")
    # quantum sweep
    work, qs = sets["stress (20 random)"], list(range(1, 11))
    sweep = [S.round_robin(work, q) for q in qs]
    out.append(table(["Quantum", "Avg WT", "Avg RT", "Ctx sw"],
                     [[q, r.avg("waiting"), r.avg("response"), r.context_switches] for q, r in zip(qs, sweep)],
                     "[CPU] Round Robin quantum sweep on the stress workload"))
    charts.line_chart(f"{outdir}/charts/rr_quantum_sweep.png", "Round Robin: quantum vs averages",
                      qs, {"Avg waiting": [r.avg("waiting") for r in sweep],
                           "Avg response": [r.avg("response") for r in sweep],
                           "Context switches": [r.context_switches for r in sweep]},
                      "Time quantum", "Time units / switches")
    obs.append(f"CPU/RR sweep: q=1 gives {sweep[0].context_switches} context switches and avg response "
               f"{sweep[0].avg('response'):.2f}; q=10 gives {sweep[-1].context_switches} switches and avg response "
               f"{sweep[-1].avg('response'):.2f} - small quanta favour response time but cost overhead.")


def _memory(out, rows_csv, obs, outdir):
    mem = dataio.load_json(dataio.sample("memory.json"))
    refs, belady = mem["reference_string"], mem["belady_string"]
    loc = locality_refs()
    out.append(table(["Algorithm", "Frames", "Faults", "Fault rate"],
                     [[r.algorithm, r.frames, r.faults, f"{r.fault_rate:.1%}"]
                      for r in M.compare_page_algorithms(refs, mem["frames"])],
                     "[MEM] Classic 20-reference string, 3 frames"))
    maxf = 8
    curve = M.fault_curve(loc, maxf)
    out.append(table(["Frames"] + list(curve), [[k + 1] + [curve[a][k] for a in curve] for k in range(maxf)],
                     "[MEM] Page faults vs frames (200-reference locality string)"))
    for a, ys in curve.items():
        for k, v in enumerate(ys):
            rows_csv.append(["page-faults(locality)", a, k + 1, v])
    charts.line_chart(f"{outdir}/charts/page_faults_vs_frames.png", "Page faults vs number of frames",
                      list(range(1, maxf + 1)), curve, "Frames", "Page faults")
    bc = M.fault_curve(belady, 7)
    charts.line_chart(f"{outdir}/charts/belady_anomaly.png", "Belady's anomaly on 1,2,3,4,1,2,5,1,2,3,4,5",
                      list(range(1, 8)), {"FIFO": bc["FIFO"], "LRU": bc["LRU"]}, "Frames", "Page faults")
    anomalies = M.detect_belady(belady, 7)
    out.append(table(["Frames"] + ["FIFO", "LRU"], [[k + 1, bc["FIFO"][k], bc["LRU"][k]] for k in range(7)],
                     "[MEM] Belady string: faults vs frames"))
    k3 = 3
    obs.append(f"MEM/locality: with {k3} frames faults are FIFO={curve['FIFO'][k3 - 1]}, LRU={curve['LRU'][k3 - 1]}, "
               f"Clock={curve['Clock'][k3 - 1]}, Optimal={curve['Optimal'][k3 - 1]}; Optimal is the lower bound.")
    if anomalies:
        a = anomalies[0]
        obs.append(f"MEM/Belady: FIFO faults rise from {a[2]} ({a[0]} frames) to {a[3]} ({a[1]} frames) - "
                   "Belady's anomaly; LRU (a stack algorithm) never shows it.")
    fits = M.compare_fits(mem["partitions"], [tuple(r) for r in mem["requests"]])
    out.append(table(["Strategy", "Int.frag", "Ext.frag", "Util %", "Unallocated"],
                     [[f.strategy, f.internal_frag, f.external_frag, f.utilization, ",".join(f.unallocated) or "-"]
                      for f in fits], "[MEM] Contiguous allocation (partitions 100,500,200,300,600)"))
    charts.bar_groups(f"{outdir}/charts/allocation_fits.png", "Allocation strategies: fragmentation",
                      [f.strategy for f in fits], {"Internal frag": [f.internal_frag for f in fits],
                                                   "External frag": [f.external_frag for f in fits]}, "Memory units")
    obs.append("MEM/fit: " + "; ".join(f"{f.strategy} places {len(f.assignment) - len(f.unallocated)}/"
                                        f"{len(f.assignment)} requests" for f in fits) +
               " - best fit succeeds where first/worst fit strand the largest request.")


def _deadlock(out, obs):
    d = dataio.load_json(dataio.sample("banker.json"))
    bank = D.Banker(d["available"], d["max"], d["allocation"], d["names"])
    safe, seq, _ = bank.safety()
    rows = [["initial state", "-", "SAFE" if safe else "UNSAFE", " -> ".join(seq)]]
    for pid, req in [("P1", [1, 0, 2]), ("P4", [3, 3, 0]), ("P0", [0, 2, 0]), ("P2", [6, 0, 0])]:
        ok, msg, s = bank.request(pid, req)
        rows.append([f"{pid} requests {req}", "GRANTED" if ok else "REFUSED", msg.split(":")[0], msg.split(": ", 1)[1]])
    out.append(table(["Scenario", "Decision", "Class", "Detail"], rows, "[DEADLOCK] Banker's algorithm scenarios"))
    drows = []
    for key in ("detection_ok", "detection_deadlock"):
        c = d[key]
        dead = D.detect_deadlock(c["available"], c["allocation"], c["request"], d["names"])
        cyc = D.find_cycle(D.wait_for_graph(c["allocation"], c["request"], d["names"]))
        drows.append([key, ",".join(dead) or "none", " -> ".join(cyc) if cyc else "none"])
    out.append(table(["Case", "Deadlocked (detection algo)", "Wait-for cycle (indicative)"], drows, "[DEADLOCK] Detection"))
    obs.append("DEADLOCK: Banker's algorithm grants safe requests and refuses requests that exceed max claims, "
               "exceed availability, or lead to unsafe states. The detection algorithm is authoritative; a wait-for cycle is "
               "only indicative when resources have several instances (detection_ok shows a cycle but no deadlock).")


def _disk(out, rows_csv, obs, outdir):
    d = dataio.load_json(dataio.sample("disk.json"))
    rng = random.Random(11)
    sets = {"classic (8 req)": (d["requests"], d["head"], d["disk_size"]),
            "random (60 req)": ([rng.randint(0, 199) for _ in range(60)], 100, 200)}
    names, series = None, {}
    for label, (reqs, head, size) in sets.items():
        res = T.compare_disk(reqs, head, size, "up")
        names = [r.algorithm for r in res]
        series[label] = [r.total_movement for r in res]
        out.append(table(["Algorithm", "Total movement", "Avg seek"],
                         [[r.algorithm, r.total_movement, r.avg_seek] for r in res],
                         f"[DISK] {label}, head={head}, direction=up"))
        for r in res:
            rows_csv.append([f"disk:{label}", r.algorithm, r.total_movement, round(r.avg_seek, 3)])
        lo = min(r.total_movement for r in res)
        bests = " = ".join(r.algorithm for r in res if r.total_movement == lo)
        worst = max(res, key=lambda r: r.total_movement)
        obs.append(f"DISK/{label}: best = {bests} ({lo} cyl), worst = {worst.algorithm} "
                   f"({worst.total_movement} cyl).")
    charts.bar_groups(f"{outdir}/charts/disk_head_movement.png", "Total head movement by algorithm",
                      names, series, "Cylinders moved")


def run_analysis(outdir=None):
    outdir = outdir or os.path.join(ROOT, "outputs")
    os.makedirs(outdir, exist_ok=True)
    out, obs, sched_rows, mem_rows, disk_rows = [], [], [], [], []
    log.info("analysis started -> %s", outdir)
    _scheduling(out, sched_rows, obs, outdir)
    _memory(out, mem_rows, obs, outdir)
    _deadlock(out, obs)
    _disk(out, disk_rows, obs, outdir)
    write_csv(f"{outdir}/scheduling_metrics.csv", ["dataset", "algorithm"] + METRICS, sched_rows)
    write_csv(f"{outdir}/memory_metrics.csv", ["experiment", "algorithm", "frames", "faults"], mem_rows)
    write_csv(f"{outdir}/disk_metrics.csv", ["dataset", "algorithm", "total_movement", "avg_seek"], disk_rows)
    write_json(f"{outdir}/results.json", {"observations": obs})
    text = "\n\n".join(out) + "\n\nTECHNICAL OBSERVATIONS\n" + "\n".join(f"{i + 1}. {o}" for i, o in enumerate(obs))
    with open(f"{outdir}/analysis_report.txt", "w") as fh:
        fh.write(text + "\n")
    log.info("analysis finished: %d observations", len(obs))
    return text
