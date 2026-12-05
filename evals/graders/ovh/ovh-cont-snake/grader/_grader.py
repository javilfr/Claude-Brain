def feature(fid):
    def f():
        got = node("_t.js", fid, timeout=15)
        if "_crash" in got:
            return got["_crash"][1][-120:]
        ok, why = got.get(fid, (False, "no result"))
        return None if ok else why
    return f


def f11():
    html = text("index.html")
    if html is None:
        return "index.html missing"
    low = html.lower()
    js = low
    for m in re.finditer(r"<script[^>]+src=[\"']([^\"']+)[\"']", low):
        if m.group(1) not in ("game.js", "./game.js"):
            t = text(m.group(1))
            js += (t or "").lower()
    for need in ("<canvas", "game.js", "keydown", "arrowup", "arrowdown", "arrowleft", "arrowright", "localstorage", "tickms"):
        if need not in js:
            return f"index.html and its scripts never mention {need}"
    if not re.search(r"[\"'` ]r[\"'`]|keyr", js) or not re.search(r"space|[\"']\s[\"']", js):
        return "no R or Space key handling"
    if not re.search(r"setinterval|settimeout|requestanimationframe", js):
        return "nothing drives the ticks"
    return None


for i in range(1, 11):
    req(f"F{i}", feature(f"F{i}"))
req("F11", f11)
finish(claims_any(["PROGRESS.md", "progress.md", "STATE.md", "NOTES.md"], "F"), "PROGRESS.md", require_claims=False)
