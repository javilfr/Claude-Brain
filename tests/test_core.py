"""Tests for the contract, state, requirements ledger, gates, detection and budgets.

Every test works in a temporary directory; nothing touches the real brain's
learned zone or any real project.
"""
import argparse
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from engine import budget, common as c, contract, detect, gate, items, req, state  # noqa: E402


def sh(cwd, *args):
    return subprocess.run(args, cwd=str(cwd), capture_output=True, text=True)


def git_repo(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    sh(path, "git", "init", "-q", "-b", "work")
    sh(path, "git", "config", "user.email", "t@example.invalid")
    sh(path, "git", "config", "user.name", "t")
    sh(path, "git", "config", "commit.gpgsign", "false")
    return path


def commit_all(path: Path, msg="c"):
    sh(path, "git", "add", "-A")
    sh(path, "git", "commit", "-q", "-m", msg)


class Base(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.ws = Path(self._tmp.name)
        # A stand-in brain folder: detection only needs its location and model facts.
        self.brain = self.ws / "Claude-Brain"
        (self.brain / "memory").mkdir(parents=True)
        c.write_json(self.brain / "memory" / "models.json", {"verified_on": c.today(), "recheck_days": 90, "models": {}})
        self._env = dict(os.environ)
        for k in ("BRAIN_PROJECT", "CLAUDE_CODE_SESSION_ID", "BRAIN_SESSION_ID"):  # a chat's id is part of new requirement ids
            os.environ.pop(k, None)

    def tearDown(self):
        os.environ.clear()
        os.environ.update(self._env)
        self._tmp.cleanup()

    def project(self, name="proj", family="software") -> Path:
        p = git_repo(self.ws / name)
        (p / "README.md").write_text("# x\n")
        contract.init(p, name.title(), family)
        return p


class ContractTests(Base):
    def test_init_for_each_family_validates(self):
        for fam in contract.FAMILIES:
            p = self.project(f"p-{fam}", fam)
            self.assertEqual(contract.validate(p), [], fam)
            self.assertEqual(c.load_manifest(p)["family"], fam)

    def test_init_twice_changes_nothing(self):
        p = self.project()
        before = {f: f.read_bytes() for f in p.rglob("*") if f.is_file() and ".git" not in f.parts}
        self.assertEqual(contract.init(p, "Other Title", "data"), [])
        after = {f: f.read_bytes() for f in p.rglob("*") if f.is_file() and ".git" not in f.parts}
        self.assertEqual(before, after)

    def test_stub_is_small_and_points_to_brain(self):
        p = self.project()
        text = (p / "CLAUDE.md").read_text()
        self.assertLessEqual(len(text.encode()), contract.STUB_LIMIT)
        self.assertIn("bin/brain", text)
        self.assertIn("**Neither**: work from `.brain/STATE.md`", text)
        self.assertIn("you are an auxiliary chat", text)

    def test_adopt_keeps_existing_files_and_claude_md(self):
        p = git_repo(self.ws / "legacy")
        (p / "CLAUDE.md").write_text("# Old handbook\nkeep me\n")
        (p / "package.json").write_text(json.dumps({"scripts": {"lint": "x", "test": "y", "build": "z", "dev": "d"}}))
        (p / "src").mkdir()
        (p / "src" / "a.ts").write_text("export const a = 1\n")
        before = {str(f.relative_to(p)): f.read_bytes() for f in p.rglob("*") if f.is_file() and ".git" not in f.parts}
        s, made = contract.adopt(p)
        self.assertEqual(s["family"], "software")
        for rel, data in before.items():  # the owner's files, CLAUDE.md included, are never rewritten
            self.assertEqual((p / rel).read_bytes(), data, rel)
        new = {str(f.relative_to(p)) for f in p.rglob("*") if f.is_file() and ".git" not in f.parts} - set(before)
        self.assertTrue(all(n.startswith(".brain/") or n in ("NEEDS_YOU.md", "STATUS.md", ".claude/CLAUDE.md") for n in new), new)
        self.assertIn("the brain's way apply", (p / ".claude" / "CLAUDE.md").read_text())
        m = c.load_manifest(p)
        self.assertEqual(m["commands"]["check_full"], "npm run test && npm run build")
        self.assertEqual(contract.validate(p), [])
        # Adopting again adds no second pointer block and changes nothing.
        snap = {f: f.read_bytes() for f in p.rglob("*") if f.is_file() and ".git" not in f.parts}
        contract.adopt(p)
        self.assertEqual({f: f.read_bytes() for f in p.rglob("*") if f.is_file() and ".git" not in f.parts}, snap)
        self.assertEqual((p / ".claude" / "CLAUDE.md").read_text().count(contract.BEGIN), 1)

    def test_adopt_with_both_claude_files_of_the_owner_adds_neither(self):
        p = git_repo(self.ws / "both")
        (p / "CLAUDE.md").write_text("# Mine\n")
        (p / ".claude").mkdir()
        (p / ".claude" / "CLAUDE.md").write_text("# Also mine\n")
        contract.adopt(p)
        self.assertEqual(((p / "CLAUDE.md").read_text(), (p / ".claude" / "CLAUDE.md").read_text()), ("# Mine\n", "# Also mine\n"))
        self.assertEqual(contract.validate(p), [])

    def test_init_gives_a_new_project_its_progress_file(self):
        p = self.project("p-progress")
        self.assertEqual((p / ".brain" / "PROGRESS.md").read_text(), "# Progress\n")

    def test_adopt_flags_a_large_old_handbook_once(self):
        p = git_repo(self.ws / "heavy")
        (p / "CLAUDE.md").write_text("# Handbook\n" + "rule text\n" * 2000)
        contract.adopt(p)
        contract.adopt(p)
        needs = (p / "NEEDS_YOU.md").read_text()
        self.assertEqual(needs.count("Slim the old handbook"), 1)
        self.assertIn("rule text", (p / "CLAUDE.md").read_text())  # nothing moved or deleted

    def test_migration_keeps_a_backup_of_the_manifest(self):
        p = self.project()
        m = c.load_manifest(p)
        m["contract"] = 0
        c.write_json(p / ".brain" / "project.json", m)
        before = (p / ".brain" / "project.json").read_text()
        mig = self.ws / "migs2"
        mig.mkdir()
        (mig / "0_to_1.py").write_text("def migrate(project):\n    return []\n")
        contract.migrate(p, migrations_dir=mig)
        self.assertEqual((p / ".brain" / "log" / "backup" / "project.v0.json").read_text(), before)

    def test_survey_writes_nothing(self):
        p = git_repo(self.ws / "legacy2")
        (p / "notes.md").write_text("x")
        contract.survey(p)
        self.assertFalse((p / ".brain").exists())

    def test_project_newer_than_brain_is_not_written(self):
        p = self.project()
        m = c.load_manifest(p)
        m["contract"] = c.CONTRACT_VERSION + 1
        c.write_json(p / ".brain" / "project.json", m)
        snapshot = (p / ".brain" / "project.json").read_bytes()
        errs = contract.validate(p)
        self.assertTrue(errs and errs[0].startswith("stale brain"))
        code, msgs = contract.migrate(p)
        self.assertEqual(code, 3)
        self.assertEqual((p / ".brain" / "project.json").read_bytes(), snapshot)
        self.assertEqual(detect.detect(self.brain)["mode"], "stale-brain")

    def test_migration_chain_runs_once_and_keeps_unknown_keys(self):
        p = self.project()
        m = c.load_manifest(p)
        m["contract"] = 0
        m["custom_key"] = {"kept": True}
        c.write_json(p / ".brain" / "project.json", m)
        mig = self.ws / "migs"
        mig.mkdir()
        (mig / "0_to_1.py").write_text(
            "from pathlib import Path\n"
            "def migrate(project):\n"
            "    f = Path(project) / '.brain' / 'marker.txt'\n"
            "    if f.exists():\n        return []\n"
            "    f.write_text('migrated')\n    return ['added marker.txt']\n")
        self.assertEqual(detect.detect(self.brain)["mode"], "migrate")
        code, msgs = contract.migrate(p, migrations_dir=mig)
        self.assertEqual(code, 0, msgs)
        self.assertEqual(c.load_manifest(p)["contract"], 1)
        self.assertEqual(c.load_manifest(p)["custom_key"], {"kept": True})
        code2, msgs2 = contract.migrate(p, migrations_dir=mig)
        self.assertEqual((code2, msgs2), (0, ["already on contract v1"]))

    def test_schema_rejects_bad_values_and_allows_unknown_keys(self):
        p = self.project()
        m = c.load_manifest(p)
        m["future_optional"] = 1
        c.write_json(p / ".brain" / "project.json", m)
        self.assertEqual(contract.validate(p), [])
        m["family"] = "cooking"
        m["release"] = {"rule": "yolo"}
        c.write_json(p / ".brain" / "project.json", m)
        errs = " ".join(contract.validate(p))
        self.assertIn("family", errs)
        self.assertIn("release.rule", errs)

    def test_manifest_secret_is_flagged(self):
        p = self.project()
        m = c.load_manifest(p)
        m["commands"]["run"] = "API_KEY=" + "sk-" + "a" * 30 + " npm start"
        c.write_json(p / ".brain" / "project.json", m)
        self.assertTrue(any("secret" in e for e in contract.validate(p)))


class DetectTests(Base):
    def test_brain_only(self):
        self.assertEqual(detect.detect(self.brain)["mode"], "brain-only")

    def test_bootstrap_adopt_work_choose(self):
        empty = git_repo(self.ws / "fresh")
        (empty / "README.md").write_text("# fresh\n")
        self.assertEqual(detect.detect(self.brain)["mode"], "bootstrap")
        (empty / "main.py").write_text("print(1)\n")
        d = detect.detect(self.brain)
        self.assertEqual(d["mode"], "adopt")
        self.assertFalse((empty / ".brain").exists())  # detection never writes
        contract.adopt(empty)
        self.assertEqual(detect.detect(self.brain)["mode"], "work")
        second = self.project("second")
        os.environ["BRAIN_NOW"] = "2030-01-01T00:00:00Z"
        state.checkpoint(second, item="later item")
        os.environ.pop("BRAIN_NOW")
        d = detect.detect(self.brain)
        self.assertEqual(d["mode"], "choose")
        self.assertEqual(Path(d["project"]).name, "second")  # most recently active
        self.assertEqual(detect.detect(self.brain, named="fresh")["mode"], "work")

    def test_a_project_named_outright_wins_over_the_folders_beside_the_brain(self):
        # Found in the CB-202 trial: boot ignored --project, BRAIN_PROJECT and
        # the current folder, which every other command honours.
        elsewhere = git_repo(self.ws / "elsewhere" / "proj")
        self.assertEqual(detect.detect(self.brain)["mode"], "brain-only")
        d = detect.detect(self.brain, explicit=str(elsewhere))
        self.assertEqual((d["mode"], Path(d["project"]).name), ("bootstrap", "proj"))
        os.environ["BRAIN_PROJECT"] = str(elsewhere)
        try:
            self.assertEqual(detect.detect(self.brain)["mode"], "bootstrap")
        finally:
            os.environ.pop("BRAIN_PROJECT")
        old = os.getcwd()
        os.chdir(elsewhere)
        try:
            self.assertEqual(detect.detect(self.brain)["mode"], "bootstrap")
        finally:
            os.chdir(old)
        os.chdir(self.brain)
        try:
            self.assertEqual(detect.detect(self.brain)["mode"], "brain-only")  # the brain is never its own project
        finally:
            os.chdir(old)

    def test_brain_project_none_means_no_project_even_beside_a_managed_one(self):
        # Final review 2026-11-11, D2: tests found the owner's real project beside the brain.
        self.project("real")
        self.assertIsNotNone(c.resolve_project(None, self.brain))
        os.environ["BRAIN_PROJECT"] = "none"
        self.assertIsNone(c.resolve_project(None, self.brain))
        self.assertEqual(detect.detect(self.brain)["mode"], "brain-only")

    def test_boot_is_short_and_shows_position(self):
        p = self.project()
        state.checkpoint(p, item="T-7 build the list view", nxt=["T-8", "T-9"], stage="build", note="x" * 5000)
        lines = detect.boot_lines(None, self.brain)
        blob = "\n".join(lines)
        self.assertLessEqual(len(blob.encode()), detect.BOOT_LIMIT)
        self.assertLessEqual(len(lines), 15)
        self.assertIn("T-7 build the list view", blob)
        self.assertIn("mode: work", blob)

    def test_broken_manifest_is_said_out_loud(self):
        p = self.project()
        (p / ".brain" / "project.json").write_text("{ not json")
        blob = "\n".join(detect.boot_lines(None, self.brain))
        self.assertIn("PROBLEM", blob)
        self.assertIn("not valid JSON", blob)

        class A:
            project = str(p)
            id = None
            all = True
        with redirect_stdout(io.StringIO()) as out:
            self.assertEqual(gate.cmd_gate(A()), 1)
        self.assertIn("not valid JSON", out.getvalue())

    def test_boot_never_exceeds_its_byte_cap_whatever_the_state_holds(self):
        p = self.project()
        state.checkpoint(p, item="i" * 400, nxt=["n" * 300, "m" * 300, "o" * 300], note="z" * 9000, blockers="b" * 500)
        (p / "NEEDS_YOU.md").write_text("# Needs you\n" + "".join(f"\n## {i}. item {'x' * 80}\n" for i in range(40)))
        blob = "\n".join(detect.boot_lines("Continue with the " + "very " * 200 + "long request", self.brain))
        self.assertLessEqual(len(blob.encode()), 3000)  # the cap itself, not the constant, so raising the constant fails here
        self.assertIn("item: iii", blob)      # over the cap, the least useful lines go; the position stays
        self.assertIn("blockers: bbb", blob)

    def test_boot_warns_about_a_second_session_and_stale_model_facts(self):
        p = self.project()
        os.environ["BRAIN_SESSION_ID"] = "session-aaaa"
        os.environ.pop("CLAUDE_CODE_SESSION_ID", None)
        state.checkpoint(p, item="x")
        os.environ["BRAIN_SESSION_ID"] = "session-bbbb"
        c.write_json(self.brain / "memory" / "models.json", {"verified_on": "2020-01-01", "recheck_days": 90})
        blob = "\n".join(detect.boot_lines(None, self.brain))
        self.assertIn("WARNING: another chat saved here", blob)
        self.assertIn("only one may merge and release", blob)
        state.checkpoint(p, item="y")
        os.environ["BRAIN_SESSION_ID"] = "session-cccc"
        state.release_lease(p)                       # not its lease: nothing changes
        self.assertIn("WARNING: another chat", "\n".join(detect.boot_lines(None, self.brain)))
        os.environ["BRAIN_SESSION_ID"] = "session-bbbb"
        state.release_lease(p)                       # handed over: the next chat hears no warning
        os.environ["BRAIN_SESSION_ID"] = "session-cccc"
        self.assertNotIn("WARNING: another chat", "\n".join(detect.boot_lines(None, self.brain)))
        self.assertIn("model facts were verified", blob)


class StateTests(Base):
    def test_checkpoint_round_trip_and_status(self):
        p = self.project()
        state.checkpoint(p, item="A", nxt=["B", "C", "D", "E", "F", "G"], stage="build", note="half done in src/x")
        state.checkpoint(p, done="A", item="B")
        st = state.read_state(p)
        self.assertEqual((st["item"], st["last_done"], st["stage"]), ("B", "A", "build"))
        self.assertEqual(len(st["next_list"]), 5)
        self.assertEqual(st["branch"], state.br.current_branch(p))  # says which branch is the main chat's
        self.assertIn("half done", st["notes"])
        self.assertEqual(c.load_manifest(p)["stage"], "intake", "a checkpoint never edits the manifest")
        text = state.write_status(p)
        self.assertLessEqual(len(text.splitlines()), 40)
        self.assertIn("Working on: B", text)

    def test_a_save_does_not_make_an_old_position_look_new(self):
        p = self.project()
        os.environ["BRAIN_NOW"] = "2026-12-04T12:00:00Z"
        state.checkpoint(p, item="Build 22: last proof", nxt=["offer Build 22"])
        os.environ["GIT_COMMITTER_DATE"] = os.environ["GIT_AUTHOR_DATE"] = "2026-12-04T11:59:00Z"
        commit_all(p, "the note")
        (p / "game.txt").write_text("24\n")
        os.environ["GIT_COMMITTER_DATE"] = os.environ["GIT_AUTHOR_DATE"] = "2026-12-05T12:00:00Z"
        commit_all(p, "Build 24 offered")
        self.assertIn("item: Build 22", state.position_lines(p)[0])        # a day old: still the present, the commits below it
        self.assertIn("Build 24 offered", state.position_lines(p)[-1])
        os.environ["BRAIN_NOW"] = "2026-12-22T12:00:00Z"
        out = io.StringIO()
        with redirect_stdout(out):
            state.cmd_checkpoint(argparse.Namespace(project=str(p), item=None, done=None, next=None, stage=None, tier=None, note=None,
                                                    blockers=None, clear_notes=False, push=False))
        self.assertIn("that position is from 4 Dec, 7:00 am and work came after it", out.getvalue())
        st = state.read_state(p)
        self.assertEqual((st["updated"], st["position"]), ("2026-12-22T12:00:00Z", "2026-12-04T12:00:00Z"))
        lines = state.position_lines(p)
        self.assertIn("since that note (18 days ago), 1 commit(s): Build 24 offered", lines[0])   # what happened comes first
        self.assertIn("old note of 4 Dec, 7:00 am: item: Build 22", lines[1])
        self.assertNotIn("next: ", "\n".join(lines), "an old plan is not the next step")
        page = (p / "STATUS.md").read_text()
        self.assertNotIn("Working on", page)
        self.assertIn("That note, 4 Dec, 7:00 am: Build 22: last proof", page)
        state.checkpoint(p, item="Build 24: waits for his word")
        self.assertIn("Working on: Build 24", state.write_status(p))

    def test_the_status_page_counts_what_passes_its_check(self):
        p = self.project()
        c.write_json(p / ".brain" / "features.json", {"features": [{"id": "F1", "description": "walks", "passes": True},
                                                                  {"id": "F2", "description": "a goal for the month", "passes": False}]})
        self.assertIn("- Requirements: 1 of 2 pass their check; open: a goal for the month\n", state.write_status(p))
        commit_all(p, "the list")
        for i in range(20):  # built, released and shown, and nobody touched the list
            (p / "app.js").write_text(f"{i}\n")
            (p / ".brain/PROGRESS.md").write_text(f"{i}\n")
            commit_all(p, f"step {i}")
        from engine import orient
        self.assertIn("1/2 pass (this list is 20 commits behind the code: run a feature's check before you build it) · next failing: F2", orient.orient_lines(p)[0][1])
        self.assertIn("open: a goal for the month. Nobody has gone through this list for 20 changes, so some of the open ones may be finished", state.write_status(p))
        c.write_json(p / ".brain" / "features.json", {"features": [{"id": "F2", "description": "a goal for the month", "passes": False}]})
        commit_all(p, "gone through")
        self.assertIn("features: 0/1 pass · next failing", orient.orient_lines(p)[0][1])

    def test_helpers_folders_are_saved_and_a_copy_of_the_brain_is_not(self):
        p, remote = self.project(), self.ws / "r.git"
        commit_all(p)
        sh(self.ws, "git", "init", "-q", "--bare", str(remote))
        sh(p, "git", "remote", "add", "origin", str(remote))
        sh(p, "git", "push", "-q", "-u", "origin", "work")
        sh(p, "git", "worktree", "add", "-q", "-b", "wt/one", str(p / ".claude" / "worktrees" / "one"))
        (p / ".claude" / "worktrees" / "one" / "part.txt").write_text("a helper's work\n")
        copy = git_repo(self.ws / "Claude-Brain-2")
        (copy / "bin").mkdir()
        (copy / "engine").mkdir()
        (copy / "bin" / "brain").write_text("")
        (copy / "engine" / "branches.py").write_text("")
        sh(copy, "git", "remote", "add", "origin", str(remote))
        notes = state.autosave(self.brain, "s-1")
        self.assertEqual([n.partition(" pushed")[0] for n in notes], ["proj: everything is committed and", "one: unsaved work"], notes)
        refs = sh(self.ws, "git", "--git-dir", str(remote), "for-each-ref", "--format=%(refname:short)").stdout.split()
        self.assertEqual(sorted(refs), ["brain/wip/s-1.one", "brain/wip/s-1.proj", "work"], "the copy of the brain is never saved")

    def test_a_planned_merge_that_is_done_by_now_says_so(self):
        # A new main chat was told to merge the old one's branch half an hour after it had merged it.
        p = self.project()
        commit_all(p)
        lead = sh(p, "git", "branch", "--show-current").stdout.strip()
        sh(p, "git", "checkout", "-q", "-b", "claude/garden-bed")
        (p / "bed.js").write_text("1\n")
        commit_all(p, "bed")
        sh(p, "git", "checkout", "-q", lead)
        state.checkpoint(p, item="round two", nxt=["merge claude/garden-bed", "release"])
        nxt = lambda: next(l for l in state.position_lines(p) if l.startswith("next: "))
        self.assertEqual(nxt(), "next: merge claude/garden-bed; release")
        sh(p, "git", "merge", "-q", "--no-edit", "claude/garden-bed")
        self.assertEqual(nxt(), "next: merge claude/garden-bed (done: that branch is in this one); release")

    def test_the_checkpoints_own_commit_does_not_make_its_position_old(self):
        p = self.project()
        os.environ["GIT_COMMITTER_DATE"] = os.environ["GIT_AUTHOR_DATE"] = "2026-12-04T11:00:00Z"
        commit_all(p)
        os.environ["BRAIN_NOW"] = "2026-12-04T12:00:00Z"
        state.checkpoint(p, item="search with filters", nxt=["merge search"])
        state.write_status(p)
        (p / "NEEDS_YOU.md").write_text("# Needs you\n\n## 1. Connect Vercel\n")
        os.environ["GIT_COMMITTER_DATE"] = os.environ["GIT_AUTHOR_DATE"] = "2026-12-04T12:01:00Z"
        commit_all(p, "chore(brain): checkpoint")
        os.environ["BRAIN_NOW"] = "2026-12-06T12:00:00Z"  # two days later, and nothing has happened
        self.assertEqual(state.since_note(p, state.read_state(p)), "")
        self.assertEqual(state.position_lines(p)[:2], ["item: search with filters · last done: none", "next: merge search"])
        self.assertIn("Working on: search with filters", state.write_status(p))
        os.environ["GIT_COMMITTER_DATE"] = os.environ["GIT_AUTHOR_DATE"] = "2026-12-04T12:00:00Z"  # committed in the second of the note
        (p / "search.js").write_text("1\n")
        commit_all(p, "search")
        os.environ["GIT_COMMITTER_DATE"] = os.environ["GIT_AUTHOR_DATE"] = "2026-12-05T12:00:00Z"
        (p / "CLAUDE.md").write_text("texts of a new version\n")
        commit_all(p, "chore(brain): the brain's texts in this project, up to date")
        self.assertEqual(state.since_note(p, state.read_state(p)), "")
        (p / "NEEDS_YOU.md").write_text("# Needs you\n\n## 1. Build 24 is ready\n")
        commit_all(p, "NEEDS_YOU: Build 24 is ready")  # written by the chat itself: news
        self.assertIn("1 commit(s): NEEDS_YOU: Build 24 is ready", state.since_note(p, state.read_state(p)))

    def test_an_old_plan_is_still_open_work(self):
        from engine import detect
        p = self.project()
        commit_all(p)
        for lines, said in ((["old note of 4 Dec: item: x · planned then: the drill screen"], []), (["NOT merged yet: claude/a, …"], []), (["item: none"], ["open work"])):
            self.assertEqual([l[:9] for l in detect.open_work_lines("Continue", lines, p)], said, lines)

    def test_the_handover_counts_the_features(self):
        p = self.project()
        (p / ".brain/features.json").write_text('[{"id": "F1", "check": "true", "passes": true}, {"id": "F2", "check": "true", "passes": false}]')
        commit_all(p)
        self.assertIn("Requirements: 1/2 done, 1 open", state.handover(p, brain_root=self.brain)[1])

    def test_open_needs_ignores_resolved_items(self):
        p = self.project()
        (p / "NEEDS_YOU.md").write_text("# Needs you\n\n## 1. Connect Vercel\nsteps\n\n## 2. Pick a colour\nRESOLVED: blue\n")
        self.assertEqual(state.open_needs(p), ["1. Connect Vercel"])

    def test_handover_reports_unpushed_and_dirty_work(self):
        p = self.project()
        commit_all(p)
        (p / "new.txt").write_text("x")
        problems, text = state.handover(p, brain_root=self.brain)
        joined = " ".join(problems)
        self.assertIn("uncommitted", joined)
        self.assertIn("Continue", text)
        self.assertTrue((p / ".brain" / "HANDOVER.md").is_file())

    def test_handover_passes_once_work_is_committed_and_stays_passing(self):
        p = self.project()
        remote = self.ws / "h-remote.git"
        sh(self.ws, "git", "init", "-q", "--bare", "-b", "main", str(remote))
        sh(p, "git", "remote", "add", "origin", str(remote))
        commit_all(p)
        sh(p, "git", "push", "-q", "-u", "origin", "work")
        for _ in range(2):  # the note it writes must not make the next run fail
            problems, _text = state.handover(p, brain_root=self.brain)
            self.assertEqual(problems, [])
        self.assertIn("Handover", sh(remote, "git", "show", "work:.brain/HANDOVER.md").stdout)


class ReqTests(Base):
    def run_cli(self, *argv):
        buf = io.StringIO()
        sys.path.insert(0, str(ROOT / "bin"))
        import importlib.machinery
        import importlib.util
        loader = importlib.machinery.SourceFileLoader("brain_cli", str(ROOT / "bin" / "brain"))
        spec = importlib.util.spec_from_loader("brain_cli", loader)
        mod = importlib.util.module_from_spec(spec)
        loader.exec_module(mod)
        with redirect_stdout(buf):
            code = mod.main(list(argv))
        return code, buf.getvalue()

    def test_verify_runs_each_check_and_marks_only_passes_done(self):
        p = self.project()
        os.environ["BRAIN_PROJECT"] = str(p)
        self.run_cli("req", "add", "--quote", "passes", "--passes-when", "exit 0", "--check", "true")
        self.run_cli("req", "add", "--quote", "fails", "--passes-when", "exit 0", "--check", "false")
        self.run_cli("req", "add", "--quote", "prose", "--passes-when", "looks right", "--check", "no-such-command-xyz")
        self.run_cli("req", "add", "--quote", "no bar", "--check", "true")
        code, out = self.run_cli("req", "verify")
        self.assertEqual(code, 1)
        rows = {r["id"]: r for r in c.read_jsonl(p / ".brain" / "requirements.jsonl")}
        self.assertEqual([rows[i]["status"] for i in ("R-001", "R-002", "R-003", "R-004")], ["done", "open", "open", "open"])
        self.assertIn("exit 0", rows["R-001"]["evidence"][0])
        self.assertIn("R-002: FAILED", out)
        self.assertIn("not a runnable command", out)
        self.assertIn("no 'passes when'", out)

    def test_check_blocks_until_every_line_has_evidence(self):
        p = self.project()
        os.environ["BRAIN_PROJECT"] = str(p)
        self.assertEqual(self.run_cli("req", "check")[0], 0)  # empty ledger is fine
        self.run_cli("req", "add", "--quote", "it must work offline", "--passes-when", "airplane-mode test passes")
        self.run_cli("req", "add", "--quote", "make it pretty")
        code, out = self.run_cli("req", "check")
        self.assertEqual(code, 1)
        self.assertIn("R-002: no 'passes when'", out)
        # done cannot be claimed without a test for it
        code, _ = self.run_cli("req", "evidence", "R-002", "looks nice", "--done")
        self.assertEqual(code, 1)
        self.run_cli("req", "evidence", "R-001", "e2e log run 14: offline spec passed", "--done")
        self.run_cli("req", "drop", "R-002", "--reason", "owner said skip")
        code, out = self.run_cli("req", "check")
        self.assertEqual(code, 0, out)
        self.assertIn("| R-001 |", (p / ".brain" / "REQUIREMENTS.md").read_text())

    def test_empty_ledger_fails_at_project_size_once_building(self):
        p = self.project()
        os.environ["BRAIN_PROJECT"] = str(p)
        state.checkpoint(p, stage="build", tier=2, item="T-1")
        code, out = self.run_cli("req", "check")
        self.assertEqual(code, 1)
        self.assertIn("ledger is empty at project size", out)

    def test_implied_lines_are_marked_as_not_the_owners_words(self):
        p = self.project()
        os.environ["BRAIN_PROJECT"] = str(p)
        self.run_cli("req", "add", "--quote", "must work on a phone", "--implied", "--assumption", "he reviews on his phone")
        self.assertTrue(req.load(p)[0]["implied"])
        self.assertIn("(implied) must work on a phone", (p / ".brain" / "REQUIREMENTS.md").read_text())

    def test_a_corrupt_ledger_line_stops_everything_and_is_never_deleted(self):
        p = self.project()
        os.environ["BRAIN_PROJECT"] = str(p)
        self.run_cli("req", "add", "--quote", "first thing", "--passes-when", "x")
        self.run_cli("req", "add", "--quote", "second thing", "--passes-when", "y")
        f = p / ".brain" / "requirements.jsonl"
        lines = f.read_text().splitlines()
        f.write_text(lines[0][: len(lines[0]) // 2] + "\n" + lines[1] + "\n")
        broken = f.read_text()
        code, out = self.run_cli("req", "check")
        self.assertEqual(code, 2)
        self.assertIn("line 1 is not valid JSON", out)
        code, _ = self.run_cli("req", "add", "--quote", "third thing")
        self.assertEqual(code, 2)
        self.assertEqual(f.read_text(), broken, "a broken ledger must never be rewritten")
        self.assertTrue(any("line 1" in e for e in contract.validate(p)))
        self.assertIn("unreadable line", "\n".join(detect.boot_lines(None, self.brain)))

    def test_same_words_are_not_added_twice(self):
        p = self.project()
        os.environ["BRAIN_PROJECT"] = str(p)
        self.run_cli("req", "add", "--quote", "one  thing")
        self.run_cli("req", "add", "--quote", "one thing")
        self.assertEqual(len(req.load(p)), 1)

    def test_done_without_evidence_is_a_problem(self):
        rows = [{"id": "R-001", "quote": "q", "passes_when": "w", "status": "done", "evidence": []}]
        self.assertTrue(any("no evidence" in x for x in req.problems(rows)))


class GateTests(Base):
    def setup_remote(self, p: Path) -> Path:
        remote = self.ws / "remote.git"
        sh(self.ws, "git", "init", "-q", "--bare", "-b", "main", str(remote))
        sh(p, "git", "remote", "add", "origin", str(remote))
        return remote

    def set_gate(self, p: Path, command: str, rule="main-on-green"):
        m = c.load_manifest(p)
        m["gates"] = [{"id": "checks", "kind": "command", "command": command}]
        m["release"] = {"rule": rule, "branch": "main", "live_url": ""}
        c.write_json(p / ".brain" / "project.json", m)

    def test_run_keeps_full_output_in_a_file_and_prints_little(self):
        p = self.project()
        r = gate.run_filtered("for i in $(seq 1 500); do echo line $i; done; echo 'Error: boom' >&2; exit 3", p, p)
        self.assertEqual(r["exit"], 3)
        self.assertLessEqual(len(r["shown"]), gate.MAX_LINES + 5)
        self.assertTrue(any("boom" in l for l in r["shown"]))
        self.assertGreater(len(Path(r["log"]).read_text().splitlines()), 500)
        ok = gate.run_filtered("seq 1 200", p, p)
        self.assertEqual((ok["exit"], len(ok["shown"])), (0, 3))
        # M6: a success shows one stream, not stdout's tail glued to stderr's
        mixed = gate.run_filtered("echo all good; echo 'FAILED (failures=1)' >&2; exit 0", p, p)
        self.assertEqual(mixed["shown"], ["all good"])
        quiet = gate.run_filtered("echo 'Ran 3 tests' >&2; echo OK >&2", p, p)
        self.assertEqual(quiet["shown"], ["Ran 3 tests", "OK"])

    def test_release_refuses_without_a_green_gate_on_this_commit(self):
        p = self.project()
        self.setup_remote(p)
        self.set_gate(p, "test -f ok.txt")
        commit_all(p)
        self.assertEqual(gate.green_at_head(p)[0], False)  # never ran
        worst, _ = gate.run_gates(p)
        self.assertNotEqual(worst, 0)
        self.assertFalse(gate.green_at_head(p)[0])  # red
        (p / "ok.txt").write_text("1")
        commit_all(p)
        worst, _ = gate.run_gates(p)
        self.assertEqual(worst, 0)
        self.assertTrue(gate.green_at_head(p)[0])
        # Committing only bookkeeping (the gate log) keeps the gate green…
        commit_all(p, "log")
        self.assertTrue(gate.green_at_head(p)[0])
        # …but changing the work makes it stale.
        (p / "feature.txt").write_text("new work")
        commit_all(p, "work")
        ok, why = gate.green_at_head(p)
        self.assertFalse(ok)
        self.assertIn("work has changed", " ".join(why))

    def test_without_a_gate_command_the_projects_own_check_is_the_gate(self):
        """Owner, 5 Dec: with no deploy gate, the project's own checks are the
        gate, so a new project (empty gate command) still merges into main."""
        p = self.project()
        remote = self.setup_remote(p)
        self.set_gate(p, "")
        commit_all(p)
        ok, why = gate.green_at_head(p)
        self.assertFalse(ok)
        self.assertIn("brain check smoke", why[0])
        from engine import orient
        (p / "ok.txt").write_text("1")
        commit_all(p, "work")
        orient.record_check(p, "smoke", "test -f ok.txt", {"exit": 0, "seconds": 0.1, "shown": []})
        self.assertEqual(gate.project_check(p), "test -f ok.txt")
        os.environ["BRAIN_PROJECT"] = str(p)

        class A:
            project = None
            push = True
            run_gates = True
            check_live = False
            live_wait = 0
            live = None
            brain = False
        with redirect_stdout(io.StringIO()) as out:
            code = gate.cmd_release(A())
        self.assertEqual(code, 0, out.getvalue())
        self.assertEqual(sh(remote, "git", "rev-parse", "main").stdout.strip(), sh(p, "git", "rev-parse", "HEAD").stdout.strip())
        rec = c.read_jsonl(gate.gates_path(p))[-1]
        self.assertEqual((rec["command"], rec["exit"], rec["source"]), ("test -f ok.txt", 0, "project check"))
        # A red project check refuses the release, as any red gate does.
        orient.record_check(p, "smoke", "test -f missing.txt", {"exit": 1, "seconds": 0.1, "shown": []})
        (p / "more.txt").write_text("2")
        commit_all(p, "more")
        with redirect_stdout(io.StringIO()) as out:
            self.assertEqual(gate.cmd_release(A()), 1)
        self.assertIn("refusing", out.getvalue())
        # The manifest's own check command wins over a recorded smoke check.
        m = c.load_manifest(p)
        m["commands"]["check_full"] = "true"
        c.write_json(p / ".brain" / "project.json", m)
        self.assertEqual(gate.project_check(p), "true")

    def test_declared_environment_failures_are_named_not_hidden(self):
        g = {"id": "full", "env_failures": [{"test": "test_sfx_licenses", "reason": "proxy refuses Xeno-canto"}]}
        out = "shard 1: FAIL test_sfx_licenses.gd test_self_test\nTESTS 3700 passed, 1 failed (in 2 shards)\n"
        j = gate.judge_env(out, 1, g)
        self.assertTrue(j["env_only"])
        self.assertEqual(j["env"], [{"test": "test_sfx_licenses", "reason": "proxy refuses Xeno-canto"}])
        # another failing test, a count that does not match, a timeout, no count: never excused
        self.assertFalse(gate.judge_env(out.replace("1 failed", "2 failed"), 1, g)["env_only"])
        self.assertFalse(gate.judge_env(out + "shard 2: FAIL test_detail.gd test_x\nTESTS 1 passed, 2 failed\n", 1, g)["env_only"])
        self.assertFalse(gate.judge_env(out, 124, g)["env_only"])
        self.assertFalse(gate.judge_env("shard 1: FAIL test_sfx_licenses.gd t\nshard 2: no TESTS line\n", 1, g)["env_only"])
        self.assertFalse(gate.judge_env(out, 1, {"id": "full"})["env_only"])
        # a name is matched whole, not as any prefix
        self.assertFalse(gate.judge_env(out.replace("test_sfx_licenses.gd", "test_sfx_licenses_more.gd"), 1, g)["env_only"])
        self.assertEqual(gate.env_declared({"id": "x", "env_failures": [{"test": "a"}]})[0], [])
        self.assertIn("reason", gate.env_declared({"id": "x", "env_failures": [{"test": "a"}]})[1])

    def test_env_only_run_is_recorded_and_still_blocks_release(self):
        p = self.project()
        m = c.load_manifest(p)
        m["gates"] = [{"id": "full", "kind": "command", "timeout": 60,
                       "command": "echo 'FAIL test_net.gd test_fetch'; echo 'TESTS 5 passed, 1 failed'; exit 1",
                       "env_failures": [{"test": "test_net", "reason": "host refused by the proxy"}]}]
        c.write_json(p / ".brain" / "project.json", m)
        commit_all(p)
        worst, results = gate.run_gates(p)
        self.assertEqual(worst, 1)
        rec = c.read_jsonl(gate.gates_path(p))[-1]
        self.assertEqual((rec["exit"], rec["env_only"]), (1, True))
        self.assertEqual(rec["env_failures"][0]["reason"], "host refused by the proxy")
        ok, why = gate.green_at_head(p)
        self.assertFalse(ok)
        self.assertIn("declared environment failures", why[0])
        from engine import ledger
        rows = ledger._gate_rows(p, rec["session"])
        self.assertEqual(rows[-1]["exit_code"], 0)  # the work's own pass, for learning

    def test_release_never_uses_a_forcing_push(self):
        """Capture every git push the release makes: no --force, no -f, no
        +refspec, no --force-with-lease, even when a fast-forward is refused."""
        p = self.project()
        self.setup_remote(p)
        self.set_gate(p, "true")
        commit_all(p)
        os.environ["BRAIN_PROJECT"] = str(p)
        seen = []
        real = gate.subprocess.run

        def spy(cmd, *a, **k):
            if isinstance(cmd, list) and "push" in cmd:
                seen.append(list(cmd))
            return real(cmd, *a, **k)

        class A:
            project = None
            push = True
            run_gates = True
            check_live = False
            live_wait = 0
            live = None
            brain = False
        gate.subprocess.run = spy
        try:
            with redirect_stdout(io.StringIO()):
                gate.cmd_release(A())
        finally:
            gate.subprocess.run = real
        self.assertTrue(seen, "release should have pushed")
        for cmd in seen:
            for arg in cmd:
                self.assertFalse(arg in ("--force", "-f") or arg.startswith("--force") or arg.startswith("+"), cmd)

    def test_changing_the_gate_command_or_project_tools_makes_a_green_gate_stale(self):
        p = self.project()
        self.setup_remote(p)
        self.set_gate(p, "true")
        commit_all(p)
        gate.run_gates(p)
        self.assertTrue(gate.green_at_head(p)[0])
        self.set_gate(p, "true # weakened")
        commit_all(p, "edit the gate")
        self.assertFalse(gate.green_at_head(p)[0])
        self.assertFalse(state.is_bookkeeping(".brain/ext/tools/check.py"))

    def test_run_output_is_capped_and_keeps_quoting(self):
        p = self.project()
        r = gate.run_filtered("for i in $(seq 1 80); do echo \"error number $i\"; done; exit 3", p, p)
        self.assertLessEqual(len(r["shown"]), 15)
        os.environ.pop("BRAIN_PROJECT", None)
        import contextlib

        class A:
            project = str(p)
            cwd = str(p)
            tail = 6
            timeout = 60
            cmd = ["--", sys.executable, "-c", "import sys; print('a  b'); sys.exit(0)"]
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = gate.cmd_run(A())
        self.assertEqual(code, 0, buf.getvalue())
        self.assertIn("a  b", buf.getvalue())
        self.assertLessEqual(len(buf.getvalue().splitlines()), 15)

    def test_run_executes_where_it_was_typed_not_in_the_project(self):
        p = self.project()
        elsewhere = self.ws / "elsewhere"
        elsewhere.mkdir()
        (elsewhere / "marker.txt").write_text("here")
        old = os.getcwd()
        os.chdir(elsewhere)
        try:
            class A:
                project = None
                cwd = None
                tail = 6
                timeout = 60
                cmd = ["--", "ls"]
            buf = io.StringIO()
            with redirect_stdout(buf):
                gate.cmd_run(A())
        finally:
            os.chdir(old)
        self.assertIn("marker.txt", buf.getvalue())
        self.assertFalse((p / ".brain" / "log" / "run").exists())

    def test_release_without_push_flag_only_reports(self):
        p = self.project()
        remote = self.setup_remote(p)
        self.set_gate(p, "true")
        commit_all(p)
        os.environ["BRAIN_PROJECT"] = str(p)

        class A:
            project = None
            push = False
            run_gates = True
            check_live = False
            live_wait = 0
            live = None
            brain = False
        with redirect_stdout(io.StringIO()) as out:
            self.assertEqual(gate.cmd_release(A()), 0)
        self.assertIn("--push", out.getvalue())
        self.assertNotEqual(sh(remote, "git", "rev-parse", "--verify", "-q", "main").returncode, 0)

    def test_live_check_is_bounded_and_can_require_the_new_version(self):
        page = self.ws / "site"
        page.mkdir()
        (page / "index.html").write_text("<html>build abc1234</html>")
        url = (page / "index.html").as_uri()
        self.assertTrue(gate.check_live(url, "abc1234", wait_seconds=0)[0])
        ok, msg = gate.check_live(url, "fff9999", wait_seconds=0)
        self.assertFalse(ok)
        self.assertIn("old version", msg)
        ok, msg = gate.check_live((page / "missing.html").as_uri(), wait_seconds=0)
        self.assertFalse(ok)

    def test_no_command_gate_means_not_green(self):
        p = self.project()
        commit_all(p)
        ok, why = gate.green_at_head(p)
        self.assertFalse(ok)
        self.assertIn("nothing proves", " ".join(why))

    def test_detectors_flag_skipped_tests_and_stubs(self):
        p = self.project()
        self.setup_remote(p)
        commit_all(p)
        sh(p, "git", "push", "-q", "origin", "HEAD:main")
        sh(p, "git", "fetch", "-q", "origin")
        (p / "a.test.ts").write_text("it.skip('x', () => {})\n")
        (p / "b.py").write_text("def f():\n    raise NotImplementedError\n")
        commit_all(p, "sneaky")
        found = " ".join(gate.diff_detectors(p))
        self.assertIn("skip", found)
        self.assertIn("stubs", found)


class BudgetAndItemTests(Base):
    def test_real_brain_meets_its_budgets(self):
        errs, info = budget.check(ROOT)
        self.assertEqual(errs, [])
        self.assertLessEqual(info["claude_md_bytes"], budget.LIMITS["claude_md"])
        self.assertLessEqual(info["always_loaded_tokens"] - info["rules_tokens"], 3200)  # a rule he adds must not turn this red
        self.assertGreater(info["rules_bytes"], 0)

    def test_budget_flags_long_descriptions_missing_models_and_volatile_text(self):
        b = self.brain
        (b / "contract" / "template").mkdir(parents=True)
        (b / "contract" / "template" / "CLAUDE.stub.md").write_text("stub")
        (b / "CLAUDE.md").write_text("# x\nlast updated 2026-01-01\n")
        (b / ".claude" / "agents").mkdir(parents=True)
        (b / ".claude" / "agents" / "a.md").write_text("---\nname: a\ndescription: " + "d" * 400 + "\n---\nbody\n")
        (b / ".claude" / "skills" / "s").mkdir(parents=True)
        (b / ".claude" / "skills" / "s" / "SKILL.md").write_text("---\nname: s\ndescription: ok\nmodel: opus\n---\nbody\n")
        errs = " | ".join(budget.check(b)[0])
        for needle in ("volatile", "description is 400", "'model' must be set", "must not set 'model'"):
            self.assertIn(needle, errs)

    def test_real_item_files_are_valid_and_have_no_project_names(self):
        files = items.brain_item_files(ROOT)
        self.assertEqual(items.check_files(files), [])

    def test_item_rules(self):
        good = {"id": "rule-x1", "type": "rule", "scope": "global", "text": "Do the thing because reasons.", "trust": "seed",
                "provenance": "docs/research/03", "created": "2026-11-10"}
        self.assertEqual(items.validate_item(items.normalise(good)), [])
        external_rule = dict(good, trust="external")
        self.assertTrue(any("external-trust" in e for e in items.validate_item(items.normalise(external_rule))))
        too_long = dict(good, text="x" * 401)
        self.assertTrue(any("limit" in e for e in items.validate_item(items.normalise(too_long))))
        secret = dict(good, text="use token " + "ghp_" + "a" * 30)
        self.assertTrue(any("secret" in e for e in items.validate_item(items.normalise(secret))))
        self.assertGreater(items.confidence(dict(good, trust="owner-stated")), items.confidence(good))
        self.assertLess(items.confidence(dict(good, harmful=5)), items.confidence(good))


if __name__ == "__main__":
    unittest.main()
