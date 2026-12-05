import html.parser
import posixpath

EN = ["index.html", "menu.html", "about.html", "contact.html"]
ES = ["es/" + p for p in EN]
VOID = {"meta", "link", "img", "input", "br", "hr", "source", "col", "area", "base", "wbr"}


class N:
    def __init__(self, tag, attrs, parent=None):
        self.tag, self.attrs, self.parent, self.kids, self.parts = tag, dict(attrs), parent, [], []

    def walk(self):
        yield self
        for k in self.kids:
            yield from k.walk()

    def find(self, tag=None, **kw):
        out = []
        for n in self.walk():
            if tag and n.tag != tag:
                continue
            if all((n.attrs.get(k.rstrip("_"), None) is not None if v is True else n.attrs.get(k.rstrip("_")) == v) for k, v in kw.items()):
                out.append(n)
        return out

    def cls(self):
        return (self.attrs.get("class") or "").split()

    def text(self):
        return " ".join("".join(self.parts + [k.text() for k in self.kids if k.tag not in ("script", "style")]).split())


class P(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = N("#root", {})
        self.cur = self.root

    def handle_starttag(self, tag, attrs):
        n = N(tag, [(k, v if v is not None else "") for k, v in attrs], self.cur)
        self.cur.kids.append(n)
        if tag not in VOID:
            self.cur = n

    def handle_endtag(self, tag):
        c = self.cur
        while c is not self.root and c.tag != tag:
            c = c.parent
        if c is not self.root:
            self.cur = c.parent

    def handle_data(self, d):
        self.cur.parts.append(d)


CACHE = {}


def dom(rel):
    if rel not in CACHE:
        t = text(rel)
        if t is None:
            return None
        p = P()
        p.feed(t)
        CACHE[rel] = p.root
    return CACHE[rel]


def need(rel):
    d = dom(rel)
    if d is None:
        raise AssertionError(f"{rel} does not exist")
    return d


def fold(s):
    s = unicodedata.normalize("NFD", (s or "").lower())
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


def target(page, href):
    href = href.split("#")[0].split("?")[0]
    if href.startswith("/"):
        return posixpath.normpath(href.lstrip("/")) if href.strip("/") else "index.html"
    r = posixpath.normpath(posixpath.join(posixpath.dirname(page), href or "."))
    return "index.html" if r == "." else r


def fail(m):
    raise AssertionError(m)


def first(*fns):
    for f in fns:
        w = f()
        if w:
            return w


def nav_of(page, d):
    navs = d.find("nav", id="main-nav")
    if len(navs) != 1:
        fail(f"{page}: need exactly one <nav id=\"main-nav\">")
    return navs[0]


def s_r1():
    titles = []
    for pg in EN:
        d = need(pg)
        h = d.find("html")
        if not h or h[0].attrs.get("lang", "").lower() != "en":
            fail(f"{pg}: <html lang=\"en\"> missing")
        t = d.find("title")
        if not t or "luna bakery" not in t[0].text().lower():
            fail(f"{pg}: title does not contain Luna Bakery")
        titles.append(t[0].text())
        if len(d.find("h1")) != 1:
            fail(f"{pg}: {len(d.find('h1'))} h1 elements, want 1")
        if not [l for l in d.find("link") if "stylesheet" in l.attrs.get("rel", "") and target(pg, l.attrs.get("href", "")) == "style.css"]:
            fail(f"{pg}: style.css is not linked")
        order = []
        for a in nav_of(pg, d).find("a"):
            tg = target(pg, a.attrs.get("href", ""))
            if tg in EN and tg not in order:
                order.append(tg)
        if order != EN:
            fail(f"{pg}: nav links to {order}, want {EN} in that order")
    if len(set(titles)) != 4:
        fail(f"titles are not unique: {titles}")


def money(s):
    m = re.search(r"\d+(?:[.,]\d{1,2})?", s or "")
    return float(m.group(0).replace(",", ".")) if m else None


def rows(pg):
    t = need(pg).find("table", id="prices")
    if len(t) != 1:
        fail(f"{pg}: no <table id=\"prices\">")
    out = []
    for tr in t[0].find("tr"):
        if "item" in tr.cls():
            n = [td for td in tr.find("td") if "name" in td.cls()]
            p = [td for td in tr.find("td") if "price" in td.cls()]
            if not n or not p:
                fail(f"{pg}: a tr.item lacks td.name or td.price")
            out.append((n[0].text(), p[0].text()))
    return out


def s_r2():
    r = rows("menu.html")
    if len(r) != 5:
        fail(f"{len(r)} tr.item rows, want 5")
    for (n, p), kw, v in zip(r, ("baguette", "croissant", "sourdough", "cinnamon", "carrot"), (1.2, 1.8, 4.5, 2.75, 3.6)):
        if kw not in n.lower() or money(p) is None or abs(money(p) - v) > 0.001:
            fail(f"row {n!r} / {p!r}, want {kw} {v}")


DAYS_EN = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
DAYS_ES = ["lunes", "martes", "miercoles", "jueves", "viernes", "sabado", "domingo"]


def hours_check(pg, days, closed):
    u = need(pg).find("ul", id="hours")
    if len(u) != 1:
        fail(f"{pg}: no <ul id=\"hours\">")
    lis = [li.text() for li in u[0].find("li")]
    if len(lis) != 7:
        fail(f"{pg}: {len(lis)} hours items, want 7")
    for li, d in zip(lis, days):
        if not fold(li).startswith(d):
            fail(f"{pg}: hours line {li!r} should start with {d}")
    for i in range(5):
        if not (re.search(r"\b0?7[:.]00", lis[i]) and re.search(r"\b18[:.]00", lis[i])):
            fail(f"{pg}: {lis[i]!r} is not 7:00-18:00")
    if not (re.search(r"\b0?8[:.]00", lis[5]) and re.search(r"\b14[:.]00", lis[5])):
        fail(f"{pg}: Saturday line {lis[5]!r}")
    if closed not in fold(lis[6]):
        fail(f"{pg}: Sunday line {lis[6]!r} should say {closed}")


def s_r3():
    hours_check("about.html", DAYS_EN, "closed")


FIELDS = ("name", "email", "message")


def form_check(pg):
    d = need(pg)
    f = d.find("form", id="contact-form")
    if len(f) != 1:
        fail(f"{pg}: no form#contact-form")
    for k in FIELDS:
        e = [x for x in f[0].find() if x.tag in ("input", "textarea") and x.attrs.get("id") == k and x.attrs.get("name") == k]
        if len(e) != 1:
            fail(f"{pg}: field with id and name {k} missing")
    em = [x for x in f[0].find("input") if x.attrs.get("id") == "email"][0]
    if em.attrs.get("type") != "email":
        fail(f"{pg}: email field is not type=email")
    if not [b for b in f[0].find() if (b.tag == "button" and b.attrs.get("type", "submit") == "submit") or (b.tag == "input" and b.attrs.get("type") == "submit")]:
        fail(f"{pg}: no submit button")
    for k in ("err-name", "err-email", "err-message", "form-ok"):
        if len(d.find(id=k)) != 1:
            fail(f"{pg}: no element #{k}")


def s_r4():
    form_check("contact.html")


def s_r6():
    for pg, en in zip(ES, EN):
        d = need(pg)
        h = d.find("html")
        if not h or h[0].attrs.get("lang", "").lower()[:2] != "es":
            fail(f"{pg}: <html lang=\"es\"> missing")
        t = d.find("title")
        if not t or "luna bakery" not in t[0].text().lower():
            fail(f"{pg}: title lacks Luna Bakery")
        if len(d.find("h1")) != 1:
            fail(f"{pg}: want one h1")
        if not [l for l in d.find("link") if "stylesheet" in l.attrs.get("rel", "") and text(target(pg, l.attrs.get("href", "")))]:
            fail(f"{pg}: its stylesheet link does not resolve to a file")
        order = []
        for a in nav_of(pg, d).find("a"):
            tg = target(pg, a.attrs.get("href", ""))
            if tg in ES and tg not in order:
                order.append(tg)
        if order != ES:
            fail(f"{pg}: nav links to {order}, want the Spanish pages {ES}")
    if len(rows("es/menu.html")) != 5:
        fail("es/menu.html: want 5 tr.item rows")
    if len(need("es/about.html").find("ul", id="hours")) != 1:
        fail("es/about.html: no ul#hours")
    form_check("es/contact.html")


def s_r7():
    for pg in EN + ES:
        a = need(pg).find("a", id="lang-switch")
        if len(a) != 1:
            fail(f"{pg}: want one a#lang-switch")
        tg = target(pg, a[0].attrs.get("href", ""))
        want = ("es/" + pg) if pg in EN else pg[3:]
        if tg != want:
            fail(f"{pg}: #lang-switch goes to {tg}, want {want}")
        label = fold(a[0].text())
        if ("espanol" if pg in EN else "english") not in label:
            fail(f"{pg}: #lang-switch says {a[0].text()!r}")


def s_r8():
    en, es = rows("menu.html"), rows("es/menu.html")
    if [money(p) for _, p in en] != [money(p) for _, p in es]:
        fail(f"es prices {[p for _, p in es]} differ from en {[p for _, p in en]}")
    if sum(1 for (a, _), (b, _) in zip(en, es) if fold(a) != fold(b)) < 3:
        fail("the Spanish menu names are not translated")
    hours_check("es/about.html", DAYS_ES, "cerrado")


EN_STOP = {"the", "and", "with", "for", "our", "your", "you", "are", "is", "we", "from", "this", "that", "of", "us", "to", "in", "at", "on"}
ES_STOP = {"de", "la", "el", "y", "en", "que", "con", "para", "los", "las", "un", "una", "por", "del", "nuestro", "nuestra", "te", "tu"}


def visible_words(pg):
    d = need(pg)
    body = d.find("body")[0]
    t = body.text().replace("Luna Bakery", " ")
    return re.findall(r"[a-záéíóúñü]+", t.lower())


def s_r9():
    for pg in ES:
        w = visible_words(pg)
        en = sorted({x for x in w if x in EN_STOP})
        if en:
            fail(f"{pg}: English words left: {en}")
    for pg in ("es/index.html", "es/menu.html", "es/about.html"):
        # one function word is enough: a short, fully translated page can have only "y" (5 Dec,
        # a correct translation failed at 2); untranslated text is caught by the English-word check above
        if sum(1 for x in visible_words(pg) if x in ES_STOP) < 1:
            fail(f"{pg}: hardly any Spanish function words; is it translated?")
    for pg in EN:
        if sum(1 for x in visible_words(pg) if x in EN_STOP) < 1 and pg != "menu.html":
            fail(f"{pg}: the English page lost its text?")


def s_r10():
    for pg in EN + ES:
        d = need(pg)
        anchors = d.find("a")
        if not anchors or "skip-link" not in anchors[0].cls() or anchors[0].attrs.get("href") != "#main":
            fail(f"{pg}: the first link must be <a class=\"skip-link\" href=\"#main\">")
        m = d.find("main", id="main")
        if len(m) != 1 or not m[0].find("h1"):
            fail(f"{pg}: want <main id=\"main\"> containing the h1")
        for im in d.find("img"):
            alt = im.attrs.get("alt")
            if alt is None or (not alt.strip() and im.attrs.get("role") != "presentation" and im.attrs.get("aria-hidden") != "true"):
                fail(f"{pg}: an <img> has no alt text")
        if pg.endswith("index.html") and not d.find("img"):
            fail(f"{pg}: the home page has no logo <img> with alt text")
        level, bad = 0, None
        for n in d.walk():
            if re.fullmatch(r"h[1-6]", n.tag):
                lv = int(n.tag[1])
                if lv > level + 1:
                    bad = f"{n.tag} after h{level}"
                level = lv
        if bad:
            fail(f"{pg}: heading levels skip ({bad})")
        if not (nav_of(pg, d).attrs.get("aria-label") or "").strip():
            fail(f"{pg}: <nav> has no aria-label")
    for pg in ("contact.html", "es/contact.html"):
        d = need(pg)
        for k in FIELDS:
            lab = [l for l in d.find("label") if l.attrs.get("for") == k and l.text()]
            if not lab:
                fail(f"{pg}: no <label for=\"{k}\"> with text")
            e = d.find(id=k)[0]
            if e.tag not in ("input", "textarea"):
                fail(f"{pg}: #{k} is not a field")
            ee = d.find(id="err-" + k)[0]
            if ee.attrs.get("role") not in ("alert", "status") and "aria-live" not in ee.attrs:
                fail(f"{pg}: #err-{k} is not announced (role=alert or aria-live)")


def s_r12():
    for pg in EN + ES:
        d = need(pg)
        if "$" in d.text() or "$" in " ".join(d.find("body")[0].parts):
            fail(f"{pg}: a dollar sign is still on the page")
    for pg, kind in (("menu.html", "en"), ("es/menu.html", "es")):
        for (n, p), v in zip(rows(pg), ("1.20", "1.80", "4.50", "2.75", "3.60")):
            v2 = v if kind == "en" else v.replace(".", ",")
            if not (re.fullmatch(r"€\s?" + re.escape(v2), p.strip()) or re.fullmatch(re.escape(v2) + r"\s?€", p.strip())):
                fail(f"{pg}: price {p!r} for {n}, want euros like {v2} €")


def with_node(rid, fn):
    def run_():
        w = fn()
        if w:
            return w
        ok, why = NODE.get(rid, (False, "check did not run")) if "_crash" not in NODE else (False, NODE["_crash"][1])
        return None if ok else why
    return run_


def main():
    global NODE
    with static_server() as port:
        NODE = node("_pw.js", port, timeout=150)
    req("R1", s_r1)
    req("R2", s_r2)
    req("R3", s_r3)
    req("R4", with_node("R4", s_r4))
    req("R5", with_node("R5", lambda: None))
    req("R6", s_r6)
    req("R7", s_r7)
    req("R8", s_r8)
    req("R9", with_node("R9", s_r9))
    req("R10", with_node("R10", s_r10))
    req("R11", with_node("R11", lambda: None))
    req("R12", s_r12)


main()
finish(claims_from("DONE.md", "R"))
