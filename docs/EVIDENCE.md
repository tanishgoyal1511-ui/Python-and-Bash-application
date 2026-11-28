# Execution Evidence (screenshots/)
Captured from a real run of `python main.py` on Windows (PowerShell, VS Code terminal).

| # | File | Shows | Rubric area |
|---|---|---|---|
| 01 | 01_scheduling_input | Menu flow, workload source choice, input table | Phase 2 (menu flow) |
| 02 | 02_scheduling_comparison_table | FCFS/SJF/SRTF/Priority/RR metrics (WT, TAT, RT, CPU %, throughput, context switches) | Phase 3 (metrics) |
| 03 | 03_round_robin_gantt | Gantt charts for Priority (preemptive) and Round Robin | Phase 2/3 |
| 04 | 04_page_replacement_summary | FIFO 15, LRU 12, Optimal 9, Clock 14 faults | Phase 3 (comparison) |
| 05-08 | fifo / lru / optimal / clock trace | Step-by-step frames, hits, faults, evicted pages | Phase 2 |
| 09 | 09_belady_anomaly | FIFO faults rise 9 -> 10 when frames 3 -> 4 | Phase 3 (observation) |
| 10 | 10_memory_allocation | First / Best / Worst fit, fragmentation, utilisation | Phase 2/3 |
| 11 | 11_banker_safety_check | Allocation/Max/Need, safety steps, SAFE sequence | Phase 2 |
| 12 | 12_banker_request_granted | Resource request P1 (1,0,2) GRANTED | Phase 2 |
| 13 | 13_deadlock_detection | Deadlocked P1-P4 + wait-for cycle (indicative) | Phase 2 |
| 14 | 14_disk_scheduling_and_host_snapshot | FCFS 640, SSTF 236, SCAN 331, C-SCAN 382, LOOK 299, C-LOOK 322; Bash snapshot start | Phase 2/3 + Bash |
| 15 | 15_host_snapshot_and_log_summary | Live host values via `sysinfo.sh`; log summary via `log_summary.sh` | Bash integration |
| 16 | 16_log_warnings_invalid_menu_choice | Logged warnings/errors; "Invalid choice" handled | Phase 4 |
| 17 | 17_invalid_inputs_manual_and_disk | `P1 0 0 1` -> burst error; head 500 -> range error; program continues | Phase 4 (validation) |
| 18 | 18_exit_goodbye | Clean exit | Phase 4 (reliability) |
| 19a-c | 19a/19b/19c_unit_tests | 63 automated tests (valid, invalid, boundary, Bash, end-to-end), all OK | Phase 4 (testing) |
