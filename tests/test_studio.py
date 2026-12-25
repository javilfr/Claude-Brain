"""The studio's tools (kits/look): the hands that draw, the map of any region, a picture that becomes a screen, the blind choice.

No test asks the network: fonts come from this machine, mountains and towns are made up here."""
import ast
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from tests.test_look import LOOK, has_browser, node, size

HANDS = ("thread", "crayon", "paint", "card", "lino")
DRAWS = all(importlib.util.find_spec(m) for m in ("numpy", "cv2", "scipy", "PIL"))
FONT = next((f for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf") if os.path.exists(f)), None)

# Everything the hands would fetch, made here: one font, one mountain in every tile of heights.
AT_HOME = """import sys, os
sys.dont_write_bytecode = True
sys.path[:0] = [%(look)r, %(hands)r]
import numpy as np
from PIL import Image, ImageDraw
import world
def fetch(url, path, tries=4):
    if not os.path.exists(path):
        assert 'terrarium' in url or 'elevation' in url, 'this test asks the network for ' + url
        os.makedirs(os.path.dirname(path), exist_ok=True)
        y, x = np.mgrid[0:256, 0:256]
        m = 32768 + 1800 + 900 * np.sin(x / 41.) * np.cos(y / 53.)
        Image.fromarray(np.stack([m // 256, m %% 256, m * 256 %% 256], -1).astype(np.uint8)).save(path, 'PNG')
    return path
world.fetch = fetch
world.font = lambda name, weight=400, italic=False: %(font)r
"""


def manual(name: str) -> str:
    return ast.get_docstring(ast.parse((LOOK / "hands" / f"{name}.py").read_text(encoding="utf-8")))


def example(name: str) -> str:
    """The small picture that stands in the head of the file, as somebody would copy it."""
    lines, on = [], False
    for line in manual(name).splitlines():
        on = on or line.startswith(f"    from {name} import *")
        if on and line.strip() and not line.startswith("    "):
            break
        if on:
            lines.append(line[4:])
    return "\n".join(lines)


def python(code: str, cwd: str, *words):
    env = {**os.environ, "HOME": cwd, "PYTHONDONTWRITEBYTECODE": "1", "OMP_NUM_THREADS": "1"}
    return subprocess.run([sys.executable, "-c", AT_HOME % {"look": str(LOOK), "hands": str(LOOK / "hands"), "font": FONT} + code, *map(str, words)], cwd=cwd, env=env, capture_output=True, text=True, timeout=400)


class Manuals(unittest.TestCase):
    def test_a_head_is_read_in_two_minutes_and_names_what_every_hand_has(self):
        for name in HANDS:
            head = manual(name)
            self.assertLess(len(head), 6000, name)
            missing = [w for w in ("Sheet(", "area(", "line(", "after(", "words(", "person(", "people", "piece(", "save(", "SPOILS", "night") if w not in head]
            self.assertEqual(missing, [], f"{name}: its head does not name")
            tree = ast.parse((LOOK / "hands" / f"{name}.py").read_text(encoding="utf-8"))
            can = {f.name for c in tree.body if isinstance(c, ast.ClassDef) and c.name == "Sheet" for f in c.body if isinstance(f, ast.FunctionDef)}
            self.assertEqual({"area", "line", "after", "words", "person", "piece", "save"} - can, set(), f"{name}: what every hand can do is missing")

    def test_no_hand_says_who_asks_or_reads_a_place_only_this_machine_has(self):
        for file in [*(LOOK / "hands").glob("*.py"), LOOK / "map.py", LOOK / "scene.py"]:
            text = file.read_text(encoding="utf-8")
            self.assertNotRegex(text, r"/tmp/claude|/home/user|/root/(?!\.ccr)|scratchpad|@[\w-]+\.(com|net|org)", file.name)
            self.assertNotIn("flickr", text.lower(), file.name)

    def test_whoever_stands_on_the_two_sheets_is_named(self):
        names = (LOOK / "hands" / "CREDITS.md").read_text(encoding="utf-8")
        for of in ("Berthold Werner", "Gerald England", "William Stephens", "Sputniktilt", "OpenStreetMap", "Terrain Tiles", "CC BY-SA 4.0"):
            self.assertIn(of, names)


@unittest.skipUnless(DRAWS and FONT, "numpy, opencv, scipy, pillow and a font of this machine are needed")
class Hands(unittest.TestCase):
    def test_the_small_picture_in_every_head_comes_out_as_it_stands_there(self):
        def draw(name):
            with tempfile.TemporaryDirectory() as d:
                bird = "im = Image.new('RGBA', (300, 420), 0); d = ImageDraw.Draw(im); d.ellipse((40, 60, 260, 300), fill=(120, 130, 150, 255)); d.rectangle((140, 290, 152, 410), fill=(60, 50, 40, 255)); im.save('heron.png')\n"
                r = python(bird + re.sub(r"px=[23]", "px=1", example(name)), d)
                if r.returncode:
                    return name, r.stderr[-900:], None
                made = [p for p in Path(d).glob("*.png") if size(p)[0] == 390]
                look = python("im = Image.open(sys.argv[1]).convert('RGB'); a = np.asarray(im).astype(int); print(im.size[0], im.size[1], len(np.unique((a // 16).reshape(-1, 3), axis=0)), round(float(a.std()), 1))", d, made[0]) if made else None
                return name, "" if made else "nothing was saved", look and look.stdout.split()
        with ThreadPoolExecutor(3) as pool:
            for name, wrong, got in pool.map(draw, HANDS):
                self.assertFalse(wrong, f"{name}: {wrong}")
                self.assertEqual(got[0], "390", name)
                self.assertIn(got[1], ("844", "500", "300"), name)
                self.assertGreater(int(got[2]), 60, f"{name}: a flat picture")
                self.assertGreater(float(got[3]), 15, f"{name}: a flat picture")

    def test_a_piece_has_a_clear_ground_and_the_same_seed_gives_the_same_piece(self):
        code = """import importlib
hand = importlib.import_module(sys.argv[1]); from world import *
egg = lambda t: t.area([(45 + 30 * np.cos(a), 45 + 22 * np.sin(a)) for a in np.linspace(0, 6.28, 24)[:-1]], COLOUR)
COLOUR = 'red' if sys.argv[1] == 'lino' else '#c2452f'
def one(seed):
    s = hand.Sheet(120, 120, px=1, seed=seed, **({'inks': hand.LAKE} if sys.argv[1] == 'lino' else {}))
    p = np.asarray(s.piece(egg, 90, 90)); return p.astype(float) / (255 if p.dtype == np.uint8 else 1)
a, b, c = one(3), one(3), one(4)
s = hand.Sheet(120, 120, px=1, seed=3, **({'inks': hand.LAKE} if sys.argv[1] == 'lino' else {}))
lay('out/phone/egg.rest.png', s.piece(egg, 90, 90), 100, 200, 390, 844, 1)
q = Image.open('out/phone/egg.rest.png'); box = q.getchannel('A').point(lambda v: 255 if v > 150 else 0).getbbox()
assert (q.size, q.mode) == ((390, 844), 'RGBA') and abs(box[0] - 115) < 6 and abs(box[1] - 223) < 6 and box[2] < 186 and box[3] < 276, (q.size, box)
print(a.shape[2], round(float(a[2, 2, 3]), 2), round(float(a[45, 45, 3]), 2), round(float(np.abs(a - b).max()), 3), round(float(np.abs(a - c).max()), 3))"""

        def piece(name):
            with tempfile.TemporaryDirectory() as d:
                r = python(code, d, name)
                return name, r.stderr[-900:] if r.returncode else "", r.stdout.split()[-5:]
        with ThreadPoolExecutor(3) as pool:
            for name, wrong, got in pool.map(piece, HANDS):
                self.assertFalse(wrong, f"{name}: {wrong}")
                self.assertEqual(got[0], "4", name)
                self.assertLess(float(got[1]), .05, f"{name}: the corner is not clear")
                self.assertGreater(float(got[2]), .9, f"{name}: the thing is not covered")
                self.assertLess(float(got[3]), .01, f"{name}: the same seed, another piece")
                self.assertGreater(float(got[4]), .01, f"{name}: another seed, the same piece")

    def test_one_sheet_shows_the_whole_and_the_places_beside_their_photographs(self):
        with tempfile.TemporaryDirectory() as d:
            r = python("""im = Image.new('RGB', (1170, 2532), '#f0f0f0'); k = ImageDraw.Draw(im)
k.rectangle((540, 840, 660, 960), fill='#d02020'); im.save('try.png'); Image.new('RGB', (300, 200), '#2030d0').save('ph.png'); Image.new('RGB', (2880, 1800), '#20a040').save('desk.png')""", d)
            self.assertEqual(r.returncode, 0, r.stderr[-600:])
            tool = [sys.executable, str(LOOK / "hands" / "world.py"), "look"]
            for words in (["try.png", "200,300", "90,600,ph.png", "--out", "one.png"], ["try.png", "desk.png", "--out", "two.png"], ["try.png", "0,0", "390,844", "--out", "rim.png"]):
                r = subprocess.run([*tool, *words], cwd=d, capture_output=True, text=True, timeout=120)
                self.assertEqual(r.returncode, 0, r.stderr[-600:])
            r = python("""one, two, rim = (np.asarray(Image.open(n).convert('RGB')).astype(int) for n in ('one.png', 'two.png', 'rim.png'))
red = lambda a: ((a[..., 0] > 180) & (a[..., 1] < 80)).sum(); blue = lambda a: ((a[..., 2] > 180) & (a[..., 0] < 80)).sum(); green = lambda a: ((a[..., 1] > 130) & (a[..., 0] < 80)).sum()
print(one.shape[0], one.shape[1], red(one[:, :390]), red(one[:, 400:]), blue(one[:, 400:]), blue(one[:, :390]), two.shape[1], green(two), rim.shape[1])""", d)
            self.assertEqual(r.returncode, 0, r.stderr[-600:])
            h, w, small, large, photo, none, both, desk, rim = map(int, r.stdout.split())
        self.assertLess(h * w, 1300 * 900, "the sheet is to be cheaper than the picture")
        self.assertGreater(large, small * 5, "the place is shown larger than in the whole")
        self.assertGreater(photo, 50000)
        self.assertEqual(none, 0)
        self.assertGreater(both, 390 + 700)
        self.assertGreater(desk, 200000)
        self.assertGreater(rim, 390, "a place at the rim is moved inside")

    def test_what_a_fresh_machine_lacks_is_fetched_once_by_whoever_draws_first(self):
        for f in [*(LOOK / "hands").glob("*.py"), LOOK / "map.py"]:
            lines = f.read_text(encoding="utf-8").splitlines()
            late = [n for n, x in enumerate(lines) if re.match(r"\s*(import|from) .*\b(cv2|scipy|numba)\b", x)]
            if late and f.name != "need.py":
                self.assertIn("import need", lines, f.name)
                self.assertLess(lines.index("import need"), min(late), f.name)
        with tempfile.TemporaryDirectory() as d:
            r = python("""import subprocess, need
asked = []
subprocess.run = lambda words, check: asked.append(words[5:])
need.need(numpy='numpy', json='never'); need.need(numpy='numpy', no_such_module_here='the-package', nor_this_one='another')
print(json.dumps(asked) if (json := __import__('json')) else '')""", d)
            self.assertEqual(r.returncode, 0, r.stderr[-600:])
            asked = json.loads(r.stdout)
        self.assertEqual(len(asked), 1, asked)
        self.assertEqual(asked[0][-2:], ["the-package", "another"])
        self.assertNotIn("numpy", asked[0])

    def test_everybody_who_can_be_drawn_has_a_head_hands_and_feet_on_the_ground(self):
        with tempfile.TemporaryDirectory() as d:
            r = python("""import json, people
import re
head = people.__doc__
poses = [w for w in re.findall(r'(?m)^POSES\\s+(.*(?:\\n(?!\\n|[A-Z]{3}).*)*)', head)[0].replace('\\n', ' ').split(',')]
names = [re.match(r'\\s*([a-z_]+)', w).group(1) for w in re.sub(r'\\([^)]*\\)', '', ','.join(poses)).split(',') if re.match(r'\\s*([a-z_]+)', w)]
out = {}
for n in names:
    parts = people.figure(n, 200, 700, 180, clothes={'coat': '#c98a34'})
    pts = np.concatenate([np.asarray(p['outline'], float).reshape(-1, 2) for p in parts])
    out[n] = [len(parts), sorted({p['name'] for p in parts}), [float(v) for v in (*pts.min(0), *pts.max(0))], bool(np.isfinite(pts).all())]
two = people.people('arm_in_arm', 90, 640, 170, a={}, b={})
held = people.hand('phone', 200, 800, 400)
print(json.dumps([out, len(two), len(held)]))""", d)
            self.assertEqual(r.returncode, 0, r.stderr[-900:])
            out, two, held = json.loads(r.stdout.splitlines()[-1])
        self.assertGreater(len(out), 18, list(out))
        for name, (parts, called, (x0, y0, x1, y1), whole) in out.items():
            self.assertTrue(whole, name)
            self.assertGreater(parts, 6, name)
            self.assertLess(y1 - y0, 260, name)
            self.assertGreater(y1 - y0, 60, name)
            self.assertLess(abs(y1 - 700), 45, f"{name} does not stand on the ground it was given: {y1}")
        self.assertGreater(two, 12)
        self.assertGreater(held, 4)


@unittest.skipUnless(DRAWS, "numpy and opencv are needed")
class OneEye(unittest.TestCase):
    """What strangers called wrong in picture after picture: each thing seen from an angle of its own, a bird as large as the person, no light."""

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(LOOK / "hands"))
        try:
            import numpy, world  # noqa: E401
        finally:
            sys.path.pop(0)
        cls.np, cls.Eye = numpy, world.Eye

    def test_a_spot_of_the_table_and_its_point_in_the_picture_belong_together(self):
        e = self.Eye(at=(3, -28, 62), look=(0, 14, 0), wide=33)
        for x, y in ((20, 700), (195, 422), (370, 120)):
            for z in (0, 7):
                self.np.testing.assert_allclose(e.p([e.on(x, y, z)])[0], (x, y), atol=.01)
        self.np.testing.assert_allclose(e.p([(0, 14, 0)])[0], (195, 422), atol=.01)   # what one looks at is the middle
        with self.assertRaisesRegex(ValueError, "horizon"):
            self.Eye(at=(0, -6, 2), look=(0, 5, 1)).on(195, -3000)

    def test_the_same_thing_is_smaller_further_away_and_seen_flatter(self):
        e, card = self.Eye(at=(0, -28, 62), look=(0, 14, 0), wide=33), [(-3.15, -4.4), (3.15, -4.4), (3.15, 4.4), (-3.15, 4.4)]
        near, far = (self.np.ptp(e.flat(card, (0, y))[0], 0) for y in (0, 40))
        self.assertGreater(near[0], far[0] * 1.2)
        self.assertGreater(near[1] / near[0], far[1] / far[0] * 1.1)
        self.assertAlmostEqual(6.3 * e.size((0, 0, 0)), near[0], delta=near[0] * .1)
        side, top = e.flat(card, (0, 0), thick=2)
        self.assertGreater(side[:, 1].max(), top[:, 1].max() + 1)                    # its thickness stands on the side one sees

    def test_every_shadow_falls_the_same_way_and_begins_at_the_foot(self):
        man = self.np.array([(-.2, 0), (.2, 0), (.25, 1.7), (-.25, 1.7)])
        for sun, right in ((-60, True), (60, False)):
            e = self.Eye(at=(0, -6, 2.4), look=(0, 1.5, .6), wide=38, sun=(sun, 25))
            pot, foot = e.turned([(.14, 0), (.24, .4)], (0, 1)), e.p([(0, 1)])[0]
            for s in (e.shadow(pot), e.cast(e.stand(man, (0, 1)), foot)):
                self.assertEqual(s[:, 0].mean() > foot[0], right)
                self.assertLess(self.np.hypot(*(s - foot).T).min(), 25)
            self.assertEqual(pot.left > .5, right)
        steep, low = (self.np.ptp(self.Eye(at=(0, -6, 2.4), look=(0, 1.5, .6), sun=(-60, h)).shadow([(0, 1, 0), (0, 1, 1.7)])[:, 0]) for h in (60, 12))
        self.assertGreater(low, 3 * steep)
        lamp = self.Eye(at=(0, -28, 62), look=(0, 14, 0), lamp=(0, 14, 60))
        for x in (-15, 15):                                                          # away from the lamp, on both sides of it
            self.assertGreater(self.np.sign(x) * (lamp.shadow([(x, 14, 8)])[:, 0].mean() - lamp.p([(x, 14, 0)])[0][0]), 5)

    def test_a_box_shows_only_what_faces_the_eye_the_lit_side_lighter(self):
        sides = self.Eye(at=(0, -28, 62), look=(0, 14, 0), sun=(-80, 30)).box((0, 14), 9, 13, 3, 20)
        self.assertIn(len(sides), (2, 3))
        self.assertTrue(all(.3 < l <= 1 for _, l in sides))
        self.assertGreater(len({round(l, 2) for _, l in sides}), 1)


@unittest.skipUnless(DRAWS, "numpy, opencv, scipy and pillow are needed")
class Map(unittest.TestCase):
    """An island 90 kilometres wide with one mountain, drawn from heights and towns made up here."""
    ISLAND = """import io, json, math, map as M
def get(url, path):
    if path == 'planet.json': return b'{"tiles": ["https://example.invalid/{z}/{x}/{y}.pbf"]}'
    if path.startswith('vector/'): return water(*(int(v) for v in re.findall(r'\\d+', path)[:3]))
    z, x, y = (int(v) for v in re.findall(r'\\d+', path)[:3]); n = 2 ** z
    lon = (x + (np.arange(256) + .5) / 256) / n * 360 - 180
    lat = np.degrees(np.arctan(np.sinh(math.pi * (1 - 2 * (y + (np.arange(256) + .5) / 256) / n))))
    far = np.hypot((lat[:, None] - 46) * 111, (lon[None] - 10) * 77)
    m = np.where(far < 45, 1500 * (1 - far / 45) + 8, -2.5 * (far - 45) - 4) + 32768
    b = io.BytesIO(); Image.fromarray(np.stack([m // 256, m % 256, m * 256 % 256], -1).astype(np.uint8)).save(b, 'PNG'); return b.getvalue()
import re
M.get = get
def number(n):
    out = b''
    while n > 127: out += bytes([n & 127 | 128]); n >>= 7
    return out + bytes([n])
def part(k, data): return number(k << 3 | 2) + number(len(data)) + data
def water(z, x, y):  # the sea as OpenStreetMap's tiles hold it: here in 64 x 64 squares, all that lies further out than 45 km
    n, c, at, draw = 2 ** z, 64, (0, 0), b''
    way = lambda a, b: number((b - a) * 2 if b >= a else (a - b) * 2 - 1)
    for j in range(64):
        for i in range(64):
            lon = (x + (i + .5) / 64) / n * 360 - 180; lat = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * (y + (j + .5) / 64) / n))))
            if math.hypot((lat - 46) * 111, (lon - 10) * 77) < 45: continue
            p = (i * c, j * c); draw += number(9) + way(at[0], p[0]) + way(at[1], p[1]) + number(3 << 3 | 2) + b''.join(way(0, a) + way(0, b) for a, b in ((c, 0), (0, c), (-c, 0))) + number(15); at = (p[0], p[1] + c)
    if not draw: return b''
    thing = part(2, number(0) + number(0)) + number(3 << 3) + number(3) + part(4, draw)
    return part(3, number(15 << 3) + number(2) + part(1, b'water') + part(2, thing) + part(3, b'class') + part(4, part(1, b'ocean')) + number(5 << 3) + number(4096))
"""

    def draw(self, region: str, wish: dict, more: str = ""):
        with tempfile.TemporaryDirectory() as d:
            r = python(self.ISLAND + "code = M.main(sys.argv[1:])\n" + more + "\nsys.exit(code)", d, region, "out", json.dumps(wish))
            out = Path(d) / "out"
            return r, json.loads((out / "map.json").read_text(encoding="utf-8")) if (out / "map.json").exists() else None, sorted(p.name for p in out.glob("*")) if out.exists() else []

    def test_every_hand_draws_the_island_where_it_lies_and_says_where_each_place_is(self):
        def one(hand):
            return hand, *self.draw("Top 46,10; Pier 46,10.55; Buoy 46,10.8", {"size": [195, 260], "hand": hand, "wide": 200, "px": 1},
                                    "im = np.asarray(Image.open('out/map.png').convert('RGB')).astype(int); print(json.dumps([im.shape, [int(v) for v in im[130, 97]], [int(v) for v in im[130, 188]]]))")
        with ThreadPoolExecutor(2) as pool:
            for hand, r, note, files in pool.map(one, ("card", "relief", "print", "antique")):
                self.assertEqual(r.returncode, 0, f"{hand}: {r.stderr[-900:]}")
                shape, top, sea = json.loads([x for x in r.stdout.splitlines() if x.startswith("[[")][0])
                self.assertEqual(shape, [260, 195, 3], hand)
                self.assertGreater(sum(abs(a - b) for a, b in zip(top, sea)), 25, f"{hand}: the mountain has the colour of the sea")
                spots = {p["name"]: p for p in note["places"]}
                self.assertEqual([spots[n]["land"] for n in ("Top", "Pier", "Buoy")], [True, True, False], hand)
                self.assertAlmostEqual(spots["Buoy"]["x"] - spots["Top"]["x"], .8 * 77.3 / 200 * 195, delta=2)
                self.assertIn("OpenStreetMap", note["credit"])
                self.assertTrue(note["free"], hand)

    def test_what_cannot_be_read_is_said_in_a_sentence_and_nothing_is_drawn(self):
        for region, wish, said in (("ninety one, two", {}, "a place looks like"), ("91,2 to 95,4", {}, "beyond 90"), ("46,10 to 47,11", {"hand": "crayon"}, "no hand"), ("46,10 to 47,11", {"colour": 1}, "I do not know colour")):
            r, note, files = self.draw(region, wish)
            self.assertEqual((r.returncode, note), (1, None), region)
            self.assertIn(said, r.stderr)
            self.assertNotIn("Traceback", r.stderr)


@unittest.skipUnless(DRAWS and has_browser(), "a browser, numpy and pillow are needed")
class Screen(unittest.TestCase):
    """An illustrator's folder with a lake, a ball that lies or flies, and a leaf: small, one pixel for a point."""
    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.TemporaryDirectory()
        cls.at = Path(cls.dir.name)
        r = python("""import json
def sheet(w, h, *things):
    im = Image.new('RGBA', (w, h), 0); d = ImageDraw.Draw(im)
    for box, colour in things: d.ellipse(box, fill=colour)
    return im
for p in ('art/ground', 'art/pieces/phone', 'art/pieces/desk', 'app'): os.makedirs(p)
for form, (w, h) in {'phone': (390, 844), 'desk': (1440, 900), 'phone-night': (390, 844)}.items():
    c = (20, 30, 60) if 'night' in form else (90, 150, 170)
    ground = Image.new('RGB', (w, h), c); ImageDraw.Draw(ground).rectangle((0, h - 200, w, h), fill=(200, 190, 160)); ground.save(f'art/ground/{form}.png')
    here = {'phone': (100, 700), 'desk': (900, 700)}.get(form)
    if here:
        x, y = here; ball = lambda up: sheet(w, h, ((x - 40, y - 40 - up, x + 40, y + 40 - up), (160, 60, 40, 255)))
        ball(0).save(f'art/pieces/{form}/ball.lying.png'); ball(60).save(f'art/pieces/{form}/ball.flying.png')
        leaf = sheet(w, h, ((x + 10, y - 10, x + 50, y + 20), (70, 120, 50, 255))); leaf.save(f'art/pieces/{form}/leaf.rest.png')
        sheet(w, h, ((x - 60, y - 160, x + 60, y - 120), (250, 250, 250, 255))).save(f'art/pieces/{form}/splash.up.png')
        whole = ground.convert('RGBA'); whole.alpha_composite(ball(0)); whole.alpha_composite(leaf); whole.convert('RGB').save(f'art/{form}.png')
json.dump({'keep': {'phone': [60, 780]}, 'ball': {'says': 'the red ball', 'over': 2, 'first': 'lying'}, 'leaf': {'says': 'a leaf', 'over': 3}, 'splash': {'says': 'a splash', 'over': 4, 'first': None}, 'fish': {'says': 'a fish'},
           'words': {'line': {'phone': [30, 100, 300], 'desk': [80, 120, 500], 'size': 18, 'colour': '#102030', 'night': '#f0e8d0'}}}, open('art/pieces/pieces.json', 'w'))""", cls.at)
        assert r.returncode == 0, r.stderr
        cls.made = subprocess.run([sys.executable, str(LOOK / "scene.py"), "art", "--to", "app/img/lake"], cwd=cls.at, capture_output=True, text=True, timeout=120)
        (cls.at / "app" / "scene.js").write_text((LOOK / "scene.js").read_text(encoding="utf-8"), encoding="utf-8")
        (cls.at / "app" / "index.html").write_text("""<!doctype html><meta name=viewport content="width=device-width,initial-scale=1,viewport-fit=cover"><title>Lake</title><style>body{margin:0}</style><main></main><script type=module>
import { scene } from './scene.js'; window.log = [];
const s = window.s = await scene(document.querySelector('main'), 'img/lake', { night: () => location.hash === '#night' });
s.words('line', 'Flick it low.'); s.tap('ball', () => { log.push('ball'); s.set('ball', s.state('ball') === 'lying' ? 'flying' : 'lying'); }); document.body.dataset.ready = 1;
</script>""", encoding="utf-8")

    @classmethod
    def tearDownClass(cls):
        cls.dir.cleanup()

    def test_the_folder_becomes_small_files_and_a_list_and_what_is_wrong_is_said(self):
        self.assertEqual(self.made.returncode, 0, self.made.stderr)
        said = self.made.stdout
        self.assertIn("phone: 390 x 844 points", said)
        self.assertIn("fish stands in pieces.json, but there is no picture of it", said)
        self.assertIn("phone-night: ball, leaf, splash as by day", said)
        self.assertNotIn("joined again it is not the whole picture", said)
        note = json.loads((self.at / "app/img/lake/scene.json").read_text(encoding="utf-8"))
        ball = note["phone"]["pieces"]["ball"]
        self.assertEqual((sorted(ball["states"]), ball["first"], ball["says"]), (["flying", "lying"], "lying", "the red ball"))
        self.assertIsNone(note["phone"]["pieces"]["splash"]["first"], "what is not there at first was put into the first picture")
        x, y, w, h = ball["states"]["lying"][0]["at"]
        self.assertTrue(abs(x - 60) < 4 and abs(y - 660) < 4 and abs(w - 81) < 6 and abs(h - 81) < 6, ball["states"]["lying"][0]["at"])
        self.assertEqual((note["phone"]["small"], note["phone-night"]["small"], note["desk"]["small"]), (["phone"], ["phone"], ["desk"]))
        self.assertEqual(sorted(json.loads((self.at / "app/img/lake/phone.json").read_text(encoding="utf-8"))), ["phone-ball.flying", "phone-ball.lying", "phone-leaf.rest", "phone-splash.up"])
        self.assertFalse(list((self.at / "app/img/lake").glob("*ball*")), "a small piece lies there twice")
        for form in ("phone", "desk", "phone-night"):
            for kind in (".avif", ".webp"):
                self.assertTrue((self.at / f"app/img/lake/{form}{kind}").stat().st_size, form)

    def test_a_title_whose_head_would_be_cut_by_a_low_window_is_kept_whole_and_what_was_meant_to_be_cut_is_not(self):
        spec = importlib.util.spec_from_file_location("scene_tool", LOOK / "scene.py")
        tool = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(tool)
        thing = lambda x, y, w, h, first="rest": {"first": first, "states": {"rest": [{"at": [x, y, w, h]}]}}
        porto = {"size": [390, 844], "keep": [50, 745], "pieces": {"name": thing(183, 44, 190, 74), "table": thing(133, 670, 257, 143), "gull": thing(327, 41, 32, 7), "splash": thing(0, 45, 200, 90, None)}}
        self.assertEqual(tool.cut(porto, {}, "phone"), ["name"], "a gull may be cut, a title not; what is not there yet does not count")
        self.assertEqual(tool.whole_things(porto, {}, "phone"), (32, 745), "the table reaches far below: whoever drew it wanted it cut")
        self.assertEqual(tool.whole_things({**porto, "keep": [30, 745]}, {}, "phone"), (30, 745), "nothing to do, yet it was changed")
        self.assertEqual(tool.whole_things({**porto, "keep": [28, 806]}, {}, "phone"), (28, 825), "the table's legs end a hair below the cut")
        line = {"line": {"phone": [84, 45, 290, 19], "size": 19}}
        self.assertEqual(tool.whole_things({**porto, "pieces": {}}, line, "phone-night"), (33, 745), "words that change are cut as easily as drawn ones")

    def test_on_a_phone_and_a_computer_every_piece_lies_where_it_was_drawn_and_answers_a_finger_beside_it(self):
        r = node("-e", """const { launch, serve } = require(process.argv[1]); (async () => {
  const s = await serve(process.argv[2]); const base = typeof s === 'string' ? s : s.url || `http://127.0.0.1:${s.port || s.address().port}`;
  const b = await launch(), all = {};
  for (const [name, w, h, hash] of [['phone', 390, 844, ''], ['safari', 393, 690, ''], ['desk', 1440, 900, ''], ['night', 390, 844, '#night']]) {
    const c = await b.newContext({ viewport: { width: w, height: h }, hasTouch: w < 900, isMobile: w < 900 }), p = await c.newPage(), bad = [];
    p.on('pageerror', (e) => bad.push(String(e))); p.on('console', (m) => m.type() === 'error' && bad.push(m.text()));
    await p.goto(base + '/index.html' + hash); await p.waitForSelector('body[data-ready]'); await p.waitForTimeout(150);
    const o = all[name] = await p.evaluate(() => ({ view: s.view, state: s.state('ball'), middle: s.middle('ball'), window: s.on(...s.middle('ball')), box: (({ left, top, width }) => [left, top, width])(document.querySelector('[data-name=ball]').getBoundingClientRect()),
      words: document.querySelector('.words').innerText, colour: getComputedStyle(document.querySelector('.words')).color, sky: getComputedStyle(document.documentElement).backgroundColor, high: document.documentElement.scrollHeight, buttons: [...document.querySelectorAll('button')].map((x) => x.getAttribute('aria-label')) }));
    const [x, y] = o.window, r = o.box[2] / 2;
    await p.mouse.click(x - r - 14, y); await p.waitForTimeout(60); o.beside = await p.evaluate(() => [log.length, s.state('ball')]); // 14 points beside it is still meant for it
    await p.mouse.click(x - r - 14, y - 250); await p.waitForTimeout(60); o.far = await p.evaluate(() => log.length);
    await p.keyboard.press('Tab'); await p.keyboard.press('Enter'); await p.waitForTimeout(60); o.key = await p.evaluate(() => [log.length, s.state('ball')]);
    o.moved = await p.evaluate(() => { s.place('ball', 200, 500, { size: .5 }); return [s.hit(200, 500), s.hit(200, 560), s.middle('ball').map(Math.round)]; });
    o.copies = await p.evaluate(async () => { const c = s.copy('leaf', 'rest', 200, 300, { size: [.5, .25], clear: .5 }), d = s.copy('ball', 'flying', 60, 60); const box = (e) => e.getBoundingClientRect();
      const all = () => [...document.querySelectorAll('.piece[aria-hidden]:not([data-name])')], [a] = all(), r = box(a), [x, y] = s.on(200, 300), two = all().length;
      const lies = Math.hypot(r.left + r.width / 2 - x, r.top + r.height / 2 - y) < 2, flat = +(r.height / r.width).toFixed(2); c.set(null, { x: 220 }); const far = Math.round((box(a).left - r.left) * 20 / (s.on(220, 300)[0] - x)); d.gone(); c.gone(); return [two, lies, flat, far, all().length, s.hit(60, 60)]; });
    o.later = await p.evaluate(() => { const q = document.querySelector('[data-name=splash]'), was = q.hidden; s.set('splash', 'up'); const now = q.hidden; s.set('splash', null); return [was, now, q.hidden]; });
    o.gone = await p.evaluate(() => { s.set('ball', null); return s.hit(200, 500) || ''; }); o.world = await p.evaluate(() => { const r = document.querySelector('.world').getBoundingClientRect(); return [r.left, r.right, document.querySelectorAll('.wing').length]; }); o.bad = bad; await c.close();
  }
  for (const [name, w, h] of [['tablet', 834, 1112], ['lying', 844, 390], ['small', 375, 553]]) { // what has to be seen is seen at once, and no edge is bare
    const c = await b.newContext({ viewport: { width: w, height: h }, hasTouch: true, isMobile: true }), p = await c.newPage(); await p.goto(base + '/index.html'); await p.waitForSelector('body[data-ready]'); await p.waitForTimeout(150);
    const o = all[name] = await p.evaluate(() => { const r = document.querySelector('[data-name=ball]').getBoundingClientRect(), q = document.querySelector('.words').getBoundingClientRect(), i = [...document.querySelectorAll('.wing>img')].map((x) => x.getBoundingClientRect()); return { view: s.view, ball: [r.top, r.bottom], words: q.top, high: document.documentElement.scrollHeight, wings: i.map((x) => [Math.round(x.left), Math.round(x.right)]).sort((x, y) => x[0] - y[0]) }; });
    const im = await p.screenshot({ type: 'png' }); o.edge = await p.evaluate(async (d) => { const i = new Image(); i.src = 'data:image/png;base64,' + d; await i.decode(); const q = document.createElement('canvas'); q.width = i.width; q.height = i.height; const g = q.getContext('2d'); g.drawImage(i, 0, 0); return [2, i.width - 3].map((x) => [...g.getImageData(x, 30, 1, 1).data].slice(0, 3)); }, im.toString('base64')); await c.close();
  }
  await b.close(); console.log(JSON.stringify(all)); process.exit(0);
})().catch((e) => { console.error(e); process.exit(1); });""", LOOK / "proof.js", self.at / "app")
        self.assertEqual(r.returncode, 0, r.stderr[-900:])
        all_ = json.loads(r.stdout.splitlines()[-1])
        for name, w, h in (("tablet", 834, 1112), ("lying", 844, 390), ("small", 375, 553)):
            o = all_.pop(name)
            self.assertTrue(o["words"] >= 0 and o["ball"][1] <= h, f"{name}: what has to be seen is not seen at once: {o}")
            self.assertLessEqual(o["high"], h + 1, f"{name}: one has to scroll")
            self.assertTrue(len(o["wings"]) == 2 and o["wings"][0][0] <= 0 and o["wings"][1][1] >= w, f"{name}: the world ends before the window does: {o['wings']}")
            for colour in o["edge"]:
                self.assertTrue(all(abs(x - y) < 12 for x, y in zip(colour, (90, 150, 170))), f"{name}: a bare edge, {colour}")
        for name, o in all_.items():
            self.assertEqual(o["bad"], [], name)
            self.assertEqual((o["words"], o["buttons"], o["state"]), ("Flick it low.", ["the red ball"], "lying"), name)
            x, y, w = o["box"]
            self.assertTrue(abs(x + w / 2 - o["window"][0]) < 3, f"{name}: the piece does not lie where the scene says it lies")
            self.assertEqual(o["beside"], [1, "flying"], name)
            self.assertEqual(o["far"], 1, f"{name}: the sky answered for the ball")
            self.assertEqual(o["key"], [2, "lying"], f"{name}: the keyboard does not reach it")
            self.assertEqual(o["moved"], ["ball", "", [200, 500]] if o["moved"][1] == "" else ["ball", None, [200, 500]], name)
            self.assertEqual(o["gone"], "", name)
            self.assertEqual(o["later"], [True, False, True], f"{name}: a piece that comes later stood there from the beginning")
            self.assertEqual(o["copies"][:2] + o["copies"][3:], [2, True, 20, 0, ""], f"{name}: more of the same piece")
            self.assertAlmostEqual(o["copies"][2], .38, delta=.05)
        self.assertEqual([all_[n]["view"] for n in ("phone", "safari", "desk", "night")], ["phone", "phone", "desk", "phone-night"])
        self.assertLess(abs(all_["phone"]["window"][0] - 100) + abs(all_["phone"]["window"][1] - 700), 4)
        self.assertLess(all_["safari"]["window"][1], 690 - 20, "what must be seen lies behind the bar of the phone")
        left, right, wings = all_["safari"]["world"]
        self.assertTrue(abs(left) < 1 and abs(right - 393) < 1 and wings == 0, f"a window a hair too low shows a mirrored strip at its edge: {all_['safari']['world']}")
        self.assertEqual((all_["phone"]["sky"], all_["night"]["sky"]), ("rgb(90, 150, 170)", "rgb(20, 30, 60)"))
        self.assertNotEqual(all_["phone"]["colour"], all_["night"]["colour"])

    def test_a_picture_longer_than_a_screen_is_scrolled_to_its_foot_and_nothing_of_it_is_cut(self):
        r = python("""import json
os.makedirs('long/pieces/phone'); os.makedirs('long/ground')
im = Image.new('RGB', (390, 2000), (200, 190, 160)); ImageDraw.Draw(im).rectangle((0, 0, 390, 300), fill=(90, 150, 170)); im.save('long/ground/phone.png')
ball = Image.new('RGBA', (390, 2000), 0); ImageDraw.Draw(ball).ellipse((150, 1880, 230, 1960), fill=(160, 60, 40, 255)); ball.save('long/pieces/phone/ball.rest.png')
json.dump({'ball': {'says': 'the red ball'}}, open('long/pieces/pieces.json', 'w'))""", self.at)
        self.assertEqual(r.returncode, 0, r.stderr)
        made = subprocess.run([sys.executable, str(LOOK / "scene.py"), "long", "--to", "app/img/long"], cwd=self.at, capture_output=True, text=True, timeout=120)
        self.assertEqual(made.returncode, 0, made.stderr)
        self.assertNotIn("may not be cut", made.stdout, "a page needs no word about what may not be cut")
        (self.at / "app/long.html").write_text((self.at / "app/index.html").read_text(encoding="utf-8").replace("img/lake", "img/long").replace("s.words('line', 'Flick it low.'); ", "").replace("s.state('ball') === 'lying' ? 'flying' : 'lying'", "'rest'"), encoding="utf-8")
        r = node("-e", """const { launch, serve } = require(process.argv[1]); (async () => {
  const s = await serve(process.argv[2]); const base = typeof s === 'string' ? s : s.url || `http://127.0.0.1:${s.port || s.address().port}`, b = await launch(), all = [];
  for (const [w, h] of [[390, 664], [834, 1112], [1440, 900]]) {
    const c = await b.newContext({ viewport: { width: w, height: h }, hasTouch: w < 900, isMobile: w < 900 }), p = await c.newPage(); await p.goto(base + '/long.html'); await p.waitForSelector('body[data-ready]'); await p.waitForTimeout(150);
    const o = await p.evaluate(() => { const r = document.querySelector('.world').getBoundingClientRect(); return { k: s.k, top: r.top, left: r.left, right: r.right, high: document.documentElement.scrollHeight, wings: document.querySelectorAll('.wing').length }; });
    await p.evaluate(() => scrollTo(0, 99999)); await p.waitForTimeout(120); const [x, y] = await p.evaluate(() => s.on(...s.middle('ball'))); await p.mouse.click(x, y); await p.waitForTimeout(60);
    o.seen = y > 0 && y < h; o.tapped = await p.evaluate(() => log.length); all.push(o); await c.close();
  }
  await b.close(); console.log(JSON.stringify(all)); process.exit(0);
})().catch((e) => { console.error(e); process.exit(1); });""", LOOK / "proof.js", self.at / "app")
        self.assertEqual(r.returncode, 0, r.stderr[-900:])
        phone, tablet, desk = json.loads(r.stdout.splitlines()[-1])
        self.assertEqual((round(phone["k"], 2), phone["top"], round(phone["left"]), round(phone["right"]), phone["wings"]), (1, 0, 0, 390, 0))
        for o, w in ((phone, 390), (tablet, 834), (desk, 1440)):
            self.assertLess(abs(o["high"] - 2000 * o["k"]), 3, f"{w}: its foot cannot be reached, or something bare follows it")
            self.assertTrue(o["seen"] and o["tapped"] == 1, f"{w}: the thing at the foot does not answer: {o}")
        self.assertEqual((tablet["k"], tablet["wings"], desk["k"], desk["wings"]), (1.7, 2, 1.7, 2), "on a wide window a page of the phone does not grow into a wall")

    def test_three_pictures_meet_two_at_a_time_without_names_and_the_answers_give_the_order(self):
        for n, c in (("first", (200, 40, 40)), ("second", (40, 200, 40)), ("third", (40, 40, 200))):
            python(f"os.makedirs('r/{n}'); Image.new('RGB', (390, 844), {c}).save('r/{n}/phone.png'); Image.new('RGB', (1440, 900), {c}).save('r/{n}/desk.png')", self.at)
        r = node(LOOK / "rivals.js", "r/first", "r/second", "r/third", "--out", "r/out", cwd=self.at)
        self.assertEqual(r.returncode, 0, r.stderr)
        for name in ("first", "second", "third"):
            self.assertNotIn(name, r.stdout.replace(str(self.at), ""), "the sheets are given away by a name")
        key = json.loads((self.at / "r/out/key.json").read_text(encoding="utf-8"))
        self.assertEqual({frozenset(v.values()) for v in key.values()}, {frozenset(p) for p in (("first", "second"), ("first", "third"), ("second", "third"))})
        self.assertEqual(len(list((self.at / "r/out").glob("*.png"))), 6)
        best = {"second": 3, "third": 2, "first": 1}
        answer = ", ".join(f"{n} {'left' if best[v['left']] > best[v['right']] else 'right'}" for n, v in key.items())
        r = node(LOOK / "rivals.js", "--read", "r/out", answer, answer, cwd=self.at)
        self.assertEqual([x.split(":")[0] for x in r.stdout.splitlines()[:3]], ["second", "third", "first"], r.stdout + r.stderr)
        self.assertIn("second goes on", r.stdout)
        self.assertIn("Close", node(LOOK / "rivals.js", "--read", "r/out", ", ".join(f"{n} equal" for n in key), cwd=self.at).stdout)
        short = node(LOOK / "rivals.js", "--read", "r/out", "1 left", cwd=self.at)
        self.assertEqual(short.returncode, 2)
        self.assertIn("says nothing about sheet 2, 3", short.stderr)


if __name__ == "__main__":
    unittest.main()
