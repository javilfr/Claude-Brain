"""Per-kind definition-of-done gates (kits/gates/gate.py): each good fixture passes, each bad one fails
with its planted defect. Browser cases skip when Node Playwright is missing."""
import shutil, subprocess, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GATE = ROOT / "kits" / "gates" / "gate.py"
FIX = ROOT / "tests" / "fixtures" / "gates"


def has_playwright():
    if not shutil.which("node"):
        return False
    import os
    env = dict(os.environ)
    env.setdefault("NODE_PATH", "/usr/local/lib/node_modules_global")
    return subprocess.run(["node", "-e", "require('playwright')"], capture_output=True, env=env).returncode == 0


BROWSER = has_playwright()


def gate(kind, case):
    p = subprocess.run([sys.executable, str(GATE), kind, str(FIX / kind / case)],
                       capture_output=True, text=True, timeout=300)
    last = (p.stdout.strip().splitlines() or [""])[-1]
    return p.returncode, last


class DodGates(unittest.TestCase):
    def check(self, kind, planted):
        code, last = gate(kind, "good")
        self.assertEqual((code, last), (0, "PASS"))
        code, last = gate(kind, "bad")
        self.assertEqual(code, 1, last)
        self.assertTrue(last.startswith("FAIL"), last)
        self.assertIn(planted, last)

    def test_site(self):
        self.check("site", "img img/logo.png has no alt")

    def test_stats(self):
        self.check("stats", "REPORT.md number 1250.00 is in no file under outputs/")

    @unittest.skipUnless(BROWSER, "Node Playwright not installed")
    def test_webapp(self):
        self.check("webapp", "tests failed")

    @unittest.skipUnless(BROWSER, "Node Playwright not installed")
    def test_game3d(self):
        self.check("game3d", "tap: a tap did not change gameState")

    @unittest.skipUnless(BROWSER, "Node Playwright not installed")
    def test_pwa(self):
        self.check("pwa", "offline: page does not load offline")

    def test_usage_and_last_line(self):
        p = subprocess.run([sys.executable, str(GATE), "nope", "."], capture_output=True, text=True)
        self.assertEqual(p.returncode, 1)
        self.assertTrue(p.stdout.strip().splitlines()[-1].startswith("FAIL"))


if __name__ == "__main__":
    unittest.main()
