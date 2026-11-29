# OS Resource-Management Simulator (Python + Bash)

**Name:** Tanishq  **Roll No.:** 2401010299  **Course/Section:** B.Tech CSE Core, Section D  **Date:** 28-11-2026

---

## 1. What is this project?
This is one program that shows how an operating system manages its resources. It has four parts:

1. **CPU scheduling** - which process gets the CPU next.
2. **Memory management** - which memory page to remove, and where to place a process.
3. **Deadlock handling** - how to avoid or find a deadlock.
4. **Disk scheduling** - in which order the disk head serves requests.

Python does the main work (algorithms, menu, charts). Bash is used to read real computer data
(memory, disk, running processes), to summarise the log file, and to run everything with one command.

## 2. How the project is organised
```
main.py            -> menu, --demo and --analyze options
osim/scheduler.py  -> FCFS, SJF, SRTF, Priority, Round Robin
osim/memory.py     -> FIFO, LRU, Optimal, Clock; First/Best/Worst fit
osim/deadlock.py   -> Banker's algorithm, deadlock detection
osim/storage.py    -> FCFS, SSTF, SCAN, C-SCAN, LOOK, C-LOOK
osim/analysis.py   -> comparison tables, CSV files, charts
osim/bashbridge.py -> Python calls the Bash scripts
scripts/           -> sysinfo.sh, log_summary.sh, run_all.sh
data/              -> sample input files
tests/             -> 63 automated tests
screenshots/       -> real screenshots of my run
docs/              -> report, test cases, evidence list
```

## 3. How to run
You need Python 3.9+ and (for the Bash features) Bash. On Windows use WSL or Git Bash for the Bash parts.

```bash
pip install -r requirements.txt       # only needed for charts
python main.py                        # interactive menu
python main.py --demo                 # runs every module once
python main.py --analyze              # makes tables, CSV files and charts in outputs/
python -m unittest discover -s tests -v   # runs all 63 tests
bash scripts/run_all.sh               # runs everything in one go (needs Bash)
```
On Windows, if `pip` does not work, use `python -m pip install -r requirements.txt`.

## 4. Menu options
| Key | What it does |
|---|---|
| 1 | CPU scheduling (compares 6 algorithms, shows Gantt charts) |
| 2 | Memory (page replacement, Belady's anomaly, memory allocation) |
| 3 | Deadlock (safety check, resource request, deadlock detection) |
| 4 | Disk scheduling (6 algorithms) |
| 5 | Full analysis with charts |
| 6 | Host snapshot using Bash (CPUs, memory, disk) |
| 7 | Log summary using Bash |
| 0 | Exit |

Tip: where the prompt says `blank = sample`, just press Enter to use the sample data.

## 5. Input files (in `data/`)
- `processes_small.json`, `processes_mixed.json`, `processes.csv` - process list (pid, arrival, burst, priority). A lower priority number means higher priority.
- `memory.json` - page reference strings, memory partitions and requests.
- `banker.json` - matrices for Banker's algorithm and deadlock detection.
- `disk.json` - disk head position and request list.
- `menu_script.txt` - a ready input script for testing the menu.

You can also type your own input in the menu, for example `P1 0 5 2` for a process.

## 6. Output files
- `outputs/analysis_report.txt` - all comparison tables and observations.
- `outputs/*.csv` - results in table form.
- `outputs/charts/` - 10 charts (Gantt, metrics, page faults, Belady, disk and more).
- `outputs/demo_trace.txt`, `menu_session_trace.txt`, `test_report.txt` - saved run traces.
- `logs/osim.log` - activity log (menu choices, warnings, errors).
- `screenshots/` - real screenshots (the list is in `docs/EVIDENCE.md`).

## 7. Error handling and testing
- Every input is checked in one place (`osim/validation.py`). Wrong input gives a clear message and the program keeps running.
- Examples of checks: burst time must be at least 1, no duplicate process IDs, head position must be inside the disk, matrices must be the same size, files must exist and be valid JSON.
- Bash calls have a time limit and errors are reported clearly.
- 63 tests check normal, wrong and boundary inputs. Details are in `docs/TEST_CASES.md`.

## 8. Assumptions
- Time is counted in whole units. Context switches are counted but take no time.
- Memory uses fixed partitions, and each partition holds one process.
- C-SCAN and C-LOOK count the jump back as head movement (this is the common textbook way).

## 9. Marks guide
Phase 1: this README and `docs/REPORT.md` - Phase 2: `osim/` and the menu - Phase 3: `osim/analysis.py` and `outputs/` -
Phase 4: `tests/` and `logs/` - Phase 5: README, report, screenshots.
