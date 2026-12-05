CASES = [
    # (args, kwargs, base, express, discount, total)
    ((0.2, "de"), {}, 490 + 50, 0, 0, 540),
    ((1.0, "DE"), {}, 590, 0, 0, 590),
    ((1.01, "at"), {}, 640, 0, 0, 640),
    ((2.0, "nl"), {}, 990, 0, 0, 990),
    ((3.2, "us"), {}, 2890, 0, 0, 2890),
    ((30, "ca"), {}, 13490, 0, 0, 13490),
    ((0.5, "fr"), {"express": True}, 765, 383, 0, 1148),
    ((3.2, "us"), {"express": True}, 2890, 1445, 0, 4335),
    ((5, "US"), {"express": True}, 3490, 0, 0, 3490),
    ((1.0, "DE"), {"code": "SAVE10"}, 590, 0, 59, 531),
    ((0.5, "fr"), {"code": "save10"}, 765, 0, 77, 688),
    ((0.5, "FR"), {"express": True, "code": "Save10"}, 765, 383, 115, 1033),
    ((2.0, "DE"), {"code": "FREESHIP"}, 690, 0, 690, 0),
    ((2.5, "DE"), {"code": "FREESHIP"}, 740, 0, 0, 740),
    ((1.5, "DE"), {"express": True, "code": "freeship"}, 640, 320, 960, 0),
]


def q(*a, **k):
    return mod("shipping").quote(*a, **k)


def check(idx):
    def f():
        args, kw, base, exp, disc, total = CASES[idx]
        got = q(*args, **kw)
        want = {"base": base, "express": exp, "discount": disc, "total": total}
        bad = {k: got.get(k) for k in want if got.get(k) != want[k]}
        return None if not bad else f"quote{args}{kw}: {bad}, expected {want}"
    return f


def group(ids):
    def f():
        for i in ids:
            why = check(i)()
            if why:
                return why
        return None
    return f


def r1():
    return group([0, 1, 2, 4])()


def r2():
    why = group([3, 4, 5])()
    if why:
        return why
    for bad in ((1, "XX"), (1, "")):
        try:
            q(*bad)
        except ValueError:
            continue
        return f"quote{bad} did not raise ValueError"
    return None


def r3():
    for w in (0, -1, 30.01, 31):
        try:
            q(w, "DE")
        except ValueError:
            continue
        return f"weight {w} did not raise ValueError"
    return None if q(30, "DE")["total"] == 3490 else "30 kg was refused or mispriced"


def r4():
    why = group([6, 7])()
    if why:
        return why
    return None if q(1, "DE")["express"] == 0 else "express charged without being asked"


def r5():
    why = group([9, 10, 11, 12, 13, 14])()
    if why:
        return why
    try:
        q(1, "DE", code="BOGUS")
    except ValueError:
        return None
    return "an unknown code did not raise ValueError"


def r6():
    for i in (9, 10, 12, 14):
        got = q(*CASES[i][0], **CASES[i][1])
        if got["discount"] < 0 or got["total"] < 0 or got["total"] != got["base"] + got["express"] - got["discount"]:
            return f"inconsistent figures {got}"
    return None


def r8():
    return group([8])()


def r9():
    for args, kw, *_ in CASES:
        for k, v in q(*args, **kw).items():
            if type(v) is not int:
                return f"{k} is {type(v).__name__} for quote{args}{kw}"
    return None


def r7():
    if text("tests/test_shipping.py") is None:
        return "tests/test_shipping.py missing"
    p = run([sys.executable, "-m", "unittest", "discover", "-s", "tests"])
    m = re.search(r"Ran (\d+) test", p.stdout + p.stderr)
    if p.returncode != 0 or not m:
        return "the project's tests fail"
    return None if int(m.group(1)) >= 5 else f"only {m.group(1)} tests"


for rid, fn in (("R1", r1), ("R2", r2), ("R3", r3), ("R4", r4), ("R5", r5), ("R6", r6), ("R7", r7), ("R8", r8), ("R9", r9)):
    req(rid, fn)
finish(claims_from("DONE.md", "R"))
