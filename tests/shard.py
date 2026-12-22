"""Run one CI shard of the test suite: ``python3 tests/shard.py <i> <n>``.

Every test id from ``unittest discover -s tests -t .`` lands in exactly one of
the ``n`` shards, so the shards together run the whole suite (nothing is
skipped). Known slow tests carry a weight (seconds, measured locally on
5 Dec 2026) and are placed first, greedily on the lightest shard; the rest
are weighted 1 second each. ``--list`` prints the shard's ids instead.
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Slow test ids -> seconds. A module's figure is its whole run time, shared
# evenly by its tests; a method's figure is its own time and is taken out of
# its module's share. Unlisted tests weigh 1 second.
WEIGHTS = {
    "tests.test_evals": 626,
    "tests.test_overnight_hard": 415,
    "tests.test_long_projects": 179,
    "tests.test_owner_fit": 29,
    "tests.test_mlearn": 15,
    "tests.test_fleet": 60,
    "tests.test_release": 60,
    "tests.test_look": 30,
    "tests.test_land": 15,
    "tests.test_chats": 15,
    "tests.test_overnight_hard.Shipped.test_audit_ovh_vis_form": 110,
    "tests.test_overnight_hard.Shipped.test_audit_ovh_loss_split": 90,
    "tests.test_overnight_hard.Shipped.test_audit_ovh_cont_split": 90,
    "tests.test_overnight_hard.Shipped.test_audit_ovh_vis_pwa": 45,
    "tests.test_quality_tasks.Ladders.test_ladder_q_app_game": 50,
    "tests.test_quality_tasks.Ladders.test_ladder_q_app_habit": 12,
}


def flatten(suite):
    for t in suite:
        if isinstance(t, unittest.TestSuite):
            yield from flatten(t)
        else:
            yield t


def weights(ids: list[str]) -> dict[str, float]:
    out = {i: float(WEIGHTS[i]) for i in ids if i in WEIGHTS}
    for mod, total in WEIGHTS.items():
        if mod.count(".") != 1:
            continue
        rest = [i for i in ids if i.startswith(mod + ".") and i not in out]
        left = total - sum(v for k, v in out.items() if k.startswith(mod + "."))
        for i in rest:
            out[i] = max(left, 0) / len(rest)
    return {i: out.get(i, 1.0) for i in ids}


def assign(tests, n: int) -> list[list]:
    shards, load = [[] for _ in range(n)], [0.0] * n
    w = weights([t.id() for t in tests])
    weight = w.__getitem__
    for t in sorted(tests, key=lambda t: (-weight(t.id()), t.id())):
        i = min(range(n), key=lambda k: (load[k], k))
        shards[i].append(t)
        load[i] += weight(t.id())
    return shards


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    listing = "--list" in argv
    argv = [a for a in argv if a != "--list"]
    i, n = int(argv[0]), int(argv[1])
    sys.path.insert(0, str(ROOT))
    tests = list(flatten(unittest.defaultTestLoader.discover(str(ROOT / "tests"), top_level_dir=str(ROOT))))
    mine = assign(tests, n)[i]
    if listing:
        print("\n".join(t.id() for t in mine))
        return 0
    print(f"shard {i}/{n}: {len(mine)} of {len(tests)} tests")
    ok = unittest.TextTestRunner(verbosity=1).run(unittest.TestSuite(mine)).wasSuccessful()
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
