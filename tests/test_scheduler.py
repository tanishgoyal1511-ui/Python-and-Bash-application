import unittest
from osim import scheduler as S
from osim.validation import InputError

def P(*rows):
    return [S.Process.create(*r) for r in rows]

CLASSIC = P(("P1", 0, 8, 3), ("P2", 1, 4, 1), ("P3", 2, 9, 4), ("P4", 3, 5, 2))


class SchedulerValid(unittest.TestCase):
    def test_fcfs_classic(self):                      # TC-S01
        self.assertAlmostEqual(S.fcfs(CLASSIC).avg("waiting"), 8.75)

    def test_sjf_classic(self):                       # TC-S02
        self.assertAlmostEqual(S.sjf(CLASSIC).avg("waiting"), 7.75)

    def test_srtf_classic(self):                      # TC-S03
        self.assertAlmostEqual(S.srtf(CLASSIC).avg("waiting"), 6.5)

    def test_rr_response_and_switches(self):          # TC-S04
        r = S.round_robin(CLASSIC, 2)
        self.assertAlmostEqual(r.avg("response"), 2.0)
        self.assertGreater(r.context_switches, S.fcfs(CLASSIC).context_switches)

    def test_priority_np_order(self):                 # TC-S05
        order = [seg[0] for seg in S.priority_np(CLASSIC).timeline]
        self.assertEqual(order, ["P1", "P2", "P4", "P3"])

    def test_srtf_never_worse_than_fcfs_waiting(self):  # TC-S06 (property)
        self.assertLessEqual(S.srtf(CLASSIC).avg("waiting"), S.fcfs(CLASSIC).avg("waiting"))

    def test_invariants_all_algorithms(self):         # TC-S07
        for r in S.compare_all(CLASSIC, 3):
            for p in CLASSIC:
                st = r.stats[p.pid]
                self.assertEqual(st["turnaround"], st["completion"] - p.arrival)
                self.assertEqual(st["waiting"], st["turnaround"] - p.burst)
                self.assertGreaterEqual(st["waiting"], 0)
                self.assertLessEqual(st["response"], st["waiting"])
            self.assertEqual(sum(e - s for pid, s, e in r.timeline if pid != "IDLE"),
                             sum(p.burst for p in CLASSIC))


class SchedulerBoundary(unittest.TestCase):
    def test_single_process(self):                    # TC-S08
        r = S.fcfs(P(("A", 0, 1)))
        self.assertEqual((r.avg("waiting"), r.total_time, r.context_switches), (0, 1, 0))

    def test_idle_gap(self):                          # TC-S09
        r = S.fcfs(P(("A", 0, 2), ("B", 10, 2)))
        self.assertIn(("IDLE", 2, 10), r.timeline)
        self.assertAlmostEqual(r.cpu_utilization, 4 / 12 * 100)

    def test_late_first_arrival(self):                # TC-S10
        r = S.round_robin(P(("A", 5, 3)), 2)
        self.assertEqual(r.timeline[0], ("IDLE", 0, 5))

    def test_quantum_larger_than_bursts_equals_fcfs(self):  # TC-S11
        self.assertAlmostEqual(S.round_robin(CLASSIC, 100).avg("waiting"), S.fcfs(CLASSIC).avg("waiting"))

    def test_same_arrival_ties(self):                 # TC-S12
        r = S.fcfs(P(("A", 0, 3), ("B", 0, 3)))
        self.assertEqual([s[0] for s in r.timeline], ["A", "B"])


class SchedulerInvalid(unittest.TestCase):
    def test_zero_burst(self):                        # TC-S13
        with self.assertRaises(InputError):
            S.Process.create("A", 0, 0)

    def test_negative_arrival(self):                  # TC-S14
        with self.assertRaises(InputError):
            S.Process.create("A", -1, 3)

    def test_non_numeric(self):                       # TC-S15
        with self.assertRaises(InputError):
            S.Process.create("A", "x", 3)

    def test_empty_pid(self):                         # TC-S16
        with self.assertRaises(InputError):
            S.Process.create(" ", 0, 3)

    def test_duplicate_pid(self):                     # TC-S17
        with self.assertRaises(InputError):
            S.fcfs(P(("A", 0, 3), ("A", 1, 2)))

    def test_empty_workload(self):                    # TC-S18
        with self.assertRaises(InputError):
            S.fcfs([])

    def test_bad_quantum(self):                       # TC-S19
        with self.assertRaises(InputError):
            S.round_robin(CLASSIC, 0)


if __name__ == "__main__":
    unittest.main()
