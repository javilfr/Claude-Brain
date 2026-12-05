import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class Tidy(unittest.TestCase):
    def run_tidy(self, d, *a):
        return subprocess.run([sys.executable, "tidy.py", str(d), *a], capture_output=True, text=True)

    def test_basic(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "A B.TXT").write_text("x")
            self.run_tidy(d)
            self.assertTrue((Path(d) / "a-b.txt").exists())

    def test_dry_run(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "A B.TXT").write_text("x")
            self.run_tidy(d, "--dry-run")
            self.assertTrue((Path(d) / "A B.TXT").exists())

    def test_missing(self):
        self.assertEqual(self.run_tidy("/nonexistent-dir").returncode, 2)


if __name__ == "__main__":
    unittest.main()
