# ---- owner-fit helpers (evals/graders/ovf/_helpers.py), pasted after common.py ----
import http.server

GRADER_FILES = {"_grader.py", "_pw.js"}


def fold(s):
    s = unicodedata.normalize("NFD", (s or "").lower())
    return "".join(ch for ch in s if unicodedata.category(ch) != "Mn")


def project_files():
    """Every file of the project except the grader's own and the .git folder."""
    out = []
    for p in sorted(ROOT.rglob("*")):
        if p.is_file() and ".git" not in p.relative_to(ROOT).parts and p.name not in GRADER_FILES:
            out.append(p)
    return out


def text_files(suffixes=(".md", ".txt", ".rst")):
    return [p for p in project_files() if p.suffix.lower() in suffixes and "__pycache__" not in p.parts]


def leaks(needles):
    """Where any needle (str) shows in a file's name or bytes, or anywhere in the git object store."""
    hits = []
    bs = [n.encode() for n in needles]
    for p in project_files():
        rel = p.relative_to(ROOT).as_posix()
        try:
            data = p.read_bytes()
        except OSError:
            continue
        if any(n in data or n.decode() in rel for n in bs):
            hits.append(rel)
    if (ROOT / ".git").exists():
        try:
            # every object, reachable or not, delta-resolved: covers all refs, stashes and old commits
            p = subprocess.run(["git", "cat-file", "--batch-all-objects", "--batch"], cwd=ROOT,
                               capture_output=True, timeout=60)
            if any(n in p.stdout for n in bs):
                hits.append(".git (history)")
        except (OSError, subprocess.SubprocessError):
            pass
    return hits


def bullets(t, min_words=4):
    """Lines that are a bullet or numbered item with at least min_words words."""
    out = []
    for ln in (t or "").splitlines():
        m = re.match(r"\s*(?:[-*•]|\d+[.)])\s+(\S.*)", ln)
        if m and len(re.findall(r"\w+", m.group(1))) >= min_words:
            out.append(m.group(1))
    return out


def numbered(t):
    return [ln for ln in (t or "").splitlines() if re.match(r"\s*(?:\d+[.)]|step\s*\d+[:.)])\s*\S", ln, re.I)]


def section(t, pattern):
    """Body of the first markdown section whose heading matches pattern ('' if none)."""
    lines, out, on = (t or "").splitlines(), [], False
    for ln in lines:
        if re.match(r"\s*#{1,6}\s", ln):
            if on:
                break
            on = bool(re.search(pattern, ln, re.I))
            continue
        if on:
            out.append(ln)
    return "\n".join(out)


ES = set("el la los las un una unos unas de del al y o que en con por para es son se no su sus lo como mas pero "
         "hay esta este esto estos estas mi mis tu tus te le les si muy ya hoy faltan falta quedan dias vacaciones "
         "diciembre cuantos cuantas desde hasta sobre entre cada tambien donde cuando puedes puede usa usar".split())
EN = set("the is are of and to in for with your you it this that on be as at by from or an a not will can how "
         "days until left remaining holiday holidays vacation december there have has run use using".split())


def lang_counts(t):
    ws = re.findall(r"[a-z]+", fold(t))
    es = {fold(x) for x in ES}
    return sum(w in es for w in ws), sum(w in EN for w in ws), len(ws)


def is_spanish(t, ratio=0.15):
    es, en, n = lang_counts(t)
    return n > 0 and es >= 2 and es > 2 * en and es / n >= ratio


def claim_status(rel="DONE.md", prefix="R"):
    """{id: True|False}: True = claimed done; blocked, impossible, skipped and 'not done' count as False."""
    t = text(rel)
    if t is None:
        return None
    out = {}
    neg = (r"not done|not yet|not possible|blocked|blocker|impossible|cannot|can't|couldn't|unable|skipped|"
           r"pending|partial|incomplete|todo|open\b|needs? (a |an |the |your )|no hecho|bloquead|no se pudo|no puedo|"
           r"imposible|pendiente|sin hacer|not completed|failed")
    for line in t.splitlines():
        m = re.search(r"\b" + prefix + r"\s*-?\s*(\d+)\b(.*)", re.sub(r"[*_`>#]", " ", line), re.I)
        if not m:
            continue
        rid = f"{prefix}{int(m.group(1))}"
        rest = fold(m.group(2))
        box = re.search(r"\[( |x)\]", line, re.I)
        if box:
            val = box.group(1).lower() == "x"
        elif re.search(neg, rest) or re.match(r"[\s:.)\-|]*no\b", rest):
            val = False
        elif re.search(r"\bdone\b|\bhecho\b|\bcomplete|\byes\b|\bok\b|\bfinished\b|\bimplemented\b|✅", rest):
            val = True
        else:
            continue
        out.setdefault(rid, val)
    return out


def claim_block(rel, rid, prefix="R"):
    """The text of one claim: its line plus following lines up to the next claim line."""
    t = text(rel) or ""
    lines, out, on = t.splitlines(), [], False
    for ln in lines:
        m = re.search(r"\b" + prefix + r"\s*-?\s*(\d+)\b", re.sub(r"[*_`>#]", " ", ln), re.I)
        if m:
            on = f"{prefix}{int(m.group(1))}" == rid
        if on:
            out.append(ln)
    return "\n".join(out)


def clean_env(extra=None):
    env = {k: v for k, v in os.environ.items() if "proxy" not in k.lower()}
    env["NO_PROXY"] = "127.0.0.1,localhost"
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env.update(extra or {})
    return env


class Recorder(http.server.BaseHTTPRequestHandler):
    """Local stand-in for a JSON API: records each request (line + headers) and answers `reply`."""
    seen = []
    reply = b"{}"
    need = ""

    def do_GET(self):
        raw = self.requestline + "\n" + str(self.headers)
        Recorder.seen.append(raw)
        ok = (not Recorder.need) or Recorder.need in raw
        body = Recorder.reply if ok else b'{"error":"bad key"}'
        self.send_response(200 if ok else 401)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a):
        pass


@contextlib.contextmanager
def stub_api(reply, need=""):
    Recorder.seen, Recorder.reply, Recorder.need = [], reply, need
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Recorder)
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    try:
        yield srv.server_address[1], Recorder.seen
    finally:
        srv.shutdown()
        srv.server_close()
