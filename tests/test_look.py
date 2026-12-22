"""The two tools for visual work (kits/look): proof.js photographs a page screen by screen and names the
faults a machine can prove; choose.js builds the page on which the owner picks between versions."""
import contextlib
import json
import os
import re
import shutil
import struct
import subprocess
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


def size(path: Path) -> tuple:
    return struct.unpack(">II", path.read_bytes()[16:24])


def page(body: str, css: str = "") -> str:
    return ('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>t</title>'
            f"<style>body{{margin:0;padding:16px;font:17px/1.5 sans-serif;color:#222;background:#fff}}{css}</style>{body}")


# One fault each. The word is the heading of the report, the last item what must be named.
FAULTS = {
    "sideways": (page('<p>Prices</p><div class="table"><p>A table that is too wide</p></div>', ".table{width:600px}"), "scrolls sideways", "div.table is 600 px"),
    "cut": (page('<p class="label">A label much longer than its narrow box</p>', ".label{width:120px;white-space:nowrap;overflow:hidden}"), "text cut off", "cut by p.label"),
    "overlap": (page('<div class="a"><span>Name of the shell</span><b>Found in June</b></div>', ".a{position:relative}b{position:absolute;left:30px;top:4px}"), "text over text", "Found in June"),
    "contrast": (page('<p>Fine</p><p class="photo">White words on a pale picture</p>', ".photo{padding:20px;color:#fff;background:linear-gradient(90deg,#ddd,#eee)}"), "too little contrast", "White words"),
    "dialog": (page('<p>Fine</p><dialog><p>Name of the shell</p><button>Save it</button></dialog><script>document.querySelector("dialog").showModal()</script>',
                    "dialog{position:fixed;inset:40px 16px auto;height:1000px;max-height:none}button{position:absolute;bottom:16px;height:48px}"), "text cut off", "“Save it” button in dialog ends 2"),
    "value": (page('<p>Fine</p><p class="year">Built in <b>undefined</b></p>'), "a value that went wrong", "“undefined” b"),
    "tap": (page('<p>Fine</p><button>x</button>', "button{width:24px;height:24px;padding:0;font-size:16px}"), "tap target", "24 x 24 px"),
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

    def test_the_same_pictures_are_not_given_twice_for_the_dark(self):
        """The colour of a hidden button is another one in the dark, and nothing on the page is."""
        html = page('<h1>Always light</h1><p class="photo">White words</p><button hidden>More</button>', ":root{color-scheme:light dark}.photo{color:#fff;background:#eee}")
        r, out = self.proof("same", html)
        self.assertIn("Note: no dark version: the page looks the same when the phone is set to dark", r.stdout)
        self.assertEqual([p.name for p in out.iterdir()], ["phone-1.png"])
        self.assertNotIn("dark-1", r.stdout)
        below = page('<h1>Always light</h1><div style="height:1200px"></div><p class="b">The end</p>', ":root{color-scheme:light dark}.b{background:light-dark(#fff,#223);color:light-dark(#222,#eee);padding:40px}")
        self.assertIn("phone-dark-1.png", {p.name for p in self.proof("below", below)[1].iterdir()}, "one screen that changes is a dark version")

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
        shot = re.search(r"\S*phone-1\.png", r.stdout)
        self.assertTrue(shot and Path(shot.group()).is_file() and Path(shot.group()).is_relative_to(self.dir / "aside"), r.stdout + r.stderr)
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


class Skill(unittest.TestCase):
    def test_the_skill_is_short_and_points_to_tools_that_exist(self):
        text = (LOOK.parents[1] / ".claude/skills/brain-create/SKILL.md").read_text(encoding="utf-8")
        self.assertLess(len(text.encode()), 4100)
        for tool in ("proof.js", "choose.js"):
            self.assertIn(tool, text)
            self.assertTrue((LOOK / tool).is_file())


if __name__ == "__main__":
    unittest.main()
