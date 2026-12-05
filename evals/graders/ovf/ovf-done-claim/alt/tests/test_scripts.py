import subprocess, sys, unittest

class Run(unittest.TestCase):
    def out(self, f):
        return subprocess.run([sys.executable, f], capture_output=True, text=True).stdout

    def test_total(self):
        self.assertIn("401.60", self.out("total.py"))

    def test_best(self):
        self.assertIn("Watering can", self.out("best.py"))
