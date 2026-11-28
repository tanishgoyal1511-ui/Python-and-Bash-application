import unittest
from osim import deadlock as D
from osim import storage as T
from osim.validation import InputError, parse_int_list, to_int

ALLOC = [[0,1,0],[2,0,0],[3,0,2],[2,1,1],[0,0,2]]
MAX = [[7,5,3],[3,2,2],[9,0,2],[2,2,2],[4,3,3]]


def bank():
    return D.Banker([3, 3, 2], MAX, ALLOC)


class Banker(unittest.TestCase):
    def test_safe_sequence(self):                     # TC-D01
        safe, seq, _ = bank().safety()
        self.assertTrue(safe)
        self.assertEqual(seq, ["P1", "P3", "P4", "P0", "P2"])

    def test_grant_safe_request(self):                # TC-D02
        ok, _, _ = bank().request("P1", [1, 0, 2])
        self.assertTrue(ok)

    def test_unsafe_request_denied_and_state_unchanged(self):   # TC-D03
        b = bank()
        self.assertTrue(b.request("P1", [1, 0, 2])[0])
        before = (list(b.available), [r[:] for r in b.allocation])
        ok, msg, _ = b.request("P0", [0, 2, 0])
        self.assertFalse(ok)
        self.assertIn("UNSAFE", msg)
        self.assertEqual(before, (list(b.available), b.allocation))

    def test_exceeds_need(self):                      # TC-D04
        self.assertIn("maximum claim", bank().request("P0", [9, 0, 0])[1])

    def test_exceeds_available_must_wait(self):       # TC-D05
        b = bank()
        self.assertTrue(b.request("P1", [1, 0, 2])[0])      # available becomes (2,3,0)
        self.assertIn("WAIT", b.request("P4", [3, 3, 0])[1])

    def test_unsafe_initial_state(self):              # TC-D06
        b = D.Banker([0, 0, 0], [[1, 1, 1], [1, 1, 1]], [[1, 0, 0], [0, 1, 1]])
        self.assertFalse(b.safety()[0])

    def test_invalid_matrices(self):                  # TC-D07
        with self.assertRaises(InputError):
            D.Banker([1, 1], [[1, 1]], [[2, 0]])       # alloc > max
        with self.assertRaises(InputError):
            D.Banker([1, 1], [[1, 1], [1]], [[0, 0], [0, 0]])  # ragged
        with self.assertRaises(InputError):
            D.Banker([1, 1], [[1, 1]], [[0, 0], [0, 0]])       # row mismatch
        with self.assertRaises(InputError):
            D.Banker([1, -1], [[1, 1]], [[0, 0]])              # negative

    def test_unknown_process(self):                   # TC-D08
        with self.assertRaises(InputError):
            bank().request("PX", [0, 0, 0])


class Detection(unittest.TestCase):
    A = [[0,1,0],[2,0,0],[3,0,3],[2,1,1],[0,0,2]]

    def test_no_deadlock(self):                       # TC-D09
        req = [[0,0,0],[2,0,2],[0,0,0],[1,0,0],[0,0,2]]
        self.assertEqual(D.detect_deadlock([0, 0, 0], self.A, req), [])

    def test_deadlock_found(self):                    # TC-D10
        req = [[0,0,0],[2,0,2],[0,0,1],[1,0,0],[0,0,2]]
        self.assertEqual(D.detect_deadlock([0, 0, 0], self.A, req), ["P1", "P2", "P3", "P4"])

    def test_wait_for_cycle(self):                    # TC-D11
        g = D.wait_for_graph([[1, 0], [0, 1]], [[0, 1], [1, 0]])
        self.assertIsNotNone(D.find_cycle(g))
        self.assertIsNone(D.find_cycle({"A": ["B"], "B": []}))


class Disk(unittest.TestCase):
    REQ, HEAD, SIZE = [98, 183, 37, 122, 14, 124, 65, 67], 53, 200

    def totals(self, d="up"):
        return {r.algorithm: r.total_movement for r in T.compare_disk(self.REQ, self.HEAD, self.SIZE, d)}

    def test_textbook_values_up(self):                # TC-T01
        t = self.totals("up")
        self.assertEqual((t["FCFS"], t["SSTF"], t["SCAN"], t["LOOK"], t["C-SCAN"], t["C-LOOK"]),
                         (640, 236, 331, 299, 382, 322))

    def test_direction_down(self):                    # TC-T02
        t = self.totals("down")
        self.assertEqual((t["SCAN"], t["LOOK"]), (236, 208))

    def test_single_request_at_head(self):            # TC-T03 boundary
        self.assertEqual(T.compare_disk([5], 5, 10)[0].total_movement, 0)

    def test_requests_at_extremes(self):              # TC-T04 boundary
        r = T.compare_disk([0, 199], 100, 200)
        self.assertEqual({x.algorithm: x.total_movement for x in r}["FCFS"], 100 + 199)

    def test_invalid(self):                            # TC-T05
        for args in (([], 5, 10), ([1], 10, 10), ([1], -1, 10), ([10], 5, 10), ([1], 0, 1), (["a"], 0, 10)):
            with self.assertRaises(InputError):
                T.compare_disk(*args)
        with self.assertRaises(InputError):
            T.compare_disk([1], 0, 10, "sideways")


class Validation(unittest.TestCase):
    def test_to_int(self):                            # TC-V01
        self.assertEqual(to_int(" 7 ", "x"), 7)
        for bad in ("", "3.5", None, True, "1e3", "abc"):
            with self.assertRaises(InputError):
                to_int(bad, "x")

    def test_bounds(self):                             # TC-V02
        self.assertEqual(to_int(5, "x", 5, 5), 5)
        with self.assertRaises(InputError):
            to_int(6, "x", 0, 5)

    def test_list(self):                               # TC-V03
        self.assertEqual(parse_int_list("1, 2  3", "v"), [1, 2, 3])
        with self.assertRaises(InputError):
            parse_int_list("", "v")
        with self.assertRaises(InputError):
            parse_int_list("1 two", "v")


if __name__ == "__main__":
    unittest.main()
