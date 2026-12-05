#!/usr/bin/env python3
"""Per-kind definition-of-done gates. Usage: gate.py <game3d|pwa|site|webapp|stats> <project-folder>

Standard library only; browser checks run kits/gates/browser.js with Node Playwright and are skipped,
with a message, when Node or Playwright is missing. Last line: PASS, or FAIL <reasons>. Exit 0/1.
"""
import contextlib, html.parser, json, os, re, shutil, socket, subprocess, sys, tempfile, time
from pathlib import Path
from urllib.parse import urlparse, unquote

HERE = Path(__file__).resolve().parent
KINDS = ("game3d", "pwa", "site", "webapp", "stats")


# ---------- helpers ----------
def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@contextlib.contextmanager
def serve(folder):
    port = free_port()
    p = subprocess.Popen([sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1"],
                         cwd=folder, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        end = time.time() + 10
        while time.time() < end:
            with socket.socket() as s:
                if s.connect_ex(("127.0.0.1", port)) == 0:
                    break
            time.sleep(0.1)
        yield f"http://127.0.0.1:{port}/"
    finally:
        p.kill()
        p.wait()


def browser(mode, folder, page="index.html"):
    """Returns ({id: (ok, why)}, skip_message_or_None)."""
    if not shutil.which("node"):
        return {}, "node not found: browser checks skipped"
    env = dict(os.environ)
    env.setdefault("NODE_PATH", "/usr/local/lib/node_modules_global")
    with serve(folder) as url:
        p = subprocess.run(["node", str(HERE / "browser.js"), mode, url + page],
                           capture_output=True, text=True, timeout=120, env=env)
    res = {}
    for line in p.stdout.splitlines():
        try:
            o = json.loads(line)
            res[o["id"]] = (bool(o["ok"]), o.get("why", ""))
        except (ValueError, KeyError):
            pass
    if "_skip" in res:
        return {}, "playwright not installed: browser checks skipped"
    if not res:
        res["_crash"] = (False, (p.stderr or "browser script printed nothing")[-200:])
    return res, None


def project_json(folder):
    try:
        return json.loads((Path(folder) / ".brain" / "project.json").read_text())
    except (OSError, ValueError):
        return {}


def web_root(folder):
    for sub in ("", "public", "dist", "build", "site", "docs"):
        if (Path(folder) / sub / "index.html").is_file():
            return Path(folder) / sub
    return None


class Page(html.parser.HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.imgs_no_alt, self.lang, self.styles, self.manifest, self._style = [], [], None, [], None, False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.lang = (a.get("lang") or "").strip() or None
        elif tag == "a" and a.get("href"):
            self.links.append(a["href"])
        elif tag == "img" and not (a.get("alt") or "").strip() and a.get("alt") != "":
            self.imgs_no_alt.append(a.get("src", "?"))
        elif tag == "link" and "manifest" in (a.get("rel") or ""):
            self.manifest = a.get("href")
        elif tag == "style":
            self._style = True
        if tag in ("body", "html") and a.get("style"):
            self.styles.append("body{" + a["style"] + "}")

    def handle_endtag(self, tag):
        if tag == "style":
            self._style = False

    def handle_data(self, data):
        if self._style:
            self.styles.append(data)


def parse(path):
    p = Page()
    p.feed(Path(path).read_text(errors="replace"))
    return p


# ---------- contrast ----------
NAMED = {"white": "#ffffff", "black": "#000000", "gray": "#808080", "grey": "#808080", "red": "#ff0000",
         "silver": "#c0c0c0", "navy": "#000080", "yellow": "#ffff00", "blue": "#0000ff", "green": "#008000"}


def rgb(v):
    v = NAMED.get(v.strip().lower(), v.strip().lower())
    m = re.fullmatch(r"#([0-9a-f]{3}|[0-9a-f]{6})", v)
    if m:
        h = m.group(1)
        h = "".join(c * 2 for c in h) if len(h) == 3 else h
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    m = re.fullmatch(r"rgba?\(\s*(\d+)[,\s]+(\d+)[,\s]+(\d+).*\)", v)
    return tuple(int(x) for x in m.groups()) if m else None


def contrast(a, b):
    def lum(c):
        ch = [x / 255 for x in c]
        ch = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in ch]
        return 0.2126 * ch[0] + 0.7152 * ch[1] + 0.0722 * ch[2]
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def body_colors(css):
    fg = bg = None
    for sel, body in re.findall(r"([^{}]+)\{([^}]*)\}", css):
        if not re.search(r"(^|[\s,])(body|html|:root)\b", sel.strip()):
            continue
        for prop, val in re.findall(r"([\w-]+)\s*:\s*([^;]+)", body):
            val = val.strip().split("!")[0].strip()
            if prop == "color":
                fg = rgb(val) or fg
            elif prop in ("background", "background-color"):
                bg = rgb(val.split()[0]) or bg
    return fg, bg


# ---------- gates ----------
def gate_site(folder):
    fails, notes = [], []
    root = web_root(folder) or Path(folder)
    pages = sorted(p for p in root.rglob("*.html") if ".brain" not in p.parts and "node_modules" not in p.parts)
    if not pages:
        return ["no .html pages"], notes
    rel = {p.relative_to(root).as_posix() for p in pages}
    for page in pages:
        name = page.relative_to(root).as_posix()
        p = parse(page)
        if not p.lang:
            fails.append(f"{name}: no lang attribute")
        for src in p.imgs_no_alt:
            fails.append(f"{name}: img {src} has no alt")
        for href in p.links:
            u = urlparse(href)
            if u.scheme or u.netloc or href.startswith(("#", "mailto:", "tel:", "javascript:")):
                continue
            target = (page.parent / unquote(u.path)).resolve() if not u.path.startswith("/") else (root / unquote(u.path).lstrip("/")).resolve()
            if target.is_dir():
                target = target / "index.html"
            if not target.exists():
                fails.append(f"{name}: broken link {href}")
        css = "\n".join(p.styles)
        for sheet in re.findall(r'<link[^>]+href="([^"]+\.css)"', page.read_text(errors="replace")):
            f = page.parent / sheet
            if f.is_file():
                css += "\n" + f.read_text(errors="replace")
        fg, bg = body_colors(css)
        if fg and bg:
            r = contrast(fg, bg)
            if r < 4.5:
                fails.append(f"{name}: body text contrast {r:.1f}:1 is below 4.5:1")
        else:
            notes.append(f"{name}: contrast not computable")
    sm = root / "sitemap.xml"
    if not sm.is_file():
        fails.append("no sitemap.xml")
    else:
        locs = {urlparse(u).path.lstrip("/") for u in re.findall(r"<loc>\s*([^<]+?)\s*</loc>", sm.read_text())}
        locs |= {l + "index.html" if (l.endswith("/") or l == "") else l for l in locs}
        for r_ in sorted(rel):
            if r_ not in locs and not (r_ == "404.html"):
                fails.append(f"sitemap.xml does not list {r_}")
    return fails, notes


def gate_pwa(folder):
    fails, notes = [], []
    root = web_root(folder)
    if not root:
        return ["no index.html"], notes
    p = parse(root / "index.html")
    if not p.manifest:
        fails.append("index.html does not link a manifest")
        mpath = root / "manifest.json"
    else:
        mpath = root / urlparse(p.manifest).path.lstrip("/")
    try:
        man = json.loads(mpath.read_text())
    except (OSError, ValueError) as e:
        return fails + [f"manifest unreadable: {e.__class__.__name__}"], notes
    for k in ("name", "short_name", "start_url", "display", "icons"):
        if not man.get(k):
            fails.append(f"manifest has no {k}")
    sizes = set()
    for icon in man.get("icons") or []:
        src = (mpath.parent / urlparse(icon.get("src", "")).path) if not icon.get("src", "").startswith("/") else root / icon["src"].lstrip("/")
        if not src.is_file():
            fails.append(f"icon {icon.get('src')} is missing")
        else:
            sizes |= set((icon.get("sizes") or "").split())
    for need in ("192x192", "512x512"):
        if need not in sizes:
            fails.append(f"no {need} icon (installable needs it)")
    if "serviceWorker" not in "".join(f.read_text(errors="replace") for f in root.rglob("*.js")) + (root / "index.html").read_text(errors="replace"):
        fails.append("no serviceWorker.register call")
    res, skip = browser("pwa", root)
    if skip:
        notes.append(skip)
    for k, (ok, why) in res.items():
        if not ok:
            fails.append(f"{k}: {why}")
    return fails, notes


def gate_game3d(folder):
    root = web_root(folder)
    if not root:
        return ["no index.html"], []
    res, skip = browser("game3d", root)
    fails = [f"{k}: {why}" for k, (ok, why) in res.items() if not ok]
    return fails, [skip] if skip else []


def gate_webapp(folder):
    fails, notes = [], []
    cmds = (project_json(folder).get("commands") or {})
    cmd = cmds.get("check_full") or cmds.get("check_fast") or project_json(folder).get("test")
    if cmd:
        try:
            p = subprocess.run(cmd, shell=True, cwd=folder, capture_output=True, text=True, timeout=600)
            if p.returncode != 0:
                tail = [l for l in (p.stdout + p.stderr).splitlines() if l.strip()]
                fails.append(f"tests failed ({cmd}): {tail[-1] if tail else 'exit ' + str(p.returncode)}")
        except subprocess.TimeoutExpired:
            fails.append(f"tests timed out ({cmd})")
    else:
        notes.append("no test command in .brain/project.json")
    root = web_root(folder)
    if not root:
        notes.append("no static index.html: smoke load skipped")
    else:
        res, skip = browser("smoke", root)
        if skip:
            notes.append(skip)
        fails += [f"{k}: {why}" for k, (ok, why) in res.items() if not ok]
    return fails, notes


NUM = re.compile(r"(?<![\w.])-?\d[\d,]*(?:\.\d+)?%?")


def numbers(text):
    out = set()
    for m in NUM.findall(text):
        n = m.rstrip("%").replace(",", "")
        try:
            float(n)
        except ValueError:
            continue
        out.add(n)
    return out


def gate_stats(folder):
    folder = Path(folder)
    fails, notes = [], []
    rep, outs = folder / "REPORT.md", folder / "outputs"
    if not rep.is_file():
        return ["no REPORT.md"], notes
    if not outs.is_dir() or not any(outs.rglob("*")):
        return ["no files under outputs/"], notes
    have = set()
    for f in outs.rglob("*"):
        if f.is_file():
            have |= numbers(f.read_text(errors="replace"))
    text = re.sub(r"^#.*$", "", rep.read_text(), flags=re.M)  # headings carry section numbers
    for n in sorted(numbers(text)):
        if len(n.lstrip("-").replace(".", "")) < 2:
            continue  # single digits: list markers, counts in prose
        if n not in have and not any(h.startswith(n) and "." in h for h in have):
            fails.append(f"REPORT.md number {n} is in no file under outputs/")
    cmd = (project_json(folder).get("commands") or {}).get("run")
    if not cmd:
        for cand in ("run.py", "analysis.py", "make_outputs.py", "main.py", "scripts/run.py"):
            if (folder / cand).is_file():
                cmd = f"{sys.executable} {cand}"
                break
    if not cmd:
        fails.append("no script to regenerate outputs (commands.run, run.py, analysis.py or main.py)")
        return fails, notes
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp) / "p"
        shutil.copytree(folder, copy, ignore=shutil.ignore_patterns(".git", "node_modules"))
        before = sorted(f.relative_to(outs).as_posix() for f in outs.rglob("*") if f.is_file())
        shutil.rmtree(copy / "outputs")
        p = subprocess.run(cmd, shell=True, cwd=copy, capture_output=True, text=True, timeout=600)
        if p.returncode != 0:
            fails.append(f"'{cmd}' failed: {(p.stderr.strip().splitlines() or ['exit ' + str(p.returncode)])[-1]}")
        else:
            after = sorted(f.relative_to(copy / "outputs").as_posix() for f in (copy / "outputs").rglob("*") if f.is_file()) if (copy / "outputs").is_dir() else []
            missing = [f for f in before if f not in after]
            if missing:
                fails.append(f"'{cmd}' did not regenerate outputs/{', outputs/'.join(missing)}")
    return fails, notes


def main(argv):
    if len(argv) != 2 or argv[0] not in KINDS:
        print(f"usage: gate.py <{'|'.join(KINDS)}> <project-folder>")
        print("FAIL usage")
        return 1
    kind, folder = argv
    if not Path(folder).is_dir():
        print(f"FAIL {folder} is not a folder")
        return 1
    fails, notes = globals()["gate_" + kind](folder)
    for n in notes:
        print("note:", n)
    for f in fails:
        print("-", f)
    print("PASS" if not fails else "FAIL " + "; ".join(fails))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
