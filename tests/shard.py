"""Run one CI shard of the test suite: ``python3 tests/shard.py <i> <n>``.

Every test id from ``unittest discover -s tests -t .`` lands in exactly one of
the ``n`` shards, so the shards together run the whole suite (nothing is
skipped). Known slow tests carry a weight (seconds, measured locally on
5 Dec 2026) and are placed first, greedily on the lightest shard; the rest
are weighted 1 second each. ``--list`` prints the shard's ids instead.

The tests of the exam kit (``evals/``: tasks, graders, reference solutions) take
more than half of the time and depend on nothing a chat reads. So each of them
that passed is noted with a fingerprint of every file it could depend on, in the
repository's own ``.git`` folder, and is not run again while that fingerprint is
the same: a release that changes only texts, picture tools or records takes
minutes. ``--exam`` runs these tests alone, ``--all`` runs them in any case. Any
change to code, a task or a test runs them again, and a fresh clone (GitHub's
run) has no notes and runs everything.

How long each test took is noted too, and the next version is divided by it. All
parts of one version divide alike, whenever each of them starts: the release
repeats only a red part, and a test that had moved from it into a part already
green would never run again.

What the tests write lies in a folder of the part's own, which goes with it. They
leave hundreds of folders behind; after a day of checks on one machine there were
20,000, and a test that looks around its own folder took forty times as long.
"""
import contextlib
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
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


EXAM_KIT = ("test_evals", "test_overnight_hard", "test_long_projects", "test_quality_tasks", "test_overnight_tasks", "test_ovu_regrade")
THEIR_HELPERS = ("test_whole", "test_ovu")  # modules they import
# What these tests never open (they pass in a copy without it): a change here cannot turn one of them red.
NOT_READ = (".claude/", ".claude-plugin/", ".github/", "contract/template/", "docs/", "hr/", "kits/", "learning/", "memory/", "method/", "owner/",
            "playbooks/", "stats/", "evals/runs/", "evals/uses/", "CLAUDE.md", "OWNER_GUIDE.md", "README.md", "VERSION.json")


def fingerprint(root: Path = ROOT) -> str:
    """One hash over the names and contents of every file the exam kit's tests could depend on; "" outside a repository."""
    r = subprocess.run(["git", "-C", str(root), "ls-files", "-coz", "--exclude-standard"], capture_output=True)
    if r.returncode:
        return ""
    h = hashlib.sha256(f"{sys.version_info[:2]}".encode())
    for name in sorted(set(r.stdout.decode(errors="surrogateescape").split("\0")) - {""}):
        if name.startswith(NOT_READ) or not (root / name).is_file():
            continue
        if name.startswith("tests/test_") and Path(name).stem not in EXAM_KIT + THEIR_HELPERS:
            continue
        h.update(name.encode(errors="surrogateescape") + b"\0" + hashlib.sha256((root / name).read_bytes()).digest())
    return h.hexdigest()[:24]


def notes(root: Path = ROOT) -> Path | None:
    r = subprocess.run(["git", "-C", str(root), "rev-parse", "--path-format=absolute", "--git-common-dir"], capture_output=True, text=True)
    return Path(r.stdout.strip()) / "brain-exam-green" if r.returncode == 0 and r.stdout.strip() else None


def is_exam(test_id: str) -> bool:
    return any(test_id.startswith(f"tests.{m}.") for m in EXAM_KIT)


def green_before(mark: str, root: Path = ROOT) -> set[str]:
    """The exam kit's tests that passed on exactly these files."""
    f = (notes(root) or Path("/nonexistent")) / mark
    return set(f.read_text().split()) if mark and f.is_file() else set()


def note_green(mark: str, ids: list[str], root: Path = ROOT) -> None:
    folder = notes(root)
    if not mark or not ids or folder is None:
        return
    folder.mkdir(exist_ok=True)
    for old in folder.iterdir():  # only the newest state is of use
        if old.name != mark:
            old.unlink(missing_ok=True)
    with open(folder / mark, "a") as f:
        f.write("".join(i + "\n" for i in ids))


class Passed(unittest.TextTestResult):
    """Keeps the ids of what really ran to its end and passed: not what was skipped, nor what a broken setUp never started."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.passed: list[str] = []
        self.seconds: dict[str, float] = {}

    def startTest(self, test):
        self._began = time.monotonic()
        super().startTest(test)

    def stopTest(self, test):
        super().stopTest(test)
        self.seconds[test.id()] = round(time.monotonic() - self._began, 2)

    def addSuccess(self, test):
        super().addSuccess(test)
        self.passed.append(test.id())


def flatten(suite):
    for t in suite:
        if isinstance(t, unittest.TestSuite):
            yield from flatten(t)
        else:
            yield t


def times(root: Path = ROOT) -> Path | None:
    folder = notes(root)
    return folder and folder.with_name("brain-test-times")


def measured(root: Path = ROOT) -> dict[str, float]:
    """Seconds each test took the last time it ran on this machine; {} in a fresh clone."""
    try:
        rows = json.loads(((times(root) or Path("/nonexistent")) / "seconds.json").read_text())
        return {str(k): float(v) for k, v in rows.items()}
    except (OSError, ValueError, AttributeError, TypeError):
        return {}


def note_seconds(seconds: dict[str, float], root: Path = ROOT) -> None:
    folder = times(root)
    if folder is None or not seconds:
        return
    folder.mkdir(exist_ok=True)
    new = folder / f"new.{os.getpid()}"
    new.write_text(json.dumps({**measured(root), **seconds}))
    new.replace(folder / "seconds.json")


def division(n: int, root: Path = ROOT) -> tuple[set[str], dict[str, float]]:
    """(tests left out from the start, seconds each took): what the first part on this code found, for all of its parts.
    The code is named as the release names what it has proved."""
    from engine import gate
    folder, code = times(root), gate.work_id(root, gate.folder_tree(root) or "HEAD")
    if folder is None or not code:
        return set(), {}
    plan = folder / f"{code}.{n}.json"
    if not plan.exists():
        folder.mkdir(exist_ok=True)
        for old in folder.glob("*.*.json"):
            if time.time() - old.stat().st_mtime > 7 * 24 * 3600:
                old.unlink(missing_ok=True)
        new = folder / f"new.{os.getpid()}"
        new.write_text(json.dumps([sorted(green_before(fingerprint(root), root)), measured(root)]))
        try:
            os.link(new, plan)  # whole or not at all; who comes second reads what stands there
        except FileExistsError:
            pass
        finally:
            new.unlink()
    left, took = json.loads(plan.read_text())
    return set(left), took


def weights(ids: list[str], took: dict[str, float] | None = None) -> dict[str, float]:
    if took:  # a test it has never seen counts as the average one
        usual = sum(took.values()) / len(took)
        return {i: took.get(i, usual) for i in ids}
    out = {i: float(WEIGHTS[i]) for i in ids if i in WEIGHTS}
    for mod, total in WEIGHTS.items():
        if mod.count(".") != 1:
            continue
        rest = [i for i in ids if i.startswith(mod + ".") and i not in out]
        left = total - sum(v for k, v in out.items() if k.startswith(mod + "."))
        for i in rest:
            out[i] = max(left, 0) / len(rest)
    return {i: out.get(i, 1.0) for i in ids}


def assign(tests, n: int, took: dict[str, float] | None = None) -> list[list]:
    shards, load = [[] for _ in range(n)], [0.0] * n
    w = weights([t.id() for t in tests], took)
    weight = w.__getitem__
    for t in sorted(tests, key=lambda t: (-weight(t.id()), t.id())):
        i = min(range(n), key=lambda k: (load[k], k))
        shards[i].append(t)
        load[i] += weight(t.id())
    return shards


@contextlib.contextmanager
def own_temporary_folder():
    """Everything this process and the programs it starts put aside lands here and is gone afterwards."""
    before = os.environ.get("TMPDIR")
    with tempfile.TemporaryDirectory(prefix="brain-tests-", ignore_cleanup_errors=True) as folder:
        os.environ["TMPDIR"], tempfile.tempdir = folder, None
        try:
            yield Path(folder)
        finally:
            tempfile.tempdir = None
            os.environ.pop("TMPDIR") if before is None else os.environ.update(TMPDIR=before)


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    listing, every, exam = "--list" in argv, "--all" in argv, "--exam" in argv
    argv = [a for a in argv if not a.startswith("--")]
    i, n = int(argv[0]), int(argv[1])
    sys.path.insert(0, str(ROOT))
    tests = list(flatten(unittest.defaultTestLoader.discover(str(ROOT / "tests"), top_level_dir=str(ROOT))))
    mark = "" if listing or every or os.environ.get("CI") else fingerprint()
    if exam:
        tests = [t for t in tests if is_exam(t.id())]
    left, took = division(n) if mark else (set(), {})
    mine = assign([t for t in tests if t.id() not in left], n, took)[i]
    done = green_before(mark)
    mine = [t for t in mine if t.id() not in done]
    if done and i == 0:
        print(f"not run again: {len(done)} tests of the exam kit, green on exactly these files before (`--all` runs them)")
    if listing:
        print("\n".join(t.id() for t in mine))
        return 0
    print(f"shard {i}/{n}: {len(mine)} of {len(tests)} tests")
    with own_temporary_folder():
        result = unittest.TextTestRunner(verbosity=1, resultclass=Passed).run(unittest.TestSuite(mine))
    if not os.environ.get("CI"):
        note_seconds(result.seconds)
    if mark and fingerprint() == mark:  # nothing changed while they ran
        note_green(mark, [i for i in result.passed if is_exam(i)])
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
