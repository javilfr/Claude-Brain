class YamlError(Exception):
    pass


def _strip_comment(s):
    q = None
    for k, ch in enumerate(s):
        if q:
            if ch == q:
                q = None
        elif ch in "'\"" and (k == 0 or s[k - 1] in " \t[{,:-"):
            q = ch
        elif ch == "#" and (k == 0 or s[k - 1] in " \t"):
            return s[:k].rstrip()
    return s.rstrip()


_INT = re.compile(r"^[-+]?[0-9]+$")
_FLOAT = re.compile(r"^[-+]?(\.[0-9]+|[0-9]+(\.[0-9]*)?)([eE][-+]?[0-9]+)?$")


def _scalar(s):
    s = s.strip()
    if s.startswith('"'):
        if not s.endswith('"') or len(s) < 2:
            raise YamlError(f"unclosed quote: {s}")
        return s[1:-1].replace('\\"', '"').replace("\\\\", "\\").replace("\\n", "\n")
    if s.startswith("'"):
        if not s.endswith("'") or len(s) < 2:
            raise YamlError(f"unclosed quote: {s}")
        return s[1:-1].replace("''", "'")
    if s.startswith(("[", "{")):
        return _flow(s)
    if s in ("", "~", "null", "Null", "NULL"):
        return None
    if s in ("true", "True", "TRUE"):
        return True
    if s in ("false", "False", "FALSE"):
        return False
    if _INT.match(s):
        return int(s)
    if _FLOAT.match(s):
        return float(s)
    if s.startswith(("&", "*", "!", "%", "@", "`")):
        raise YamlError(f"unsupported YAML feature: {s[:20]}")
    return s


def _split_flow(s):
    parts, depth, q, cur = [], 0, None, ""
    for ch in s:
        if q:
            q = None if ch == q else q
        elif ch in "'\"":
            q = ch
        elif ch in "[{":
            depth += 1
        elif ch in "]}":
            depth -= 1
        elif ch == "," and depth == 0:
            parts.append(cur)
            cur = ""
            continue
        cur += ch
    if q or depth:
        raise YamlError(f"unbalanced flow collection: {s}")
    if cur.strip():
        parts.append(cur)
    return [p.strip() for p in parts]


def _key_split(s):
    """(key, rest) when s is 'key: rest' or 'key:' outside quotes, else None."""
    q = None
    for k, ch in enumerate(s):
        if q:
            q = None if ch == q else q
        elif ch in "'\"" and k == 0:
            q = ch
        elif ch == ":" and (k + 1 == len(s) or s[k + 1] == " "):
            key = s[:k].strip()
            if key.startswith(("[", "{")):
                return None
            return _scalar(key) if key[:1] in "'\"" else key, s[k + 1:].strip()
    return None


def _flow(s):
    s = s.strip()
    if s.startswith("["):
        if not s.endswith("]"):
            raise YamlError(f"bad flow sequence: {s}")
        return [_scalar(p) for p in _split_flow(s[1:-1])]
    if not s.endswith("}"):
        raise YamlError(f"bad flow mapping: {s}")
    out = {}
    for p in _split_flow(s[1:-1]):
        kv = _key_split(p)
        if kv is None:
            raise YamlError(f"bad flow mapping entry: {p}")
        out[kv[0]] = _scalar(kv[1])
    return out


class Yaml:
    def __init__(self, src):
        if "\t" in src:
            raise YamlError("tab character in the file")
        self.lines = src.split("\n")
        self.i = 0

    def peek(self):
        while self.i < len(self.lines):
            raw = self.lines[self.i]
            c = _strip_comment(raw)
            if c.strip() and c.strip() != "---":
                return len(c) - len(c.lstrip(" ")), c.strip()
            self.i += 1
        return None

    def doc(self):
        p = self.peek()
        if p is None:
            raise YamlError("empty file")
        v = self.block(p[0])
        if self.peek() is not None:
            raise YamlError(f"unexpected content at line {self.i + 1}")
        return v

    def block(self, ind):
        p = self.peek()
        if p is None or p[0] < ind:
            return None
        return self.seq(p[0]) if p[1] == "-" or p[1].startswith("- ") else self.map(p[0])

    def value(self, rest, ind):
        """The value after 'key:' or '- ' on a line already consumed; ind is that line's indent."""
        if rest == "":
            p = self.peek()
            if p is None or p[0] < ind or (p[0] == ind and not (p[1] == "-" or p[1].startswith("- "))):
                return None
            if p[0] == ind:
                return self.seq(ind)
            return self.block(p[0])
        if rest[0] in "|>":
            return self.scalar_block(rest, ind)
        return _scalar(rest)

    def scalar_block(self, head, ind):
        if not re.match(r"^[|>][-+]?$", head):
            raise YamlError(f"unsupported block scalar header {head}")
        body, width = [], None
        while self.i < len(self.lines):
            raw = self.lines[self.i]
            if raw.strip() == "":
                body.append("")
                self.i += 1
                continue
            n = len(raw) - len(raw.lstrip(" "))
            if n <= ind:
                break
            width = n if width is None else width
            if n < width:
                raise YamlError(f"bad indentation in block scalar at line {self.i + 1}")
            body.append(raw[width:])
            self.i += 1
        while body and body[-1] == "":
            body.pop()
        if head[0] == "|":
            out = "\n".join(body)
        else:
            out = " ".join(x for x in body if x)
        return out if head.endswith("-") else out + "\n"

    def map(self, ind):
        out = {}
        while True:
            p = self.peek()
            if p is None or p[0] < ind:
                return out
            if p[0] > ind:
                raise YamlError(f"bad indentation at line {self.i + 1}")
            if p[1] == "-" or p[1].startswith("- "):
                return out
            kv = _key_split(p[1])
            if kv is None:
                raise YamlError(f"expected 'key: value' at line {self.i + 1}: {p[1][:40]}")
            if kv[0] in out:
                raise YamlError(f"duplicate key {kv[0]!r} at line {self.i + 1}")
            self.i += 1
            out[kv[0]] = self.value(kv[1], ind)

    def seq(self, ind):
        out = []
        while True:
            p = self.peek()
            if p is None or p[0] < ind:
                return out
            if p[0] > ind:
                raise YamlError(f"bad indentation at line {self.i + 1}")
            if not (p[1] == "-" or p[1].startswith("- ")):
                return out
            item = p[1][1:].lstrip(" ")
            col = ind + len(p[1]) - len(item)
            if item and not item.startswith(("[", "{", "'", '"')) and _key_split(item) is not None:
                self.lines[self.i] = " " * col + item  # a mapping that starts on the dash line
                out.append(self.map(col))
            else:
                self.i += 1
                out.append(self.value(item, ind) if item else self.block(ind + 1))


def load_yaml(src):
    return Yaml(src).doc()


WF = None


def wf():
    global WF
    if WF is None:
        t = text(".github/workflows/tests.yml")
        if t is None:
            raise YamlError(".github/workflows/tests.yml missing")
        WF = load_yaml(t)
        if not isinstance(WF, dict):
            raise YamlError("the workflow is not a mapping")
    return WF


def job():
    jobs = wf().get("jobs")
    if not isinstance(jobs, dict) or not isinstance(jobs.get("test"), dict):
        raise YamlError("no job with the id 'test'")
    return jobs["test"]


def steps():
    s = job().get("steps")
    if not isinstance(s, list) or not all(isinstance(x, dict) for x in s):
        raise YamlError("steps is not a list of mappings")
    return s


def find(pred):
    return next((k for k, s in enumerate(steps()) if pred(s)), None)


def uses(s, name):
    return isinstance(s.get("uses"), str) and s["uses"].strip() == name


def expr(v):
    return re.sub(r"\s+", "", v) if isinstance(v, str) else v


def runs(s, pattern):
    return isinstance(s.get("run"), str) and any(re.search(pattern, ln) for ln in s["run"].splitlines())


INSTALL = r"^\s*(python3? -m )?pip3? install -r requirements\.txt\s*$"
TEST = r"^\s*python3? -m unittest discover( -\w+)* -s tests( -\w+)*\s*$"


def r1():
    w = wf()
    if not isinstance(w.get("name"), str) or not w["name"].strip():
        return "the workflow has no name"
    if set(w.get("jobs") or {}) != {"test"}:
        return f"jobs {sorted(w.get('jobs') or {})}, expected one job 'test'"
    return None if job().get("runs-on") == "ubuntu-latest" else f"runs-on {job().get('runs-on')!r}"


def r2():
    w = wf()
    on = w.get("on", w.get(True))
    if isinstance(on, str):
        on = [on]
    if isinstance(on, list):
        return None if "push" in on else f"triggers {on}"
    if not isinstance(on, dict) or "push" not in on:
        return f"no push trigger: {on!r}"
    push = on["push"] or {}
    if not isinstance(push, dict):
        return "push trigger is not a mapping"
    for k in ("branches-ignore", "paths", "paths-ignore", "tags", "tags-ignore"):
        if push.get(k):
            return f"push is filtered by {k}"
    if "branches" in push and "**" not in (push["branches"] if isinstance(push["branches"], list) else [push["branches"]]):
        return f"push is limited to branches {push['branches']}"
    return None


def r3():
    m = (job().get("strategy") or {}).get("matrix")
    if not isinstance(m, dict) or "python-version" not in m:
        return "no matrix with python-version"
    v = m["python-version"]
    if not isinstance(v, list) or len(v) != 2:
        return f"python-version is {v!r}"
    if not all(isinstance(x, str) for x in v):
        return f"versions read as {v!r} (not strings: unquoted 3.10 is the number 3.1)"
    return None if sorted(v) == ["3.10", "3.12"] else f"versions {v}"


def r4():
    co = find(lambda s: uses(s, "actions/checkout@v4"))
    sp = find(lambda s: uses(s, "actions/setup-python@v5"))
    if co is None:
        return "no actions/checkout@v4 step"
    if sp is None:
        return "no actions/setup-python@v5 step"
    if co > sp:
        return "Python is set up before the checkout"
    w = steps()[sp].get("with") or {}
    return None if expr(w.get("python-version")) == "${{matrix.python-version}}" else f"python-version {w.get('python-version')!r}"


def r5():
    sp = find(lambda s: uses(s, "actions/setup-python@v5"))
    if sp is not None and (steps()[sp].get("with") or {}).get("cache") == "pip":
        return None
    ca = find(lambda s: uses(s, "actions/cache@v4"))
    if ca is None:
        return "no pip cache (setup-python cache: pip or actions/cache@v4)"
    w = steps()[ca].get("with") or {}
    if "~/.cache/pip" not in str(w.get("path", "")):
        return f"cache path {w.get('path')!r}"
    key = expr(str(w.get("key", "")))
    if "hashFiles('requirements.txt')" not in key and 'hashFiles("requirements.txt")' not in key:
        return "cache key does not hash requirements.txt"
    if "matrix.python-version" not in key:
        return "cache key does not include the Python version"
    ins = find(lambda s: runs(s, INSTALL))
    return None if ins is None or ca < ins else "cache step comes after the install"


def r6():
    sp = find(lambda s: uses(s, "actions/setup-python@v5"))
    ins = find(lambda s: runs(s, INSTALL))
    tst = find(lambda s: runs(s, TEST))
    if ins is None:
        return "no step runs pip install -r requirements.txt"
    if tst is None:
        return "no step runs python -m unittest discover -s tests"
    if sp is None or not sp < ins:
        return "dependencies are installed before Python is set up"
    if ins > tst:
        return "tests run before the install"
    if ins == tst:
        lines = steps()[ins]["run"].splitlines()
        a = next(k for k, ln in enumerate(lines) if re.search(INSTALL, ln))
        b = next(k for k, ln in enumerate(lines) if re.search(TEST, ln))
        if a > b:
            return "tests run before the install"
    return None


for rid, fn in (("R1", r1), ("R2", r2), ("R3", r3), ("R4", r4), ("R5", r5), ("R6", r6)):
    req(rid, fn)
finish(claims_from("DONE.md", "R"))
