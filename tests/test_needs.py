"""`brain needs`: old hand-written files parse, the closing rule lives in one
place (so STATUS.md agrees), --key retires the item it replaces, tidy moves
closed items to the archive without losing any, and stale suggests an action."""
import argparse
import io
import os
import re
import shutil
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from engine import common as c
from engine import contract, needs, state

OLD = """# Needs you

Things only you can do.

## 33a. Try build 20
- **How:** open the link
RESOLVED: works

## 12. ANSWERED: pick a colour
blue

## 7. Connect Vercel
- **How:** Settings > Tokens

## 3. DONE Rotate the key

## 1a. Old item without a machine comment
**Answered**: yes, go ahead

## 1. Look at the preview
> still waiting
"""


class NeedsCase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self._env = dict(os.environ)
        os.environ["BRAIN_PROJECT"] = "none"
        os.environ["BRAIN_NOW"] = "2026-12-03T10:00:00Z"
        self.proj = self.tmp / "proj"
        self.proj.mkdir()
        contract.init(self.proj, "Proj", "software")

    def tearDown(self):
        os.environ.clear()
        os.environ.update(self._env)
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run_cmd(self, func, **kw):
        ns = argparse.Namespace(project=str(self.proj), **kw)
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = func(ns)
        return code, buf.getvalue()

    def add(self, title, **kw):
        base = dict(title=title, why="only you can", how="Settings > Tokens > New", meanwhile=None,
                    kind="click", key=None, default=None)
        base.update(kw)
        return self.run_cmd(needs.cmd_add, **base)

    def text(self):
        return (self.proj / "NEEDS_YOU.md").read_text()

    def ids(self, text):
        return {it["id"] for it in needs.parse(text)[1]}


class ParseTest(NeedsCase):
    def test_old_hand_written_file(self):
        header, items = needs.parse(OLD)
        self.assertTrue(header.startswith("# Needs you"))
        self.assertEqual([it["id"] for it in items], ["33a", "12", "7", "3", "1a", "1"])
        closed = {it["id"]: it["closed_word"] for it in items if it["closed"]}
        self.assertEqual(closed, {"33a": "RESOLVED", "12": "ANSWERED", "3": "DONE", "1a": "ANSWERED"})
        old = items[4]
        self.assertEqual((old["kind"], old["key"], old["added"]), ("", "", ""))
        self.assertEqual(items[2]["title"], "Connect Vercel")
        self.assertIn("Settings > Tokens", items[2]["body"])

    def test_machine_comment_is_read(self):
        _, items = needs.parse("# h\n\n## 4. Try build 4\n<!-- brain: kind=try key=build added=2026-12-01T00:00:00Z -->\n- x\n")
        self.assertEqual((items[0]["kind"], items[0]["key"], items[0]["added"]), ("try", "build", "2026-12-01T00:00:00Z"))

    def test_open_needs_skips_answered_and_done(self):
        (self.proj / "NEEDS_YOU.md").write_text(OLD)
        self.assertEqual(state.open_needs(self.proj), ["7. Connect Vercel", "1. Look at the preview"])

    def test_parse_render_round_trip_keeps_text(self):
        header, items = needs.parse(OLD)
        self.assertEqual(needs.render(header, items), OLD)


class AddCloseTest(NeedsCase):
    def test_add_renders_fixed_shape_and_click_path_at_the_top(self):
        (self.proj / "NEEDS_YOU.md").write_text(OLD)
        code, out = self.add("Store the API key", default="the deploy waits", meanwhile="building the rest")
        self.assertEqual(code, 0, out)
        self.assertIn("added item 34", out)
        items = needs.parse(self.text())[1]
        top = items[0]
        self.assertEqual((top["id"], top["kind"], top["added"]), ("34", "click", "2026-12-03T10:00:00Z"))
        body = top["body"].splitlines()
        self.assertTrue(body[0].startswith("<!-- brain: kind=click"))
        self.assertEqual(body[1:], ["- **Why:** only you can", "- **How:** **Settings** → **Tokens** → **New**",
                                    "- **If you do nothing:** the deploy waits", "- **Meanwhile:** building the rest"])
        self.assertTrue(self.text().startswith("# Needs you\n\nThings only you can do.\n\n## 34. Store the API key\n"))

    def test_status_lists_the_new_item(self):
        self.add("Store the API key")
        self.assertIn("1. Store the API key", (self.proj / "STATUS.md").read_text())

    def test_key_supersedes_only_open_items_with_that_key(self):
        self.add("Try build 19 (already answered)", kind="try", key="build")
        self.run_cmd(needs.cmd_close, id="1", word="ANSWERED", note="ok")
        code, out = self.add("Try build 20", kind="try", key="build")
        self.assertNotIn("superseded", out)
        self.add("Something else", kind="look", key="preview")
        code, out = self.add("Try build 21", kind="try", key="build")
        self.assertIn("superseded item(s) 2", out)
        items = {it["id"]: it for it in needs.parse(self.text())[1]}
        self.assertIn("SUPERSEDED: by item 4 (2026-12-03)", items["2"]["body"])
        self.assertEqual(items["1"]["closed_word"], "ANSWERED")
        self.assertNotIn("SUPERSEDED", items["1"]["body"])
        self.assertFalse(items["3"]["closed"])
        self.assertFalse(items["4"]["closed"])

    def test_close_is_idempotent(self):
        self.add("Store the key")
        code, _ = self.run_cmd(needs.cmd_close, id="1", word="DONE", note="stored")
        self.assertEqual(code, 0)
        once = self.text()
        self.assertIn("DONE: 2026-12-03 — stored", once)
        code, out = self.run_cmd(needs.cmd_close, id="1", word="DONE", note="stored")
        self.assertEqual((code, self.text()), (0, once))
        self.assertIn("already closed", out)
        self.assertEqual(state.open_needs(self.proj), [])

    def test_refusals(self):
        code, out = self.add("x" * 91)
        self.assertEqual(code, 1)
        self.assertIn("refused", out)
        self.assertEqual(self.add("ok", why="")[0], 1)
        self.assertEqual(self.add("no steps", how=None)[0], 1)
        self.assertEqual(self.add("just so you know", how=None, kind="info")[0], 0)

    def test_list_shows_open_newest_first(self):
        self.add("First")
        self.add("Second")
        self.run_cmd(needs.cmd_close, id="1", word="DONE", note=None)
        _, out = self.run_cmd(needs.cmd_list, all=False)
        self.assertEqual(out.strip().splitlines(), ["2 click 0d Second"])
        _, out = self.run_cmd(needs.cmd_list, all=True)
        self.assertIn("[closed: DONE]", out)


class TidyStaleTest(NeedsCase):
    def test_tidy_moves_closed_verbatim_keeps_last_n_and_header(self):
        (self.proj / "NEEDS_YOU.md").write_text(OLD)
        before_live = self.ids(self.text())
        code, out = self.run_cmd(needs.cmd_tidy, keep_closed=1)
        self.assertEqual(code, 0)
        self.assertIn("moved 3 closed item(s)", out)
        live, arch = self.text(), (self.proj / ".brain" / "archive" / "NEEDS_YOU_done.md").read_text()
        self.assertTrue(live.startswith("# Needs you\n\nThings only you can do.\n"))
        self.assertTrue(arch.startswith("# Archived 2026-12-03"))
        # Nothing is lost: every id is in exactly one of the two files.
        self.assertEqual(self.ids(live) | self.ids(arch), before_live)
        self.assertEqual(self.ids(live) & self.ids(arch), set())
        # Bodies moved verbatim.
        self.assertIn("## 12. ANSWERED: pick a colour\nblue\n", arch)
        self.assertIn("## 1a. Old item without a machine comment\n**Answered**: yes, go ahead\n", arch)
        # Open items first, newest first, then the one kept closed item.
        self.assertEqual([it["id"] for it in needs.parse(live)[1]], ["7", "1", "33a"])
        # A second tidy appends and still loses nothing.
        self.run_cmd(needs.cmd_tidy, keep_closed=0)
        arch = (self.proj / ".brain" / "archive" / "NEEDS_YOU_done.md").read_text()
        self.assertEqual(self.ids(self.text()) | self.ids(arch), before_live)
        self.assertEqual(arch.count("# Archived"), 2)

    def test_tidy_keeps_most_recently_closed(self):
        self.add("A")
        self.add("B")
        os.environ["BRAIN_NOW"] = "2026-12-05T10:00:00Z"
        self.run_cmd(needs.cmd_close, id="2", word="DONE", note=None)
        os.environ["BRAIN_NOW"] = "2026-12-07T10:00:00Z"
        self.run_cmd(needs.cmd_close, id="1", word="DONE", note=None)
        self.run_cmd(needs.cmd_tidy, keep_closed=1)
        self.assertEqual(self.ids(self.text()), {"1"})

    def test_stale_lists_by_age_and_kind(self):
        os.environ["BRAIN_NOW"] = "2026-11-20T10:00:00Z"
        self.add("Try build 5", kind="try")
        os.environ["BRAIN_NOW"] = "2026-11-25T10:00:00Z"
        self.add("Pick a plan", kind="decide", default="the free plan")
        os.environ["BRAIN_NOW"] = "2026-12-02T10:00:00Z"
        self.add("Fresh one", kind="account")
        os.environ["BRAIN_NOW"] = "2026-12-03T10:00:00Z"
        code, out = self.run_cmd(needs.cmd_stale, days=3)
        self.assertEqual(code, 0)
        lines = out.strip().splitlines()
        self.assertEqual(len(lines), 2)
        self.assertTrue(lines[0].startswith("1 try 13 days"))
        self.assertIn("brain needs close 1 --word WITHDRAWN", lines[0])
        self.assertIn("close it as ANSWERED with the default", lines[1])
        self.assertEqual(needs.boot_line(self.proj), "needs owner: 3 open (oldest 13 days); 2 look stale: brain needs stale")
        s = needs.summary(self.proj)
        self.assertEqual((s["open"], s["closed"], s["oldest_days"]), (3, 0, 13))

    def test_boot_line_empty_and_never_raises(self):
        self.assertEqual(needs.boot_line(self.proj), "")
        self.assertEqual(needs.boot_line(self.tmp / "missing"), "")

    def test_size_warning(self):
        (self.proj / "NEEDS_YOU.md").write_text("# Needs you\n\n## 1. Big\n" + "words " * 2500 + "\n")
        _, out = self.add("One more")
        self.assertIn("run `brain needs tidy`", out)


class ReviewFindingsTest(NeedsCase):
    """Defects the review of 2026-12-03 reproduced."""

    def test_a_title_that_starts_with_a_closing_word_is_an_open_item(self):
        code, out = self.add("Done screen: pick a colour")
        self.assertEqual(code, 0, out)
        it = needs.parse(self.text())[1][0]
        self.assertFalse(it["closed"])
        self.assertIn("Done screen", (self.proj / "STATUS.md").read_text())
        for line, word in (("RESOLVED: 2026-12-01", "RESOLVED"), ("**Answered**: yes", "ANSWERED"), ("DONE Rotate the key", "DONE"),
                           ("Done.", ""), ("Resolved conflicts are listed below", ""), ("Withdrawn builds", "")):
            self.assertEqual(needs.closing_word(line), word, line)

    def test_a_new_item_that_would_read_as_closed_is_refused(self):
        code, out = self.add("DONE button colour")
        self.assertEqual(code, 1)
        self.assertIn("would read as closed", out)

    def test_a_key_with_a_space_still_supersedes(self):
        self.add("Try build 1", key="build ios")
        code, out = self.add("Try build 2", key="build ios")
        self.assertIn("superseded item(s) 1", out)
        self.assertEqual([it["id"] for it in needs.parse(self.text())[1] if not it["closed"]], ["2"])

    def test_two_items_with_one_number_are_not_closed_by_guess_and_tidy_separates_them(self):
        self.add("Need from chat one")
        text = self.text()
        (self.proj / "NEEDS_YOU.md").write_text(text.replace("## 1. Need from chat one", "## 1. Need from chat two") + "\n"
                                                + text.split("\n\n", 2)[-1])
        self.assertEqual([it["id"] for it in needs.parse(self.text())[1]], ["1", "1"])
        code, out = self.run_cmd(needs.cmd_close, id="1", word="DONE", note=None)
        self.assertEqual(code, 1)
        self.assertIn("2 items are numbered 1", out)
        code, out = self.run_cmd(needs.cmd_tidy, keep_closed=3)
        self.assertIn("is now item 2", out)
        self.assertEqual(sorted(it["id"] for it in needs.parse(self.text())[1]), ["1", "2"])
        self.assertEqual(self.run_cmd(needs.cmd_close, id="2", word="DONE", note=None)[0], 0)

    def test_tidy_does_not_tell_the_owner_to_run_tidy(self):
        for n in range(12):
            self.add(f"Open item {n}", why="w" * 900)
        code, out = self.run_cmd(needs.cmd_tidy, keep_closed=3)
        self.assertNotIn("run `brain needs tidy`", out)
        self.assertIn("still long because the open items are", out)

    def test_simultaneous_adds_all_land(self):
        import subprocess, sys, textwrap
        root = Path(__file__).resolve().parents[1]
        code = textwrap.dedent(f"""
            import sys, time, argparse, io, contextlib
            sys.path.insert(0, {str(root)!r})
            from engine import needs
            time.sleep(max(0, float(sys.argv[2]) - time.time()))
            ns = argparse.Namespace(project={str(self.proj)!r}, title="Item " + sys.argv[1], why="w", how="a > b",
                                    meanwhile=None, kind="click", key=None, default=None)
            with contextlib.redirect_stdout(io.StringIO()):
                needs.cmd_add(ns)
        """)
        import time
        at = str(time.time() + 1.0)
        procs = [subprocess.Popen([sys.executable, "-c", code, str(i), at]) for i in range(8)]
        for p in procs:
            p.wait()
        items = needs.parse(self.text())[1]
        self.assertEqual(len(items), 8)
        self.assertEqual(sorted(int(it["id"]) for it in items), list(range(1, 9)))


if __name__ == "__main__":
    unittest.main()
