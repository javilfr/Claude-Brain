"""The two tools for visual work (kits/look): proof.js photographs a page screen by screen and names the
faults a machine can prove; choose.js builds the page on which the owner picks between versions."""
import json
import re
import struct
import subprocess
import tempfile
import unittest
import zlib
from pathlib import Path

LOOK = Path(__file__).resolve().parents[1] / "kits" / "look"


def node(*args, cwd=None):
    return subprocess.run(["node", *map(str, args)], capture_output=True, text=True, timeout=240, cwd=cwd)


def has_browser() -> bool:
    try:
        return node("-e", "require('playwright').chromium.launch().then(b=>b.close())").returncode == 0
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
    "tap": (page('<p>Fine</p><button>x</button>', "button{width:24px;height:24px;padding:0;font-size:16px}"), "tap target", "24 x 24 px"),
}
# Everything here looks like a fault to a careless check, and is none.
CLEAN = page("""<header><b>Shells</b></header><h1>Three finds of the week</h1>
<div class="strip"><i>First of a row that scrolls</i><i>Second of a row that scrolls</i></div>
<button class="small" aria-label="Close">x</button><p>Read <a href="#n">the note</a> before you go on with it.</p>
<div class="fold"><p>Text folded away on purpose</p></div><span class="sr">Only for a screen reader</span>
<p class="turned">Spine title</p><p class="dark">Light words on a dark ground</p><div id="n"></div><footer>Bar at the foot</footer>
<script>for (let i = 0; i < 30; i += 1) document.getElementById('n').insertAdjacentHTML('beforeend', '<p>Row ' + i + ' of a long list</p>');</script>""",
             """body{padding-bottom:80px}header,footer{position:fixed;left:0;right:0;height:56px;line-height:56px;background:#fff;padding:0 16px;z-index:1}header{top:0}footer{bottom:0}h1{margin-top:60px;line-height:1}
.strip{display:flex;overflow-x:auto;gap:12px}.strip i{flex:0 0 260px}.small{width:24px;height:24px;padding:0;position:relative;margin:12px;font-size:16px}.small::after{content:"";position:absolute;inset:-12px}
.fold{height:0;overflow:hidden}.sr{position:absolute;width:1px;height:1px;overflow:hidden}.turned{writing-mode:vertical-rl;font-size:20px}.dark{background:#234;color:#fff;padding:12px}""")
STAGE = page('<h1>Two states</h1><button id="o">Open the note</button><div id="d" hidden>The note <input id="t" aria-label="note"></div><canvas width="358" height="300"></canvas><img src="http://127.0.0.1:9/never.png" hidden>',
             ":root{color-scheme:light dark}body{background:light-dark(#fff,#223);color:light-dark(#222,#eee)}button,input{min-height:48px;font-size:17px}") + """
<script>o.onclick = () => { d.hidden = false; };
const c = document.querySelector('canvas').getContext('2d'); let n = 0; (function draw() { n += 1; c.fillStyle = `hsl(${n % 360} 50% 50%)`; c.fillRect(0, 0, 358, 300); requestAnimationFrame(draw); })();
setInterval(() => fetch('data:,x'), 50);</script>"""


@unittest.skipUnless(has_browser(), "node with Playwright and its Chromium is not here: kits/look is not tested")
class Look(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.dir = Path(cls.tmp.name)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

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
        for name, w, h, colour in (("1 Plain.png", 300, 300, (200, 60, 40)), ("2 Bold.png", 300, 300, (30, 90, 160)), ("2b.png", 300, 300, (30, 60, 90)), ("10 Quiet.png", 3000, 3000, (240, 240, 235))):
            png(pics / name, w, h, colour)
        (pics / "options.json").write_text(json.dumps({"1": "one flat colour", "2": {"line": "the same </script> in blue"}}))
        out = self.dir / "menu.html"
        r = node(LOOK / "choose.js", pics, "--title", "Mark", "--question", "Which one?", "--out", out)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("3 versions: 1 Plain, 2 Bold (2 pictures), 10 Quiet", r.stdout)
        self.assertIn("No line on what is different for 10", r.stdout)
        data = json.loads(re.search(r'id="data">(.*?)</script>', out.read_text(encoding="utf-8"), re.S).group(1))
        self.assertEqual([(o["n"], len(o["pictures"])) for o in data["options"]], [(1, 1), (2, 2), (10, 1)])
        drive = self.dir / "drive.js"
        drive.write_text("""const { chromium } = require('playwright'); (async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 390, height: 844 } });
p.on('pageerror', (e) => { console.log('ERROR ' + e.message); }); await p.goto('file://' + process.argv[2]); await p.click('text=Choose 1'); await p.click('#v-all'); await p.click('[data-n="10"]'); await p.click('text=Mix into 1'); await p.click('text=colours');
console.log(await p.textContent('#line')); await p.reload(); console.log(await p.textContent('#line')); await b.close(); })();""")
        self.assertEqual(node(drive, out).stdout.splitlines(), ["1, with the colours of 10"] * 2)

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
        self.assertLess(len(text.encode()), 3500)
        for tool in ("proof.js", "choose.js"):
            self.assertIn(tool, text)
            self.assertTrue((LOOK / tool).is_file())


if __name__ == "__main__":
    unittest.main()
