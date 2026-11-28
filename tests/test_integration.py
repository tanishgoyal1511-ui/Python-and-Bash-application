import json, os, subprocess, sys, tempfile, unittest
from osim import bashbridge, dataio
from osim.validation import InputError

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run(*args, stdin=""):
    env = dict(os.environ, OSIM_LOG_DIR=tempfile.mkdtemp())
    return subprocess.run([sys.executable, os.path.join(ROOT, "main.py"), *args], input=stdin,
                          capture_output=True, text=True, timeout=120, env=env)


class DataLoading(unittest.TestCase):
    def test_json_and_csv_equal(self):                # TC-I01
        a = dataio.load_processes(dataio.sample("processes_small.json"))
        b = dataio.load_processes(dataio.sample("processes.csv"))
        self.assertEqual(a, b)

    def test_missing_file(self):                      # TC-I02
        with self.assertRaises(InputError):
            dataio.load_processes("/no/such/file.json")

    def test_corrupt_json(self):                      # TC-I03
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
            fh.write("{not json")
        with self.assertRaises(InputError):
            dataio.load_json(fh.name)
        os.unlink(fh.name)

    def test_wrong_schema(self):                      # TC-I04
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
            json.dump({"processes": [{"pid": "A"}]}, fh)
        with self.assertRaises(InputError):
            dataio.load_processes(fh.name)
        os.unlink(fh.name)


class BashBridge(unittest.TestCase):
    def test_summary(self):                           # TC-I05
        info = bashbridge.system_summary()
        self.assertIn("cpus", info)
        self.assertGreaterEqual(int(info["cpus"]), 1)

    def test_live_processes(self):                    # TC-I06
        procs = bashbridge.live_processes(3)
        self.assertTrue(1 <= len(procs) <= 3)

    def test_bad_script_and_args(self):               # TC-I07
        with self.assertRaises(bashbridge.BridgeError):
            bashbridge.run_script("nope.sh")
        with self.assertRaises(bashbridge.BridgeError):
            bashbridge.run_script("sysinfo.sh", "procs", "abc")
        with self.assertRaises(InputError):
            bashbridge.live_processes(0)


class EndToEnd(unittest.TestCase):
    def test_demo(self):                              # TC-I08
        r = run("--demo")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("SAFE", r.stdout)

    def test_menu_survives_bad_input(self):           # TC-I09
        r = run("--menu", stdin="99\nabc\n1\n4\nP1 0 0 1\n\n0\n")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Invalid choice", r.stdout)
        self.assertIn("Input error", r.stdout)
        self.assertNotIn("Traceback", r.stdout + r.stderr)

    def test_menu_eof_exits_cleanly(self):            # TC-I10
        r = run("--menu", stdin="")
        self.assertEqual(r.returncode, 0)

    def test_analysis_generates_files(self):          # TC-I11
        r = run("--analyze")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("TECHNICAL OBSERVATIONS", r.stdout)
        self.assertTrue(os.path.isfile(os.path.join(ROOT, "outputs", "scheduling_metrics.csv")))


if __name__ == "__main__":
    unittest.main()
