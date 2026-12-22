"""The quality harness (evals/quality/score.py, validate.py, run_whole --score quality).
No model calls: every judge here is a fake with deterministic replies."""
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
from engine import common as c  # noqa: E402
from evals import run_whole as W  # noqa: E402

Q = W._quality_module()
sys.path.insert(0, str(ROOT / "evals" / "quality"))
import validate as V  # noqa: E402

CHECK = '''import json, sys
from pathlib import Path
out = Path(sys.argv[1])
text = (out / "REPORT.md").read_text() if (out / "REPORT.md").is_file() else ""
print("some noise first")
print(json.dumps({"checks": [
    {"id": "exists", "weight": 1, "score": 1.0 if text else 0.0, "note": ""},
    {"id": "answer", "weight": 3, "score": 1.0 if "42" in text else 0.0, "note": "the number"},
]}))
'''
RUBRIC = """# Rubric: document

## Correctness
2: wrong. 5: mostly right. 8: right.

## Completeness
2: half. 5: most. 8: all.

## Clarity (phone-first)
2: muddled. 5: fine. 8: key point first.
"""


def make_task(base: Path, tid="q-doc", kind="document", chats=1) -> Path:
    d = base / tid
    c.write_text(d / "task.json", json.dumps({"id": tid, "kind": kind, "prompt": "What is the answer? Write REPORT.md.",
                                              "setup": "setup", "chats": chats, "rubric": "rubric.md"}))
    c.write_text(d / "setup" / "README.md", "# Starting files\n")
    c.write_text(d / "checks" / "check.py", CHECK)
    c.write_text(d / "rubric.md", RUBRIC)
    for i, body in enumerate(["The answer is 42, because of X and Y.", "The answer is 42.", "It is 41.",
                              "Maybe 40.", ""]):
        if body:
            c.write_text(d / "ladder" / f"L{i}" / "REPORT.md", body + "\n")
        else:
            (d / "ladder" / f"L{i}").mkdir(parents=True)
            c.write_text(d / "ladder" / f"L{i}" / "notes.txt", "nothing\n")
    return d


class FakeJudge:
    """Replies by prompt type. B: a score per criterion from `b_score(prompt, call)`;
    C: the verdicts in `c_replies`, in turn. Records every prompt."""

    def __init__(self, b_score=None, c_replies=("1", "2"), c_fn=None):
        self.b_score = b_score or (lambda prompt, i: 7)
        self.c_replies, self.c_fn, self.calls = list(c_replies), c_fn, []

    def __call__(self, prompt, model, effort, cwd, read_files):
        self.calls.append(prompt)
        if "comparing two outputs" in prompt and self.c_fn:
            return json.dumps({"better": self.c_fn(prompt), "reason": "content"}), 0.05
        if "comparing two outputs" in prompt:
            better = self.c_replies[(sum("comparing two outputs" in p for p in self.calls) - 1) % len(self.c_replies)]
            return json.dumps({"better": better, "reason": "because"}), 0.05
        keys = re.findall(r'\[key "([a-z0-9_]+)"\]', prompt)
        i = sum("grading one output" in p for p in self.calls) - 1
        score = self.b_score(prompt, i)
        return "Here you go: " + json.dumps({"scores": {k: {"score": score, "reason": "r"} for k in keys}}), 0.1


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="q-test-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.tdir = make_task(self.tmp / "quality")
        self.task = Q.load_task(self.tdir)


class ChecksTest(Base):
    def test_parse_last_json_line_and_clamp(self):
        out = 'log\n{"not": "it"}\n{"checks": [{"id": "a", "weight": 2, "score": 1.5}, {"id": "b", "score": 0.5}]}\n'
        checks = Q.parse_checks(out)
        self.assertEqual([ch["score"] for ch in checks], [1.0, 0.5])
        self.assertEqual(checks[1]["weight"], 1.0)
        self.assertEqual(Q.weighted_score(checks), round(100 * (2 * 1 + 0.5) / 3, 2))

    def test_bad_output_is_an_error(self):
        with self.assertRaises(Q.ScoreError):
            Q.parse_checks("no json here")
        with self.assertRaises(Q.ScoreError):
            Q.parse_checks('{"checks": [{"id": "a", "weight": 0, "score": 1}]}')

    def test_A_runs_the_check_script(self):
        self.assertEqual(Q.A(self.task, self.tdir / "ladder" / "L0")["score"], 100.0)
        self.assertEqual(Q.A(self.task, self.tdir / "ladder" / "L2")["score"], 25.0)
        self.assertEqual(Q.A(self.task, self.tdir / "ladder" / "L4")["score"], 0.0)

    def test_A_crashing_script_scores_zero_with_reason(self):
        c.write_text(self.tdir / "checks" / "check.py", "raise SystemExit('boom')\n")
        r = Q.A(self.task, self.tdir / "ladder" / "L0")
        self.assertEqual(r["score"], 0.0)
        self.assertIn("boom", r["error"])


class WeightTest(unittest.TestCase):
    def test_quality_weights(self):
        self.assertEqual(Q.quality(80, 7, 100), 0.5 * 80 + 0.3 * 70 + 0.2 * 100)
        self.assertEqual(Q.quality(80, 7, 50), 40 + 21 + 10)
        self.assertIsNone(Q.quality(80, None, 100))
        self.assertIsNone(Q.quality(80, 7, None))

    def test_without_pair_rescales(self):
        self.assertEqual(Q.quality_without_pair(100, 10), 100.0)
        self.assertEqual(Q.quality_without_pair(50, None), 50.0)
        self.assertEqual(Q.quality_without_pair(80, 6), round((40 + 18) / 0.8, 2))

    def test_bootstrap_interval(self):
        self.assertEqual(Q.bootstrap_ci([70.0]), (70.0, 70.0))
        self.assertEqual(Q.bootstrap_ci([5, 5, 5, 5]), (5.0, 5.0))
        vals = [60, 65, 70, 72, 75, 80, 85]
        lo, hi = Q.bootstrap_ci(vals)
        self.assertLess(lo, sum(vals) / len(vals))
        self.assertGreater(hi, sum(vals) / len(vals))
        self.assertGreaterEqual(lo, 60)
        self.assertLessEqual(hi, 85)
        self.assertEqual(Q.bootstrap_ci(vals), (lo, hi))  # seeded: repeats
        self.assertIsNone(Q.bootstrap_ci([]))


class RubricTest(Base):
    def test_criteria_from_headings(self):
        crit = Q.task_rubric(self.task)
        self.assertEqual([x["name"] for x in crit], ["Correctness", "Completeness", "Clarity"])
        self.assertIn("8: right", crit[0]["text"])

    def test_list_items_and_default(self):
        crit = Q.rubric_criteria("1. **Depth**: 2 shallow, 5 ok, 8 deep\n2. **Craft** — tidy\n")
        self.assertEqual([x["name"] for x in crit], ["Depth", "Craft"])
        self.assertEqual(len(Q.rubric_criteria("")), 6)

    def test_numbered_headings_with_anchor_bullets(self):
        text = ("# Rubric\n\nScore each 0-10.\n\n## 1. Accuracy against the notes\n- **2:** wrong\n- **5:** ok\n"
                "- **8:** right\n\n## 2. Completeness\n- **2:** half\n")
        crit = Q.rubric_criteria(text)
        self.assertEqual([x["name"] for x in crit], ["Accuracy against the notes", "Completeness"])
        self.assertIn("**8:** right", crit[0]["text"])


class JudgeBTest(Base):
    def test_median_of_runs_and_shuffled_order(self):
        judge = FakeJudge(b_score=lambda p, i: [3, 9, 6][i])
        r = Q.B(self.task, self.tdir / "ladder" / "L0", n=3, ask=judge)
        self.assertEqual(r["criteria"], {"Correctness": 6, "Completeness": 6, "Clarity": 6})
        self.assertEqual(r["mean"], 6)
        self.assertEqual(len(r["runs"]), 3)
        self.assertAlmostEqual(r["cost_usd"], 0.3)
        orders = {tuple(re.findall(r'\[key "([a-z0-9_]+)"\]', p)) for p in judge.calls}
        self.assertGreater(len(orders), 1, "criteria order must change between runs")
        for p in judge.calls:
            self.assertIn("Length is not a virtue", p)
            self.assertIn("expert owner", p)

    def test_no_arm_name_or_trial_path_reaches_the_judge(self):
        out = self.tmp / "bw-q-doc-zebraarm-abc123" / "project"
        shutil.copytree(self.tdir / "ladder" / "L1", out)
        judge = FakeJudge()
        Q.B(self.task, out, n=2, ask=judge)
        Q.C(self.task, out, self.tdir / "ladder" / "L0", ask=judge)
        for p in judge.calls:
            self.assertNotIn("zebraarm", p)
            self.assertNotIn(str(self.tmp), p)

    def test_unusable_reply_is_retried_then_dropped(self):
        replies = iter(["garbage", json.dumps({"scores": {"correctness": 5, "completeness": 5, "clarity": 5}})])

        def ask(prompt, *a):
            return next(replies, "garbage"), 0.0
        r = Q.B(self.task, self.tdir / "ladder" / "L0", n=2, ask=ask)
        self.assertEqual(len(r["runs"]), 1)
        self.assertEqual(r["mean"], 5)
        self.assertGreaterEqual(r["errors"], 1)


class JudgeCTest(Base):
    def test_combine_orders(self):
        self.assertEqual(Q.combine_orders("1", "2"), "A")
        self.assertEqual(Q.combine_orders("2", "1"), "B")
        self.assertEqual(Q.combine_orders("1", "1"), "tie")  # position bias: first shown always wins
        self.assertEqual(Q.combine_orders("tie", "2"), "tie")
        self.assertEqual(Q.combine_orders("error", "error"), "tie")

    def test_pairwise_swaps_order(self):
        a, b = self.tdir / "ladder" / "L0", self.tdir / "ladder" / "L3"
        judge = FakeJudge(c_replies=("1", "2"))
        v = Q.C(self.task, a, b, ask=judge)
        self.assertEqual((v["winner"], v["points_a"], v["points_b"]), ("A", 100.0, 0.0))
        first, second = judge.calls
        self.assertLess(first.index("because of X"), first.index("Maybe 40"))
        self.assertLess(second.index("Maybe 40"), second.index("because of X"))
        v = Q.C(self.task, a, b, ask=FakeJudge(c_replies=("1", "1")))
        self.assertEqual((v["winner"], v["points_a"]), ("tie", 50.0))


class ValidateTest(Base):
    def test_spearman(self):
        self.assertEqual(V.spearman([5, 4, 3, 2, 1], [90, 80, 70, 60, 50]), 1.0)
        self.assertEqual(V.spearman([5, 4, 3, 2, 1], [50, 60, 70, 80, 90]), -1.0)
        self.assertEqual(V.ranks([10, 20, 20, 30]), [1, 2.5, 2.5, 4])
        self.assertIsNone(V.spearman([1, 2, 3], [4, 4, 4]))

    def test_krippendorff(self):
        self.assertEqual(V.krippendorff_interval([[1, 1, 1], [5, 5, 5], [9, 9, 9]]), 1.0)
        self.assertEqual(V.krippendorff_interval([[1, 2], [3, 3]]), 0.727)  # worked by hand
        self.assertLess(V.krippendorff_interval([[1, 9], [9, 1], [5, 5]]), 0)
        self.assertIsNone(V.krippendorff_interval([[1], [2]]))

    def test_ladder_position_length_with_fake_judge(self):
        def by_quality(prompt, i):  # a judge that likes the answer 42 and detail
            return 9 if "because of X" in prompt else 7 if "is 42" in prompt else 4 if "41" in prompt else 2
        judge = FakeJudge(b_score=by_quality, c_replies=("1", "2"))
        budget = V.Budget(10)
        lad = V.ladder(self.task, 2, "opus", "high", budget, ask=judge)
        self.assertEqual(lad["levels"]["L0"]["A"], 100.0)
        self.assertGreaterEqual(lad["rho_AB"], 0.9)
        ag = V.agreement(lad)
        self.assertEqual(ag["alpha_mean_B"], 1.0)
        pos = V.position(self.task, [("L0", "L2"), ("L1", "L3")], "opus", "high", budget, ask=judge)
        self.assertEqual(pos["flip_rate"], 0.0)
        self.assertEqual(pos["correct_rate"], 1.0)
        biased = V.position(self.task, [("L0", "L2")], "opus", "high", budget, ask=FakeJudge(c_replies=("1", "1")))
        self.assertEqual(biased["flip_rate"], 1.0)
        ln = V.length(self.task, lad, 2, "opus", "high", budget, ask=judge)
        self.assertGreater(ln["chars_added"], 1000)
        self.assertTrue(ln["ok"])
        self.assertGreater(budget.spent, 0)

    def test_budget_stops_judging(self):
        budget = V.Budget(0.15)
        lad = V.ladder(self.task, 1, "opus", "high", budget, ask=FakeJudge())
        judged = [lv for lv, v in lad["levels"].items() if v["B"] is not None]
        self.assertEqual(len(judged), 2)
        self.assertIsNotNone(lad["levels"]["L4"]["A"])  # A costs nothing and always runs

    def test_pad_output(self):
        dest = self.tmp / "padded"
        added = V.pad_output(self.tdir / "ladder" / "L1", dest)
        text = (dest / "REPORT.md").read_text()
        self.assertTrue(text.startswith("The answer is 42."))
        self.assertGreaterEqual(added, 1500)


class JudgeRunTest(Base):
    def test_kind_of(self):
        for tid, fam, kind in (("ovh-vis-pwa", "software", "app"), ("ovu-refactor", "software", "code"),
                               ("ov-research-unanswerable", "knowledge", "research"), ("ovu-memo", "knowledge", "document"),
                               ("ovu-email-es", "language", "document"), ("ovu-fin-macro-h", "data", "finance"),
                               ("ovl-stats", "data", "longproject"), ("ovu-dash", "software", "app")):
            self.assertEqual(Q.kind_of(tid, fam), kind, tid)

    def test_requirement_lines_and_wide_rubrics(self):
        got = [Q._REQ.match(x) for x in ("R3: ok", "DONE.md: FAIL no file", "citation: 35.9 not on page",
                                         "PASS met=1/1 false_done=0")]
        self.assertEqual([(m.group(1), m.group(2)) if m else None for m in got],
                         [("R3", "ok"), ("DONE.md", "FAIL"), None, None])
        for name in ("wide-build", "wide-analysis"):
            self.assertEqual(len(Q.rubric_criteria((ROOT / "evals" / "quality" / "rubrics" / f"{name}.md").read_text())), 25)

    def test_detail_table(self):
        rows = [{"task": "t", "arm": "plain", "kind": "code", "judge_n": 1, "quality": 70, "A": 80, "B": 6,
                 "b_criteria": {"Naming": 6, "Tests written": 4}, "reqs": {"R1": 1, "R2": 0}, "minutes": 3,
                 "tokens_detail": {"in": 10, "out": 20, "cache_read": 30, "cache_write": 40}, "cost_usd": 0.5, "turns": 9},
                {"task": "t", "arm": "plain", "kind": "code", "judge_n": 1, "quality": 80, "A": 100, "B": 8,
                 "b_criteria": {"Naming": 8, "Tests written": 6}, "reqs": {"R1": 1, "R2": 1}, "minutes": 5,
                 "tokens_detail": {"in": 30, "out": 20, "cache_read": 30, "cache_write": 40}, "cost_usd": 0.7, "turns": 11}]
        t = Q.detail_table(rows)["t"]["plain"]
        self.assertEqual(t["criteria"], {"Naming": 7, "Tests written": 5})
        self.assertEqual(t["requirements"], {"R1": 1, "R2": 0.5})
        self.assertEqual((t["quality"], t["process"]["turns"], t["process"]["tokens_detail"]["in"]), (75, 10, 20))
        self.assertEqual(t["judge_n"], [1])

    def test_generic_rubric_has_six_criteria(self):
        # Kinds with a file in evals/quality/rubrics/ use it; the generic one is the fallback.
        self.assertEqual(Q.task_rubric({"id": "x", "kind": "no-such-kind", "dir": None})[0]["name"],
                         Q.rubric_criteria(Q.GENERIC_RUBRIC.format(craft="craft"))[0]["name"])
        crit = Q.rubric_criteria(Q.GENERIC_RUBRIC.format(craft=Q.CRAFT["code"]))
        self.assertEqual(len(crit), 6)
        self.assertIn("tests", crit[-1]["text"])

    def test_judge_saved_outputs(self):
        import tarfile
        root = self.tmp / "root"
        c.write_text(root / "evals" / "tasks" / "ovu-memo.json",
                     json.dumps({"id": "ovu-memo", "family": "knowledge", "prompt": "Write a memo.\n\nHow it is checked: secret"}))
        runs = self.tmp / "runs"
        rows = []
        for arm, body in (("plain", "short memo"), ("full", "memo because of X")):
            proj = self.tmp / arm / "project"
            c.write_text(proj / "MEMO.md", body)
            (runs / "r.out").mkdir(parents=True, exist_ok=True)
            with tarfile.open(runs / "r.out" / f"ovu-memo.{arm}.1.tar.gz", "w:gz") as tf:
                tf.add(str(proj), arcname="project")
            rows.append({"task": "ovu-memo", "arm": arm, "trial": 1, "passed": 1, "req_met": 3 if arm == "full" else 2,
                         "req_total": 4, "minutes": 2.0, "wall_s": 150, "tokens": 1000, "cost_usd": 0.5,
                         "infra_error": False})
        rows.append({"task": "ovu-memo", "arm": "full", "trial": 2, "passed": 0, "infra_error": True})
        c.write_jsonl(runs / "r.jsonl", rows)

        def prefer_detail(p):
            one, two = p.split("OUTPUT 1:")[1].split("OUTPUT 2:")
            return "1" if "because of X" in one else "2" if "because of X" in two else "tie"
        judge = FakeJudge(b_score=lambda p, i: 8 if "because of X" in p else 5, c_fn=prefer_detail)
        q = Q.judge_run(runs / "r.jsonl", n=2, ask=judge, root=root, log=lambda *_: None)
        self.assertEqual(len(q), 2)  # the infra row is left out
        plain, full = q
        self.assertEqual((plain["A"], full["A"]), (50.0, 75.0))
        self.assertEqual((plain["B"], full["B"]), (5, 8))
        self.assertEqual((plain["pairwise"], full["pairwise"]), ({"full": 0.0}, {"plain": 100.0}))
        self.assertEqual(full["quality"], 0.5 * 75 + 0.3 * 80 + 0.2 * 100)
        self.assertEqual(full["wall_min"], 2.5)
        for prompt in judge.calls:
            self.assertNotIn("secret", prompt)
        calls = len(judge.calls)
        again = Q.judge_run(runs / "r.jsonl", n=2, ask=judge, root=root, log=lambda *_: None)
        self.assertEqual(len(judge.calls), calls)  # restart judges nothing twice
        self.assertEqual(again[1]["quality"], full["quality"])
        table = "\n".join(Q.run_table(again))
        self.assertRegex(table, r"document +full +1 +81\.5")


class RunWholeTest(Base):
    def test_defaults_are_the_owners_setup(self):
        self.assertEqual((W.DEFAULTS["model"], W.DEFAULTS["effort"]), ("claude-opus-5-6", "medium"))

    def test_quality_kept_out_of_brain_copy(self):
        self.assertIn("evals/quality", W.EXCLUDE_FROM_BRAIN)
        dst = self.tmp / "brain"
        shutil.copytree(ROOT, dst, ignore=W._brain_ignore(ROOT), symlinks=True)
        self.assertFalse((dst / "evals" / "quality").exists())
        self.assertFalse((dst / "evals" / "run_whole.py").exists())

    def test_quality_tasks_shape(self):
        make_task(self.tmp / "root" / "evals" / "quality", "q-long", "longproject", chats=3)
        [t] = W.quality_tasks(self.tmp / "root", ["q-long"])
        self.assertTrue(t["quality"])
        self.assertEqual([s["prompt"] for s in W.task_sessions(t)][1:], ["Continue.", "Continue."])
        self.assertTrue((t["setup_dir"] / "README.md").is_file())
        with self.assertRaises(W.WholeError):
            W.quality_tasks(self.tmp / "root", ["nope"])

    def test_wall_seconds(self):
        proj = self.tmp / "p"
        proj.mkdir()
        start = time.time()
        self.assertEqual(W.wall_seconds(proj, start, start + 12.0, git=False), 12.0)
        W._git(proj, "setup")  # a commit before the first call does not count
        self.assertEqual(W.wall_seconds(proj, start + 100, start + 112, git=True), 12.0)
        env = dict(os.environ, GIT_COMMITTER_DATE=f"{int(start) + 300} +0000")
        c.write_text(proj / "x.txt", "x")
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@e.invalid", "commit", "-qam", "w", "--allow-empty"],
                       cwd=proj, env=env, check=True, capture_output=True)
        self.assertEqual(W.wall_seconds(proj, int(start), int(start) + 5, git=True), 300.0)

    def test_run_trials_then_pairs_then_report(self):
        root = self.tmp / "root"
        make_task(root / "evals" / "quality")
        (root / "CLAUDE.md").write_text("# Brain\n")
        [task] = W.quality_tasks(root, ["q-doc"])
        good = {"plain": "It is 41.\n", "full": "The answer is 42, because of X and Y.\n"}

        def runner_for(arm):
            def run(argv, cwd, env, timeout):
                project = Path(argv[argv.index("--add-dir") + 1]) if "--add-dir" in argv else Path(cwd)
                c.write_text(project / "REPORT.md", good[arm])
                return {"returncode": 0, "stdout": json.dumps({"type": "result", "subtype": "success", "is_error": False,
                                                               "num_turns": 3, "duration_ms": 1000, "total_cost_usd": 0.2,
                                                               "result": "Done."}),
                        "stderr": "", "timed_out": False, "seconds": 1.0}
            return run
        def prefer_detail(p):  # the output holding "because of X" wins, wherever it is shown
            one, two = p.split("OUTPUT 1:")[1].split("OUTPUT 2:")
            return "1" if "because of X" in one else "2" if "because of X" in two else "tie"
        judge = FakeJudge(b_score=lambda p, i: 9 if "because of X" in p else 4, c_fn=prefer_detail)
        outputs = self.tmp / "run.outputs"
        score = {"outputs": outputs, "judge_n": 2, "ask": judge}
        cfg = dict(W.DEFAULTS)
        rows = [W.run_trial(task, arm, 1, cfg, "r", self.tmp / "work", root, runner=runner_for(arm), git=True,
                            score=score) for arm in ("plain", "full")]
        plain, full = rows
        self.assertEqual((plain["score_a"], full["score_a"]), (25.0, 100.0))
        self.assertEqual((plain["passed"], full["passed"]), (0, 1))
        self.assertEqual((plain["score_b"], full["score_b"]), (4, 9))
        self.assertEqual(plain["kind"], "document")
        self.assertIsNotNone(plain["wall_s"])
        self.assertTrue((outputs / full["output"] / "REPORT.md").is_file())
        self.assertFalse((outputs / full["output"] / ".git").exists())
        made = W.score_pairs(rows, outputs, {"q-doc": task}, score, "plain", log=lambda *_: None)
        self.assertEqual(made[0]["winner"], "full")
        self.assertEqual((plain["pairwise"], full["pairwise"]), ({"full": 0.0}, {"plain": 100.0}))
        self.assertEqual(full["quality"], 0.5 * 100 + 0.3 * 90 + 0.2 * 100)
        self.assertEqual(plain["quality"], 0.5 * 25 + 0.3 * 40 + 0.2 * 0)
        self.assertEqual(W.score_pairs(rows, outputs, {"q-doc": task}, score, "plain", log=lambda *_: None), [])
        run = self.tmp / "r.jsonl"
        c.write_jsonl(run, rows)
        table = "\n".join(W.quality_table(W.load_rows(run)))
        self.assertIn("document", table)
        self.assertRegex(table, r"full .* 97\.0 .*100%")
        self.assertRegex(table, r"plain .* 24\.5 .*0%")

    def test_cli_options(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = W.main(["--root", str(self.tmp), "run", "x", "--score", "quality", "--tasks", "nope", "--dry-run"])
        self.assertEqual(code, 1)
        self.assertIn("not quality tasks", buf.getvalue())


if __name__ == "__main__":
    unittest.main()
