"""`brain decide`: ids continue across the archive and carry the session's
suffix, table and list files both work, owner rows survive tidy and are listed
by --standing, unreadable rows stay put, and nothing is lost across tidy."""
import argparse
import io
import os
import re
import shutil
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from engine import contract, decide

LIST_FILE = """# Decisions

Hand-written intro.

- **D-c20-31** an old row with another numbering scheme
- **D-1** (aaaa, 2026-11-01) First. Why: because.
Some prose someone wrote between rows.
- **D-2** (aaaa, 2026-11-02) Second. Why: because.
"""


class DecideCase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self._env = dict(os.environ)
        os.environ["BRAIN_PROJECT"] = "none"
        os.environ["BRAIN_NOW"] = "2026-12-03T10:00:00Z"
        os.environ.pop("CLAUDE_CODE_SESSION_ID", None)
        os.environ["BRAIN_SESSION_ID"] = "a3f9e0c1-1111-2222-3333-444455556666"
        self.proj = self.tmp / "proj"
        self.proj.mkdir()
        contract.init(self.proj, "Proj", "software")
        self.file = self.proj / ".brain" / "DECISIONS.md"

    def tearDown(self):
        os.environ.clear()
        os.environ.update(self._env)
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run_cmd(self, **kw):
        base = dict(project=str(self.proj), decision=None, why=None, undo=None, owner=False, item=None,
                    list=None, standing=False, tidy=False, keep=60)
        base.update(kw)
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = decide.cmd_decide(argparse.Namespace(**base))
        return code, buf.getvalue()

    def decide(self, text, **kw):
        return self.run_cmd(decision=text, why=kw.pop("why", "it is simpler"), **kw)

    def all_ids(self):
        texts = [self.file.read_text()] + [f.read_text() for f in (self.proj / ".brain" / "archive").glob("DECISIONS-*.md")]
        rows = [r for t in texts for r in decide.parse_rows(t.splitlines())]
        return sorted(r["num"] for r in rows)


class DecideTest(DecideCase):
    def test_table_file_gets_table_rows(self):
        code, out = self.decide("Use SQLite", undo="move to Postgres")
        self.assertEqual(code, 0, out)
        self.assertIn("recorded D-1 (a3f9)", out)
        lines = self.file.read_text().splitlines()
        row = next(l for l in lines if l.startswith("| D-1"))
        self.assertEqual(row, "| D-1 (a3f9) | 2026-12-03 | Use SQLite | it is simpler | decided; undo: move to Postgres |")
        self.decide("Second")
        lines = self.file.read_text().splitlines()
        self.assertEqual(lines[-1][:12], "| D-2 (a3f9)")
        self.assertTrue(lines[-2].startswith("| D-1"))

    def test_list_file_gets_list_lines(self):
        self.file.write_text(LIST_FILE)
        self.decide("Third one", undo="say so")
        self.assertEqual(self.file.read_text().splitlines()[-1],
                         "- **D-3** (a3f9, 2026-12-03) Third one. Why: it is simpler. Undo: say so.")

    def test_different_sessions_get_different_suffixes(self):
        self.decide("One")
        os.environ["BRAIN_SESSION_ID"] = "session_01b7c2ZZZZZZZZZZZZZZZZZZ"
        self.decide("Two")
        rows = [l for l in self.file.read_text().splitlines() if l.startswith("| D-")]
        sfx = [re.search(r"\((\w{4})\)", r).group(1) for r in rows]
        self.assertEqual(len(set(sfx)), 2, sfx)
        self.assertEqual(sfx[1], "b7c2")

    def test_refusals(self):
        before = self.file.read_text()
        self.assertEqual(self.decide("x" * 401)[0], 1)
        code, out = self.decide("Use the key sk-abcdefghijklmnopqrstuvwx")
        self.assertEqual(code, 1)
        self.assertIn("secret", out)
        self.assertNotIn("sk-abc", out)
        self.assertEqual(self.run_cmd(decision="no reason")[0], 1)
        self.assertEqual(self.file.read_text(), before)

    def test_tidy_keeps_owner_rows_and_unparsed_rows_and_ids_continue(self):
        self.file.write_text(LIST_FILE)
        self.decide("Always deploy to main", owner=True)
        for i in range(6):
            self.decide(f"Decision {i}")
        self.file.write_text(self.file.read_text().replace("- **D-5** (a3f9, 2026-12-03) Decision 1. Why: it is simpler.",
                                                           "- **D-5** (a3f9, 2026-12-03) Decision 1. Why: it is simpler.\nOVERTURNED: use the other one"))
        before = self.all_ids()
        code, out = self.run_cmd(tidy=True, keep=2)
        self.assertEqual(code, 0)
        self.assertIn("moved 6 decision(s) to .brain/archive/DECISIONS-1-7.md", out)
        self.assertIn("2 hand-written row(s) left as they are", out)
        live = self.file.read_text()
        arch = (self.proj / ".brain" / "archive" / "DECISIONS-1-7.md").read_text()
        self.assertIn("Earlier decisions D-1 to D-7 are in .brain/archive/DECISIONS-1-7.md", live)
        self.assertIn("D-c20-31", live)
        self.assertIn("Some prose someone wrote between rows.", live)
        self.assertIn("Always deploy to main", live)
        self.assertIn("Decision 1. Why: it is simpler.\nOVERTURNED: use the other one", arch)
        self.assertEqual(self.all_ids(), before)  # nothing lost
        self.assertEqual(sorted(r["num"] for r in decide.parse_rows(live.splitlines())), [3, 8, 9])
        # Ids continue across the archive.
        _, out = self.decide("After tidy")
        self.assertIn("D-10 (a3f9)", out)
        _, out = self.run_cmd(standing=True)
        self.assertEqual(out.strip().splitlines(), ["**D-3** (a3f9, 2026-12-03) **Owner rule:** Always deploy to main. Why: it is simpler."])

    def test_table_tidy_and_continuing_ids(self):
        for i in range(5):
            self.decide(f"Row {i}", owner=(i == 1))
        before = self.all_ids()
        self.run_cmd(tidy=True, keep=1)
        live = self.file.read_text()
        arch = next((self.proj / ".brain" / "archive").glob("DECISIONS-*.md")).read_text()
        self.assertIn("| # | Date | Decision | Why | Status |", arch)
        self.assertEqual(self.all_ids(), before)
        lines = live.splitlines()
        pointer = next(i for i, l in enumerate(lines) if l.startswith("Earlier decisions"))
        self.assertTrue(lines[pointer + 2].startswith("| # |"))  # the table stays whole
        self.assertIn("**Owner rule:** Row 1", live)
        _, out = self.decide("Next")
        self.assertIn("D-6", out)

    def test_list_and_boot_line(self):
        for i in range(12):
            self.decide(f"Row {i}", owner=(i == 0))
        _, out = self.run_cmd(list=10)
        self.assertEqual(len(out.strip().splitlines()), 10)
        self.assertTrue(out.strip().splitlines()[-1].startswith("D-12 (a3f9)"))
        s = decide.summary(self.proj)
        self.assertEqual((s["rows"], s["standing"]), (12, 1))
        self.assertEqual(decide.boot_line(self.proj), "1 standing owner rule: brain decide --standing")
        self.file.write_text(self.file.read_text() + "\nfiller " * 6000)
        self.assertIn("brain decide --tidy", decide.boot_line(self.proj))


class ReviewFindingsTest(DecideCase):
    def test_tidy_moves_indented_lines_with_their_decision(self):
        self.file.write_text("# Decisions\n\n- **D-1** Use SQLite.\n  - detail: no server\n  more detail\n- **D-2** Ship.\n")
        self.run_cmd(tidy=True, keep=1)
        live = self.file.read_text()
        arch = "".join(f.read_text() for f in (self.proj / ".brain" / "archive").glob("DECISIONS-*.md"))
        self.assertIn("  - detail: no server", arch)
        self.assertIn("  more detail", arch)
        self.assertNotIn("detail", live)
        self.assertIn("D-2", live)

    def test_simultaneous_decisions_get_their_own_numbers(self):
        import subprocess, sys, textwrap, time
        root = Path(__file__).resolve().parents[1]
        code = textwrap.dedent(f"""
            import sys, time, argparse, io, contextlib
            sys.path.insert(0, {str(root)!r})
            from engine import decide
            time.sleep(max(0, float(sys.argv[2]) - time.time()))
            ns = argparse.Namespace(project={str(self.proj)!r}, decision="Choice " + sys.argv[1], why="simpler", undo=None,
                                    owner=False, item=None, list=None, standing=False, tidy=False, keep=60)
            with contextlib.redirect_stdout(io.StringIO()):
                decide.cmd_decide(ns)
        """)
        at = str(time.time() + 1.0)
        procs = [subprocess.Popen([sys.executable, "-c", code, str(i), at]) for i in range(6)]
        for p in procs:
            p.wait()
        self.assertEqual(self.all_ids(), [1, 2, 3, 4, 5, 6])


if __name__ == "__main__":
    unittest.main()
