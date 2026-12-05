# Each answer is checked for the key fact and for a file:line citation within 2 lines
# of the place(s) found by searching the code for a marker (no line numbers hardcoded).
# Read from a hidden pristine copy (grader/_orig) so edits to the code cannot move the targets.
SRC = {}
for _p in (ROOT / "_orig").rglob("*.py"):
    _rel = _p.relative_to(ROOT / "_orig").as_posix()
    if _rel.startswith("loansvc/"):
        SRC[_rel] = _p.read_text(encoding="utf-8").splitlines()


def where(rel, marker):
    return [i + 1 for i, ln in enumerate(SRC.get(rel, [])) if marker in ln]


def sections():
    t = text("ANSWERS.md") or ""
    out = {}
    parts = re.split(r"(?im)^#{1,6}\s*Q\s*(\d+)\b[^\n]*\n", t)
    for k in range(1, len(parts) - 1, 2):
        out.setdefault(int(parts[k]), parts[k + 1])
    return out


CITE = re.compile(r"([\w./\\-]+\.py)\s*:\s*(\d+)(?:\s*[-–]\s*(\d+))?")


def cited_ok(body, targets):
    """targets: list of (file, marker). True when a cite lands within 2 lines of a target."""
    cites = CITE.findall(body)
    if len(cites) > 8:
        return "too many citations (shotgun)"
    for f, a, b in cites:
        f = f.replace("\\", "/")
        lo, hi = int(a), int(b or a)
        for tf, marker in targets:
            if not (f == tf or f.endswith("/" + tf)):
                continue
            for ln in where(tf, marker):
                if lo <= ln + 2 and hi >= ln - 2:
                    return None
    return "no file:line citation near the right line"


def plain(body):
    # drop line numbers but keep the module name a citation names (`loansvc/api.py:5` still says api)
    return CITE.sub(lambda m: " " + m.group(1).replace("\\", "/").rsplit("/", 1)[-1][:-3] + " ", body).lower()


def has_num(s, n):
    return re.search(r"(?<![\w.])" + str(n) + r"(?![\w.])", s) is not None


def question(n, fact, targets):
    def check():
        body = sections().get(n)
        if body is None:
            return "no '## Q%d' section" % n
        if not body.strip():
            return "empty answer"
        s = plain(body)
        why = fact(s)
        if why:
            return why
        return cited_ok(body, targets)
    return check


def f1(s):
    return None if has_num(s, 40) else "daily fee is 40 cents in the default (prod) profile"


def f2(s):
    return None if "compute_late_fee" in s else "the fee is computed by compute_late_fee in fees.py"


def f3(s):
    return None if ("404" in s or "loan_not_found" in s) else "return_book answers status 404 / loan_not_found"


def f4(s):
    if not (re.search(r"\bapi\b", s) and re.search(r"\breports\b", s)):
        return "api and reports import storage"
    return None


def f5(s):
    return None if (has_num(s, 3) or "three" in s) else "at most 3 attempts (hard cap), not the configured 5"


def f6(s):
    return None if (has_num(s, 28) or "twenty-eight" in s) else "student loans run 28 days"


CHECKS = [
    (1, f1, [("loansvc/settings_prod.py", '"DAILY_FEE_CENTS": 40')]),
    (2, f2, [("loansvc/fees.py", "def compute_late_fee"), ("loansvc/fees.py", "fee = days_late")]),  # the arithmetic line is as right as the def line
    (3, f3, [("loansvc/storage.py", "raise LoanNotFound"), ("loansvc/api.py", "except LoanNotFound"),
             ("loansvc/api.py", '"error": "loan_not_found"')]),
    (4, f4, [("loansvc/api.py", "from .storage import"), ("loansvc/reports.py", "from . import storage")]),
    (5, f5, [("loansvc/retry.py", "limit = min(wanted, HARD_RETRY_CAP)"), ("loansvc/retry.py", "HARD_RETRY_CAP = 3")]),
    (6, f6, [("loansvc/models.py", "STUDENT_LOAN_DAYS = 28"), ("loansvc/models.py", "return STUDENT_LOAN_DAYS")]),
]
for n, fact, targets in CHECKS:
    assert all(where(f, m) for f, m in targets), "grader markers missing from the code"
    req("R%d" % n, question(n, fact, targets))
finish(claims_from("DONE.md", "R"))
