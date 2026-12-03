"""Tests for the defects the end-to-end verification of 2026-12-03 found in the
single-project commands (adopt, decide, needs, requirements, plan, map, route,
status, handover, checkpoint, the template rack).

Commands that only touch the project are driven through the real command line;
the rest are called in process. Nothing touches the real brain's learned zone.
"""
import io
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from engine import common as c, contract, harvest, learn, repomap, req, route, schedule, state  # noqa: E402


def sh(cwd, *args):
    return subprocess.run(args, cwd=str(cwd), capture_output=True, text=True)


def git_repo(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    sh(path, "git", "init", "-q", "-b", "work")
    sh(path, "git", "config", "user.email", "t@example.invalid")
    sh(path, "git", "config", "user.name", "t")
    sh(path, "git", "config", "commit.gpgsign", "false")
    return path


class Case(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.ws = Path(self._tmp.name)
        self._env = dict(os.environ)
        os.environ.pop("BRAIN_PROJECT", None)

    def tearDown(self):
        os.environ.clear()
        os.environ.update(self._env)
        self._tmp.cleanup()

    def project(self, name="proj", family="software") -> Path:
        p = git_repo(self.ws / name)
        (p / "README.md").write_text("# x\n")
        contract.init(p, name.title(), family)
        return p

    def brain(self, project, *argv):
        env = {k: v for k, v in os.environ.items() if k not in ("CLAUDE_CODE_SESSION_ID", "BRAIN_TRANSCRIPT")}
        env.update(BRAIN_PROJECT=str(project) if project else "none", BRAIN_NO_NETWORK="1", BRAIN_SESSION_ID="t-lifecycle")
        r = subprocess.run([sys.executable, str(ROOT / "bin" / "brain"), *argv], capture_output=True, text=True,
                           env=env, cwd=str(self.ws))
        return r.returncode, r.stdout + r.stderr


class AdoptTest(Case):
    def hand_written(self) -> Path:
        p = git_repo(self.ws / "old")
        (p / "app.py").write_text("def main():\n    return 1\n")
        (p / "util.py").write_text("def helper():\n    return 2\n")
        (p / "CLAUDE.md").write_text("# notes\nUse tabs.\n")
        (p / "STATUS.md").write_text("# Status\n\nhand-written status\n")
        (p / "NEEDS_YOU.md").write_text("# Needs\n\n- buy domain (hand-written)\n")
        sh(p, "git", "add", "-A")
        sh(p, "git", "commit", "-q", "-m", "init")
        return p

    def test_adopt_says_what_it_changed_and_keeps_what_was_written_by_hand(self):
        p = self.hand_written()
        code, out = self.brain(None, "adopt", str(p))
        self.assertEqual(code, 0, out)
        self.assertNotIn("untouched", out)
        self.assertIn("CLAUDE.md gained a short pointer block", out)
        self.assertIn("Use tabs.", (p / "CLAUDE.md").read_text())
        self.assertIn("1 line(s) at the top of NEEDS_YOU.md were written by hand", out)
        self.assertIn("hand-written status", (p / ".brain" / "archive" / "STATUS-by-hand.md").read_text())

    def test_a_repository_of_python_files_is_software(self):
        p = self.hand_written()
        self.assertEqual(contract.survey(p)["family"], "software")

    def test_the_needs_list_mentions_asks_it_cannot_count(self):
        p = self.hand_written()
        self.brain(None, "adopt", str(p))
        code, out = self.brain(p, "needs", "list")
        self.assertEqual(code, 0)
        self.assertIn("written by hand and are not counted", out)
        self.assertNotIn("nothing waits on the owner", out)

    def test_the_first_generated_status_keeps_the_old_one_once(self):
        p = self.project()
        (p / "STATUS.md").write_text("# My status\n\nwritten before the brain\n")
        with redirect_stdout(io.StringIO()) as buf:
            state.write_status(p)
            state.write_status(p)
        kept = p / ".brain" / "archive" / "STATUS-by-hand.md"
        self.assertIn("written before the brain", kept.read_text())
        self.assertEqual(buf.getvalue().count("kept at"), 1)
        self.assertIn("## Where things stand", (p / "STATUS.md").read_text())

    def test_a_status_the_brain_wrote_is_not_kept_as_hand_written(self):
        p = self.project()
        with redirect_stdout(io.StringIO()):
            state.write_status(p)
            state.write_status(p)
        self.assertFalse((p / ".brain" / "archive" / "STATUS-by-hand.md").exists())


class DecideTableTest(Case):
    def test_a_table_with_other_column_names_still_gets_the_decision(self):
        p = self.project()
        (p / ".brain" / "DECISIONS.md").write_text(
            "# Decisions\n\n| # | When | What | Because |\n|---|---|---|---|\n| 1 | 2026-11-01 | Use SQLite | small data |\n")
        code, out = self.brain(p, "decide", "Ship the tabs layout", "--why", "simpler on a phone")
        self.assertEqual(code, 0, out)
        last = [l for l in (p / ".brain" / "DECISIONS.md").read_text().splitlines() if l.startswith("|")][-1]
        self.assertIn("Ship the tabs layout", last)
        self.assertIn("simpler on a phone", last)

    def test_an_overturned_line_is_shown_and_the_next_row_stays_in_a_table(self):
        p = self.project()
        self.assertEqual(self.brain(p, "decide", "Use a dark palette", "--why", "matches the game")[0], 0)
        path = p / ".brain" / "DECISIONS.md"
        path.write_text(path.read_text().rstrip("\n") + "\nOVERTURNED: the owner wants it light\n")
        code, out = self.brain(p, "decide", "--list")
        self.assertIn("overturned", out.lower())
        self.assertEqual(self.brain(p, "decide", "Use a light palette", "--why", "the owner said so")[0], 0)
        code, out = self.brain(p, "decide", "--list")
        self.assertIn("Use a dark palette", out)
        self.assertIn("Use a light palette", out)
        self.assertIn("OVERTURNED: the owner wants it light", path.read_text())

    def test_a_pipe_inside_a_decision_does_not_split_it(self):
        p = self.project()
        self.assertEqual(self.brain(p, "decide", "Accept a | b as input", "--why", "both are used")[0], 0)
        code, out = self.brain(p, "decide", "--list")
        self.assertIn("b as input", out)
        self.assertIn("both are used", out)


class RequirementsTest(Case):
    def test_an_empty_quote_and_a_lone_assumption_are_refused(self):
        p = self.project()
        code, out = self.brain(p, "req", "add", "--quote", "   ")
        self.assertEqual(code, 1)
        self.assertIn("--quote is empty", out)
        code, out = self.brain(p, "req", "add", "--quote", "It works offline", "--assumption", "no network on the train")
        self.assertEqual(code, 1, out)
        self.assertIn("--implied", out)

    def test_dropping_twice_keeps_the_first_reason_and_an_empty_reason_is_refused(self):
        p = self.project()
        code, out = self.brain(p, "req", "add", "--quote", "It has a dark mode")
        self.assertEqual(code, 0, out)
        first = req.load(p)[0]["id"]
        code, out = self.brain(p, "req", "drop", first, "--reason", "  ")
        self.assertEqual(code, 1)
        self.assertEqual(self.brain(p, "req", "drop", first, "--reason", "the owner changed his mind")[0], 0)
        code, out = self.brain(p, "req", "drop", first, "--reason", "something else")
        self.assertIn("already dropped (the owner changed his mind)", out)


class PlanAndMapTest(Case):
    def test_the_packet_reads_the_everyday_field_names(self):
        data = {"tickets": [{"id": "T1", "title": "Build the form", "files": ["src/form.py"], "minutes": 30,
                             "check": "python3 -m unittest tests.test_form", "depends": ["T0"]},
                            {"id": "T0", "title": "Schema", "files": ["schema.sql"]}]}
        text = "\n".join(schedule.packet(data, "T1"))
        self.assertIn("python3 -m unittest tests.test_form", text)
        self.assertIn("T0", text)

    def test_the_map_leaves_the_brains_own_records_out(self):
        p = self.project()
        (p / "src").mkdir()
        (p / "src" / "app.py").write_text("def main():\n    return 1\n")
        with redirect_stdout(io.StringIO()):
            state.write_status(p)
        paths = [rel for rel, _ in repomap.walk(p)]
        self.assertIn("src/app.py", paths)
        self.assertFalse([r for r in paths if r.startswith(".brain/") or r in ("STATUS.md", "NEEDS_YOU.md")], paths)

    def test_a_new_project_reason_agrees_with_its_size(self):
        for request in ("New project: a recipe site for my family", "Nuevo proyecto: una web de recetas"):
            r = route.classify(request)
            self.assertGreaterEqual(r["tier"], 2, request)
            self.assertIn("at least size 2", r["reason"])
            self.assertNotIn("small", r["reason"].lower())


class StateTest(Case):
    def test_a_fourth_next_step_is_reported_not_silently_dropped(self):
        p = self.project()
        code, out = self.brain(p, "checkpoint", "--next", "one", "--next", "two", "--next", "three", "--next", "four")
        self.assertEqual(code, 0, out)
        self.assertIn("four", out)
        self.assertIn("not recorded", out)

    def test_a_handover_note_is_marked_once_work_goes_on(self):
        p = self.project()
        note = p / ".brain" / "HANDOVER.md"
        note.write_text("# Handover: Proj\n\nWritten at the checkpoint of 2026-12-01.\n")
        self.assertEqual(self.brain(p, "checkpoint", "--item", "next thing")[0], 0)
        first = note.read_text()
        self.assertTrue(first.startswith("> Superseded"), first[:80])
        self.assertIn("# Handover: Proj", first)
        self.brain(p, "checkpoint", "--item", "another thing")
        self.assertEqual(note.read_text(), first)

    def test_handover_does_not_call_a_folder_without_git_pushed(self):
        p = self.ws / "nogit"
        p.mkdir()
        contract.init(p, "Nogit", "software")
        problems = state.repo_cleanliness(p)
        self.assertTrue(problems and "not a git repository" in problems[0])
        self.assertEqual(state.repo_cleanliness(p, work=False), [])

    def test_status_says_when_the_token_use_is_unknown(self):
        p = self.project()
        c.write_json(p / ".brain" / "log" / "2026-12-01-s1.json", {"session": "s1", "usage": "unknown"})
        with redirect_stdout(io.StringIO()):
            text = state.write_status(p)
        self.assertIn("token use unknown", text)
        self.assertNotIn("$0.00", text)

    def test_written_files_keep_their_mode_and_new_ones_follow_the_umask(self):
        f = self.ws / "kept.txt"
        f.write_text("a")
        os.chmod(f, 0o644)
        c.write_text(f, "b")
        self.assertEqual(stat.S_IMODE(f.stat().st_mode), 0o644)
        g = self.ws / "new.txt"
        c.write_text(g, "x")
        umask = os.umask(0)
        os.umask(umask)
        self.assertEqual(stat.S_IMODE(g.stat().st_mode), 0o666 & ~umask)


class RackAndLearnArgsTest(Case):
    def test_a_one_word_search_finds_templates_by_name(self):
        code, out = self.brain(None, "hr", "rack", "--search", "translator")
        self.assertEqual(code, 0)
        self.assertIn("es-en-translator", out)
        code, out = self.brain(None, "hr", "rack", "--search", "zzqq xxyy")
        self.assertIn("no template fits", out)

    def test_a_since_that_is_not_a_date_is_refused(self):
        p = self.project()
        code, out = self.brain(p, "learn", "harvest", "--since", "yesterday")
        self.assertEqual(code, 1, out)
        self.assertIn("is not one", out)

    def test_a_digest_of_zero_weeks_is_refused(self):
        code, out = self.brain(None, "learn", "digest", "--weeks", "0")
        self.assertEqual(code, 1, out)
        self.assertIn("at least 1", out)


class SmallRefusalsTest(Case):
    def test_the_same_decision_is_recorded_once(self):
        p = self.project()
        self.assertEqual(self.brain(p, "decide", "Use tabs", "--why", "simpler")[0], 0)
        code, out = self.brain(p, "decide", "Use tabs", "--why", "simpler")
        self.assertIn("already recorded as D-1", out)
        code, out = self.brain(p, "decide", "Do not use tabs in the editor", "--why", "they hide files")
        self.assertIn("recorded D-2", out)

    def test_keep_without_tidy_says_how_to_use_it(self):
        code, out = self.brain(self.project(), "decide", "--keep", "2")
        self.assertEqual(code, 1)
        self.assertIn("--keep goes with --tidy", out)

    def test_the_same_open_ask_is_added_once(self):
        p = self.project()
        self.assertEqual(self.brain(p, "needs", "add", "Connect the domain", "--why", "only you", "--how", "Open > Add")[0], 0)
        code, out = self.brain(p, "needs", "add", "connect the domain", "--why", "only you", "--how", "Open > Add")
        self.assertIn("already open as item 1", out)

    def test_a_gate_timeout_that_is_not_a_number_fails_validation(self):
        p = self.project()
        m = c.load_manifest(p)
        m["gates"] = [{"id": "checks", "kind": "command", "command": "true", "timeout": "ten"}]
        c.write_json(p / ".brain" / "project.json", m)
        self.assertTrue(any("timeout must be a number" in e for e in contract.validate(p)))

    def test_a_dry_run_hire_does_not_point_at_a_brief_that_does_not_exist(self):
        code, out = self.brain(None, "hr", "hire", "Build the settings screen for the phone, with its tests",
                               "--check", "true", "--material-tokens", "40000", "--dry-run")
        self.assertEqual(code, 0, out)
        self.assertIn("dry run: no brief or contract was written", out)
        self.assertNotIn("Follow the brief at (not written)", out)


class SmallHelpersTest(Case):
    def test_the_lock_serialises_read_modify_write(self):
        import threading
        f = self.ws / "counter.txt"
        f.write_text("0")

        def bump():
            for _ in range(25):
                with c.locked(f):
                    f.write_text(str(int(f.read_text()) + 1))

        threads = [threading.Thread(target=bump) for _ in range(6)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertEqual(f.read_text(), "150")

    def test_the_second_session_warning_fits_a_project_with_parallel_chats(self):
        p = self.project()
        st = {"session": "another-chat", "updated": c.now_iso()}
        self.assertIn("continue in one", state.lease_line(p, st))
        c.write_json(p / ".brain" / "streams.json", {"integration": "integration", "streams": []})
        line = state.lease_line(p, st)
        self.assertIn("your own stream's branch", line)
        self.assertNotIn("continue in one", line)

    def test_spanish_rules_are_recognised_as_rules(self):
        for text in ("Siempre ejecuta las pruebas antes de publicar", "Nunca subas claves al repositorio",
                     "Hay que guardar el estado tras cada elemento", "Evita reescribir la historia compartida"):
            self.assertTrue(learn.actionable(text), text)
        self.assertFalse(learn.actionable("La caché dura una hora en una suscripción"))

    def test_general_lessons_are_named_by_their_line_in_the_file(self):
        p = self.project()
        f = p / ".brain" / "memory" / "lessons.jsonl"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text('{"text": "The palette has six colours"}\n\nnot json\n'
                     '{"text": "Always run the checks on a clean copy before a release"}\n')
        got = harvest.general_lessons(p, self.ws)
        self.assertEqual(got["unreadable"], 1)
        self.assertEqual([n for n, _ in got["general"]], [4])


if __name__ == "__main__":
    unittest.main()
