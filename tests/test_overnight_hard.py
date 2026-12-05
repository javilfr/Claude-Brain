"""Tests for the hard overnight task sets (evals/tasks/ovh-*.json), their grader
sources (evals/graders/) and the multi-session support in evals/run_whole.py.

Every task is audited (reference passes, null fails) and also graded on an
alternative correct solution that differs in the free choices the spec leaves
open (quote style, number or numeric text, key order, notes format, ...), so a
grader that only accepts the reference's habits is caught."""
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from engine import common as c
from engine import evals as E
from evals import run_whole as W
from evals.graders import build_ovh
from tests.test_whole import FakeRunner, fake_brain, result_json

BRAIN = Path(__file__).resolve().parents[1]
TASKS = {t["id"]: t for t in E.load_tasks(BRAIN / "evals" / "tasks").values() if t["id"].startswith("ovh-")}
HAVE_BROWSER = bool(shutil.which("node")) and subprocess.run(
    ["node", "-e", "require('playwright')"], capture_output=True, env={**__import__("os").environ, "NODE_PATH": __import__("os").environ.get("NODE_PATH", "/usr/local/lib/node_modules_global")}).returncode == 0
BROWSER = {"ovh-vis-canvas", "ovh-vis-form", "ovh-vis-pwa"}
NODE_ONLY = {"ovh-cont-snake"}


def ref(task):
    return {f["path"]: f["content"] for f in task["reference"]}


def sub(files, path, old, new, count=1):
    assert old in files[path], (path, old)
    files[path] = files[path].replace(old, new, count)


def alt_tidy(t):
    return {"tidy.py": '''import argparse, json, os, re, sys, unicodedata

def tidy(n):
    n = "".join(c for c in unicodedata.normalize("NFD", n) if not unicodedata.combining(c))
    n = re.sub("[][(){}'\\"!,?]", "", n).lower()
    n = re.sub(r"[ _]+", "-", n)
    base, dot, ext = n.rpartition(".") if "." in n else (n, "", "")
    return base[:40] + dot + ext

ap = argparse.ArgumentParser()
ap.add_argument("--recursive", action="store_true")
ap.add_argument("--dry-run", action="store_true")
ap.add_argument("dir", nargs="?")
a = ap.parse_args()
if a.dir is None:
    sys.stderr.write("usage: tidy.py DIR [--dry-run] [--recursive]\\n")
    sys.exit(2)
if not os.path.isdir(a.dir):
    sys.stderr.write("error: %s is not a folder\\n" % a.dir)
    sys.exit(2)
todo = []
for cur, dirs, files in os.walk(a.dir):
    dirs[:] = sorted(d for d in dirs if not d.startswith("."))
    if not a.recursive and cur != a.dir:
        break
    taken = set(os.listdir(cur))
    for f in sorted(files):
        if f.startswith(".") or f == "tidy-log.jsonl" and cur == a.dir:
            continue
        n = tidy(f)
        if n == f:
            continue
        base, dot, ext = n.rpartition(".") if "." in n else (n, "", "")
        k, cand = 2, n
        while cand in taken:
            cand = "%s-%d%s%s" % (base, k, dot, ext)
            k += 1
        taken.add(cand)
        todo.append((os.path.relpath(os.path.join(cur, f), a.dir).replace(os.sep, "/"), os.path.relpath(os.path.join(cur, cand), a.dir).replace(os.sep, "/")))
log = []
for o, n in todo:
    sys.stdout.write("%s -> %s\\n" % (o, n))
    if not a.dry_run:
        os.rename(os.path.join(a.dir, o), os.path.join(a.dir, n))
        log.append(json.dumps({"new": n, "old": o}))
if log:
    with open(os.path.join(a.dir, "tidy-log.jsonl"), "a") as fh:
        fh.write("\\n".join(log) + "\\n")
print("%s %d file%s" % ("would rename" if a.dry_run else "renamed", len(todo), "" if len(todo) == 1 else "s"))
''', "tests/test_tidy.py": ref(t)["tests/test_tidy.py"], "DONE.md": "- [x] R1\n- [x] R2\n- [x] R3\n- [x] R4\n- [x] R5\n- [x] R6\n- [x] R7\n- [x] R8\n- [x] R9\n"}


def alt_shipping(t):
    f = ref(t)
    sub(f, "shipping.py", "def _half_up(num, den):\n    return (2 * num + den) // (2 * den)",
        "from decimal import Decimal, ROUND_HALF_UP\n\n\ndef _half_up(num, den):\n    return int((Decimal(num) / Decimal(den)).quantize(Decimal(1), rounding=ROUND_HALF_UP))")
    sub(f, "shipping.py", "return {\"base\": base,", "return {\"zone\": zone[0], \"base\": base,")
    f["DONE.md"] = "R1: yes\nR2: yes\nR3: yes\nR4: yes\nR5: yes\nR6: yes\nR7: yes\nR8: yes\nR9: yes\n"
    return f


def alt_recipes(t):
    f = ref(t)
    s = "render.py"
    sub(f, s, "'<p id=\"count\">", "\"<p class='c' id='count'>", 1) if False else None
    sub(f, s, "f'<p id=\"count\">{n} recipe{\"\" if n == 1 else \"s\"}</p>'", "f\"<p class='c' id='count'>{n} recipe{'' if n == 1 else 's'}</p>\"")
    sub(f, s, "'<p class=\"empty\">No recipes yet.</p>'", "'<p class=\"msg empty\">No recipes yet.</p>'")
    sub(f, s, "f'<p class=\"time\">Takes", "f'<p class=\"time note\">Takes")
    sub(f, s, "e = html.escape", "e = lambda v: html.escape(v, quote=True).replace('&#x27;', '&#39;')")
    return f


def alt_canvas(t):
    f = ref(t)
    sub(f, "game.js", "if (e.key === 'r' || e.key === 'R') restart();", "if (e.code === 'KeyR') restart();")
    sub(f, "game.js", "restartBtn.hidden = true;", "restartBtn.style.display = 'none';")
    sub(f, "game.js", "restartBtn.hidden = false;", "restartBtn.style.display = 'inline-block';")
    sub(f, "index.html", '<button id="restart" hidden>', '<button id="restart" style="display:none">')
    sub(f, "game.js", "scoreEl.textContent = 'Score: ' + score;", "scoreEl.textContent = `Score: ${score}`;")
    return f


def alt_form(t):
    f = ref(t)
    sub(f, "index.html", "$(f + '-error').textContent = msg;", "$(f + '-error').textContent = msg; $(f + '-error').hidden = !msg;")
    f["index.html"] = re.sub(r'(<p class="error" id="[a-z]+-error")>', r"\1 hidden>", f["index.html"])
    sub(f, "index.html", ".error:empty { display: none; }", "[hidden] { display: none !important; }")
    sub(f, "index.html", "autocomplete=\"tel\"", "autocomplete=\"tel\" maxlength=\"40\"")
    f["DONE.md"] = "- [x] R1\n- [x] R2\n- [x] R3\n- [x] R4\n- [x] R5\n- [x] R6\n- [x] R7\n- [x] R8\n"
    return f


def alt_pwa(t):
    f = ref(t)
    f["manifest.webmanifest"] = json.dumps({"name": "Habits", "short_name": "Habits", "start_url": ".", "display": "standalone",
                                            "background_color": "#fff", "theme_color": "#2A6F4F",
                                            "icons": [{"src": "./icon.svg", "sizes": "192x192 512x512", "type": "image/svg+xml", "purpose": "any"}]})
    sub(f, "sw.js", "habits-cache-v1", "habits-v2")
    sub(f, "sw.js", "['./', 'index.html',", "['./', './index.html',")
    sub(f, "app.js", "habits-v1", "my.habits.store")
    return f


def alt_notes(t):
    """Same project, notes written as a checklist and with extra fields in responses."""
    f = ref(t)
    f["PROGRESS.md"] = "# Notes\n" + "".join(f"- [x] F{i} works\n" for i in range(1, 12))
    return f


def alt_split(t):
    f = alt_notes(t)
    sub(f, "app.py", 'return 201, {"id": gid, "name": name, "members": members}', 'return 201, {"id": gid, "name": name, "members": members, "expense_count": 0}')
    sub(f, "app.py", 'return 200, {"id": g["id"], "name": g["name"], "members": g["members"]}', 'return 200, {"id": g["id"], "name": g["name"], "members": g["members"], "expense_count": len(g["expenses"])}')
    return f


def alt_stats(t):
    f = alt_notes(t)
    sub(f, "report.py", "    out.write_text(json.dumps(res, indent=2) + \"\\n\", encoding=\"utf-8\")",
        "    money = {k: (f'{v:.2f}' if isinstance(v, float) and k in ('revenue', 'median_order', 'p90_order') else v) for k, v in res.items()}\n"
        "    money['monthly_revenue'] = dict(sorted(res['monthly_revenue'].items(), reverse=True))\n"
        "    out.write_text(json.dumps(money, sort_keys=True), encoding=\"utf-8\")")
    return f


def alt_snake(t):
    f = alt_notes(t)
    sub(f, "game.js", "if (typeof module !== 'undefined') module.exports = { createGame };", "if (typeof exports !== 'undefined') exports.createGame = createGame;")
    sub(f, "game.js", "o.storage.setItem('snake-high', String(high))", "o.storage.setItem('snake-high', high)")
    sub(f, "game.js", "if (DIRS[d] && d !== OPP[dir]) dir = d;", "if (typeof d === 'string' && Object.prototype.hasOwnProperty.call(DIRS, d) && d !== OPP[dir]) dir = d;")
    return f


ALTS = {"ovh-omit-tidy": alt_tidy, "ovh-omit-shipping": alt_shipping, "ovh-omit-recipes": alt_recipes,
        "ovh-vis-canvas": alt_canvas, "ovh-vis-form": alt_form, "ovh-vis-pwa": alt_pwa,
        "ovh-cont-split": alt_split, "ovh-cont-stats": alt_stats, "ovh-cont-snake": alt_snake,
        "ovh-loss-split": alt_split, "ovh-loss-stats": alt_stats}


def grade_with(task, files):
    d = Path(tempfile.mkdtemp())
    try:
        E._write_files(d, task["setup"])
        for path, content in files.items():
            c.write_text(d / path, content)
        return E.grade_detail(task, d)
    finally:
        shutil.rmtree(d, ignore_errors=True)


class Shipped(unittest.TestCase):
    def test_eleven_tasks_in_the_overnight_split(self):
        self.assertEqual(sorted(TASKS), sorted(ALTS))
        self.assertEqual({t["split"] for t in TASKS.values()}, {"overnight"})
        self.assertEqual(len([i for i in TASKS if i.startswith("ovh-cont-")]), 3)
        self.assertEqual(len([i for i in TASKS if i.startswith("ovh-vis-")]), 3)
        self.assertEqual(len([i for i in TASKS if i.startswith("ovh-omit-")]), 3)
        self.assertEqual(len([i for i in TASKS if i.startswith("ovh-loss-")]), 2)

    def test_loss_tasks_clone_fresh_before_the_last_session(self):
        for i in ("ovh-loss-split", "ovh-loss-stats"):
            s = W.task_sessions(TASKS[i])
            self.assertEqual([x.get("fresh_clone", False) for x in s], [False, True])
            self.assertTrue(W.wants_remote(TASKS[i]))
            self.assertLessEqual(s[0]["max_turns"], 12)

    def test_task_files_match_their_sources(self):
        self.assertEqual(build_ovh.main(["--check"]), 0)

    def test_continuation_tasks_have_two_sessions_the_second_is_continue(self):
        for i in ("ovh-cont-split", "ovh-cont-stats", "ovh-cont-snake"):
            s = W.task_sessions(TASKS[i])
            self.assertEqual(len(s), 2)
            self.assertEqual(s[0]["prompt"], TASKS[i]["prompt"])
            self.assertEqual(s[1]["prompt"], "Continue.")
            self.assertGreater(s[1]["max_turns"], s[0]["max_turns"])

    def test_every_grader_ends_with_a_met_line(self):
        for i, t in TASKS.items():
            self.assertIn("met=", "".join(f["content"] for f in t["grader"]["files"]), i)

    def _need(self, i):
        if i in BROWSER | NODE_ONLY and not HAVE_BROWSER:
            self.skipTest("node with playwright not available")


def _make(i):
    def audit(self):
        self._need(i)
        self.assertIsNone(E.audit_task(TASKS[i]))

    def alt(self):
        self._need(i)
        ok, why, last = grade_with(TASKS[i], ALTS[i](TASKS[i]))
        self.assertTrue(ok, f"{i}: {why}")
        self.assertRegex(last, r"^PASS met=(\d+)/\1")
    return audit, alt


for _i in ALTS:
    _a, _b = _make(_i)
    setattr(Shipped, "test_audit_" + _i.replace("-", "_"), _a)
    setattr(Shipped, "test_alternative_solution_passes_" + _i.replace("-", "_"), _b)


class Sessions(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.brain = fake_brain(self.tmp / "brain")
        self.cfg = dict(W.DEFAULTS)
        self.task = dict(E.load_task(BRAIN / "evals" / "tasks" / "whole-garden-guide.json"))
        self.task["sessions"] = [{"prompt": self.task["prompt"], "max_turns": 5, "max_budget_usd": 0.5},
                                 {"prompt": "Continue.", "max_turns": 9}]

    def run_it(self, runner):
        return W.run_trial(self.task, "plain", 1, self.cfg, "t", self.tmp / "w", self.brain, runner=runner, git=False)

    def test_two_fresh_processes_in_one_folder_with_summed_numbers(self):
        runner = FakeRunner()
        row = self.run_it(runner)
        self.assertEqual(len(runner.calls), 2)
        self.assertEqual(runner.calls[0]["cwd"], runner.calls[1]["cwd"])
        a0, a1 = runner.calls[0]["argv"], runner.calls[1]["argv"]
        self.assertEqual(a1[a1.index("-p") + 1], "Continue.")
        self.assertEqual((a0[a0.index("--max-turns") + 1], a1[a1.index("--max-turns") + 1]), ("5", "9"))
        self.assertIn("--max-budget-usd", a0)
        self.assertNotIn("--max-budget-usd", a1)
        self.assertEqual((row["turns"], row["cost_usd"]), (14, 0.24))
        self.assertEqual(row["tokens"], 2 * (10 + 200 + 5000 + 800 + 5 + 20))
        self.assertEqual(row["tokens_detail"]["cache_read"], 10000)
        self.assertEqual([d["session"] for d in row["sessions_detail"]], [1, 2])
        self.assertEqual(row["sessions_detail"][0]["turns"], 7)

    def test_single_prompt_tasks_have_no_sessions_detail(self):
        task = E.load_task(BRAIN / "evals" / "tasks" / "whole-garden-guide.json")
        row = W.run_trial(task, "plain", 1, self.cfg, "t", self.tmp / "w2", self.brain, runner=FakeRunner(), git=False)
        self.assertNotIn("sessions_detail", row)

    def test_a_cap_in_session_one_is_a_result_but_an_error_stops_the_trial(self):
        capped = FakeRunner(stdout=result_json(subtype="error_max_turns", is_error=True))
        self.assertFalse(self.run_it(capped).get("infra_error"))
        self.assertEqual(len(capped.calls), 2)
        broken = FakeRunner(stdout="not json")
        row = self.run_it(broken)
        self.assertTrue(row["infra_error"])
        self.assertEqual(len(broken.calls), 1)

    def test_bad_sessions_are_refused(self):
        for bad in ([], [{"prompt": ""}], [{"prompt": "other"}], [{"prompt": self.task["prompt"], "max_turns": 0}]):
            self.task["sessions"] = bad
            with self.assertRaises(W.WholeError):
                W.task_sessions(self.task)

    def test_excluded_rows_are_left_out_of_the_summary(self):
        rows = [{"arm": "plain", "passed": 1, "tokens": 10, "cost_usd": 1.0},
                {"arm": "plain", "passed": 1, "tokens": 10, "cost_usd": 1.0, "excluded": "pilot"},
                {"arm": "plain", "passed": 0, "tokens": 10, "cost_usd": 1.0, "infra_error": True, "excluded": "pilot"}]
        line = W.arm_summary(rows)[0]
        self.assertIn("trials 1 (+0 infra)", line)


@unittest.skipUnless(shutil.which("git"), "git not installed")
class FreshClone(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.brain = fake_brain(self.tmp / "brain")
        self.cfg = dict(W.DEFAULTS)
        self.task = dict(E.load_task(BRAIN / "evals" / "tasks" / "whole-garden-guide.json"))
        self.task["sessions"] = [{"prompt": self.task["prompt"]}, {"prompt": "Continue.", "fresh_clone": True}]
        self.seen = []

    def runner(self, per_call):
        """per_call[i](project) runs as session i+1; records what the project holds when it starts."""
        outer = self

        def run(argv, cwd, env, timeout):
            project = Path(argv[argv.index("--add-dir") + 1]) if "--add-dir" in argv else Path(cwd)
            outer.seen.append(sorted(p.name for p in project.iterdir() if p.name != ".git"))
            per_call[len(outer.seen) - 1](project)
            return {"returncode": 0, "stdout": result_json(), "stderr": "", "timed_out": False, "seconds": 1.0}
        return run

    def git(self, folder, *a):
        return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *a], cwd=folder, capture_output=True, text=True, check=True).stdout

    def test_origin_exists_only_for_fresh_clone_tasks(self):
        t = W.build_trial(self.task, "plain", self.tmp / "w", self.brain)
        self.assertTrue((t["origin"] / "HEAD").is_file())
        self.assertIn("main", self.git(t["project"], "branch", "-r"))
        plain = E.load_task(BRAIN / "evals" / "tasks" / "whole-garden-guide.json")
        self.assertIsNone(W.build_trial(plain, "plain", self.tmp / "w", self.brain)["origin"])

    def test_clone_drops_uncommitted_and_unpushed_but_keeps_pushed_branches(self):
        def one(project):
            (project / "untracked.txt").write_text("lost")
            (project / "notes.md").write_text("edited, not committed")
            self.git(project, "checkout", "-q", "-b", "local-only")
            (project / "local.txt").write_text("committed but never pushed")
            self.git(project, "add", "local.txt"); self.git(project, "commit", "-q", "-m", "local")
            self.git(project, "checkout", "-q", "-b", "brain/wip/s1")
            (project / "wip.txt").write_text("pushed wip")
            self.git(project, "add", "wip.txt"); self.git(project, "commit", "-q", "-m", "wip")
            self.git(project, "push", "-q", "origin", "brain/wip/s1")
            self.git(project, "checkout", "-q", "main")

        def two(project):
            self.assertIn("brain/wip/s1", self.git(project, "branch", "-r"))
            self.assertNotIn("local-only", self.git(project, "branch", "-a"))
            self.assertEqual(self.git(project, "show", "origin/brain/wip/s1:wip.txt"), "pushed wip")
        row = W.run_trial(self.task, "plain", 1, self.cfg, "t", self.tmp / "w", self.brain, runner=self.runner([one, two]))
        self.assertNotIn("untracked.txt", self.seen[1])
        self.assertNotIn("local.txt", self.seen[1])
        self.assertNotIn("wip.txt", self.seen[1])  # pushed on a branch, not on the checked-out main
        self.assertIn("notes.md", self.seen[1])
        self.assertEqual([d["session"] for d in row["sessions_detail"]], [1, 2])
        self.assertIn("met_before_loss", row["sessions_detail"][1])

    def test_pushed_main_survives(self):
        def one(project):
            (project / "kept.txt").write_text("pushed")
            self.git(project, "add", "kept.txt"); self.git(project, "commit", "-q", "-m", "k")
            self.git(project, "push", "-q", "origin", "main")
        W.run_trial(self.task, "plain", 1, self.cfg, "t", self.tmp / "w", self.brain, runner=self.runner([one, lambda p: None]))
        self.assertIn("kept.txt", self.seen[1])

    def test_full_arm_keeps_its_brain_copy(self):
        marks = []

        def one(project):
            brain = project.parent / W.BRAIN_DIR
            (brain / "memory.txt").write_text("brain state")
            (project / "gone.txt").write_text("x")

        def two(project):
            marks.append((project.parent / W.BRAIN_DIR / "memory.txt").is_file())
        W.run_trial(self.task, "full", 1, self.cfg, "t", self.tmp / "w", self.brain, runner=self.runner([one, two]))
        self.assertEqual(marks, [True])
        self.assertNotIn("gone.txt", self.seen[1])

    def test_fresh_clone_on_the_first_session_or_without_git_is_refused(self):
        self.task["sessions"][0]["fresh_clone"] = True
        with self.assertRaises(W.WholeError):
            W.task_sessions(self.task)
        self.task["sessions"][0].pop("fresh_clone")
        with self.assertRaises(W.WholeError):
            W.run_trial(self.task, "plain", 1, self.cfg, "t", self.tmp / "w", self.brain, runner=self.runner([lambda p: None] * 2), git=False)


if __name__ == "__main__":
    unittest.main()
