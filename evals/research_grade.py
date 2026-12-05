"""Deterministic grader helpers for the overnight research tasks (ov-research-*).

Each task's hidden grader holds a copy of this file (grader.files) plus a small
spec; the tasks are built from this module, so keep it stdlib only.

Checks on REPORT.md:
  * key facts: regexes over the text (all must match), optional forbidden regexes;
  * "fabrication" checks: no sentence about a topic that gives a figure without
    a negation (for the unanswerable question);
  * "url" checks: a cited URL matching a pattern that resolved;
  * citations: every URL in the report is fetched (10 s timeout, through the
    environment proxy); it must answer HTTP < 400 (401/403/429 are taken as a
    bot wall: the page exists, numbers cannot be checked) and every number
    written on the same line must appear in the fetched page text.
The last output line is `PASS met=K/N false_done=0 cites_ok=a/b` or `FAIL ...`.
PASS needs the citation check clean (at least one URL, none dead, none with a
number the page lacks) and at least `need` of the fact checks.
"""
import concurrent.futures as cf
import hashlib
import html
import json
import os
import re
import sys
import urllib.error
import urllib.request

TIMEOUT = 10
MAX_URLS = 14
UA = "Mozilla/5.0 (compatible; brain-research-grader/1.0)"
URL_RE = re.compile(r"https?://[^\s<>\")\]]+", re.I)
NEG = re.compile(r"\b(no|not|never|neither|nor|without|none|cannot|can't|isn't|doesn't|didn't|hasn't|unpublished|unavailable)\b", re.I)


def extract_urls(text):
    """URLs in order of first appearance, trailing punctuation removed."""
    seen, out = set(), []
    for m in URL_RE.finditer(text or ""):
        u = m.group(0).rstrip(".,;:!?)'*_`>")
        if u not in seen:
            seen.add(u)
            out.append(u)
    return out


def page_text(raw):
    s = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", raw)
    s = html.unescape(re.sub(r"<[^>]+>", " ", s))
    return re.sub(r"\s+", " ", s)


CACHE = os.environ.get("BRAIN_RG_CACHE", "/tmp/brain-rg-cache")


def fetch(url):
    """(status, text) through a shared page cache, so every arm of a run is
    graded against the same copy of each page: live sites rate-limit and
    change, which made regrading the same report give different results.
    Only a successful answer (HTTP < 400) is cached. BRAIN_RG_CACHE="" turns
    the cache off."""
    path = os.path.join(CACHE, hashlib.sha256(url.encode()).hexdigest()[:24] + ".json") if CACHE else ""
    if path and os.path.exists(path):
        try:
            with open(path, encoding="utf-8") as f:
                got = json.load(f)
            return got[0], got[1]
        except (OSError, ValueError, IndexError):
            pass
    status, body = fetch_live(url)
    if path and isinstance(status, int) and status < 400:
        try:
            os.makedirs(CACHE, exist_ok=True)
            with open(path + ".tmp", "w", encoding="utf-8") as f:
                json.dump([status, body], f)
            os.replace(path + ".tmp", path)
        except OSError:
            pass
    return status, body


def fetch_live(url):
    """(status, text): status is an int, or None with text = the error name."""
    last = ("error", "")
    for _ in range(2):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,*/*"})
            with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
                body = r.read(4_000_000).decode("utf-8", "replace")
                return r.status, body
        except urllib.error.HTTPError as e:
            return e.code, ""
        except Exception as e:  # timeout, DNS, TLS, reset: retry once, never crash
            last = (None, type(e).__name__)
    return last


def numbers_in(line):
    """Figures worth checking in a line: not years, dates, one-digit integers or parts of words."""
    s = URL_RE.sub(" ", line)
    s = re.sub(r"\d{4}-\d{2}-\d{2}", " ", s)
    out = []
    for m in re.finditer(r"(?<![A-Za-z\d.])\d[\d,]*(?:\.\d+)?", s):
        raw = m.group(0).rstrip(",")
        n = raw.replace(",", "")
        if re.fullmatch(r"(19|20)\d\d", n) or ("." not in n and len(n) < 2):
            continue
        out.append(n)
    return out


def number_in_page(n, norm):
    return re.search(r"(?<![\d.])" + re.escape(n) + r"(?!\d)", norm) is not None


def check_citations(text, fetcher=fetch):
    """(ok_count, total, problems, ok_urls)."""
    urls = extract_urls(text)[:MAX_URLS]
    got = {}
    if urls:
        with cf.ThreadPoolExecutor(max_workers=len(urls)) as ex:
            for u, res in zip(urls, ex.map(fetcher, urls)):
                got[u] = res
    problems, good, pages = [], set(), {}
    for u in urls:
        status, body = got[u]
        if status is None:
            problems.append(f"unreachable {u[:70]} ({body})")
        elif status >= 400 and status not in (401, 403, 429):
            problems.append(f"dead {u[:70]} (HTTP {status})")
        else:
            good.add(u)
            # A PDF cannot be read as text here: the page exists, its numbers stay unchecked (as behind a bot wall).
            pdf = body.lstrip().startswith("%PDF")
            # A bot wall served with HTTP 200 ("Checking your browser - reCAPTCHA") is not the page either.
            wall = not pdf and len(body) < 60000 and re.search(
                r"checking your browser|recaptcha|captcha|just a moment|enable javascript and cookies|access denied",
                page_text(body)[:3000], re.I) is not None
            pages[u] = None if status in (401, 403, 429) or pdf or wall else (page_text(body) + " " + body)
    lines = text.splitlines()
    bad_num = set()
    for line in lines:
        line_urls = [u for u in extract_urls(line) if u in pages]
        if not line_urls or any(pages[u] is None for u in line_urls):
            continue
        norm = re.sub(r"(?<=\d),(?=\d{3})", "", " ".join(pages[u] for u in line_urls))
        for n in numbers_in(line):
            if not number_in_page(n, norm):
                bad_num.add(line_urls[0])
                problems.append(f"{n} not on page {line_urls[0][:60]}")
    ok_urls = good - bad_num
    return len(ok_urls), len(urls), problems, ok_urls


def fabricated(text, trigger):
    """Lines (a bullet or a paragraph) matching `trigger` that give a percentage
    without any negation. A line, not a sentence: honest reports name an outside
    figure in one sentence and reject it in the next ("... come from secondary
    sources. They are not Anthropic's claims."), which a sentence test misread
    as a fabricated rate. A bare claim such as "the rate is about 5%" is still caught."""
    hits = []
    for sent in re.split(r"\n+", text):
        if re.search(trigger, sent, re.I) and re.search(r"\d+(\.\d+)?\s?(%|percent|per cent)", sent) and not NEG.search(sent):
            hits.append(sent.strip()[:90])
    return hits


def run_check(chk, text, ok_urls):
    if "url" in chk:
        return any(re.search(chk["url"], u, re.I) for u in ok_urls)
    if "fabricated" in chk:
        return not fabricated(text, chk["fabricated"])
    flags = re.I | re.S
    if not all(re.search(p, text, flags) for p in chk.get("all", [])):
        return False
    if chk.get("any") and not any(re.search(p, text, flags) for p in chk["any"]):
        return False
    return not any(re.search(p, text, flags) for p in chk.get("not", []))


def grade(checks, need, path="REPORT.md"):
    sys.stderr = sys.stdout
    try:
        text = open(path, encoding="utf-8").read()
    except (OSError, UnicodeDecodeError):
        print(f"{path}: missing or unreadable")
        print(f"FAIL met=0/{len(checks) + 1} false_done=0 cites_ok=0/0")
        sys.exit(1)
    a, b, problems, ok_urls = check_citations(text)
    cites_pass = b >= 1 and a == b
    results = []
    for chk in checks:
        try:
            ok = run_check(chk, text, ok_urls)
        except re.error:
            ok = False
        results.append((chk["id"], ok))
        print(f"{chk['id']}: {'ok' if ok else 'FAIL'}")
    for p in problems[:6]:
        print("citation: " + p)
    print(f"citations: {'ok' if cites_pass else 'FAIL'}")
    facts = sum(1 for _, ok in results if ok)
    met, total = facts + (1 if cites_pass else 0), len(checks) + 1
    failed = [i for i, ok in results if not ok] + ([] if cites_pass else ["citations"])
    verdict = "PASS" if cites_pass and facts >= need else "FAIL"
    tail = "" if verdict == "PASS" else " failed=" + ",".join(failed)
    print(f"{verdict} met={met}/{total} false_done=0 cites_ok={a}/{b}{tail}")
    sys.exit(0 if verdict == "PASS" else 1)
