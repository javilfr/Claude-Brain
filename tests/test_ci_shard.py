"""T2: the CI shards together run every test exactly once (nothing skipped)."""
import unittest

from tests import shard


class ShardTest(unittest.TestCase):
    def test_shards_partition_the_whole_suite(self):
        ids = [t.id() for t in shard.flatten(unittest.defaultTestLoader.discover(str(shard.ROOT / "tests"),
                                                                             top_level_dir=str(shard.ROOT)))]
        for n in (1, 4):
            got = [t.id() for s in shard.assign(list(shard.flatten(unittest.defaultTestLoader.discover(
                str(shard.ROOT / "tests"), top_level_dir=str(shard.ROOT)))), n) for t in s]
            self.assertEqual(sorted(got), sorted(ids))

    def test_ci_runs_every_shard(self):
        ci = (shard.ROOT / ".github" / "workflows" / "ci.yml").read_text()
        self.assertIn("shard: [0, 1, 2, 3]", ci)
        self.assertIn("python3 tests/shard.py ${{ matrix.shard }} 4", ci)
