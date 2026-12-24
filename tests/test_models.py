"""The model table: which model and effort a role runs on, what a request
costs, and that every helper and every session of a project is counted."""
import io
import json
import os
import random
import shutil
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from engine import budget, common as c, ledger, mlearn

ROOT = Path(__file__).resolve().parents[1]
MODELS = c.read_json(ROOT / "memory" / "models.json")
FIX = ROOT / "tests" / "fixtures" / "ledger"


def usage(**kw):
    return ledger._usage({"input_tokens": kw.get("inp", 0), "cache_read_input_tokens": kw.get("read", 0),
                          "cache_creation_input_tokens": kw.get("write", 0), "output_tokens": kw.get("out", 0)})


def turn(mid, model="claude-opus-5-6", at="2026-12-22T10:00:00Z", **kw):
    return {"type": "assistant", "timestamp": at, "message": {"id": mid, "model": model, "usage": {
        "input_tokens": kw.get("inp", 0), "cache_read_input_tokens": kw.get("read", 0),
        "cache_creation_input_tokens": kw.get("write", 0), "output_tokens": kw.get("out", 0)}}}


def write(path: Path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r) + "\n" for r in rows))


class Roles(unittest.TestCase):
    def test_the_owners_decision_of_22_december(self):
        want = {"main": ("claude-opus-5-6", "max"), "auxiliary": ("claude-opus-5-6", "high"),
                "auxiliary-simple": ("claude-opus-5-6", "medium"), "builder": ("claude-opus-5-6", "medium"),
                "mechanical": ("claude-sonnet-5-6", "medium"), "researcher": ("claude-opus-5-6", "medium"),
                "writer": ("claude-opus-5-6", "medium"), "reviewer": ("claude-opus-5-6", "high"), "eye": ("claude-opus-5-6", "medium"), "guest": ("claude-opus-5-6", "medium"),
                "maker": ("claude-opus-5-6", "medium"), "reader": ("claude-opus-5-6", "medium"),
                "redteam": ("claude-opus-5-6", "xhigh"), "scout": ("claude-haiku-5-5", "low")}
        self.assertEqual({r: tuple(c.role(r).values()) for r in MODELS["roles"]}, want)
        for mid in MODELS["default"].values():
            self.assertIn(mid, MODELS["models"])

    def test_an_unknown_role_is_an_error_that_lists_the_known_ones(self):
        for name in ("lead", "deep-lead", ""):
            with self.assertRaisesRegex(ValueError, "unknown role.*auxiliary-simple"):
                c.role(name)
        with self.assertRaises(ValueError):
            mlearn.baseline(mlearn.config(), "lead")

    def test_no_suggestion_is_fable_or_below_the_roles_effort(self):
        """Also with a state in which every cheaper or dearer arm looked perfect."""
        cfg = mlearn.config()
        rows = [{"kind": "outcome", "id": f"{m}{e}{i}", "at": f"2026-01-01T{i:05d}", "task_class": "software.feature",
                 "family": "software", "model": m, "effort": e, "has_check": True, "passed": m != "opus",
                 "first_pass": m != "opus", "tier": 1, "risk": "standard", "tokens": 1000}
                for m in ("haiku", "sonnet", "opus", "fable") for e in ("low", "medium", "high") for i in range(12)]
        order = mlearn.EFFORT_ORDER
        rng = random.Random(1)
        for state in (mlearn.empty_state(), mlearn.fold(mlearn.empty_state(), rows, cfg)):
            for role, r in cfg["models"]["roles"].items():
                got = [mlearn.suggest_arm(state, cfg, "software.feature", "software", role, risk, 1, True, rng)
                       for risk in ("trivial", "standard", "high") for _ in range(40)]
                self.assertNotIn("fable", {g["model"] for g in got}, role)
                self.assertGreaterEqual(min(order.index(g["effort"]) for g in got), order.index(r["effort"]), role)
                if r.get("fixed"):
                    self.assertEqual({(g["model"], g["effort"]) for g in got}, {(r["model"], r["effort"])}, role)

    def test_more_effort_never_looks_cheaper(self):
        cfg = mlearn.config()
        prices = [mlearn._unit_price(("opus", e), cfg) for e in mlearn.EFFORT_ORDER]
        self.assertEqual(prices, sorted(set(prices)))

    def test_agent_files_that_disagree_with_the_table_are_reported(self):
        self.assertEqual([e for e in budget.check(ROOT)[0] if e.startswith("agent ")], [])
        with tempfile.TemporaryDirectory() as tmp:
            b = Path(tmp)
            shutil.copytree(ROOT / ".claude" / "agents", b / ".claude" / "agents")
            shutil.copytree(ROOT / "memory", b / "memory")
            f = b / ".claude" / "agents" / "builder.md"
            f.write_text(f.read_text().replace("effort: medium", "effort: low"))
            (err,) = [e for e in budget.check(b)[0] if e.startswith("agent ")]
        self.assertIn("agent builder runs on opus low, but memory/models.json gives that role opus medium", err)


class Prices(unittest.TestCase):
    def test_a_long_haiku_prompt_costs_five_times_more(self):
        price = lambda **kw: ledger.price("claude-haiku-5-5", usage(**kw), MODELS)
        self.assertAlmostEqual(price(inp=20_000, write=30_000, read=50_000, out=1000), 0.002 + 0.00375 + 0.0005 + 0.0005)
        # one token more, counted over the three kinds of input together, moves the whole request
        self.assertAlmostEqual(price(inp=20_001, write=30_000, read=50_000, out=1000), 0.0100005 + 0.01875 + 0.0025 + 0.0025)

    def test_the_tier_is_judged_per_request_not_per_session(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp) / "s.jsonl"
            write(t, [turn(f"m{i}", "claude-haiku-5-5", inp=60_000) for i in range(3)])
            self.assertAlmostEqual(ledger.summarise(t, [], MODELS)["totals"]["cost"], 0.018)

    def test_forms_of_a_known_id_are_that_model(self):
        for mid, known in (("claude-opus-5-6-20261221", "claude-opus-5-6"), ("claude-opus-5-6[1m]", "claude-opus-5-6"),
                           ("us.anthropic.claude-sonnet-5-6-v1:0", "claude-sonnet-5-6"), ("claude-fable-5-1@20261001", "claude-fable-5-1"),
                           ("sonnet", "claude-sonnet-5-6"), ("fable", "claude-fable-5-2")):
            self.assertEqual(ledger._row(mid, MODELS), MODELS["models"][known], mid)
            self.assertEqual(ledger._alias(mid, MODELS), MODELS["models"][known]["alias"], mid)

    def test_another_version_is_unknown_and_estimated_by_its_family(self):
        for mid, fam in (("claude-fable-5-12", "fable"), ("claude-sonnet-5-7", "sonnet"), ("claude-opus-5-6-1", "opus"), ("claude-opus-6", "opus")):
            self.assertIsNone(ledger._row(mid, MODELS), mid)
            self.assertEqual(ledger._alias(mid, MODELS), fam)
            self.assertEqual(ledger.rates_for(mid, MODELS), MODELS["models"][MODELS["default"][fam]])

    def test_an_unknown_price_is_named_beside_an_estimate(self):
        s = ledger.summarise(FIX / "sess-1.jsonl", [FIX / "sess-1" / "subagents" / "agent-x.jsonl"], MODELS)
        self.assertEqual(s["unpriced"], ["mystery-model"])
        (line,) = [l for l in ledger.format_summary("s", s) if l.startswith("total")]
        self.assertIn("an estimate; price unknown: mystery-model", line)
        s = ledger.summarise(FIX / "sess-1.jsonl", [], MODELS)
        self.assertNotIn("estimate", "\n".join(ledger.format_summary("s", s)))


class Helpers(unittest.TestCase):
    def test_workflow_agents_are_found_once_and_the_journal_is_not_a_helper(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / ".claude" / "projects" / "slug"
            write(base / "sid-1.jsonl", [turn("a", out=1000)])
            sub = base / "sid-1" / "subagents"
            write(sub / "agent-1.jsonl", [turn("b", out=1000)])
            write(sub / "workflows" / "wf_1" / "agent-2.jsonl", [turn("c", out=1000)])
            write(sub / "workflows" / "wf_2" / "agent-3.jsonl", [turn("d", out=1000)])
            write(sub / "workflows" / "wf_1" / "journal.jsonl", [{"type": "started", "agentId": "2"}])
            with mock.patch.dict(os.environ):
                os.environ.pop("BRAIN_TRANSCRIPT", None)
                main, subs = c.transcript_paths("sid-1", home=Path(tmp))
            self.assertEqual([p.name for p in subs], ["agent-1.jsonl", "agent-2.jsonl", "agent-3.jsonl"])
            s = ledger.summarise(main, subs, MODELS)
            self.assertEqual((s["helpers"], round(s["totals"]["cost"], 6)), (3, 0.08))

    def test_the_line_on_what_fills_this_chat(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp) / "s.jsonl"
            write(t, [turn("a", write=200_000, out=5000), turn("b", read=300_000, out=5000),
                      {"type": "system", "subtype": "compact_boundary"},
                      turn("c", write=40_000, read=10_000, out=1000)])
            s = ledger.summarise(t, [], MODELS)
        # writing 240k x $5, re-reading 310k x $0.2, output 11k x $20: 1.2 + 0.062 + 0.22 dollars
        self.assertEqual(ledger.filling_line(s), "this chat: 3 requests, context now 51.0k (largest 300.0k), compacted 1 time; "
                         "of its own cost 4% is re-reading the context and 81% writing it to the cache")

    def test_an_empty_transcript_still_reports(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp) / "s.jsonl"
            t.write_text("")
            self.assertIn("0 requests, context now 0", ledger.filling_line(ledger.summarise(t, [], MODELS)))


class ProjectTotal(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.brain, self.p = self.tmp / "brain", self.tmp / "app"
        (self.brain / "memory").mkdir(parents=True)
        shutil.copy(ROOT / "memory" / "models.json", self.brain / "memory" / "models.json")
        c.write_json(self.p / ".brain" / "project.json", {"contract": 1, "family": "software"})

    def close(self, sid, day, *turns):
        t = self.tmp / f"{sid}-{day}.jsonl"
        write(t, turns)
        with mock.patch.dict(os.environ, {"BRAIN_NOW": f"{day}T11:00:00Z"}):
            return ledger.capture(self.brain, sid, t, [], self.p, note=f"work of {sid}")

    def show(self):
        out = io.StringIO()
        with redirect_stdout(out):
            code = ledger.cmd_ledger(SimpleNamespace(project=str(self.p), session=None, json=False))
        return code, out.getvalue()

    def test_two_sessions_one_of_them_recorded_twice(self):
        one = turn("a", write=100_000, out=10_000)                       # 0.5 + 0.2
        self.close("sess-one", "2026-12-20", one)
        log = self.p / ".brain" / "log"
        kept = (log / "2026-12-20-sess-one.json").read_text()
        (log / "2026-12-20-sess-one.json").unlink()                       # closed again on another branch, another day,
        self.close("sess-one", "2026-12-21", one, turn("b", read=400_000, out=10_000))  # with more work: 0.7 + 0.08 + 0.2
        (log / "2026-12-20-sess-one.json").write_text(kept)               # and both files met in a merge
        self.close("sess-two", "2026-12-21", turn("z", "claude-sonnet-5-6-20261221", out=10_000))  # 0.1
        code, out = self.show()
        self.assertEqual(code, 0)
        self.assertIn("sessions recorded: 2;", out)
        self.assertIn("total: $1.08 at list prices, which are not his bill: opus $0.98, sonnet $0.10", out)
        self.assertIn("tokens: 530.0k (in 0, cache write 100.0k, cache read 400.0k, out 30.0k)", out)
        self.assertIn("largest context: 400.0k in session sess-one", out)
        self.assertLess(out.index("sess-one: $0.98"), out.index("sess-two: $0.10"))

    def test_closing_again_without_the_transcript_keeps_the_count(self):
        """The container was replaced: the second close sees only the new part."""
        self.close("sess-one", "2026-12-20", turn("a", write=100_000, out=10_000))
        self.close("sess-one", "2026-12-20", turn("b", out=10))
        with mock.patch.dict(os.environ, {"BRAIN_NOW": "2026-12-20T12:00:00Z"}):
            ledger.capture(self.brain, "sess-one", self.tmp / "gone.jsonl", [], self.p)
        self.assertIn("total: $0.70 at", self.show()[1])
        (row,) = [r for f in (self.brain / "learning" / "inbox").glob("*.jsonl") for r in c.read_jsonl(f)]
        self.assertAlmostEqual(row["models"]["claude-opus-5-6"]["cost"], 0.7)
        self.assertNotIn("usage", row)

    def test_a_session_on_an_unmerged_branch_counts(self):
        def git(*a, at=self.p):
            subprocess.run(["git", "-C", str(at), "-c", "user.name=t", "-c", "user.email=t@example.com", *a], check=True, capture_output=True)
        git("init", "-q", "--bare", str(self.tmp / "origin.git"), at=self.tmp)
        git("init", "-q", "-b", "main")
        git("remote", "add", "origin", str(self.tmp / "origin.git"))
        self.close("sess-one", "2026-12-20", turn("a", out=10_000))
        git("add", "-A"), git("commit", "-qm", "one"), git("push", "-q", "origin", "main")
        git("checkout", "-qb", "side")
        self.close("sess-two", "2026-12-21", turn("b", out=20_000))
        git("add", "-A"), git("commit", "-qm", "two"), git("push", "-q", "origin", "side")
        git("checkout", "-q", "main")
        out = self.show()[1]
        self.assertIn("sessions recorded: 2 (1 only on branches not merged here)", out)
        self.assertIn("total: $0.60", out)
        with mock.patch.object(ledger.br, "run", return_value=subprocess.CompletedProcess([], 128, "", "broken")):
            self.assertIn("git could not list the branches; the total may be too low", self.show()[1])

    def test_nothing_recorded_and_not_a_project(self):
        self.assertIn("no session has been recorded", self.show()[1])
        (self.p / ".brain" / "project.json").unlink()
        code, out = self.show()
        self.assertEqual(code, 1)
        self.assertIn("is not a project the brain manages", out)


if __name__ == "__main__":
    unittest.main()
