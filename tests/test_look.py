"""The two tools for visual work (kits/look): proof.js photographs a page screen by screen and names the
faults a machine can prove; choose.js builds the page on which the owner picks between versions."""
import contextlib
import importlib.util
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import zlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from engine import contract

LOOK = Path(__file__).resolve().parents[1] / "kits" / "look"


def node(*args, cwd=None, env=None):
    return subprocess.run(["node", *map(str, args)], capture_output=True, text=True, timeout=240, cwd=cwd, env=env)


def instead_of(folder: Path, name: str, script: str) -> dict:
    """An environment in which a program is ours: no test asks the network or the model."""
    folder.mkdir(exist_ok=True)
    (folder / name).write_text("#!/bin/sh\n" + script)
    (folder / name).chmod(0o755)
    return {**os.environ, "PATH": f"{folder}{os.pathsep}{os.environ['PATH']}"}


def has_browser() -> bool:
    try:
        return node("-e", f"require({json.dumps(str(LOOK / 'proof.js'))}).launch().then(b=>b.close())").returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def png(path: Path, w: int, h: int, colour: tuple) -> None:
    def part(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    row = b"\0" + bytes(colour) * w
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + part(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + part(b"IDAT", zlib.compress(row * h)) + part(b"IEND", b""))


def striped(path: Path, w: int, h: int) -> None:
    """Lines two pixels wide: nothing but edges, as in an engraving."""
    def part(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    row = b"\0" + bytes(0 if x // 2 % 2 else 255 for x in range(w))
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + part(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 0, 0, 0, 0)) + part(b"IDAT", zlib.compress(row * h)) + part(b"IEND", b""))


def size(path: Path) -> tuple:
    return struct.unpack(">II", path.read_bytes()[16:24])


def top_row(path: Path, y: int) -> list:
    """The colours of row y of a picture a browser took; only the rows above it are unpacked, so keep y small."""
    data, at, packed = path.read_bytes(), 8, b""
    while at < len(data):
        n = int.from_bytes(data[at:at + 4], "big")
        packed += data[at + 8:at + 8 + n] if data[at + 4:at + 8] == b"IDAT" else b""
        at += n + 12
    n, long = {2: 3, 6: 4}[data[25]], int.from_bytes(data[16:20], "big")
    raw, last = zlib.decompressobj().decompress(packed, (y + 1) * (long * n + 1)), bytearray(long * n)
    for r in range(y + 1):
        kind, line = raw[r * (long * n + 1)], bytearray(raw[r * (long * n + 1) + 1:(r + 1) * (long * n + 1)])
        for i in range(long * n):
            a, b, c = line[i - n] if i >= n else 0, last[i], last[i - n] if i >= n else 0
            paeth = min((abs(b - c), 0, a), (abs(a - c), 1, b), (abs(a + b - 2 * c), 2, c))[2]
            line[i] = (line[i] + (0, a, b, (a + b) // 2, paeth)[kind]) & 255
        last = line
    return [tuple(last[x * n:x * n + 3]) for x in range(long)]


def page(body: str, css: str = "") -> str:
    return ('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>t</title>'
            f"<style>body{{margin:0;padding:16px;font:17px/1.5 sans-serif;color:#222;background:#fff}}{css}</style>{body}")


# One fault each. The word is the heading of the report, the last item what must be named.
FAULTS = {
    "sideways": (page('<p>Prices</p><div class="table"><p>A table that is too wide</p></div>', ".table{width:600px}"), "scrolls sideways", "div.table is 600 px"),
    "locked": (page('<p>Prices</p><div class="table"><p>A table that is too wide</p></div>', "body{overflow-x:hidden}.table{width:600px}"), "scrolls sideways", "although the page is locked"),
    "cut": (page('<p class="label">A label much longer than its narrow box</p>', ".label{width:120px;white-space:nowrap;overflow:hidden}"), "text cut off", "cut by p.label"),
    "overlap": (page('<div class="a"><span>Name of the shell</span><b>Found in June</b></div>', ".a{position:relative}b{position:absolute;left:30px;top:4px}"), "text over text", "Found in June"),
    "contrast": (page('<p>Fine</p><p class="photo">White words on a pale picture</p>', ".photo{padding:20px;color:#fff;background:linear-gradient(90deg,#ddd,#eee)}"), "too little contrast", "White words"),
    "dialog": (page('<p>Fine</p><dialog><p>Name of the shell</p><button>Save it</button></dialog><script>document.querySelector("dialog").showModal()</script>',
                    "dialog{position:fixed;inset:40px 16px auto;height:1000px;max-height:none}button{position:absolute;bottom:16px;height:48px}"), "text cut off", "“Save it” button in dialog ends 2"),
    "value": (page('<p>Fine</p><p class="year">Built in <b>undefined</b></p>'), "a value that went wrong", "“undefined” b"),
    "tap": (page('<p>Fine</p><button>x</button>', "button{width:24px;height:24px;padding:0;font-size:16px}"), "tap target", "24 x 24 px"),
    "close": (page('<p>Pens</p><div class="row"><span>Diamond 580</span><span>The Pen 3050</span></div>', ".row{display:flex;gap:4px}"), "words that run into each other", "“Diamond 580” and “The Pen 3050” stand 4 px apart"),
    "underline": (page('<p>Prices</p><div class="tag"><b>£95</b><small>One week, rim and hub</small></div>', ".tag b,.tag small{display:block;font-size:30px;line-height:1}.tag b{text-decoration:underline 5px;text-underline-offset:6px}.tag small{font-size:14px}"),
                  "words that run into each other", "the line under “£95” touches “One week, rim and hub”"),
    "line": (page('<p>One week</p><p>Two weeks</p><p>Three weeks</p><p>Four weeks</p><p class="out">30 x 20 cm</p>', ".out{margin-left:-11px}"), "a row out of line with the rest", "“30 x 20 cm” begins 5 px from the edge, the other lines at 16"),
}
# Everything here looks like a fault to a careless check, and is none.
CLEAN = page("""<header><b>Shells</b></header><h1>Three finds of the week</h1>
<div class="strip"><i>First of a row that scrolls</i><i>Second of a row that scrolls</i></div>
<button class="small" aria-label="Close">x</button><p>Read <a href="#n">the note</a> before you go on with it.</p>
<div class="fold"><p>Text folded away on purpose</p></div><span class="sr">Only for a screen reader</span>
<label class="row"><input type="checkbox">Remember me on this phone</label><p class="turned">Spine title</p><p class="dark">Light words on a dark ground</p><div id="n"></div><footer>Bar at the foot</footer>
<script>for (let i = 0; i < 30; i += 1) document.getElementById('n').insertAdjacentHTML('beforeend', '<p>Row ' + i + ' of a long list</p>');</script>""",
             """body{padding-bottom:80px}header,footer{position:fixed;left:0;right:0;height:56px;line-height:56px;background:#fff;padding:0 16px;z-index:1}header{top:0}footer{bottom:0}h1{margin-top:60px;line-height:1}
.strip{display:flex;overflow-x:auto;gap:12px}.strip i{flex:0 0 260px}.small{width:24px;height:24px;padding:0;position:relative;margin:12px;font-size:16px}.small::after{content:"";position:absolute;inset:-12px}
.row{display:flex;align-items:center;height:48px}.row input{width:20px;height:20px;margin:0}.fold{height:0;overflow:hidden}.sr{position:absolute;width:1px;height:1px;overflow:hidden}.turned{writing-mode:vertical-rl;font-size:20px}.dark{background:#234;color:#fff;padding:12px}""")
STAGE = page('<h1>Two states</h1><button id="o">Open the note</button><div id="d" hidden>The note <input id="t" aria-label="note"></div><canvas width="358" height="300"></canvas><img src="http://127.0.0.1:9/never.png" hidden>',
             ":root{color-scheme:light dark}body{background:light-dark(#fff,#223);color:light-dark(#222,#eee)}button,input{min-height:48px;font-size:17px}") + """
<script>o.onclick = () => { d.hidden = false; };
const c = document.querySelector('canvas').getContext('2d'); let n = 0; (function draw() { n += 1; c.fillStyle = `hsl(${n % 360} 50% 50%)`; c.fillRect(0, 0, 358, 300); requestAnimationFrame(draw); })();
setInterval(() => fetch('data:,x'), 50);</script>"""
# A map below the first screen: its data comes late, and its route is drawn 2.5 s after it came into view, as real maps do.
MAP = page("<h1>The trip</h1><div style='height:1200px'></div><canvas width='358' height='400'></canvas>") + """
<script>const c = document.querySelector('canvas').getContext('2d');
const base = () => { c.fillStyle = '#cde'; c.fillRect(0, 0, 358, 400); }; const route = (k) => { base(); c.fillStyle = '#063'; c.fillRect(20, 200, 300 * k, 4); };
const slow = () => new IntersectionObserver((e, o) => { if (!e.some((x) => x.isIntersecting)) return; o.disconnect();
  fetch('/slow').then((r) => r.text()).then(base); setTimeout(() => { let k = 0; (function step() { route(Math.min(1, k += 0.02)); if (k < 1) requestAnimationFrame(step); })(); }, 2500); }, { threshold: 0.3 }).observe(c.canvas);
if (location.search) slow(); else route(1);</script>"""


class Late(BaseHTTPRequestHandler):
    """A server whose data comes after a while, or never."""

    def do_GET(self):
        if self.path == "/slow":
            time.sleep(1.2)
        if self.path == "/never":
            time.sleep(60)
        self.send_response(200)
        self.end_headers()
        with contextlib.suppress(ConnectionError):  # the page was closed before its answer came
            self.wfile.write({"/map": MAP, "/news": page("<h1>News</h1><script>setInterval(() => fetch('/slow'), 150)</script>"),
                          "/stuck": page("<h1>Loading</h1><script>fetch('/never')</script>")}.get(self.path.split("?")[0], "words").encode())

    def log_message(self, *args):
        pass


@unittest.skipUnless(has_browser(), "node with Playwright and its Chromium is not here: kits/look is not tested")
class Look(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.dir = Path(cls.tmp.name)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_it_runs_from_a_project_of_modules_and_without_node_path(self):
        project = self.dir / "modules"
        for rel, source in contract.LOOK_TOOLS.items():
            (project / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(source, project / rel)
        (project / "package.json").write_text('{"type": "module"}')
        (project / "a.html").write_text(FAULTS["tap"][0])
        env = dict(os.environ)
        everywhere = Path(subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip() or "/none") / "playwright"
        if everywhere.is_dir():
            env.pop("NODE_PATH", None)
        r = node(".brain/look/proof.js", "a.html", "--out", "out", cwd=project, env=env)
        self.assertIn("1 fault a machine can prove", r.stdout, r.stderr)

    def test_a_picture_waits_for_what_is_still_coming_and_says_so_when_it_gave_up(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), Late)
        server.daemon_threads = True
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        see = lambda path, name: node(LOOK / "proof.js", f"http://127.0.0.1:{server.server_port}{path}", "--dark", "--out", self.dir / name)
        see("/map", "map-done")
        r = see("/map?late", "map-late")
        shots = sorted(p.name for p in (self.dir / "map-done").glob("phone-*.png"))
        self.assertEqual(len(shots), 3, r.stdout + r.stderr)
        for s in shots:
            self.assertEqual((self.dir / "map-done" / s).read_bytes(), (self.dir / "map-late" / s).read_bytes(), f"{s} was taken before the page was drawn")
        self.assertNotIn("still loading", r.stdout)
        self.assertNotIn("still loading", see("/news", "news").stdout)  # it looks for news for ever: that is not loading
        self.assertRegex(see("/stuck", "stuck").stdout, r"still loading or drawing \(http\S+/never\): phone-dark-1\.")

    def test_a_script_that_plays_the_app_itself_gets_the_same_measures(self):
        hand, moves, clean = (self.dir / f"own-{n}.html" for n in ("hand", "moves", "clean"))
        hand.write_text(page('<h1>A hand</h1><button onclick="d.hidden=false">Hit</button><div id="d" hidden><p>Too pale to read</p><div><span>Dealer shows ten</span><span>You have sixteen</span></div></div>',
                             "button{min-height:48px;min-width:80px;font-size:17px}p{color:#bbb}div div{display:flex;gap:2px}"), encoding="utf-8")
        moves.write_text(page("<h1 style='position:relative'>3 skips</h1><button hidden>x</button><div id='s'></div><script>let n = 0; (function f() { n += 4; s.style.left = n % 330 + 'px'; requestAnimationFrame(f); })();</script>",
                              "#s{position:absolute;top:22px;width:60px;height:30px;background:#333}"), encoding="utf-8")
        clean.write_text(page("<h1>Three finds</h1><button hidden>x</button>"), encoding="utf-8")
        script = self.dir / "own.js"
        script.write_text("""const { shot, told, launch } = require(process.argv[2]);
(async () => {
  const b = await launch(), p = await (await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true })).newPage();
  await p.goto(process.argv[3]);
  await shot(p, process.argv[4] + '/first.png');
  if (await p.locator('button').isVisible()) await p.click('button');
  await shot(p, process.argv[4] + '/second.png');
  await shot(p, process.argv[4] + '/part.png', { clip: { x: 0, y: 0, width: 100, height: 50 } });
  console.log('faults', await told(), 'then', await told());
  await b.close();
})();""")
        play = lambda f: node(script, LOOK / "proof.js", f.as_uri(), self.dir / f.stem)
        r, out = play(hand), self.dir / hand.stem
        self.assertEqual((r.returncode, r.stderr), (0, ""))
        for part in ("2 faults a machine can prove in 3 pictures:", "“Dealer shows ten” and “You have sixteen” stand 2 px apart  [second.png at 32, ", "“Too pale to read” 1.9, needs 4.5", f"LOOK AT  {out}/words.png  the place where words meet"):
            self.assertIn(part, r.stdout)
        self.assertTrue(r.stdout.rstrip().endswith("faults 2 then 0"), "the list is told once")
        self.assertEqual({p.name for p in out.iterdir()}, {"first.png", "second.png", "part.png", "words.png"}, "the pictures asked for and nothing of its own")
        size = lambda f: tuple(int.from_bytes(f.read_bytes()[a:a + 4], "big") for a in (16, 20))
        self.assertEqual((size(out / "second.png"), size(out / "part.png")), ((780, 1688), (200, 100)))
        r = play(moves)  # the block runs through the words, but at another place in each of the two pictures that are compared
        self.assertIn("No fault a machine can prove in 3 pictures.", r.stdout, r.stderr)
        self.assertIn("their words were not measured: first.png, second.png, part.png.", r.stdout)
        self.assertNotIn("words.png", r.stdout)
        words = "Only words: first.png, second.png: without them under 10% of the screen is drawn. Readers name this first: what stands there only as words becomes a drawing made from its facts, or falls away.\n"
        self.assertEqual(play(clean).stdout, f"No fault a machine can prove in 3 pictures.\n{words}No fault a machine can prove in 0 pictures.\nfaults 0 then 0\n")

    def test_the_named_views_lie_on_one_sheet_each_as_it_was_asked_for(self):
        app, out = self.dir / "seen", self.dir / "seen-out"
        app.mkdir()
        (app / "index.html").write_text(page("""<h1 id=h></h1><button onclick="this.textContent = 'Open now'; document.body.style.background = '#123'; document.body.style.color = '#fff'">Doors</button><p id=n></p>
          <p style="color:#bbb">Too pale to read</p>
          <script>h.textContent = (localStorage.getItem('who') || 'Nobody') + ' ' + (JSON.parse(localStorage.getItem('n') || '{}').a || 0) + ' ' + new Date().getHours() + ' ' + location.hash;
          let from; addEventListener('touchstart', (e) => { from = e.touches[0].clientX }); addEventListener('mousedown', (e) => { from = e.clientX });
          const to = (x) => { if (Math.abs(x - from) > 20) n.textContent = 'Swept ' + Math.round(x - from) }; // a tap is none
          addEventListener('touchend', (e) => to(e.changedTouches[0].clientX)); addEventListener('mouseup', (e) => to(e.clientX));</script>""", "@media (prefers-color-scheme: dark) { body { background: #111; color: #eee } }"))
        said = "document.title = document.querySelector('h1').textContent + '|' + document.querySelector('#n').textContent + '|' + document.querySelector('button').textContent + '|' + matchMedia('(prefers-color-scheme: dark)').matches + '|' + innerWidth; console.error(document.title)"
        views = {"open": {}, "Late, by night": {"dark": True, "at": "2026-12-27T23:30", "zone": "Europe/Berlin", "go": "#late", "memo": {"who": "Ada", "n": {"a": 7}}, "do": [{"run": said}]},
                 "swept": {"do": [{"swipe": [[60, 500], [300, 480], 60]}, {"click": "text=Doors"}, {"run": said}]}, "desk": {"like": "swept", "wide": True}, "missing": {"do": [{"click": "text=Nowhere"}]}}
        (self.dir / "views.json").write_text(json.dumps(views))
        r = node(LOOK / "see.js", app, self.dir / "views.json", "--out", out)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("Late, by night: Ada 7 23 #late||Doors|true|390", r.stdout)
        self.assertIn("swept: Nobody 0 ", r.stdout)
        self.assertRegex(r.stdout, r"swept: .*\|Swept 240\|Open now\|false\|390")
        self.assertRegex(r.stdout, r"desk: .*\|Swept 240\|Open now\|false\|1440")
        self.assertIn('missing: step 1 {"click":"text=Nowhere"}: nothing visible matches it, or something lies over it', r.stdout)
        self.assertIn("too little contrast", r.stdout)
        self.assertEqual({p.name for p in out.iterdir()}, {"open.png", "late-by-night.png", "swept.png", "desk.png", "missing.png", "sheet-phone.png", "sheet-wide.png"})
        self.assertEqual((size(out / "open.png"), size(out / "desk.png")), ((780, 1688), (1440, 900)))
        self.assertLess(sum(top_row(out / "late-by-night.png", 3)[0]), 100, "the dark one is dark")
        r = node(LOOK / "see.js", app, self.dir / "views.json", "open", "--out", self.dir / "one")
        self.assertEqual((r.returncode, {p.name for p in (self.dir / "one").iterdir()}), (0, {"open.png", "sheet-phone.png"}))

    def test_the_strip_behind_an_iphones_clock_has_the_colour_of_the_page_under_it(self):
        # No photograph of a browser shows it: he saw a white stripe over a sky, a green one over wood.
        top = lambda css, more="": page(f"<div style='height:300px;{css}'></div><h1>Lake</h1>{more}", "body { padding: 0; background: #fdfdfd } @media (prefers-color-scheme: dark) { body { background: #c7dfe5 } }")
        for name, html, says in (
            ("sky", top("background:#c7dfe5"), ["#fdfdfd", "#c7dfe5"]),
            ("joined", top("background:#c7dfe5").replace("#fdfdfd", "#c5dde3"), None),
            ("many", top("background:linear-gradient(90deg,#fff 50%,#223 50%)"), None),  # half of the edge has it
            ("bar", top("background:#c7dfe5", "<nav style='position:fixed;top:0;left:0;right:0;height:44px;background:#c7dfe5'></nav>"), None),
            ("scene", top("background:#c7dfe5", "<main style='position:fixed;inset:0;background:url(data:image/svg+xml,%3Csvg/%3E)'></main>"), None),
        ):
            app = self.dir / f"strip-{name}"
            app.mkdir()
            (app / "index.html").write_text(html)
            r = node(LOOK / "see.js", app, json.dumps({"open": {}, "night": {"dark": True}, "desk": {"wide": True}}), "--out", self.dir / f"strip-{name}-out")
            line = next((x for x in r.stdout.splitlines() if "behind the clock" in x and "open.png" in x), None)
            if says is None:
                self.assertIsNone(line, f"{name}: {r.stdout}")
            else:
                self.assertRegex(line or r.stdout, f"paints {says[0]}, .* begins with {says[1]}: .*open.png")
                self.assertEqual(r.stdout.count("behind the clock"), 1, "neither the dark nor the computer has it")
        self.assertIn("stripe of another colour", self.proof("strip-whole", top("background:#c7dfe5"))[0].stdout)

    def test_a_list_of_views_with_a_mistake_is_refused_before_anything_opens(self):
        for views, why in (({"a": {"clik": 1}}, 'unknown "clik"'), ({"a": {"do": [{"tap": "x"}]}}, 'unknown "tap"'), ({"a": {"like": "b"}}, 'no view "b"'), ({"a": {"like": "a"}}, "like itself"), ({"a": {"size": "big"}}, "width x height"), ({}, "empty")):
            r = node(LOOK / "see.js", self.dir, json.dumps(views))
            self.assertEqual((r.returncode, r.stdout), (2, ""), views)
            self.assertIn(why, r.stderr)

    def test_water_that_never_rests_is_not_waited_for(self):
        water = self.dir / "water.html"
        water.write_text(page("<canvas width=390 height=600></canvas><h1>Lake</h1>", "canvas { display: block; width: 100% }") + "<script>const c = document.querySelector('canvas').getContext('2d'); (function f(t) { c.fillStyle = `hsl(${(t / 20) % 360} 60% 60%)`; c.fillRect(0, 0, 390, 600); requestAnimationFrame(f); })(0)</script>")
        views, began = {n: {} for n in "abcd"}, time.time()
        r = node(LOOK / "see.js", water, json.dumps(views), "--out", self.dir / "water-out")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertLess(time.time() - began, 45)
        r = node(LOOK / "proof.js", water, "--out", self.dir / "water-proof")
        self.assertNotIn("still loading", r.stdout + r.stderr, "it lives; nothing of it is missing")
        self.assertNotIn("before", r.stdout)

    def test_the_meter_counts_what_was_written_by_hand_since_the_last_commit(self):
        repo, code = self.dir / "metered", lambda n: "\n".join(["x" * 99] * (n // 100)) + "\n"
        part = repo / "apps/birds"
        part.mkdir(parents=True)
        git = lambda *a: subprocess.run(["git", "-C", str(repo), "-c", "user.name=T", "-c", "user.email=t@example.invalid", *a], check=True, capture_output=True)
        git("init", "-q")
        (part / "old.js").write_text(code(9000))
        self.assertEqual(node(LOOK / "meter.js", part).stdout.strip(), "Code: 9 of 80 thousand characters for the first version of everything")
        git("add", "."), git("commit", "-q", "-m", "x")
        self.assertIn("nothing new", node(LOOK / "meter.js", part).stdout)
        (part / "old.js").write_text(code(9000) + code(1000))
        (part / "new.js").write_text(code(50000))
        (part / "leaf.js").write_text(code(8000))
        (part / "coast.json").write_text(code(60000))
        (part / "dist").mkdir()
        (part / "dist/app.js").write_text(code(30000))
        (repo / "other.js").write_text(code(20000))
        for n in range(5):
            (part / f"page{n}.html").write_text(code(7000))
        self.assertIn("Code: 51 of 80 thousand", node(LOOK / "meter.js", part).stdout)
        (part / "new.js").write_text(code(100000))
        said = node(LOOK / "meter.js", part).stdout
        self.assertRegex(said, r"Code: 101 thousand characters stand here.* first version of everything gets 80, .* 120 is all of it")
        self.assertIn("nothing new", node(LOOK / "meter.js", self.dir).stdout)
        self.assertEqual(node(LOOK / "meter.js", repo / "nowhere").returncode, 2)

    def test_the_meter_tells_what_the_work_really_cost_out_of_the_chats_own_record(self):
        home, repo, sid = self.dir / "recorded", self.dir / "work/birds", "0f1e2d3c-aaaa-bbbb-cccc-0123456789ab"
        repo.mkdir(parents=True)
        at = lambda ago: time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime(time.time() - 60 * ago))
        git = lambda *a: subprocess.run(["git", "-C", str(repo), "-c", "user.name=T", "-c", "user.email=t@example.invalid", *a], check=True, capture_output=True, env={**os.environ, "GIT_COMMITTER_DATE": at(60)})
        git("init", "-q"), (repo / "a.js").write_text("1\n" * 50), git("add", "."), git("commit", "-q", "-m", "x")
        (repo / "a.js").write_text("2\n" * 1500)
        helpers = home / f".claude/projects/-work/{sid}/subagents"
        helpers.mkdir(parents=True)

        def message(n, ago, *blocks, out=0, model="claude-opus-5-6", **usage):
            """As Claude Code writes it: a line for each block of a message, all with the number and the count of the whole."""
            u = {"input_tokens": 0, "output_tokens": out, "cache_read_input_tokens": 0, "cache_creation_input_tokens": 0, **usage}
            return "".join(json.dumps({"type": "assistant", "timestamp": at(ago), "message": {"id": f"m{n}", "model": model, "usage": u, "content": [b]}}) + "\n" for b in blocks)

        bash = lambda c: {"type": "tool_use", "id": "t", "name": "Bash", "input": {"command": c, "description": "d"}}
        said = lambda t: {"type": "text", "text": t}
        call = bash(f"cat > {repo}/a.js; node LOOK/meter.js {repo}")
        ask = lambda **env: node(LOOK / "meter.js", repo, env={**os.environ, "HOME": str(home), "CLAUDE_CONFIG_DIR": "", "CLAUDE_CODE_SESSION_ID": sid, **env}).stdout.strip()
        mine = helpers / "agent-a1.jsonl"
        before = message(0, 90, bash(f"ls {repo}"), out=900_000) + message(1, 50, bash("ls /elsewhere"), out=900_000)  # paid for by what the last commit has, and by other work
        begun = message(2, 10, said("I look"), bash(f"ls {repo}"), out=10_000, cache_read_input_tokens=1_000_000, cache_creation_input_tokens=100_000)
        mine.write_text(before + begun + message(3, 0, call, out=20_000, cache_creation_input_tokens=100_000, cache_creation={"ephemeral_1h_input_tokens": 100_000, "ephemeral_5m_input_tokens": 0}))
        # 30,000 written, a million read again, 100,000 kept for five minutes, 100,000 for an hour
        self.assertRegex(ask(), r"^So far: \$2\.10, 10 minutes, 2 rounds, 0 thousand characters written\. All of it may cost \$4 and 25 minutes, a guide or .* a third more$")
        self.assertIn("Code: 3 of 80", ask(CLAUDE_CODE_SESSION_ID=""), "no record: the code is counted")
        self.assertIn("Code: 3 of 80", ask(HOME=str(self.dir / "nobody")))
        # when its time has come, it says so
        mine.write_text(begun + message(3, 1, call, out=80_000))
        self.assertIn("goes to the strangers as it stands", ask())
        for out, word in ((100_000, "This round is the last"), (400_000, "That is over")):
            mine.write_text(begun + message(3, 2, said("STRANGER /tmp/birds/stranger.md"), out=20_000) + message(4, 1, call, out=out))
            self.assertIn(word, ask())
        # beside other helpers and the chat itself, each reads its own
        (helpers / "workflows/wf_1").mkdir(parents=True)
        (helpers / "workflows/wf_1/agent-b2.jsonl").write_text(message(9, 3, bash("ls fish; node LOOK/see.js fish views.json"), out=500_000))
        (home / f".claude/projects/-work/{sid}.jsonl").write_text(message(8, 3, bash(f"ls {repo}"), out=500_000) + "{broken")
        mine.write_text(begun + message(3, 1, call, out=20_000))
        self.assertIn("So far: $1.30", ask())
        mine.write_text(begun + message(3, 1, bash("node LOOK/meter.js ."), out=20_000))
        self.assertIn("Code: 3 of 80", ask(), "two that cannot be told apart: no number rather than another's")
        (helpers / "workflows/wf_1/agent-b2.jsonl").unlink()
        self.assertIn("So far: $1.30", ask())
        mine.write_text(begun + message(3, 1, call, out=20_000, model="claude-other-9"))
        self.assertIn("Code: 3 of 80", ask(), "a model without a price here")
        # a chat that has run for days: a long record, and nobody tells it to stop
        mine.unlink()
        own = home / f".claude/projects/-work/{sid}.jsonl"
        own.write_text("x" * 17_000_000 + "\n" + begun + message(3, 0, call, out=400_000))
        self.assertRegex(ask(), r"^So far: \$8\.90, 10 minutes, 2 rounds, 0 thousand characters written\. A small thing made in the chat itself may cost \$1\.50 and 6 minutes$")
        # the call that asks has only just begun and stands in the record a moment later
        own.write_text(begun + message(3, 1, bash("ls"), out=20_000))
        late = threading.Timer(0.6, lambda: own.write_text(begun + message(3, 1, call, out=20_000)))
        late.start()
        self.assertIn("So far: $1.30", ask())
        late.join()
        # how long it stood still: each round as long as its slowest command, the short ones not, and the call that asks at once
        use = lambda i, c: {**bash(c), "id": i}
        back = lambda ago, *ids: json.dumps({"type": "user", "message": {"role": "user", "content": [{"tool_use_id": i, "type": "tool_result", "content": "\"timestamp\": \"x\""} for i in ids]}, "timestamp": at(ago)}) + "\n"
        rounds = message(2, 30, use("a", f"ls {repo}")) + back(29.8, "a") + message(3, 20, use("b", "draw"), use("c", "paint")) + back(18, "b") + back(16, "c") + message(4, 12, use("d", "never answered"))
        own.write_text(rounds + message(5, 0, call))
        self.assertIn("30 minutes (4 of them waiting for calls), 4 rounds", ask())
        self.assertNotIn("held you up", ask())
        own.unlink()
        mine.write_text(rounds + message(5, 3, call))
        self.assertRegex(ask(), r"30 minutes \(7 of them waiting for calls\)[^\n]*\nThis call held you up for 1[78]\d seconds: [^\n]*\nThat is over")

    def test_the_prices_of_the_meter_are_the_brains(self):
        prices = json.loads(node("-p", f"JSON.stringify(require({json.dumps(str(LOOK / 'meter.js'))}).PRICE)").stdout)
        known = json.loads((LOOK.parents[1] / "memory/models.json").read_text(encoding="utf-8"))
        for family, full in known["default"].items():
            m = known["models"][full]
            self.assertEqual(prices[family], [m["in"], m["out"], m["cache_read"], m["cache_write_5m"], m["cache_write_1h"]], family)

    def test_the_looks_at_all_views_are_counted_until_the_next_commit(self):
        repo = self.dir / "looked"
        repo.mkdir()
        git = lambda *a: subprocess.run(["git", "-C", str(repo), "-c", "user.name=T", "-c", "user.email=t@example.invalid", *a], check=True, capture_output=True)
        git("init", "-q")
        (repo / "index.html").write_text(page("<h1>Six</h1>"))
        views = json.dumps({n: {"size": "300x300"} for n in "abcdef"})
        look = lambda *names: node(LOOK / "see.js", repo, views, *names, "--out", self.dir / "looks").stdout
        self.assertIn("Looks at all views: 1 of 4, two before the strangers and two after", look())
        self.assertIn("Looks at all views: 1 of 4", look("a", "b"), "two of six are no look at all of them")
        self.assertIn("Looks at all views: 2 of 4", look())
        self.assertIn("Looks at all views: 2 of 4", node(LOOK / "meter.js", repo).stdout)
        git("add", "."), git("commit", "-q", "-m", "x")
        (repo / "more.js").write_text("x" * 60)
        self.assertNotIn("Looks", node(LOOK / "meter.js", repo).stdout, "what is committed is done with")

    def test_an_app_built_for_a_sub_folder_is_shown_and_a_missing_file_still_named(self):
        app = self.dir / "built"
        (app / "assets").mkdir(parents=True)
        (app / "index.html").write_text(page("<h1>Shop</h1><script src='/shop/app/assets/a.js'></script><script src='/shop/app/assets/gone.js'></script>"))
        (app / "assets/a.js").write_text("document.body.insertAdjacentHTML('beforeend', '<button>' + location.pathname + '</button>')")
        r = node(LOOK / "proof.js", app, "--out", self.dir / "built-out")
        self.assertIn("“/shop/app/” button", r.stdout, r.stderr)
        self.assertRegex(r.stdout, r"did not load \(1\)\n  script \S+/gone\.js \(404\)")

    def test_a_sheet_keeps_the_numbers_the_choice_page_shows(self):
        pics = self.dir / "numbered"
        pics.mkdir()
        for name in ("1 A.png", "3 C.png", "3b C.png", "4 D.png"):
            png(pics / name, 40, 40, (9, 90, 90))
        self.assertIn("1 A, 3 C, 3b C, 4 D\n", node(LOOK / "proof.js", pics, "--out", self.dir / "numbered-out").stdout)
        for p in list(pics.iterdir()):
            p.rename(pics / p.name[2:].strip())
        self.assertRegex(node(LOOK / "proof.js", pics, "--out", self.dir / "numbered-out").stdout, r"1  A, 2  ")

    def test_phone_screens_side_by_side_get_the_room_a_square_would_leave_empty(self):
        size = lambda f: tuple(int.from_bytes(f.read_bytes()[a:a + 4], "big") for a in (16, 20))
        for kind, w, h in (("phone", 39, 84), ("square", 60, 60)):
            (self.dir / kind).mkdir()
            for n in range(6):
                png(self.dir / kind / f"{n + 1} a.png", w, h, (9, 90, 90))
            node(LOOK / "proof.js", self.dir / kind, "--out", self.dir / f"{kind}-out")
        (pw, ph), (sw, sh) = (size(self.dir / f"{k}-out/sheet.png") for k in ("phone", "square"))
        self.assertGreater(ph / (pw / 6), 1.8, "six upright boxes in one row")
        self.assertLess(sh / sw, 1)

    def test_before_and_after_a_repair_stand_beside_each_other(self):
        size = lambda f: tuple(int.from_bytes(f.read_bytes()[a:a + 4], "big") for a in (16, 20))
        before, now, out = (self.dir / n for n in ("was", "is", "pairs"))
        for folder, colour, names in ((before, (150, 40, 40), ("phone-1", "phone-2", "phone-3-one-trip", "phone-4-the-map", "phone-dark-1", "wide-1", "wide-2-one-trip", "sheet-phone")),
                                      (now, (40, 120, 60), ("phone-1", "phone-2-23-countries", "phone-3-23-countries", "phone-4-the-map", "phone-dark-1", "phone-dark-2", "wide-1", "wide-2-23-countries"))):
            folder.mkdir()
            for n in names:
                png(folder / f"{n}.png", *((144, 90) if n.startswith("wide") else (39, 84)), colour)
        r = node(LOOK / "proof.js", before, "--beside", now, "--out", out)
        self.assertEqual(r.returncode, 0, r.stderr)
        # the opening lost a screen, a page whose link has other words now is found by its place, the dark stands once
        self.assertIn("the phone, each screen before and now: opening 1, opening 2, one trip 1, one trip 2, the map, opening, dark\n", r.stdout)
        self.assertIn("the computer, each screen before and now: opening, one trip\n", r.stdout)
        self.assertEqual({p.name for p in out.iterdir()}, set(re.findall(r"pairs-\w+(?:-\d)?\.png", r.stdout)))
        w, h = size(out / "pairs-wide.png")
        self.assertTrue(w > 2 * 0.72 * 1440 and h > 2 * 0.72 * 900, "two computer screens in a row, large enough to compare what is small")
        self.assertEqual([top_row(out / "pairs-wide.png", 45)[x] for x in (34, (w - 14) // 2 + 34)], [(150, 40, 40), (40, 120, 60)], "before on the left, now on the right")
        again = node(LOOK / "proof.js", before, "--beside", before, "--out", self.dir / "none")
        self.assertIn("every picture is the same", again.stderr)
        (now / "phone-4-the-map.png").write_bytes((before / "phone-4-the-map.png").read_bytes())
        self.assertIn("the same in both, left out: the map\n", node(LOOK / "proof.js", before, "--beside", now, "--out", out).stdout)
        self.assertIn("holds no picture this tool took", node(LOOK / "proof.js", before, "--beside", out, "--out", self.dir / "none").stderr)
        self.assertIn("a folder of its own", node(LOOK / "proof.js", before, "--beside", now, "--out", now).stderr)

    def proof(self, name, html, *extra):
        f = self.dir / f"{name}.html"
        f.write_text(html, encoding="utf-8")
        r = node(LOOK / "proof.js", f, "--out", self.dir / name, *extra)
        return r, self.dir / name

    def test_each_fault_is_found_and_named_alone(self):
        for name, (html, heading, what) in FAULTS.items():
            with self.subTest(name):
                r, _ = self.proof(name, html)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertIn("1 fault a machine can prove", r.stdout)
                self.assertIn(heading, r.stdout)
                self.assertIn(what, r.stdout)

    def test_a_clean_long_page_gives_no_fault_and_screen_sized_pictures(self):
        r, out = self.proof("clean", CLEAN)
        self.assertIn("No fault a machine can prove", r.stdout, r.stdout + r.stderr)
        shots = sorted(out.glob("phone-*.png"))
        self.assertGreater(len(shots), 2)
        self.assertEqual({size(s) for s in shots}, {(780, 1688)})
        self.assertLessEqual(max(size(out / "sheet-phone.png")), 2576)

    def test_a_ground_that_runs_from_one_colour_to_another_is_named(self):
        words = "<h1>Nine birds</h1><p>All of them on one tree</p>"
        tree = "main{min-height:844px;margin:-16px;padding:16px;background:%s}"
        for name, ground, named in (("a run", "linear-gradient(#eda488, #f3bd9f 34%, #f9dcc0 calc(100% - 158px), #e2ab99)", "from #eda488 to #f9dcc0"),
                                    ("without places", "linear-gradient(180deg, #f6cf74, #fbe6bd)", "from #f6cf74 to #fbe6bd")):
            with self.subTest(name):
                said = self.proof("ground", page(f"<main>{words}</main>", tree % ground + f"body{{background:{named.split()[1]}}}"))[0].stdout
                self.assertIn(f"Note: the ground runs {named} (main): strangers take that for a backdrop", said)
                self.assertIn("No fault a machine can prove", said, "the eye decides")
        for name, html in (("sky and sea that meet at an edge", page(f"<main>{words}</main>", tree % "linear-gradient(#c6e0ea 36.5%, #5fa0bf 36.5%)")),
                           ("two close tones", page(f"<main>{words}</main>", tree % "linear-gradient(#f4f1e6, #ebe6d6)")),
                           ("ruled paper", page(f"<main>{words}</main>", tree % "repeating-linear-gradient(#fff 0 39px, #d3daf0 39px 40px)")),
                           ("a small thing", page(words + '<p class="lamp">The lamp</p>', ".lamp{height:90px;background:linear-gradient(#eda488,#f9dcc0)}"))):
            with self.subTest(name):
                self.assertNotIn("the ground runs", self.proof("ground", html)[0].stdout)

    def test_what_begins_elsewhere_on_purpose_is_in_line(self):
        rows = "<p>One week</p><p>Two weeks</p><p>Three weeks</p><p>Four weeks</p>"
        for name, more in (("a strip that slides", '<div style="display:flex;overflow-x:auto;margin:0 -12px"><b style="flex:0 0 300px">First of a row</b><b style="flex:0 0 300px">Second of a row</b></div>'),
                           ("the words of a drawing", '<svg width="370" height="60" style="margin-left:-12px"><text x="0" y="40" font-size="20">Low water</text></svg>'),
                           ("a quotation mark that hangs out", '<p style="text-indent:-7px">“Come at low water”</p>'),
                           ("a name from edge to edge", '<h1 style="margin:20px -16px">Hercules</h1>')):
            with self.subTest(name):
                self.assertIn("No fault a machine can prove", self.proof("inline", page(rows + more))[0].stdout)
        few = '<p>One week</p><p>Two weeks</p><p style="margin-left:-11px">30 x 20 cm</p>'
        self.assertIn("No fault a machine can prove", self.proof("inline", page(few))[0].stdout, "three lines have no margin of their own yet")

    def test_a_table_kept_for_screen_readers_is_no_text_over_text(self):
        table = "<div class='chart'><p>Thirty days at the table</p><table class='sr'><tr><th>Day</th><td>Won 120 on the river</td></tr></table></div>"
        hidden = ".chart{position:relative;height:300px}.sr{position:absolute;left:0;top:0;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}"
        self.assertIn("No fault a machine can prove", self.proof("reader", page(table, hidden))[0].stdout)
        old = hidden.replace("clip-path:inset(50%)", "clip:rect(0,0,0,0)")
        self.assertIn("No fault a machine can prove", self.proof("reader", page(table, old))[0].stdout)
        half = hidden.replace("inset(50%)", "inset(1% 0 0)").replace("width:1px;height:1px;overflow:hidden", "width:300px")
        self.assertIn("text over text", self.proof("reader", page(table, half))[0].stdout, "a clip that shows the words hides nothing")

    def test_what_reads_as_unfinished_is_named_for_the_eye(self):
        # He opened a finished app and saw "Add a table" and "no visit yet": it looked like work in progress.
        rows = "<h1>The shelf</h1><p>No photographs yet</p><p><b>Weight</b> <i>not recorded</i></p><p>0 visits</p><p>—</p><p>To be confirmed</p>"
        said = self.proof("unfinished", page(rows))[0].stdout
        self.assertIn("No fault a machine can prove", said, "an app he fills in himself may be empty: the eye decides")
        self.assertRegex(said, r"Note: reads as unfinished: “No photographs yet”, “not recorded”, “0 visits”, “—”, “To be confirmed”\. Look at each: such a part is left out until it has content, unless it is a fact of its own")
        rows = "<h1>The shelf</h1><p>Not known for its cooking, but for its view</p>"  # one that means something else: named, never a fault
        self.assertIn("No fault a machine can prove", self.proof("unfinished", page(rows))[0].stdout)
        fine = "<h1>The shelf</h1><p>206 g, example</p><p>10 visits</p><p>Low water — high water</p><p>Yet another null hypothesis, noted in 2024</p><p>A banana from NaNo Island</p>" \
               "<p>Tomb of the Unknown Soldier</p><p>No places like home</p><button style='width:48px;height:48px'>-</button>"
        self.assertNotIn("reads as unfinished", self.proof("unfinished", page(fine))[0].stdout)

    def test_a_broken_value_is_told_from_a_word_that_is_meant(self):
        meant = "<h1>Lessons</h1><p>The slope of a vertical line is undefined.</p><p>In C this is undefined behaviour.</p><p>La división entre cero no está definida (undefined) en esta lección</p>" \
                "<p>The null hypothesis has 3 undefined terms</p><p><code>NaN</code></p><pre>typeof x === \"undefined\"</pre>" \
                "<select aria-label='Room' style='height:48px'><option value='null'>None</option></select>" \
                "<label><input type='checkbox' value='null' style='width:48px;height:48px'> Seen</label><button value='undefined' title='Close it' style='height:48px'>Close</button>"
        said = self.proof("meant", page(meant))[0].stdout
        self.assertIn("No fault a machine can prove", said)
        self.assertIn("may be a value that went wrong: “The slope of a vertical line is u…” p", said)
        german = page("<h1>Die Nacht</h1><p>Tore: null</p><p>null Grad am Morgen</p>").replace('lang="en"', 'lang="de"')
        self.assertIn("No fault a machine can prove", self.proof("meant", german)[0].stdout, "there it is the number")
        for words, named in (("<p>Found NaN days ago</p>", "“Found NaN days ago” p"), ("<p>undefined photos</p>", "“undefined photos” p"), ("<p>Found on [object Object]</p>", "“Found on [object Object]” p"),
                             ("<p>NaNkm</p>", "“NaNkm” p"), ("<p>null m</p>", "“null m” p"), ("<p>€ NaN</p>", "“€ NaN” p"), ("<p>Total: undefined</p>", "“Total: undefined” p"),
                             ("<p>undefined · 1951</p>", "“undefined · 1951” p"), ("<label>Weight <input value='NaN' style='height:48px'></label>", "“NaN” in input"),
                             ("<img alt='undefined' width='60' height='60' src='data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22/%3E'>", "“undefined” in img")):
            said = self.proof("broken", page("<h1>The shelf</h1>" + words))[0].stdout
            self.assertRegex(said, r"a value that went wrong[^\n]*\n?[^\n]*" + re.escape(named), words)

    def test_a_line_through_a_word_is_named_for_the_eye(self):
        words = '<text x="20" y="60" font-size="22" fill="#222">Low water</text><text x="20" y="160" font-size="22" fill="#222">High water</text>'
        art = '<svg width="350" height="300" style="background:#fff">{}' + words + "</svg>"
        crossed = self.proof("line", page(art.format('<path d="M0 53H350M0 200H350" stroke="#114" stroke-width="2"/>')))[0].stdout
        self.assertRegex(crossed, r"Note: a line or an edge seems to run through “Low water” \[phone-1\.png\]: look")
        self.assertNotIn("“High water”", crossed)
        self.assertIn("No fault a machine can prove", crossed, "a drawing may mean it so: the eye decides")
        for free in ('<path d="M0 90H350" stroke="#114" stroke-width="2"/>', '<rect width="350" height="100" fill="#cde"/>', '<path d="M0 53H350" stroke="#eee" stroke-width="2"/>'):
            self.assertNotIn("seems to run through", self.proof("line", page(art.format(free)))[0].stdout, free)

    def test_a_word_that_something_drawn_touches_is_named_but_no_underline_rule_or_pointer(self):
        tower = '<div style="position:relative;height:300px"><b style="position:absolute;left:40px;top:60px;width:60px;height:180px;background:#245"></b>{}</div>'
        word = '<span style="position:absolute;top:100px;left:{}px">La Jument</span>'
        said = self.proof("near", page(tower.format(word.format(101))))[0].stdout
        self.assertRegex(said, r"Note: something drawn begins less than 3 px from “La Jument” \[phone-1\.png\]: ")
        for free in (word.format(110), '<a href="#x" style="position:absolute;top:20px;left:20px;border-bottom:2px solid #245;text-decoration:none;padding-bottom:1px">All of them</a>',
                     '<span style="position:absolute;top:20px;left:160px">Neck</span><i style="position:absolute;top:28px;left:110px;width:49px;height:1px;background:#222"></i>'):
            self.assertNotIn("something drawn begins", self.proof("near", page(tower.format(free)))[0].stdout, free)

    def test_words_that_belong_together_may_stand_close(self):
        free = ('<div class="row"><b>120</b><i>g</i></div><div class="row"><b>1</b><i>cup</i></div>', '<p>Built in <b>1951</b> <i>by hand</i></p>', '<div class="row"><b>−</b><i>Milk</i></div>',
                '<div class="row" style="gap:12px"><b>Powdered sugar</b><i>113 more</i></div>', '<p><u>All seven of them</u></p><p style="margin-top:-8px">and the map</p>',
                '<p style="text-decoration:underline;text-underline-offset:3px;margin:0">Tide table</p><p style="margin:0">for the harbour</p>')
        for body in free:
            self.assertIn("No fault a machine can prove", self.proof("belong", page("<h1>Things</h1>" + body, ".row{display:flex;gap:4px}"))[0].stdout, body)

    def test_the_places_where_words_meet_something_are_shown_enlarged_on_one_sheet(self):
        # The names alone were read over: the same word was called touched three times in a row and stayed.
        stage = '<div style="position:relative;height:1500px"><b style="position:absolute;left:40px;top:60px;width:60px;height:180px;background:#245"></b><span style="position:absolute;top:100px;left:101px">La Jument</span>' \
                '<svg width="350" height="80" style="position:absolute;top:300px;left:0"><text x="20" y="40" font-size="22" fill="#222">Low water</text><path d="M0 33H350" stroke="#114" stroke-width="2"/></svg>{}</div>'
        r, out = self.proof("met", page(stage.format("")))
        self.assertRegex(r.stdout, r"LOOK AT  \S+words\.png  2 places where words meet a drawing, an edge or each other, at double size")
        self.assertEqual(size(out / "words.png"), (2 * 534 + 14, 284 + 14))
        r, out = self.proof("met-webp", page(stage.format("")), "--webp")
        self.assertIn("words.webp", r.stdout, r.stderr)
        self.assertFalse((self.dir / "clean" / "words.png").exists() or "words.png" in self.proof("met-none", page("<h1>Three finds</h1>"))[0].stdout, "nothing meets, no sheet")
        # What scrolls away under a bar is no word that something touches.
        bar = '<div style="position:fixed;left:0;right:0;bottom:0;height:60px;background:#132"></div>' + "".join(f'<p style="margin:0;height:31px">Row {n} of a long list</p>' for n in range(60))
        self.assertNotIn("words.png", self.proof("met-bar", page(bar, "body{padding-bottom:80px}"))[0].stdout)

    def test_an_empty_part_of_the_computers_first_screen_is_named_with_its_place(self):
        lines = "".join(f"<p>Line {n} of a text that is as long as the screen is wide, so that no large part of it stays empty at all: " + "word after word, " * 9 + "end.</p>" for n in range(30))
        half = f'<div style="width:46%">{lines}</div>'
        said = self.proof("wide-half", page(half), "--wide")[0].stdout
        self.assertRegex(said, r"The computer's opening screen: one rectangle, (4\d|5\d)% of it, holds nothing at all \(from 4\d to \d+% of its width, 0 to 100% of its height\)")
        self.assertNotIn("holds nothing at all", self.proof("wide-full", page(lines), "--wide")[0].stdout)
        self.assertNotIn("holds nothing at all", self.proof("wide-half", page(half))[0].stdout)  # never said of the phone
        below = self.proof("wide-below", page(f'<div style="height:900px;overflow:hidden">{lines}</div><div style="height:900px;overflow:hidden">{half}</div>'), "--wide")[0].stdout
        self.assertRegex(below, r"The computer's opening page, screen 2: one rectangle, (3\d|4\d|5\d)% of it, holds nothing at all")

    def test_phone_screens_that_hold_nothing_but_words_are_named(self):
        """Behind a good opening readers named "screen after screen of text" more often than anything else."""
        drawing = '<i style="display:block;height:420px;background:repeating-linear-gradient(45deg,#7a4a21 0 6px,#caa46a 6px 12px)"></i>'
        text = "<p>" + "What there is to know of it stands here in words. " * 40 + "</p>"
        said = self.proof("words-only", page(drawing + text * 5))[0].stdout
        self.assertRegex(said, r"Only words: the first page, screens 2, 3(, \d)* of \d: without them \d%, \d%")
        self.assertNotIn("Only words", self.proof("words-drawn", page((drawing + text) * 3))[0].stdout)
        self.assertNotIn("Only words", self.proof("words-end", page(drawing + text))[0].stdout, "one screen of text at the end is no fault")

    def test_a_picture_softer_than_his_screen_or_out_of_proportion_is_named(self):
        """What he looks at is as fine as the screen he holds: three pixels for each point on his phone, two on a computer."""
        app = self.dir / "fine"
        app.mkdir()
        for name, w, h in (("sharp", 1074, 300), ("few", 716, 200), ("small", 358, 100), ("square", 1074, 1074), ("cover", 500, 140), ("tile", 60, 60), ("wide", 2100, 300)):
            striped(app / f"{name}.png", w, h)
        png(app / "wash.png", 40, 12, (200, 220, 230))
        (app / "line.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 12"><path d="M0 6h40" stroke="#222"/></svg>')
        (app / "index.html").write_text(page(
            '<h1>Prints</h1><img src="sharp.png" alt=""><img src="few.png" alt=""><img src="wash.png" alt=""><img src="line.svg" alt=""><img class="flat" src="square.png" alt="">'
            '<img srcset="small.png 358w, sharp.png 1074w, wide.png 2100w" sizes="358px" src="small.png" alt=""><div class="tile"></div><div class="cover"></div>',
            "img{display:block;width:358px;height:100px}.tile{height:60px;background:url(tile.png)}.cover{height:100px;background:url(cover.png) center/cover no-repeat}"))
        r = node(LOOK / "proof.js", app, "--out", self.dir / "fine-out", "--wide")
        said = [x for x in r.stdout.splitlines() if "for each point" in x or "proportions:" in x]
        self.assertEqual(len(said), 3, r.stdout + r.stderr)
        self.assertRegex(said[0], r"2 pictures with fewer pixels than his phone shows \(3 for each point\).*cover\.png 358 points wide with 500 pixels, 1\.4 for each; few\.png 358 points wide with 716 pixels, 2\.0 for each")
        self.assertRegex(said[1], r"1 picture pressed out of its proportions: square\.png 1\.00 to 1, drawn at 3\.58 to 1")
        self.assertRegex(said[2], r"1 picture with fewer pixels than a good computer shows \(2 for each point\).*cover\.png")
        self.assertFalse([x for x in ("sharp.png", "small.png", "wash.png", "tile.png", "line.svg", "wide.png") if x in " ".join(said)], said)

    def test_the_pages_behind_the_first_one_are_opened_and_checked_without_being_asked(self):
        """Makers looked at their opening only. On the pages behind it the readers found the word with a line through it and the computer's half-empty screen."""
        words = "<p>" + "A text that fills the whole width of this screen. " * 60 + "</p>"
        one = lambda name, more="": f'<section class="bird">{words}<h1>{name}</h1>{more}<i class="plate"></i>{words}</section>'
        views = {"": '<nav><a href="#kite">Red kite</a> <a href="#wren">Wren</a> <a href="#swan">Mute swan</a></nav><a class="map" href="#map">Where I saw them</a> <a class="top" href="#start">To the top</a> '
                     '<a class="out" href="https://example.invalid/">Elsewhere</a> <button onclick="document.body.innerHTML=\'<h2>Gone</h2>\'">Delete all</button><div id="start"></div>' + words,
                 "kite": one("Red kite", '<p class="pale">Seen in the rain</p>'), "wren": one("Wren"), "swan": one("Mute swan"), "map": '<main class="chart"><h2>Where I saw them</h2><b class="land"></b></main>'}
        html = page("<div id=app></div><script>const v=" + json.dumps(views) + ";const go=()=>{document.getElementById('app').innerHTML=v[location.hash.slice(1)]||v[''];scrollTo(0,0)};onhashchange=go;go()</script>",
                    ".bird{background:#dfe9d2;padding:16px}.plate{display:block;height:300px;background:repeating-linear-gradient(45deg,#7a4a21 0 6px,#caa46a 6px 12px)}.pale{color:#c9d3bd}.chart{background:#b9d3dd;height:820px}.land{display:block;width:200px;height:300px;background:#cbb27a}")
        r, out = self.proof("behind", html, "--wide")
        self.assertEqual(r.returncode, 0, r.stderr)
        pictures = sorted(p.name for p in out.glob("*.png"))
        self.assertEqual({p.split("-", 2)[2] for p in pictures if p.startswith("phone-") and p.count("-") > 1}, {"red-kite.png", "where-i-saw-them.png"})  # one bird, the map; not the anchor, not what deletes, not another house
        self.assertIn("the pages behind it, phone: “Red kite”, “Where I saw them”", r.stdout)
        self.assertRegex(r.stdout, r"“Seen in the rain” [\d.]+, needs 4\.5 .*\[phone-\d-red-kite\.png")
        self.assertRegex(r.stdout, r"The computer's page “Where I saw them”: one rectangle, \d\d% of it, holds nothing at all")
        self.assertNotRegex(r.stdout, r"The computer's page “Red kite”")
        steps = self.dir / "wren.json"
        steps.write_text(json.dumps([{"goto": "#wren", "name": "wren"}]))
        for more, name in ((["--alone"], "alone"), (["--steps", steps], "stepped")):
            said = self.proof(name, html, *more)[0].stdout
            self.assertNotIn("behind it", said)
            self.assertNotIn("Seen in the rain", said)

    def test_the_same_pictures_are_not_given_twice_for_the_dark(self):
        """The colour of a hidden button is another one in the dark, and nothing on the page is."""
        html = page('<h1>Always light</h1><p class="photo">White words</p><button hidden>More</button>', ":root{color-scheme:light dark}.photo{color:#fff;background:#eee}")
        r, out = self.proof("same", html)
        self.assertIn("Note: no dark version: the page looks the same when the phone is set to dark", r.stdout)
        self.assertEqual([p.name for p in out.iterdir()], ["phone-1.png"])
        self.assertNotIn("dark-1", r.stdout)
        below = page('<h1>Always light</h1><div style="height:1200px"></div><p class="b">The end</p>', ":root{color-scheme:light dark}.b{background:light-dark(#fff,#223);color:light-dark(#222,#eee);padding:40px}")
        self.assertIn("phone-dark-1.png", {p.name for p in self.proof("below", below)[1].iterdir()}, "one screen that changes is a dark version")

    def test_an_opening_that_is_the_same_in_the_dark_ends_the_dark_part(self):
        """An app that only mentions the dark gave 28 dark pictures, each the light one again."""
        html = page('<main></main><script>const go = () => { document.querySelector("main").innerHTML = location.hash ? "<section><h2>The map</h2></section>" : "<h1>Always light</h1><a href=#map>Open the map</a><button hidden>x</button>"; }; onhashchange = go; go();</script>',
                    ":root{color-scheme:light dark}body{background:#fff}a{display:block;padding:16px;color:#222}section{height:600px;background:%s}")
        for name, ground in (("dark-none", "#9bc"), ("dark-behind", "light-dark(#9bc,#123)")):
            r, out = self.proof(name, html % ground)
            self.assertEqual({p.name for p in out.glob("phone-*.png")}, {"phone-1.png", "phone-2-open-the-map.png"}, r.stdout + r.stderr)
            self.assertIn("Note: no dark version: the page looks the same", r.stdout)
        changes = html.replace("body{background:#fff}", "body{background:light-dark(#fff,#eed)}") % "#9bc"
        self.assertEqual({p.name for p in self.proof("dark-some", changes)[1].glob("phone-*.png")}, {f"phone{d}-{n}.png" for d in ("", "-dark") for n in ("1", "2-open-the-map")}, "a dark opening: every view as before")
        self.assertIn("phone-dark-1.png", {p.name for p in self.proof("dark-only", html % "#9bc", "--dark")[1].iterdir()})

    def test_another_hour_another_zone_and_another_phone(self):
        # The black block is there only once its animation, a timer and a row of frames have all run on the moved clock.
        html = page('<h1>Tonight</h1><script>console.error("first " + new Date().toString() + " now " + new Date(Date.now()).toISOString()); setTimeout(() => { let n = 0; (function f() { n += 1; if (n < 20) requestAnimationFrame(f); else document.body.className = "on"; })(); }, 600);</script>',
                    "@keyframes in{from{background:#fff}to{background:#000}}body.on::before{content:'';position:absolute;top:0;left:0;width:100%;height:12px;animation:in .8s forwards}")
        r, out = self.proof("hour", html, "--at", "2026-10-17T16:00", "--zone", "America/New_York", "--size", "402x874")
        self.assertRegex(r.stdout, r"first Sat Oct 17 2026 16:00:0\d GMT-0400 .* now 2026-10-17T20:00:0", r.stderr)
        self.assertEqual(size(out / "phone-1.png"), (804, 1748))
        self.assertEqual(top_row(out / "phone-1.png", 4)[400], (0, 0, 0), "photographed after it has settled")
        for at, shown in (("2026-10-17T16:00Z", "Sat Oct 17 2026 12:00:0"), ("2026-10-17T16:00+02:00", "Sat Oct 17 2026 10:00:0"), ("2026-03-08T03:30", "Sun Mar 08 2026 03:30:0")):
            self.assertIn(f"first {shown}", self.proof("hour", html, "--at", at, "--zone", "America/New_York")[0].stdout, at)
        r, out = self.proof("hour", html)
        self.assertNotIn("2026-10-17T20:00:0", r.stdout)
        self.assertEqual(size(out / "phone-1.png"), (780, 1688))
        for option, wrong in (("--at", "tomorrow"), ("--at", "2026-02-30T10:00"), ("--at", "2026-10-17T25:00"), ("--zone", "Mars/Base"), ("--size", "402"), ("--size", "40x9000")):
            r = self.proof("hour", html, option, wrong)[0]
            self.assertEqual((r.returncode, r.stdout), (1, ""), wrong)
            self.assertRegex(r.stderr, rf"\Aproof: {option} {re.escape(wrong)}: [^\n]+\n\Z")

    def test_a_drop_cap_is_text_over_text_only_where_the_letters_touch(self):
        words = "he <em>tide goes out</em> twice a day here and leaves the shells on <i>the sand, where the gulls</i> find them long before we do."
        span, first = f'<p><span class="c">T</span>{words}</p>', f'<p class="x">T{words}</p>'
        cap = "p{{font-family:serif}}.c,.x::first-letter{{float:left;font-size:72px;{}}}"
        # The arm of the T ends over the second line, and its box reaches into it: no letter is met.
        for body in (span, first):
            for free in ("line-height:.7;padding-right:4px", "line-height:.7;font-style:italic;margin-right:-4px"):
                self.assertIn("No fault a machine can prove", self.proof("cap", page(body, cap.format(free)))[0].stdout, body[:12] + free)
            said = self.proof("cap", page(body, cap.format("line-height:.6;margin-right:-30px")))[0].stdout
            self.assertRegex(said, r"text over text \(\d\)\n  “T” and “", body[:12])
        two = '<div style="position:relative"><b style="font-size:72px;line-height:1">8</b><span style="position:absolute;left:4px;top:30px">Eight shells</span></div>'
        self.assertIn("“8” and “Eight shells”", self.proof("cap", page(two))[0].stdout)

    def test_what_is_shown_small_stands_on_one_sheet_without_its_words(self):
        icon = lambda n, side=40: f'<svg width="{side}" height="{side}" viewBox="0 0 40 40"><rect width="40" height="40" fill="hsl({n * 60} 80% 40%)"/></svg>'
        rows = "".join(f"<p>{icon(n)} Shell {n}</p>" for n in (0, 1, 2)) + f"<p>{icon(0)} the first again</p><p>{icon(5, 120)} a large one</p><p>{icon(5, 10)} a dot</p>"
        r, out = self.proof("tiny-few", page(rows))
        self.assertNotIn("small.png", r.stdout, r.stderr)
        self.assertFalse((out / "small.png").exists())
        # A picture as a ground holds an icon: one thing. The last stands below the first screen.
        ground = "url(&quot;data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg'/%3E&quot;)"
        rows += f'<div style="width:60px;height:60px;background-image:{ground}">{icon(4)}</div><div style="height:900px"></div><button aria-label="Close" style="width:48px;height:48px">{icon(3, 24)}</button>'
        r, out = self.proof("tiny", page(rows))
        self.assertRegex(r.stdout, r"LOOK AT  \S+/small\.png  5 things shown 72 px or smaller, without their words\. Can you say what each is\?")
        self.assertEqual(size(out / "small.png"), (5 * 158 + 14, 170 + 2 * 14))
        row = top_row(out / "small.png", 60)
        self.assertEqual([row[14 + 158 * n + 6] for n in (0, 1, 2)], [(184, 20, 20), (184, 184, 20), (20, 184, 20)])
        self.assertEqual(row[14 + 90], (140, 140, 140), "cut along its own edge: 40 points are 80 pixels, and no word follows")
        r, out = self.proof("tiny", page(rows), "--webp")
        self.assertIn("small.webp  5 things", r.stdout)
        self.proof("tiny", page("<h1>Three finds</h1>"))
        self.assertEqual([p.name for p in out.iterdir()], ["phone-1.png"], "an old sheet beside new pictures misleads")

    def test_steps_in_light_and_dark_on_a_page_that_never_rests(self):
        steps = self.dir / "steps.json"
        steps.write_text(json.dumps([{"click": "text=Open the note", "name": "note open"}, {"type": ["#t", "Tulip"], "name": "typed"}]))
        r, out = self.proof("stage", STAGE, "--steps", steps)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual({p.name for p in out.glob("phone*.png")}, {f"phone{d}-{n}.png" for d in ("", "-dark") for n in ("1", "2-note-open", "3-typed")})
        self.assertNotEqual((out / "phone-1.png").read_bytes(), (out / "phone-dark-1.png").read_bytes())

    def test_pictures_to_push_are_small_and_replace_the_old_ones(self):
        r, out = self.proof("small", FAULTS["tap"][0], "--webp")
        self.assertIn("phone-1.webp at", r.stdout, r.stderr)
        self.assertEqual([p.name for p in out.iterdir()], ["phone-1.webp"])
        self.assertTrue((out / "phone-1.webp").read_bytes().startswith(b"RIFF"))
        self.assertLess((out / "phone-1.webp").stat().st_size, 400_000)
        self.proof("small", FAULTS["tap"][0])
        self.assertEqual([p.name for p in out.iterdir()], ["phone-1.png"])

    def test_a_step_that_finds_nothing_is_a_failure_that_says_so(self):
        steps = self.dir / "wrong.json"
        steps.write_text(json.dumps([{"click": "text=Nowhere", "name": "x"}]))
        r, _ = self.proof("wrong", FAULTS["tap"][0].replace("<button>x</button>", ""), "--steps", steps)
        self.assertEqual(r.returncode, 1)
        self.assertIn("step 1", r.stderr)
        self.assertNotIn("No fault", r.stdout)

    def test_an_inner_scroller_is_photographed_to_its_end(self):
        html = page("<main></main><script>for (let i = 1; i < 31; i += 1) document.querySelector('main').insertAdjacentHTML('beforeend', `<p>Row ${i}</p>`);</script>", "html,body{height:100%;overflow:hidden;padding:0}main{height:100%;overflow-y:auto}main p{height:80px;margin:0 16px}")
        r, out = self.proof("inner", html)
        self.assertIn("screen 3 of 3", r.stdout, r.stdout + r.stderr)

    def test_choose_fills_the_page_and_his_choice_comes_out_as_one_line(self):
        pics = self.dir / "pics"
        pics.mkdir()
        for name, w, h, colour in (("1 Anticonstitucionalmente.png", 300, 700, (200, 60, 40)), ("2 Bold.png", 300, 300, (30, 90, 160)), ("2b.png", 300, 300, (30, 60, 90)), ("10 Quiet.png", 3000, 3000, (240, 240, 235))):
            png(pics / name, w, h, colour)
        (pics / "options.json").write_text(json.dumps({"1": "one flat colour, with a line about it that is long enough to push the pictures out of a small phone's screen", "2": {"line": "the same </script> in blue"}}))
        out = self.dir / "menu.html"
        r = node(LOOK / "choose.js", pics, "--title", "Mark", "--question", "Which one?", "--out", out)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("3 versions: 1 Anticonstitucionalmente, 2 Bold (2 pictures), 10 Quiet", r.stdout)
        self.assertIn("No line on what is different for 10", r.stdout)
        data = json.loads(re.search(r'id="data">(.*?)</script>', out.read_text(encoding="utf-8"), re.S).group(1))
        self.assertEqual([(o["n"], len(o["pictures"])) for o in data["options"]], [(1, 1), (2, 2), (10, 1)])
        drive = self.dir / "drive.js"
        drive.write_text("""const { launch } = require(process.argv[3]); (async () => { const b = await launch(); const p = await b.newPage({ viewport: { width: 390, height: 844 } });
p.on('pageerror', (e) => { console.log('ERROR ' + e.message); }); await p.goto('file://' + process.argv[2]); await p.click('text=Choose 1'); await p.click('#v-all'); await p.click('[data-n="10"]'); await p.click('text=Mix into 1'); await p.click('text=colours');
console.log(await p.textContent('#line')); await p.reload(); console.log(await p.textContent('#line')); await p.setViewportSize({ width: 360, height: 560 });
for (const [tab, box] of [['#v-all', '.all .name'], ['#v-two', '.two h2']]) { await p.click(tab); console.log(tab, await p.evaluate((s) => [...document.querySelectorAll(s)].filter((e) => e.scrollWidth > e.clientWidth + 1).length, box)); }
console.log(await p.evaluate(() => Math.min(...[...document.querySelectorAll('.two .one')].map((o) => o.querySelector('img')).map((i) => document.querySelector('footer').getBoundingClientRect().top - i.getBoundingClientRect().top)) > 120)); await b.close(); })();""")
        self.assertEqual(node(drive, out, LOOK / "proof.js").stdout.splitlines(), ["1, with the colours of 10"] * 2 + ["#v-all 0", "#v-two 0", "true"])

    def test_without_an_out_nothing_is_left_in_the_project(self):
        project = self.dir / "clean-tree"
        (project / "shots").mkdir(parents=True)
        (project / "index.html").write_text(CLEAN, encoding="utf-8")
        for name in ("1 a.png", "2 b.png"):
            png(project / "shots" / name, 30, 30, (1, 90, 3))
        before = sorted(p.name for p in project.rglob("*"))
        env = {**os.environ, "TMPDIR": str(self.dir / "aside")}
        (self.dir / "aside").mkdir()
        r = node(LOOK / "proof.js", "index.html", cwd=project, env=env)
        folder = re.search(r"^singly +(\S+/): phone-1\.png ", r.stdout, re.M)
        shot = folder and Path(folder.group(1)) / "phone-1.png"
        self.assertTrue(shot and shot.is_file() and shot.is_relative_to(self.dir / "aside"), r.stdout + r.stderr)
        r = node(LOOK / "choose.js", "shots", "--title", "Mark: für die Muscheln", "--question", "y", cwd=project, env=env)
        page_ = Path(r.stdout.split("  ")[0])
        self.assertTrue(page_.is_file() and page_.is_relative_to(self.dir / "aside"), r.stdout + r.stderr)
        self.assertEqual(sorted(p.name for p in project.rglob("*")), before, "pictures lying in the project hold up the next release")

    def test_choose_refuses_half_numbered_folders(self):
        pics = self.dir / "half"
        pics.mkdir()
        for name in ("1 a.png", "b.png"):
            png(pics / name, 20, 20, (1, 2, 3))
        r = node(LOOK / "choose.js", pics, "--title", "x", "--question", "y", "--out", self.dir / "no.html")
        self.assertEqual(r.returncode, 1)
        self.assertIn("b.png", r.stderr)
        self.assertFalse((self.dir / "no.html").exists())

    def test_the_sheet_is_named_first_and_the_single_pictures_after_it(self):
        for extra, kind in (((), "png"), (("--webp",), "webp")):
            with self.subTest(kind):
                r, out = self.proof("sheet-first", CLEAN, *extra)
                first, second = r.stdout.splitlines()[:2]
                self.assertTrue(first.startswith(f"LOOK AT  {out / 'sheet-phone'}.{kind}  "), r.stdout + r.stderr)
                self.assertTrue(second.startswith(f"singly   {out}/: "), r.stdout)
                named = set(re.findall(r"phone-\d+\.\w+", second))
                self.assertEqual({p.name for p in out.iterdir()}, named | {f"sheet-phone.{kind}"})

    def test_how_rich_and_how_still_the_opening_screen_is(self):
        def measured(name, body, css):
            said = self.proof(name, page(body, css))[0].stdout
            got = re.search(r"for your eye: detail (\d+) in the middle \(rich from 12 on\), its calmest third (\d+)% still", said)
            self.assertTrue(got, said)
            return int(got.group(1)), int(got.group(2))
        stripes = "background:repeating-linear-gradient(90deg,#222 0 5px,#ddd 5px 10px)"
        rich, still = measured("rich", "<div></div>", "body{padding:0}div{height:844px;" + stripes + "}")
        self.assertEqual((rich > 12, still), (True, 0), "detail everywhere, rest nowhere")
        rich, still = measured("rest", "<div></div>", "body{padding:0;background:#1d5fa8}div{height:540px;" + stripes + "}")
        self.assertEqual((rich > 12, still > 95), (True, True), "two thirds rich, one third at rest")
        self.assertEqual(measured("plain", "<p>Hello</p>", "")[0], 0)

    def test_other_tools_can_serve_a_built_app_with_what_proof_exports(self):
        app = self.dir / "exported"
        (app / "assets").mkdir(parents=True)
        (app / "index.html").write_text("<script src='/shop/app/assets/a.js'></script>")
        (app / "assets/a.js").write_text("one()")
        r = node("-e", """const { serve, base } = require(process.argv[1]); const root = process.argv[2]; (async () => { const under = base(root), s = await serve(root, under);
const get = async (p) => { const a = await fetch(`http://127.0.0.1:${s.address().port}${p}`); return `${a.status} ${await a.text()}`; };
console.log(under); console.log(await get('/shop/app/assets/a.js')); console.log((await get('/shop/app/assets/gone.js')).trim()); process.exit(0); })();""", LOOK / "proof.js", app)
        self.assertEqual(r.stdout.splitlines(), ["/shop/app", "200 one()", "404"], r.stderr)

    def test_a_second_call_for_photographs_leaves_the_first_sheet_alone(self):
        photo, out = self.dir / "photo.jpg", self.dir / "photos"
        r = node("-e", """const { launch } = require(process.argv[1]); (async () => { const b = await launch(), p = await b.newPage({ viewport: { width: 600, height: 400 } });
await p.setContent('<body style="margin:0;height:400px;background:repeating-linear-gradient(35deg,#a42 0 5px,#fed 5px 11px)">'); await p.screenshot({ path: process.argv[2], type: 'jpeg', quality: 90 }); await b.close(); })();""", LOOK / "proof.js", photo)
        self.assertTrue(photo.is_file() and photo.stat().st_size > 9000, r.stderr)
        env = instead_of(self.dir / "fake-curl", "curl", f"case \"$*\" in *https://a.example/x.jpg) cat '{photo}'; printf '\\n200 ';; *) exit 6;; esac\n")
        see = lambda: node(LOOK / "photos.js", "Thing = https://a.example/x.jpg", "--out", out, env=env)
        r = see()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(f"LOOK AT  {out / 'sheet-1.jpg'}  Thing", r.stdout)
        first = (out / "sheet-1.jpg").read_bytes()
        (out / "sheet-1.jpg").write_bytes(first + b"kept")
        self.assertIn(f"LOOK AT  {out / 'sheet-2.jpg'}  Thing", see().stdout)
        self.assertEqual({p.name for p in out.iterdir()}, {"sheet-1.jpg", "sheet-2.jpg", "photos.json"})
        self.assertEqual((out / "sheet-1.jpg").read_bytes(), first + b"kept")

    def test_plates_are_found_by_their_latin_name_and_a_book_that_has_all_of_them_is_named(self):
        photo, out = self.dir / "plate.jpg", self.dir / "plates"
        node("-e", """const { launch } = require(process.argv[1]); (async () => { const b = await launch(), p = await b.newPage({ viewport: { width: 300, height: 450 } });
await p.setContent('<body style="margin:0;height:450px;background:repeating-linear-gradient(35deg,#a42 0 5px,#fed 5px 11px)">'); await p.screenshot({ path: process.argv[2], type: 'jpeg', quality: 90 }); await b.close(); })();""", LOOK / "proof.js", photo)
        item = lambda n, title, year: {"description": f'<p><a>BioDivLibrary</a> posted a photo:</p> <p><a><img /></a></p> <p>{title}<br /> London,1.<br /> <a href="http://biodiversitylibrary.org/page/{n}">x</a> {year}</p>'}
        for name, rows in {"alcedo": [item(11, "One book for all", 1887), item(12, "A new book", 1987)], "upupa": [item(21, "Another", 1850), item(22, "One book for all", 1887)]}.items():
            (self.dir / f"{name}.json").write_text(json.dumps({"items": rows}))
        env = instead_of(self.dir / "fake-curl", "curl", f"""case "$*" in *alcedo%20atthis*) cat '{self.dir}/alcedo.json';; *upupa%20epops*) cat '{self.dir}/upupa.json';; *pagethumb*) cat '{photo}';; *) echo '{{}}';; esac; printf '\\n200'\n""")
        r = node(LOOK / "plates.js", "kingfisher = Alcedo atthis", "hoopoe = Upupa epops", "nobody = Nemo nullus", "--out", out, env=env)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(f"LOOK AT  {out / 'sheet-1.jpg'}  kingfisher 1-1, hoopoe 2-3", r.stdout)
        self.assertIn("One hand for 2 of 2: One book for all, 1887: 1 2", r.stdout)  # first in the row of the hoopoe too, before the older one
        self.assertIn("Nothing for nobody.", r.stdout)
        kept = json.loads((out / "plates.json").read_text(encoding="utf-8"))
        self.assertEqual([(p["n"], p["thing"], p["year"]) for p in kept], [(1, "kingfisher", 1887), (2, "hoopoe", 1887), (3, "hoopoe", 1850)])  # nothing younger than 1930
        self.assertEqual(kept[0]["page"], "https://www.biodiversitylibrary.org/page/11")
        if not (importlib.util.find_spec("numpy") and importlib.util.find_spec("PIL")):
            return
        env = instead_of(self.dir / "fake-curl", "curl", f"""echo x >> '{self.dir}/asked'; cat '{photo}'; printf '\\n200'\n""")
        r = node(LOOK / "plates.js", "--take", "1 1=leaf 1", "--out", out, "--to", self.dir / "art", env=env)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual({p.name for p in (self.dir / "art").iterdir()}, {"credits.json", "kingfisher-1.webp", "kingfisher-1-leaf.webp", "kingfisher-1-2.webp"}, r.stdout)
        self.assertEqual((self.dir / "asked").read_text(), "x\n")  # several pieces of one plate bring it once
        self.assertEqual(json.loads((self.dir / "art/credits.json").read_text())["kingfisher-1-leaf.webp"]["page"], "https://www.biodiversitylibrary.org/page/11")


@unittest.skipUnless(shutil.which("node"), "node is not here: the tools of kits/look are not tested")
class WithoutABrowser(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)

    def lot(self, *args):
        self.lots = json.loads(node("-p", f"JSON.stringify(require({json.dumps(str(LOOK / 'lot.js'))}).LOTS)").stdout)
        r = node(LOOK / "lot.js", *args, cwd=self.dir)
        self.assertEqual(r.returncode, 0, r.stderr)
        # a colour is printed with the question that finds its exact tone
        return r.stdout, [(k, d.split(": what in the subject")[0]) for k, d in re.findall(rf"^  ({'|'.join(self.lots)}) +(.+)$", r.stdout, re.M)]

    def test_a_tool_called_without_words_explains_itself(self):
        for tool in ("lot.js", "photos.js", "plates.js"):
            with self.subTest(tool):
                r = node(LOOK / tool, cwd=self.dir)
                self.assertEqual(r.returncode, 2, r.stderr)
                self.assertIn(f"node {tool} ", r.stdout)

    def test_a_draw_says_first_what_is_taken_and_then_one_condition_of_each_kind(self):
        out, drawn = self.lot("watches")
        taken = json.loads((LOOK / "taken.json").read_text(encoding="utf-8"))
        for line in taken["taken"] + taken["hand"]:
            self.assertIn(f"  - {line}\n", out.split("Drawn for watches:")[0])
        self.assertEqual([k for k, _ in drawn], list(self.lots))
        for kind, condition in drawn:
            self.assertIn(condition, self.lots[kind])

    def test_areas_drawn_together_share_no_condition(self):
        out, drawn = self.lot("watches", "+", "fossils", "+", "food")
        self.assertEqual(re.findall(r"^Drawn for (.+):$", out, re.M), ["watches", "fossils", "food"])
        self.assertEqual((len(drawn), len(set(drawn))), (3 * len(self.lots),) * 2, out)

    def test_a_project_remembers_its_draws_and_gives_another_one_the_second_time(self):
        (self.dir / ".brain").mkdir()
        _, before = self.lot("watches")
        out, again = self.lot("watches", "whole")
        self.assertNotIn("That is taken", out)
        self.assertEqual([k for k, _ in again], ["whole"])
        self.assertNotIn(again[0], before)
        _, other = self.lot("fossils")
        self.assertFalse(set(other) & set(before + again), "two areas of one project are built alike")
        kept = [json.loads(l) for l in (self.dir / ".brain/lots.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertEqual([(k["area"], k["kind"], k["lot"]) for k in kept],
                         [("watches", *d) for d in before + again] + [("fossils", *d) for d in other])

    def test_outside_a_project_a_draw_leaves_nothing_behind(self):
        self.lot("watches")
        self.assertEqual(list(self.dir.iterdir()), [])

    def test_a_thing_without_a_photograph_is_named(self):
        r = node(LOOK / "photos.js", "Thing = file-that-is-no-address", "--out", self.dir / "none", env=instead_of(self.dir / "bin", "curl", "exit 6\n"))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Nothing for Thing:", r.stdout)
        self.assertFalse((self.dir / "none").exists())


    def test_a_plate_that_is_not_there_or_a_wrong_box_is_said_and_nothing_is_taken(self):
        out = self.dir / "plates"
        out.mkdir()
        (out / "plates.json").write_text(json.dumps([{"n": 4, "thing": "Owl", "title": "Owls", "big": "https://a.example/4", "house": "A house", "page": "p"}]))
        r = node(LOOK / "plates.js", "--take", "9 4@.5,.1,.2,.9:.5,.5 4", "--out", out, "--to", self.dir / "pictures", env=instead_of(self.dir / "bin", "curl", "printf '\\n503'\n"))
        self.assertEqual(r.returncode, 0, r.stderr)
        for said in ("9: no plate with this number", "4@.5,.1,.2,.9:.5,.5: write 4@", "4: A house does not hand it out just now (503)"):
            self.assertIn(said, r.stdout)
        self.assertEqual(json.loads((self.dir / "pictures/credits.json").read_text()), {})

    def photo(self, name, w, h):
        png(self.dir / name, w, h, (90, 120, 60))
        with open(self.dir / name, "ab") as f:
            f.write(b"\0" * 9000)  # smaller ones are taken for a pin or a pixel
        return self.dir / name

    def take(self, what, script, *more):
        """The sheets of three photographs: two that Wikimedia keeps, the first seen as a small version, and one from a page that offers a larger one."""
        out, wiki = self.dir / "photos", "https://upload.wikimedia.org/wikipedia/commons"
        out.mkdir(exist_ok=True)
        (out / "photos.json").write_text(json.dumps([
            {"n": 1, "thing": "Tower of Hercules", "url": f"{wiki}/thumb/a/ab/Big_tower.png/500px-Big_tower.png", "page": "https://en.wikipedia.org/wiki/Tower", "file": "File:Big tower.png", "wiki": "commons.wikimedia.org"},
            {"n": 2, "thing": "Tower of Hercules", "url": f"{wiki}/c/cd/Low.png", "page": "https://en.wikipedia.org/wiki/Tower", "file": "File:Low.png", "wiki": "commons.wikimedia.org"},
            {"n": 3, "thing": "Parker 51", "url": "https://a.example/small.png", "page": "https://a.example/pens", "more": ["https://a.example/other.png", "https://a.example/large.png"]}]))
        env = instead_of(self.dir / "bin", "curl", f"for url; do :; done; echo \"$url\" >> '{self.dir}/asked'\ncase \"$url\" in {script} *) printf '\\n404 '; exit 0;; esac; printf '\\n200 '\n")
        r = node(LOOK / "photos.js", "--take", what, "--out", out, "--to", self.dir / "art", *more, env=env)
        self.assertEqual(r.stderr, "")
        asked = self.dir / "asked"
        return r, asked.read_text().splitlines() if asked.exists() else []

    def test_a_photograph_of_commons_comes_in_full_size_with_its_author_and_licence(self):
        wiki = "https://upload.wikimedia.org/wikipedia/commons"
        info = lambda file, w, by, licence, link: {"title": f"File:{file}", "imageinfo": [{"width": w, "height": w // 2, "url": f"{wiki}/o/{file}", "thumburl": f"{wiki}/t/1000px-{file}", "descriptionurl": f"https://commons.wikimedia.org/wiki/File:{file}",
            "extmetadata": {k: {"value": v} for k, v in {"Artist": by, "LicenseShortName": licence, "LicenseUrl": link, "ObjectName": f"The {file}"}.items() if v}}]}
        (self.dir / "api.json").write_text(json.dumps({"query": {"pages": [info("Low.png", 800, "", "Public domain", ""), info("Big tower.png", 4000, '<a href="//x">Jane &amp; Co</a><span style="display: none;">Jane</span>', "CC BY-SA 4.0", "https://creativecommons.org/licenses/by-sa/4.0")]}}))
        r, asked = self.take("1 2=Evening", f"*api.php*) cat '{self.dir}/api.json';; */t/1000px-Big*) cat '{self.photo('a.png', 1000, 500)}';; */o/Low.png) cat '{self.photo('b.png', 800, 400)}';;", "--wide", "1000")
        self.assertEqual(r.stdout.splitlines(), ["tower-of-hercules-1.png  1000x500  Jane & Co, CC BY-SA 4.0", "evening.png  800x400  author not named, Public domain"])
        self.assertEqual(len(asked), 3, asked)  # one question for both, then each picture once: the wide one as wide as was asked for, the other as it is
        self.assertIn("titles=File%3ABig%20tower.png%7CFile%3ALow.png", asked[0])
        self.assertEqual(size(self.dir / "art/tower-of-hercules-1.png"), (1000, 500))
        credits = json.loads((self.dir / "art/credits.json").read_text())
        self.assertEqual(credits["tower-of-hercules-1.png"], {"thing": "Tower of Hercules", "title": "The Big tower.png", "by": "Jane & Co", "licence": "CC BY-SA 4.0", "link": "https://creativecommons.org/licenses/by-sa/4.0",
                         "page": "https://commons.wikimedia.org/wiki/File:Big tower.png", "picture": f"{wiki}/o/Big tower.png"})

    def test_a_photograph_whose_author_is_not_told_is_not_taken(self):
        r, asked = self.take("1", "")
        self.assertEqual((r.stdout, len(asked)), ("1: commons.wikimedia.org does not say just now whose it is (404), so it was not taken\n", 1))
        self.assertEqual(list((self.dir / "art").iterdir()), [])

    def test_a_photograph_of_another_page_is_its_largest_and_is_added_to_the_credits(self):
        art = self.dir / "art"
        art.mkdir()
        (art / "owl.webp").write_bytes(b"owl")
        (art / "pen.png").write_bytes(b"not ours")
        (art / "credits.json").write_text(json.dumps({"owl.webp": {"thing": "Owl"}}))
        script = f"*/small.png) cat '{self.photo('s.png', 300, 200)}';; */large.png) cat '{self.photo('l.png', 1500, 1000)}';; */other.png) cat '{self.photo('o.png', 2000, 500)}';;"
        for _ in range(2):  # the second time it is written over, the file of somebody else never
            r, _ = self.take("3 3=pen", script)
            self.assertEqual(r.stdout.splitlines(), [f"{name}  1500x1000  rights not known: only for what stays private" for name in ("parker-51-3.png", "pen-2.png")])
        self.assertEqual((art / "pen.png").read_bytes(), b"not ours")
        ours = {"thing": "Parker 51", "page": "https://a.example/pens", "picture": "https://a.example/large.png", "rights": "rights not known: only for what stays private"}
        self.assertEqual(json.loads((art / "credits.json").read_text()), {"owl.webp": {"thing": "Owl"}, "parker-51-3.png": ours, "pen-2.png": ours})

    def test_a_number_that_no_sheet_has_or_a_folder_without_sheets_stops_the_take(self):
        r, asked = self.take("3 9", "")
        self.assertEqual((r.returncode, r.stdout, asked), (1, f"There is no number 9 on the sheets in {self.dir / 'photos'} (1 to 3): nothing was taken.\n", []))
        r = node(LOOK / "photos.js", "--take", "1", "--out", self.dir / "none", "--to", self.dir / "art")
        self.assertEqual((r.returncode, r.stdout), (1, f"There are no numbered sheets in {self.dir / 'none'}: make one first, or give its folder with --out.\n"))
        self.assertFalse((self.dir / "art").exists())


@unittest.skipUnless(shutil.which("node") and has_browser(), "no browser here: the sheets of photos.js are not tested")
class Photos(unittest.TestCase):
    def test_a_sheet_remembers_where_each_number_came_from_and_a_take_is_no_wider_than_asked(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            for name, w, h in (("small", 400, 300), ("large", 1600, 1200), ("tower", 500, 400)):
                node("-e", """const { launch } = require(process.argv[1]), [w, h] = process.argv.slice(3).map(Number); (async () => { const b = await launch(), p = await b.newPage({ viewport: { width: w, height: h } });
await p.setContent(`<body style="margin:0;height:${h}px;background:repeating-linear-gradient(35deg,${w === 500 ? '#046' : '#a42'} 0 5px,#fed 5px 11px)">`); await p.screenshot({ path: process.argv[2], type: 'jpeg', quality: 90 }); await b.close(); })();""", LOOK / "proof.js", d / f"{name}.jpg", w, h)
            thumb = "https://upload.wikimedia.org/wikipedia/commons/thumb/a/ab/Big_tower.jpg/500px-Big_tower.jpg"
            (d / "page.html").write_text(f'<a href="/large.jpg"><img src="small.jpg"></a><img src="{thumb}">')
            env = instead_of(d / "bin", "curl", f"""for url; do :; done
case "$url" in */pens) cat '{d}/page.html';; */small.jpg) cat '{d}/small.jpg';; */large.jpg) cat '{d}/large.jpg';; *500px-Big_tower.jpg) cat '{d}/tower.jpg';; *) exit 6;; esac; printf '\n200  %s' "$url"
""")
            for first in (1, 3):
                r = node(LOOK / "photos.js", "Pen = https://a.example/pens", "--out", d / "photos", env=env)
                self.assertIn(f"Pen: {first}-{first + 1}\n", r.stdout, r.stderr)
            kept = json.loads((d / "photos/photos.json").read_text())
            self.assertEqual([k["n"] for k in kept], [1, 2, 3, 4])
            self.assertEqual(kept[0], {"n": 1, "thing": "Pen", "url": "https://a.example/small.jpg", "page": "https://a.example/pens", "more": ["https://a.example/large.jpg"]})
            self.assertEqual(kept[1], {"n": 2, "thing": "Pen", "url": thumb, "page": "https://a.example/pens", "file": "File:Big tower.jpg", "wiki": "commons.wikimedia.org"})
            r = node(LOOK / "photos.js", "--take", "3", "--wide", "800", "--out", d / "photos", "--to", d / "art", env=env)
            self.assertEqual(r.stdout, "pen-3.jpg  800x600  rights not known: only for what stays private\n", r.stderr)


@unittest.skipUnless(importlib.util.find_spec("numpy") and importlib.util.find_spec("PIL"), "numpy or Pillow is not here: cut.py is not tested")
class Cut(unittest.TestCase):
    """A yellow page with a bird on it: dark back, white breast. What the model sees is told to it: no test asks the network."""
    BIRD = """import json, sys; sys.path.insert(0, sys.argv[1]); sys.dont_write_bytecode = True
import numpy as np; from PIL import Image, ImageDraw; import cut
page = Image.new('RGB', (900, 1200), (238, 222, 186)); d = ImageDraw.Draw(page)
d.ellipse((250, 300, 650, 900), fill=(238, 222, 186), outline=(60, 40, 30), width=6); d.pieslice((250, 300, 650, 900), 180, 360, fill=(40, 60, 50))
def seen(crop, points, wrong):
    m = Image.new('L', crop.size, 0); k = crop.width / 720; l, t = 90, 120
    ImageDraw.Draw(m).ellipse([(v - o) * k for v, o in zip((250, 300, 650, 900), (l, t, l, t))], fill=255); return np.asarray(m, dtype=np.float32) / 255
cut.find = seen
"""

    def run_it(self, code):
        r = subprocess.run([sys.executable, "-c", self.BIRD + code, str(LOOK)], capture_output=True, text=True, timeout=120, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)

    def test_the_paper_goes_the_white_breast_stays_and_old_yellow_turns_white(self):
        got = self.run_it("""out, odd = cut.cut(page, (.1, .1, .9, .9), [(.5, .4), (.5, .65)])
w, h = out.size; at = lambda x, y: list(out.getpixel((int(x * w), int(y * h)))); print(json.dumps({'size': [w, h], 'corner': at(.02, .02), 'back': at(.5, .25), 'breast': at(.5, .75), 'odd': odd}))""")
        self.assertAlmostEqual(got["size"][0] / got["size"][1], 400 / 600, delta=.02)
        self.assertEqual(got["corner"][3], 0)
        self.assertEqual((got["back"][3], got["breast"][3]), (255, 255))
        self.assertGreater(min(got["breast"][:3]), 244)
        self.assertLess(max(got["back"][:3]), 90)
        self.assertEqual(got["odd"], ["point 2 lies on bare paper (right only if the thing is white there)"])

    def test_a_dark_photograph_is_not_taken_for_paper_and_a_point_outside_is_named(self):
        got = self.run_it("""night = Image.new('RGB', (400, 300), (20, 30, 40)); same = list(cut.whiten(night)[0].getpixel((9, 9)))
try: cut.cut(page, (.1, .1, .5, .5), [(.9, .9)]); said = ''
except ValueError as e: said = str(e)
print(json.dumps([same, said]))""")
        self.assertEqual(got, [[20, 30, 40], "point 1 lies outside the box"])

    def test_pieces_are_counted_by_what_hangs_together(self):
        self.assertEqual(self.run_it("""on = np.zeros((6, 8), bool); on[1:3, 1:3] = on[4, 5:8] = True; label, sizes = cut.pieces(on); print(json.dumps([sizes.tolist(), int(label[1, 1]), int(label[4, 7]), int(label[0, 0])]))"""), [[0, 4, 3], 1, 2, 0])


class Measure(unittest.TestCase):
    """measure.py asks the model: only what it does with an answer is tested, never the question."""

    def habits(self, text):
        r = subprocess.run([sys.executable, "-c", "import json, sys; sys.path.insert(0, sys.argv[1]); import measure; print(json.dumps(measure.habits(sys.argv[2])))", str(LOOK), text],
                           capture_output=True, text=True, timeout=60, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
        return json.loads(r.stdout) if r.returncode == 0 else r.stderr

    def test_the_list_is_found_whatever_stands_around_it(self):
        self.assertEqual(self.habits('Here it is:\n```json\n["one  thing (3)", "two\\nlines", "three"]\n```\nDone.'), ["one thing (3)", "two lines", "three"])

    def test_an_answer_without_a_usable_list_is_refused(self):
        for text in ("I cannot say.", '["only", "two"]', '["a", "b", 3]', '["a", "b", " "]', json.dumps(["x"] * 10)):
            with self.subTest(text):
                self.assertIn("the reader gave no usable list", self.habits(text))

    def test_a_new_measure_keeps_what_blind_readers_saw(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            shutil.copy(LOOK / "measure.py", d)
            (d / "taken.json").write_text(json.dumps({"model": "old", "taken": ["old"], "seen": "66 readings", "hand": ["one roof for all"]}))
            (d / "answers.jsonl").write_text(json.dumps({"x": "my coins", "text": "A tray."}) + "\n")
            (d / "said.json").write_text(json.dumps({"result": '["a tray", "a serif", "a cream ground"]', "total_cost_usd": 0}))
            r = subprocess.run([sys.executable, d / "measure.py", "new-model", "--from", d / "answers.jsonl"], capture_output=True, text=True, timeout=60,
                               env=instead_of(d / "bin", "claude", f"cat '{d / 'said.json'}'\n"))
            self.assertEqual(r.returncode, 0, r.stderr)
            got = json.loads((d / "taken.json").read_text(encoding="utf-8"))
        self.assertEqual((got["model"], got["taken"]), ("new-model", ["a tray", "a serif", "a cream ground"]))
        self.assertEqual((got["seen"], got["hand"]), ("66 readings", ["one roof for all"]))

    def test_what_was_measured_is_complete(self):
        taken = json.loads((LOOK / "taken.json").read_text(encoding="utf-8"))
        for key in ("model", "measured", "how", "seen"):
            self.assertTrue(taken.get(key), key)
        for key in ("taken", "hand"):
            self.assertTrue(taken.get(key) and all(isinstance(x, str) and x.strip() for x in taken[key]), key)


class Skill(unittest.TestCase):
    def setUp(self):
        self.text = (LOOK.parents[1] / ".claude/skills/brain-create/SKILL.md").read_text(encoding="utf-8")
        self.page = (LOOK / "README.md").read_text(encoding="utf-8")

    def test_the_skill_is_short(self):
        # The only text a visual build reads, in place of brain-project. 1,500 bytes more since the plates came to it, 1,500 more since each device and use gets a composition of its own (his word, 22 December),
        # 700 more since the opening is looked at before the rest exists, 400 more for photographs and pictures as fine as the screen (his words, 23 December),
        # 300 more so that he can open it before the last hour, 600 more so that what stands beside a plate is of its kind and a builder's own pictures are measured too.
        # 1,000 more so that somebody with wishes uses it before he does (his word, 23 December: the use counts as much as the look),
        # 600 more for what he said of the first openings a real project got: colours that are the subject's own, and a home that fits everything still to come.
        # 800 more for the build that failed although its own stranger had said why in time: that look's first word decides, and what two of them stumble over goes.
        body = re.sub(r"\A---\n.*?\n---\n+", "", self.text, flags=re.S)
        self.assertNotEqual(body, self.text)
        # 200 more for what his own word is worth against a stranger's mark: strangers would have thrown away the two openings he loves.
        # 6,000 more since one maker does the whole of it for about what the work costs without the brain (his word, 23 December): what it may cost, what the main chat does, the sheet of
        # views, two strangers, pictures that are the drawing. One agent reads it once, for four cents; a build it saves from one wrong turn costs a dollar less.
        # Two pages since 24 December: the main chat, which only calls the maker, carried the maker's page through all its rounds. Together no longer than the one page was, but for its head.
        # 300 more on the first since 24 December: in his chats a helper has no helpers, so the main chat brings the maker its two strangers.
        self.assertLessEqual(len(body.encode()), 3950)
        self.assertLessEqual(len(self.page.encode()), 22200)

    def test_each_page_says_only_what_its_reader_does(self):
        self.assertIn("LOOK/README.md", self.text)
        self.assertNotIn("SKILL.md", self.page)
        for only_main in ("BRAIN release", "BRAIN close", "BRAIN init", "SendMessage"):
            self.assertEqual((only_main in self.text, only_main in self.page), (True, False), only_main)

    def test_the_stranger_comes_also_where_a_helper_has_no_helpers(self):
        # Every cloud chat of his sets CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=1: the maker has no tool to call an `eye`. It writes a file, ends its turn with one line, and the chat that called it does the rest.
        agent = lambda n: (LOOK.parents[1] / f".claude/agents/{n}.md").read_text(encoding="utf-8")
        self.assertIn("`STRANGER <path of the file>`", agent("maker"))
        self.assertIn("`STRANGER <file>`", self.text)
        # Two at once since 24 December (0.13.12): one after the other cost a second round of repairs, eight minutes and a dollar.
        for text in (self.page, self.text):
            self.assertIn("two `eye`s", text.replace("Two `eye`s", "two `eye`s"))
            self.assertIn("list-1.md", text)
            self.assertIn("list-2.md", text)
        self.assertRegex(agent("eye"), r"(?m)^tools: Read, Write$")  # its answer goes from file to file, not through the main chat

    def test_the_skill_points_to_tools_that_exist(self):
        named = set(re.findall(r"\bLOOK/([\w./-]*\w)", self.text + self.page))
        self.assertLessEqual({"proof.js", "choose.js", "lot.js", "plates.js"}, named)
        handed = {rel.removeprefix(".brain/look/") for rel in contract.LOOK_TOOLS}  # what a chat without the brain finds in its project
        self.assertEqual([n for n in sorted(named) if not (LOOK / n).is_file() and n not in handed], [])


if __name__ == "__main__":
    unittest.main()
