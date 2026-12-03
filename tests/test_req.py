"""Requirements that come back, and lines nobody closes."""
import argparse
import io
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from engine import contract, req


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.p = Path(self.tmp.name) / "proj"
        self.p.mkdir()
        contract.init(self.p, "Req test", "software")

    def run_cmd(self, func, **kw):
        out = io.StringIO()
        with redirect_stdout(out):
            code = func(argparse.Namespace(project=str(self.p), **kw))
        return code, out.getvalue()


class ReopenTest(Base):
    def rows(self):
        return [{"id": "R-001", "quote": "the camera must not clip inside rooms", "passes_when": "no clip in the hall",
                 "check": "true", "status": "done", "done": "2026-11-20", "evidence": ["`true` exit 0"], "added": "2026-11-18"},
                {"id": "R-002", "quote": "a second thing", "status": "open", "evidence": [], "added": "2026-11-18"}]

    def test_a_done_line_that_comes_back_is_opened_counted_and_keeps_his_words(self):
        req.save(self.p, self.rows())
        code, out = self.run_cmd(req.cmd_reopen, id="R-001", quote="the camera still goes through the wall")
        self.assertEqual(code, 0)
        self.assertIn("reopened (1 time now)", out)
        self.assertIn("repair the check first", out)
        r = req.find(req.load(self.p), "R-001")
        self.assertEqual((r["status"], r["returns"], "done" in r), ("open", 1, False))
        self.assertIn("still goes through the wall", r["evidence"][-1])
        self.assertIn("`true` exit 0", r["evidence"][0])   # the earlier evidence is kept, not erased
        # done again, back again: the count goes up
        self.run_cmd(req.cmd_evidence, id="R-001", evidence=["fixed again"], done=True)
        _, out = self.run_cmd(req.cmd_reopen, id="R-001", quote=None)
        self.assertIn("2 times now", out)

    def test_reopening_an_open_line_changes_nothing(self):
        req.save(self.p, self.rows())
        code, out = self.run_cmd(req.cmd_reopen, id="R-002", quote="x")
        self.assertEqual(code, 0)
        self.assertIn("already open", out)
        self.assertNotIn("returns", req.find(req.load(self.p), "R-002"))
        self.assertEqual(self.run_cmd(req.cmd_reopen, id="R-999", quote=None)[0], 1)

    def test_check_fails_again_once_a_line_is_reopened(self):
        rows = self.rows()[:1]
        req.save(self.p, rows)
        self.assertEqual(self.run_cmd(req.cmd_check)[0], 0)
        self.run_cmd(req.cmd_reopen, id="R-001", quote="back")
        self.assertEqual(self.run_cmd(req.cmd_check)[0], 1)


class StaleTest(Base):
    def test_old_open_lines_and_returned_lines_are_listed(self):
        req.save(self.p, [
            {"id": "R-001", "quote": "old and open", "status": "open", "evidence": [], "added": "2026-11-01"},
            {"id": "R-002", "quote": "new and open", "status": "open", "evidence": [], "added": "2026-11-29"},
            {"id": "R-003", "quote": "old but done", "status": "done", "passes_when": "x", "evidence": ["e"], "added": "2026-11-01"},
            {"id": "R-004", "quote": "came back twice", "status": "done", "passes_when": "x", "evidence": ["e"],
             "added": "2026-11-28", "returns": 2},
            {"id": "R-005", "quote": "no date at all", "status": "open", "evidence": []}])
        with mock.patch.dict(os.environ, {"BRAIN_NOW": "2026-12-01T12:00:00Z"}):
            code, out = self.run_cmd(req.cmd_stale, days=7, limit=15)
        self.assertEqual(code, 0)
        self.assertIn("R-001 30d", out)
        self.assertNotIn("R-002", out)
        self.assertNotIn("R-003", out)
        self.assertIn("R-004 x2", out)
        self.assertNotIn("R-005", out)   # no date: not guessed at

    def test_nothing_stale_says_so(self):
        req.save(self.p, [{"id": "R-001", "quote": "fresh", "status": "open", "evidence": [], "added": "2026-12-01"}])
        with mock.patch.dict(os.environ, {"BRAIN_NOW": "2026-12-01T12:00:00Z"}):
            _, out = self.run_cmd(req.cmd_stale, days=7, limit=15)
        self.assertIn("no open requirement older than 7 day(s)", out)


if __name__ == "__main__":
    unittest.main()
