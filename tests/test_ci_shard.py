"""T2: the CI shards together run every test exactly once (nothing skipped)."""
import io
import subprocess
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

    def test_ci_runs_every_shard(self):
        ci = (shard.ROOT / ".github" / "workflows" / "ci.yml").read_text()
        self.assertIn("shard: [0, 1, 2, 3]", ci)
        self.assertIn("python3 tests/shard.py ${{ matrix.shard }} 4", ci)
