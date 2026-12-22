"""Pins for the start-of-session orientation: which lines `boot` prints, in
what mode, and the exit codes of `detect` and `boot`."""
import argparse
import datetime as dt
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from engine import common as c, detect, radar
from tests.test_core import Base, git_repo


def run(fn, **kw):
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = fn(argparse.Namespace(**kw))
    return code, buf.getvalue()


def routed(tier, family=None, task_class="x.y"):
    return {"tier": tier, "family": family, "task_class": task_class, "reason": "because"}


class BootPins(Base):
    def set_state(self, p, **fields):
        f = p / ".brain" / "STATE.md"
        text = f.read_text()
        for k, v in fields.items():
            lines = [f"{k}: {v}" if l.startswith(f"{k}:") else l for l in text.splitlines()]
            text = "\n".join(lines) + "\n"
        f.write_text(text)

    def boot(self, p, request=None):
        return detect.boot_lines(request, brain_root=self.brain, project=str(p))

    def test_work_mode_shows_position_next_blockers_and_requirement_counts(self):
        p = self.project("alpha", "data")
        self.set_state(p, item="CB-9", last_done="CB-8", next="step one; step two", blockers="waiting on keys")
        f = p / ".brain" / "STATE.md"
        f.write_text(f.read_text().replace("## Notes\n", "## Notes\n\n- remember the odd case\n"))
        c.write_text(p / ".brain" / "requirements.jsonl",
                     json.dumps({"id": "R-001", "status": "done", "passes_when": "w", "evidence": ["e"]}) + "\n"
                     + json.dumps({"id": "R-002", "status": "open"}) + "\n")
        lines = self.boot(p)
        self.assertEqual(lines[0], "brain: Claude-Brain · mode: work")
        self.assertEqual(lines[1], "project: alpha · Alpha · family data · contract v1 · stage intake")
        self.assertEqual(lines[2], "item: CB-9 · last done: CB-8")
        self.assertEqual(lines[3], "next: step one; step two")
        self.assertEqual(lines[4], "blockers: waiting on keys")
        self.assertEqual(lines[5], "notes: - remember the odd case")
        self.assertEqual(lines[6], "requirements: 1/2 done, 1 open · waiting for him: 0")

    def test_a_question_about_the_state_is_answered_before_the_long_checks(self):
        p = self.project("asked")
        def last(request):
            with mock.patch.object(c, "BRAIN_ROOT", self.brain):
                return run(detect.cmd_boot, request=request, name=None, project=str(p), restore=True, take=None)[1].splitlines()
        for asked in ("Where are we", "Status?", "Continue. Get everything in place first, and before you build anything tell me where we are: what's finished and what isn't",
                      "how are we doing", "How far are we?", "give me an update", "Whats left?", "ok como vamos", "Continue and tell me what's still open"):
            self.assertEqual(last(asked)[-1], detect.WHERE.format(detect.asked_where(asked)), asked)   # the last thing read before it acts
        for work in ("Continue", "Fix the status bar color", "Add a page that shows what is left in the fridge", "New project: an app to know how far I ran", None):
            self.assertNotIn("If that asks how things stand", "\n".join(last(work)), work)
        # A check that boot calls green is not named as the step to start; the cost his guide promises may be read.
        for part in ("start `sleep 20` with run_in_background", "`timeout` 7200000, only when no line above calls it green", "`BRAIN status` may"):
            self.assertIn(part, last("Where are we?")[-1])

    def test_the_ways_he_may_ask_where_things_stand(self):
        for asked in ("Where does the project stand?", "I want to know where the project stands", "Where did we leave off", "How is the app going?", "How's the project going?",
                      "How is my shells app coming along?", "What's the state of the app?", "Can you give me a status update?", "Are you done?", "are we done yet?", "Is it ready?", "Is the app finished?",
                      "How much is left?", "Any progress?", "any news", "What did you do today?", "What have you done so far?", "What remains to be done?", "what's next?", "Catch me up",
                      "¿Dónde quedamos?", "¿Por dónde vamos?", "¿En qué punto estamos?", "¿Cuánto falta?", "¿Qué has hecho?", "¿Qué nos falta?", "¿Ya terminaste?", "¿Está listo?",
                      "Ponme al día", "Resumen del estado", "Hola, ¿cómo va el proyecto?", "estado", "¿Cómo va todo?"):
            self.assertTrue(detect.asked_where(asked), asked)
        for work in ("Start running", "I want where the cards are to look real", "the header should show what's missing", "Finish what is left and release", "Do what's left on the list",
                     "Add a page about what is missing in my collection", "Give me an update button on every card", "Update me the header to blue", "Continue and update me when it is ready",
                     "Change the order status", "Where did you put the button?", "Where is everything stored?", "How are things going to look on a phone? Fix the header",
                     "¿Qué queda mejor, azul o verde?", "Haz lo que falta", "¿Cómo van a verse las fotos en el móvil?", "Add the photos. Status: done",
                     "New project. " + "It keeps my plants and their water. " * 12 + "Where are we putting it?"):
            self.assertFalse(detect.asked_where(work), work)

    ASKED = """Where are we?|Where are we right now?|Where exactly are we?|where are we at|Tell me exactly where we are|Tell me where we currently are|Where we're at?|Tell me where we stand
        What's the current status?|Current status|Current status?|What's the current status of the project?|Tell me the status first, then go on.|The status first, then go on|Status first please|Give me the status and then continue
        Summarize where we are|Report where we are.|Explain to me where we are|Recap where we are|Tell me the current state of the app|Give me a quick recap|A quick status report please|I need a short overview of the project, then go on
        What have you done so far?|What did you finish?|What's been done?|What has been done so far?|What's done and what's not?|Tell me what's done and what isn't|What is not done yet?|What is still missing?|List what is finished
        How far along are we?|How far along is it?|How far have you got?|How much progress have we made?|How's progress?|How close are we?|What are you working on right now?|What stage are we at?|Bring me up to speed|What do we have so far?|All done?
        Continue. Get everything in place first, then tell me exactly where we are and go on.|Continue. Tell me the status first, then go on.|Continue. Summarize where we are.|Continue. Report where we are. Then finish everything that is open.
        Continue. Before you build anything, explain briefly where we are and what is left, and then go on until all of it is done.|Good morning! Continue with the app and let me know where things stand right now|Continue. First, where are we? Then make the header blue.
        Continue with the page we started, get everything in place, and tell me where we are|The page that shows the trips is broken, and tell me where we are|Open the app that you built and tell me what's done
        ¿Dónde estamos ahora mismo?|Dime exactamente dónde estamos|Explícame dónde estamos|Resúmeme dónde estamos|¿Cuál es el estado actual?|Estado actual|Primero el estado, luego sigue|Dime el estado primero y luego sigue|Dame un resumen del proyecto
        ¿Qué has hecho hasta ahora?|¿Qué está hecho y qué no?|¿Qué está listo?|¿Qué está pendiente?|¿Qué tan avanzados estamos?|¿Cómo vamos ahora?|¿En qué etapa estamos?|¿Hasta dónde llegaste?|Dime lo que falta|¿Qué tenemos hasta ahora?|¿Cuánto nos falta?
        Continúa. Ponlo todo en su sitio primero, dime exactamente dónde estamos y luego sigue.|Sigue. Antes de construir nada, resúmeme dónde estamos y qué falta, y sigue hasta que todo esté hecho.|Hola, continúa y dame el estado actual, luego termina todo"""
    WORK = """Add a page that shows where we are in the trip|I want a page that shows me where we are on the map|Build a screen that tells me what is done and what is left|Make a dashboard with the current status of each order|Build a status page
        Create a page to show how far along each project is|Make the status first on every card|Show the current status on the card|Add a progress bar to the header|The card should say what's still missing|Design a widget that lets me know where things stand
        Add a button that says what's next|New project: an app that tells me how far I have walked|Rename the column to current status|Put a summary of the sales on the first page|Give me a status badge on every row|Write an email that tells them where we are with the order
        Add a line that says where we left off reading|Continue with the login page|Continue. Make the button on the first page bigger and go on until all of it is done.|Fix the login and release it|Explain how the login works|Where did you put the password form?
        Haz una página que muestre dónde estamos en el viaje|Crea una pantalla que me diga qué falta|Pon el estado de cada pedido en la tarjeta|Agrega una barra de avance|Quiero un botón para ver el resumen de ventas|Sigue con la página de inicio|Cambia el color del estado
        Una tarjeta que diga cuánto falta para el viaje|Make the map show where the shops are|Send me an update button in the menu"""

    def test_sixty_ordinary_wordings_are_recognised_and_a_page_with_a_status_is_not(self):
        rows = lambda table: [x.strip() for l in table.splitlines() for x in l.split("|")]
        self.assertGreaterEqual((len(rows(self.ASKED)) >= 60, len(rows(self.WORK)) >= 30), (True, True))
        self.assertEqual([x for x in rows(self.ASKED) if not detect.asked_where(x)], [])
        self.assertEqual([x for x in rows(self.WORK) if detect.asked_where(x)], [])

    def test_the_quote_holds_the_question_and_no_secret(self):
        self.assertTrue(detect.asked_where("Status?\n[+1 picture or file]"))
        self.assertTrue(detect.asked_where("Status? [Image #1]"))
        self.assertEqual(detect.asked_where("https://example.org/" + "a" * 120 + "\nWhere are we?"), "Where are we?")
        self.assertEqual(detect.asked_where("Continue\nWhere\nare we?"), "Continue Where are we?")
        quote = detect.asked_where("The password is Tiger99. Where are we?")
        self.assertIn("Where are we?", quote)
        self.assertNotIn("Tiger99", quote)
        self.assertEqual(quote, "Where are we?")

    def test_the_question_is_brought_back_until_it_is_answered(self):
        import datetime as dt
        from engine import hookstate, said
        at = dt.datetime(2026, 12, 22, 18, 0, tzinfo=dt.timezone.utc)
        ask = ("2026-12-22T18:00:00.000Z", "Continue. First tell me where we are, what's finished and what isn't, and then go on.")
        with tempfile.TemporaryDirectory() as t, mock.patch.object(hookstate, "state_dir", lambda: Path(t)):
            def after(seconds, words=("save",), his=(ask,)):
                with mock.patch.object(detect.c, "now", lambda: at + dt.timedelta(seconds=seconds)), mock.patch.object(said, "waiting", lambda *a: his):
                    return detect.unsaid(list(words))
            self.assertEqual(after(20), "")                       # it is still reading
            self.assertIn("tell me where we are, what's finished", after(70))
            self.assertEqual(after(80), "")                       # not at every call
            self.assertEqual(after(400, ("boot", "--restore")), "")   # boot has its own line
            self.assertTrue(after(140) and after(210))
            self.assertEqual(after(900), "")                      # three times, then it is his chat's own affair
            newer = ("2026-12-22T18:30:00.000Z", "How far are we?")
            self.assertTrue(after(1900, his=(ask, newer)))
            self.assertEqual(after(2500, his=()), "")           # answered
            self.assertEqual(after(2600, his=(("2026-12-22T18:40:00.000Z", "Make the lighthouse red."),)), "")
            # what he adds meanwhile neither closes the question nor starts the count again
            asked, more = ("2026-12-22T19:00:00.000Z", "Where are we?"), ("2026-12-22T19:03:00.000Z", "hello?")
            self.assertIn("Where are we?", after(3800, his=(asked, more)))
            self.assertEqual(after(3830, his=(asked, more)), "")
            self.assertNotIn("no answer", after(3900, his=(asked, more)))   # he may have had a line

    def test_the_reminder_reaches_a_chat_behind_a_pipe_and_leaves_the_result_alone(self):
        with tempfile.TemporaryDirectory() as t:
            chat = Path(t) / "chat.jsonl"
            chat.write_text(json.dumps({"type": "user", "timestamp": "2026-12-22T18:00:00.000Z",
                                        "message": {"role": "user", "content": "First tell me where we are, then go on."}}) + "\n"
                            + json.dumps({"type": "assistant", "message": {"id": "m", "role": "assistant", "content": [{"type": "tool_use", "id": "t1", "name": "Bash", "input": {"command": "python3 /b/bin/brain route 'make the lighthouse red'"}}]}}) + "\n", encoding="utf-8")
            env = {**{k: v for k, v in os.environ.items() if k not in ("BRAIN_HANDS_OFF", "CLAUDE_CODE_SESSION_ID")}, "BRAIN_SESSION_ID": "asked",
                   "BRAIN_TRANSCRIPT": str(chat), "BRAIN_HOOK_STATE": t, "BRAIN_NOW": "2026-12-22T18:05:00Z"}
            call = lambda **more: subprocess.run([sys.executable, str(c.BRAIN_ROOT / "bin" / "brain"), "route", "make the lighthouse red"],
                                                 capture_output=True, text=True, env={**env, **more}, timeout=60)
            one, two = call(), call(BRAIN_HANDS_OFF="1")
            self.assertEqual((one.returncode, one.stdout), (two.returncode, two.stdout))
            self.assertIn("First tell me where we are", one.stderr)
            self.assertEqual(two.stderr, "")
            # the same command of a helper: the chat's own last call has its result, or is the one that started the helper
            with chat.open("a", encoding="utf-8") as f:
                f.write(json.dumps({"type": "user", "message": {"role": "user", "content": [{"type": "tool_result", "tool_use_id": "t1", "content": "ok"}]}}) + "\n"
                        + json.dumps({"type": "assistant", "message": {"id": "n", "role": "assistant", "content": [{"type": "tool_use", "id": "t2", "name": "Agent", "input": {}}]}}) + "\n")
            counted = (Path(t) / "asked.unsaid").read_text()
            self.assertEqual(call(BRAIN_NOW="2026-12-22T18:20:00Z").stderr, "")
            self.assertEqual((Path(t) / "asked.unsaid").read_text(), counted)

    def test_no_blockers_and_no_next_print_no_lines(self):
        p = self.project("beta")
        lines = self.boot(p)
        self.assertEqual(lines[2], "item: none · last done: none")
        self.assertFalse(any(l.startswith(("next:", "blockers:", "notes:")) for l in lines))
        self.assertFalse(any(l.startswith("requirements:") for l in lines), lines)  # nothing to count: no line
        c.write_text(p / "NEEDS_YOU.md", "# Needs you\n\n## 1. Connect Vercel\nsteps\n")
        self.assertIn("waiting for him: 1 (1. Connect Vercel)", self.boot(p))

    def test_commits_made_after_the_state_file_are_named_so_a_stale_note_is_not_the_present(self):
        p = self.project("stale")
        self.set_state(p, item="old item", updated="2026-01-01T00:00:00Z")
        (p / "new.py").write_text("x = 1\n")
        for cmd in (["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-qm", "Add the new screen"]):
            subprocess.run(["git", "-C", str(p), *cmd], check=True, capture_output=True)
        line = [l for l in self.boot(p) if l.startswith("since that note")]
        self.assertEqual(len(line), 1)
        self.assertIn("1 commit(s): Add the new screen", line[0])

    def test_an_auxiliary_chat_gets_its_own_job_not_the_main_chats(self):
        p = self.project("many")
        self.set_state(p, item="the main chat's item")
        (p / ".brain" / "chats").mkdir()
        (p / ".brain" / "chats" / "menu.md").write_text("---\nbranch: claude/many-menu\n---\n# Menu\n")
        for cmd in (["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-qm", "brief"],
                    ["checkout", "-q", "-b", "claude/many-menu"]):
            subprocess.run(["git", "-C", str(p), *cmd], check=True, capture_output=True)
        blob = "\n".join(self.boot(p))
        self.assertIn("this is the auxiliary chat menu: its job is .brain/chats/menu.md", blob)
        self.assertNotIn("the main chat's item", blob)

    def test_an_unreadable_ledger_is_called_out_at_boot(self):
        p = self.project("gamma")
        c.write_text(p / ".brain" / "requirements.jsonl", "{broken\n")
        self.assertTrue(any(l.startswith("PROBLEM: .brain/requirements.jsonl has an unreadable line") for l in self.boot(p)))

    def test_brain_only_with_a_request_still_gets_a_size_line(self):
        with mock.patch("engine.route.classify", return_value=routed(1, "software", "software.fix")):
            lines = detect.boot_lines("fix the typo", brain_root=self.brain, project="none")
        self.assertEqual(lines[0].split(" · ")[1], "mode: brain-only")
        self.assertIn("size: 1 small task · software · software.fix · because", lines)

    def test_boot_adds_no_time_boxes_and_no_recalled_lessons(self):
        """Owner, 5 Dec: "keep going"; the audit of 22 Dec found both lines
        useless or harmful on his real messages. `brain recall` stays a command."""
        p = self.project("zeta")
        for tier in (0, 1, 2, 3):
            with mock.patch("engine.route.classify", return_value=routed(tier, "software")):
                lines = self.boot(p, "build it")
            self.assertFalse(any(l.startswith(("timebox:", "recall [")) for l in lines), lines)

    def test_the_projects_own_lessons_are_shown_whatever_field_they_were_written_in(self):
        p = self.project("less")
        c.write_text(p / ".brain" / "memory" / "lessons.jsonl", "\n".join(json.dumps(r) for r in (
            {"lesson": "Run the build before the browser checks."}, {"text": "The feed changes its name on Sundays."},
            {"text": "Retired one.", "status": "retired"})) + "\n")
        got = [l for l in self.boot(p) if l.startswith("lesson: ")]
        self.assertEqual(got, ["lesson: The feed changes its name on Sundays.", "lesson: Run the build before the browser checks."])

    def test_boot_stays_within_the_byte_budget(self):
        p = self.project("long")
        self.set_state(p, next="; ".join(f"step number {i} with some words" for i in range(80)))
        lines = self.boot(p)
        self.assertLessEqual(sum(len(l.encode()) + 1 for l in lines), detect.BOOT_LIMIT)
        self.assertGreaterEqual(len(lines), 2)

    def test_what_does_not_fit_is_counted(self):
        lines = [(0, "a" * 40), (2, "b" * 40), (1, "c" * 40), (2, "d" * 40), (0, "")]
        self.assertEqual(detect.within(lines, 164), ["a" * 40, "b" * 40, "c" * 40, "d" * 40])
        note = "2 more line(s) did not fit here: `BRAIN branches` and `BRAIN resume` have them"
        self.assertEqual(detect.within(lines, 163), ["a" * 40, "c" * 40, note])
        big = [(r, f"{i} " + "x" * 200) for i, r in enumerate((0, 1, 2, 1, 2, 3))]
        got = detect.within(big, 700)
        self.assertEqual([l[:6] for l in got], ["0 xxxx", "1 xxxx", "3 xxxx", "3 more"])
        self.assertLessEqual(sum(len(l) + 1 for l in got), 700)

    def test_model_facts_note_appears_only_when_stale(self):
        p = self.project("theta")
        self.assertFalse(any(l.startswith("note: model facts") for l in self.boot(p)))
        c.write_json(self.brain / "memory" / "models.json", {"verified_on": "2020-01-01", "recheck_days": 90, "models": {}})
        self.assertTrue(any(l.startswith("note: model facts were verified") for l in self.boot(p)))
        c.write_json(self.brain / "memory" / "models.json", {"verified_on": c.today(), "recheck_days": 90, "models": {}})
        self.assertFalse(any(l.startswith("note: model facts") for l in self.boot(p)))

    def test_choose_mode_names_the_others_and_unmanaged_repo_is_a_folder_line(self):
        a, b = self.project("one"), self.project("two")
        self.set_state(a, updated="2026-01-01T00:00:00Z")
        self.set_state(b, updated="2026-06-01T00:00:00Z")
        os.environ["BRAIN_PROJECT"] = ""
        d = detect.detect(self.brain)
        self.assertEqual(d["mode"], "choose")
        self.assertEqual(d["project"], str(b))
        self.assertEqual(d["others"], ["one"])
        lines = detect.boot_lines(None, brain_root=self.brain)
        self.assertIn("also attached: one (using the most recently active)", lines)
        loose = git_repo(self.ws / "loose")
        (loose / "f.txt").write_text("x")
        self.assertIn("project folder: loose", detect.boot_lines(None, brain_root=self.brain, project=str(loose)))

    def test_unmanaged_and_empty_projects_get_their_mode_help(self):
        loose = git_repo(self.ws / "old")
        (loose / "f.txt").write_text("x")
        lines = detect.boot_lines(None, brain_root=self.brain, project=str(loose))
        self.assertEqual(lines[0], "brain: Claude-Brain · mode: adopt · " + detect.MODE_HELP["adopt"])
        fresh = git_repo(self.ws / "fresh")
        lines = detect.boot_lines(None, brain_root=self.brain, project=str(fresh))
        self.assertIn("mode: bootstrap · empty project", lines[0])


class RadarDuePins(Base):
    def stamp(self, when):
        c.write_json(self.brain / radar.CHECKS_FILE, {"src": {"last_checked": when}})

    def test_due_when_nothing_was_checked_or_the_stamp_is_old_or_unreadable(self):
        self.assertIs(detect.radar_due(self.brain), True)
        now = dt.datetime.now(dt.timezone.utc)
        self.stamp((now - dt.timedelta(hours=2)).isoformat())
        self.assertIs(detect.radar_due(self.brain), False)
        self.stamp((now - dt.timedelta(hours=25)).isoformat())
        self.assertIs(detect.radar_due(self.brain), True)
        self.stamp("not-a-date")
        self.assertIs(detect.radar_due(self.brain), True)
        self.stamp("")
        self.assertIs(detect.radar_due(self.brain), True)

    def test_radar_runs_at_boot_only_when_asked_for(self):
        for val, want in (("", False), ("0", False), ("1", True), (" TRUE ", True), ("yes", True), ("on", True), ("no", False)):
            with mock.patch.dict(os.environ, {"BRAIN_RADAR": val}):
                self.assertIs(detect.radar_at_boot(), want, val)

    def test_news_lines_are_clipped_and_capped_when_the_radar_is_on(self):
        with mock.patch.dict(os.environ, {"BRAIN_RADAR": "1"}), \
                mock.patch("engine.radar.due_lines", return_value=["n" * 400]) as due:
            lines = detect.session_start_lines(self.brain, None)
        news = [l for l in lines if l.startswith("news: ")]
        self.assertEqual(len(news), 1)
        self.assertEqual(len(news[0]), 220)
        self.assertEqual(due.call_args.kwargs["max_lines"], 2)
        with mock.patch.dict(os.environ, {"BRAIN_RADAR": ""}), mock.patch("engine.radar.due_lines", return_value=["x"]) as due:
            self.assertEqual([l for l in detect.session_start_lines(self.brain, None) if l.startswith("news")], [])
        due.assert_not_called()


class BrainWorkPins(Base):
    def test_open_tickets_and_handover(self):
        c.write_json(self.brain / "docs" / "plan" / "tickets.json", {"tickets": [
            {"id": "T1", "status": "done", "title": "a"},
            {"id": "T2", "status": "open", "title": "blocked", "deps": ["T3"]},
            {"id": "T3", "status": "open", "title": "ready one", "deps": ["T1"]}, "junk"]})
        self.assertEqual(detect.brain_work_lines(self.brain), ["brain work: 2 open ticket(s) in docs/plan/tickets.json · next: T3 ready one"])
        c.write_text(self.brain / "docs" / "NEXT_SESSION.md", "hi")
        out = detect.brain_work_lines(self.brain)
        self.assertEqual(len(out), 2)
        self.assertTrue(out[1].startswith("handover: read docs/NEXT_SESSION.md first"))
        c.write_json(self.brain / "docs" / "plan" / "tickets.json", {"tickets": [{"id": "T1", "status": "done"}]})
        self.assertEqual(detect.brain_work_lines(self.brain), ["to change the brain itself: read docs/NEXT_SESSION.md"])


class CommandPins(Base):
    def test_detect_and_boot_exit_zero_and_print(self):
        p = self.project("cmd")
        code, out = run(detect.cmd_detect, name=None, project=str(p), json=False)
        self.assertEqual(code, 0)
        self.assertEqual(out.splitlines()[0], "mode: work · project: cmd")
        self.assertEqual(out.splitlines()[1], "  cmd: managed")
        code, out = run(detect.cmd_detect, name=None, project=str(p), json=True)
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["mode"], "work")
        code, out = run(detect.cmd_boot, request=None, name=None, project=str(p))
        self.assertEqual(code, 0)
        self.assertIn("mode: work", out.splitlines()[0])

    def test_pointed_project_order_and_none_markers(self):
        p = self.project("pt")
        self.assertIsNone(detect.pointed_project(self.brain, "none"))
        self.assertIsNone(detect.pointed_project(self.brain, "-"))
        self.assertEqual(detect.pointed_project(self.brain, str(p)), p.resolve())
        with mock.patch.dict(os.environ, {"BRAIN_PROJECT": str(p)}):
            self.assertEqual(detect.pointed_project(self.brain), p.resolve())
            self.assertIsNone(detect.pointed_project(self.brain, "none"))
        cwd = os.getcwd()
        try:
            os.chdir(p)
            self.assertEqual(detect.pointed_project(self.brain), p.resolve())
            os.chdir(self.brain)
            self.assertIsNone(detect.pointed_project(self.brain))
        finally:
            os.chdir(cwd)

    def test_named_project_picks_the_match_among_several(self):
        self.project("apple-app")
        self.project("banana-app")
        os.environ["BRAIN_PROJECT"] = ""
        d = detect.detect(self.brain, named="Banana")
        self.assertEqual(d["mode"], "work")
        self.assertTrue(d["project"].endswith("banana-app"))
        self.assertEqual(detect.detect(self.brain, named="app")["mode"], "choose")


if __name__ == "__main__":
    unittest.main()
