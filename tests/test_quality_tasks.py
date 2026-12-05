"""Quality tasks (evals/quality/<id>/): layout, graded checks on the reference, and ladders ranked by A.

Each ladder test runs the task's hidden checks on its five levels (L0 the expert
reference, L1-L4 with controlled defects) with every proxy pointed at a dead port,
so a check that needed the network would fail. The browser checks need node and
the pre-installed Playwright Chromium, as the visual graders do.
"""
import json
import os
import re
import subprocess
import sys
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QUALITY = ROOT / "evals" / "quality"
sys.dont_write_bytecode = True

TASKS = ["q-app-habit", "q-code-refactor", "q-research-compare", "q-doc-memo",
         "q-stats-survey", "q-fin-portfolio", "q-app-game", "q-site-landing"]
KINDS = {"app", "code", "research", "document", "stats", "finance", "longproject"}
RUBRIC_KINDS = ["app", "code", "research", "document", "stats", "finance"]
LEVELS = [f"L{i}" for i in range(5)]
DEAD = "http://127.0.0.1:9"


def criteria(text):
    """Rubric criteria: '## ' headings, each with anchors for 2, 5 and 8."""
    parts = re.split(r"^## ", text, flags=re.M)[1:]
    return [(p.splitlines()[0], all(re.search(rf"\*\*{n}:\*\*", p) for n in (2, 5, 8))) for p in parts]


def run_check(task, level):
    """(A score, checks, seconds) for one ladder level, offline."""
    env = dict(os.environ, HTTP_PROXY=DEAD, HTTPS_PROXY=DEAD, ALL_PROXY=DEAD, http_proxy=DEAD,
               https_proxy=DEAD, all_proxy=DEAD, NO_PROXY="127.0.0.1,localhost", no_proxy="127.0.0.1,localhost")
    t0 = time.time()
    p = subprocess.run([sys.executable, "-I", "checks/check.py", f"ladder/{level}"], cwd=QUALITY / task,
                       capture_output=True, text=True, timeout=300, env=env)
    lines = [ln for ln in p.stdout.splitlines() if ln.strip()]
    if p.returncode != 0 or not lines:
        raise AssertionError(f"{task} {level}: check.py failed: {(p.stderr or p.stdout)[-400:]}")
    checks = json.loads(lines[-1])["checks"]
    w = sum(c["weight"] for c in checks)
    return round(100 * sum(c["weight"] * c["score"] for c in checks) / w, 2), checks, time.time() - t0


class Layout(unittest.TestCase):
    def test_all_tasks_present(self):
        found = sorted(p.parent.name for p in QUALITY.glob("*/task.json"))
        self.assertEqual(found, sorted(TASKS))

    def test_kind_rubrics(self):
        for kind in RUBRIC_KINDS:
            crit = criteria((QUALITY / "rubrics" / f"{kind}.md").read_text(encoding="utf-8"))
            self.assertTrue(4 <= len(crit) <= 6, kind)
            self.assertTrue(all(ok for _, ok in crit), f"{kind}: every criterion needs 2/5/8 anchors")

    def test_task_folders_match_the_interface(self):
        for task in TASKS:
            with self.subTest(task=task):
                d = QUALITY / task
                t = json.loads((d / "task.json").read_text(encoding="utf-8"))
                self.assertTrue({"id", "kind", "prompt", "setup", "chats", "rubric"} <= set(t))
                self.assertEqual(t["id"], task)
                self.assertIn(t["kind"], KINDS)
                self.assertIsInstance(t["chats"], int)
                self.assertGreaterEqual(t["chats"], 1)
                self.assertGreater(len(t["prompt"]), 40)
                if t["setup"]:
                    self.assertTrue((d / t["setup"]).is_dir(), "setup folder named in task.json")
                self.assertTrue((d / "checks" / "check.py").is_file())
                crit = criteria((d / t["rubric"]).read_text(encoding="utf-8"))
                self.assertTrue(4 <= len(crit) <= 6)
                self.assertTrue(all(ok for _, ok in crit))
                for lv in LEVELS:
                    self.assertTrue((d / "ladder" / lv).is_dir(), lv)
                    self.assertTrue(any((d / "ladder" / lv).iterdir()), f"{lv} is empty")
                ladder_md = (d / "ladder" / "LADDER.md").read_text(encoding="utf-8")
                for lv in LEVELS:
                    self.assertRegex(ladder_md, rf"\| {lv} \|", f"LADDER.md lists {lv}")

    def test_checks_need_no_network(self):
        code = [QUALITY / "qlib.py", QUALITY / "qbrowser.js"]
        for task in TASKS:
            code += sorted((QUALITY / task / "checks").glob("*"))
            code += sorted((QUALITY / task / "hidden").glob("*.py"))
        for p in code:
            text = p.read_text(encoding="utf-8")
            with self.subTest(file=str(p.relative_to(ROOT))):
                bad = re.search(r"^\s*(import|from)\s+(urllib\.request|http\.client|requests|aiohttp|httpx)\b", text, re.M)
                self.assertIsNone(bad, "network library imported")
                for url in re.findall(r"https?://[^\s\"'`)]+", text):
                    self.assertRegex(url, r"^https?://(127\.0\.0\.1|localhost|www\.w3\.org/2000/svg)", url)

    def test_no_model_ids(self):
        pat = re.compile(r"claude-(opus|sonnet|haiku|fable)-\d|\b(opus|sonnet|haiku|fable) \d", re.I)
        for p in QUALITY.rglob("*"):
            if p.is_file() and p.suffix in {".md", ".json", ".py", ".js", ".html", ".css", ".csv"}:
                self.assertIsNone(pat.search(p.read_text(encoding="utf-8", errors="replace")), str(p))


class Ladders(unittest.TestCase):
    """Per task: L0 scores at least 90 and A never rises down the ladder (L4 strictly lowest)."""


def _ladder_test(task):
    def test(self):
        with ThreadPoolExecutor(max_workers=3) as ex:
            got = dict(zip(LEVELS, ex.map(lambda lv: run_check(task, lv), LEVELS)))
        scores = [got[lv][0] for lv in LEVELS]
        for lv in LEVELS:
            self.assertLess(got[lv][2], 300, f"{task} {lv} took too long")
            for c in got[lv][1]:
                self.assertTrue(1 <= c["weight"] <= 5 and 0 <= c["score"] <= 1, c)
        self.assertGreaterEqual(scores[0], 90, f"{task} L0: {got['L0'][1]}")
        for a, b, lv in zip(scores, scores[1:], LEVELS[1:]):
            self.assertLessEqual(b, a, f"{task}: {lv} scores above the level before it: {scores}")
        self.assertLess(scores[4], scores[0], f"{task}: L4 not below L0: {scores}")
    test.__name__ = "test_ladder_" + task.replace("-", "_")
    return test


for _t in TASKS:
    setattr(Ladders, "test_ladder_" + _t.replace("-", "_"), _ladder_test(_t))


if __name__ == "__main__":
    unittest.main()
