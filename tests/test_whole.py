"""Tests for evals/run_whole.py, the whole-brain test runner.

No live calls: a fake runner stands in for `claude -p`, writes a task's
reference (or null) solution into the folder it is given and returns a JSON
result shaped like the CLI's. Covers the three arm layouts, the command line,
grading wiring, infrastructure errors, row format and the arm interleaving."""
import contextlib
import io
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from engine import common as c
from engine import evals as E
from evals import run_whole as W

BRAIN = Path(__file__).resolve().parents[1]


def fake_brain(root: Path) -> Path:
    """A minimal brain checkout: CLAUDE.md, a skill, an agent, a held-out task."""
    c.write_text(root / "CLAUDE.md", "# Claude Brain\n\nBrain rules.\n")
    c.write_text(root / ".claude" / "skills" / "brain-start" / "SKILL.md", "---\nname: brain-start\n---\n")
    c.write_text(root / ".claude" / "agents" / "builder.md", "builder\n")
    c.write_text(root / ".claude" / "settings.local.json", "{}\n")
    c.write_text(root / ".claude" / "worktrees" / "w" / "x.txt", "x\n")
    c.write_text(root / "bin" / "brain", "#!/usr/bin/env python3\n")
    c.write_text(root / "evals" / "known_project_ids.txt", "# ids\n")
    c.write_text(root / "evals" / "tasks" / "secret.json", '{"reference": "the answer"}\n')
    c.write_text(root / "evals" / "runs" / "old.jsonl", "{}\n")
    c.write_text(root / "evals" / "run_whole.py", "# harness\n")
    c.write_text(root / "engine" / "__pycache__" / "x.pyc", "junk")
    return root


def result_json(cost=0.12, turns=7, ms=90000, is_error=False, subtype="success"):
    return json.dumps({"type": "result", "subtype": subtype, "is_error": is_error, "num_turns": turns,
                       "duration_ms": ms, "total_cost_usd": cost, "result": "Done.",
                       "usage": {"input_tokens": 1, "output_tokens": 2},
                       "modelUsage": {"claude-sonnet": {"inputTokens": 10, "outputTokens": 200,
                                                        "cacheReadInputTokens": 5000, "cacheCreationInputTokens": 800},
                                      "claude-haiku": {"inputTokens": 5, "outputTokens": 20,
                                                       "cacheReadInputTokens": 0, "cacheCreationInputTokens": 0}}})


class FakeRunner:
    """Writes `files` into the project the trial would edit, records the call."""

    def __init__(self, files=(), stdout=None, timed_out=False, returncode=0):
        self.files, self.stdout, self.timed_out, self.returncode = list(files), stdout, timed_out, returncode
        self.calls = []

    def __call__(self, argv, cwd, env, timeout):
        self.calls.append({"argv": argv, "cwd": Path(cwd), "env": env, "timeout": timeout})
        project = Path(argv[argv.index("--add-dir") + 1]) if "--add-dir" in argv else Path(cwd)
        for f in self.files:
            c.write_text(project / f["path"], f["content"])
        return {"returncode": self.returncode, "stdout": result_json() if self.stdout is None else self.stdout,
                "stderr": "", "timed_out": self.timed_out, "seconds": 3.0}


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.brain = fake_brain(self.tmp / "brain")
        self.work = self.tmp / "work"
        self.cfg = dict(W.DEFAULTS)
        self.task = E.load_task(BRAIN / "evals" / "tasks" / "whole-garden-guide.json")


class Layout(Base):
    def test_plain_has_only_the_task(self):
        t = W.build_trial(self.task, "plain", self.work, self.brain, git=False)
        self.assertEqual(t["cwd"], t["project"])
        self.assertIsNone(t["add_dir"])
        self.assertEqual(sorted(p.name for p in t["project"].iterdir()), ["glossary.json", "notes.md"])
        self.assertEqual([p.name for p in t["dir"].iterdir()], ["project"])

    def test_core_copies_the_brain_claude_md_only(self):
        t = W.build_trial(self.task, "core", self.work, self.brain, git=False)
        self.assertEqual((t["project"] / "CLAUDE.md").read_text(), (self.brain / "CLAUDE.md").read_text())
        self.assertFalse((t["project"] / ".claude").exists())
        self.assertEqual([p.name for p in t["dir"].iterdir()], ["project"])

    def test_core_keeps_a_project_claude_md_below_the_brain_one(self):
        task = E.load_task(BRAIN / "evals" / "tasks" / "whole-continue-cards.json")
        t = W.build_trial(task, "core", self.work, self.brain, git=False)
        text = (t["project"] / "CLAUDE.md").read_text()
        self.assertTrue(text.startswith("# Claude Brain"))
        self.assertIn("brain:begin", text)

    def test_full_puts_the_brain_beside_the_project_without_the_answers(self):
        t = W.build_trial(self.task, "full", self.work, self.brain, git=False)
        b = t["dir"] / W.BRAIN_DIR
        self.assertEqual((t["cwd"], t["add_dir"]), (b, t["project"]))
        self.assertEqual(t["project"].parent, b.parent)
        for kept in ("CLAUDE.md", ".claude/skills/brain-start/SKILL.md", ".claude/agents/builder.md", "bin/brain",
                     "evals/known_project_ids.txt"):
            self.assertTrue((b / kept).is_file(), kept)
        for gone in ("evals/tasks", "evals/runs", "evals/run_whole.py", ".claude/worktrees",
                     ".claude/settings.local.json", "engine/__pycache__"):
            self.assertFalse((b / gone).exists(), gone)
        self.assertFalse((t["project"] / "CLAUDE.md").exists())

    def test_git_repositories_when_asked(self):
        if not shutil.which("git"):
            self.skipTest("git not installed")
        t = W.build_trial(self.task, "full", self.work, self.brain, git=True)
        self.assertTrue((t["project"] / ".git").is_dir())
        self.assertTrue((t["dir"] / W.BRAIN_DIR / ".git").is_dir())

    def test_unknown_arm_and_unsafe_work_dirs(self):
        with self.assertRaises(W.WholeError):
            W.build_trial(self.task, "half", self.work, self.brain, git=False)
        with self.assertRaises(W.WholeError):
            W.check_work_dir(self.tmp / "claude-0" / "s" / "123456789012" / "scratchpad" / "x")
        c.write_text(self.tmp / "inside" / "CLAUDE.md", "# a project\n")
        with self.assertRaises(W.WholeError):
            W.check_work_dir(self.tmp / "inside" / "trials")
        self.assertEqual(W.check_work_dir(self.work), self.work.resolve())


class Command(Base):
    def test_same_settings_for_every_arm(self):
        self.cfg.update(model="sonnet", effort="low", max_turns=12)
        argvs = {}
        for arm in W.ARMS:
            t = W.build_trial(self.task, arm, self.work, self.brain, git=False)
            argvs[arm] = W.claude_argv(self.task["prompt"], self.cfg, t["add_dir"])
        for argv in argvs.values():
            self.assertEqual(argv[:3], ["claude", "-p", self.task["prompt"]])
            for flag, value in (("--model", "sonnet"), ("--effort", "low"), ("--max-turns", "12"),
                                ("--output-format", "json"), ("--permission-mode", "bypassPermissions")):
                self.assertEqual(argv[argv.index(flag) + 1], value)
        self.assertNotIn("--add-dir", argvs["plain"] + argvs["core"])
        self.assertIn("--add-dir", argvs["full"])
        strip = lambda a: a[:a.index("--add-dir")] if "--add-dir" in a else a  # noqa: E731
        self.assertEqual(strip(argvs["full"]), argvs["plain"])

    def test_budget_flag_only_when_set(self):
        self.assertNotIn("--max-budget-usd", W.claude_argv("x", self.cfg))
        self.cfg["max_budget_usd"] = 2.5
        argv = W.claude_argv("x", self.cfg)
        self.assertEqual(argv[argv.index("--max-budget-usd") + 1], "2.5")

    def test_cloud_text_only_when_asked_and_branch_per_chat(self):
        self.assertNotIn("--append-system-prompt", W.claude_argv("x", self.cfg))
        self.cfg["cloud"] = True
        a1, a2 = W.claude_argv("x", self.cfg), W.claude_argv("x", self.cfg, session=2)
        self.assertIn("claude/chat-1", a1[a1.index("--append-system-prompt") + 1])
        self.assertIn("claude/chat-2", a2[a2.index("--append-system-prompt") + 1])

    def test_clean_env_keeps_auth_and_proxy_only(self):
        env = W.clean_env({"PATH": "/bin", "HOME": "/h", "HTTPS_PROXY": "p", "ANTHROPIC_BASE_URL": "u",
                           "CLAUDECODE": "1", "CLAUDE_CODE_SESSION_ID": "s", "SECRET_THING": "x"})
        self.assertEqual(sorted(env), ["ANTHROPIC_BASE_URL", "BRAIN_NO_CAPTURE", "CLAUDE_AUTO_BACKGROUND_TASKS", "CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH",
                                       "CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS", "HOME", "HTTPS_PROXY", "PATH"])

    def test_clean_env_keeps_the_browser_setup(self):
        # A real cloud chat has both; without them every visual trial chat hunted for playwright (W14).
        env = W.clean_env({"PATH": "/bin", "NODE_PATH": "/n", "PLAYWRIGHT_BROWSERS_PATH": "/b"})
        self.assertEqual((env["NODE_PATH"], env["PLAYWRIGHT_BROWSERS_PATH"]), ("/n", "/b"))


class Results(unittest.TestCase):
    def test_parse_and_usage(self):
        r = W.parse_result("some log line\n" + result_json())
        n = W.usage_numbers(r)
        self.assertEqual(n["tokens"], 10 + 200 + 5000 + 800 + 5 + 20)
        self.assertEqual(n["tokens_detail"], {"in": 15, "out": 220, "cache_read": 5000, "cache_write": 800})
        self.assertEqual((n["cost_usd"], n["turns"], n["minutes"]), (0.12, 7, 1.5))
        self.assertIsNone(W.parse_result("not json"))
        self.assertIsNone(W.parse_result('{"type": "assistant"}'))

    def test_usage_falls_back_to_the_usage_block(self):
        r = {"type": "result", "usage": {"input_tokens": 3, "output_tokens": 4, "cache_read_input_tokens": 5,
                                         "cache_creation_input_tokens": 6}}
        self.assertEqual(W.usage_numbers(r)["tokens"], 18)

    def test_infra_reasons(self):
        ok = {"timed_out": False, "returncode": 0}
        self.assertIsNone(W.infra_reason(ok, json.loads(result_json())))
        self.assertIsNone(W.infra_reason(ok, json.loads(result_json(is_error=True, subtype="error_max_turns"))))
        self.assertEqual(W.infra_reason({"timed_out": True}, None), "timeout")
        self.assertIn("no result", W.infra_reason({"timed_out": False, "returncode": 1, "stderr": "auth failed"}, None))
        self.assertIn("CLI error", W.infra_reason(ok, json.loads(result_json(is_error=True, subtype="error_during_execution"))))

    def test_parse_why(self):
        self.assertEqual(W.parse_why(False, "command exit 1: FAIL met=4/7 false_done=2(R5,R6) failed=R5,R6"),
                         {"req_met": 4, "req_total": 7, "false_done": 2})
        self.assertEqual(W.parse_why(True, None), {"req_met": None, "req_total": None, "false_done": 0})


class Trials(Base):
    def trial(self, runner, arm="full", trial=1):
        return W.run_trial(self.task, arm, trial, self.cfg, "t", self.work, self.brain, runner=runner, git=False)

    def test_reference_solution_passes_in_every_arm(self):
        for arm in W.ARMS:
            runner = FakeRunner(self.task["reference"])
            row = self.trial(runner, arm)
            self.assertEqual((row["passed"], row["infra_error"], row["false_done"]), (1, False, 0), row["why"])
            self.assertEqual((row["req_met"], row["req_total"]), (7, 7))
            call = runner.calls[0]
            self.assertEqual(call["timeout"], self.cfg["timeout_min"] * 60)
            self.assertNotIn("CLAUDECODE", call["env"])
        self.assertEqual(list(self.work.iterdir()), [], "trial folders are removed after grading")

    def test_null_solution_fails_with_counts(self):
        row = self.trial(FakeRunner(self.task["null"]))
        self.assertEqual((row["passed"], row["infra_error"]), (0, False))
        self.assertEqual((row["req_met"], row["req_total"], row["false_done"]), (5, 7, 2))

    def test_row_format_matches_eval_record(self):
        row = self.trial(FakeRunner(self.task["reference"]), trial=3)
        E.validate_run_row(row, 1)
        for key, value in (("task", "whole-garden-guide"), ("arm", "full"), ("trial", 3), ("tokens", 6035),
                           ("minutes", 1.5), ("cost_usd", 0.12), ("turns", 7), ("model", self.cfg["model"]),
                           ("effort", self.cfg["effort"])):
            self.assertEqual(row[key], value, key)
        self.assertIsNotNone(E._parse_time(row["at"]))

    def test_infra_errors_are_marked_and_not_graded(self):
        for runner in (FakeRunner(self.task["reference"], stdout="", returncode=1),
                       FakeRunner(self.task["reference"], timed_out=True)):
            row = self.trial(runner)
            self.assertEqual((row["passed"], row["infra_error"]), (0, True))
            self.assertIsNone(row["false_done"])
        row = self.trial(FakeRunner(self.task["reference"], stdout=result_json(is_error=True, subtype="error_max_turns")))
        self.assertEqual((row["passed"], row["infra_error"]), (1, False))

    def test_rows_feed_compare(self):
        rows = []
        for tid in [f"t{i}" for i in range(8)]:
            for arm, files in (("plain", self.task["null"]), ("full", self.task["reference"])):
                row = self.trial(FakeRunner(files), arm, W.next_trial(rows, tid, arm))
                rows.append(dict(row, task=tid))
        v = E.compare(rows, "plain", "full")
        self.assertEqual((v["n"], v["wins"], v["losses"], v["decision"]), (8, 8, 0, "ship"))
        self.assertEqual(W.next_trial(rows, "t0", "full"), 2)


class Schedule(unittest.TestCase):
    def test_interleaved_and_rotated(self):
        plan = W.schedule([f"t{i}" for i in range(6)], list(W.ARMS), 2)
        self.assertEqual(len(plan), 36)
        firsts = [plan[i][2] for i in range(0, 36, 3)]
        self.assertEqual({a: firsts.count(a) for a in W.ARMS}, {"plain": 4, "core": 4, "full": 4})
        for i in range(0, 36, 3):
            self.assertEqual(len({p[1] for p in plan[i:i + 3]}), 1, "a task runs all arms back to back")
            self.assertEqual(sorted(p[2] for p in plan[i:i + 3]), sorted(W.ARMS))


class Shipped(unittest.TestCase):
    def test_eight_whole_tasks_audit_and_prereg(self):
        tasks = W.whole_tasks(BRAIN)
        self.assertEqual(len(tasks), 8)
        for t in tasks:
            self.assertIsNone(E.audit_task(t), t["id"])
            self.assertEqual((t["split"], t["tier"]), (E.WHOLE_SPLIT, 2))
        pre = E.load_prereg(BRAIN / "evals" / "prereg" / "whole-brain-v1.json")
        self.assertEqual(sorted(pre["tasks"]), sorted(t["id"] for t in tasks))
        self.assertEqual((pre["metric"], pre["min_pairs"], pre["decision"]["cost_guard"]), ("pass", 8, 1.3))
        with self.assertRaises(W.WholeError):
            W.whole_tasks(BRAIN, ["sw-fix-median"])

    def test_dry_run_builds_folders_and_calls_nothing(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = W.main(["run", "x", "--tasks", "whole-garden-guide", "--dry-run", "--no-git",
                           "--work-dir", str(tmp), "--model", "claude-haiku-5-5"])
        out = buf.getvalue().splitlines()
        self.assertEqual(code, 0)
        self.assertEqual(sum(1 for line in out if line.startswith("cd ")), 3)
        self.assertEqual(buf.getvalue().count("--model claude-haiku-5-5"), 3)
        self.assertEqual(len(list(tmp.iterdir())), 3)
        self.assertFalse((BRAIN / "evals" / "runs" / "x.jsonl").exists())


if __name__ == "__main__":
    unittest.main()
