"""The blind exam on looks (evals/looks): its requests, its letters, its marks, its camera. No build and no reader is started here."""
import contextlib
import io
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from importlib.util import find_spec
from pathlib import Path
from unittest import mock

from evals import run_whole as W
from evals.looks import looks as L
from tests.test_look import has_browser, node, page

STUBS = """const fs=require('fs'),[f,a]=process.argv.slice(1),src=fs.readFileSync(f,'utf8').replace('export const meta','const meta');
const seen=[];const agent=async(p,o)=>{seen.push({p,keys:Object.keys(o.schema.properties.builds.items.properties)});return{builds:[],ranking:[],why:''}};
new (Object.getPrototypeOf(async function(){}).constructor)('args','agent','parallel','phase',src)(JSON.parse(a),agent,(l)=>Promise.all(l.map((x)=>x())),()=>0).then((out)=>console.log(JSON.stringify({seen,out})));"""


def said(call, *args):
    with contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(io.StringIO()):
        call(*args)
    return out.getvalue()


class Work(unittest.TestCase):
    """A work folder of its own, and a file of marks that is not the real one."""

    def setUp(self):
        self.dir = Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(shutil.rmtree, self.dir, True)
        for name, value in (("WORK", self.dir / "work"), ("KEPT", self.dir / "marks.jsonl")):
            p = mock.patch.object(L, name, value)
            p.start()
            self.addCleanup(p.stop)


class Requests(unittest.TestCase):
    def test_every_request_has_what_it_starts_with(self):
        self.assertEqual({d.name for d in (L.HERE / "inputs").iterdir()}, set(L.TASKS))
        known = set(re.findall(r"\bX\.(\w+)", (L.HERE / "photo.js").read_text()))
        for name, t in L.TASKS.items():
            for rel in re.findall(r"data/\w+\.json", t["request"]):
                json.loads((L.HERE / "inputs" / name / rel).read_text())
            self.assertTrue(t["true"])
            self.assertLessEqual(set(t["photo"]), known, name)
            for thing in t["photo"].get("open", []):
                self.assertRegex(thing.lower(), t["photo"]["things"], "a single thing would be taken for one of the other views")
        wanted = {p["file"] for p in json.loads((L.HERE / "inputs/photos/data/photos.json").read_text())["photos"]}
        self.assertEqual(wanted, set(L.TASKS["photos"]["fetch"]))

    def test_it_is_small_and_nobody_real_is_in_it(self):
        files = [f for f in L.HERE.rglob("*") if f.is_file() and "__pycache__" not in f.parts]
        self.assertLess(sum(f.stat().st_size for f in files), 200_000)
        for f in files:
            text = f.read_text(encoding="utf-8")
            self.assertEqual([m for m in re.findall(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", text) if not m.endswith((".example", ".invalid"))], [], f.name)
            self.assertNotIn("scratchpad", text, f.name)

    def test_no_request_holds_a_trip(self):
        # His rule of 24 December 2026: no trip is ever invented, not in a test either.
        kept = "".join(f.read_text(encoding="utf-8") for f in [L.HERE / "requests.json", *(L.HERE / "inputs").rglob("*.json")])
        self.assertNotRegex(kept, r"(?i)\btrips?\b|itinerary|\bviaje")

    def test_no_builder_can_read_the_exam(self):
        self.assertLessEqual({"evals/looks", "tests/test_looks_exam.py"}, W.EXCLUDE_FROM_BRAIN)

    def test_dates_that_age_move_with_the_calendar_and_an_evening_out_waits_until_it_is_over(self):
        day = L.dt.date
        self.assertEqual([L.days_moved("jobs", day(2026, 12, 23)), L.days_moved("jobs", day(2027, 1, 7)), L.days_moved("shop", day(2028, 1, 1))], [0, 14, 0])
        self.assertEqual([L.days_moved("cards", day(2027, 3, 12)), L.days_moved("cards", day(2027, 3, 13))], [0, 364])
        self.assertEqual(L.moved('"deadline": "2026-12-27", "note": "Sent 9 December." 6 years', 28), '"deadline": "2027-01-24", "note": "Sent 6 January." 6 years')
        self.assertEqual(L.moved("2026-12-23T12:30:00Z", 14), "2027-01-06T12:30:00Z")


class Letters(Work):
    def test_each_build_stands_equally_often_under_each_letter_and_first(self):
        for names in (["new", "old", "alone"], ["new", "old"], ["a", "b", "c", "d"]):
            plan = L.letters_for("run", "birds", names)
            for p in plan:
                self.assertEqual(sorted(p["key"].values()), sorted(names))
                self.assertEqual(sorted(p["order"]), sorted(p["key"]))
            times = len(plan) // len(names)
            self.assertEqual((len(plan), times), {2: (4, 2), 3: (3, 1), 4: (4, 1)}[len(names)])
            for n in names:
                self.assertEqual(sorted(k for p in plan for k, v in p["key"].items() if v == n), sorted("ABCD"[:len(names)] * times))
            for place in range(len(names)):  # the first to be looked at, the second, …
                self.assertEqual(sorted(p["key"][p["order"][place]] for p in plan), sorted(names * times))
            self.assertEqual(sorted(p["order"][0] for p in plan), sorted("ABCD"[:len(names)] * times), "the first is not always A")

    @unittest.skipUnless(find_spec("PIL"), "Pillow is not here: the sheets are not tested")
    def test_the_sheets_and_the_key_belong_together_and_the_call_names_every_sheet_there_is(self):
        from PIL import Image
        colours = {"new": (200, 20, 20), "old": (20, 200, 20), "alone": (20, 20, 200)}
        for name, colour in colours.items():
            d = L.WORK / "t/pictures" / f"birds-{name}-1"
            d.mkdir(parents=True)
            for shot in ["phone-1", "phone-2", "page1-1", "dark-1", "desk-1"] + ["more-1"] * (name == "new"):
                Image.new("RGB", (39, 84), colour).save(d / f"{shot}.png")
        self.assertIn("13 sheets", said(L.main, ["letters", "t", "birds", *(f"{n}=birds-{n}-1" for n in colours)]))
        plan = json.loads((L.WORK / "keys/t.json").read_text())["birds"]["readers"]
        for r, p in enumerate(plan, 1):
            for x, name in p["key"].items():
                got = Image.open(L.WORK / f"readers/t/r{r}/birds-{x}-1.jpg").getpixel((5, 5))
                self.assertLess(max(abs(a - b) for a, b in zip(got, colours[name])), 12, (r, x, name))
        call = json.loads(said(L.main, ["read", "t"]))
        self.assertEqual(sorted(call["args"]["tasks"]["birds"]["missing"]), sorted(f"r{r}/{x}-2" for r, p in enumerate(plan, 1) for x, n in p["key"].items() if n != "new"))
        self.assertTrue((L.HERE / "read.js").read_text().startswith("export const meta = {"))
        if not shutil.which("node"):
            return
        p = node("-e", STUBS, call["scriptPath"], json.dumps(call["args"]))
        self.assertEqual(p.returncode, 0, p.stderr)
        got = json.loads(p.stdout)
        self.assertEqual([(x["t"], x["reader"]) for x in got["out"]], [("birds", 1), ("birds", 2), ("birds", 3)])
        for r, s in enumerate(got["seen"], 1):
            shown = [f for f in re.findall(r"`([^`]+\.jpg)`", s["p"])]
            self.assertEqual({Path(f) for f in shown}, set((L.WORK / f"readers/t/r{r}").glob("*.jpg")))
            self.assertEqual(re.findall(r"- build (\w)", s["p"]), plan[r - 1]["order"])
            self.assertIn(L.TASKS["birds"]["request"], s["p"])
            self.assertLessEqual({*L.MARKS, "faults"}, set(s["keys"]))
            self.assertIsNone(re.search("undefined|birds-new|birds-old|birds-alone", s["p"]))

    def test_it_says_what_is_not_there(self):
        for args, why in ((["letters", "t", "birds", "a=nope", "b=nope"], "photographs first"), (["read", "t"], "no letters yet"), (["marks", "t"], "no read-"), (["letters", "t", "whales"], "no request called"), (["build", "T/..", "new"], "short name"), (["photo", "keys"], "folder of the exam"), (["photo", "t", "--anyway"], "photo t <task> <name>="), (["letters", "t", "birds", "nope"], "<name>=<folder>")):
            with self.assertRaises(SystemExit) as e:
                said(L.main, args)
            self.assertIn(why, str(e.exception))


class Marks(Work):
    def reading(self):
        """Two makers, three readers: new gets 8, 9, 8.5, old 6, 6, 9; the letters change from reader to reader."""
        keys = [{"A": "new", "B": "old"}, {"A": "old", "B": "new"}, {"A": "new", "B": "old"}]
        marks = {"new": [8, 9, 8.5], "old": [6, 6, 9]}
        out = []
        for r, key in enumerate(keys):
            builds = [{"label": f"build {x}", **{m: marks[n][r] for m in L.MARKS}, "calm": 5, "faults": [f"{n} is cut off"], "reads_unfinished": [], "one_line": n} for x, n in key.items()]
            best = sorted(key, key=lambda x: -marks[key[x]][r])
            out.append({"t": "shop", "reader": r + 1, "r": {"builds": builds, "ranking": best, "why": ""}})
        (L.WORK / "keys").mkdir(parents=True)
        (L.WORK / "keys/t.json").write_text(json.dumps({"shop": {"readers": [{"key": k, "order": sorted(k)} for k in keys], "builds": {"new": "shop-new-1", "old": "shop-old-1"}}}))
        (L.WORK / "t").mkdir()
        (L.WORK / "t/read-1.json").write_text(json.dumps({"summary": "", "result": out}))
        for maker, brain, price, cut in (("new", "0.13.6", 7.456, False), ("old", None, 3.0, True)):
            L.add_row(L.WORK / "t/builds.jsonl", {"build": f"shop-{maker}-1", "task": "shop", "maker": maker, "trial": 1, "brain": brain, "model": "claude-opus-5-6", "effort": "high", "minutes": 30.0, "price_usd": price, "cut": cut})

    def test_marks_are_the_means_of_the_readers_with_the_letters_resolved(self):
        self.reading()
        rows = {r["maker"]: r for r in L.result_rows("t")[0]}
        self.assertEqual((rows["new"]["overall"], rows["new"]["calm"], rows["new"]["readers"], rows["new"]["places"]), (8.5, 5, [8, 9, 8.5], [1, 1, 2]))
        self.assertEqual((rows["old"]["overall"], rows["old"]["places"], rows["old"]["price_usd"], rows["old"]["minutes"]), (7, [2, 2, 1], None, None))  # a build that was cut has no price
        text = said(L.main, ["marks", "t", "-f"])
        self.assertRegex(text, r"shop +8\.50  8\.0/9\.0/8\.5 +7\.00  6\.0/6\.0/9\.0 +new>old  new>old  old>new")
        self.assertIn("new is cut off", text)

    def test_keep_adds_each_result_once_and_all_shows_it(self):
        self.reading()
        self.assertIn("2 rows added", said(L.main, ["keep", "t"]))
        self.assertIn("0 rows added", said(L.main, ["keep", "t"]))
        rows = L.rows_in(L.KEPT)
        self.assertEqual((len(rows), rows[0]["price_usd"], rows[0]["brain"], rows[0]["exam"]), (2, 7.46, "0.13.6", "t"))
        self.assertIn("new: 0.13.6; old: without the brain", said(L.main, ["marks", "--all"]))

    def test_new_letters_never_change_an_older_reading(self):
        self.reading()
        for n in "ab":
            (L.WORK / n).mkdir()
            (L.WORK / n / "phone-1.png").write_text("a picture")
        with self.assertRaises(SystemExit) as e:
            said(L.main, ["letters", "t", "shop", f"a={L.WORK / 'a'}", f"b={L.WORK / 'b'}"])
        self.assertIn("a run name of its own", str(e.exception))
        self.assertEqual([r["maker"] for r in L.result_rows("t")[0]], ["new", "old"])

    def test_a_second_reading_adds_readers_and_an_app_from_elsewhere_is_not_called_brainless(self):
        self.reading()
        keys = json.loads((L.WORK / "keys/t.json").read_text())
        keys["shop"]["builds"]["old"] = ""
        (L.WORK / "keys/t.json").write_text(json.dumps(keys))
        shutil.copyfile(L.WORK / "t/read-1.json", L.WORK / "t/read-2.json")
        new, old = L.result_rows("t")[0]
        self.assertEqual((new["readers"], new["brain"]), ([8, 9, 8.5, 8, 9, 8.5], "0.13.6"))
        self.assertEqual((old["brain"], old["model"], old["price_usd"]), ("unknown", "unknown", None))

    def test_the_kept_rows_are_whole_and_hold_no_words_of_a_reader(self):
        rows = L.rows_in(L.HERE / "marks.jsonl")
        self.assertGreaterEqual(len(rows), 36)
        for r in rows:
            self.assertTrue(r["task"] in {*L.TASKS, "porto"} and all(0 <= r[m] <= 10 for m in L.MARKS) and len(r["readers"]) == len(r["places"]) >= 2, r)
            self.assertAlmostEqual(r["overall"], sum(r["readers"]) / len(r["readers"]), 2)
            self.assertLess(max(len(v) for v in r.values() if isinstance(v, str)), 40)


class Build(Work):
    def test_without_go_nothing_starts(self):
        L.KEPT.write_text("".join(json.dumps({"task": t, "brain": b, "price_usd": p, "minutes": m}) + "\n" for t, b, p, m in (("shop", "0.13.2", 8, 30), ("birds", "0.13.2", 16, 90), ("shop", "0.12.0", 4, 15), ("shop", None, 2, 10), ("pens", "0.13.2", None, None))))
        self.assertEqual([L.estimate(*x, L.rows_in(L.KEPT)) for x in (("shop", "0.13.6"), ("pens", "0.14.0"), ("shop", "0.12.1"), ("birds", None))], [(8, 30), (12, 60), (4, 15), (2, 10)])
        self.assertEqual(L.estimate("shop", "0.13.8", [*L.rows_in(L.KEPT), {"task": "shop", "brain": "0.13.8", "price_usd": 5, "minutes": 25}]), (5, 25), "a cheaper way of working counts from its own version on")
        with mock.patch.object(L, "build_one", side_effect=AssertionError("started")):
            text = said(L.main, ["build", "t", "alone", "shop,birds", "--trials", "2"])
        self.assertIn("4 builds on claude-opus-5-6, effort high, 3 at once: about $8 and 13 minutes, then about $3 for the readers", text)
        self.assertIn("Nothing was started", text)
        self.assertFalse(L.WORK.exists())
        self.assertNotIn("NOT in these builds", text)
        real = L.git
        with mock.patch.object(L, "git", lambda d, *a: " M kits/look/hour.md" if a[0] == "status" else real(d, *a)):
            self.assertIn("NOT in these builds, because it is not committed: kits/look/hour.md", said(L.main, ["build", "t", "new@HEAD", "shop"]))
        for args in (["t", "new@no-such-commit"], ["t", "alone", "--model", "opus"], ["t", "a,a"]):
            with self.assertRaises(SystemExit):
                said(L.main, ["build", *args])

    def test_a_build_gets_the_request_and_nothing_of_the_exam_and_leaves_one_row(self):
        chat = self.dir / "box.sh"  # in the place of the box and of the paid chat
        chat.write_text("""#!/bin/bash
root=$1; cd "$2"; shift 3; printf '%s\\n' "$@" > "$root/argv.txt"; ls -a > "$root/saw.txt"
echo '<h1>Loose Nut</h1>' > index.html; git add -A; git commit -q -m app; git push -q origin HEAD
echo '{"type":"result","subtype":"success","total_cost_usd":1.5,"num_turns":3}'
""")
        chat.chmod(0o755)
        with mock.patch.object(L, "BOX", chat):
            row = L.build_one("t", "shop", {"maker": "alone", "sha": "", "brain": None}, 1, "claude-opus-5-6", "high")
        root = L.WORK / "t/builds/shop-alone-1"
        self.assertEqual((row["price_usd"], row["cut"], row["in_main"], row["peeked"]), (1.5, False, False, False))  # it stayed on its branch
        self.assertTrue((root / "main/index.html").is_file())
        self.assertIn(L.TASKS["shop"]["request"] + L.ASKED["ending"], (root / "argv.txt").read_text())
        self.assertEqual(set((root / "saw.txt").read_text().split()), {".", "..", ".git", "README.md", "data"})
        self.assertEqual(sorted(d.name for d in root.iterdir() if d.is_dir()), ["main", "origin.git"])
        self.assertEqual(L.rows_in(L.WORK / "t/builds.jsonl"), [row])

    @unittest.skipIf(subprocess.run("unshare -m true", shell=True, capture_output=True).returncode, "no root or no unshare here: the box is not tested")
    def test_the_box_shows_its_own_folder_and_no_other(self):
        box, other = self.dir / "w/one", self.dir / "w/two"
        for d in (box / "user", other):
            d.mkdir(parents=True)
            (d / "mine.txt").write_text(d.name)
        left = f"/tmp/{self.dir.name}-left"
        p = subprocess.run([str(L.HERE / "box.sh"), str(box), str(box / "user"), f"{self.dir / 'w'}:{L.BRAIN}:/no/such/folder", "bash", "-c", 'cat mine.txt; echo; ls "$1"; echo --; ls -A "$2" 2>/dev/null; ls -A /mnt; echo x > "$3"', "_", str(self.dir / "w"), str(L.BRAIN), left], capture_output=True, text=True, timeout=30)
        self.assertEqual((p.stdout.split(), p.stderr), (["user", "one", "--"], ""))
        self.assertTrue((L.HERE / "looks.py").is_file() and (other / "mine.txt").is_file() and not Path(left).exists())
        self.assertTrue(set(map(str, (L.BRAIN, L.WORK))) <= set(L.hidden().split(":")))


@unittest.skipUnless(shutil.which("node") and has_browser(), "no browser here: photo.js is not tested")
class Camera(unittest.TestCase):
    def test_it_photographs_a_small_app_of_two_pages(self):
        with tempfile.TemporaryDirectory() as tmp:
            app, out = Path(tmp) / "app", Path(tmp) / "out"
            (app / "dist").mkdir(parents=True)
            (app / "dist/index.html").write_text(page("<h1>One light</h1><p id=t></p><a href=pladda.html>Pladda</a><button onclick=\"t.textContent='A white square is a day mark'\">The key</button><div style='height:900px'></div><p>That is all.</p>"
                                                      "<script>t.textContent=new Date().getFullYear()</script>", "a,button{display:block;padding:20px}"))
            (app / "dist/pladda.html").write_text(page("<h1>Pladda</h1><p>Built in 1790.</p>", ""))
            out.mkdir()
            (out / "more-4.png").write_text("an old picture")
            p = node(L.HERE / "photo.js", app, out, json.dumps({"open": ["Pladda", "Nowhere"], "things": "pladda", "pause": 60, "desk_scale": 1, "at": "2031-05-01T10:00:00Z", "then": "2032-05-01T10:00:00Z"}))
            self.assertEqual(p.returncode, 0, p.stderr)
            log = json.loads(p.stdout)
            self.assertEqual(log["views"], ["The key"])
            self.assertEqual(sorted(log["shots"]), ["dark-1", "dark-2", "desk-1", "desk-2", "more-1", "page1-1", "page1-2", "phone-1", "phone-2", "then-1", "then-2"])
            self.assertEqual({f.stem for f in out.glob("*.png")}, set(log["shots"]))
            self.assertEqual([e for e in log["errors"] if "Nowhere" not in e], [])
            self.assertEqual(node(L.HERE / "photo.js", out, out).returncode, 1)  # no app there

    def test_it_plays_with_buttons_that_carry_only_a_spoken_name(self):
        with tempfile.TemporaryDirectory() as tmp:
            app, out = Path(tmp) / "app", Path(tmp) / "out"
            (app / "dist").mkdir(parents=True)
            (app / "dist/index.html").write_text(page("<h1>Hand 1</h1><p id=t>Your turn</p><button aria-label=Stand onclick=\"t.textContent='Right: stand'\"></button><button aria-label='Next hand' onclick=\"t.textContent='Your turn'\"></button>", "button{display:block;width:200px;height:90px}"))
            p = node(L.HERE / "photo.js", app, out, json.dumps({"play": {"answers": ["stand", "stand"], "otherwise": "hit", "next": "next"}, "pause": 60, "desk_scale": 1}))
            self.assertEqual(p.returncode, 0, p.stderr)
            shots = [(out / f"{n}.png").read_bytes() for n in ("phone-1", "page1-1", "page1-2")]
            self.assertNotEqual(shots[0], shots[1])  # the answer was given
            self.assertEqual(shots[1], shots[2])  # and after "next" once more


if __name__ == "__main__":
    unittest.main()
