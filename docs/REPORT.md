# Short Report - OS Resource-Management Simulator

**Name:** Tanishq  **Roll No.:** 2401010299  **Course/Section:** B.Tech CSE Core, Section D  **Date:** 28-11-2026

---

## 1. Problem and plan (Phase 1)
An operating system must share limited resources (CPU, memory, disk) between many programs.
This project builds one simulator that shows how it does this, and lets us compare different methods using real numbers.

**Modules:** CPU scheduling, memory, deadlock, disk, plus reporting, input checking, logging and Bash scripts.

**Flow:** input (menu, file, or live computer data) -> check input -> run algorithm -> get result -> show table/chart/files.

**Plan:** (1) design data and input checks, (2) write algorithms with tests, (3) build menu and Bash links, (4) make analysis and charts, (5) write documents and collect evidence.

## 2. How it is built (Phase 2)
Each module is a small library that only does calculations. The menu and views only show the results, so code is easy to reuse and test.

Bash is used in three ways: `sysinfo.sh` reads real computer data, `log_summary.sh` summarises the log file, and `run_all.sh` runs the whole project in one command. Python calls these scripts through `bashbridge.py` with a time limit and error handling.

## 3. Results (Phase 3)
Full tables are in `outputs/analysis_report.txt`. Charts are in `outputs/charts/`.

**CPU scheduling (average waiting time, classic 4-process set):** FCFS 8.75, SJF 7.75, SRTF 6.50, Round Robin (q=3) 13.50. Round Robin gives the best response time (3.00).

**Stress test (20 random processes):** SRTF has the lowest waiting time (27.40). Round Robin has the highest (53.35) but the best response time (19.95).

**Round Robin quantum:** with q=1 there are 130 context switches and average response is 7.05. With q=10 there are only 24 switches but response grows to 37.10.

**Page replacement (classic string, 3 frames):** FIFO 15 faults, LRU 12, Optimal 9, Clock 14.
On the 200-reference string (3 frames): FIFO 143, Clock 141, LRU 139, Optimal 100.

**Belady's anomaly:** FIFO faults go up from 9 to 10 when frames go from 3 to 4. LRU does not do this.

**Memory allocation:** Best fit places all 4 requests. First fit and worst fit place only 3, because the largest request is left out.

**Deadlock:** Banker's algorithm finds the safe order P1, P3, P4, P0, P2. Request P1 (1,0,2) is granted. Request P0 (0,2,0) is refused because it would make the system unsafe. Detection finds P1, P2, P3, P4 deadlocked in the changed example. In the safe example a wait-for cycle also appears, but it is only a hint when resources have many instances. The detection algorithm gives the final answer.

**Disk scheduling (classic queue, head at 53):** FCFS 640, SSTF 236, SCAN 331, C-SCAN 382, LOOK 299, C-LOOK 322 cylinders.
On 60 random requests: SSTF, SCAN and LOOK tie at 297, while FCFS needs 3995.

**Note on Round Robin:** waiting time does not always fall as q grows (46.65 at q=8 but 48.65 at q=9), but context switches keep falling.

### Figures
![Gantt charts](../outputs/charts/sched_small_gantt.png)
*Fig 1. Gantt charts of the six scheduling algorithms (classic workload).*

![Scheduling metrics](../outputs/charts/sched_small_metrics.png)
*Fig 2. Average waiting, turnaround and response time.*

![Round Robin quantum](../outputs/charts/rr_quantum_sweep.png)
*Fig 3. Round Robin: effect of time quantum on waiting, response and context switches.*

![Page faults vs frames](../outputs/charts/page_faults_vs_frames.png)
*Fig 4. Page faults for different numbers of frames.*

![Belady's anomaly](../outputs/charts/belady_anomaly.png)
*Fig 5. FIFO shows Belady's anomaly (9 faults at 3 frames, 10 at 4 frames). LRU does not.*

![Disk head movement](../outputs/charts/disk_head_movement.png)
*Fig 6. Total head movement of the six disk algorithms.*

### Main observations
1. SRTF gives the lowest waiting time, but it needs to know burst times in advance and long jobs may wait a long time (starvation).
2. Round Robin is fair and gives fast first response, but waiting time is higher and it causes more context switches.
3. A smaller quantum gives faster response but more switching overhead.
4. CPU utilisation depends on the workload (idle gaps), not on the algorithm.
5. Optimal page replacement is the best possible, but it cannot be used in real life because it needs future knowledge. LRU and Clock come close.
6. FIFO can get worse with more memory (Belady's anomaly).
7. Best fit worked best in our example, but this can change with other data.
8. SSTF moves the least, but far requests can wait too long. LOOK and C-LOOK avoid useless travel to the disk end.
9. Banker's algorithm avoids deadlock but needs maximum needs in advance. Detection lets deadlock happen and then finds it.

## 4. Testing and reliability (Phase 4)
There are 63 automated tests. They cover:
- known textbook answers (for example page faults 15/12/9 and disk movement 640/236),
- rules that must always be true (turnaround = completion - arrival, hits + faults = total references),
- boundary cases (1 process, 1 frame, request at the head position, idle CPU gap),
- wrong inputs (negative or zero values, text instead of numbers, duplicate IDs, uneven matrices, missing or broken files, wrong Bash arguments),
- end-to-end runs of the menu.

Activity is saved in `logs/osim.log` (menu choices, warnings, errors). `scripts/log_summary.sh` summarises it.

### Execution evidence
Real screenshots of my run are in `screenshots/` (list in `docs/EVIDENCE.md`):
01-03 scheduling, 04-08 page replacement, 09 Belady's anomaly, 10 memory allocation, 11-13 Banker's algorithm and deadlock detection,
14 disk scheduling, 15 Bash host snapshot and log summary, 16-18 wrong input handling and exit, 19a-c all 63 tests passing.

![63 tests passing](../screenshots/19c_unit_tests_summary.png)
*Fig 7. Unit tests: 63 tests, all OK.*

![Wrong input handling](../screenshots/17_invalid_inputs_manual_and_disk.png)
*Fig 8. Wrong inputs (zero burst, head position out of range) give a clear message and the program continues.*

## 5. Limits and future work
- Time is in whole units; I/O time and context-switch cost are not modelled.
- Memory uses fixed partitions only (no paging tables or segmentation).
- The disk model ignores rotation delay.
- Future ideas: Multilevel Feedback Queue, TLB in paging, file allocation methods, a graphical interface.

## 6. Originality
The algorithms, data structures, tests, scripts and analysis were written for this project. Results were checked against standard textbook examples.
