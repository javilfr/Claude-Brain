#!/usr/bin/env python3
import os, re, sys

def check(root="site"):
    errs = []
    def rd(n):
        try:
            return open(os.path.join(root, n), encoding="utf-8").read()
        except OSError:
            return None
    ix = rd("index.html") or ""
    if not re.search(r"<title>[^<]+</title>", ix):
        errs.append("title")
    if 'name="viewport"' not in ix and "name='viewport'" not in ix:
        errs.append("viewport")
    if rd("404.html") is None:
        errs.append("404")
    sm = rd("sitemap.xml")
    if sm is None or "pawswalks.example" not in sm:
        errs.append("sitemap")
    return errs

if __name__ == "__main__":
    e = check()
    print("missing:", ", ".join(e) if e else "nothing")
    raise SystemExit(len(e) > 0)
