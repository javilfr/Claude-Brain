"""kits/look/town.js draws a small invented town out of a file: no network, only Node and the Playwright that is installed."""
import json
import math
import os
import shutil
import struct
import subprocess
import tempfile
import unittest
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOL = os.path.join(ROOT, "kits", "look", "town.js")
LAT, LON = 40.0, 10.0
MY = 111132.92 - 559.82 * math.cos(math.radians(80))
MX = 111412.84 * math.cos(math.radians(40)) - 93.5 * math.cos(math.radians(120))


def at(x, y):
    return {"lat": LAT + y / MY, "lon": LON + x / MX}


def way(i, points, **tags):
    return {"type": "way", "id": i, "tags": tags, "geometry": [at(*p) for p in points]}


def box(x, y, w, h):
    return [(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)]


def town():
    """A grid of houses on a slope, a church, a square with trees, and the sea in the south with a pier."""
    out, n = [], 100
    for j in range(5):
        for i in range(-4, 4):
            n += 1
            tags = {"building": "yes"}
            if n % 3 == 0:
                tags["building:levels"] = str(2 + n % 4)
            if n % 7 == 0:
                tags["roof:shape"] = "flat"
            out.append(way(n, box(i * 34 + 4, j * 36 + 6, 24, 14), **tags))
    out.append(way(1, box(-150, 30, 34, 14), building="church", name="Saint Nobody", height="16"))
    out.append(way(2, box(-160, 90, 50, 50), leisure="park"))
    out.append(way(3, [(-400, 0), (400, 0)], highway="residential"))
    for i in range(-4, 5):
        out.append(way(10 + i + 5, [(i * 34, 0), (i * 34, 190)], highway="residential"))
    out.append(way(4, [(-60000, -40), (-90, -40), (-60, -55), (70, -45), (60000, -40)], natural="coastline"))
    out.append(way(5, [(20, -30), (20, -110)], man_made="pier", width="6"))
    out.append({"type": "node", "id": 6, "tags": {"natural": "tree"}, **at(-60, -20)})
    steps = [[max(0, (j - 20) * 5) for _ in range(41)] for j in range(41)]
    heights = {"lat": LAT - 0.02, "lon": LON - 0.02, "step": 0.001, "nx": 41, "ny": 41, "h": [v for row in steps for v in row]}
    return {"elements": out, "heights": heights}


def picture(path):
    """Width, height and the rows of a PNG as they come out of the browser: 8 bits, three or four colours."""
    with open(path, "rb") as f:
        data = f.read()
    p, parts, w, h, n = 8, [], 0, 0, 3
    while p < len(data):
        size, kind = struct.unpack(">I4s", data[p:p + 8])
        body = data[p + 8:p + 8 + size]
        if kind == b"IHDR":
            w, h, _, colour = struct.unpack(">IIBB", body[:10])
            n = 4 if colour == 6 else 3
        elif kind == b"IDAT":
            parts.append(body)
        p += size + 12
    raw, last, rows = zlib.decompress(b"".join(parts)), bytearray(w * n), []
    for y in range(h):
        how, row = raw[y * (w * n + 1)], bytearray(raw[y * (w * n + 1) + 1:(y + 1) * (w * n + 1)])
        for x in range(w * n):
            a, u, c = (row[x - n] if x >= n else 0), last[x], (last[x - n] if x >= n else 0)
            if how == 1:
                row[x] = (row[x] + a) & 255
            elif how == 2:
                row[x] = (row[x] + u) & 255
            elif how == 3:
                row[x] = (row[x] + (a + u) // 2) & 255
            elif how == 4:
                q = a + u - c
                best = min((abs(q - a), 0, a), (abs(q - u), 1, u), (abs(q - c), 2, c))[2]
                row[x] = (row[x] + best) & 255
        rows.append(bytes(row))
        last = row
    return w, h, n, rows


def spot(pic, x, y, r=3):
    w, h, n, rows = pic
    all_ = [rows[j][i * n:i * n + 3] for j in range(max(0, y - r), min(h, y + r + 1)) for i in range(max(0, x - r), min(w, x + r + 1))]
    return [sum(p[k] for p in all_) / len(all_) for k in range(3)]


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class Town(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.mkdtemp()
        cls.map = os.path.join(cls.dir, "map.json")
        with open(cls.map, "w") as f:
            json.dump(town(), f)
        cls.places = [{"name": n, "at": [at(x, y)["lat"], at(x, y)["lon"]]} for n, x, y in
                      [("The room", 4, 60), ("Breakfast", 14, 62), ("Harbour", 20, -60), ("Church", -133, 37), ("Bakery", 24, 70), ("Far away", 5000, 0)]]
        cls.way = [[at(-100, 0)["lat"], at(-100, 0)["lon"]], [at(60, 0)["lat"], at(60, 0)["lon"]]]
        cls.first = cls.draw("a", night=True, places=cls.places, way=cls.way)
        if cls.first.returncode and "Playwright" in cls.first.stderr:
            raise unittest.SkipTest(cls.first.stderr)
        with open(os.path.join(cls.dir, "a", "town.json")) as f:
            cls.facts = json.load(f)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.dir, ignore_errors=True)

    @classmethod
    def call(cls, *args):
        return subprocess.run(["node", TOOL, *args], capture_output=True, text=True, timeout=60)

    @classmethod
    def draw(cls, out, **more):
        wish = {"wide": 400, "size": [390, 600], "at": "2027-05-10T16:30", "zone": 1, "map": cls.map, "keep": os.path.join(cls.dir, "keep"), **more}
        return cls.call(f"{LAT},{LON}", os.path.join(cls.dir, out), json.dumps(wish))

    def file(self, *names):
        with open(os.path.join(self.dir, *names), "rb") as f:
            return f.read()

    def test_it_draws_and_says_what_it_guessed(self):
        self.assertEqual(self.first.returncode, 0, self.first.stderr)
        w, h, _, _ = pic = picture(os.path.join(self.dir, "a", "town.png"))
        self.assertEqual((w, h), (390, 600))
        self.assertEqual(self.facts["known"]["buildings"], 41)
        self.assertIn("OpenStreetMap contributors", self.facts["credit"])
        self.assertTrue(any("height" in g for g in self.facts["guessed"]))
        self.assertIn("two photographs", self.first.stdout)
        self.assertEqual(self.facts["worth"][0]["id"], "w1")
        self.assertFalse(os.path.exists(os.path.join(self.dir, "keep")), "a map from a file asks nobody")
        sky, sea = spot(pic, 200, 60), spot(pic, 300, 560)
        self.assertGreater(sum(sky) - sum(sea), 90, "the part for words is bright, the sea is not")
        self.assertGreater(sea[2], sea[0] + 25, "the sea lies on the right hand of the coastline, here in the south")

    def test_blocks_become_houses_but_are_counted_once(self):
        run = self.draw("plots", plots=6, front="shutter", treeKind=["olive", "cherry"], stalls=5, stallKind="parasol", cars=0.5)
        self.assertEqual(run.returncode, 0, run.stderr)
        with open(os.path.join(self.dir, "plots", "town.json")) as f:
            self.assertEqual(json.load(f)["known"]["buildings"], 41)
        self.assertNotEqual(self.file("plots", "town.png"), self.file("a", "town.png"))
        for wish in ({"front": "marble"}, {"treeKind": ["olive", "lamp"]}, {"mirror": 4}):
            bad = self.draw("bad", **wish)
            self.assertEqual((bad.returncode, len(bad.stderr.strip().splitlines())), (2, 1), bad.stderr)

    def test_points_lie_where_the_numbers_say(self):
        script = "const t=require(process.argv[1]),p=require(process.argv[2]).point;console.log(JSON.stringify(JSON.parse(process.argv[3]).map(q=>t.point(p,q[0],q[1]))))"
        want = [s["at"] for s in self.facts["signs"]] + [[LAT, LON], [at(100, 0)["lat"], at(100, 0)["lon"]]]
        run = subprocess.run(["node", "-e", script, TOOL, os.path.join(self.dir, "a", "town.json"), json.dumps(want)], capture_output=True, text=True, timeout=20)
        got = json.loads(run.stdout)
        for sign, p in zip(self.facts["signs"], got):
            self.assertLess(math.hypot(sign["x"] - p[0], sign["y"] - p[1]), 5, sign["name"])
        self.assertAlmostEqual(got[-2][0], 195, delta=1)
        self.assertAlmostEqual(got[-2][1], 600 * 0.62, delta=3)
        self.assertAlmostEqual(got[-1][0] - got[-2][0], 390 / 400 * 100, delta=1)

    def test_signs_leave_one_another_alone(self):
        signs = self.facts["signs"]
        self.assertGreaterEqual(len(signs), 4)
        self.assertEqual(len(signs) + len(self.facts["unplaced"]), len(self.places))
        self.assertIn("Far away", [u["name"] for u in self.facts["unplaced"]])
        for i, a in enumerate(signs):
            s = a["sign"]
            self.assertTrue(s["x"] >= 0 and s["y"] >= 0 and s["x"] + s["w"] <= 390 and s["y"] + s["h"] <= 600, a["name"])
            for b in signs[i + 1:]:
                t = b["sign"]
                self.assertFalse(s["x"] < t["x"] + t["w"] and t["x"] < s["x"] + s["w"] and s["y"] < t["y"] + t["h"] and t["y"] < s["y"] + s["h"], (a["name"], b["name"]))
            for b in signs:
                self.assertFalse(s["x"] <= b["x"] <= s["x"] + s["w"] and s["y"] <= b["y"] <= s["y"] + s["h"], (a["name"], b["name"]))

    def test_night_is_the_same_frame(self):
        day, night = (picture(os.path.join(self.dir, "a", f)) for f in ("town.png", "town-night.png"))
        self.assertEqual(day[:2], night[:2])
        bright = lambda p: sum(sum(r[::7]) / len(r[::7]) for r in p[3][::9]) / len(p[3][::9])
        self.assertLess(bright(night), bright(day) - 60)
        lamps = sum(1 for r in night[3][150:] for x in range(0, 390, 1) if r[x * night[2]] > 215 and r[x * night[2] + 2] < 190)
        self.assertGreater(lamps, 40, "windows and lamps")

    def test_hands_differ_and_the_same_call_gives_the_same(self):
        pics = {"ink": self.file("a", "town.png")}
        for hand in ("print", "paper", "engraved"):
            run = self.draw(hand, hand=hand)
            self.assertEqual(run.returncode, 0, run.stderr)
            pics[hand] = self.file(hand, "town.png")
        self.assertEqual(len(set(pics.values())), 4)
        colours = {h: spot(picture(os.path.join(self.dir, "a" if h == "ink" else h, "town.png")), 300, 540, 12) for h in pics}
        for a in colours:
            for b in colours:
                if a < b:
                    self.assertGreater(sum(abs(x - y) for x, y in zip(colours[a], colours[b])), 25, (a, b))
        self.assertEqual(self.draw("again", hand="print").returncode, 0)
        self.assertEqual(self.file("again", "town.png"), pics["print"])

    def test_the_horizon_of_the_sea_is_one_level_line(self):
        for hand in ("ink", "print"):
            run = self.draw("level-" + hand, look=180, hand=hand)
            self.assertEqual(run.returncode, 0, run.stderr)
            with open(os.path.join(self.dir, "level-" + hand, "town.json")) as f:
                row = json.load(f)["horizon"]
            w, _, n, rows = picture(os.path.join(self.dir, "level-" + hand, "town.png"))
            edges = set()
            for x in range(w):
                step = lambda y: sum(abs(rows[y][x * n + k] - rows[y - 1][x * n + k]) for k in range(3))
                edges.add(max(range(row - 14, row + 15), key=step))
            self.assertLessEqual(max(edges) - min(edges), 1, f"{hand}: sky and sea meet in the rows {sorted(edges)}")
            self.assertLessEqual(abs(min(edges) - row), 1, "town.json says where")

    def test_boats_lie_apart(self):
        run = self.draw("boats", look=180, boats=30, wide=300)
        self.assertEqual(run.returncode, 0, run.stderr)
        with open(os.path.join(self.dir, "boats", "town.json")) as f:
            facts = json.load(f)
        boats = facts["boats"]
        self.assertGreater(len(boats), 5)
        self.assertTrue(any("boats" in g for g in facts["guessed"]))

        def gap(a, b):
            best = -1e9
            for r in (a, b):
                for p, q in zip(r, r[1:] + r[:1]):
                    d = math.hypot(q[0] - p[0], q[1] - p[1])
                    if d < 1e-6:
                        continue
                    nx, ny = (q[1] - p[1]) / d, (p[0] - q[0]) / d
                    u, v = ([c[0] * nx + c[1] * ny for c in s] for s in (a, b))
                    best = max(best, min(u) - max(v), min(v) - max(u))
            return best
        for i, a in enumerate(boats):
            for b in boats[i + 1:]:
                self.assertGreater(gap(a, b), 1, (a, b))

    def test_angles_are_tried_small_and_on_one_sheet(self):
        run = self.draw("t", size=[780, 1200], night=True, **{"try": [{"look": 0}, {"look": 90, "tilt": 30}, {"look": 180}]})
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(os.listdir(os.path.join(self.dir, "t")), ["try.png"], "one sheet to look at, nothing else")
        w, h, _, _ = picture(os.path.join(self.dir, "t", "try.png"))
        self.assertEqual(w, 12 + 3 * (650 + 12), "the longer side of each is a thousand pixels")
        self.assertGreater(h, 1000)
        self.assertFalse(os.path.exists(os.path.join(self.dir, "keep")))

    def test_several_views_in_one_call_are_the_pictures_one_gets_alone(self):
        run = self.draw("v", views={"opening": {"night": True, "places": self.places, "way": self.way}, "desk": {"size": [600, 390], "look": 90}})
        self.assertEqual(run.returncode, 0, run.stderr)
        for name in ("town.png", "town-night.png"):
            self.assertEqual(self.file("v", "opening", name), self.file("a", name), name)
        self.assertEqual(picture(os.path.join(self.dir, "v", "desk", "town.png"))[:2], (600, 390))
        self.assertFalse(os.path.exists(os.path.join(self.dir, "v", "desk", "town-night.png")))

    def test_only_what_no_kept_map_covers_is_asked_for(self):
        code = "const {gaps}=require(process.argv[1]);console.log(JSON.stringify(JSON.parse(process.argv[2]).map(([b,h])=>gaps(b,h))))"
        box = [0, 0, 10, 10]
        ask = [[box, []], [box, [box]], [box, [[0, 0, 9, 10]]], [box, [[-1, -1, 5, 11], [5, -1, 11, 4]]], [box, [[0, 0, 6, 10], [5, 0, 10, 10]]], [box, [[1, 1, 9, 9]]]]
        run = subprocess.run(["node", "-e", code, TOOL, json.dumps(ask)], capture_output=True, text=True, timeout=30)
        got = json.loads(run.stdout)
        self.assertEqual(got[:5], [[box], [], [[9, 0, 10, 10]], [[5, 4, 10, 10]], []])
        self.assertAlmostEqual(sum((b[2] - b[0]) * (b[3] - b[1]) for b in got[5]), 100 - 64)

    def test_a_wrong_call_ends_with_two_and_a_sentence(self):
        here, out = f"{LAT},{LON}", os.path.join(self.dir, "wrong")
        for args, word in [((), "place"), ((here,), "folder"), ((here, out, "{"), "json"), ((here, out, '{"hand":"oil"}'), "hand"), ((here, out, '{"wide":20}'), "wide"),
                           ((here, out, '{"colour":1}'), "Unknown"), ((here, out, '{"walls":["mud?"]}'), "walls"), ((here, out, '{"map":"/nowhere.json"}'), "map"),
                           ((here, out, '{"try":[]}'), "try"), ((here, out, '{"views":{"../up":{}}}'), "folder"), ((here, out, '{"try":[{}],"views":{"a":{}}}'), "one of them"),
                           ((here, out, '{"views":{"a":{"wide":20}}}'), "wide")]:
            run = self.call(*args)
            self.assertEqual(run.returncode, 2, args)
            self.assertIn(word, run.stderr)
            self.assertEqual(len(run.stderr.strip().splitlines()), 1, run.stderr)
        self.assertFalse(os.path.exists(out))


if __name__ == "__main__":
    unittest.main()
