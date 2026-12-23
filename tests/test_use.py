"""The tools that use an app before he does (kits/look): use.js tries by machine what every hand expects, hand.js is
the finger and the eyes of somebody with a wish, and leaf.js gives an app what use.js looks for."""
import json
import re
import shutil
import tempfile
import unittest
from pathlib import Path

from tests.test_look import LOOK, has_browser, node, page

NAMES = ["Hornby", "Marin", "Ness", "Orford", "Pladda", "Quay"]
CSS = "main{min-height:100vh;box-sizing:border-box}li{padding:40px 0}.sheet{position:fixed;inset:0;background:#fff;padding:20px;z-index:5}nav a,.all{display:inline-block;padding:14px}button{min-height:48px}"
SHEET = "const s=document.createElement('div');s.className='sheet';s.innerHTML='<h2>The signs</h2><p>A white square is a day mark, a red ring a fog signal.</p><button>Close</button>';document.body.append(s);"


def app(folder: Path, kept: bool) -> Path:
    """Six towers and their list; with leaf.js, or as they are built when nobody thinks of the hand."""
    (folder / "towers").mkdir(parents=True)
    rows = "".join(f'<li><a href="towers/{n.lower()}.html">The light of {n}</a><br>Built in {1800 + i * 11}, {20 + i} metres high.</li>' for i, n in enumerate(NAMES))
    head = f'<main><h1>Six towers</h1><p>From north to south.</p><button id="k">What the signs mean</button><ul>{rows}</ul><p>That is all of them.</p></main>'
    if kept:
        shutil.copy(LOOK / "leaf.js", folder / "leaf.js")
        head += f"<script type=module>import{{layer}}from'./leaf.js';k.onclick=()=>{{{SHEET}const done=layer(()=>s.remove());s.querySelector('button').onclick=done}}</script>"
    else:
        head += f"<script>k.onclick=()=>{{{SHEET}s.querySelector('button').onclick=()=>s.remove()}}</script>"
    (folder / "index.html").write_text(page(head, CSS))
    for i, n in enumerate(NAMES):
        near = {"prev": NAMES[i - 1].lower() + ".html" if i else "", "next": NAMES[i + 1].lower() + ".html" if i + 1 < len(NAMES) else ""}
        text = "".join(f"<p>{n} stands on rock. In year {k} the keeper of {n} wrote about the oil and the ships that passed at night.</p>" for k in range(12))
        body = f'<main><a class="all" href="../index.html">All towers</a><h1>{n}</h1>{text}'
        if kept:
            links = "".join(f'<a href="{u}">{w}</a>' for u, w in ((near["prev"], "North of it"), (near["next"], "South of it")) if u)
            body += (f"<nav>{links}</nav></main><script type=module>import{{leaf,wayBack}}from'../leaf.js';"
                     f"leaf({{page:document.querySelector('main'),prev:{near['prev']!r},next:{near['next']!r},up:'../index.html'}});wayBack(document.querySelector('.all'))</script>")
        (folder / "towers" / f"{n.lower()}.html").write_text(page(body + "</main>", CSS))
    return folder


class Without(unittest.TestCase):
    """What needs no browser."""

    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.dir, True)

    def test_each_says_what_it_needs(self):
        for tool, args, told in (("use.js", [self.dir], "no index.html in"), ("hand.js", [], "node hand.js open"), ("hand.js", ["do", "tap Marin", "--as", "nobody-here"], "nothing is open"),
                                 ("hand.js", ["open"], "what is to be opened"), ("hand.js", ["open", self.dir, "--as", "../x"], "a short name"), ("hand.js", ["open", self.dir, "--fast"], "unknown option --fast")):
            r = node(LOOK / tool, *args)
            self.assertEqual(r.returncode, 1, (tool, args, r.stdout))
            self.assertIn(told, r.stderr)
            self.assertEqual(r.stderr.count(f"{tool}:"), 1, r.stderr)

    def test_the_file_for_the_app_names_everything_it_gives(self):
        text = (LOOK / "leaf.js").read_text()
        self.assertEqual(sorted(re.findall(r"^export function (\w+)", text, re.M)), ["layer", "leaf", "wayBack"])
        self.assertIsNone(re.search(r"^import ", text, re.M))  # it is copied into any app and needs nothing beside it


@unittest.skipUnless(has_browser(), "no browser here")
class Used(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.dir, True)

    def test_a_machine_finds_what_every_hand_expects(self):
        r = node(LOOK / "use.js", app(self.dir / "plain", False), "--json", self.dir / "found.json")
        self.assertEqual(r.returncode, 0, r.stderr)
        for line in ("7 pages known, 7 opened", "Back: what opens over the page is not closed by Back", "Back: Escape does not close what opens at the computer: “What the signs mean”",
                     "Leafing: no link leads to the next one", "Leafing: a swipe to the side does nothing", "Leafing: the arrow keys do nothing at the computer", "5 things in the way"):
            self.assertIn(line, r.stdout)
        self.assertEqual({k: len(v) for k, v in json.loads((self.dir / "found.json").read_text())["found"].items()}, {"back": 2, "leaf": 3, "home": 0, "hold": 0, "near": 0, "wait": 0})
        r = node(LOOK / "use.js", app(self.dir / "kept", True))
        self.assertIn("Nothing in the way", r.stdout, r.stderr)

    def test_pins_that_share_a_thumb_and_a_map_that_keeps_the_finger_are_named(self):
        pins = "".join(f'<a href="{n}.html" style="position:absolute;left:{x}px;top:{y}px;width:24px;height:24px">{n}</a>' for n, x, y in (("Ribe", 90, 60), ("Tarp", 104, 72), ("Lemvig", 200, 160)))
        (self.dir / "index.html").write_text(page(f'<h1>The coast</h1><div style="position:relative;height:420px;touch-action:none;background:#cde" aria-label="The coast">{pins}</div>'
                                                  + "<p>One of the towns on this coast and what they are known for.</p>" * 30))
        for n in ("Ribe", "Tarp", "Lemvig"):
            (self.dir / f"{n}.html").write_text(page(f'<h1>{n}</h1><p>A town.</p><a href="index.html" style="display:block;padding:14px">The coast</a>'))
        r = node(LOOK / "use.js", self.dir)
        self.assertIn("“Ribe” and “Tarp” on the opening", r.stdout, r.stderr)
        self.assertNotIn("Lemvig” on", r.stdout)
        self.assertIn("Holds the finger: a finger that starts on it moves that and not the page: The coast on the opening", r.stdout)
        # the same pins, and the first touch shows the names of both
        names = ("<script>document.querySelector('[aria-label]').onclick=(e)=>{e.preventDefault();document.querySelector('nav')?.remove();const n=document.createElement('nav');"
                 "n.innerHTML='<a href=\\'Ribe.html\\'>Ribe, the oldest</a><a href=\\'Tarp.html\\'>Tarp</a>';for(const a of n.children)a.style.cssText='display:block;padding:14px';e.currentTarget.after(n)}</script>")
        (self.dir / "index.html").write_text((self.dir / "index.html").read_text().replace("</body>", names + "</body>") if "</body>" in (self.dir / "index.html").read_text()
                                             else (self.dir / "index.html").read_text() + names)
        r = node(LOOK / "use.js", self.dir)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("Too close", r.stdout)

    def test_a_stroke_leafs_and_leaves_alone_what_is_not_its_own(self):
        script = """
const { launch, serve, base } = require('./proof.js');
(async () => {
  const dir = process.argv[1], s = await serve(dir, base(dir)), at = `http://127.0.0.1:${s.address().port}${base(dir)}/`, b = await launch(), out = {};
  const c = await b.newContext({ viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true }), p = await c.newPage(), cdp = await c.newCDPSession(p);
  const wait = (ms) => p.waitForTimeout(ms), h = () => p.evaluate(() => document.querySelector('h1').textContent);
  const stroke = async (x0, y0, x1, y1) => {
    await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x: x0, y: y0 }] });
    for (let i = 1; i <= 8; i += 1) { await cdp.send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: [{ x: x0 + (x1 - x0) * i / 8, y: y0 + (y1 - y0) * i / 8 }] }); await wait(12); }
    await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }); await wait(900);
  };
  await p.goto(at); await p.getByText('The light of Marin').tap(); await wait(600);
  out.opened = await h();
  await stroke(320, 400, 60, 410); out.left = await h();
  await stroke(200, 500, 210, 250); out.down = [await h(), await p.evaluate(() => scrollY > 80)];
  await stroke(8, 400, 300, 400); out.edge = await h();
  await stroke(200, 400, 170, 402); out.short = [await h(), await p.evaluate(() => document.querySelector('main').getBoundingClientRect().left)];
  await p.evaluate(() => { const r = document.createElement('div'); r.style.cssText = 'position:fixed;top:300px;left:0;width:300px;height:200px;overflow-x:auto'; r.innerHTML = '<div style="width:2000px;height:180px">a row</div>'; document.querySelector('main').append(r); });
  await stroke(280, 400, 60, 400); out.row = await h();
  await p.goto(at + 'towers/marin.html'); await stroke(320, 400, 60, 410); await stroke(60, 400, 320, 410); await stroke(60, 400, 320, 410); await stroke(60, 400, 320, 410); out.first = [await h(), await p.evaluate(() => document.querySelector('main').style.transform)];
  // two leaves, then the link to the list: at the line one came from
  await p.goto(at); await p.evaluate(() => scrollTo(0, 120)); await p.getByText('The light of Marin').tap(); await wait(600); await stroke(320, 400, 60, 410); await stroke(320, 400, 60, 410);
  out.leaves = await h(); await p.locator('.all').tap(); await wait(700); out.list = [await h(), await p.evaluate(() => Math.round(scrollY))];
  // keys, but never in a field
  const q = await (await b.newContext({ viewport: { width: 1200, height: 800 } })).newPage(); await q.goto(at + 'towers/ness.html'); await q.keyboard.press('ArrowRight'); await q.waitForTimeout(600); out.key = await q.evaluate(() => document.querySelector('h1').textContent);
  await q.evaluate(() => { const i = document.createElement('input'); document.body.append(i); i.focus(); }); await q.keyboard.press('ArrowRight'); await q.waitForTimeout(400); out.field = await q.evaluate(() => document.querySelector('h1').textContent);
  // a sheet: its own button, Back and Escape each close it once, and the page stays
  await q.goto(at); const open = () => q.evaluate(() => document.querySelectorAll('.sheet').length); out.sheet = [];
  for (const how of ['button', 'Escape', 'back']) { await q.locator('#k').click(); const n = await open(); if (how === 'button') await q.locator('.sheet button').click(); else if (how === 'back') await q.goBack(); else await q.keyboard.press('Escape'); await q.waitForTimeout(300); out.sheet.push([n, await open(), await q.evaluate(() => document.querySelector('h1').textContent)]); }
  console.log(JSON.stringify(out)); await b.close(); s.close();
})().catch((e) => { console.error(e); process.exit(1); });"""
        r = node("-e", script, app(self.dir / "kept", True), cwd=LOOK)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout), {
            "opened": "Marin", "left": "Ness", "down": ["Ness", True], "edge": "Ness", "short": ["Ness", 16], "row": "Ness", "first": ["Hornby", ""], "leaves": "Orford", "list": ["Six towers", 120],
            "key": "Orford", "field": "Orford", "sheet": [[1, 0, "Six towers"]] * 3})

    def test_somebody_with_a_wish_has_a_finger_and_sees_what_it_does(self):
        name = f"t-{self.dir.name[-6:]}".replace("_", "-")
        hand = lambda *a: node(LOOK / "hand.js", *a, "--as", name)
        r = hand("open", app(self.dir / "kept", True), "--at", "2026-10-17T19:40", "--zone", "Europe/Lisbon")
        self.addCleanup(hand, "close")
        self.assertIn("1. look: as it stands", r.stdout, r.stderr)
        r = hand("do", 'wish "how high is Marin"', "tap Orford", "tap The light of Marin", "back")
        said = r.stdout.splitlines()
        self.assertRegex(said[1], r"tap Orford: .*(another page|not on the screen)")
        r = hand("do", "open towers/marin.html", "swipe left", "tap nobody wrote this")
        self.assertIn("swipe left: another page", r.stdout)
        self.assertIn('nothing on this page says "nobody wrote this"', r.stdout)
        shown = Path(re.search(r"look at (\S+)", r.stdout)[1])
        self.assertTrue(shown.is_file())
        self.assertIn("how high is Marin", hand("close").stdout)
        self.assertEqual(hand("do", "look").returncode, 1)


if __name__ == "__main__":
    unittest.main()
