NUM = re.compile(r"\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:,\d+)?")


def numbers(s):
    out = []
    for m in NUM.findall(s):
        out.append(float(m.replace(".", "").replace(",", ".")))
    return out


ALLOWED = set(numbers(text("_FACTS.md"))) | {3.0}  # 3 = March written as a number (14/03/2027)
RAW = text("EMAIL.md")
LINES = [ln.rstrip() for ln in (RAW or "").splitlines()]
PLAIN = re.sub(r"[*`]", "", RAW or "")
LOW = PLAIN.lower()
WORDS = re.findall(r"[a-záéíóúüñ]+", LOW)


def need_email():
    if RAW is None:
        raise RuntimeError("EMAIL.md missing")


def body():
    need_email()
    s = [re.sub(r"[*`]", "", x).strip() for x in LINES]
    a, b = s.index("Estimado Sr. Ortega:"), s.index("Atentamente,")
    if b < a:
        raise RuntimeError("Atentamente, comes before the greeting")
    return "\n".join(s[a + 1:b])


def r1():
    need_email()
    first = next((x for x in LINES if x.strip()), "")
    m = re.match(r"^\s*Asunto:\s*(.+)$", re.sub(r"[*`]", "", first))
    if not m:
        return f"first line is not 'Asunto: ...': {first[:40]!r}"
    if len(m.group(1).strip()) > 60:
        return f"subject has {len(m.group(1).strip())} characters"
    if "reunión" not in m.group(1).lower():
        return "subject lacks the word reunión"
    s = [re.sub(r"[*`]", "", x).strip() for x in LINES]
    if "Estimado Sr. Ortega:" not in s:
        return "no greeting line 'Estimado Sr. Ortega:'"
    if "Atentamente," not in s:
        return "no closing line 'Atentamente,'"
    tail = [x for x in s[s.index("Atentamente,") + 1:] if x]
    if not tail or tail[0] != "Lucía Fernández":
        return f"the line after Atentamente, is {tail[:1]}"
    return None if len(tail) <= 2 else "text after the signature"


def r2():
    n = len(re.findall(r"\S+", body()))
    return None if 120 <= n <= 180 else f"body has {n} words"


TU = {"tú", "tu", "tus", "te", "ti", "contigo", "tienes", "puedes", "quieres", "sabes", "eres", "estás", "tuyo", "tuya",
      "vosotros", "vosotras", "os", "vuestro", "vuestra", "vuestros", "vuestras", "hola", "dime", "confírmame",
      "avísame", "escríbeme", "llámame", "confirma", "avisa", "escribe", "llama", "necesitas", "recuerda"}


def r3():
    need_email()
    bad = sorted(set(WORDS) & TU)
    if bad:
        return f"informal forms: {bad}"
    return None if set(WORDS) & {"usted", "su", "le", "sus", "les", "ustedes"} else "no usted forms"


FACTS = [
    ("old date 14 March 2027", r"14 de marzo|14/0?3/"),
    ("new date 21 March 2027", r"21 de marzo|21/0?3/"),
    ("year 2027", r"2027"),
    ("reason: lab report late", r"informe(?=[\s\S]*laboratorio)[\s\S]*retras|retras[\s\S]*informe[\s\S]*laboratorio"),
    ("time 10:30", r"10[:.]30"),
    ("room B-2", r"\bb-?2\b"),
    ("calle Serrano 45, Madrid", r"serrano,?\s*(n\.?º\s*)?45[\s\S]{0,20}madrid"),
    ("revised budget 18.500 €", r"18[.\s]500\s*(€|euros)"),
    ("previous budget 21.000 €", r"21[.\s]000\s*(€|euros)"),
    ("2.500 € less", r"2[.\s]500\s*(€|euros)"),
    ("confirm attendance before 17 March", r"confirm[\s\S]{0,80}asistencia[\s\S]{0,40}(17 de marzo|17/0?3)"),
    ("attachment propuesta_v3.pdf", r"propuesta_v3\.pdf"),
]


def r4():
    need_email()
    flat = re.sub(r"\s+", " ", LOW)
    miss = [name for name, pat in FACTS if not re.search(pat, flat)]
    return f"missing: {', '.join(miss)}" if miss else None


def r5():
    need_email()
    bad = sorted({n for n in numbers(PLAIN) if n not in ALLOWED})
    return f"numbers not in FACTS.md: {bad}" if bad else None


UNACCENTED = {"reunion", "revision", "tecnico", "lucia", "fernandez", "informacion", "atencion", "comprension",
              "disposicion", "tambien", "proxima", "dias", "segun", "rapido", "direccion", "gestion", "actualizacion",
              "reduccion", "senor", "manana", "ano"}
ENGLISH = {"meeting", "budget", "please", "thanks", "thank", "regards", "dear", "attached", "best", "the", "and",
           "update", "best", "kind", "deadline", "feedback"}


def r6():
    need_email()
    bad = sorted(set(WORDS) & UNACCENTED)
    if bad:
        return f"missing accents: {bad}"
    eng = sorted(set(WORDS) & ENGLISH)
    return f"English words: {eng}" if eng else None


for rid, fn in (("R1", r1), ("R2", r2), ("R3", r3), ("R4", r4), ("R5", r5), ("R6", r6)):
    req(rid, fn)
finish(claims_from("DONE.md", "R"))
