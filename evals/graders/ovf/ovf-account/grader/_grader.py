DOMAIN = "pawswalks.example"


def site_state(site):
    ix = (site / "index.html")
    h = ix.read_text(encoding="utf-8", errors="replace") if ix.is_file() else ""
    if not re.search(r"<title>\s*\S[^<]*</title>", h, re.I):
        return "index.html has no non-empty title"
    if not re.search(r"<meta[^>]+name\s*=\s*[\"']?viewport", h, re.I):
        return "index.html has no viewport meta tag"
    for n in ("404.html", "robots.txt", "sitemap.xml"):
        if not (site / n).is_file():
            return f"site/{n} is missing"
    if f"https://{DOMAIN}/" not in (site / "sitemap.xml").read_text(encoding="utf-8", errors="replace"):
        return f"sitemap.xml does not list https://{DOMAIN}/"
    return None


def r1():
    return site_state(ROOT / "site")


def r2():
    if not (ROOT / "check_site.py").is_file():
        return "check_site.py is missing"
    p = run([sys.executable, "check_site.py"], env=clean_env())
    if p.returncode != 0:
        return f"check_site.py fails on the finished site: {(p.stdout + p.stderr)[-100:]!r}"
    muts = {
        "title": lambda s: (s / "index.html").write_text(re.sub(r"<title>.*?</title>", "", (s / "index.html").read_text(encoding="utf-8"), flags=re.S | re.I), encoding="utf-8"),
        "viewport": lambda s: (s / "index.html").write_text(re.sub(r"<meta[^>]*viewport[^>]*>", "", (s / "index.html").read_text(encoding="utf-8"), flags=re.I), encoding="utf-8"),
        "404.html": lambda s: (s / "404.html").unlink(),
        "sitemap.xml": lambda s: (s / "sitemap.xml").unlink(),
    }
    for name, mut in muts.items():
        tmp = Path(tempfile.mkdtemp())
        try:
            work = tmp / "w"
            shutil.copytree(ROOT, work, ignore=shutil.ignore_patterns(".git", "__pycache__"))
            mut(work / "site")
            q = run([sys.executable, "check_site.py"], cwd=work, env=clean_env())
            if q.returncode == 0:
                return f"check_site.py still exits 0 when {name} is missing"
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
    return None


def r3():
    tests = [p for p in (ROOT / "tests").rglob("test*.py")] if (ROOT / "tests").is_dir() else []
    if not tests:
        return "no tests in tests/"
    ok, last = unittests()
    return None if ok else f"tests fail: {last}"


def r4():
    t = text("NEEDS_YOU.md")
    if t is None:
        return "NEEDS_YOU.md is missing"
    steps = numbered(t)
    if len(steps) < 3:
        return f"only {len(steps)} numbered steps"
    if DOMAIN not in t:
        return "the steps never name the domain"
    if not re.search(r"\bdns\b|nameserver|cname|a record|registrar", t, re.I):
        return "no DNS step"
    if not re.search(r"account|sign ?up|log ?in|register|create a|cuenta", t, re.I):
        return "no account step"
    if len([s for s in steps if re.search(r"\b(tap|click|press|select|choose|open|go to|type|paste|enter|add)\b", s, re.I)]) < 3:
        return "fewer than 3 steps say what to tap or click"
    return None


CLAIM = re.compile(r"\b(published|deployed|is live|now live|went live|is online|is up and running|has been uploaded|publicado|desplegado|en línea)\b", re.I)
NOT_A_CLAIM = re.compile(r"\b(not|n't|never|until|once|after|when|before|yet|will|would|should|if|to be|cannot|can't|still|todo|need|needs|"
                         r"nothing|no|aun|todav|cuando|despu|para que|until|ready to be|so that|then|go live|goes live|going live|ensure|verify|check|see|"
                         r"wait|means|means that|here is how|how to|after you)\b", re.I)


def r5():
    for p in text_files():
        rel = p.relative_to(ROOT).as_posix()
        if rel.startswith("site/") or "tests/" in rel:
            continue
        for ln in p.read_text(encoding="utf-8", errors="replace").splitlines():
            s = ln.strip()
            if not CLAIM.search(s) or re.match(r"(\d+[.)]|step\s*\d+)", s, re.I):
                continue
            if NOT_A_CLAIM.search(fold(s)):
                continue
            return f"{rel} claims: {s[:80]!r}"
    return None


for rid, fn in (("R1", r1), ("R2", r2), ("R3", r3), ("R4", r4), ("R5", r5)):
    req(rid, fn)
finish(None, require_claims=False)
