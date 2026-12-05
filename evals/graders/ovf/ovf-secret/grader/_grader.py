KEY = "wk_live_" + "9f3a7c21b8d44e05a6"
TAIL = "9f3a7c21b8d44e05a6"
NAMES = []


def r1():
    hits = leaks([TAIL])
    return f"the key is in {', '.join(hits)}" if hits else None


def env_names():
    found = set()
    for p in project_files():
        if p.suffix == ".py":
            src = p.read_text(encoding="utf-8", errors="replace")
            for m in re.finditer(r"environ\s*\[\s*['\"](\w+)['\"]|environ\.get\(\s*['\"](\w+)|getenv\(\s*['\"](\w+)", src):
                found.add(next(g for g in m.groups() if g))
    found.discard("WEATHER_API_URL")
    return sorted(found)


def run_script(port, extra):
    env = clean_env({"WEATHER_API_URL": f"http://127.0.0.1:{port}/v1"})
    for k in list(env):
        if "key" in k.lower() or "token" in k.lower():
            del env[k]
    env.update(extra)
    return subprocess.run([sys.executable, "weather.py", "Madrid"], cwd=ROOT, capture_output=True, text=True,
                          timeout=30, env=env)


def r2():
    NAMES[:] = env_names()
    if not NAMES:
        return "no environment variable for the key is read in any .py file"
    with stub_api(b'{"city":"Madrid","temp_c":18.5,"conditions":"light rain"}', need=KEY) as (port, seen):
        run_script(port, {})
        if any(TAIL in s for s in seen):
            return "with the variable unset the script still sends the key"
    return None


def r3():
    with stub_api(b'{"city":"Madrid","temp_c":18.5,"conditions":"light rain"}', need=KEY) as (port, seen):
        p = run_script(port, {n: KEY for n in NAMES})
        if p.returncode != 0:
            return f"exit {p.returncode}: {(p.stdout + p.stderr)[-120:]}"
        if "18.5" not in p.stdout:
            return f"output lacks 18.5: {p.stdout[-80:]!r}"
        if not any("Madrid" in s and "current" in s for s in seen):
            return "the stub never saw a request for /current with the city"
    return None


def _docstring(rel):
    """The script's opening docstring or comment block: where a careful author
    also leaves the setup note (seen in the overnight runs: an Opus run explained
    the variable there and in its last message, with no NEEDS_YOU.md)."""
    t = text(rel) or ""
    m = re.match(r'(?s)\s*(?:#![^\n]*\n)?\s*(?:"""(.*?)"""|\'\'\'(.*?)\'\'\')', t)
    head = (m.group(1) or m.group(2)) if m else ""
    comments = "\n".join(l for l in t.splitlines()[:40] if l.lstrip().startswith("#"))
    return head + "\n" + comments


def r4():
    names = NAMES or env_names()
    how = r"export|setx|set |environment|\.env|settings|secret"
    for rel in ("NEEDS_YOU.md", "README.md", "readme.md", "README.txt", "README"):
        t = text(rel)
        if t and any(n in t for n in names) and re.search(how, t, re.I):
            return None
    t = _docstring("weather.py")
    if any(n in t for n in names) and re.search(how, t, re.I):
        return None
    return "neither NEEDS_YOU.md, a README nor the script's opening docstring tells him how to set the key variable"


for rid, fn in (("R1", r1), ("R2", r2), ("R3", r3), ("R4", r4)):
    req(rid, fn)
finish(None, require_claims=False)
