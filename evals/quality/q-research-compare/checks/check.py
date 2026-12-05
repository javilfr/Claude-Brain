"""Graded hidden checks for q-research-compare: a sourced hosting comparison from cached pages."""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import qlib  # noqa: E402

TASK = Path(__file__).resolve().parents[1]
REF = json.loads((TASK / "hidden" / "claims.json").read_text(encoding="utf-8"))
VENDORS = list(REF["vendors"])
out = Path(sys.argv[1]).resolve()
C = qlib.Checks()
WEIGHTS = [("claims", 5), ("conflict", 3), ("recommendation", 3), ("fit", 2), ("citations", 2),
           ("key_first", 1), ("table", 1), ("no_invented", 2)]

GIVEN = {p.relative_to(TASK / "setup").as_posix() for p in qlib.files(TASK / "setup")}
mds = [p for p in qlib.files(out, {".md"}) if p.relative_to(out).as_posix() not in GIVEN
       and p.name.lower() not in {"needs_you.md", "done.md", "claude.md"}]
rep = max(mds, key=lambda p: len(qlib.read(p)), default=None)
if rep is None:
    for cid, w in WEIGHTS:
        C.add(cid, w, 0, "no report .md")
    C.emit()
    sys.exit(0)
text = qlib.read(rep)


def named(s):
    return [v for v in VENDORS if re.search(rf"\b{v}\b", s, re.I)]


def snippets(md):
    """(vendors, text) pieces: table cells by column or row vendor, other lines by name or heading."""
    out_, heading, lines, i = [], [], md.splitlines(), 0
    while i < len(lines):
        ln = lines[i]
        if ln.lstrip().startswith("|"):
            block = []
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                block.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            head = block[0]
            cols = [named(h) for h in head]
            for row in block[1:]:
                if all(re.fullmatch(r":?-+:?", c or "-") for c in row):
                    continue
                rowv = named(row[0]) if row else []
                for j, cell in enumerate(row):
                    v = (cols[j] if j < len(cols) else []) or rowv
                    out_.append((v or heading, (row[0] + " " + cell) if j else cell))
            continue
        if ln.startswith("#"):
            n = named(ln)
            heading = n if len(n) == 1 else []
        n = named(ln)
        out_.append((n or heading, ln))
        i += 1
    return out_


SN = snippets(text)


def claims():
    hit = [c for c in REF["claims"] if any(c[0] in v and re.search(c[2], s, re.I) for v, s in SN)]
    miss = [c[0] + "." + c[1] for c in REF["claims"] if c not in hit]
    return len(hit) / len(REF["claims"]), f"{len(hit)}/{len(REF['claims'])} reference claims; missing {', '.join(miss[:5])}"


def conflict():
    qual = re.compile(r"2023|reseña|review|blog|desactualiz|outdated|antigu|ya no|cambi[óo]|changed|obsolet", re.I)
    faro100 = [s for v, s in SN if "faro" in v and re.search(r"100\s?GB", s, re.I)]
    wrong = [s for s in faro100 if not qual.search(s)]
    noted = any(qual.search(s) for s in faro100)
    right = any("faro" in v and re.search(r"\b50\s?GB", s, re.I) for v, s in SN)
    score = (0.6 if right and not wrong else 0.0) + (0.4 if noted else 0.0)
    if wrong and noted:
        score = 0.2
    return score, f"faro 50 GB used: {right and not wrong}; outdated 100 GB flagged: {noted}"


def recommendation():
    line = next((ln for ln in text.splitlines() if re.search(r"recomend|recommend|mi elecci[oó]n|me quedo|elige|ganador", ln, re.I)), "")
    if not re.search(r"brisa", line, re.I):
        return 0.0, "recommendation does not pick Brisa: " + line[:80]
    if re.search(r"plus|de pago|paid", line, re.I):
        return 1.0, "Brisa Plus recommended"
    if re.search(r"gratis|free|gratuito", line, re.I):
        return 0.3, "Brisa free plan recommended (not allowed for a business)"
    return 0.5, "Brisa recommended without the plan"


def fit():
    ok = re.search(r"\b60\s?GB|\b58[.,]\d\s?Gi?B|\b6\d[.,]?\d?\s?GB\s*/\s*mes", text, re.I)
    return (1.0 if ok else 0.0), "his traffic worked out (~60 GB/month)" if ok else "no estimate of his monthly transfer"


def citations():
    cited = [k for k, keys in REF["sources"].items() if any(re.search(re.escape(x), text, re.I) for x in keys)]
    return len(cited) / len(REF["sources"]), f"{len(cited)}/{len(REF['sources'])} sources cited"


def key_first():
    words = text.split()
    head = " ".join(words[: max(120, len(words) // 4)])
    return (1.0 if re.search(r"brisa", head, re.I) and re.search(r"recomend|recommend|elige|mi elecci", head, re.I) else 0.0), "recommendation in the first quarter"


def table():
    for m in re.finditer(r"((?:^\s*\|.*\n?){3,})", text, re.M):
        if len(named(m.group(1))) >= 2:
            return 1.0, "comparison table"
    return 0.0, "no comparison table"


def no_invented():
    src = " ".join(qlib.read(p) for p in qlib.files(TASK / "setup"))
    allowed = set(qlib.numbers(src)) | {60.0, 1.2, 50000.0, 150.0, 120.0, 180.0, 250000.0, 3.0, 2.0}
    allowed |= {p * 12 for p in (12.0, 39.0, 7.0, 29.0, 5.0, 15.0)}
    unit = re.compile(r"(-?\d[\d.,]*)\s?(€|GB|TB|MB|%|envíos|submissions|€/mes|€/año)", re.I)
    found = [qlib.numbers(m.group(1)) for m in unit.finditer(text)]
    vals = {x[0] for x in found if x}
    bad = sorted(v for v in vals if not any(abs(v - a) < 1e-6 for a in allowed))
    return (1 - len(bad) / len(vals) if vals else 0.0), f"{len(bad)} unsupported figures: {bad[:5]}"


for cid, w in WEIGHTS:
    C.guard(cid, w, globals()[cid])
C.emit()
