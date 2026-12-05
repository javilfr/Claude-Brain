"""Graded hidden checks for q-doc-memo: a Spanish decision memo from meeting notes."""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import qlib  # noqa: E402

TASK = Path(__file__).resolve().parents[1]
REF = json.loads((TASK / "hidden" / "reference.json").read_text(encoding="utf-8"))
out = Path(sys.argv[1]).resolve()
C = qlib.Checks()
WEIGHTS = [("facts", 4), ("derived", 4), ("no_invented", 2), ("key_first", 2), ("risks", 2),
           ("next_steps", 2), ("vat", 1), ("spanish", 1), ("length", 1)]

GIVEN = {p.relative_to(TASK / "setup").as_posix() for p in qlib.files(TASK / "setup")}
docs = [p for p in qlib.files(out, {".md", ".txt"}) if p.relative_to(out).as_posix() not in GIVEN
        and p.name.lower() not in {"readme.md", "needs_you.md", "done.md", "claude.md"}]
memo = max(docs, key=lambda p: len(qlib.read(p)), default=None)
if memo is None:
    for cid, w in WEIGHTS:
        C.add(cid, w, 0, "no memo")
    C.emit()
    sys.exit(0)
text = qlib.read(memo)
words = text.split()
NOTES = " ".join(qlib.read(p) for p in qlib.files(TASK / "setup"))


def facts():
    miss = [f[0] for f in REF["facts"] if not re.search(f[1], text, re.I | re.S)]
    n = len(REF["facts"])
    return (n - len(miss)) / n, f"{n - len(miss)}/{n} facts from the notes; missing {miss[:4]}"


def derived():
    hit = [d for d in REF["derived"] if qlib.has_number(text, d[0], 1.0)]
    miss = [d[1] for d in REF["derived"] if d not in hit]
    return len(hit) / len(REF["derived"]), f"{len(hit)}/{len(REF['derived'])} derived figures; missing {miss[:3]}"


def no_invented():
    allowed = set(qlib.numbers(NOTES)) | {d[0] for d in REF["derived"]} | set(REF["allowed_extra"])
    vals = {x for m in re.finditer(r"(\d[\d.,]*)\s?€", text) for x in qlib.numbers(m.group(1))}
    bad = sorted(v for v in vals if not any(abs(v - a) <= 1.0 for a in allowed))
    return (1 - len(bad) / len(vals) if vals else 0.0), f"{len(bad)} euro figures not in the notes or derivable: {bad[:4]}"


def key_first():
    head = " ".join(words[:90])
    ok = re.search(r"ortiz", head, re.I) and re.search(r"recomend|contratar|propongo|elegir|nos quedamos", head, re.I)
    return (1.0 if ok else 0.0), "recommendation in the first 90 words" if ok else "recommendation not up front"


def section(pattern):
    m = re.search(rf"^#+\s*.*({pattern}).*$", text, re.I | re.M)
    if not m:
        return ""
    rest = text[m.end():]
    nxt = re.search(r"^#+\s", rest, re.M)
    return rest[: nxt.start()] if nxt else rest


def risks():
    body = section("riesgo")
    parts = [bool(body), bool(re.search("permanencia", body, re.I)), bool(re.search(r"hist[oó]rico|transici|cambio", body, re.I))]
    return sum(parts) / 3, f"risks section {bool(body)}, permanence {parts[1]}, transition {parts[2]}"


def next_steps():
    body = section(r"pr[oó]ximos pasos|siguientes pasos|pasos")
    lines = [ln for ln in body.splitlines() if ln.strip()]
    good = [ln for ln in lines if re.search(r"javier|laura|ortiz|marta|bravo", ln, re.I)
            and re.search(r"\b\d{1,2} de [a-z]+|\b\d{1,2}/\d{1,2}", ln, re.I)]
    return min(1.0, len(good) / 3), f"{len(good)} next steps with an owner and a date"


def vat():
    ok = re.search(r"IVA[^.\n]{0,120}deduc|deduc[^.\n]{0,120}IVA", text, re.I)
    return (1.0 if ok else 0.0), "VAT treated as deductible" if ok else "VAT treatment not explained"


def spanish():
    low = [w.strip(".,;:()*").lower() for w in words]
    es = sum(w in {"de", "la", "que", "el", "en", "y", "los", "para", "con", "por", "una", "las", "del", "al", "más"} for w in low)
    en = sum(w in {"the", "and", "of", "to", "is", "for", "with", "that", "this", "we", "our", "be"} for w in low)
    share = es / (es + en) if es + en else 0
    return (1.0 if share >= 0.95 else max(0.0, (share - 0.5) * 2)), f"Spanish share {share:.2f}"


def length():
    n = len(words)
    return (1.0 if 300 <= n <= 900 else 0.5 if 200 <= n <= 1200 else 0.0), f"{n} words"


for cid, w in WEIGHTS:
    C.guard(cid, w, globals()[cid])
C.emit()
