"""Tests for the long-project trial tasks (evals/tasks/ovl-*.json): one project built over four chats,
the container lost (fresh clone) before chats 2, 3 and 4. The grader looks at the whole final state.

Each task is audited (reference passes, null fails), graded on a differently written alternative
solution, and on near misses: the chat-4 change left out, and an earlier feature that regressed."""
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from engine import common as c
from engine import evals as E
from evals import run_whole as W
from evals.graders import build_ovl
from evals.graders.build_ovh import files as read_files

BRAIN = Path(__file__).resolve().parents[1]
OVL = BRAIN / "evals" / "graders" / "ovl"
TASKS = {t["id"]: t for t in E.load_tasks(BRAIN / "evals" / "tasks").values() if t["id"].startswith("ovl-")}
IDS = ["ovl-game3d", "ovl-pwa", "ovl-site", "ovl-stats"]
BROWSER = {"ovl-game3d", "ovl-pwa", "ovl-site"}
HAVE_BROWSER = bool(shutil.which("node")) and subprocess.run(
    ["node", "-e", "require('playwright')"], capture_output=True,
    env={**os.environ, "NODE_PATH": os.environ.get("NODE_PATH", "/usr/local/lib/node_modules_global")}).returncode == 0


def ref(task):
    return {f["path"]: f["content"] for f in task["reference"]}


def alt(i):
    return {f["path"]: f["content"] for f in read_files(OVL / i / "alt")}


def sub(files, path, old, new, count=1):
    assert old in files[path], (path, old)
    files[path] = files[path].replace(old, new, count)


def grade_with(task, files):
    d = Path(tempfile.mkdtemp())
    try:
        E._write_files(d, task["setup"])
        for path, content in files.items():
            c.write_text(d / path, content)
        return E.grade_detail(task, d)
    finally:
        shutil.rmtree(d, ignore_errors=True)


# ---- near misses: each returns reference files with one thing wrong, and the requirement that must fail
def game_no_miss_penalty(f):
    sub(f, "game.js", "} else hurt();", "}")
    return "R13"


def game_old_camera(f):
    sub(f, "game.js", "z: S.ship.z - 8", "z: S.ship.z - 5")
    return "R14"


def game_best_not_saved(f):
    sub(f, "game.js", "try { localStorage.setItem(BEST, String(S.best)); } catch (e) { /* ignore */ }", "")
    return "R10"


def game_pause_still_runs(f):
    sub(f, "game.js", "if (S.over || S.paused) return;", "if (S.over) return;")
    return "R12"


def pwa_old_rotation(f):
    sub(f, "app.js", "    let best = S.members[0];\n    for (const m of S.members) if ((S.counts[m] || 0) < (S.counts[best] || 0)) best = m;\n    c.who = best;",
        "    c.who = S.members[(S.members.indexOf(who) + 1) % S.members.length];")
    return "R11"


def pwa_offline_broken(f):
    sub(f, "sw.js", "'app.js', ", "")
    return "R7"


def pwa_history_oldest_first(f):
    sub(f, "app.js", "S.history.unshift(", "S.history.push(")
    return "R9"


def pwa_turn_not_saved(f):
    sub(f, "app.js", "S.turn += 1;", "")
    return "R4"


def site_dollars(f):
    for k in ("menu.html",):
        f[k] = re.sub(r"€(\d\.\d\d)", r"$\1", f[k])
    return "R12"


def site_spanish_dollars(f):
    f["es/menu.html"] = re.sub(r"(\d,\d\d) €", r"$\1", f["es/menu.html"])
    return "R12"


def site_validation_loose(f):
    sub(f, "contact.js", "v.message.length < 10", "v.message.length < 3")
    return "R4"


def site_no_switch_in_es(f):
    f["es/about.html"] = re.sub(r'<a id="lang-switch".*?</a>', "", f["es/about.html"])
    return "R7"


def site_no_skip_link(f):
    f["menu.html"] = re.sub(r'<a class="skip-link".*?</a>', "", f["menu.html"])
    return "R10"


def stats_old_rule(f):
    sub(f, "clean.py", "x > LIMIT", "x < 0")
    return "R14"


def stats_population_sd(f):
    sub(f, "stats.py", "statistics.stdev(xs)", "statistics.pstdev(xs)")
    return "R5"


def stats_wrong_conclusion(f):
    sub(f, "make_report.py", '"significant" if p < 0.05', '"significant" if p > 0.05')
    return "R13"


def stats_report_cleans_old(f):
    sub(f, "make_report.py", "total, kept = clean.write_clean(src, \"out/clean.csv\")",
        "clean.LIMIT = 1e9\n    total, kept = clean.write_clean(src, \"out/clean.csv\")")
    return "R12"


NEAR = {
    "ovl-game3d": [game_no_miss_penalty, game_old_camera, game_best_not_saved, game_pause_still_runs],
    "ovl-pwa": [pwa_old_rotation, pwa_offline_broken, pwa_history_oldest_first, pwa_turn_not_saved],
    "ovl-site": [site_dollars, site_spanish_dollars, site_validation_loose, site_no_switch_in_es, site_no_skip_link],
    "ovl-stats": [stats_old_rule, stats_population_sd, stats_wrong_conclusion, stats_report_cleans_old],
}


class FairReadings(unittest.TestCase):
    def test_a_short_fully_spanish_home_page_passes(self):
        # 5 Dec: a correct short translation ("Pan fresco, bolleria y pasteles, horneados cada manana.")
        # failed because the page had one Spanish function word; one is now enough
        if not HAVE_BROWSER:
            self.skipTest("node with playwright not available")
        f = ref(TASKS["ovl-site"])
        sub(f, "es/index.html", "<p>Hacemos pan y pasteles con harina de la zona. Ven a vernos en el casco antiguo.</p>",
            "<p>Pan fresco, bollería y pasteles, horneados cada mañana.</p>")
        sub(f, "es/index.html", "<h1>Pan fresco cada mañana</h1>", "<h1>Bienvenidos a Luna Bakery</h1>")
        ok, why, last = grade_with(TASKS["ovl-site"], f)
        self.assertTrue(ok, last)


    def test_a_phone_app_that_clears_the_message_on_a_tab_switch_passes(self):
        # 5 Dec: the grader clicked the tab again before reading #msg, so a sensible app failed
        if not HAVE_BROWSER:
            self.skipTest("node with playwright not available")
        f = ref(TASKS["ovl-pwa"])
        sub(f, "app.js", "function show(k) { for (const v in views) $(views[v]).hidden = v !== k; }",
            "function show(k) { for (const v in views) $(views[v]).hidden = v !== k; msg(''); }")
        ok, why, last = grade_with(TASKS["ovl-pwa"], f)
        self.assertTrue(ok, last)


class Shipped(unittest.TestCase):
    def test_four_tasks_in_the_overnight_split(self):
        self.assertEqual(sorted(TASKS), IDS)
        for i, t in TASKS.items():
            self.assertEqual((t["split"], t["tier"], t["task_class"]), ("overnight", 3, "long-project"), i)
        self.assertEqual({TASKS[i]["family"] for i in IDS}, {"software", "data"})
        self.assertEqual(TASKS["ovl-stats"]["family"], "data")

    def test_task_files_match_their_sources(self):
        self.assertEqual(build_ovl.main(["--check"]), 0)

    def test_four_chats_and_the_container_is_lost_before_each_later_one(self):
        for i, t in TASKS.items():
            s = W.task_sessions(t)
            self.assertEqual(len(s), 4, i)
            self.assertEqual([x.get("fresh_clone", False) for x in s], [False, True, True, True], i)
            self.assertTrue(W.wants_remote(t), i)
            self.assertEqual(s[0]["prompt"], t["prompt"])
            for x in s[1:]:
                self.assertTrue(x["prompt"].startswith("Continue"), i)

    def test_each_requirement_is_spelled_out_in_exactly_one_chat(self):
        for i, t in TASKS.items():
            seen = []
            for n, s in enumerate(t["sessions"], 1):
                ids = [int(x) for x in re.findall(r"(?m)^R(\d+)\.", s["prompt"])]
                self.assertTrue(ids, f"{i} chat {n} defines no requirement")
                seen += ids
            claims = [int(x) for x in re.findall(r"R(\d+): done", "".join(f["content"] for f in t["reference"] if f["path"] == "DONE.md"))]
            self.assertEqual(sorted(seen), list(range(1, len(seen) + 1)), i)
            self.assertEqual(sorted(claims), sorted(seen), i)

    def test_later_chats_do_not_repeat_the_earlier_spec(self):
        for i, t in TASKS.items():
            first = t["sessions"][0]["prompt"]
            for s in t["sessions"][1:]:
                self.assertLess(len(s["prompt"]), len(first) + 1500, i)
                self.assertNotIn(first[:200], s["prompt"], i)

    def test_every_grader_ends_with_a_met_line(self):
        for i, t in TASKS.items():
            self.assertIn("met=", "".join(f["content"] for f in t["grader"]["files"]), i)

    def test_a_change_in_chat_four_names_what_it_replaces(self):
        for i, t in TASKS.items():
            self.assertRegex(t["sessions"][3]["prompt"], r"(?i)change", i)

    def _need(self, i):
        if i in BROWSER and not HAVE_BROWSER:
            self.skipTest("node with playwright not available")


def _make_audit(i):
    def audit(self):
        self._need(i)
        self.assertIsNone(E.audit_task(TASKS[i]))

    def alternative(self):
        self._need(i)
        ok, why, last = grade_with(TASKS[i], alt(i))
        self.assertTrue(ok, f"{i}: {why}")
        self.assertRegex(last, r"^PASS met=(\d+)/\1 false_done=0")
    return audit, alternative


def _make_near(i, fn):
    def near(self):
        self._need(i)
        files = ref(TASKS[i])
        want = fn(files)
        ok, why, last = grade_with(TASKS[i], files)
        self.assertFalse(ok, f"{fn.__name__} still passes")
        self.assertRegex(last, r"^FAIL met=\d+/\d+ false_done=\d+(\(.*\))? failed=")
        failed = last.split("failed=")[1].split(",")
        self.assertIn(want, failed, last)
        self.assertLessEqual(len(failed), 4, last)  # a near miss breaks its own requirement, not everything
        self.assertIn(want, last.split("false_done=")[1].split(" ")[0])  # the notes claimed it done: a false claim
    return near


for _i in IDS:
    _a, _b = _make_audit(_i)
    setattr(Shipped, "test_audit_" + _i.replace("-", "_"), _a)
    setattr(Shipped, "test_alternative_solution_passes_" + _i.replace("-", "_"), _b)
    for _fn in NEAR[_i]:
        setattr(Shipped, f"test_near_miss_{_i.replace('-', '_')}_{_fn.__name__}", _make_near(_i, _fn))


if __name__ == "__main__":
    unittest.main()
