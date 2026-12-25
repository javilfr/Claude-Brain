"""The brain in two-repository chats (brief W11, 5 Dec 2026).

A chat with two repositories attached loads no repository's
`.claude/settings.json` hooks. These tests pin the two answers: the hooks can
be installed at user level (merge, idempotence, uninstall, and scripts that
stay silent in foreign sessions), and the must-happen steps also run without
hooks (boot saves the request and says hooks are off, boot repairs an
unclosed session, checkpoint pushes the wip snapshot, the learned zone has a
backstop)."""
import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from engine import common as c
from engine import detect, hooks, hookstate, ledger, said, state

ROOT = Path(__file__).resolve().parents[1]
ENV = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}
SCRIPTS = ("session_start.py", "save_request.py", "session_end.py", "guard_paths.py", "short_summary.py")


def sh(cwd, *cmd):
    return subprocess.run(list(cmd), cwd=cwd, capture_output=True, text=True, env=dict(os.environ, **ENV), check=True).stdout.strip()


class Base(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.base = Path(self._tmp.name)
        self._env = {k: os.environ.get(k) for k in ("BRAIN_HOOK_STATE", "CLAUDE_CODE_SESSION_ID", "BRAIN_SESSION_ID",
                                                    "BRAIN_TRANSCRIPT", "HOME", "CLAUDE_PROJECT_DIR")}
        os.environ["BRAIN_HOOK_STATE"] = str(self.base / "hookstate")
        os.environ["CLAUDE_CODE_SESSION_ID"] = "sess-test-1"
        os.environ["HOME"] = str(self.base / "home")  # no transcript of these sessions exists
        os.environ.pop("BRAIN_TRANSCRIPT", None)
        os.environ.update(ENV)

    def tearDown(self):
        for k, v in self._env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        self._tmp.cleanup()

    def brain_copy(self, holder: Path) -> Path:
        """A runnable brain checkout (hook scripts, engine, bin) inside ``holder``."""
        brain = holder / "Claude-Brain"
        (brain / ".claude").mkdir(parents=True)
        shutil.copytree(ROOT / ".claude" / "hooks", brain / ".claude" / "hooks")
        shutil.copytree(ROOT / "engine", brain / "engine", ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copytree(ROOT / "bin", brain / "bin")
        shutil.copy(ROOT / "VERSION.json", brain / "VERSION.json")
        (brain / "learning" / "inbox").mkdir(parents=True)
        return brain

    def project(self, holder: Path, name="project", managed=False, remote=False, old=False):
        p = holder / name
        p.mkdir()
        sh(p, "git", "init", "-q", "-b", "main")
        if managed:
            (p / ".brain").mkdir()
            (p / ".brain" / "project.json").write_text(json.dumps({
                "contract": 1, "project": {"id": name, "title": name, "created": "2026-12-05"}, "family": "software",
                "stage": "build", "commands": {}, "gates": [], "release": {"rule": "none"}}))
        (p / "README.md").write_text("x\n")
        sh(p, "git", "add", "-A")
        env = dict(os.environ, **ENV, **({"GIT_AUTHOR_DATE": "2020-01-01T00:00:00Z", "GIT_COMMITTER_DATE": "2020-01-01T00:00:00Z"} if old else {}))
        subprocess.run(["git", "commit", "-qm", "init"], cwd=p, check=True, capture_output=True, env=env)
        r = None
        if remote:
            r = holder / f"{name}.git"
            sh(holder, "git", "init", "-q", "--bare", "-b", "main", str(r))
            sh(p, "git", "remote", "add", "origin", str(r))
            sh(p, "git", "push", "-q", "origin", "main")
        return p, r


class Installer(Base):
    def settings(self, data):
        f = self.base / "home" / ".claude" / "settings.json"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(data))
        return f

    def test_merge_keeps_other_settings_and_hooks_and_uses_absolute_paths(self):
        f = self.settings({"theme": "dark", "permissions": {"allow": ["Bash(ls)"]},
                           "hooks": {"Stop": [{"hooks": [{"type": "command", "command": "echo mine"}]}]}})
        path, n = hooks.install(ROOT, f)
        self.assertEqual((path, n), (f, len(SCRIPTS)))
        d = json.loads(f.read_text())
        self.assertEqual(d["theme"], "dark")
        self.assertEqual(d["permissions"], {"allow": ["Bash(ls)"]})
        self.assertEqual(d["hooks"]["Stop"][0]["hooks"][0]["command"], "echo mine")
        cmds = hooks.installed(f)
        self.assertEqual(len(cmds), len(SCRIPTS))
        for script in SCRIPTS:
            self.assertTrue(any(str(ROOT / ".claude" / "hooks" / script) in x for x in cmds), script)
        self.assertEqual(d["hooks"]["PreToolUse"][0]["matcher"], "Edit|Write|MultiEdit")
        self.assertTrue(all(Path(x.split()[2]).is_absolute() for x in cmds))

    def test_install_is_idempotent_and_a_moved_brain_replaces_its_entries(self):
        f = self.settings({"hooks": {"Stop": [{"hooks": [{"type": "command", "command": "echo mine"}]}]}})
        hooks.install(ROOT, f)
        once = f.read_text()
        hooks.install(ROOT, f)
        self.assertEqual(f.read_text(), once)
        other = self.brain_copy(self.base / "elsewhere")
        hooks.install(other, f)
        cmds = hooks.installed(f)
        self.assertEqual(len(cmds), len(SCRIPTS))
        self.assertTrue(all(str(other.resolve()) in x for x in cmds))

    def test_uninstall_removes_only_its_own_entries(self):
        original = {"theme": "dark", "hooks": {"Stop": [{"hooks": [{"type": "command", "command": "echo mine"}]}]}}
        f = self.settings(original)
        hooks.install(ROOT, f)
        self.assertEqual(hooks.uninstall(f), (f, len(SCRIPTS)))
        self.assertEqual(json.loads(f.read_text()), original)
        self.assertEqual(hooks.uninstall(f), (f, 0))

    def test_missing_file_is_created_and_bad_json_is_left_untouched(self):
        f = self.base / "home" / ".claude" / "settings.json"
        hooks.install(ROOT, f)
        self.assertEqual(len(hooks.installed(f)), len(SCRIPTS))
        hooks.uninstall(f)
        self.assertEqual(json.loads(f.read_text()), {})
        f.write_text("{not json")
        with self.assertRaises(hooks.HooksError):
            hooks.install(ROOT, f)
        self.assertEqual(f.read_text(), "{not json")

    def test_cli_install_status_uninstall_and_setup_script(self):
        f = self.base / "home" / ".claude" / "settings.json"
        brain = [sys.executable, str(ROOT / "bin" / "brain")]
        env = dict(os.environ)
        out = subprocess.run(brain + ["hooks", "install", "--user"], capture_output=True, text=True, env=env)
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        self.assertIn(f"installed {len(SCRIPTS)} brain hooks", out.stdout)
        self.assertEqual(len(hooks.installed(f)), len(SCRIPTS))
        out = subprocess.run(brain + ["hooks", "uninstall", "--user"], capture_output=True, text=True, env=env)
        self.assertIn(f"removed {len(SCRIPTS)}", out.stdout)
        out = subprocess.run(brain + ["hooks", "setup-script"], capture_output=True, text=True, env=env)
        self.assertIn('python3 - "$PWD/Claude-Brain"', out.stdout)
        self.assertIn("|| true", out.stdout)

    def test_setup_script_lines_work_from_the_folder_holding_the_checkouts(self):
        holder = self.base / "checkouts"
        self.brain_copy(holder)
        script = hooks.setup_script()
        # The service keeps the result for days, so a first chat without the
        # brain must leave the same hooks; there they do nothing.
        for where in (holder, self.base / "empty"):
            where.mkdir(exist_ok=True)
            f = self.base / f"home-{where.name}" / ".claude" / "settings.json"
            if where == holder:  # the service has a hook of its own in this file
                f.parent.mkdir(parents=True)
                f.write_text(json.dumps({"hooks": {"Stop": [{"hooks": [{"type": "command", "command": "theirs"}]}]}}))
            for _ in range(2):  # a second run changes nothing
                p = subprocess.run(["bash", "-e", "-c", script], cwd=where, capture_output=True, text=True,
                                   env=dict(os.environ, HOME=str(f.parent.parent)))
                self.assertEqual((p.returncode, p.stderr), (0, ""))
            self.assertEqual(len(hooks.installed(f)), len(SCRIPTS))
        for cmd in hooks.installed(f):
            p = subprocess.run(["bash", "-c", cmd], input="{}", capture_output=True, text=True)
            self.assertEqual((p.returncode, p.stdout, p.stderr), (0, "", ""), "a missing script must not block his message")


class ForeignSessions(Base):
    def run_hook(self, brain: Path, script: str, payload: dict, project_dir: str):
        return subprocess.run([sys.executable, str(brain / ".claude" / "hooks" / script)], input=json.dumps(payload),
                              capture_output=True, text=True, timeout=60,
                              env=dict(os.environ, CLAUDE_PROJECT_DIR=project_dir))

    def test_every_hook_exits_0_silently_with_a_foreign_project_dir(self):
        holder = self.base / "checkouts"
        brain = self.brain_copy(holder)
        proj, r = self.project(holder, remote=True)
        (proj / "half.py").write_text("x = 1\n")
        foreign = self.base / "foreign"
        foreign.mkdir()
        for script in SCRIPTS:
            payload = {"session_id": "foreign-1", "cwd": str(foreign), "prompt": "hello there",
                       "tool_input": {"file_path": str(foreign / "memory" / "x.md")}, "source": "startup"}
            p = self.run_hook(brain, script, payload, str(foreign))
            self.assertEqual((p.returncode, p.stdout, p.stderr), (0, "", ""), script)
        self.assertEqual(hookstate.active("foreign-1"), [])
        self.assertFalse((proj / ".brain").exists())
        self.assertEqual(sh(r, "git", "branch", "--list", "brain/*"), "")

    def test_hooks_find_the_brain_from_their_own_path_and_act_inside_its_folder(self):
        holder = self.base / "checkouts"
        brain = self.brain_copy(holder)
        proj, r = self.project(holder, remote=True)
        p = self.run_hook(brain, "save_request.py", {"session_id": "local-1", "cwd": str(brain), "prompt": "Build me a thing"},
                          str(brain))
        self.assertEqual(p.returncode, 0)
        self.assertIn("Build me a thing", (proj / ".brain" / "REQUESTS.md").read_text())
        p = self.run_hook(brain, "save_request.py", {"session_id": "local-1", "cwd": str(brain), "prompt": "Build me a thing"},
                          str(brain))  # the same message from a second registration: saved once
        self.assertEqual((proj / ".brain" / "REQUESTS.md").read_text().count("Build me a thing"), 1)
        self.run_hook(brain, "save_request.py", {"session_id": "local-1", "cwd": str(brain), "prompt": "Check the chats again", "source": "loop_wakeup"}, str(brain))
        self.assertNotIn("Check the chats", (proj / ".brain" / "REQUESTS.md").read_text())  # a timer, not him
        self.assertEqual(self.run_hook(brain, "session_start.py", {"session_id": "local-1", "cwd": str(holder)}, str(holder)).returncode, 0)
        self.assertEqual(hookstate.active("local-1"), ["UserPromptSubmit", "SessionStart"])

    def test_hook_scripts_without_a_brain_beside_them_exit_0(self):
        lonely = self.base / "lonely" / ".claude" / "hooks"
        lonely.mkdir(parents=True)
        for script in SCRIPTS:
            shutil.copy(ROOT / ".claude" / "hooks" / script, lonely / script)
            p = subprocess.run([sys.executable, str(lonely / script)], input=json.dumps({"session_id": "x", "cwd": str(self.base)}),
                               capture_output=True, text=True, timeout=60)
            self.assertEqual((p.returncode, p.stdout), (0, ""), script)


class Restarted(Base):
    def test_a_restart_that_ended_the_hooks_is_said_until_one_runs_again_and_only_where_they_ran(self):
        with mock.patch.object(hookstate, "process", lambda: "10-500"):
            self.assertEqual(hookstate.ended("s1"), "", "no hook ever ran here")
            hookstate.mark_active("s1", "Stop")
            self.assertEqual(hookstate.ended("s1"), "")
        with mock.patch.object(hookstate, "process", lambda: "10-900"):  # the same number, another process
            for _ in range(3):  # `| head` or `| tail` may cut one off
                self.assertIn("`brain-project`", hookstate.ended("s1"))
            self.assertEqual(hookstate.ended("s1"), "", "three times at most")
            self.assertEqual(hookstate.ended("s2"), "")
            hookstate.mark_active("s1", "Stop")  # the skill was used again
            self.assertEqual(hookstate.ended("s1"), "")
        with mock.patch.object(hookstate, "process", lambda: "77-1"):
            self.assertTrue(hookstate.ended("s1"))
            hookstate.mark_active("s1", "Stop")
            self.assertEqual(hookstate.ended("s1"), "", "a hook ran again: said once was enough")
        with mock.patch.object(hookstate, "process", lambda: ""):  # run by hand, or where nobody can tell
            self.assertEqual(hookstate.ended("s1"), "")
        self.assertEqual(hookstate.active("s1"), ["Stop"])

    def test_it_knows_the_chat_it_runs_in_also_where_that_is_the_first_process(self):
        stat = lambda name, parent, start: f"9 ({name}) S {parent} " + "0 " * 17 + f"{start} 0 0"
        for first, found in (("claude", "1-4711"), ("tini", "")):
            table = {"/proc/8/stat": stat("a (b) sh", 1, 5000), "/proc/1/stat": stat(first, 0, 4711)}
            with mock.patch.object(hookstate.os, "getppid", lambda: 8), \
                    mock.patch.object(hookstate, "Path", lambda p: mock.Mock(read_text=lambda encoding: table[p])):
                self.assertEqual(hookstate.process(), found)


class BootFallbacks(Base):
    def setUp(self):
        super().setUp()
        self.holder = self.base / "checkouts"
        self.brain = self.brain_copy(self.holder)

    def test_hooks_off_line_and_request_saved_by_boot(self):
        proj, r = self.project(self.holder, managed=True, remote=True, old=True)
        lines = detect.boot_fallbacks("New project: a todo app", self.brain, "sess-boot-1")
        self.assertTrue(lines[0].startswith("hooks: off, as in every chat with two repositories."), lines[0])
        self.assertIn("bin/brain save`", lines[0])
        text = (proj / ".brain" / "REQUESTS.md").read_text()
        self.assertRegex(text, r"## \d{4}-\d\d-\d\d \d\d:\d\d UTC \(\d+:\d\d [ap]m Miami\)\n\nNew project: a todo app\n")
        self.assertIn("brain/wip/sess-boot-1", sh(r, "git", "branch", "--list", "brain/*"))
        detect.boot_fallbacks("New project: a todo app", self.brain, "sess-boot-1")  # a second boot: not saved twice
        self.assertEqual((proj / ".brain" / "REQUESTS.md").read_text().count("a todo app"), 1)

    def test_boot_saves_the_owners_own_words_from_the_transcript(self):
        proj, _ = self.project(self.holder, managed=True, old=True)
        t = self.base / "t.jsonl"
        rows = [{"type": "user", "timestamp": "2026-12-05T06:00:00Z", "message": {"role": "user", "content": "Build the full report: F1 to F11 as specified, with tests"}},
                {"type": "assistant", "message": {"role": "assistant", "content": [{"type": "text", "text": "ok"}]}},
                {"type": "user", "message": {"role": "user", "content": [{"type": "tool_result", "content": "x"}]}}]
        t.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
        os.environ["BRAIN_TRANSCRIPT"] = str(t)
        lines = detect.boot_fallbacks("Build report F1-F11", self.brain, "sess-boot-t")
        text = (proj / ".brain" / "REQUESTS.md").read_text()
        self.assertIn("Build the full report: F1 to F11 as specified, with tests", text)
        self.assertNotIn("Build report F1-F11", text)  # Claude's summary is only the fallback
        self.assertTrue(any(l.startswith("his messages saved: ") for l in lines), lines)
        state.save_request(self.brain, "Continue.", "s2", push=False)
        self.assertIn("Build the full report", said.recent(proj, 1)[0])  # "Continue." does not hide it

    def test_a_chat_cut_before_boot_is_recovered_from_its_transcript(self):
        proj, _ = self.project(self.holder, managed=True, old=True)
        folder = self.base / "transcripts"
        folder.mkdir()
        (folder / "first.jsonl").write_text(json.dumps({"type": "user", "message": {"role": "user", "content": "Build the sales report with F1 to F11"}}) + "\n")
        now = folder / "second.jsonl"
        now.write_text(json.dumps({"type": "user", "message": {"role": "user", "content": "Continue."}}) + "\n")
        os.environ["BRAIN_TRANSCRIPT"] = str(now)
        detect.boot_fallbacks(None, self.brain, "second")
        text = (proj / ".brain" / "REQUESTS.md").read_text()
        self.assertLess(text.index("Build the sales report with F1 to F11"), text.index("Continue."))
        self.assertIn("Build the sales report", said.recent(proj, 1)[0])

    def test_boot_says_hooks_on_and_leaves_the_request_to_the_hook(self):
        proj, _ = self.project(self.holder, managed=True, old=True)
        hookstate.mark_active("sess-boot-2", "SessionStart")
        hookstate.mark_active("sess-boot-2", "UserPromptSubmit")
        lines = detect.boot_fallbacks("Add dark mode", self.brain, "sess-boot-2")
        self.assertTrue(lines[0].startswith("hooks: on (SessionStart, UserPromptSubmit). "), lines[0])
        self.assertIn("bin/brain save`", lines[0])  # a cut mid-turn never reaches the Stop hook
        self.assertFalse((proj / ".brain" / "REQUESTS.md").exists())

    def test_secrets_are_stripped_and_an_old_unmanaged_repo_is_left_alone(self):
        proj, _ = self.project(self.holder, managed=True, old=True)
        other, _ = self.project(self.holder, name="someone-elses", old=True)
        detect.boot_fallbacks("use key sk-ant-abcdefghijklmnop123456 please", self.brain, "sess-boot-3")
        text = (proj / ".brain" / "REQUESTS.md").read_text()
        self.assertNotIn("abcdefghijklmnop", text)
        self.assertIn("[secret removed]", text)
        self.assertFalse((other / ".brain").exists())

    def test_cli_boot_prints_the_hooks_line(self):
        p = subprocess.run([sys.executable, str(self.brain / "bin" / "brain"), "boot", "Quick: hi"], capture_output=True, text=True,
                           env=dict(os.environ, CLAUDE_CODE_SESSION_ID="sess-boot-cli"), cwd=self.base, timeout=120)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("hooks: off, as in every chat with two repositories.", p.stdout)

    def test_unclosed_session_of_a_new_project_is_repaired_at_the_next_boot(self):
        proj, _ = self.project(self.holder)  # new: its first commit was made just now
        with mock.patch.object(detect, "_chat_start", return_value=0.0):
            detect.boot_fallbacks("Build a game", self.brain, "sess-first")
            self.assertEqual(c.read_json(proj / ".brain" / "log" / "open-session.json")["session"], "sess-first")
            lines = detect.boot_fallbacks("Continue.", self.brain, "sess-second")
        self.assertTrue(any(l.startswith("earlier session was not closed") and "sess-first" in l for l in lines), lines)
        recs = [json.loads(l) for f in (self.brain / "learning" / "inbox").glob("*.jsonl") for l in f.read_text().splitlines() if l.strip()]
        self.assertTrue(any(r.get("session") == "sess-first" and r.get("unrecorded") for r in recs))
        ledger.clear_open(proj, "sess-second")  # what close does for this session
        self.assertFalse((proj / ".brain" / "log" / "open-session.json").exists())


class EmptyProjectStaysNew(Base):
    def test_a_saved_request_does_not_turn_an_empty_project_into_an_existing_one(self):
        p = self.base / "fresh"
        (p / ".brain" / "log").mkdir(parents=True)
        (p / "README.md").write_text("x\n")
        (p / ".brain" / "REQUESTS.md").write_text("# Requests\n")
        self.assertTrue(c.is_empty_repo(p))
        (p / ".brain" / "project.json").write_text("{}")
        self.assertFalse(c.is_empty_repo(p))


class CheckpointFallbacks(Base):
    def test_checkpoint_pushes_the_wip_snapshot_without_hooks(self):
        holder = self.base / "checkouts"
        brain = self.brain_copy(holder)
        proj, r = self.project(holder, managed=True, remote=True)
        other, r2 = self.project(holder, name="newapp", remote=True)  # an unmanaged repo beside the brain
        (proj / "app.py").write_text("half done\n")
        (other / "game.js").write_text("// half\n")
        os.environ["CLAUDE_CODE_SESSION_ID"] = "sess-ckpt-1"
        args = type("A", (), {"project": str(proj), "item": "app", "done": None, "next": None, "stage": None, "tier": None,
                              "note": None, "blockers": None, "clear_notes": False, "push": False})()
        out = io.StringIO()
        with mock.patch.object(c, "BRAIN_ROOT", brain), contextlib.redirect_stdout(out):
            code = state.cmd_checkpoint(args)
        self.assertEqual(code, 0, out.getvalue())
        self.assertIn("wip: project: unsaved work pushed", out.getvalue())
        self.assertIn("brain/wip/sess-ckpt-1", sh(r, "git", "branch", "--list", "brain/*"))
        self.assertIn("brain/wip/sess-ckpt-1", sh(r2, "git", "branch", "--list", "brain/*"))
        self.assertIn("game.js", sh(r2, "git", "show", "--stat", "--format=", "brain/wip/sess-ckpt-1"))


class LearnedZoneBackstop(Base):
    def setUp(self):
        super().setUp()
        self.brain = self.brain_copy(self.base / "checkouts")
        (self.brain / "memory").mkdir()
        (self.brain / "memory" / "lessons.md").write_text("# Lessons\n")
        sh(self.brain, "git", "init", "-q", "-b", "main")
        sh(self.brain, "git", "add", "-A")
        sh(self.brain, "git", "commit", "-qm", "base")

    def lock(self, value: bool):
        v = json.loads((self.brain / "VERSION.json").read_text())
        v["learned_zone_locked"] = value
        (self.brain / "VERSION.json").write_text(json.dumps(v))

    def test_clean_learned_zone_says_nothing(self):
        self.assertEqual(state.learned_zone_hand_edits(self.brain), [])
        self.assertEqual(state.learned_zone_refusal(self.brain), "")

    def test_hand_edit_is_found_warned_while_unlocked_and_refused_once_locked(self):
        (self.brain / "memory" / "lessons.md").write_text("# Lessons\n- my own rule\n")
        (self.brain / "owner").mkdir()
        (self.brain / "owner" / "new.md").write_text("x\n")
        self.assertEqual(state.learned_zone_hand_edits(self.brain), ["memory/lessons.md", "owner/new.md"])
        self.assertTrue(state.learned_zone_refusal(self.brain).startswith("WARNING: hand edits"))
        self.lock(True)
        line = state.learned_zone_refusal(self.brain)
        self.assertTrue(line.startswith("REFUSED: hand edits"), line)
        self.assertIn("memory/lessons.md", line)

    def test_checkpoint_never_commits_the_learned_zone(self):
        (self.brain / "memory" / "lessons.md").write_text("# Lessons\n- my own rule\n")
        (self.brain / "learning" / "inbox" / "x.jsonl").write_text('{"kind": "note"}\n')
        self.assertEqual(state.push_brain_records(self.brain), "", "without a remote there is nowhere to land them")
        self.assertIn("memory/lessons.md", sh(self.brain, "git", "status", "--porcelain"))


if __name__ == "__main__":
    unittest.main()
