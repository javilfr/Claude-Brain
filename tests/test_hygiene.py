"""Session hygiene: checkpoints that reach the next session, and resume."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from engine import common as c, contract, gate, state  # noqa: E402


def sh(cwd, *args):
    return subprocess.run(args, cwd=str(cwd), capture_output=True, text=True)


class HygieneTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.ws = Path(self._tmp.name)
        self.remote = self.ws / "remote.git"
        sh(self.ws, "git", "init", "-q", "--bare", "-b", "main", str(self.remote))
        self.p = self.ws / "proj"
        self.p.mkdir()
        for cmd in (["git", "init", "-q", "-b", "work"], ["git", "config", "user.email", "t@example.invalid"],
                    ["git", "config", "user.name", "t"], ["git", "config", "commit.gpgsign", "false"],
                    ["git", "remote", "add", "origin", str(self.remote)]):
            sh(self.p, *cmd)
        (self.p / "README.md").write_text("# x\n")
        contract.init(self.p, "Proj", "software")
        sh(self.p, "git", "add", "-A")
        sh(self.p, "git", "commit", "-q", "-m", "init")
        self._env = dict(os.environ)

    def tearDown(self):
        os.environ.clear()
        os.environ.update(self._env)
        self._tmp.cleanup()

    def remote_has(self, rel: str) -> str:
        return sh(self.remote, "git", "show", f"work:{rel}").stdout

    def test_checkpoint_push_makes_state_visible_to_a_new_clone(self):
        state.checkpoint(self.p, item="T-3 list view", nxt=["T-4"])
        msg = state.push_bookkeeping(self.p)
        self.assertIn("checkpoint pushed to work", msg)
        self.assertIn("T-3 list view", self.remote_has(".brain/STATE.md"))
        clone = self.ws / "fresh"
        sh(self.ws, "git", "clone", "-q", "-b", "work", str(self.remote), str(clone))
        self.assertEqual(state.read_state(clone)["item"], "T-3 list view")

    def test_push_commits_only_bookkeeping_and_reports_other_work(self):
        (self.p / "feature.py").write_text("x = 1\n")
        state.checkpoint(self.p, item="T-5")
        msg = state.push_bookkeeping(self.p)
        self.assertIn("1 other uncommitted change(s)", msg)
        self.assertEqual(self.remote_has("feature.py"), "")
        self.assertIn("feature.py", sh(self.p, "git", "status", "--porcelain").stdout)

    def test_checkpoint_cannot_push_unreleased_work_to_the_release_branch(self):
        m = c.load_manifest(self.p)
        m["release"] = {"rule": "main-on-green", "branch": "main"}
        m["gates"] = [{"id": "checks", "kind": "command", "command": "false"}]
        c.write_json(self.p / ".brain" / "project.json", m)
        sh(self.p, "git", "add", "-A")
        sh(self.p, "git", "commit", "-q", "-m", "manifest")
        sh(self.p, "git", "push", "-q", "origin", "work:main")
        sh(self.p, "git", "checkout", "-q", "-B", "main")
        sh(self.p, "git", "fetch", "-q", "origin")
        before = sh(self.remote, "git", "rev-parse", "main").stdout.strip()
        (self.p / "app.py").write_text("broken = True\n")
        sh(self.p, "git", "add", "-A")
        sh(self.p, "git", "commit", "-q", "-m", "red work")
        state.checkpoint(self.p, done="x")
        msg = state.push_bookkeeping(self.p)
        self.assertIn("not pushed", msg)
        self.assertIn("brain release", msg)
        self.assertEqual(sh(self.remote, "git", "rev-parse", "main").stdout.strip(), before)

    def test_checkpoint_may_push_bookkeeping_only_to_the_release_branch(self):
        m = c.load_manifest(self.p)
        m["release"] = {"rule": "main-on-green", "branch": "main"}
        c.write_json(self.p / ".brain" / "project.json", m)
        sh(self.p, "git", "add", "-A")
        sh(self.p, "git", "commit", "-q", "-m", "manifest")
        sh(self.p, "git", "push", "-q", "origin", "work:main")
        sh(self.p, "git", "checkout", "-q", "-B", "main")
        sh(self.p, "git", "fetch", "-q", "origin")
        state.checkpoint(self.p, item="T-9")
        self.assertIn("checkpoint pushed to main", state.push_bookkeeping(self.p))

    def test_push_without_remote_or_repo_says_so(self):
        sh(self.p, "git", "remote", "remove", "origin")
        state.checkpoint(self.p, item="T-6")
        self.assertIn("no remote", state.push_bookkeeping(self.p))
        bare = self.ws / "plain"
        bare.mkdir()
        contract.init(bare, "Plain", "knowledge")
        self.assertIn("not a git repository", state.push_bookkeeping(bare))

    def test_resume_is_short_and_names_open_work(self):
        from engine import req
        rows = [{"id": f"R-{i:03d}", "quote": f"requirement number {i}", "passes_when": "check", "status": "open", "evidence": []} for i in range(1, 9)]
        req.save(self.p, rows)
        state.checkpoint(self.p, item="T-7 search", nxt=["T-8", "T-9"], note="half done in src/search.ts", blockers="waiting for an API key")
        (self.p / "src.ts").write_text("x")
        m = c.load_manifest(self.p)
        m["gates"] = [{"id": "checks", "kind": "command", "command": "true"}]
        c.write_json(self.p / ".brain" / "project.json", m)
        gate.run_gates(self.p)
        lines = state.resume_lines(self.p)
        blob = "\n".join(lines)
        self.assertLessEqual(len(lines), 12)
        for needle in ("T-7 search", "waiting for an API key", "half done", "open R-001", "4 more open", "src.ts", "gate checks exit 0"):
            self.assertIn(needle, blob)

    def test_checklist_lists_open_items_only(self):
        from engine import req
        req.save(self.p, [{"id": "R-001", "quote": "open one", "status": "open", "evidence": []},
                          {"id": "R-002", "quote": "finished one", "status": "done", "passes_when": "x", "evidence": ["e"]}])
        state.checkpoint(self.p, item="T-1", nxt=["T-2"])
        items = state.write_checklist(self.p)
        text = (self.p / ".brain" / "CHECKLIST.md").read_text()
        self.assertEqual(len(items), 3)
        self.assertIn("open one", text)
        self.assertNotIn("finished one", text)

    def test_checklist_stays_short_newest_first(self):
        from engine import req
        req.save(self.p, [{"id": f"R-{n:03d}", "quote": f"line {n}", "status": "open", "evidence": []}
                          for n in range(1, 41)])
        items = state.write_checklist(self.p)
        text = (self.p / ".brain" / "CHECKLIST.md").read_text()
        self.assertEqual(len(items), state.CHECKLIST_REQS + 1)
        self.assertIn("R-040", items[0])
        self.assertNotIn("R-001:", text)
        self.assertIn("and 25 older open requirement(s)", text)

    def test_brain_records_are_pushed_and_nothing_else_in_the_brain(self):
        brain = self.ws / "Claude-Brain"
        bremote = self.ws / "brain-remote.git"
        sh(self.ws, "git", "init", "-q", "--bare", "-b", "main", str(bremote))
        brain.mkdir()
        for cmd in (["git", "init", "-q", "-b", "work"], ["git", "config", "user.email", "t@example.invalid"],
                    ["git", "config", "user.name", "t"], ["git", "config", "commit.gpgsign", "false"],
                    ["git", "remote", "add", "origin", str(bremote)]):
            sh(brain, *cmd)
        (brain / "CLAUDE.md").write_text("kernel\n")
        sh(brain, "git", "add", "-A")
        sh(brain, "git", "commit", "-q", "-m", "init")
        self.assertEqual(state.push_brain_records(brain), "")  # nothing recorded yet
        (brain / "learning" / "inbox").mkdir(parents=True)
        (brain / "learning" / "inbox" / "2026-11-10-s.jsonl").write_text('{"kind": "ledger"}\n')
        (brain / "CLAUDE.md").write_text("kernel edited by hand\n")
        self.assertIn("brain records pushed to work", state.push_brain_records(brain))
        self.assertIn("ledger", sh(bremote, "git", "show", "work:learning/inbox/2026-11-10-s.jsonl").stdout)
        self.assertEqual(sh(bremote, "git", "show", "work:CLAUDE.md").stdout, "kernel\n")

    def test_boot_extras_never_break_the_start(self):
        from engine import detect
        brain = self.ws / "B2"
        (brain / "memory").mkdir(parents=True)
        (brain / "learning" / "radar").mkdir(parents=True)
        (brain / "learning" / "radar" / "state.json").write_text("{ not json")
        (brain / "memory" / "ml_config.json").write_text("[]")
        os.environ["BRAIN_NO_NETWORK"] = "1"
        self.assertIsInstance(detect.session_start_lines(brain, self.p), list)
        self.assertTrue(detect.radar_due(brain))
        from engine import radar
        radar.save_state(brain, {"a": {"last_checked": c.now_iso(), "seen": []}})  # the radar's own writer
        self.assertFalse(detect.radar_due(brain))

    def test_brain_only_boot_shows_the_brains_own_open_work(self):
        from engine import detect
        brain = self.ws / "solo" / "Claude-Brain"
        (brain / "docs" / "plan").mkdir(parents=True)
        (brain / "memory").mkdir()
        c.write_json(brain / "memory" / "models.json", {"verified_on": c.today(), "recheck_days": 90})
        c.write_json(brain / "docs" / "plan" / "tickets.json", {"tickets": [
            {"id": "A-1", "title": "finished", "status": "done"},
            {"id": "A-3", "title": "blocked one", "deps": ["A-2"], "status": "open"},
            {"id": "A-2", "title": "ready one", "deps": ["A-1"], "status": "open"}]})
        (brain / "docs" / "NEXT_SESSION.md").write_text("x")
        os.environ["BRAIN_NO_NETWORK"] = "1"
        blob = "\n".join(detect.boot_lines("Continue", brain))
        self.assertIn("mode: brain-only", blob)
        self.assertIn("2 open ticket(s)", blob)
        self.assertIn("next: A-2 ready one", blob)   # the first ticket whose dependencies are done
        self.assertIn("docs/NEXT_SESSION.md", blob)

    def test_bookkeeping_definition_is_shared_with_gates(self):
        self.assertIs(gate.is_bookkeeping, state.is_bookkeeping)
        self.assertTrue(state.is_bookkeeping(".brain/log/gates.jsonl"))
        self.assertFalse(state.is_bookkeeping("src/app.ts"))


if __name__ == "__main__":
    unittest.main()


class BareGroupTest(unittest.TestCase):
    def test_a_group_without_its_action_prints_a_short_usage(self):
        # Final review 2026-11-11, I-04: `brain eval` printed the 60-line top-level help.
        import subprocess, sys
        root = Path(__file__).resolve().parents[1]
        for argv in (["eval"], ["guard"], ["eval", "defects"]):
            r = subprocess.run([sys.executable, str(root / "bin" / "brain"), *argv], capture_output=True, text=True,
                               env={**os.environ, "BRAIN_NO_NETWORK": "1", "BRAIN_PROJECT": "none"})
            with self.subTest(argv=argv):
                self.assertEqual(r.returncode, 2)
                self.assertLessEqual(len(r.stdout.splitlines()), 15)
                self.assertIn("usage: brain " + " ".join(argv), r.stdout)
