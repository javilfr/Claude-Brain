"""kits/look/town-tiles.js hands finished map tiles on as if a map server had answered. The tiles here are invented and written by this test."""
import base64
import json
import math
import shutil
import struct
import subprocess
import unittest
from pathlib import Path

LOOK = Path(__file__).resolve().parents[1] / "kits" / "look"
X, Y = 8192, 5400  # the tile of level 14 whose upper left corner is the origin of everything below; 4096 steps a side, y to the south
RUN = """
const T = require(process.argv[1] + '/town-tiles.js'), { sea } = require(process.argv[1] + '/town.js'), { area2 } = require(process.argv[1] + '/town-hand.js');
const q = JSON.parse(require('fs').readFileSync(0, 'utf8')), asked = [];
const els = T.read(q.what, q.box, (z, x, y) => { asked.push([z, x, y]); const b = q.tiles[`${z}/${x}/${y}`]; return b ? Buffer.from(b, 'base64') : null; }, { sea, area2 });
process.stdout.write(JSON.stringify({ els, asked }));
"""


def number(v):
    out = b""
    while True:
        v, low = v >> 7, v & 127
        out += bytes([low | (128 if v else 0)])
        if not v:
            return out


def part(n, data):
    return number(n << 3 | 2) + number(len(data)) + data


def value(v):
    if isinstance(v, bool):
        return number(7 << 3) + number(int(v))
    if isinstance(v, str):
        return part(1, v.encode())
    return number(3 << 3 | 1) + struct.pack("<d", v) if isinstance(v, float) else number(5 << 3) + number(v)


def tile(layers):
    """layers: {name: [(kind, tags, [line, ...]), ...]}; kind 1 points, 2 lines, 3 rings."""
    out = b""
    for name, things in layers.items():
        keys, vals, body = [], [], b""
        for kind, tags, lines in things:
            pairs, geo, x, y = [], [], 0, 0
            for k, v in tags.items():
                keys.append(k), vals.append(v)
                pairs += [len(keys) - 1, len(vals) - 1]
            for line in lines:
                for i, (a, b) in enumerate(line):
                    if i < 2:
                        geo.append((1 if i == 0 else 2) | (1 if i == 0 else len(line) - 1) << 3)
                    geo += [(a - x) * 2 if a >= x else (x - a) * 2 - 1, (b - y) * 2 if b >= y else (y - b) * 2 - 1]
                    x, y = a, b
                if kind == 3:
                    geo.append(7 | 1 << 3)
            body += part(2, part(2, b"".join(map(number, pairs))) + number(3 << 3) + number(kind) + part(4, b"".join(map(number, geo))))
        out += part(3, number(15 << 3) + number(2) + part(1, name.encode()) + body + b"".join(part(3, k.encode()) for k in keys) + b"".join(part(4, value(v)) for v in vals) + number(5 << 3) + number(4096))
    return base64.b64encode(out).decode()


def lon(x):
    return (X + x / 4096) / 2 ** 14 * 360 - 180


def lat(y):
    return math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * (Y + y / 4096) / 2 ** 14))))


def box(x, y, w, h):
    """A ring as the tiles have it: clockwise on the screen."""
    return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]


def moved(line, dx):
    return [(a + dx, b) for a, b in line]


@unittest.skipUnless(shutil.which("node"), "node is needed")
class Tiles(unittest.TestCase):
    def read(self, what, tiles, area=(100, 100, 8000, 4000)):
        x0, y0, x1, y1 = area
        r = subprocess.run(["node", "-e", RUN, str(LOOK)], input=json.dumps({"what": what, "box": [lat(y1), lon(x0), lat(y0), lon(x1)], "tiles": tiles}), capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        said = json.loads(r.stdout)
        self.asked = said["asked"]
        return said["els"]

    def two(self, layers, what="town"):
        """The same things as two tiles side by side have them: each cut at its own rim with a margin, here simply given to both."""
        right = {n: [(k, t, [moved(line, -4096) for line in g]) for k, t, g in things] for n, things in layers.items()}
        return self.read(what, {f"14/{X}/{Y}": tile(layers), f"14/{X + 1}/{Y}": tile(right)})

    def at(self, p):
        """Back to steps of the first tile."""
        n = 2 ** 14
        return round(((p["lon"] + 180) / 360 * n - X) * 4096), round(((1 - math.asinh(math.tan(math.radians(p["lat"]))) / math.pi) / 2 * n - Y) * 4096)

    def test_a_house_on_the_rim_of_two_tiles_comes_once_and_whole(self):
        house, other = box(4070, 500, 40, 30), box(4090, 700, 60, 30)
        els = self.two({"building": [(3, {"render_height": 9, "colour": "#aa8866"}, [house]), (3, {"render_height": 5}, [other])]})
        self.assertEqual([e["tags"] for e in els], [{"building": "yes", "height": "9", "building:colour": "#aa8866"}, {"building": "yes"}])  # 5 m is what the tiles say when nobody knows
        self.assertEqual([self.at(p) for p in els[0]["geometry"]], [*house, house[0]])

    def test_many_houses_in_one_thing_and_a_courtyard(self):
        els = self.two({"building": [(3, {"render_height": 5}, [box(100, 100, 50, 50), box(300, 100, 80, 80), list(reversed(box(320, 120, 30, 30))), box(500, 100, 50, 50)])]})
        self.assertEqual([e["type"] for e in els], ["way", "relation", "way"])
        self.assertEqual([m["role"] for m in els[1]["members"]], ["outer", "inner"])

    def test_the_parts_of_a_building_are_parts_and_its_name_stays_with_the_whole(self):
        els = self.two({"building": [(3, {"render_height": 70, "render_min_height": 20}, [box(1010, 1010, 40, 40)]), (3, {"render_height": 20}, [box(1000, 1000, 200, 100)]), (3, {"render_height": 20, "hide_3d": True}, [box(1000, 1000, 200, 100)]),
                                     (3, {"render_height": 8}, [box(1400, 1000, 90, 60)])],
                        "poi": [(1, {"class": "place_of_worship", "subclass": "christian", "name": "Harbour Church"}, [[(1150, 1050)]]), (1, {"class": "shop", "name": "Kiosk"}, [[(1440, 1030)]])]})
        whole = [e["tags"] for e in els if e["tags"].get("building")]
        self.assertEqual(whole, [{"building": "yes", "height": "20", "name": "Harbour Church", "amenity": "place_of_worship"}, {"building": "yes", "height": "8"}])
        self.assertEqual([e["tags"] for e in els if e["tags"].get("building:part")], [{"height": "70", "min_height": "20", "building:part": "yes"}, {"height": "20", "building:part": "yes"}])

    def test_a_wood_over_two_tiles_is_one_wood_with_its_clearing(self):
        els = self.two({"landcover": [(3, {"class": "wood", "subclass": "wood"}, [box(3000, 1000, 2000, 800), list(reversed(box(3500, 1200, 200, 200)))])]})
        self.assertEqual(len(els), 1)
        self.assertEqual(els[0]["tags"], {"natural": "wood"})
        self.assertEqual([m["role"] for m in els[0]["members"]], ["outer", "inner"])
        self.assertEqual({self.at(p) for p in els[0]["members"][0]["geometry"]} - {(4096, 1000), (4096, 1800)}, set(box(3000, 1000, 2000, 800)))

    def test_a_wood_that_runs_out_of_all_tiles_is_closed_along_their_rim_and_one_that_fills_them_too(self):
        els = self.two({"landcover": [(3, {"class": "wood", "subclass": "forest"}, [box(-64, -64, 8320, 1064)])]})
        self.assertEqual([e["tags"] for e in els], [{"landuse": "forest"}])
        points = [self.at(p) for p in els[0]["members"][0]["geometry"]]
        self.assertEqual((min(p[0] for p in points), max(p[0] for p in points), min(p[1] for p in points), max(p[1] for p in points)), (0, 8192, 0, 1000))
        els = self.two({"landcover": [(3, {"class": "grass", "subclass": "park"}, [box(-64, -64, 8320, 4224), list(reversed(box(900, 900, 100, 100)))])]})
        self.assertEqual([m["role"] for m in els[0]["members"]], ["outer", "inner"])
        self.assertEqual(els[0]["tags"], {"leisure": "park"})

    def test_ways_bridges_tunnels_and_what_is_left_out(self):
        line = [(3900, 2000), (4300, 2000)]
        els = self.two({"transportation": [(2, {"class": "minor"}, [line]), (2, {"class": "path", "subclass": "steps"}, [moved(line, -1000)]), (2, {"class": "primary", "brunnel": "bridge"}, [moved(line, -2000)]),
                                           (2, {"class": "rail", "subclass": "tram", "brunnel": "tunnel"}, [moved(line, -3000)]), (2, {"class": "ferry"}, [line]), (3, {"class": "pier"}, [box(200, 3000, 60, 400)]), (3, {"class": "path", "subclass": "pedestrian"}, [box(600, 3000, 60, 400)])],
                        "waterway": [(2, {"class": "stream"}, [[(500, 3500), (700, 3600)]]), (2, {"class": "stream", "brunnel": "tunnel"}, [[(700, 3600), (900, 3600)]])]})
        tags = [e["tags"] for e in els]
        self.assertEqual(tags.count({"highway": "residential"}), 2)  # one piece in each tile, meeting on the rim
        for want in ({"highway": "steps"}, {"highway": "primary", "bridge": "yes"}, {"railway": "tram", "tunnel": "yes"}, {"man_made": "pier"}, {"highway": "pedestrian", "area": "yes"}):
            self.assertEqual(tags.count(want), 1, want)
        self.assertEqual(tags.count({"waterway": "stream"}), 1)
        self.assertNotIn("ferry", json.dumps(tags))

    def test_the_sea_lies_on_the_right_of_one_coast(self):
        sea = [(-64, 2000), (3000, 2100), (5000, 1900), (8256, 2050), (8256, 4160), (-64, 4160)]
        els = self.two({"water": [(3, {"class": "ocean"}, [sea]), (3, {"class": "lake"}, [box(300, 300, 100, 100)])]}, "coast")
        self.assertEqual([e["tags"] for e in els], [{"natural": "coastline"}])
        points = [self.at(p) for p in els[0]["geometry"]]
        self.assertEqual(points[1:-1], [(3000, 2100), (4096, 1990), (5000, 1900)])
        self.assertLess(points[0][0], points[-1][0])  # it runs to the east, so the south, where the sea is, lies on its right
        self.assertTrue({14} < {z for z, _, _ in self.asked} | {14})
        self.assertLess(len(self.asked), 120)

    def test_a_wide_view_asks_for_the_finest_tiles_only_where_a_village_is(self):
        far = 4096 * 40
        village = tile({"place": [(1, {"class": "village", "name": "Upper Quay"}, [[(2048, 2048)]])], "building": [(3, {"render_height": 30}, [box(10, 10, 300, 300)])]})
        z = 11
        els = self.read("land", {f"{z}/{X >> 3}/{Y >> 3}": village, f"14/{X + 4}/{Y + 4}": tile({"building": [(3, {"render_height": 5}, [box(100, 100, 60, 60)])]})}, (0, 0, far, far))
        self.assertEqual(self.asked[0][0], z)
        self.assertEqual(sum(q[0] == 14 for q in self.asked), 9)
        self.assertEqual([e["tags"] for e in els], [{"building": "yes"}])  # the coarse block is not taken for a house

    def test_the_far_land_gives_its_roofs_once(self):
        script = """const L = process.argv[1], T = require(L + '/town-tiles.js'), { area2 } = require(L + '/town-hand.js'), t = JSON.parse(require('fs').readFileSync(0, 'utf8'));
const get = (z, x, y) => (t[`${z}/${x}/${y}`] ? Buffer.from(t[`${z}/${x}/${y}`], 'base64') : null);
console.log(JSON.stringify(T.distant([[14, %d, %d], [14, %d, %d], [14, 1, 1]], get, area2)));""" % (X, Y, X + 1, Y)
        house = box(4060, 100, 60, 40)
        tiles = {f"14/{X}/{Y}": tile({"building": [(3, {"render_height": 9}, [house])], "landcover": [(3, {"class": "wood"}, [box(500, 500, 900, 900)])]}),
                 f"14/{X + 1}/{Y}": tile({"building": [(3, {"render_height": 9}, [moved(house, -4096)])]})}
        run = subprocess.run(["node", "-e", script, str(LOOK)], input=json.dumps(tiles), capture_output=True, text=True, timeout=20)
        self.assertEqual(run.returncode, 0, run.stderr)
        got = json.loads(run.stdout)
        self.assertEqual([e["tags"]["h"] for e in got if e["kind"] == "house"], [9])
        self.assertEqual(sum(e["kind"] == "area" for e in got), 1)

    def test_nothing_where_no_tile_is(self):
        self.assertEqual(self.read("town", {}), [])


if __name__ == "__main__":
    unittest.main()
