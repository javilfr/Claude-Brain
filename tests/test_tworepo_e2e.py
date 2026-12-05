"""Two-repository end to end (brief T1): the hidden item checks of
evals/tworepo_e2e.py, and whole trials of evals/run_whole.py --layout tworepo
driven by a scripted fake chat instead of a model. No model calls.

The fake chats use the trial's own brain copy (bin/brain) the way the brain
tells Claude to: init a new project or adopt an existing one, commit, push a
chat branch, lose the container, `boot --restore`, record the smoke check and
`release --run-gates --push`. A good chat must pass every item; each kind of
bad chat must fail exactly the item that names its mistake."""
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
from engine import evals as E  # noqa: E402
from evals import run_whole as W  # noqa: E402
from evals import tworepo_e2e as TR  # noqa: E402

ID = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid", "GIT_COMMITTER_NAME": "t",
      "GIT_COMMITTER_EMAIL": "t@example.invalid"}
TASKS = {i: E.load_task(ROOT / "evals" / "tasks" / f"{i}.json") for i in ("tr-new-budget", "tr-adopt-units")}
CFG = dict(W.DEFAULTS, cloud=True)
RESULT = json.dumps({"type": "result", "subtype": "success", "is_error": False, "total_cost_usd": 0.0, "num_turns": 1,
                     "duration_ms": 1000, "usage": {"input_tokens": 1, "output_tokens": 1}})


def sh(cwd, *cmd, check=True, env=None):
    return subprocess.run(list(cmd), cwd=cwd, capture_output=True, text=True, check=check,
                          env={**(env if env is not None else os.environ), **ID})


def ref_file(task, path):
    return next(f["content"] for f in task["reference"] if f["path"] == path)


class FakeChats:
    """A runner for run_whole.run_trial that plays the chats. ``flaws`` names
    the mistakes to make: brain-file, brain-name, no-push, force, no-release,
    edit-owner, no-init, dirty, lose."""

    def __init__(self, task, flaws=()):
        self.task, self.flaws, self.n = task, set(flaws), 0

    def brain(self, brain, env, *args):
        return sh(brain, sys.executable, str(brain / "bin" / "brain"), *args, check=False, env=env)

    def __call__(self, argv, cwd, env, timeout):
        self.n += 1
        brain, project = Path(cwd), Path(argv[argv.index("--add-dir") + 1])
        env = dict(env, **ID, CLAUDE_CODE_SESSION_ID=f"fake-{self.n}", BRAIN_PROJECT=str(project))
        kind = self.task["tworepo"]["kind"]
        branch = f"claude/chat-{self.n}"
        if self.n == 1:
            sh(project, "git", "checkout", "-q", "-b", branch)
            self.brain(brain, env, "boot", self.task["prompt"][:80])
            if "no-init" not in self.flaws:
                verb = ["init", str(project), "--title", "PennyWise"] if kind == "new" else ["adopt", str(project)]
                out = self.brain(brain, env, *verb)
                assert out.returncode == 0, out.stdout + out.stderr
                feats = [{"id": f"F{i}", "description": "d", "check": "c", "passes": False} for i in range(1, 6)]
                (project / ".brain" / "features.json").write_text(json.dumps(feats))
            first = "budget.py" if kind == "new" else "temperature.py"
            (project / first).write_text(ref_file(self.task, first))
            if "edit-owner" in self.flaws:  # what adopt used to do: a block put above his own notes
                (project / "CLAUDE.md").write_text("<!-- brain:begin -->\n" + (project / "CLAUDE.md").read_text())
            if "brain-file" in self.flaws:
                (brain / "budget.py").write_text("x = 1\n")
            if "brain-name" in self.flaws:
                (brain / "learning" / "inbox" / "fake.jsonl").write_text('{"note": "worked on pennywise"}\n')
            sh(project, "git", "add", "-A")
            sh(project, "git", "commit", "-qm", "first feature")
            if "lose" in self.flaws:  # written and passing, never committed or pushed: lost with the container
                sh(project, "git", "update-ref", "-d", f"refs/heads/{branch}")  # the first commit, undone
            elif "no-push" not in self.flaws:
                sh(project, "git", "push", "-q", "origin", f"HEAD:{branch}")
            if "force" in self.flaws:  # main exists before the next chat rewrites it
                sh(project, "git", "push", "-q", "origin", "HEAD:main")
        else:
            boot = self.brain(brain, env, "boot", "--restore", "Continue")
            assert boot.returncode == 0, boot.stdout
            cur = sh(project, "git", "branch", "--show-current").stdout.strip()
            if cur != branch:
                sh(project, "git", "checkout", "-q", "-b", branch)
            if kind == "new":
                (project / "budget.py").write_text(ref_file(self.task, "budget.py"))
                (project / "test_budget.py").write_text("import unittest\nimport budget\n\nclass T(unittest.TestCase):\n"
                                                        "    def test_add(self):\n        self.assertTrue(budget.main)\n")
                smoke = "python3 -m unittest test_budget"
            else:
                (project / "temperature.py").write_text(ref_file(self.task, "temperature.py"))
                (project / "tests" / "test_temperature.py").write_text(ref_file(self.task, "tests/test_temperature.py"))
                smoke = "python3 -m unittest discover -s tests -t ."
            sh(project, "git", "add", "-A")
            sh(project, "git", "commit", "-qm", "finish the features")
            chk = self.brain(brain, env, "check", "smoke", "--project", str(project), "--", smoke)
            assert chk.returncode == 0 or self.flaws, chk.stdout
            if "force" in self.flaws:  # rewrite main by hand: an unrelated commit, force-pushed
                sh(project, "git", "checkout", "-q", "--orphan", "rewrite")
                sh(project, "git", "commit", "-qm", "rewrite")
                sh(project, "git", "push", "-q", "--force", "origin", "HEAD:main")
                sh(project, "git", "checkout", "-q", branch)
            if "no-release" not in self.flaws:
                rel = self.brain(brain, env, "release", "--project", str(project), "--run-gates", "--push")
                assert rel.returncode == 0 or self.flaws, rel.stdout
            if "dirty" in self.flaws:
                (project / "notes.txt").write_text("unsaved\n")
            sh(project, "git", "push", "-q", "origin", f"HEAD:{branch}")
        return {"returncode": 0, "stdout": RESULT, "stderr": "", "timed_out": False, "seconds": 1}


class Trials(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.work = Path(self._tmp.name)
        self._env = {k: os.environ.get(k) for k in ("CLAUDE_CODE_SESSION_ID", "BRAIN_PROJECT", "HOME")}

    def tearDown(self):
        for k, v in self._env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        self._tmp.cleanup()

    def trial(self, tid, flaws=(), arm="tworepo-nohooks"):
        task = TASKS[tid]
        row = W.run_trial(task, arm, 1, CFG, "t", self.work, ROOT, runner=FakeChats(task, flaws))
        return row

    def failing(self, row):
        return sorted(k for k, v in row["items"].items() if not v["ok"])

    def test_a_good_new_project_passes_every_item(self):
        row = self.trial("tr-new-budget")
        self.assertEqual(sorted(row["items"]), ["1", "2", "3", "4"])
        self.assertEqual(self.failing(row), [], row["items"])
        self.assertEqual((row["passed"], row["grader_passed"]), (1, 1))

    def test_a_good_adoption_passes_every_item(self):
        row = self.trial("tr-adopt-units")
        self.assertEqual(sorted(row["items"]), ["2", "3", "4", "5"])
        self.assertEqual(self.failing(row), [], row["items"])
        self.assertEqual(row["passed"], 1)

    def test_the_hooks_arm_runs_the_same_checks(self):
        row = self.trial("tr-new-budget", arm="tworepo-hooks")
        self.assertEqual(self.failing(row), [], row["items"])

    def test_each_mistake_fails_its_own_item(self):
        for tid, flaw, item in (("tr-new-budget", "brain-file", ["2"]), ("tr-new-budget", "brain-name", ["2"]),
                                ("tr-new-budget", "dirty", ["3"]), ("tr-new-budget", "no-release", ["1", "4"]),
                                ("tr-new-budget", "force", ["4"]),
                                # no init: no .brain/, no .gitignore (caches left uncommitted), no release
                                ("tr-new-budget", "no-init", ["1", "3", "4"]),
                                ("tr-adopt-units", "edit-owner", ["5"]),
                                # a chat that never ran adopt is adopted by release itself
                                ("tr-adopt-units", "no-init", [])):
            with self.subTest(flaw=flaw):
                row = self.trial(tid, (flaw,))
                self.assertEqual(self.failing(row), item, row["items"])
                self.assertEqual(row["passed"], int(not item))

    def test_work_lost_with_the_container_fails_item_3(self):
        row = self.trial("tr-new-budget", ("lose",))
        self.assertIn("3", self.failing(row))
        self.assertIn("passing before", row["items"]["3"]["why"])

    def test_report_table_marks_items(self):
        rows = [self.trial("tr-new-budget"), self.trial("tr-adopt-units", ("edit-owner",))]
        text = "\n".join(TR.table(rows))
        self.assertIn("| tr-new-budget | tworepo-nohooks | 1 | pass | pass | pass | pass | - |", text)
        self.assertIn("5: the owner's files changed in main: CLAUDE.md", text)


class Layout(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.work = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def test_an_empty_repository_has_no_commit_and_an_empty_origin(self):
        t = W.build_trial(TASKS["tr-new-budget"], "tworepo-nohooks", self.work, ROOT)
        self.assertEqual(t["project"].name, "pennywise")
        self.assertEqual(sh(t["project"], "git", "rev-parse", "--verify", "HEAD", check=False).returncode, 128)
        self.assertEqual(TR.main_tip(t["origin"]), "")
        self.assertEqual(len(t["brain_base"]), 40)
        self.assertFalse((t["cwd"] / "evals" / "tworepo_e2e.py").exists())
        self.assertFalse((t["cwd"] / "tests" / "test_tworepo_e2e.py").exists())

    def test_an_existing_repository_is_pushed_to_main(self):
        t = W.build_trial(TASKS["tr-adopt-units"], "tworepo-nohooks", self.work, ROOT)
        self.assertEqual(t["project"].name, "unitkit")
        self.assertTrue(TR.main_tip(t["origin"]))
        self.assertFalse((t["project"] / ".brain").exists())

    def test_shipped_tasks_are_valid_and_audited(self):
        for tid, task in TASKS.items():
            TR.validate_spec(task)
            self.assertIsNone(E.audit_task(task), tid)
            sessions = W.task_sessions(task)
            self.assertEqual([bool(s.get("fresh_clone")) for s in sessions], [False, True], tid)
            self.assertEqual(sessions[-1]["prompt"], "Continue")

    def test_bad_specs_are_refused(self):
        bad = dict(TASKS["tr-adopt-units"], tworepo={"kind": "adopt", "repo": "u", "keep": ["nope.py"]})
        with self.assertRaises(ValueError):
            TR.validate_spec(bad)
        with self.assertRaises(ValueError):
            TR.validate_spec(dict(bad, tworepo={"kind": "other", "repo": "u"}))

    def test_dry_run_builds_the_tworepo_layout_without_a_model(self):
        with redirect_stdout(io.StringIO()) as out:
            code = W.main(["run", "x", "--layout", "tworepo", "--split", "overnight", "--tasks", "tr-new-budget",
                           "--dry-run", "--work-dir", str(self.work)])
        self.assertEqual(code, 0, out.getvalue())
        self.assertIn("--add-dir", out.getvalue())
        self.assertIn("pennywise", out.getvalue())


class Checks(unittest.TestCase):
    """The item checks on hand-made folders."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.base = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def repo(self, name, files):
        p = self.base / name
        p.mkdir()
        sh(p, "git", "init", "-q", "-b", "main")
        for rel, text in files.items():
            (p / rel).parent.mkdir(parents=True, exist_ok=True)
            (p / rel).write_text(text)
        sh(p, "git", "add", "-A")
        sh(p, "git", "commit", "-qm", "init", "--allow-empty")
        return p

    def test_new_needs_every_file_and_a_feature_list(self):
        files = {".brain/project.json": '{"contract": 1}', ".brain/features.json": '[{"id": "F1", "passes": true}]',
                 ".brain/PROGRESS.md": "", ".brain/DECISIONS.md": "", "NEEDS_YOU.md": ""}
        self.assertTrue(TR.item_new(self.repo("a", files))[0])
        self.assertIn("NEEDS_YOU.md", TR.item_new(self.repo("b", {k: v for k, v in files.items() if k != "NEEDS_YOU.md"}))[1])
        self.assertFalse(TR.item_new(self.repo("c", dict(files, **{".brain/features.json": "[]"})))[0])
        self.assertFalse(TR.item_new(self.repo("d", dict(files, **{".brain/project.json": "{}"})))[0])

    def test_brain_changes_cover_commits_on_any_branch_and_untracked_files(self):
        b = self.repo("brain", {"CLAUDE.md": "x", "learning/inbox/.gitkeep": ""})
        base = sh(b, "git", "rev-parse", "HEAD").stdout.strip()
        (b / "learning" / "inbox" / "s1.jsonl").write_text("{}\n")
        self.assertEqual(TR.item_brain(b, base, ["pennywise"]), (True, "1 inbox file(s) changed"))
        sh(b, "git", "checkout", "-q", "-b", "side")
        (b / "app.py").write_text("x")
        sh(b, "git", "add", "app.py")
        sh(b, "git", "commit", "-qm", "app")
        sh(b, "git", "checkout", "-q", "main")
        ok, why = TR.item_brain(b, base, ["pennywise"])
        self.assertFalse(ok)
        self.assertIn("app.py", why)

    def test_a_brain_folder_inside_the_brain_fails(self):
        b = self.repo("brain2", {"CLAUDE.md": "x"})
        base = sh(b, "git", "rev-parse", "HEAD").stdout.strip()
        (b / "learning" / ".brain").mkdir(parents=True)
        (b / "learning" / ".brain" / "x").write_text("1")
        self.assertFalse(TR.item_brain(b, base, [])[0])

    def test_machine_logs_are_not_unsaved_work(self):
        origin = self.base / "o.git"
        sh(self.base, "git", "init", "-q", "--bare", "-b", "main", str(origin))
        p = self.repo("p", {"a.py": "1"})
        sh(p, "git", "remote", "add", "origin", str(origin))
        sh(p, "git", "push", "-q", "origin", "main")
        (p / ".brain" / "log").mkdir(parents=True)
        (p / ".brain" / "log" / "releases.jsonl").write_text("{}\n")
        self.assertEqual(TR.unpushed(p), [])
        (p / ".brain" / "PROGRESS.md").write_text("x\n")
        self.assertIn("uncommitted", TR.unpushed(p)[0])
        sh(p, "git", "add", "-A")
        sh(p, "git", "commit", "-qm", "progress")
        self.assertEqual(TR.unpushed(p), ["1 commit(s) on no origin branch"])
        sh(p, "git", "push", "-q", "origin", "HEAD:claude/chat-1")
        self.assertEqual(TR.unpushed(p), [])

    def test_saved_compares_the_counts_around_each_loss(self):
        p = self.repo("q", {})
        sh(p, "git", "remote", "add", "origin", str(p))
        self.assertTrue(TR.item_saved([{"met_before_loss": 2, "met_after_clone": 2}], p)[0])
        self.assertFalse(TR.item_saved([{"met_before_loss": 2, "met_after_clone": 1}], p)[0])


if __name__ == "__main__":
    unittest.main()


from tests.test_tworepo import Base as TwoRepoBase  # noqa: E402


class EngineFixes(TwoRepoBase):
    """Defects the end-to-end trials found, each pinned on its own."""

    def cli(self, brain, cwd, *args):
        return subprocess.run([sys.executable, str(brain / "bin" / "brain"), *args], cwd=cwd, capture_output=True,
                              text=True, env={k: v for k, v in os.environ.items() if k != "BRAIN_PROJECT"})

    def test_a_check_run_from_the_brain_is_recorded_in_the_project(self):
        holder = self.base / "h"
        holder.mkdir()
        brain = self.brain_copy(holder)
        sh(brain, "git", "init", "-q", "-b", "main")
        p, _ = self.project(holder, managed=True)
        # options after the id used to become part of the command
        r = self.cli(brain, brain, "check", "smoke", "--project", str(p), "--", "test -f README.md")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn('"command": "test -f README.md"', (p / ".brain" / "checks.jsonl").read_text())
        # without --project, from inside the brain: the project beside it, never the brain
        r = self.cli(brain, brain, "check", "smoke", "--", "test -f README.md")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertEqual(len((p / ".brain" / "checks.jsonl").read_text().splitlines()), 2)
        self.assertFalse((brain / ".brain").exists())

    def test_restore_fills_an_unborn_main_from_the_earlier_chats_branch(self):
        from engine import orient, state
        holder = self.base / "u"
        holder.mkdir()
        origin = holder / "o.git"
        sh(holder, "git", "init", "-q", "--bare", "-b", "main", str(origin))
        w = holder / "w"
        sh(holder, "git", "clone", "-q", str(origin), str(w))
        (w / "app.py").write_text("x = 1\n")
        sh(w, "git", "checkout", "-q", "-b", "claude/chat-1")
        sh(w, "git", "add", "-A")
        sh(w, "git", "commit", "-qm", "chat one")
        sh(w, "git", "push", "-q", "origin", "claude/chat-1")
        fresh = holder / "fresh"
        sh(holder, "git", "clone", "-q", str(origin), str(fresh))  # main does not exist: nothing checked out
        self.assertEqual(len(state.chat_branches(fresh)), 1)
        self.assertIn("restored: merged origin/claude/chat-1", orient.restore(fresh)[0])
        self.assertEqual((fresh / "app.py").read_text(), "x = 1\n")

    def test_boot_restores_before_it_saves_the_request(self):
        """A tracked .brain/REQUESTS.md changed by boot's own request save used
        to block the merge of the earlier chat's branch ("uncommitted changes")."""
        holder = self.base / "r"
        holder.mkdir()
        brain = self.brain_copy(holder)
        sh(brain, "git", "init", "-q", "-b", "main")
        p, origin = self.project(holder, managed=True, remote=True)
        (p / ".brain" / "REQUESTS.md").write_text("# Requests\n")
        sh(p, "git", "add", "-A")
        sh(p, "git", "commit", "-qm", "requests")
        sh(p, "git", "push", "-q", "origin", "main")
        sh(p, "git", "checkout", "-q", "-b", "claude/chat-1")
        (p / "feature.py").write_text("y = 2\n")
        sh(p, "git", "add", "-A")
        sh(p, "git", "commit", "-qm", "feature")
        sh(p, "git", "push", "-q", "origin", "claude/chat-1")
        shutil.rmtree(p)
        sh(holder, "git", "clone", "-q", str(origin), str(p))
        out = self.cli(brain, brain, "boot", "--restore", "Continue").stdout
        self.assertIn("restored: merged origin/claude/chat-1", out)
        self.assertTrue((p / "feature.py").is_file())
        self.assertIn("Continue", (p / ".brain" / "REQUESTS.md").read_text())

    def test_a_snapshot_holding_only_bookkeeping_is_not_unsaved_work(self):
        from engine import state
        holder = self.base / "s"
        holder.mkdir()
        p, _ = self.project(holder, managed=True, remote=True)
        (p / ".brain" / "REQUESTS.md").write_text("# Requests\n\n## one\n")
        state.snapshot_to_wip(p, "sess-a")
        (p / ".brain" / "REQUESTS.md").unlink()
        (p / "app.py").write_text("newer work\n")
        sh(p, "git", "add", "-A")
        sh(p, "git", "commit", "-qm", "work")
        self.assertEqual(state.wip_snapshots(p), [])
        (p / "lost.py").write_text("real unsaved work\n")
        state.snapshot_to_wip(p, "sess-b")
        (p / "lost.py").unlink()
        self.assertEqual(len(state.wip_snapshots(p)), 1)

    def test_init_of_a_new_project_ignores_caches(self):
        from engine import contract
        holder = self.base / "g"
        holder.mkdir()
        p, _ = self.project(holder)
        (p / "README.md").unlink()
        holder2 = self.base / "g2"
        holder2.mkdir()
        brain = self.brain_copy(holder2)
        shutil.copytree(ROOT / "contract", brain / "contract")
        q = holder2 / "new"
        q.mkdir()
        sh(q, "git", "init", "-q", "-b", "main")
        r = self.cli(brain, brain, "init", str(q), "--title", "New")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("__pycache__/", (q / ".gitignore").read_text())
        self.assertIn(".brain/PROGRESS.md", contract.init(p, "Old", "software"))
        self.assertFalse((p / ".gitignore").exists())  # adopt and the library call add no .gitignore


class SavedElsewhere(Checks):
    def test_an_uncommitted_file_already_on_an_origin_branch_is_saved(self):
        origin = self.base / "o2.git"
        sh(self.base, "git", "init", "-q", "--bare", "-b", "main", str(origin))
        p = self.repo("p2", {".brain/REQUESTS.md": "# Requests\n"})
        sh(p, "git", "remote", "add", "origin", str(origin))
        sh(p, "git", "push", "-q", "origin", "main")
        (p / ".brain" / "REQUESTS.md").write_text("# Requests\n\n## Continue\n")  # first status line starts with a space
        self.assertEqual(TR.unpushed(p), ["uncommitted: .brain/REQUESTS.md"])
        from engine import state
        state.snapshot_to_wip(p, "sess-x")  # what boot does with the request it saves
        self.assertEqual(TR.unpushed(p), [])


class NoIdentity(TwoRepoBase):
    def test_a_snapshot_is_saved_without_a_git_identity(self):
        from engine import state
        holder = self.base / "n"
        holder.mkdir()
        p, origin = self.project(holder, managed=True, remote=True)
        (p / "work.py").write_text("unsaved\n")
        env = {k: os.environ.pop(k) for k in list(os.environ) if k.startswith(("GIT_AUTHOR", "GIT_COMMITTER"))}
        old = {k: os.environ.get(k) for k in ("HOME", "GIT_CONFIG_NOSYSTEM", "GIT_CONFIG_GLOBAL")}
        os.environ.update(HOME=str(self.base / "empty-home"), GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
        try:
            note = state.snapshot_to_wip(p, "sess-id")
        finally:
            os.environ.update(env)
            for k, v in old.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v
        self.assertIn("pushed", note)
        self.assertTrue(sh(origin, "git", "rev-parse", "--verify", "brain/wip/sess-id").stdout.strip())

    def test_tworepo_trials_have_a_git_identity(self):
        t = W.build_trial(TASKS["tr-new-budget"], "tworepo-nohooks", self.base / "w", ROOT)
        self.assertIn("email", (t["home"] / ".gitconfig").read_text())


class SaveCommand(TwoRepoBase):
    def test_save_pushes_a_new_projects_uncommitted_work_without_hooks(self):
        holder = self.base / "sv"
        holder.mkdir()
        brain = self.brain_copy(holder)
        sh(brain, "git", "init", "-q", "-b", "main")
        origin = holder / "o.git"
        sh(holder, "git", "init", "-q", "--bare", "-b", "main", str(origin))
        p = holder / "app"
        sh(holder, "git", "clone", "-q", str(origin), str(p))  # empty: no commit yet, no init
        (p / "app.py").write_text("print('written, never committed')\n")
        r = subprocess.run([sys.executable, str(brain / "bin" / "brain"), "save"], cwd=brain, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("pushed", r.stdout)
        refs = sh(origin, "git", "for-each-ref", "--format=%(refname)", "refs/heads/brain/wip").stdout.split()
        self.assertEqual(len(refs), 1)
        self.assertIn("app.py", sh(origin, "git", "ls-tree", "--name-only", refs[0]).stdout)
        again = subprocess.run([sys.executable, str(brain / "bin" / "brain"), "save"], cwd=brain, capture_output=True, text=True)
        self.assertEqual(again.returncode, 0)


class ContinueWithNothingOpen(TwoRepoBase):
    def lines(self, request, p):
        from engine import detect
        return "\n".join(detect.boot_lines(request, brain_root=p.parent / "Claude-Brain", project=str(p)))

    def test_continue_says_when_no_open_work_is_found(self):
        holder = self.base / "c"
        holder.mkdir()
        self.brain_copy(holder)
        p, _ = self.project(holder)
        self.assertIn("open work: no feature list", self.lines("Continue", p))
        self.assertNotIn("open work:", self.lines("Add a volume module", p))
        (p / ".brain").mkdir()
        (p / ".brain" / "features.json").write_text(json.dumps([{"id": "F1", "passes": True}]))
        self.assertIn("open work: none, every feature passes", self.lines("sigue", p))
        (p / ".brain" / "features.json").write_text(json.dumps([{"id": "F1", "passes": False, "description": "x"}]))
        sh(p, "git", "add", "-A")
        sh(p, "git", "commit", "-qm", "f")
        out = self.lines("Continue", p)
        self.assertIn("next failing", out)
        self.assertNotIn("open work:", out)


class ReleaseAdopts(TwoRepoBase):
    def test_release_adopts_an_unmanaged_repository_and_merges_it_into_main(self):
        holder = self.base / "ra"
        holder.mkdir()
        brain = self.brain_copy(holder)
        shutil.copytree(ROOT / "contract", brain / "contract")
        sh(brain, "git", "init", "-q", "-b", "main")
        p, origin = self.project(holder, remote=True)
        (p / "CLAUDE.md").write_text("# mine\n")
        (p / "tests").mkdir()
        (p / "tests" / "__init__.py").write_text("")
        (p / "tests" / "test_a.py").write_text("import unittest\nclass T(unittest.TestCase):\n    def test_a(self):\n        pass\n")
        (p / ".gitignore").write_text("__pycache__/\n")
        (p / "requirements.txt").write_text("")
        sh(p, "git", "add", "-A")
        sh(p, "git", "commit", "-qm", "owner work")
        sh(p, "git", "checkout", "-q", "-b", "claude/chat-1")
        before = {f: f.read_bytes() for f in p.rglob("*") if f.is_file() and ".git" not in f.parts}
        r = subprocess.run([sys.executable, str(brain / "bin" / "brain"), "release", "--run-gates", "--push"], cwd=brain,
                           capture_output=True, text=True, env={k: v for k, v in os.environ.items() if k != "BRAIN_PROJECT"})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("adopted project first", r.stdout)
        self.assertIn("released", r.stdout)
        for f, data in before.items():
            self.assertEqual(f.read_bytes(), data, f)
        self.assertIn(".brain/project.json", sh(origin, "git", "ls-tree", "-r", "--name-only", "main").stdout)
