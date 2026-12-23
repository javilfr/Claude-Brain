"""T2: the CI shards together run every test exactly once (nothing skipped)."""
import io
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests import shard


class ShardTest(unittest.TestCase):
    def test_shards_partition_the_whole_suite(self):
        ids = [t.id() for t in shard.flatten(unittest.defaultTestLoader.discover(str(shard.ROOT / "tests"),
                                                                             top_level_dir=str(shard.ROOT)))]
        for n in (1, 4):
            got = [t.id() for s in shard.assign(list(shard.flatten(unittest.defaultTestLoader.discover(
                str(shard.ROOT / "tests"), top_level_dir=str(shard.ROOT)))), n) for t in s]
            self.assertEqual(sorted(got), sorted(ids))

    def test_an_exam_test_is_left_out_only_while_nothing_it_could_read_changed(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            git = lambda *a: subprocess.run(["git", "-C", d, "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True, capture_output=True)
            git("init", "-q")
            for name in ("evals/task.json", "engine/core.py", "docs/note.md", "kits/look/tool.js", "tests/test_look.py", "tests/test_evals.py"):
                (root / name).parent.mkdir(parents=True, exist_ok=True)
                (root / name).write_text("one")
            git("add", "-A"); git("commit", "-qm", "x")
            mark = shard.fingerprint(root)
            shard.note_green(mark, ["tests.test_evals.A.test_a"], root)
            self.assertEqual(shard.green_before(shard.fingerprint(root), root), {"tests.test_evals.A.test_a"})
            for name in ("docs/note.md", "kits/look/tool.js", "tests/test_look.py"):
                (root / name).write_text("two")
            self.assertEqual(shard.fingerprint(root), mark, "texts and picture tools are nothing the exam kit reads")
            for change in (lambda: (root / "engine/core.py").write_text("two"), lambda: (root / "tests/test_evals.py").write_text("two"), lambda: (root / "evals/new.json").write_text("new"),
                           lambda: (root / "evals/task.json").unlink()):
                before = shard.fingerprint(root)
                change()
                self.assertNotEqual(shard.fingerprint(root), before)
                self.assertEqual(shard.green_before(shard.fingerprint(root), root), set())
        self.assertEqual(shard.fingerprint(Path("/")), "", "outside a repository nothing is ever left out")
        self.assertTrue(shard.is_exam("tests.test_evals.A.test_a") and not shard.is_exam("tests.test_release.A.test_a"))

    def test_only_what_ran_and_passed_is_noted(self):
        class Broken(unittest.TestCase):
            @classmethod
            def setUpClass(cls):
                raise RuntimeError("never starts")

            def test_never_started(self):
                pass

        class Mixed(unittest.TestCase):
            def test_good(self):
                pass

            def test_bad(self):
                self.fail("no")

            def test_part(self):
                with self.subTest(i=1):
                    self.fail("no")

            @unittest.skip("not here")
            def test_left(self):
                pass

        load = unittest.defaultTestLoader.loadTestsFromTestCase
        r = unittest.TextTestRunner(stream=io.StringIO(), resultclass=shard.Passed).run(unittest.TestSuite([load(Broken), load(Mixed)]))
        self.assertEqual([i.rsplit(".", 1)[1] for i in r.passed], ["test_good"])

    def test_the_work_is_divided_by_what_each_test_took(self):
        class Four(unittest.TestCase):
            def test_a(self): pass
            def test_b(self): pass
            def test_c(self): pass
            def test_new(self): pass

        tests = list(shard.flatten(unittest.defaultTestLoader.loadTestsFromTestCase(Four)))
        ids = {t.id().rsplit("_", 1)[1]: t.id() for t in tests}
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self.assertEqual(shard.measured(root), {}, "no repository, no notes")
            subprocess.run(["git", "init", "-q", d], check=True)
            shard.note_seconds({ids["a"]: 90, ids["b"]: 1}, root)
            shard.note_seconds({ids["b"]: 40, ids["c"]: 50}, root)
            took = shard.measured(root)
            self.assertEqual(took, {ids["a"]: 90, ids["b"]: 40, ids["c"]: 50})
            (shard.times(root) / "seconds.json").write_text("[broken")
            self.assertEqual(shard.measured(root), {})
        parts = shard.assign(tests, 2, took)
        self.assertEqual(sorted(t.id() for p in parts for t in p), sorted(ids.values()))
        self.assertEqual({frozenset(t.id() for t in p) for p in parts}, {frozenset({ids["a"], ids["b"]}), frozenset({ids["c"], ids["new"]})})

    def test_a_red_part_repeated_on_the_same_code_runs_what_was_red(self):
        # A release repeats only the part that was red. When the second run divided anew (what was green is left out,
        # and each test has a measured time by then), the red test could lie in a part that nobody ran again.
        module = "import os, unittest\n\n\nclass {0}(unittest.TestCase):\n" + "".join(
            f"    def test_{k}(self):\n        open(os.environ['RAN'], 'a').write('{{0}}.{k} ')\n        self.assertNotEqual(os.environ.get('RED'), '{{0}}.{k}')\n\n" for k in "abcdefg")
        with tempfile.TemporaryDirectory() as d:
            root, ran = Path(d) / "copy", Path(d) / "ran.txt"
            shutil.copytree(shard.ROOT / "engine", root / "engine", ignore=shutil.ignore_patterns("__pycache__"))
            (root / "tests").mkdir()
            (root / "tests/__init__.py").write_text("")
            (root / ".gitignore").write_text("__pycache__/\n")
            shutil.copy(shard.ROOT / "tests/shard.py", root / "tests/shard.py")
            (root / "tests/test_evals.py").write_text(module.format("Exam"))
            (root / "tests/test_other.py").write_text(module.format("Other"))
            git = lambda *a: subprocess.run(["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True, capture_output=True)
            git("init", "-q"); git("add", "-A"); git("commit", "-qm", "x")
            env = {k: v for k, v in os.environ.items() if k != "CI"} | {"RAN": str(ran)}

            def part(i, red=""):
                ran.write_text("")
                r = subprocess.run([sys.executable, str(root / "tests/shard.py"), str(i), "3"], env={**env, "RED": red}, capture_output=True, text=True)
                return r.returncode, set(ran.read_text().split())

            every = {f"{c}.{k}" for c in ("Exam", "Other") for k in "abcdefg"}
            for red in ("Other.c", "Exam.f"):
                first = [part(i, red) for i in range(3)]       # one after the other: the strictest order
                self.assertEqual(sorted(x for _, got in first for x in got), sorted(every), "each test in exactly one part")
                self.assertEqual(sum(code for code, _ in first), 1)
                at = next(i for i, (code, _) in enumerate(first) if code)
                code, again = part(at)
                self.assertEqual((code, red in again), (0, True), again)
                self.assertLessEqual(again, first[at][1])
                (root / "engine/new.py").write_text(red)       # other code: everything runs again
                git("add", "-A"); git("commit", "-qm", "y")
            (root / "note.md").write_text("only a text")
            (root / "docs").mkdir(); (root / "docs/note.md").write_text("only a text")
            [part(i) for i in range(3)]
            (root / "docs/note.md").write_text("another text")
            self.assertEqual(sorted(x for i in range(3) for x in part(i)[1]), sorted(x for x in every if x.startswith("Other")), "the exam kit was green on these files")

    def test_a_part_leaves_no_folder_behind(self):
        # A day of checks on one machine had left 20,000 folders beside the copies the tests make; a hook that looks around its own folder timed out there.
        with tempfile.TemporaryDirectory() as d:
            root, tmp = Path(d) / "copy", Path(d) / "tmp"
            shutil.copytree(shard.ROOT / "engine", root / "engine", ignore=shutil.ignore_patterns("__pycache__"))
            (root / "tests").mkdir(), tmp.mkdir()
            (root / "tests/__init__.py").write_text("")
            shutil.copy(shard.ROOT / "tests/shard.py", root / "tests/shard.py")
            (root / "tests/test_other.py").write_text(
                "import subprocess, sys, tempfile, unittest\nfrom pathlib import Path\n\n\nclass Other(unittest.TestCase):\n    def test_leaves(self):\n"
                "        (Path(tempfile.mkdtemp()) / 'full.txt').write_text('x')\n"
                "        subprocess.run([sys.executable, '-c', 'import tempfile; tempfile.mkdtemp()'], check=True)\n"
                "        self.assertEqual(len(list(Path(tempfile.gettempdir()).iterdir())), 2, 'an empty folder at the start, and the child writes there too')\n")
            r = subprocess.run([sys.executable, str(root / "tests/shard.py"), "0", "1"], env={**os.environ, "TMPDIR": str(tmp)}, capture_output=True, text=True)
            self.assertEqual((r.returncode, sorted(tmp.iterdir())), (0, []), r.stderr)
        before = (os.environ.get("TMPDIR"), tempfile.gettempdir())
        with shard.own_temporary_folder() as own:
            self.assertEqual((os.environ["TMPDIR"], tempfile.gettempdir()), (str(own), str(own)))
        self.assertEqual((os.environ.get("TMPDIR"), tempfile.gettempdir(), own.exists()), (*before, False))

    def test_ci_runs_every_shard(self):
        ci = (shard.ROOT / ".github" / "workflows" / "ci.yml").read_text()
        self.assertIn("shard: [0, 1, 2, 3]", ci)
        self.assertIn("python3 tests/shard.py ${{ matrix.shard }} 4", ci)
