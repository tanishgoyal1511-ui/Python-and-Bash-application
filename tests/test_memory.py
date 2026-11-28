import unittest
from osim import memory as M
from osim.validation import InputError

REFS = [7,0,1,2,0,3,0,4,2,3,0,3,2,1,2,0,1,7,0,1]
BELADY = [1,2,3,4,1,2,5,1,2,3,4,5]


class PageReplacement(unittest.TestCase):
    def test_textbook_counts(self):                   # TC-M01
        self.assertEqual(M.fifo(REFS, 3).faults, 15)
        self.assertEqual(M.lru(REFS, 3).faults, 12)
        self.assertEqual(M.optimal(REFS, 3).faults, 9)

    def test_optimal_is_lower_bound(self):            # TC-M02
        for k in range(1, 8):
            opt = M.optimal(REFS, k).faults
            self.assertTrue(all(opt <= fn(REFS, k).faults for fn in (M.fifo, M.lru, M.clock)))

    def test_belady_anomaly(self):                    # TC-M03
        self.assertEqual(M.fifo(BELADY, 3).faults, 9)
        self.assertEqual(M.fifo(BELADY, 4).faults, 10)
        self.assertTrue(M.detect_belady(BELADY, 6))

    def test_lru_has_no_anomaly(self):                # TC-M04
        c = M.fault_curve(BELADY, 8)["LRU"]
        self.assertTrue(all(a >= b for a, b in zip(c, c[1:])))

    def test_hits_plus_faults(self):                  # TC-M05
        for r in M.compare_page_algorithms(REFS, 4):
            self.assertEqual(r.hits + r.faults, len(REFS))

    def test_one_frame_every_change_faults(self):     # TC-M06 boundary
        self.assertEqual(M.fifo([1, 1, 2, 2, 3], 1).faults, 3)

    def test_frames_ge_distinct_pages(self):          # TC-M07 boundary
        self.assertEqual(M.lru(REFS, 8).faults, len(set(REFS)))

    def test_single_reference(self):                  # TC-M08 boundary
        self.assertEqual(M.clock([5], 2).faults, 1)

    def test_invalid_inputs(self):                     # TC-M09
        for refs, k in (([], 3), ([1, 2], 0), ([1, -2], 2), ([1, "x"], 2), ([1], 10**6)):
            with self.assertRaises(InputError):
                M.fifo(refs, k)


class Allocation(unittest.TestCase):
    PARTS = [100, 500, 200, 300, 600]
    REQ = [("P1", 212), ("P2", 417), ("P3", 112), ("P4", 426)]

    def test_best_fit_places_all(self):               # TC-M10
        r = M.allocate(self.PARTS, self.REQ, "best")
        self.assertEqual(r.unallocated, [])
        self.assertEqual(r.assignment["P1"], 3)

    def test_first_fit_strands_p4(self):              # TC-M11
        self.assertEqual(M.allocate(self.PARTS, self.REQ, "first").unallocated, ["P4"])

    def test_request_larger_than_all(self):           # TC-M12
        r = M.allocate([10, 20], [("X", 999)], "first")
        self.assertEqual(r.unallocated, ["X"])
        self.assertEqual(r.external_frag, 30)

    def test_exact_fit_no_internal_frag(self):        # TC-M13
        self.assertEqual(M.allocate([50], [("A", 50)], "best").internal_frag, 0)

    def test_invalid(self):                            # TC-M14
        with self.assertRaises(InputError):
            M.allocate([], [("A", 1)], "first")
        with self.assertRaises(InputError):
            M.allocate([10], [("A", 1)], "random")
        with self.assertRaises(InputError):
            M.allocate([10], [("A", 0)], "first")


if __name__ == "__main__":
    unittest.main()
