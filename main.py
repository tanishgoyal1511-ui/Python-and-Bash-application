#!/usr/bin/env python3
"""OS Resource-Management Simulator - entry point (menu, --demo, --analyze)."""
import argparse
import sys

from osim import __version__, bashbridge, dataio, views
from osim import deadlock as D
from osim import scheduler as S
from osim.analysis import run_analysis
from osim.logger import get_logger
from osim.report import table
from osim.validation import InputError, parse_int_list, to_int

log = get_logger("main")


class Quit(Exception):
    pass


def ask(prompt, default=None):
    try:
        text = input(prompt).strip()
    except EOFError:
        raise Quit from None
    return text if text or default is None else default


def read_block(prompt):
    print(prompt + " (blank line to finish)")
    lines = []
    while True:
        line = ask("  > ")
        if not line:
            return lines
        lines.append(line)


# ---------------------------------------------------------------- input helpers
def choose_processes():
    print("\nWorkload source:\n 1) Sample small   2) Sample mixed   3) Load file (.json/.csv)\n"
          " 4) Enter manually   5) Live host processes (Bash)")
    c = ask("Choice [1]: ", "1")
    if c == "1":
        return dataio.load_processes(dataio.sample("processes_small.json"))
    if c == "2":
        return dataio.load_processes(dataio.sample("processes_mixed.json"))
    if c == "3":
        return dataio.load_processes(ask("Path: "))
    if c == "4":
        procs = []
        for line in read_block("Enter 'pid arrival burst [priority]' per line"):
            f = line.replace(",", " ").split()
            if len(f) not in (3, 4):
                raise InputError(f"Bad line {line!r}: expected 3 or 4 fields")
            procs.append(S.Process.create(*f))
        S.check_processes(procs)
        return procs
    if c == "5":
        return bashbridge.live_processes(ask("How many processes [6]: ", "6"))
    raise InputError(f"Unknown option {c!r}")


def menu_scheduling():
    procs = choose_processes()
    q = to_int(ask("RR time quantum [2]: ", "2"), "time quantum", 1, 10_000)
    gantt = ask("Show Gantt charts? (y/n) [y]: ", "y").lower().startswith("y")
    print("\n" + views.scheduling_view(procs, q, gantt))


def menu_memory():
    mem = dataio.load_json(dataio.sample("memory.json"))
    print("\n 1) Page replacement  2) Belady's anomaly demo  3) Contiguous allocation")
    c = ask("Choice [1]: ", "1")
    if c == "1":
        txt = ask("Reference string (space/comma separated, blank = sample): ")
        refs = parse_int_list(txt, "page number", 0, 1_000_000) if txt else mem["reference_string"]
        frames = to_int(ask("Frames [3]: ", "3"), "frame count", 1, 1000)
        steps = ask("Show step trace? (y/n) [n]: ", "n").lower().startswith("y")
        print("\n" + views.page_view(refs, frames, steps))
    elif c == "2":
        print("\nFIFO on 1,2,3,4,1,2,5,1,2,3,4,5")
        curve = __import__("osim.memory", fromlist=["x"]).fault_curve(mem["belady_string"], 6)
        print(table(["Frames", "FIFO", "LRU"], [[k + 1, curve["FIFO"][k], curve["LRU"][k]] for k in range(6)]))
        print("FIFO faults INCREASE when frames go from 3 to 4 (Belady's anomaly).")
    elif c == "3":
        txt = ask("Partition sizes (blank = sample): ")
        parts = parse_int_list(txt, "partition size", 1, 10**9) if txt else mem["partitions"]
        if txt:
            reqs = []
            for line in read_block("Enter 'name size' per line"):
                f = line.split()
                if len(f) != 2:
                    raise InputError(f"Bad line {line!r}: expected 'name size'")
                reqs.append((f[0], to_int(f[1], "request size", 1, 10**9)))
        else:
            reqs = [tuple(r) for r in mem["requests"]]
        print("\n" + views.fit_view(parts, reqs))
    else:
        raise InputError(f"Unknown option {c!r}")


def _bank_from(d):
    return D.Banker(d["available"], d["max"], d["allocation"], d.get("names"))


def menu_deadlock():
    d = dataio.load_json(ask("JSON file (blank = sample banker.json): ") or dataio.sample("banker.json"))
    print("\n 1) Safety check  2) Resource request  3) Deadlock detection")
    c = ask("Choice [1]: ", "1")
    if c == "1":
        print("\n" + views.banker_view(_bank_from(d)))
    elif c == "2":
        bank = _bank_from(d)
        pid = ask("Process name (e.g. P1): ")
        req = parse_int_list(ask("Request vector (e.g. 1 0 2): "), "request", 0, 10**6, 1, 20)
        ok, msg, _ = bank.request(pid, req)
        print("\n" + msg)
    elif c == "3":
        key = "detection_deadlock" if ask("Use deadlocked sample? (y/n) [y]: ", "y").lower().startswith("y") \
            else "detection_ok"
        case = d[key] if key in d else d
        print("\n" + views.detection_view(case["available"], case["allocation"], case["request"], d.get("names")))
    else:
        raise InputError(f"Unknown option {c!r}")


def menu_storage():
    d = dataio.load_json(dataio.sample("disk.json"))
    txt = ask("Cylinder requests (blank = sample): ")
    reqs = parse_int_list(txt, "cylinder request", 0, 10**6) if txt else d["requests"]
    size = to_int(ask(f"Disk size in cylinders [{d['disk_size']}]: ", str(d["disk_size"])), "disk size", 2, 10**6)
    head = to_int(ask(f"Head position [{d['head']}]: ", str(d["head"])), "head position", 0, size - 1)
    direction = ask("Initial direction up/down [up]: ", "up").lower()
    print("\n" + views.disk_view(reqs, head, size, direction))


def menu_live():
    info = bashbridge.system_summary()
    print("\n" + table(["Metric", "Value"], list(info.items()), "Host snapshot (via scripts/sysinfo.sh)"))


def menu_logs():
    print("\n" + bashbridge.log_summary())


def menu_analysis():
    print("\n" + run_analysis())
    print("\nCharts and CSV written to outputs/")


ACTIONS = {"1": ("Process scheduling", menu_scheduling), "2": ("Memory management", menu_memory),
           "3": ("Deadlock (Banker's / detection)", menu_deadlock), "4": ("Disk scheduling", menu_storage),
           "5": ("Run full analysis + charts", menu_analysis), "6": ("Host snapshot (Bash)", menu_live),
           "7": ("Activity log summary (Bash)", menu_logs)}


def menu():
    print(f"=== OS Resource-Management Simulator v{__version__} ===")
    try:
        while True:
            print("\n" + "\n".join(f"{k}) {v[0]}" for k, v in ACTIONS.items()) + "\n0) Exit")
            choice = ask("Select: ")
            if choice == "0":
                break
            if choice not in ACTIONS:
                print("Invalid choice - please enter a number from the menu.")
                log.warning("invalid menu choice %r", choice)
                continue
            log.info("menu -> %s", ACTIONS[choice][0])
            try:
                ACTIONS[choice][1]()
            except InputError as exc:
                print(f"Input error: {exc}")
                log.warning("input error in %s: %s", ACTIONS[choice][0], exc)
            except bashbridge.BridgeError as exc:
                print(f"Bash integration error: {exc}")
            except Quit:
                raise
            except Exception:  # noqa: BLE001 - keep the menu alive, record details
                log.exception("unexpected failure in %s", ACTIONS[choice][0])
                print("Unexpected error - details written to logs/osim.log")
    except (Quit, KeyboardInterrupt):
        print()
    print("Goodbye.")


def demo():
    mem = dataio.load_json(dataio.sample("memory.json"))
    bank = dataio.load_json(dataio.sample("banker.json"))
    disk = dataio.load_json(dataio.sample("disk.json"))
    print("##### 1. CPU SCHEDULING #####")
    print(views.scheduling_view(dataio.load_processes(dataio.sample("processes_small.json")), 2))
    print("\n##### 2. PAGE REPLACEMENT (3 frames) #####")
    print(views.page_view(mem["reference_string"], mem["frames"], steps=False))
    print("\n##### 3. CONTIGUOUS ALLOCATION #####")
    print(views.fit_view(mem["partitions"], [tuple(r) for r in mem["requests"]]))
    print("\n##### 4. DEADLOCK #####")
    print(views.banker_view(_bank_from(bank)))
    for key in ("detection_ok", "detection_deadlock"):
        c = bank[key]
        print(f"\n{key}: " + views.detection_view(c["available"], c["allocation"], c["request"], bank["names"]))
    print("\n##### 5. DISK SCHEDULING #####")
    print(views.disk_view(disk["requests"], disk["head"], disk["disk_size"]))
    print("\n##### 6. BASH INTEGRATION #####")
    try:
        menu_live()
    except bashbridge.BridgeError as exc:
        print(f"(skipped - Bash not usable here: {exc})")


def main(argv=None):
    ap = argparse.ArgumentParser(description="OS resource-management simulator")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--menu", action="store_true", help="interactive menu (default)")
    g.add_argument("--demo", action="store_true", help="non-interactive demo of every module")
    g.add_argument("--analyze", action="store_true", help="run comparisons, write tables and charts")
    args = ap.parse_args(argv)
    try:
        if args.demo:
            demo()
        elif args.analyze:
            print(run_analysis())
        else:
            menu()
    except InputError as exc:
        print(f"Input error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
