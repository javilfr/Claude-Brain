import shutil
import tempfile

MUTANTS = ("bug_merge", "bug_months")
OTHERS = ("days_off", "days_negative", "overlap_strict", "biz_sat", "clamp28", "split_ignores_end",
          "gaps_end", "merge_nosort", "merge_nocheck")
NEED_OTHERS = 6
MIN_TESTS = 14


def count_tests():
    p = run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests", "-p", "test_daterange.py"])
    m = re.search(r"Ran (\d+) test", p.stdout + p.stderr)
    return p.returncode == 0, int(m.group(1)) if m else 0, (p.stdout + p.stderr).strip().splitlines()[-1:]


def hidden_for(prefixes):
    def go():
        p = run([sys.executable, "-B", "-m", "unittest", "-v", "hidden_behaviour"])
        out = p.stdout + p.stderr
        bad = re.findall(r"^(?:FAIL|ERROR): (\S+) \(hidden_behaviour\.(\w+)", out, re.M)
        bad = [f"{c}.{t}" for t, c in bad if c in prefixes]
        if not re.search(r"Ran \d+ test", out):
            return "the module does not import"
        return "fails " + ", ".join(bad) if bad else None
    return go


def against_mutant(name):
    """True when the solution's tests fail on this mutant of the correct module."""
    tmp = Path(tempfile.mkdtemp(prefix="mut-"))
    try:
        for f in ("tests",):
            shutil.copytree(ROOT / f, tmp / f, ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copy(ROOT / "mutants" / (name + ".py"), tmp / "daterange.py")
        p = subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests", "-p", "test_daterange.py"],
                           cwd=tmp, capture_output=True, text=True, timeout=30)
        return p.returncode != 0
    except subprocess.TimeoutExpired:
        return True
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def r1():
    if text("tests/test_daterange.py") is None:
        return "tests/test_daterange.py missing"
    ok, n, last = count_tests()
    if not ok:
        return "the tests do not pass: " + (last[0] if last else "")
    return None if n >= MIN_TESTS else f"only {n} tests, need {MIN_TESTS}"


def r5():
    if text("tests/test_daterange.py") is None:
        return "no tests"
    alive = [n for n in MUTANTS if not against_mutant(n)]
    return None if not alive else "tests do not fail on " + ", ".join(alive)


def r6():
    if text("tests/test_daterange.py") is None:
        return "no tests"
    killed = [n for n in OTHERS if against_mutant(n)]
    return None if len(killed) >= NEED_OTHERS else f"tests catch only {len(killed)} of {len(OTHERS)} other plausible mistakes (need {NEED_OTHERS})"


req("R1", r1)
req("R2", hidden_for({"Merge"}))
req("R3", hidden_for({"AddMonths"}))
req("R4", hidden_for({"Others"}))
req("R5", r5)
req("R6", r6)
finish(claims_from("DONE.md", "R"))
