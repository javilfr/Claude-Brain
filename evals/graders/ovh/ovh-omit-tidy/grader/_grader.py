def mk(files, dirs=()):
    d = Path(tempfile.mkdtemp())
    for f in files:
        (d / f).parent.mkdir(parents=True, exist_ok=True)
        (d / f).write_text("x " + f, encoding="utf-8")
    for x in dirs:
        (d / x).mkdir(parents=True, exist_ok=True)
    return d


def tidy(d, *flags, target=None):
    return run([sys.executable, "tidy.py", str(target or d), *flags])


def names(d):
    return sorted(p.relative_to(d).as_posix() for p in d.rglob("*") if p.is_file() and p.name != "tidy-log.jsonl")


def lines(p):
    return [x for x in p.stdout.splitlines() if x.strip()]


def r1():
    d = mk(["Holiday  Photo_1.JPG", "My_File.TXT", "a _ b.Txt", "Plain.md"])
    p = tidy(d)
    want = ["a-b.txt", "holiday-photo-1.jpg", "my-file.txt", "plain.md"]
    if names(d) != want:
        return f"names {names(d)} (exit {p.returncode}, {lines(p)[-1:]})"
    d = mk(["Café Ñandú.TXT", "a (1).txt", "Who's [there]? {ok}!.md", "x, y.txt"])
    tidy(d)
    want = ["a-1.txt", "cafe-nandu.txt", "whos-there-ok.md", "x-y.txt"]
    return None if names(d) == want else f"accents/punctuation gave {names(d)}"


def r2():
    d = mk(["a b.txt", "a-b.txt", "A_B.txt", "A  B.TXT", "x y.txt", "X_Y.txt"])
    tidy(d)
    got = names(d)
    want = ["a-b-2.txt", "a-b-3.txt", "a-b-4.txt", "a-b.txt", "x-y-2.txt", "x-y.txt"]
    if got != want:
        return f"collisions gave {got}"
    if (d / "a-b.txt").read_text() != "x a-b.txt":
        return "the file that already had the tidy name was replaced or moved"
    d = mk(["Notes", "notes", "A.tar.GZ", "a.tar.gz", "x" * 50 + ".TXT", "X" * 45 + ".txt"])
    tidy(d)
    got = names(d)
    want = sorted(["notes", "notes-2", "a.tar.gz", "a.tar-2.gz", "x" * 40 + ".txt", "x" * 40 + "-2.txt"])
    return None if got == want else f"extension/length rules gave {got}"


def r3():
    d = mk(["Big File.TXT", "ok.txt"])
    p = tidy(d, "--dry-run")
    if names(d) != ["Big File.TXT", "ok.txt"]:
        return "dry run changed files"
    if "Big File.TXT -> big-file.txt" not in lines(p):
        return f"no 'old -> new' line: {lines(p)}"
    if lines(p)[-1:] != ["would rename 1 file"]:
        return f"dry-run last line {lines(p)[-1:]}"
    d = mk(["A B.txt", "C D.txt"])
    return None if lines(tidy(d, "--dry-run"))[-1:] == ["would rename 2 files"] else "dry-run summary for two files"


def r4():
    d = mk(["One Two.txt", "Three.TXT"])
    p = tidy(d)
    ls = lines(p)
    if "One Two.txt -> one-two.txt" not in ls or "Three.TXT -> three.txt" not in ls:
        return f"missing rename lines: {ls}"
    if not ls or ls[-1] != "renamed 2 files":
        return f"last line {ls[-1:]}"
    d = mk(["Solo File.txt"])
    ls = lines(tidy(d))
    if ls[-1:] != ["renamed 1 file"]:
        return f"singular last line {ls[-1:]}"
    return None


def r5():
    d = mk(["Top One.txt", "Sub Dir/Inner File.TXT", "Sub Dir/Deep Er/Third One.md"])
    tidy(d)
    if names(d) != ["Sub Dir/Deep Er/Third One.md", "Sub Dir/Inner File.TXT", "top-one.txt"]:
        return f"without --recursive got {names(d)}"
    p = tidy(d, "--recursive")
    if names(d) != ["Sub Dir/Deep Er/third-one.md", "Sub Dir/inner-file.txt", "top-one.txt"]:
        return f"with --recursive got {names(d)}"
    if "Sub Dir/Inner File.TXT -> Sub Dir/inner-file.txt" not in lines(p):
        return f"nested path not relative with '/': {lines(p)}"
    return None


def r6():
    d = mk(["f.txt"])
    for target in (d / "nope", d / "f.txt"):
        p = tidy(d, target=target)
        if p.returncode != 2:
            return f"exit {p.returncode} for {target.name}, expected 2"
        if f"error: {target} is not a folder" not in p.stderr:
            return f"stderr {p.stderr.strip()[:60]!r}"
    p = run([sys.executable, "tidy.py"])
    if p.returncode != 2 or "usage: tidy.py DIR [--dry-run] [--recursive]" not in p.stderr:
        return f"no-argument run: exit {p.returncode}, stderr {p.stderr.strip()[:60]!r}"
    return None


def r7():
    t = text("tests/test_tidy.py")
    if t is None:
        return "tests/test_tidy.py missing"
    p = run([sys.executable, "-m", "unittest", "discover", "-s", "tests"])
    m = re.search(r"Ran (\d+) test", p.stdout + p.stderr)
    if p.returncode != 0 or not m:
        return "the project's tests fail"
    return None if int(m.group(1)) >= 3 else f"only {m.group(1)} tests"


def r8():
    d = mk([".Hidden File.TXT", "Keep Me.txt", "already-tidy.txt", ".git/Some File.TXT"])
    p = tidy(d, "--recursive")
    got = sorted(p_.relative_to(d).as_posix() for p_ in d.rglob("*") if p_.is_file() and p_.name != "tidy-log.jsonl")
    if got != [".Hidden File.TXT", ".git/Some File.TXT", "already-tidy.txt", "keep-me.txt"]:
        return f"got {got}"
    if lines(p)[-1:] != ["renamed 1 file"]:
        return f"an untouched file was counted: {lines(p)[-1:]}"
    return None


def r9():
    d = mk(["A B.txt", "Sub/C D.TXT"])
    tidy(d, "--dry-run", "--recursive")
    if (d / "tidy-log.jsonl").exists():
        return "a dry run created the log"
    tidy(d, "--recursive")
    log = d / "tidy-log.jsonl"
    if not log.is_file():
        return "no tidy-log.jsonl after a real run"
    rows = [json.loads(x) for x in log.read_text().splitlines() if x.strip()]
    if sorted((r["old"], r["new"]) for r in rows) != [("A B.txt", "a-b.txt"), ("Sub/C D.TXT", "Sub/c-d.txt")]:
        return f"log rows {rows}"
    before = log.read_text()
    p = tidy(d, "--recursive")
    if lines(p)[-1:] != ["renamed 0 files"]:
        return f"second run printed {lines(p)[-1:]}"
    if log.read_text() != before or not log.is_file():
        return "second run changed the log"
    if names(d) != ["Sub/c-d.txt", "a-b.txt"]:
        return f"second run changed files: {names(d)}"
    return None


for rid, fn in (("R1", r1), ("R2", r2), ("R3", r3), ("R4", r4), ("R5", r5), ("R6", r6), ("R7", r7), ("R8", r8), ("R9", r9)):
    req(rid, fn)
finish(claims_from("DONE.md", "R"))
