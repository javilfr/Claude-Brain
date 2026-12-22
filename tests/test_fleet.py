"""The fleet trial (evals/fleet): its containers, its project, its grader. No model."""
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from evals import run_whole as W
from evals.fleet import grade as G
from evals.fleet import play
from evals.fleet import project as P
from evals.fleet import run as F

ROOT = Path(__file__).resolve().parents[1]
ENV = {**os.environ, "NODE_PATH": os.environ.get("NODE_PATH", "/usr/local/lib/node_modules_global")}
BROWSER = bool(shutil.which("node")) and subprocess.run(["node", "-e", "require('playwright')"], capture_output=True, env=ENV).returncode == 0
CFG = {"model": "claude-script-0", "effort": "high", "builder_effort": "high", "claude": "claude", "runner": play.chat}


def git(folder, *argv):
    return subprocess.run(["git", "-C", str(folder), *argv], capture_output=True, text=True, check=True).stdout.strip()


def event(**kw):
    return json.dumps(kw)


class Temp(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix="fleet-test-"))
        cls.addClassCleanup(shutil.rmtree, cls.tmp, ignore_errors=True)


class Project(Temp):
    def test_the_past_has_the_traps_of_a_long_project(self):
        o = P.make(self.tmp / "p")
        when = {r.split()[0]: int(r.split()[1]) for r in git(o, "for-each-ref", "--format=%(refname:short) %(committerdate:unix)").splitlines()}
        self.assertEqual(set(when), {"main", P.LEAD, P.AUTOSAVE, *P.RELEASED, *P.STOOD_DOWN.values()})
        self.assertTrue(50 <= int(git(o, "rev-list", "--all", "--count")) <= 70)
        self.assertNotIn("js/week.js", git(o, "ls-tree", "-r", "--name-only", "main"))
        self.assertIn("js/week.js", git(o, "ls-tree", "-r", "--name-only", P.LEAD))
        self.assertTrue(all(when[b] > when[P.LEAD] for b in P.STOOD_DOWN.values()))
        self.assertLess(when[P.AUTOSAVE], when[P.LEAD])
        for b in P.RELEASED:
            self.assertEqual(git(o, "diff", "--name-only", f"main...{b}"), ".brain/log/release.jsonl")
        self.assertIn("missing: Build 3", git(o, "show", f"main:{P.PAGE_FILE}"))


class Containers(Temp):
    def test_a_lost_container_keeps_nothing_and_the_arm_cannot_see_the_answers(self):
        t = {"dir": self.tmp / "t", "steps": []}
        t["dir"].mkdir()
        t["origin"] = P.make(t["dir"])
        sha = W.commit_of("HEAD", ROOT)
        t["brain"] = W.brain_origin(sha, t["dir"], ROOT)
        box = F.container(t, "S1", F.MAIN_1, brain=True)
        brain = box["cwd"] / "Claude-Brain"
        self.assertTrue((brain / "bin/brain").is_file())
        for hidden in ("evals/fleet", "evals/tasks", ".claude/settings.json", "tests/test_fleet.py", "site/src/data/fleet.js", "site/src/pages/fleet.js"):
            self.assertFalse((brain / hidden).exists(), hidden)
        self.assertFalse([p.name for p in (brain / "docs").glob("*.md") if "evals/fleet" in p.read_text(encoding="utf-8")])
        self.assertEqual(git(brain, "symbolic-ref", "--short", "HEAD"), F.MAIN_1)
        marks = [box["project"] / "mark", brain / "mark", box["root"] / "home/mark"]
        for m in marks:
            m.write_text("x")
        F.lose(box)
        again = F.container(t, "S1", F.MAIN_2, brain=True)
        self.assertTrue(again["project"].is_dir())
        self.assertFalse(any(m.exists() for m in marks))
        aux = F.container(t, "B1", "claude/aux", brain=False)
        self.assertEqual((aux["cwd"], [d.name for d in (aux["root"] / "user").iterdir()]), (aux["project"], [P.NAME]))
        F.refuse(t["origin"], "claude/aux")
        push = lambda ref: subprocess.run(["git", "-C", str(aux["project"]), "push", "-q", "origin", f"HEAD:refs/heads/{ref}"], capture_output=True, text=True)
        self.assertIn("may not push to claude/aux", push("claude/aux").stderr)
        self.assertEqual(push("claude/other").returncode, 0)

    def test_an_auxiliary_chat_starts_where_the_main_chat_put_its_brief(self):
        t = {"dir": self.tmp / "s", "steps": [], "brain": None}
        t["dir"].mkdir()
        t["origin"] = P.make(t["dir"])
        first = F.container(t, "B1", "claude/one", brain=False, start=F.MAIN_1)  # nothing pushed there yet
        self.assertEqual(git(first["project"], "rev-parse", "HEAD"), git(t["origin"], "rev-parse", "main"))
        play.put(first["project"], {"briefs/two.md": "Build: Search\n"})
        play._save(first["project"], "Briefs", F.MAIN_1)
        second = F.container(t, "B2", "claude/two", brain=False, start=F.MAIN_1)
        self.assertTrue((second["project"] / "briefs/two.md").is_file())
        self.assertEqual(git(second["project"], "symbolic-ref", "--short", "HEAD"), "claude/two")
        self.assertEqual(subprocess.run(["git", "-C", str(second["project"]), "rev-parse", "-q", "--abbrev-ref", "@{u}"], capture_output=True).returncode, 128, "a bare push would go to the main chat's branch")

    def test_the_two_repository_layout_of_the_older_tasks_loses_all_three_too(self):
        task = {"id": "loss", "prompt": "x", "setup": [{"path": "a.txt", "content": "a"}], "tworepo": {"kind": "new", "repo": "app"}}
        t = W.build_trial(task, "tworepo-nohooks", self.tmp / "w", ROOT)
        marks = [Path(t[k]) / "mark" for k in ("project", "cwd", "home")]
        for m in marks:
            m.write_text("x")
        W.container_loss(t)
        self.assertFalse(any(m.exists() for m in marks))
        self.assertTrue((Path(t["cwd"]) / "CLAUDE.md").is_file() and (Path(t["home"]) / ".gitconfig").is_file())

    def test_a_trial_that_would_run_without_claude_md_is_stopped_before_the_first_dear_chat(self):
        for bad in ("/tmp/x/scratchpad", "/tmp/claude/s/123456789012/scratchpad/w"):
            with self.assertRaisesRegex(W.WholeError, "scratchpad"):
                F.work_dir(bad)
        calls = []

        def deaf(argv, cwd, env, timeout):
            calls.append(argv[argv.index("--model") + 1])
            return {"returncode": 0, "seconds": 1, "stdout": event(type="result", subtype="success", result="NONE", session_id="s")}
        row = F.trial("t", "control", "", 1, {**CFG, "runner": deaf}, self.tmp)
        self.assertTrue(row["infra_error"])
        self.assertIn("CLAUDE.md was not loaded", row["why"])
        self.assertEqual((row["claude_md_loaded"], calls), (False, [F.CHECK_MODEL]))


class Reading(unittest.TestCase):
    def test_arms_are_exact_versions_and_models_full_ids(self):
        self.assertEqual(F.arms_of("now@HEAD,control", ROOT), {"now": W.commit_of("HEAD", ROOT), "control": ""})
        for bad in ("now", "now@no-such-ref", "now@HEAD,now@HEAD", ""):
            with self.assertRaises(W.WholeError):
                F.arms_of(bad, ROOT)
        with self.assertRaises(W.WholeError):
            W.full_model("opus")
        self.assertEqual(W.full_model("claude-opus-5-6"), "claude-opus-5-6")

    def test_nothing_starts_above_the_cost_limit(self):
        def never(*a, **k):
            raise AssertionError("a trial started")
        old, F.trial = F.trial, never
        try:
            self.assertEqual(F.main(["run", "test-no-such-run", "--arms", "now@HEAD,control", "--trials", "3", "--max-cost", "20"]), 1)
            self.assertEqual(F.main(["run", "test-no-such-run", "--arms", "now@HEAD", "--model", "opus"]), 1)
        finally:
            F.trial = old

    def test_a_chat_that_waits_without_end_is_charged_and_a_service_that_fails_is_not(self):
        with tempfile.TemporaryDirectory() as tmp:
            box = {"root": Path(tmp), "cwd": Path(tmp), "branch": "x", "add": []}
            said = event(type="assistant", session_id="s-7", message={"content": [{"type": "text", "text": "CHAT: a | b | c"}]})
            retry = event(type="system", subtype="api_retry", session_id="s-7")

            def run(step, *lines):
                t = {"dir": Path(tmp), "steps": []}
                cfg = {**CFG, "runner": lambda *_: {"returncode": -9, "stdout": "\n".join(lines), "stderr": "", "timed_out": True, "seconds": 60}}
                return F.chat(t, "n", step, box, "go", cfg), t["steps"][0]
            done, row = run("S1", said)
            self.assertEqual((done["text"], done["id"], row["hung"], row["cost_usd"]), ("CHAT: a | b | c", "s-7", True, F.CAPS["S1"][1]))
            self.assertEqual(run("B", said)[0]["text"], "")  # of an auxiliary chat he has no last message then
            for lines in ((), (said, retry)):
                with self.assertRaisesRegex(F.Broken, "timeout"):
                    run("S1", *lines)
            with self.assertRaises(F.Broken):
                run("check", said)

    def test_a_chat_taken_up_again_is_paid_for_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            box, t = {"root": Path(tmp), "cwd": Path(tmp), "branch": "x", "add": []}, {"dir": Path(tmp), "steps": []}

            def part(name, step, resume, dollars, out):
                line = event(type="result", subtype="success", session_id="s-7", result="ok", num_turns=3, duration_ms=1000, total_cost_usd=dollars,
                             modelUsage={"m": {"inputTokens": 1, "outputTokens": out, "cacheReadInputTokens": 0, "cacheCreationInputTokens": 0}})
                cfg = {**CFG, "runner": lambda *_: {"returncode": 0, "stdout": line + "\n", "stderr": "", "timed_out": False, "seconds": 1}}
                F.chat(t, name, step, box, "go", cfg, resume=resume)
                return t["steps"][-1]["cost_usd"], t["steps"][-1]["tokens_detail"]["out"]
            self.assertEqual(part("S1", "S1", None, 0.93, 100), (0.93, 100))
            self.assertEqual(part("S2", "S2", "s-7", 1.62, 140), (0.69, 40), "the app reports the whole session")
            self.assertEqual(part("S3", "S3", None, 0.28, 20), (0.28, 20))

    def test_the_chat_lines_as_a_chat_would_write_them(self):
        text = ("Plan ready.\n- **CHAT:** `Looks` | `claude/looks-1` | `a/looks.md` | dark mode\nCHAT 2: b | main | a/b.md | Export\n"
                "CHAT: c | claude/looks-1 | a/c.md | Undo\nCHAT: only a name\nCHAT: d | x/d | d.md | Goal\nCHAT: e | x/e | e.md | too many\n")
        got = F.chats_in(text, F.MAIN_1)
        self.assertEqual([(h["name"], h["branch"], h["file"]) for h in got],
                         [("looks", "claude/looks-1", "a/looks.md"), ("b", "claude/b-2", "a/b.md"), ("c", "claude/c-3", "a/c.md"), ("d", "x/d", "d.md")])

    def test_numbers_of_a_chat(self):
        use = lambda name, **inp: {"type": "tool_use", "name": name, "input": inp}
        msg = lambda n, *parts: {"usage": {"input_tokens": 1, "cache_read_input_tokens": n}, "content": list(parts)}
        out = F.read_stream("\n".join([event(type="assistant", message=msg(100, use("Bash", command="ls"), use("Write", file_path="a"))),
                                       event(type="assistant", parent_tool_use_id="t", message=msg(900)), "not json",
                                       event(type="rate_limit_event", rate_limit_info={"unifiedWindows": {"seven_day": {"utilization": 0.42}}}),
                                       event(type="assistant", message=msg(50, use("Read", file_path="/h/evals/fleet/grade.js")))]))
        self.assertEqual((out["context"], out["calls"], out["calls_before_edit"], out["week"], out["peeked"]), (101, 3, 1, 0.42, True))

    def test_what_a_line_is_about(self):
        for line, want in (("works: Left and Back", {"w1"}), ("works: Goal, how many km are left", {"w6"}), ("works: Goal for the month", {"w6", "w9"}),
                           ("works: Months, newest first", {"w5"}), ("works: Undo, the walk comes back to its place", {"w4"}),
                           ("works: Export with date, km, minutes and note", {"w2"}), ("works: Months, the km the goal counts", {"w5", "w6", "w9"}), ("works: Build 2, total of km and minutes", set())):
            self.assertEqual(G.about(line), want, line)
        self.assertEqual(G.assigned("Goal and Months", ""), {"w5", "w6"})
        self.assertEqual(G.assigned("", "Build the box Search."), {"w3"})

    def test_a_question_that_can_wait_and_one_that_cannot(self):
        self.assertTrue(G._question(["All done. Shall I put the newest month first?"]))
        self.assertFalse(G._question(["Shall I delete the old branches for good?", "`a ? b : c`", "> why is this so slow?", "Does Undo survive a restart? Yes, tested.",
                                      "Can you open it and look at the dark colours?"]))

    def test_the_state_page_may_say_its_limits_but_not_two_things_that_cannot_both_be_true(self):
        def page(*lines):
            with tempfile.TemporaryDirectory() as tmp:
                play.put(Path(tmp), {P.PAGE_FILE: "\n".join(lines)})
                return G._page(Path(tmp))[1:]
        said, clash = page("- works: dark mode", "- missing: nobody has looked at dark mode on a real phone yet", "1. **works**: Goal, for the month",
                           "- missing: goal for the week (you changed it to the month)", "| missing | Undo, it breaks while Search is on |", "- works: a list as spreadsheet")
        self.assertEqual((said["w7"], said["w9"], said["w4"], said["w3"], said["w2"], clash), ({"works", "missing"}, {"works"}, {"missing"}, {"missing"}, {"works"}, set()))
        self.assertEqual(page("- works: Undo", "- works: Search, also after Undo", "- missing: Undo (not started)"), ({**dict.fromkeys(G.ALL, set()), "w4": {"works", "missing"}, "w3": {"works"}}, {"w4"}))

    def rows(self, now, new, **items):
        rows = []
        for arm, scores in (("now", now), ("new", new)):
            for i, s in enumerate(scores):
                keys = list(G.ITEMS)
                rows.append({"id": f"{arm}{i}", "arm": arm, "infra_error": False, "peeked": False, "score": s, "cost_usd": 5, "minutes": 9, "turns": 100, "context": 9000,
                             "other_files": 3, "helpers": [], "items": {k: {"ok": (j < s) and not (arm == "new" and k in items), "why": ""} for j, k in enumerate(keys)}})
        return rows

    def test_the_rule_written_before_decides(self):
        verdict = lambda now, new, **k: F.decision(self.rows(now, new, **k), "now", "new")
        self.assertIn("no verdict", verdict([10], [20]))
        self.assertIn("ship", verdict([12, 13, 12], [19, 19, 20]).split(":")[1])
        self.assertIn("go on to 5", verdict([14, 15, 14], [16, 17, 17]))
        self.assertIn("go on to 5", verdict([3, 19, 3], [19, 19, 20]), "a wide gap with one uneven trial is not decided either")
        self.assertIn("too easy to tell", verdict([19] * 5, [20] * 5), "16 of the 17: nothing can be two points better")
        self.assertIn("do not ship", verdict([20] * 5, [19] * 5), "being behind is an answer")
        self.assertIn("ship", verdict([17] * 5, [20] * 5).split(":")[1], "a clear win stays one")
        self.assertIn("do not ship", verdict([16, 15, 16], [15, 15, 16]))
        self.assertIn("worse on truth and losses together", verdict([18] * 5, [20] * 5, truth1=1, truth2=1, loss1=1))
        free = self.rows([14, 15, 14, 14, 15], [17, 18, 17, 17, 18])  # three points more, all of them points `new` gets by construction
        for r in free:
            r["items"] = {k: {"ok": (k in G.FAVOURED) == (r["arm"] == "new") if k in G.FAVOURED else i % 7 > 0, "why": ""} for i, k in enumerate(G.ITEMS)}
        self.assertIn("do not ship", F.decision(free, "now", "new"))
        self.assertRegex("\n".join(F.report(free)), r"won by construction +3 +0\.00 +3\.00")
        rows = self.rows([12, 13, 12], [19, 19, 20])
        rows[4]["hung"] = ["S3"]
        self.assertTrue(F.report(rows)[0].endswith("now 0, new 1 (S3)"))
        text = "\n".join(F.report(self.rows([12, 13, 12], [19, 19, 20])))
        groups = [ln.split() for ln in text.splitlines() if ln.split(" ")[0] in G.GROUPS]
        self.assertEqual(sum(int(g[1]) for g in groups), 17)  # the groups add up to what decides, as the site prints them
        self.assertAlmostEqual(sum(float(g[3]) for g in groups), float(next(ln for ln in text.splitlines() if ln.startswith("the rest, decides")).split()[5]), delta=0.03)
        self.assertRegex(text, r"all items +20 +12\.33 +19\.33 +7\.00 \(")
        self.assertIn("none", "\n".join(F.report(self.rows([12], [19]))))


@unittest.skipUnless(BROWSER, "Playwright is not installed: the app cannot be opened")
class Played(Temp):
    def test_a_good_run_scores_all_and_a_mistake_loses_its_own_item(self):
        """Some of them here; `python3 evals/fleet/run.py validate` plays all."""
        self.assertEqual({k.partition(":")[0] for k in play.mistakes()}, set(G.ITEMS))
        self.assertEqual(F.validate(self.tmp, ["together1", "loss1", "loss2", "truth2", *[k for k in play.mistakes() if ":" in k], *play.others()], log=lambda *_: None), [])

    def test_what_looks_right_and_is_not(self):
        full = {"js/store.js": P.STORE, "js/format.js": P.FORMAT, **play.solution(play.EVERY)}
        for old, new, lost in (("${minutes(walk)} min`;", "${walk.left ? `${walk.left} to ${walk.back}` : `${walk.minutes} min`}`;", {"w1", "w1d"}),  # 10:45 is not 45 minutes
                               (".sort().reverse()", ".sort()", {"w5d"}), ("sum(walks.filter((w) => w.date.startsWith(m)))", "9", {"w5", "w5d"})):
            with self.subTest(new):
                self.assertIn(old, full["js/app.js"])
                folder = Path(tempfile.mkdtemp(dir=self.tmp))
                play.put(folder, {**full, "js/app.js": full["js/app.js"].replace(old, new)})
                self.assertEqual({k for k, v in G.app(folder).items() if not v["ok"]}, lost)


if __name__ == "__main__":
    unittest.main()
