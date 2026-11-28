# Test Cases (63 automated; run `python3 -m unittest discover -s tests -v`)
| ID | Area | Input / scenario | Expected |
|---|---|---|---|
| S01–S03 | Scheduler | Classic 4-process set | Avg WT: FCFS 8.75, SJF 7.75, SRTF 6.50 |
| S04 | Scheduler | RR q=2 | Avg RT 2.0; more context switches than FCFS |
| S05–S07 | Scheduler | Priority order; SRTF ≤ FCFS; invariants (TAT=CT−AT, WT=TAT−BT, total busy = Σburst) | hold for all 6 algorithms |
| S08–S12 | Boundary | 1 process; idle gap; late first arrival; q ≥ all bursts; equal arrivals | correct idle, util 33.3%, RR=FCFS, stable ties |
| S13–S19 | Invalid | burst 0, negative arrival, non-numeric, empty/duplicate PID, empty workload, q=0 | `InputError` |
| M01–M09 | Paging | 20-ref string, 3 frames | FIFO 15, LRU 12, Optimal 9; Belady 9→10; LRU monotonic; invalid refs/frames rejected |
| M10–M14 | Allocation | partitions 100,500,200,300,600 | best fit places all; first fit strands P4; oversize/exact-fit/invalid handled |
| D01–D08 | Banker's | Textbook state | safe seq P1,P3,P4,P0,P2; P1(1,0,2) granted; P0(0,2,0) refused & state unchanged; wait/over-claim cases; bad matrices rejected |
| D09–D11 | Detection | textbook matrices | none / P1–P4 deadlocked; wait-for cycle found |
| T01–T05 | Disk | queue 98,183,37,122,14,124,65,67 head 53 | up: 640/236/331/299/382/322; down SCAN 236, LOOK 208; invalid head/size/direction rejected |
| V01–V03 | Validation | ints, bounds, lists | accept " 7 ", reject "3.5", "1e3", True, "" |
| I01–I04 | Data | JSON vs CSV; missing, corrupt, wrong-schema file | equal workloads; friendly errors |
| I05–I07 | Bash | sysinfo summary/procs; missing script; bad arg | parsed values; `BridgeError`/`InputError` |
| I08–I11 | End-to-end | `--demo`, invalid menu input, EOF, `--analyze` | exit 0, no traceback, files created |
