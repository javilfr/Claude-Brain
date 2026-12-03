"""``brain learn harvest``: a project's own records reach the inbox once, with
nothing that names the project, and the real learner folds them."""
import argparse
import io
import json
from contextlib import redirect_stdout

from engine import common as c
from engine import harvest
from engine import learn
from engine import mlearn
from tests.test_outcomes import OutcomeCase

RUN = {"session": "aaaa1111-0000-4000-8000-000000000001", "at": "2026-11-25T17:31:00Z", "tier": None, "classes": [],
       "outcome": "", "note": "the treeline split",
       "models": {"claude-opus-5-5": {"in": 10, "cache_write": 2000, "cache_read": 90000, "out": 500, "cost": 12.5},
                  "claude-sonnet-5-5": {"in": 1, "cache_write": 10, "cache_read": 100, "out": 5, "cost": 0.1}},
       "totals": {"in": 11, "cache_write": 2010, "cache_read": 90100, "out": 505, "cost": 12.6, "messages": 321},
       "helpers": 3, "cache_read_share": 0.98, "wall_minutes": 654.0, "gates": []}


def contract(cid="h-20261125-840006", **kw):
    base = {"id": cid, "at": "2026-11-25T14:37:59Z", "session": RUN["session"], "status": "settled", "template": None,
            "group": None, "base_agent": "builder", "size": "L", "eval": False, "model": "sonnet", "effort": "medium",
            "explored": False, "propensity": 1.0, "task_class": "software.feature", "family": "software",
            "risk": "standard", "check": "bash tools/native/test.sh sfx_checklist", "has_check": True,
            "wage_tokens": 100000, "band_tokens": 200000, "band_minutes": 45.0, "time_stop": 90,
            "brief": "/home/user/Tally/.brain/log/hr/h-20261125-840006.md", "workdir": "/home/user/Tally",
            "sealed": True, "passed": True, "actual_tokens": 326965, "actual_minutes": 31.6,
            "settled_at": "2026-11-25T15:12:55Z"}
    base.update(kw)
    return base


class HarvestTest(OutcomeCase):
    def setUp(self):
        super().setUp()
        log = self.proj / ".brain" / "log"
        (log / "hr").mkdir(parents=True)
        c.write_json(log / "2026-11-25-aaaa1111-0000-4000-8000-000000000001.json", RUN)
        c.write_json(log / "open-session.json", {"session": "x", "at": "2026-11-25T00:00:00Z"})  # not a run record
        c.write_json(log / "hr" / "h-20261125-840006.json", contract())
        c.write_json(log / "hr" / "h-20261125-000001.json", contract("h-20261125-000001", status="open", passed=None))
        c.write_json(log / "hr" / "h-20261125-000002.json",
                     contract("h-20261125-000002", passed=False, actual_tokens=50000, size="M", band_tokens=60000))
        (self.proj / ".brain" / "memory").mkdir(parents=True, exist_ok=True)
        c.write_jsonl(self.proj / ".brain" / "memory" / "lessons.jsonl", [
            {"date": "2026-11-25", "lesson": "Never commit with git add -A while helpers share the checkout; stage your own paths by name."},
            {"date": "2026-11-25", "lesson": "Never commit with git add -A while helpers share the checkout; stage your own paths by name."},
            {"date": "2026-11-25", "lesson": "tools/native/test.sh counts a filter that matches no test file as a FAIL."},
            {"date": "2026-11-25", "lesson": "The headless renderer keeps no instance data."}])

    def run_harvest(self, **kw):
        ns = argparse.Namespace(brain_root=str(self.root), project=str(self.proj), since=None, lessons=False,
                                dry_run=False, **kw) if not kw else \
            argparse.Namespace(**{"brain_root": str(self.root), "project": str(self.proj), "since": None,
                                  "lessons": False, "dry_run": False, **kw})
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = harvest.cmd_harvest(ns)
        return code, buf.getvalue()

    def inbox(self):
        return [r for f in sorted((self.root / c.INBOX_DIR).glob("*.jsonl")) for r in c.read_jsonl(f)]

    def test_dry_run_writes_nothing(self):
        code, out = self.run_harvest(dry_run=True)
        self.assertEqual(code, 0)
        self.assertIn("would add 1 session record(s), 2 settled hire(s)", out)
        self.assertEqual(self.inbox(), [])

    def test_records_once_and_names_nothing_of_the_project(self):
        code, out = self.run_harvest()
        self.assertEqual(code, 0, out)
        self.assertIn("added 1 session record(s), 2 settled hire(s)", out)
        self.assertIn("1 contract(s) not settled", out)
        self.assertIn("4 (1 repeated, 0 unreadable line(s)); 1 say what to do and name no path or project", out)
        recs = self.inbox()
        self.assertEqual(sorted(r["kind"] for r in recs), ["hire", "hire", "ledger"])
        blob = json.dumps(recs)
        for leak in ("Tally", "tally", "treeline", "test.sh", "/home/user", "brief", "workdir"):
            self.assertNotIn(leak, blob)  # I-05
        led = next(r for r in recs if r["kind"] == "ledger")
        self.assertEqual((led["model"], led["helpers"], led["messages"], led["wall_minutes"]), ("opus", 3, 321, 654.0))
        self.assertEqual(led["id"], learn.record_id(RUN["session"], "ledger", ""))  # the id close would give it
        hire = next(r for r in recs if r["kind"] == "hire" and r["size"] == "L")
        self.assertEqual(hire["id"], harvest.hire_id("h-20261125-840006"))  # the id settle would give it
        self.assertEqual((hire["actual_tokens"], hire["band_tokens"], hire["model_source"]), (326965, 200000, "contract"))
        # every record sits in the inbox file of the session it belongs to
        self.assertTrue(all(learn._one_session(f.read_bytes()) for f in (self.root / c.INBOX_DIR).glob("*.jsonl")))
        code, out = self.run_harvest()
        self.assertIn("added 0 session record(s), 0 settled hire(s)", out)
        self.assertIn("already in the brain: 1 session(s), 2 hire(s)", out)
        self.assertEqual(len(self.inbox()), 3)

    def test_lessons_are_listed_never_imported(self):
        code, out = self.run_harvest(lessons=True)
        self.assertIn("line 1: Never commit with git add -A", out)
        self.assertNotIn("line 3", out)  # names a path: it stays in the project
        self.assertFalse(any(r["kind"] == "note" for r in self.inbox()))

    def test_since_and_unmanaged(self):
        _, out = self.run_harvest(since="2026-11-26")
        self.assertIn("added 0 session record(s), 0 settled hire(s)", out)
        ns = argparse.Namespace(brain_root=str(self.root), project=str(self.loose), since=None, lessons=False, dry_run=False)
        buf = io.StringIO()
        with redirect_stdout(buf):
            self.assertEqual(harvest.cmd_harvest(ns), 1)

    def test_the_learner_folds_harvested_hires_and_consolidation_keeps_the_ledger(self):
        self.run_harvest()
        delta, rejected = learn.build_consolidation(self.root)
        self.assertEqual(rejected, [])
        ok, lines = learn.apply_delta(delta, self.root)
        self.assertTrue(ok, lines)
        rows = c.read_jsonl(self.root / "stats" / "ledger" / "2026-11.jsonl")
        self.assertEqual([r["session"] for r in rows], [RUN["session"]])
        st = c.read_json(self.root / "stats" / "ml.json")
        self.assertEqual(st["hr"]["ratios"]["s:L"], [round(326965 / 200000, 4)])
        self.assertEqual(st["hr"]["settled"], 2)
        _, out = self.run_harvest()  # after consolidation the brain still knows them
        self.assertIn("already in the brain: 1 session(s), 2 hire(s)", out)
