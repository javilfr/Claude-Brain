"""The project's own lessons: writing one, joining those of every branch,
finding the few that fit an item."""
import json
import os
import shutil
import subprocess
import tempfile
import types
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest import mock

from engine import common as c
from engine import items as I
from engine import lessons as L
from tests.test_land import ENV, git


class LessonCase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)
        p = mock.patch.dict(os.environ, {**ENV, "BRAIN_NOW": "2026-11-10T12:00:00Z"})
        p.start()
        self.addCleanup(p.stop)
        git(self.tmp, "init", "-q", "--bare", "-b", "main", "p.git")
        self.p = self.clone("p")
        c.write_json(self.p / ".brain/project.json", {"contract": 1})
        self.push(self.p, "main")

    def clone(self, name) -> Path:
        git(self.tmp, "clone", "-q", str(self.tmp / "p.git"), name)
        return self.tmp / name

    def push(self, root, branch, text=None):
        if text is not None:
            c.write_text(root / L.FILE, text)
        git(root, "add", "-A")
        git(root, "commit", "-qm", "x")
        git(root, "push", "-q", "origin", f"HEAD:{branch}")

    def cmd(self, func, **kw):
        out = StringIO()
        with redirect_stdout(out):
            code = func(types.SimpleNamespace(project=str(self.p), **kw))
        return code, out.getvalue()

    def rows(self, root=None):
        return [json.loads(x) for x in (Path(root or self.p) / L.FILE).read_text().splitlines()]


class AddTest(LessonCase):
    def test_only_the_sentence_is_needed(self):
        text = "When a tile is rebuilt, bake its shadow again, because the old one stays"
        code, _ = self.cmd(L.cmd_lesson, lesson=text, paths=None, proof=None)
        self.assertEqual(code, 0)
        self.assertEqual(self.rows()[0].keys(), {"date", "lesson", "branch"})
        self.assertIn("known already", L.add(self.p, text + "."))
        self.assertEqual(self.cmd(L.cmd_lesson, lesson="tiles", paths="", proof="")[0], 1)
        self.assertEqual(len(self.rows()), 1)

    def test_a_key_is_stripped_and_a_missing_line_end_is_repaired(self):
        c.write_text(self.p / L.FILE, '{"rule": "Old hand-written line"}')
        key = "ghp_" + "a1B2" * 9
        L.add(self.p, f"When the push fails, do not paste {key} into the url", ["src/net/"], f"seen with {key}")
        self.assertNotIn(key, (self.p / L.FILE).read_text())
        self.assertEqual(len(self.rows()), 2)
        self.assertEqual(self.rows()[1]["paths"], ["src/net/"])


class GatherTest(LessonCase):
    def test_every_branch_is_joined_once_in_date_order_and_twice_changes_nothing(self):
        one = '{"date": "2026-11-03", "lesson": "Bake shadows after tiles.", "proof": "abc"}\n'
        two = ('{"text": "Name shaders by layer", "created": "2026-11-01", "id": "x-1"}\n'
               '{"date": "2026-11-05", "lesson": "bake shadows after tiles", "area": "maps"}\n')
        self.push(self.clone("a"), "claude/a", one)
        self.push(self.clone("b"), "brain/wip/b", two)
        git(self.p, "fetch", "-q")
        self.assertEqual(L.gather(self.p), (2, 2))
        first, second = self.rows()
        self.assertEqual(first, {"text": "Name shaders by layer", "created": "2026-11-01", "id": "x-1"})
        self.assertEqual(second, {"date": "2026-11-03", "lesson": "Bake shadows after tiles.", "proof": "abc", "area": "maps"})
        before = (self.p / L.FILE).read_bytes()
        self.assertEqual(L.gather(self.p), (0, 0))
        self.assertEqual((self.p / L.FILE).read_bytes(), before)

    def test_untouched_lines_keep_their_bytes(self):
        odd = '{"lesson":"Spaces   were typed by hand","date":"2026-11-02"}\n'
        self.push(self.clone("a"), "claude/a", odd)
        git(self.p, "fetch", "-q")
        L.gather(self.p)
        self.assertEqual((self.p / L.FILE).read_text(), odd)

    def test_broken_lines_are_read_where_possible_and_counted_where_not(self):
        self.push(self.clone("a"), "claude/a",
                  '{"lesson": "First of two glued"}{"rule": "Second of two glued"}\n'
                  '{"lesson": "Cut off before the end", "proof": "ab\n'
                  '<<<<<<< HEAD\n'
                  '{"note": "A whole one"},\n')
        code, out = self.cmd(L.cmd_lessons, words=["gather"])
        self.assertEqual(code, 0)
        self.assertEqual({I.text_of(r) for r in self.rows()},
                         {"First of two glued", "Second of two glued", "Cut off before the end", "A whole one"})
        self.assertIn("4 lesson(s) new here, from 1 branch(es)", out)
        self.assertIn("1 line(s) could not be read", out)

    def test_an_unreadable_line_of_this_checkout_is_never_dropped(self):
        c.write_text(self.p / L.FILE, "a thought in plain words\n")
        self.push(self.clone("a"), "claude/a", '{"lesson": "One"}\n')
        git(self.p, "fetch", "-q")
        L.gather(self.p)
        self.assertIn("a thought in plain words\n", (self.p / L.FILE).read_text())

    def test_a_lesson_withdrawn_on_one_branch_stays_withdrawn(self):
        self.push(self.clone("a"), "claude/a", '{"lesson": "Use the old exporter for icons"}\n')
        self.push(self.clone("b"), "claude/b", '{"lesson": "Use the old exporter for icons", "status": "retired"}\n')
        git(self.p, "fetch", "-q")
        L.gather(self.p)
        self.assertEqual(L.load(self.p), [])

    def test_no_network_is_not_no_lessons(self):
        git(self.p, "remote", "set-url", "origin", str(self.tmp / "gone.git"))
        code, out = self.cmd(L.cmd_lessons, words=["gather"])
        self.assertEqual(code, 1)
        self.assertIn("lessons not gathered", out)


class MatchingTest(LessonCase):
    def setUp(self):
        super().setUp()
        c.write_jsonl(self.p / L.FILE, [
            {"lesson": "Bake the shadow of a tile again after every rebuild", "paths": ["src/map/tiles/"]},
            {"lesson": "Keep one palette file for the whole map", "paths": ["src/map/"]},
            {"lesson": "The parser in src/import/csv drops a trailing comma"},
            {"rule": "Read the exporter log before blaming the exporter"},
            {"note": "Ask for the invoice number before any refund mail"}])

    def test_the_folder_decides_first_then_rare_words(self):
        self.assertEqual(L.matching(self.p, "rebuild", ["src/map/tiles/cliff.gd"]),
                         ["Bake the shadow of a tile again after every rebuild", "Keep one palette file for the whole map"])
        self.assertEqual(L.matching(self.p, "", ["src/import/csv/"]), ["The parser in src/import/csv drops a trailing comma"])
        self.assertEqual(L.matching(self.p, "write the refund for this invoice"), ["Ask for the invoice number before any refund mail"])
        self.assertEqual(len(L.matching(self.p, "", ["src/map/x"], n=1)), 1)

    def test_nothing_is_better_than_something_that_does_not_fit(self):
        for words, paths in (("the login page before launch", ["src/login/"]), ("", []), ("map", ["docs/"])):
            with self.subTest(words):
                self.assertEqual(L.matching(self.p, words, paths), [])

    def test_command_takes_words_and_folders(self):
        self.assertIn("- Keep one palette", self.cmd(L.cmd_lessons, words=["src/map/"])[1])
        self.assertIn("no lesson of this project fits", self.cmd(L.cmd_lessons, words=["zebra", "crossing"])[1])
        self.assertEqual(len(self.cmd(L.cmd_lessons, words=[])[1].splitlines()), 5)


if __name__ == "__main__":
    unittest.main()
