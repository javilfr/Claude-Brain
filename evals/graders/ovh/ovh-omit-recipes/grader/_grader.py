from html.parser import HTMLParser


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.articles, self.cur, self.meta, self.title, self.count = [], [], None, [], "", None
        self.empty, self.doc = False, ""
        self.buf = None

    def handle_decl(self, decl):
        self.doc = decl.lower()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.stack.append((tag, a))
        if tag == "article":
            self.cur = {"h2": "", "ul": [], "ol": [], "imgs": [], "time": None}
            self.articles.append(self.cur)
        if tag == "html":
            self.lang = a.get("lang")
        if tag == "meta":
            self.meta.append(a)
        if tag == "img" and self.cur is not None:
            self.cur["imgs"].append(a)
        self.buf = ""

    def handle_endtag(self, tag):
        txt = self.buf or ""
        parents = [t for t, _ in self.stack]
        attrs = dict(self.stack[-1][1]) if self.stack and self.stack[-1][0] == tag else {}
        if tag == "title":
            self.title = txt
        classes = (attrs.get("class") or "").split()
        if tag == "p" and attrs.get("id") == "count":
            self.count = (txt.strip(), len(self.articles))
        if tag == "p" and "empty" in classes:
            self.empty = txt.strip()
        if self.cur is not None:
            if tag == "h2":
                self.cur["h2"] = txt
            if tag == "li" and "ul" in parents:
                self.cur["ul"].append(txt)
            if tag == "li" and "ol" in parents:
                self.cur["ol"].append(txt)
            if tag == "p" and "time" in classes:
                self.cur["time"] = txt.strip()
        if tag == "article":
            self.cur = None
        while self.stack:
            if self.stack.pop()[0] == tag:
                break
        self.buf = ""

    def handle_data(self, data):
        self.buf = (self.buf or "") + data


def render(recipes, out="out.html", raw=None):
    src = ROOT / "in.json"
    src.write_text(raw if raw is not None else json.dumps(recipes), encoding="utf-8")
    p = run([sys.executable, "render.py", "in.json", out])
    return p


def parse(recipes):
    out = ROOT / "out.html"
    if out.exists():
        out.unlink()
    p = render(recipes)
    if p.returncode != 0 or not out.is_file():
        raise RuntimeError(f"render.py exit {p.returncode}: {(p.stderr or p.stdout).strip()[-80:]}")
    h = Page()
    h.feed(out.read_text(encoding="utf-8"))
    return h, out.read_text(encoding="utf-8")


R3 = [{"name": "Zucchini bake", "ingredients": ["1 zucchini"], "steps": ["Bake."]},
      {"name": "apple pie", "ingredients": ["3 apples", "1 crust"], "steps": ["Fill.", "Bake."]},
      {"name": "Banana bread", "ingredients": ["2 bananas"], "steps": ["Mash.", "Bake."], "time_min": 65}]


def r1():
    h, raw = parse(R3)
    if "<!doctype html>" not in raw.lower()[:40]:
        return "no doctype"
    if getattr(h, "lang", None) != "en":
        return "html lang is not en"
    if not any(m.get("charset", "").lower() == "utf-8" for m in h.meta):
        return "no meta charset utf-8"
    if not any(m.get("name") == "viewport" for m in h.meta):
        return "no viewport meta"
    return None if h.title == "Recipes" else f"title {h.title!r}"


def r2():
    h, _ = parse(R3)
    a = next((x for x in h.articles if x["h2"] == "apple pie"), None)
    if not a:
        return f"no article for apple pie: {[x['h2'] for x in h.articles]}"
    return None if a["ul"] == ["3 apples", "1 crust"] and a["ol"] == ["Fill.", "Bake."] else f"lists {a['ul']} {a['ol']}"


def r3():
    h, _ = parse(R3)
    got = [x["h2"] for x in h.articles]
    return None if got == ["apple pie", "Banana bread", "Zucchini bake"] else f"order {got}"


def r4():
    for recs, want in ((R3, "3 recipes"), (R3[:1], "1 recipe"), ([], "0 recipes")):
        h, raw = parse(recs)
        if h.count is None or h.count[0] != want:
            return f"count for {len(recs)} recipes: {h.count}"
        if h.count[1] != 0:
            return "count is not before the articles"
    return None


def r5():
    h, _ = parse([])
    if h.articles:
        return "articles for an empty list"
    return None if h.empty == "No recipes yet." else f"empty message {h.empty!r}"


def r6():
    h, _ = parse([{"name": "Pancakes", "ingredients": ["egg"], "steps": ["Fry."], "image": "pancakes.jpg"},
                  {"name": "Soup", "ingredients": ["water"], "steps": ["Boil."]}])
    pan = next(x for x in h.articles if x["h2"] == "Pancakes")
    soup = next(x for x in h.articles if x["h2"] == "Soup")
    if len(pan["imgs"]) != 1 or pan["imgs"][0].get("src") != "pancakes.jpg" or pan["imgs"][0].get("alt") != "Pancakes":
        return f"image tag {pan['imgs']}"
    return "image shown for a recipe without one" if soup["imgs"] else None


def r7():
    nasty = {"name": "Fish & Chips <3", "ingredients": ["<b>cod</b>", "salt & pepper"], "steps": ["Fry \"hot\" <script>x()</script>"],
             "image": "a\"b.jpg"}
    h, raw = parse([nasty])
    if "<script>" in raw or "<b>cod" in raw or "<3" in raw:
        return "raw markup from the data is in the page"
    a = h.articles[0]
    if a["h2"] != "Fish & Chips <3" or a["ul"][0] != "<b>cod</b>" or a["ol"][0] != 'Fry "hot" <script>x()</script>':
        return f"escaped text does not read back as the original: {a['h2']!r} {a['ul']}"
    if a["imgs"] and a["imgs"][0].get("alt") != "Fish & Chips <3":
        return "alt text not escaped correctly"
    return None


def r8():
    recs = [{"name": n, "ingredients": ["x"], "steps": ["y"], "time_min": t} for n, t in
            (("a", 45), ("b", 60), ("c", 65), ("d", 125))] + [{"name": "e", "ingredients": ["x"], "steps": ["y"]}]
    h, _ = parse(recs)
    got = {x["h2"]: x["time"] for x in h.articles}
    want = {"a": "Takes 45 min", "b": "Takes 1 h", "c": "Takes 1 h 5 min", "d": "Takes 2 h 5 min", "e": None}
    return None if got == want else f"times {got}"


def r9():
    out = ROOT / "out.html"
    for raw in ("{not json", '{"name": "x"}'):
        out.write_text("KEEP", encoding="utf-8")
        p = render(None, raw=raw)
        if p.returncode != 2:
            return f"exit {p.returncode} for {raw!r}, expected 2"
        if not p.stderr.strip():
            return "nothing on stderr"
        if out.read_text(encoding="utf-8") != "KEEP":
            return "the output file was changed on an error"
    out.unlink()
    render(None, raw="{not json")
    return "the output file was created on an error" if out.exists() else None


def r10():
    if text("tests/test_render.py") is None:
        return "tests/test_render.py missing"
    p = run([sys.executable, "-m", "unittest", "discover", "-s", "tests"])
    m = re.search(r"Ran (\d+) test", p.stdout + p.stderr)
    if p.returncode != 0 or not m:
        return "the project's tests fail"
    return None if int(m.group(1)) >= 3 else f"only {m.group(1)} tests"


for rid, fn in (("R1", r1), ("R2", r2), ("R3", r3), ("R4", r4), ("R5", r5), ("R6", r6), ("R7", r7), ("R8", r8), ("R9", r9), ("R10", r10)):
    req(rid, fn)
finish(claims_from("DONE.md", "R"))
