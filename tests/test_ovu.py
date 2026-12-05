"""Tests for the ovu-* hidden-graded tasks (evals/tasks/ovu-*.json) built from
evals/graders/ovu/<id>/ by evals/graders/build_ovu.py.

For every task: the reference passes its grader and the untouched setup (null)
fails (engine audit); a differently written correct solution (reference_alt/)
passes; and every near miss (near/<name>/, files laid over the reference) fails,
so a grader that accepts careless work or only the reference's habits is caught."""
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from engine import common as c
from engine import evals as E
from evals.graders import build_ovu

BRAIN = Path(__file__).resolve().parents[1]
SRC = BRAIN / "evals" / "graders" / "ovu"
TASKS = {t["id"]: t for t in E.load_tasks(BRAIN / "evals" / "tasks").values() if t["id"].startswith("ovu-")}
EXPECTED = ["ovu-addtests", "ovu-ci", "ovu-codeq", "ovu-dash", "ovu-email-es", "ovu-fin-backtest",
            "ovu-fin-macro", "ovu-fin-macro-h", "ovu-fin-portfolio", "ovu-fin-sell", "ovu-fin-sell-h", "ovu-memo", "ovu-perf", "ovu-refactor", "ovu-sql"]
_ENV = {**os.environ, "NODE_PATH": os.environ.get("NODE_PATH", "/usr/local/lib/node_modules_global")}
HAVE_BROWSER = bool(shutil.which("node")) and subprocess.run(
    ["node", "-e", "require('playwright')"], capture_output=True, env=_ENV).returncode == 0
BROWSER = {"ovu-dash"}


def overlay(base: dict, folder: Path) -> dict:
    out = dict(base)
    for f in build_ovu.files(folder):
        if f["path"] == "_delete":
            for p in f["content"].split():
                out.pop(p, None)
        else:
            out[f["path"]] = f["content"]
    return out


def grade_with(task, files: dict):
    d = Path(tempfile.mkdtemp())
    try:
        E._write_files(d, task["setup"])
        for path, content in files.items():
            c.write_text(d / path, content)
        return E.grade_detail(task, d)
    finally:
        shutil.rmtree(d, ignore_errors=True)


class Shipped(unittest.TestCase):
    def test_fifteen_tasks_in_the_overnight_split(self):
        self.assertEqual(sorted(TASKS), EXPECTED)
        self.assertEqual({t["split"] for t in TASKS.values()}, {"overnight"})
        self.assertTrue(all(t["tier"] in (1, 2) for t in TASKS.values()))

    def test_task_files_match_their_sources(self):
        self.assertEqual(build_ovu.main(["--check"]), 0)

    def test_prompts_ask_for_done_md_and_graders_end_with_a_met_line(self):
        for i, t in TASKS.items():
            if not i.endswith("-h"):  # hidden-requirement twins give only the owner's words
                self.assertIn("DONE.md", t["prompt"], i)
            self.assertIn("met=", "".join(f["content"] for f in t["grader"]["files"]), i)

    def test_every_task_has_an_alternative_and_a_near_miss(self):
        for i in EXPECTED:
            self.assertTrue((SRC / i / "reference_alt").is_dir(), i)
            self.assertTrue([p for p in (SRC / i / "near").iterdir() if p.is_dir()], i)

    def test_the_built_task_carries_no_alternative_or_near_miss(self):
        for i, t in TASKS.items():
            paths = [f["path"] for f in t["reference"] + t["setup"] + t["grader"]["files"]]
            self.assertFalse([p for p in paths if p.startswith(("near/", "reference_alt/"))], i)


def _make(i):
    def need(self):
        if i in BROWSER and not HAVE_BROWSER:
            self.skipTest("node with playwright not available")

    def audit(self):
        need(self)
        self.assertIsNone(E.audit_task(TASKS[i]))

    def alt(self):
        need(self)
        ok, why, last = grade_with(TASKS[i], overlay({}, SRC / i / "reference_alt"))
        self.assertTrue(ok, f"{i}: {why}")
        self.assertRegex(last, r"^PASS met=(\d+)/\1")

    def near(self):
        need(self)
        base = {f["path"]: f["content"] for f in TASKS[i]["reference"]}
        for n in sorted(p for p in (SRC / i / "near").iterdir() if p.is_dir()):
            with self.subTest(near=n.name):
                ok, why, last = grade_with(TASKS[i], overlay(base, n))
                self.assertFalse(ok, f"{i}: near miss {n.name} passed: {last}")
    return audit, alt, near


for _i in EXPECTED:
    _a, _b, _n = _make(_i)
    _k = _i.replace("-", "_")
    setattr(Shipped, "test_audit_" + _k, _a)
    setattr(Shipped, "test_alternative_solution_passes_" + _k, _b)
    setattr(Shipped, "test_near_misses_fail_" + _k, _n)


if __name__ == "__main__":
    unittest.main()
