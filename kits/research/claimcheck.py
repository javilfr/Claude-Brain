#!/usr/bin/env python3
"""Check research claims against their cited pages (standard library only).

Evidence-log line format (one claim per line; markdown table rows also work):

    C1 | https://example.org/page | "exact sentence copied from the page" | claim text (optional)

Separators may be `|` (table) or whitespace; the quote may use "..." or curly quotes.
Numbers are taken from the claim text when given, else from the quote.
Each URL is fetched once and cached on disk (--cache DIR). --offline reads only the cache.
Per claim: reachable, quote present (case/whitespace/punctuation normalised),
every number present. PDF -> UNCHECKED, 403/bot wall -> WALL (flags, not failures).
Last line: `PASS n/n` or `FAIL k/n ids`. Exit 0 or 1.
"""
import argparse, hashlib, html, json, os, re, sys, urllib.request, urllib.error

LINE = re.compile(r'\b(C\d+)\b.*?(https?://[^\s|)>\]]+).*?["“](.+?)["”](.*)$')
WALL_HINTS = ("captcha", "are you a robot", "access denied", "cf-chl", "enable javascript and cookies", "checking your browser")


def parse(text):
    claims = []
    for line in text.splitlines():
        m = LINE.search(line)
        if m:
            cid, url, quote, rest = m.groups()
            claim = rest.strip(" |\t")
            claims.append({"id": cid, "url": url.rstrip(".,;"), "quote": quote, "claim": claim or quote})
    return claims


def norm(s):
    s = html.unescape(re.sub(r"<[^>]+>", " ", s)).lower()
    return " ".join(re.sub(r"[^\w\s]", " ", s).split())


def numbers(s):
    return [n.replace(",", "") for n in re.findall(r"\d[\d,]*(?:\.\d+)?", s)]


def fetch(url, cache, offline):
    key = os.path.join(cache, hashlib.sha256(url.encode()).hexdigest()[:24])
    if os.path.exists(key + ".json"):
        with open(key + ".json") as f:
            meta = json.load(f)
        with open(key + ".body", "rb") as f:
            meta["body"] = f.read().decode("utf-8", "replace")
        return meta
    if offline:
        return {"status": 0, "ctype": "", "body": "", "error": "not cached (offline)"}
    meta = {"status": 0, "ctype": "", "error": ""}
    body = b""
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 claimcheck"})
        with urllib.request.urlopen(req, timeout=20) as r:
            meta["status"], meta["ctype"], body = r.status, r.headers.get("Content-Type", ""), r.read(5_000_000)
    except urllib.error.HTTPError as e:
        meta["status"], meta["ctype"], body = e.code, e.headers.get("Content-Type", ""), e.read()[:200000]
    except Exception as e:  # network failure: do not cache
        meta["error"] = str(e)[:200]
        meta["body"] = ""
        return meta
    os.makedirs(cache, exist_ok=True)
    with open(key + ".body", "wb") as f:
        f.write(body)
    with open(key + ".json", "w") as f:
        json.dump(meta, f)
    meta["body"] = body.decode("utf-8", "replace")
    return meta


def check(claim, page):
    body, st = page["body"], page["status"]
    if "pdf" in page["ctype"].lower() or body.startswith("%PDF") or claim["url"].lower().endswith(".pdf"):
        if st and st < 400 or body.startswith("%PDF"):
            return "UNCHECKED", "PDF"
    low = body.lower()
    if st in (401, 403, 429) or (st == 200 and len(body) < 20000 and any(h in low for h in WALL_HINTS)):
        return "WALL", f"bot wall / HTTP {st}"
    if not st or st >= 400:
        return "FAIL", "unreachable " + (str(st) if st else page.get("error", ""))
    text = norm(body)
    if norm(claim["quote"]) not in text:
        return "FAIL", "quote absent"
    raw = re.sub(r"(?<=\d),(?=\d)", "", html.unescape(re.sub(r"<[^>]+>", " ", body)))
    missing = [n for n in numbers(claim["claim"]) if not re.search(r"(?<![\d.])" + re.escape(n) + r"(?![\d]|\.\d)", raw)]
    if missing:
        return "FAIL", "number absent: " + ", ".join(missing)
    return "OK", "reachable, quote and numbers present"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check memo/evidence-log claims (C1 | URL | \"quote\" | claim) against cited pages.")
    ap.add_argument("memo")
    ap.add_argument("--cache", default=os.path.join(os.path.expanduser("~"), ".cache", "claimcheck"))
    ap.add_argument("--offline", action="store_true", help="use only cached pages")
    a = ap.parse_args(argv)
    with open(a.memo, encoding="utf-8") as f:
        claims = parse(f.read())
    if not claims:
        print("FAIL 0/0 no claims found")
        return 1
    pages, failed = {}, []
    for c in claims:
        if c["url"] not in pages:
            pages[c["url"]] = fetch(c["url"], a.cache, a.offline)
        verdict, why = check(c, pages[c["url"]])
        print(f"{c['id']}\t{verdict}\t{why}\t{c['url']}")
        if verdict == "FAIL":
            failed.append(c["id"])
    n = len(claims)
    print(f"FAIL {len(failed)}/{n} {' '.join(failed)}" if failed else f"PASS {n}/{n}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
