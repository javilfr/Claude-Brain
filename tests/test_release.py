"""`brain release`: the one command that brings finished work to main.

Real repositories with a bare remote. A gate is a shell script outside the
repository that notes each run in a file, so a wasted run shows as a line too
many; to make main move in the middle of a run, the gate itself pushes from
another chat's clone."""
import argparse
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from engine import branches as br, common as c, contract, gate, orient, state
from tests.test_core import green_at_head

ROOT = Path(__file__).resolve().parents[1]


def sh(cwd, *cmd, ok=True):
    r = subprocess.run([str(x) for x in cmd], cwd=str(cwd), capture_output=True, text=True)
    if ok and r.returncode:
        raise AssertionError(f"{cmd}: {r.stdout}{r.stderr}")
    return r.stdout.strip()


class World(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.ws = Path(self._tmp.name).resolve()
        self._env = dict(os.environ)
        for k in ("BRAIN_PROJECT", "CLAUDE_CODE_SESSION_ID", "BRAIN_SESSION_ID"):
            os.environ.pop(k, None)
        for k in ("AUTHOR", "COMMITTER"):
            os.environ[f"GIT_{k}_NAME"], os.environ[f"GIT_{k}_EMAIL"] = "t", "t@example.invalid"
        self.remote = self.ws / "remote.git"
        sh(self.ws, "git", "init", "-q", "--bare", "-b", "main", self.remote)
        self.runs = self.ws / "runs.txt"
        self.script = self.ws / "gate.sh"
        self.gate_does("")

    def tearDown(self):
        os.environ.clear()
        os.environ.update(self._env)
        self._tmp.cleanup()

    def gate_does(self, body: str):
        self.script.write_text(f"echo full >> {self.runs}\n{body}\n")

    def ran(self) -> list[str]:
        return self.runs.read_text().split() if self.runs.exists() else []

    def project(self, fast=False, push=True, **gate_keys) -> Path:
        """A managed project on a chat's branch, its first state on main."""
        p = self.ws / "one"
        p.mkdir()
        sh(p, "git", "init", "-q", "-b", "main")
        (p / "a.txt").write_text("1\n2\n3\n4\n5\n6\n7\n8\n9\n")
        contract.init(p, "One", "software")
        m = c.load_manifest(p)
        m["gates"] = [{"id": "checks", "kind": "command", "command": f"sh {self.script}", **gate_keys}]
        if fast:
            m["commands"]["check_fast"] = f"echo fast >> {self.runs}"
        c.write_json(p / ".brain" / "project.json", m)
        sh(p, "git", "add", "-A")
        sh(p, "git", "commit", "-qm", "start")
        sh(p, "git", "remote", "add", "origin", self.remote)
        if push:
            sh(p, "git", "push", "-q", "origin", "main")
        sh(p, "git", "switch", "-qc", "claude/one")
        return p

    def clone(self, name="other") -> Path:
        p = self.ws / name
        sh(self.ws, "git", "clone", "-q", self.remote, p)
        sh(p, "git", "switch", "-qc", f"claude/{name}")
        return p

    def put(self, p: Path, files: dict, msg="work"):
        for f, text in files.items():
            (p / f).parent.mkdir(parents=True, exist_ok=True)
            (p / f).write_text(text)
        sh(p, "git", "add", "-A")
        sh(p, "git", "commit", "-qm", msg)

    def release(self, p, *extra, words=("--run-gates", "--push")):
        ap = argparse.ArgumentParser()
        gate.register(ap.add_subparsers())
        args = ap.parse_args(["release", *(["--project", str(p)] if p else []), *words, *extra])
        with redirect_stdout(io.StringIO()) as out:
            code = args.func(args)
        return code, out.getvalue()

    def main(self) -> str:
        return sh(self.remote, "git", "rev-parse", "-q", "--verify", "main", ok=False)

    def on_main(self, path: str) -> str:
        return sh(self.remote, "git", "show", f"main:{path}", ok=False)

    def assertReleased(self, p, code, out):
        """On main and on the chat's branch alike, with nothing left behind."""
        self.assertEqual(code, 0, out)
        self.assertIn("released", out)
        head = sh(p, "git", "rev-parse", "HEAD")
        self.assertEqual(self.main(), head, out)
        me = sh(p, "git", "branch", "--show-current")
        if me:
            self.assertEqual(sh(self.remote, "git", "rev-parse", me), head)
        self.assertEqual(sh(p, "git", "status", "--porcelain"), "")

    def assertNotReleased(self, before, code, out):
        self.assertNotEqual(code, 0, out)
        self.assertEqual(self.main(), before, out)
        self.assertNotIn("released ", out.replace("not released ", "").replace("NOT released ", ""))


class Order(World):
    def test_main_is_merged_before_the_gate_runs_and_one_push_takes_the_records_along(self):
        p, o = self.project(), self.clone()
        self.put(o, {"theirs.txt": "x\n"})
        sh(o, "git", "push", "-q", "origin", "HEAD:main")
        self.put(p, {"mine.txt": "y\n"})
        self.gate_does("test -f theirs.txt")  # red unless main is already in
        (p / ".brain" / "STATE.md").write_text((p / ".brain" / "STATE.md").read_text() + "\n")  # records are committed for the chat
        code, out = self.release(p)
        self.assertReleased(p, code, out)
        self.assertEqual(self.ran(), ["full"])
        self.assertIn('"exit": 0', self.on_main(".brain/log/gates.jsonl"))
        self.assertEqual(len(self.on_main(".brain/log/releases.jsonl").splitlines()), 1)

    def test_a_conflict_stops_before_the_gate_names_the_files_and_changes_nothing(self):
        p, o = self.project(), self.clone()
        self.put(o, {"a.txt": "theirs\n"})
        sh(o, "git", "push", "-q", "origin", "HEAD:main")
        self.put(p, {"a.txt": "mine\n"})
        head, main = sh(p, "git", "rev-parse", "HEAD"), self.main()
        code, out = self.release(p)
        self.assertNotReleased(main, code, out)
        self.assertIn("a.txt", out)
        self.assertIn("git merge origin/main", out)
        self.assertEqual(self.ran(), [])
        self.assertEqual((sh(p, "git", "rev-parse", "HEAD"), sh(p, "git", "status", "--porcelain")), (head, ""))

    def test_uncommitted_work_is_named_and_refused(self):
        p = self.project()
        (p / "half.txt").write_text("x")
        code, out = self.release(p)
        self.assertNotReleased(self.main(), code, out)
        self.assertIn("half.txt", out)

    def push_during_gate(self, o, files, times=1):
        """The gate that, while it runs, lets another chat release something."""
        lines = "".join(f"echo x$n >> {f}; " for f in files)
        self.gate_does(f"n=$(wc -l < {self.runs}); if [ $n -le {times} ]; then cd {o}; {lines} git add -A; "
                       "git commit -qm more; git push -q origin HEAD:main; fi")

    def test_main_moved_during_the_gate_so_the_gate_runs_on_both_together(self):
        p, o = self.project(fast=True), self.clone()
        self.put(p, {"mine.txt": "y\n"})
        self.push_during_gate(o, ["theirs.txt"])
        code, out = self.release(p)
        self.assertReleased(p, code, out)
        self.assertEqual(self.ran(), ["full", "full"])
        self.assertEqual(self.on_main("theirs.txt"), "x1")

    def test_two_parts_that_break_each_other_without_sharing_a_file_do_not_go_out(self):
        p, o = self.project(fast=True), self.clone()
        self.put(p, {"lib.txt": "f takes two\n"})
        self.gate_does(f"if [ $(wc -l < {self.runs}) = 1 ]; then cd {o}; echo 'calls f with one' > caller.txt; git add -A; git commit -qm c; "
                       "git push -q origin HEAD:main; else [ ! -f caller.txt ]; fi")
        code, out = self.release(p)
        self.assertEqual(code, 1, out)
        self.assertIn("refusing to release: a gate is red", out)
        self.assertEqual(sh(self.ws, "git", "--git-dir", self.remote, "ls-tree", "--name-only", "main", "lib.txt"), "")

    def test_when_main_keeps_moving_the_last_round_is_short_and_says_so(self):
        p, o = self.project(fast=True), self.clone()
        self.put(p, {"mine.txt": "y\n"})
        self.push_during_gate(o, ["theirs.txt"], times=2)
        code, out = self.release(p)
        self.assertReleased(p, code, out)
        self.assertEqual(self.ran(), ["full", "full", "fast"])
        self.assertIn("gates green before the last merge of other files, which nothing but the fast check has tested", out)

    def test_without_a_fast_check_the_last_line_does_not_claim_one(self):
        p, o = self.project(), self.clone()
        self.gate_does(f"cd {o} && date +%N > o$(date +%N).txt && git add -A && git commit -qm o && git push -q origin HEAD:main")
        self.put(p, {"mine.txt": "y\n"})
        code, out = self.release(p)
        self.assertReleased(p, code, out)
        self.assertIn("gates green before the last merge of other files, which nothing has tested together", out)
        self.assertNotIn("fast check", out)

    def test_main_moved_during_the_gate_in_a_file_changed_here_too_the_gate_runs_again(self):
        p, o = self.project(fast=True), self.clone()
        self.put(p, {"a.txt": "0\n" + (p / "a.txt").read_text()})  # the other chat adds at the end: a clean merge
        self.push_during_gate(o, ["a.txt"])
        code, out = self.release(p)
        self.assertReleased(p, code, out)
        self.assertEqual(self.ran(), ["full", "full"])

    def test_a_changed_gate_on_main_is_run_even_when_no_file_overlaps(self):
        p, o = self.project(fast=True), self.clone()
        self.put(p, {"mine.txt": "y\n"})
        m = c.load_manifest(o)
        m["gates"][0]["command"] += " # stricter"
        (self.ws / "stricter.json").write_text(json.dumps(m))
        self.gate_does(f"[ $(wc -l < {self.runs}) = 1 ] || exit 0; cd {o}; cp {self.ws}/stricter.json .brain/project.json; "
                       "git commit -qam gate; git push -q origin HEAD:main")
        code, out = self.release(p)
        self.assertReleased(p, code, out)
        self.assertEqual(self.ran(), ["full", "full"])

    def test_after_three_rounds_it_says_what_to_do(self):
        p, o = self.project(), self.clone()
        self.put(p, {"a.txt": "0\n" + (p / "a.txt").read_text()})
        self.push_during_gate(o, ["a.txt"], times=99)
        code, out = self.release(p)
        self.assertEqual(code, 1)
        self.assertEqual(self.ran(), ["full"] * 3)
        self.assertIn("not released", out)
        self.assertNotIn("0\n1", self.on_main("a.txt"))

    def test_a_push_that_lost_the_race_starts_again_and_leaves_one_release_record(self):
        p, o = self.project(), self.clone()
        self.put(p, {"mine.txt": "y\n"})
        hook = p / ".git" / "hooks" / "pre-push"  # another chat lands between the last look and the push
        hook.write_text(f"#!/bin/sh\nunset GIT_DIR GIT_WORK_TREE\n[ -f {self.ws}/once ] && exit 0\ntouch {self.ws}/once\ncd {o}\n"
                        "echo x > theirs.txt; git add -A; git commit -qm theirs; git push -q origin HEAD:main\n")
        hook.chmod(0o755)
        code, out = self.release(p)
        self.assertReleased(p, code, out)
        self.assertEqual(self.ran(), ["full", "full"])
        self.assertEqual(len(self.on_main(".brain/log/releases.jsonl").splitlines()), 1)
        self.assertEqual(self.on_main("theirs.txt"), "x")

    def test_commits_made_here_during_the_gate_are_gated_themselves(self):
        p = self.project()
        self.put(p, {"mine.txt": "y\n"})
        self.gate_does(f"[ $(wc -l < {self.runs}) = 1 ] || exit 0; echo late > late.txt; git add -A; git commit -qm late")
        code, out = self.release(p)
        self.assertReleased(p, code, out)
        self.assertEqual(self.ran(), ["full", "full"])
        self.assertEqual([r["dirty"] for r in c.read_jsonl(gate.gates_path(p))], [True, False])

    def test_two_chats_at_once_both_land_and_the_second_is_tested_with_the_first(self):
        a = self.project(fast=True)
        b = self.clone("two")
        self.put(a, {"mine.txt": "a\n"})
        self.put(b, {"other.txt": "b\n"})
        meet = self.ws / "meet"   # each gate waits until the other one runs too
        meet.mkdir()
        self.gate_does(f"touch {meet}/$$; i=0; while [ $(ls {meet} | wc -l) -lt 2 ] && [ $i -lt 200 ]; do sleep 0.05; i=$((i+1)); done")
        procs = [subprocess.Popen([sys.executable, str(ROOT / "bin" / "brain"), "release", "--project", str(p), "--run-gates", "--push"],
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) for p in (a, b)]
        outs = [x.communicate(timeout=60)[0] for x in procs]
        self.assertEqual([x.returncode for x in procs], [0, 0], outs)
        self.assertEqual((self.on_main("mine.txt"), self.on_main("other.txt")), ("a", "b"))
        self.assertEqual(self.ran(), ["full"] * 3)
        self.assertEqual(len(self.on_main(".brain/log/releases.jsonl").splitlines()), 2)


class NewRepository(World):
    def test_main_is_the_first_branch_on_the_server(self):
        """GitHub opens a repository with the first branch pushed into it, and that was the snapshot of his first message."""
        for given, stands in (("master", "main"), ("claude/given", "claude/given")):
            remote, p = self.ws / f"{given[:2]}.git", self.ws / f"{given[:2]}-work"
            sh(self.ws, "git", "init", "-q", "--bare", "-b", "main", remote)
            (remote / "hooks/post-receive").write_text("#!/bin/sh\ncat >> order.txt\n")
            (remote / "hooks/post-receive").chmod(0o755)
            sh(self.ws, "git", "init", "-q", "-b", given, p)
            sh(p, "git", "remote", "add", "origin", remote)
            (p / ".brain").mkdir()
            (p / ".brain/REQUESTS.md").write_text("his first message\n")
            br.snapshot(p, "a")
            order = [l.split()[2] for l in (remote / "order.txt").read_text().splitlines()]
            self.assertEqual((order[0], order[1].startswith("refs/heads/brain/wip/"), len(order)), ("refs/heads/main", True, 2), order)
            self.assertEqual((br.current_branch(p), sh(p, "git", "status", "--porcelain"), c.is_empty_repo(p)), (stands, "?? .brain/", True))
        contract.init(p, "One", "software", {"gates": [{"id": "checks", "kind": "command", "command": f"sh {self.script}"}]})
        self.put(p, {"index.html": "one\n"})
        self.remote = remote
        self.assertReleased(p, *self.release(p))
        self.assertIn("what is on main now is the first release: there is none before it", self.release(p, "--back", words=())[1])

    def test_commits_of_a_new_folder_reach_main_only_through_a_release(self):
        p = self.project(push=False)
        br.snapshot(p, "a")
        self.assertEqual(sh(self.remote, "git", "for-each-ref", "refs/heads/main"), "")

    def test_a_checkout_on_main_is_told_to_leave_it(self):
        from engine import detect, state
        p = self.project()
        self.assertEqual(state.own_branch_line(p), "")
        sh(p, "git", "switch", "-q", "main")
        self.assertIn((0, state.own_branch_line(p)), detect.project_lines(p, "work", False))
        self.assertIn("only `BRAIN release` writes to main: before the first change `git switch -c claude/<short name>`", state.own_branch_line(p))
        m = c.load_manifest(p)
        m["release"]["rule"] = "none"
        c.write_json(p / ".brain/project.json", m)
        self.assertEqual(state.own_branch_line(p), "")


class Gates(World):
    def test_a_gate_that_is_green_on_this_code_is_not_run_again(self):
        p = self.project()
        self.put(p, {"mine.txt": "y\n"})
        gate.run_gates(p)
        self.assertEqual(self.ran(), ["full"])
        (p / "STATUS.md").write_text("later\n")  # records may change
        sh(p, "git", "commit", "-qam", "records")
        sh(p, "git", "reset", "-q", "--soft", "main")  # and so may the history
        sh(p, "git", "commit", "-qm", "squashed")
        code, out = self.release(p)
        self.assertReleased(p, code, out)
        self.assertEqual(self.ran(), ["full"])
        self.assertIn("already green on this code", out)

    def test_a_gate_that_names_its_files_runs_only_when_one_of_them_or_one_that_nobody_names_has_changed(self):
        p = self.project()

        def gates(*more):
            m = c.load_manifest(p)
            m["gates"] = [{"id": i, "kind": "command", "command": f"echo {i} >> {self.runs}" + (f"; ! grep -q bad apps/{i}/*" if named else ""),
                           **({"files": named, "parallel": True} if named else {})}
                          for i, named in (("quick", None), ("birds", ["apps/birds", "packages"]), ("plants", ["./apps/plants/", "packages"]), *more)]
            c.write_json(p / ".brain" / "project.json", m)

        def ran_for(files, msg="work", **kw):
            Path(self.runs).unlink(missing_ok=True)
            self.put(p, files, msg)
            code, out = self.release(p)
            self.assertEqual(code, kw.get("code", 0), out)
            return sorted(self.ran()), out
        gates()
        self.assertEqual(ran_for({"apps/birds/a.js": "1", "apps/plants/a.js": "1", "packages/b.js": "1"})[0], ["birds", "plants", "quick"])
        ran, out = ran_for({"apps/plants/a.js": "2"})
        self.assertEqual(ran, ["plants", "quick"])
        self.assertIn("gate birds: already green on its files", out)
        self.assertEqual(ran_for({"packages/b.js": "2"})[0], ["birds", "plants", "quick"], "both look at it")
        self.assertEqual(ran_for({"apps/birdsong.js": "1"})[0], ["birds", "plants", "quick"], "a file that no gate names counts for all")
        gates(("fish", ["apps/*sh/*.js"]))
        self.assertEqual(ran_for({"apps/fish/a.js": "1"})[0], ["fish", "quick"], "a new gate beside them changes nothing for the others")
        # a red one, and only what the repair touches runs again
        ran, out = ran_for({"apps/plants/a.js": "bad", "apps/fish/a.js": "bad"}, code=1)
        self.assertEqual(ran, ["fish", "plants", "quick"])
        self.assertIn("gate plants: FAILED", out)
        self.assertIn("gate fish: FAILED", out, "both are named at once")
        self.assertEqual(ran_for({"apps/plants/a.js": "3"}, code=1)[0], ["fish", "plants", "quick"])
        self.assertEqual(ran_for({"apps/fish/a.js": "3"})[0], ["fish", "quick"])
        # run before the commit
        (p / "apps/plants/a.js").write_text("4")
        gate.run_gates(p)
        self.assertEqual(ran_for({"apps/birds/a.js": "2"})[0], ["birds", "quick"])
        # what is no list of names means: it looks at everything
        for wrong in ("apps/birds", [], [1], ["", "./"]):
            self.assertEqual(gate.places({"files": wrong}), [], wrong)

    def test_one_long_gate_for_every_change_is_named_and_a_split_one_is_not(self):
        p = self.project()
        for n, named in enumerate((None, ["mine.txt"])):
            m = c.load_manifest(p)
            m["gates"][0].update({"files": named} if named else {})
            c.write_json(p / ".brain" / "project.json", m)
            self.put(p, {"mine.txt": f"{n}\n"})
            c.append_jsonl(gate.gates_path(p), {"gate": "checks", "command": f"sh {self.script}", "exit": 0, "seconds": 900, "at": "2026-01-01T00:00:00Z"})
            code, out = self.release(p)
            self.assertReleased(p, code, out)
            (self.assertNotIn if named else self.assertIn)("takes that long for every change, however small. Split,", out)

    @unittest.skipUnless(hasattr(os, "geteuid") and os.geteuid() == 0, "only the machine's owner may put a program before the others")
    def test_a_gate_goes_before_other_work_on_the_machine_and_a_check_by_hand_does_not(self):
        p = self.project()
        m = c.load_manifest(p)
        m["gates"][0]["command"] = f"sleep .3; nice >> {self.runs}"
        c.write_json(p / ".brain" / "project.json", m)
        gate.run_gates(p)
        self.assertEqual(self.ran(), [str(os.getpriority(os.PRIO_PROCESS, 0) if gate.FIRST > 0 else gate.FIRST)])
        self.assertEqual(gate.execute("nice", p, p, 20)["shown"], [str(os.getpriority(os.PRIO_PROCESS, 0))])

    def test_a_recorded_check_with_the_gates_command_counts_only_from_the_projects_folder(self):
        p = self.project()
        self.put(p, {"mine.txt": "y\n"})
        row = {"at": c.now_iso(), "id": "smoke", "command": f"sh {self.script}", "exit": 0, "seconds": 3, "commit": sh(p, "git", "rev-parse", "HEAD"), "dirty": False}
        c.append_jsonl(p / ".brain" / "checks.jsonl", row)
        self.assertFalse(green_at_head(p)[0])  # nobody knows where that ran
        c.append_jsonl(p / ".brain" / "checks.jsonl", dict(row, cwd="."))
        self.assertTrue(green_at_head(p)[0])

    def check(self, p, *cmd, id="smoke"):
        ap = argparse.ArgumentParser()
        orient.register(ap.add_subparsers())
        args = ap.parse_args(["check", id, "--project", str(p), "--", *cmd])
        here = os.getcwd()
        os.chdir(p)
        try:
            with redirect_stdout(io.StringIO()) as out:
                args.func(args)
        finally:
            os.chdir(here)
        return out.getvalue()

    def test_a_check_before_the_commit_counts_for_exactly_the_files_it_tested(self):
        p = self.project()
        (p / "mine.txt").write_text("y\n")
        (p / "a.txt").write_text("changed\n")
        self.assertIn("commit exactly these files and it counts for that commit", self.check(p, "sh", str(self.script)))
        self.assertFalse(green_at_head(p)[0])  # not committed yet: what is committed was not tested
        self.assertIn("re-run it once", orient.check_line(p, "", c.read_jsonl(p / orient.CHECKS)))
        sh(p, "git", "add", "-A")
        sh(p, "git", "commit", "-qm", "work")
        self.assertIn("no need to re-run it", orient.check_line(p, "", c.read_jsonl(p / orient.CHECKS)))
        code, out = self.release(p)
        self.assertReleased(p, code, out)
        self.assertEqual(self.ran(), ["full"])
        # Only a part of what was tested is committed: that commit is untested.
        (p / "mine.txt").write_text("z\n")
        (p / "needed.txt").write_text("forgotten\n")
        self.check(p, "sh", str(self.script))
        sh(p, "git", "commit", "-qm", "half", "--", "mine.txt")
        ok, why = green_at_head(p)
        self.assertFalse(ok)
        self.assertIn("other files were committed afterwards", why[0])
        # Files that change while it runs belong to no version.
        self.gate_does(f"echo more >> {p}/needed.txt")
        self.assertIn("commit first to avoid that", self.check(p, "sh", str(self.script)))
        sh(p, "git", "add", "-A")
        sh(p, "git", "commit", "-qm", "all")
        self.assertFalse(green_at_head(p)[0])
        self.assertNotIn("brain-index-", " ".join(os.listdir(tempfile.gettempdir())))

    def test_a_gate_run_before_the_commit_counts_too_also_with_installed_files_beside_it(self):
        p = self.project()
        (p / "mine.txt").write_text("y\n")
        gate.run_gates(p)
        sh(p, "git", "add", "-A")
        sh(p, "git", "commit", "-qm", "work")
        self.assertTrue(green_at_head(p)[0])
        (p / ".gitignore").write_text("")
        sh(p, "git", "add", "-A")
        sh(p, "git", "commit", "-qm", "ignores nothing")
        for f in ("node_modules/x/i.js", ".env"):  # never committed, so they do not change which code this is
            (p / f).parent.mkdir(parents=True, exist_ok=True)
            (p / f).write_text("1\n")
        self.assertEqual(gate.folder_id(p), gate.work_id(p))

    def test_a_file_edited_while_the_gate_runs_stops_the_release(self):
        p = self.project()
        self.put(p, {"app.txt": "BROKEN\n"})
        self.gate_does(f"echo GOOD > {p}/app.txt; mkdir -p {p}/out; echo report > {p}/out/report.txt; grep -q GOOD {p}/app.txt")  # as if another helper did it
        code, out = self.release(p)
        self.assertNotReleased(self.main(), code, out)
        self.assertIn("refusing to release: app.txt changed or appeared while the gates ran and is not committed", out)
        self.assertNotIn("out/report.txt", out.split("refusing")[1])   # what a gate leaves behind is not an edit
        self.assertIn("until they end, change nothing in this folder", out)
        sh(p, "git", "checkout", "-q", "--", "app.txt")
        shutil.rmtree(p / "out")
        self.gate_does("")
        self.assertIn("so it proved neither version", self.release(p, words=("--push",))[1])  # that green run does not count later either
        # Files that the gate itself writes, declared as such, are no edit.
        m = c.load_manifest(p)
        m["paths"]["evidence"] = ["docs/evidence/", "shots"]
        c.write_json(p / ".brain" / "project.json", m)
        self.put(p, {"shots/a.txt": "1\n", "tsconfig.tsbuildinfo": "1\n"})
        self.gate_does(f"date +%N > {p}/shots/a.txt; date +%N > {p}/tsconfig.tsbuildinfo")
        code, out = self.release(p)
        self.assertEqual((code, self.main()), (0, sh(p, "git", "rev-parse", "HEAD")), out)
        before = len(self.ran())
        sh(p, "git", "commit", "-qam", "new pictures")
        self.assertReleased(p, *self.release(p))
        self.assertEqual(len(self.ran()), before)   # evidence needs no gate

    def test_a_check_during_which_files_were_committed_proves_nothing(self):
        p = self.project()
        self.put(p, {"app.txt": "BROKEN\n", ".brain/features.json": json.dumps([{"id": "F1", "check": "x", "passes": False}])})
        self.gate_does(f"cd {p}; echo GOOD > app.txt; git commit -qam fix")
        said = self.check(p, "sh", str(self.script), id="F1")
        self.assertIn("app.txt changed while it ran, so it proves neither version", said)
        self.assertFalse(json.loads((p / ".brain/features.json").read_text())[0]["passes"])
        self.assertIn("proves nothing: run it again", orient.check_line(p, "", c.read_jsonl(p / orient.CHECKS)))
        # Committing exactly the files under test meanwhile changes nothing about what was tested.
        (p / "app.txt").write_text("BETTER\n")
        self.gate_does(f"cd {p}; git commit -qam better")
        self.assertIn("F1 passes = true", self.check(p, "sh", str(self.script), id="F1"))
        self.assertTrue(green_at_head(p)[0])

    def test_a_red_gate_shows_why_and_a_later_look_repeats_it(self):
        p = self.project()
        self.put(p, {"mine.txt": "y\n"})
        main = self.main()
        self.gate_does("echo 'ok 1 - handles an error'; seq 1 50; echo 'not ok 2 - the total is wrong'; seq 51 99; exit 7")
        code, out = self.release(p)
        self.assertNotReleased(main, code, out)
        for word in ("exit 7", "the total is wrong", str(p / ".brain" / "log" / "run")):
            self.assertIn(word, out)
        self.assertNotIn("handles an error", out)
        log = Path(out.split("full output: ")[1].split()[0])
        self.assertIn("75", log.read_text().split())
        self.assertEqual(sh(p, "git", "status", "--porcelain"), "")
        code, out = self.release(p, words=("--push",))
        self.assertNotReleased(main, code, out)
        self.assertIn("the total is wrong", out)
        self.assertEqual(self.ran(), ["full"])

    def test_a_file_that_appears_while_the_gate_runs_stops_the_release(self):
        p = self.project()
        self.put(p, {"src/app.py": "import part\n"})
        self.gate_does(f"echo 1 > {p}/src/part.py; mkdir -p {p}/report; echo ok > {p}/report/a.html; test -f {p}/src/part.py")
        code, out = self.release(p)
        self.assertNotReleased(self.main(), code, out)
        self.assertIn("refusing to release: src/part.py changed or appeared while the gates ran and is not committed", out)
        self.assertNotIn("report", out.split("refusing")[1], "a folder of its own is what a gate leaves behind")
        shutil.rmtree(p / "report")
        (p / "src/part.py").unlink()
        self.assertIn("so it proved neither version", self.release(p, words=("--push",))[1])
        self.gate_does(f"git init -q {p}/sandbox; echo changed > {p}/src/app.py")  # a repository inside this one hid every other change
        code, out = self.release(p, words=("--run-gates", "--push"))
        self.assertNotReleased(self.main(), code, out)
        self.assertIn("src/app.py changed or appeared while the gates ran", out)

    def test_a_check_that_ran_with_another_tool_of_the_project_proves_nothing(self):
        p = self.project()
        m = c.load_manifest(p)
        m["gates"][0]["command"] = "sh .brain/ext/check.sh"
        self.put(p, {".brain/project.json": json.dumps(m), ".brain/ext/check.sh": "exit 1\n", "app.txt": "1\n"})
        (p / ".brain/ext/check.sh").write_text("exit 0\n")
        tree = gate.folder_tree(p)
        orient.record_check(p, "smoke", "sh .brain/ext/check.sh", {"exit": 0, "seconds": 1}, tree=tree, cwd=".")
        sh(p, "git", "checkout", "-q", "--", ".brain/ext/check.sh")
        code, out = self.release(p)
        self.assertNotReleased(self.main(), code, out)
        self.assertIn("a gate is red", out)

    def test_a_check_whose_output_is_shortened_by_a_pipe_still_fails(self):
        self.gate_does("echo '3 failed'; exit 1")
        red = f"sh {self.script} 2>&1 | tail -20"
        run = lambda command, **k: gate.execute(command, self.ws, None, 30, **k)["exit"]
        for command in (red, f"cd . && {red}", f"(sh {self.script} | tee log.txt)", f"FOO='a | b' sh {self.script} |\n  LC_ALL=C /usr/bin/sort", f"sh {self.script} |& cat",
                        f"sh {self.script} | head -5 && echo done", f"sh {self.script} 2>&1 | \\\n  tail -1", "yes | head -1 && false"):
            self.assertNotEqual(run(command), 0, command)
        # As before: a reader that had enough, what a search or a script decides at the end, a "|" in quotes, "||", and a count whose first part finds nothing.
        for command in ("yes | head -1", "cd . && yes | head -1", f"{sys.executable} -c 'for i in range(200000): print(i)' | head -3", "yes | grep -q y", "yes | grep -q y && echo done | cat", "false || echo 'x | tail'", "echo 'false | tail -1' > note.txt",
                        "n=$(grep -c nothing /dev/null | wc -l) && test $n -eq 1", 'test "$(grep nothing /dev/null | wc -l)" -eq 0', "false | true", "false | grep -c . | grep -q 0", r"echo a\| tail"):
            self.assertEqual(run(command), 0, command)
        self.assertEqual(run("mkdir once && yes | head -1"), 0, "not run a second time")
        self.assertEqual(run(red, proof=False), 0, "`brain run` is for looking around")
        with mock.patch.object(gate.shutil, "which", return_value=None):
            self.assertEqual(run(red), 0, "without bash as it always was")
        p = self.project()
        m = c.load_manifest(p)
        m["gates"][0]["command"] = red
        self.put(p, {".brain/project.json": json.dumps(m)})
        code, out = self.release(p)
        self.assertNotReleased(self.main(), code, out)

    @unittest.skipUnless(Path("/proc/self/environ").exists(), "needs /proc")
    def test_a_server_that_a_gate_started_apart_ends_with_the_gate(self):
        p = self.project()
        self.put(p, {"mine.txt": "y\n"})
        self.gate_does(f"setsid sleep 60 > /dev/null 2>&1 & echo $! > {self.ws}/pid; sleep 0.2")  # poker's preview servers are started like this
        mine = subprocess.Popen(["sleep", "60"], start_new_session=True)
        other = subprocess.Popen(["sleep", "60"], start_new_session=True, env={**os.environ, gate.MARK: "/9123-20261222-a"})  # a gate of another command
        self.assertEqual((gate._marked("9123-20261222-a"), gate._marked("123-20261222-a")), ([other.pid], []))
        other.kill()
        other.wait()
        try:
            self.assertReleased(p, *self.release(p))
            alive = lambda pid: Path(f"/proc/{pid}").exists() and "Z" not in Path(f"/proc/{pid}/stat").read_text().split(")")[1][:3]
            for _ in range(100):
                if not alive(int((self.ws / "pid").read_text())):
                    break
                time.sleep(0.02)
            self.assertFalse(alive(int((self.ws / "pid").read_text())))
            self.assertTrue(alive(mine.pid), "nothing else is touched")
        finally:
            mine.kill()
            mine.wait()

    def test_a_gate_over_its_own_limit_says_so_and_leaves_nothing_running(self):
        p = self.project(timeout=0.5)
        self.put(p, {"mine.txt": "y\n"})
        self.gate_does(f"(sleep 30; echo late >> {self.runs}) & echo $! > {self.ws}/pid; wait")
        start = time.time()
        code, out = self.release(p)
        self.assertLess(time.time() - start, 10)
        self.assertNotReleased(self.main(), code, out)
        self.assertIn("STOPPED by its time limit", out)
        self.assertIn('"timeout"', out)
        pid = int((self.ws / "pid").read_text())
        self.assertFalse(Path(f"/proc/{pid}").exists() and "Z" not in Path(f"/proc/{pid}/stat").read_text().split(")")[1][:3])

    def test_a_gates_limit_is_never_learned(self):
        self.assertEqual(gate.gate_limit({"id": "x"}), 3600)
        self.assertEqual(gate.gate_limit({"id": "x", "timeout": 7200}), 7200)
        p = self.project()
        self.put(p, {"mine.txt": "y\n"})
        from engine import timebox
        for _ in range(6):
            timebox.observe(timebox.store_path(p), timebox.key_for("cmd", f"sh {self.script}"), 0.01)
        with mock.patch.object(timebox, "COMMAND_FLOOR", 0.01), mock.patch.object(gate, "execute", wraps=gate.execute) as ex:
            self.assertEqual(gate.run_gates(p)[0], 0)
        self.assertEqual(ex.call_args[0][3], 3600)

    def test_a_long_gate_is_announced_and_a_second_start_reports_the_first(self):
        p = self.project()
        self.put(p, {"mine.txt": "y\n"})
        c.append_jsonl(gate.gates_path(p), {"gate": "checks", "command": f"sh {self.script}", "exit": 0, "seconds": 900, "at": "2026-01-01T00:00:00Z"})
        self.gate_does(f"[ $(wc -l < {self.runs}) = 1 ] || exit 1; {sys.executable} {ROOT}/bin/brain release --project {p} --run-gates --push > {self.ws}/second.txt; echo $? >> {self.ws}/second.txt")
        code, out = self.release(p)
        self.assertReleased(p, code, out)
        self.assertIn("start it in the background", out)
        self.assertIn("last green run took 15 min", out)
        second = (self.ws / "second.txt").read_text()
        self.assertIn("already running here: a release", second)
        self.assertIn("gate checks", second)
        self.assertEqual(second.split()[-1], "3")
        self.assertEqual(self.ran(), ["full"])


    def test_a_long_gate_says_now_and_then_that_it_still_runs(self):
        p = self.project()
        self.gate_does("sleep 0.5")
        with mock.patch.object(gate, "TICK", 0.02), mock.patch.object(gate, "PROGRESS", 0.2), redirect_stdout(io.StringIO()) as out:
            gate.run_gates(p, loud=True)
        self.assertIn(out.getvalue().count("still running after"), (1, 2), out.getvalue())

    def test_a_release_ended_from_outside_takes_its_gate_along_and_frees_the_folder(self):
        p = self.project()
        self.put(p, {"mine.txt": "y\n"})
        self.gate_does(f"echo $$ > {self.ws}/pid; sleep 60")
        proc = subprocess.Popen([sys.executable, str(ROOT / "bin" / "brain"), "release", "--project", str(p), "--run-gates", "--push"],
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        pid = self.ws / "pid"
        for _ in range(400):
            if pid.exists() and pid.read_text().strip():
                break
            time.sleep(0.02)
        proc.terminate()
        self.assertNotEqual(proc.wait(timeout=20), 0)
        with self.assertRaises(ProcessLookupError):
            os.killpg(int(pid.read_text()), 0)
        self.gate_does("")
        self.assertReleased(p, *self.release(p))


class Remote(World):
    def refuse_main(self, words):
        hook = self.remote / "hooks" / "pre-receive"
        hook.write_text(f"#!/bin/sh\nwhile read a b ref; do [ $ref = refs/heads/main ] && echo '{words}' >&2 && exit 1; done; exit 0\n")
        hook.chmod(0o755)

    def test_a_protected_main_gives_the_services_words_and_keeps_the_work_safe(self):
        p = self.project()
        self.put(p, {"mine.txt": "y\n"})
        main = self.main()
        self.refuse_main("error: GH006: Protected branch update failed for refs/heads/main.")
        code, out = self.release(p)
        self.assertNotReleased(main, code, out)
        self.assertIn("GH006: Protected branch update failed", out)
        self.assertIn("Settings, Rules", out)
        self.assertEqual(sh(self.remote, "git", "show", "claude/one:mine.txt"), "y")
        self.assertEqual(sh(p, "git", "status", "--porcelain"), "")
        self.assertFalse((p / ".brain/log/releases.jsonl").read_text())  # no record of a release that was not
        # allowed again: the gate is not repeated
        (self.remote / "hooks" / "pre-receive").unlink()
        self.assertReleased(p, *self.release(p))
        self.assertEqual(self.ran(), ["full"])

    def test_the_projects_own_check_before_a_push_is_named_and_the_work_kept(self):
        p = self.project()
        self.put(p, {"mine.txt": "y\n"})
        main, hook = self.main(), p / ".git" / "hooks" / "pre-push"
        hook.write_text("#!/bin/sh\necho 'types: 2 errors in src/a.ts'\nexit 1\n")
        hook.chmod(0o755)
        code, out = self.release(p)
        self.assertNotReleased(main, code, out)
        self.assertIn("this project's own check before every push refused. It said:\n  types: 2 errors in src/a.ts", out)
        self.assertIn("pushed as a snapshot", out)
        self.assertFalse((p / ".brain/log/releases.jsonl").read_text())

    def test_a_live_key_does_not_go_out_whether_in_the_files_or_only_in_a_commit(self):
        key = "sk_" + "live_" + "a1B2c3D4e5F6g7H8i9J0k1L2"
        p = self.project()
        self.put(p, {"pay.js": f"const k = '{key}'\n", ".env.local": "NEXT_PUBLIC_URL=https://example.org\nMAIL_PASSWORD=Kx81-ppq-20z\n",
                     ".env.example": "MAIL_PASSWORD=your-password\n", "ok.js": "const pub = 'AIza" + "SyA1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6Q'\n"})
        ran = self.ran()
        code, out = self.release(p)
        self.assertNotReleased(self.main(), code, out)
        self.assertEqual(self.ran(), ran, "known before the gates, which can take half an hour")
        self.assertIn("refusing to release: .env.local, pay.js would bring a live key along", out)
        self.assertNotIn(key, out)
        self.assertNotIn("Kx81", out)
        sh(p, "git", "rm", "-q", ".env.local")
        self.put(p, {"pay.js": "const k = process.env.PAY_KEY\n"})
        code, out = self.release(p)
        self.assertNotReleased(self.main(), code, out)
        self.assertRegex(out, r"pay\.js \(commit [0-9a-f]+\) would bring")      # taken out, and still in an earlier commit of this push
        self.assertIn("git reset --soft", out)
        sh(p, "git", "push", "-q", "origin", "HEAD:refs/heads/claude/elsewhere")  # on the remote already: holding it back helps nobody
        self.assertReleased(p, *self.release(p))

    def test_a_release_knows_every_key_that_the_save_of_unfinished_work_knows(self):
        import base64
        from engine import leaks
        from tests.test_said import KEYS, made
        token = lambda **says: "eyJ" + "hbGciOiJIUzI1NiJ9" + "." + base64.urlsafe_b64encode(json.dumps(says, separators=(",", ":")).encode()).decode().rstrip("=") + "." + made(43)
        p = self.project()
        tip = sh(p, "git", "rev-parse", "HEAD")
        secret = {f"k{i}.ts": f"const key = '{k}';\n" for i, (name, k) in enumerate(KEYS.items()) if not name.startswith(("Google", "JWT")) or name == "Google, new"}
        secret |= {"role.ts": token(iss="supabase", role="service_role", exp=4102444800), "db.py": "URL = 'postgresql://garden:" + "Kx81ppq20z@ep-one-2.aws.neon.tech/x'\n",
                   "bot/.dev.vars": "MAIL_TOKEN=Kx81-ppq-20z\n"}
        public = {"map.js": "AIza" + "Sy" + made(33), "anon.ts": token(iss="supabase", role="anon", exp=4102444800), "old.ts": token(role="service_role", exp=1600000000),
                  "manual.ts": token(sub="1234567890", name="John Doe"), "test.ts": "sk_" + "test_" + made(24), "pub.ts": "pk_" + "live_" + made(24), "eyj.txt": "eyJ" + made(33) + ".eyJ" + made(80) + "." + made(43),
                  "readme.md": "postgres://user:password@localhost/x", "photo.bin": "\0" + KEYS["GitHub"], ".dev.vars.example": "MAIL_TOKEN=Kx81-ppq-20z\n"}
        self.put(p, {**secret, **public})
        self.assertEqual(sorted(leaks.found(p, tip, "HEAD")), sorted(secret))
        sh(p, "git", "rm", "-q", "role.ts")
        self.put(p, {f: "gone\n" for f in secret if f != "role.ts"})
        got = leaks.found(p, tip, "HEAD")
        self.assertEqual(sorted(g.partition(" (commit ")[0] for g in got), sorted(set(secret) - {"bot/.dev.vars"}), "taken out again, and still in a commit that would go out")

    def test_a_key_given_to_a_name_does_not_go_out(self):
        from engine import leaks
        from tests.test_said import HEX, made
        p = self.project()
        old = f'const OLD_API_KEY = "{made(30)}";\n'
        self.put(p, {"old.js": old})
        sh(p, "git", "push", "-q", "origin", "HEAD:main")
        sh(p, "git", "fetch", "-q")
        secret = {"aws.py": f'aws_secret_access_key = "{made(41)}"\n', "finnhub.js": f'const FINNHUB_API_KEY = "{made(24)}";\n', "weather.py": f'OPENWEATHER_API_KEY = "{made(32, HEX)}"\n'}
        secret["token.js"] = f'const token = "eyJ{made(30)}1a";\n'
        fine = {"old.js": "// moved in\n  " + old, "firebase.js": 'const c = { apiKey: "AIza' + f'Sy{made(33)}" }};\n', "shop.js": 'const api_key = "pk_' + f'live_{made(24)}";\n',
                "map.ts": f'export const NEXT_PUBLIC_MAP_API_KEY = "{made(32)}";\n', "guide.md": 'api_key = "your_api_key_goes_here_123456"\n', "tests/f.js": f'const API_KEY = "{made(24)}";\n'}
        m = c.load_manifest(p)
        m["release"]["harmless"] = ["tests/f.js"]
        self.put(p, {**secret, **fine, ".brain/project.json": json.dumps(m)})
        self.assertEqual(sorted(leaks.found(p, sh(p, "git", "rev-parse", "origin/main"), "HEAD")), sorted(secret))
        code, out = self.release(p)
        self.assertNotReleased(self.main(), code, out)

    def test_every_file_with_a_key_is_named(self):
        p = self.project()
        self.put(p, {f"cfg/{i:02}.js": "sk_" + f"live_a1B2c3D4e5F6g7H8i9J0k1{i:02}\n" for i in range(14)})
        code, out = self.release(p)
        self.assertNotReleased(self.main(), code, out)
        self.assertEqual([i for i in range(14) if f"cfg/{i:02}.js" not in out], [])

    def test_what_is_no_key_does_not_stop_a_release(self):
        import base64
        from engine import leaks
        from tests.test_said import KEYS, made
        token = lambda **says: "eyJ" + "hbGciOiJIUzI1NiJ9" + "." + base64.urlsafe_b64encode(json.dumps(says, separators=(",", ":")).encode()).decode().rstrip("=") + "." + made(43)
        p = self.project()
        self.put(p, {"old name.txt": KEYS["GitHub"] + "\n", "app.p12": "binary\n", "way.txt": KEYS["Vercel"] + "\n"})
        sh(p, "git", "push", "-q", "origin", "HEAD:main")
        sh(p, "git", "fetch", "-q")
        tip = sh(p, "git", "rev-parse", "origin/main")
        (p / "keys").mkdir()
        for a, b in (("old name.txt", "new name.txt"), ("app.p12", "keys/app.p12"), ("way.txt", "over.txt")):  # only moved
            sh(p, "git", "mv", a, b)
        self.put(p, {"demo.test.js": f"const local = '{token(iss='supabase-demo', role='service_role', exp=4102444800)}'\n",
                     ".env": f"TOKEN_TTL_MS=86400000\nPOSTGRES_PASSWORD=postgres\nSERVICE_ROLE_KEY={token(iss='supabase-demo', role='service_role', exp=4102444800)}\n",
                     ".env.development": "KEYCLOAK_URL=https://login.garden.org/realms/one\nPASSKEY_RP_ID=garden.org\nKEY_HOST=localhost:8080\n"
                                         "DATABASE_URL=postgres://garden:" + "Kx81ppq20z@localhost:5432/app?schema=public\nTOKEN_DB=postgres://garden:" + "Kx81ppq20z@db:5432/app\n"})
        sh(p, "git", "rm", "-q", "over.txt")  # moved on the way, gone by now
        sh(p, "git", "commit", "-qm", "without it")
        self.assertEqual(leaks.found(p, tip, "HEAD"), [])
        secret = {"c/.env": "SMTP_PASSWORD=blue.horse.lamp\n", "d/.env": "ADMIN_PASSWORD=48151623\n",  # a password can look like a host or a number
                  ".env.production": "DATABASE_URL=postgres://garden:" + "Kx81ppq20z@ep-one-2.aws.neon.tech/x\n", "a/.env": "MAIL_PASSWORD=Kx81-ppq-20z\n",
                  "b/.env": "FEED_KEY_URL=https://api.garden.org/v1?apikey=" + made(20) + "\n", "globe.js": f"const t = '{token(jti='a1', id=7, iat=1700000000)}'\n",
                  "changed.txt": KEYS["Groq"] + "\n"}
        self.put(p, secret)
        self.assertEqual(sorted(leaks.found(p, tip, "HEAD")), sorted(secret))

    def test_a_search_for_keys_that_did_not_finish_is_no_search(self):
        """An empty answer of git, because it took too long, read as "no key"."""
        from engine import branches as br, leaks
        p = self.project()
        self.put(p, {'odd "name".js': "1\n", "with space.js": "2\n", "é.js": "3\n"})
        self.put(p, {'odd "name".js': "4\n", "with space.js": "5\n", "é.js": "6\n"})
        other = self.ws / "part"
        other.mkdir()
        sh(other, "git", "init", "-q")
        sh(other, "git", "commit", "-q", "--allow-empty", "-m", "x")
        sh(p, "git", "update-index", "--add", "--cacheinfo", f"160000,{sh(other, 'git', 'rev-parse', 'HEAD')},linked")  # another repository inside: its files are not ours
        (p / "linked").mkdir()
        sh(p, "git", "commit", "-qm", "a linked one")
        tip = sh(p, "git", "rev-parse", "origin/main")
        self.assertEqual(leaks.found(p, tip, "HEAD"), [])
        real = br.run
        for slow in ("diff", "log", "cat-file", "ls-tree"):
            late = lambda project, *a, **k: subprocess.CompletedProcess(a, 124, "", f"git {slow} took longer than 900 s") if slow in a else real(project, *a, **k)
            with self.subTest(slow), mock.patch.object(br, "run", late), self.assertRaisesRegex(leaks.Unsure, "took longer"):
                leaks.found(p, tip, "HEAD")
        with mock.patch.object(leaks, "found", side_effect=leaks.Unsure("git diff took longer than 900 s")):
            code, out = self.release(p)
        self.assertNotReleased(self.main(), code, out)
        self.assertIn("could not be looked at to the end (git diff took longer than 900 s). Nothing was pushed", out)

    def test_a_made_up_key_can_be_declared(self):
        p = self.project()
        m = c.load_manifest(p)
        m["release"]["harmless"] = ["tests/pay.test.js"]
        c.write_json(p / ".brain" / "project.json", m)
        self.put(p, {"tests/pay.test.js": "sk_" + "live_" + "a1B2c3D4e5F6g7H8i9J0k1L2\n"})
        self.assertReleased(p, *self.release(p))

    def test_a_release_cut_off_before_its_push_leaves_no_version_to_go_back_to(self):
        p = self.project()
        self.put(p, {"look.css": "calm\n"})
        self.assertReleased(p, *self.release(p))
        self.put(p, {"look.css": "broken\n"})
        gate.record_release(p, "main", sh(p, "git", "rev-parse", "HEAD"), "")   # and here the machine went away
        self.put(p, {"look.css": "neon\n"})
        self.assertReleased(p, *self.release(p))
        self.assertEqual(len(self.on_main(".brain/log/releases.jsonl").splitlines()), 2)
        self.assertEqual(self.release(p, "--back", words=())[0], 0)
        self.assertEqual((p / "look.css").read_text(), "calm\n")

    def test_a_gate_that_needs_a_person_never_passes_for_green(self):
        p = self.project()
        m = c.load_manifest(p)
        m["gates"] += [{"id": "look", "kind": "manual"}, {"id": "e2e", "kind": "command", "command": ""}]
        c.write_json(p / ".brain" / "project.json", m)
        self.put(p, {"mine.txt": "y\n"})
        code, out = self.release(p)
        self.assertReleased(p, code, out)
        self.assertIn("(gates green; not run: look (needs a person), e2e (has no command))", out)

    def test_a_detached_head_is_released(self):
        p = self.project()
        sh(p, "git", "switch", "-q", "--detach")
        self.put(p, {"mine.txt": "y\n"})
        self.assertReleased(p, *self.release(p))

    def test_the_first_release_to_an_empty_remote(self):
        p = self.project(push=False)
        self.assertEqual(self.main(), "")
        self.assertReleased(p, *self.release(p))
        self.assertEqual(self.ran(), ["full"])

    def test_an_unreachable_remote_is_not_an_empty_one(self):
        p = self.project()
        self.put(p, {"mine.txt": "y\n"})
        self.remote.rename(self.ws / "gone.git")
        code, out = self.release(p)
        self.assertEqual(code, 1)
        self.assertIn("could not reach origin", out)
        self.assertEqual(self.ran(), [])

    def test_a_push_that_did_not_arrive_is_never_called_released(self):
        p = self.project()
        self.put(p, {"mine.txt": "y\n"})
        main, real = self.main(), br.run

        def lost(project, *a, **k):
            return subprocess.CompletedProcess(a, 0, "", "") if a[:1] == ("push",) else real(project, *a, **k)
        with mock.patch.object(br, "run", lost):
            code, out = self.release(p)
        self.assertNotReleased(main, code, out)
        self.assertIn("NOT confirmed", out)

    def test_nothing_new_is_said_and_only_records_need_no_gate(self):
        p = self.project()
        code, out = self.release(p)
        self.assertEqual((code, "nothing to release" in out), (0, True), out)
        (p / "STATUS.md").write_text("new\n")
        code, out = self.release(p)
        self.assertReleased(p, code, out)
        self.assertEqual(self.ran(), [])
        self.assertIn("only records", out)
        self.assertEqual(self.on_main(".brain/log/releases.jsonl"), "")  # no version anybody would go back to

    def test_the_live_address_is_named_when_missing_and_set_by_one_command(self):
        p = self.project()
        self.put(p, {"mine.txt": "y\n"})
        code, out = self.release(p)
        self.assertReleased(p, code, out)
        self.assertIn("release --live <address>", out)
        with mock.patch.object(gate, "check_live", return_value=(True, "live address answered 200")) as asked:
            code, out = self.release(p, "--live", "https://site.example/app", words=())
        self.assertReleased(p, code, out)  # the setting itself is on main, without another gate run
        self.assertEqual(self.ran(), ["full"])
        self.assertEqual(asked.call_args[0][0], "https://site.example/app")
        self.assertIn("which version it serves was not checked", out)
        self.assertEqual(json.loads(self.on_main(".brain/project.json"))["release"]["live_url"], "https://site.example/app")
        self.assertEqual(self.release(p, "--live", "site", words=())[0], 1)
        for text in ("a\n", "b\n", "c\n"):   # its commit would end a revert that stands half done
            self.put(p, {"look.css": text})
        sh(p, "git", "revert", "--no-edit", "HEAD~1", ok=False)
        code, out = self.release(p, "--live", "https://other.example/app", words=())
        self.assertEqual((code, "a revert is half done here" in out), (1, True), out)
        self.assertTrue((p / ".git" / "REVERT_HEAD").exists())
        self.assertEqual(json.loads((p / ".brain" / "project.json").read_text())["release"]["live_url"], "https://site.example/app")

    def test_when_git_cannot_list_the_files_nothing_goes_out(self):
        p = self.project()
        self.put(p, {"mine.txt": "y\n"})
        main = self.main()
        with mock.patch.object(gate, "work_id", return_value=""):
            self.assertNotReleased(main, *self.release(p))


class OtherRepositories(World):
    def plain(self) -> Path:
        p = self.ws / "deep" / "plain"
        p.mkdir(parents=True)
        sh(p, "git", "init", "-q", "-b", "main")
        self.put(p, {"a.txt": "1\n2\n3\n4\n5\n"}, "start")
        sh(p, "git", "remote", "add", "origin", self.remote)
        sh(p, "git", "push", "-q", "origin", "main")
        sh(p, "git", "switch", "-qc", "claude/one")
        return p

    def test_a_plain_repository_takes_main_in_and_stops_only_where_files_overlap(self):
        p, o = self.plain(), self.clone()
        self.put(o, {"b.txt": "x\n"})
        sh(o, "git", "push", "-q", "origin", "HEAD:main")
        self.put(p, {"a.txt": "0\n1\n2\n3\n4\n5\n"})
        code, out = self.release(p)
        self.assertReleased(p, code, out)
        self.assertIn("no brain gates", out)
        self.assertFalse((p / ".brain").exists())
        sh(o, "git", "pull", "-q", "origin", "main")
        self.put(o, {"a.txt": "0\n1\n2\n3\n4\n5\n6\n"})
        sh(o, "git", "push", "-q", "origin", "HEAD:main")
        main = self.main()
        self.put(p, {"a.txt": "zero\n1\n2\n3\n4\n5\n"})
        code, out = self.release(p)
        self.assertNotReleased(main, code, out)
        self.assertIn("a.txt", out)
        self.assertReleased(p, *self.release(p))
        (p / "STATUS.md").write_text("the owner's own file\n")
        self.assertIn("STATUS.md", self.release(p)[1])  # named, not committed for him

    def test_where_there_is_no_main_the_branch_the_remote_opens_with_is_used(self):
        p = self.plain()
        sh(p, "git", "push", "-q", "origin", "main:master")
        sh(self.remote, "git", "symbolic-ref", "HEAD", "refs/heads/master")
        sh(p, "git", "push", "-q", "origin", ":main")
        sh(p, "git", "fetch", "-q", "--prune")
        self.put(p, {"b.txt": "x\n"})
        sh(p, "git", "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/claude/other")  # what a cloud clone may say
        self.assertEqual(br.main_branch(p), "main")
        sh(p, "git", "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/master")
        self.assertEqual(br.main_branch(p), "master")
        code, out = self.release(p)
        self.assertEqual(code, 0, out)
        self.assertEqual(sh(self.remote, "git", "show", "master:b.txt"), "x")
        self.assertEqual(self.main(), "")                      # and no second one is made
        contract.adopt(p)
        self.assertEqual(c.load_manifest(p)["release"]["branch"], "master")

    def brain(self) -> Path:
        """A stand-in for the brain: its own commands and shards note each run."""
        b = self.ws / "Claude-Brain"
        b.mkdir()
        sh(b, "git", "init", "-q", "-b", "main")
        note = f"import sys\nopen({str(self.runs)!r}, 'a').write('-'.join(sys.argv[1:]) + '\\n')\n"
        self.put(b, {"bin/brain": note, "engine/branches.py": "", "tests/shard.py": note, "learning/inbox/s.jsonl": "{}\n"}, "start")
        sh(b, "git", "remote", "add", "origin", self.remote)
        sh(b, "git", "push", "-q", "origin", "main")
        sh(b, "git", "switch", "-qc", "claude/one")
        self.put(b, {"engine/x.py": "x = 1\n"})
        return b

    def test_the_brain_releases_itself_with_its_own_gates(self):
        b = self.brain()
        (b / "learning/inbox/s.jsonl").write_text("{}\n{}\n")  # this chat's records
        with mock.patch.object(c, "BRAIN_ROOT", b):
            code, out = self.release(None, "--brain")
            self.assertReleased(b, code, out)
            self.assertEqual(sorted(self.ran()), [f"{n}-8" for n in range(8)] + ["doctor", "items-check", "lint"])
            self.assertFalse((b / ".brain").exists())
            # with no project attached the flag is not needed; the same code is not tested twice
            self.put(b, {"learning/inbox/t.jsonl": "{}\n"}, "records")
            with mock.patch.object(Path, "cwd", return_value=b), mock.patch.object(c, "sibling_dirs", return_value=[]):
                code, out = self.release(None)
            self.assertReleased(b, code, out)
        self.assertEqual(len(self.ran()), 11)

    def test_the_brain_goes_back_whole_and_keeps_what_was_learned_and_his_rules(self):
        b = self.brain()
        code = {"CLAUDE.md": "old\n", ".claude/skills/a/SKILL.md": "old\n", ".claude/hooks/h.py": "old\n", ".gitignore": "x/\n"}
        kept = {"owner/standing.jsonl": "1\n", ".claude/rules/owner.md": "one rule\n", "memory/items.jsonl": "1\n", "learning/CHANGELOG.md": "1\n", "stats/ml.json": "1\n", "playbooks/a.md": "1\n",
                "NEEDS_YOU.md": "1\n"}
        self.put(b, {**code, **kept})
        old = sh(b, "git", "rev-parse", "HEAD")
        kept = {f: t + "newer\n" for f, t in kept.items()} | {"learning/deltas/d.json": "{}\n"}
        self.put(b, kept)
        self.assertEqual(gate.files_id(b, old), gate.files_id(b, "HEAD"), "the same version: nothing but what was learned is new")
        self.put(b, {f: "new\n" for f in code} | {"engine/x.py": "x = 2\n", ".claude/skills/b/SKILL.md": "new\n"})
        sh(b, "git", "push", "-q", "origin", "HEAD:main")
        with mock.patch.object(c, "BRAIN_ROOT", b):
            done, out = self.release(None, "--brain", "--back", old, words=())
        self.assertEqual(done, 0, out)
        self.assertIn("`BRAIN release --brain --run-gates --push`", out, "a project may be attached: without the word it would be released instead")
        self.assertNotIn("BRAIN release --run-gates", out)
        made = re.search(r"to bring the newer version back later: `git revert --no-edit (\w+)`, then `BRAIN release --brain --run-gates --push`", out)
        self.assertIn("git revert --no-edit", sh(b, "git", "log", "-1", "--format=%b", made.group(1)))
        self.assertEqual({f: (b / f).read_text() for f in code}, code)
        self.assertEqual({f: (b / f).read_text() for f in kept}, kept)
        self.assertEqual(((b / "engine/x.py").read_text(), (b / ".claude/skills/b").exists(), (b / ".brain").exists()), ("x = 1\n", False, False))
        self.assertEqual(gate.files_id(b, old), gate.files_id(b, "HEAD"))

    def test_with_several_projects_beside_it_the_brain_is_not_released_by_mistake(self):
        b = self.brain()
        for n in ("p1", "p2"):
            (self.ws / n).mkdir()
            sh(self.ws / n, "git", "init", "-q")
            contract.init(self.ws / n, n, "software")
        main = self.main()
        with mock.patch.object(c, "BRAIN_ROOT", b), mock.patch.object(Path, "cwd", return_value=b), \
                mock.patch("engine.orient.check_project", return_value=None):
            code, out = self.release(None)
        self.assertNotReleased(main, code, out)
        self.assertIn("--brain", out)
        self.assertEqual(self.ran(), [])

    def test_a_red_quick_gate_of_the_brain_spares_the_long_ones(self):
        b = self.brain()
        self.put(b, {"bin/brain": (b / "bin/brain").read_text() + "sys.exit(sys.argv[1] == 'lint')\n"})
        with mock.patch.object(c, "BRAIN_ROOT", b):
            code, out = self.release(None, "--brain")
        self.assertNotReleased(self.main(), code, out)
        self.assertEqual(self.ran(), ["doctor", "lint"])
        self.assertIn("not run: items check, tests 1 of 8", out)


class TheBrainItself(unittest.TestCase):
    def test_no_file_of_the_brain_holds_what_its_own_release_would_refuse(self):
        """Two made-up keys in the tests were found at the end of a release, after twelve minutes of gates.
        The ones named here are on main since November: a trial about a pasted key, and three tests."""
        from engine import leaks
        root = Path(__file__).resolve().parents[1]
        names = br._names(subprocess.run(["git", "-C", str(root), "ls-files", "-z"], capture_output=True, text=True).stdout) or \
            [f.relative_to(root).as_posix() for d in ("engine", "tests", "contract", "docs") for f in (root / d).rglob("*") if f.is_file()]
        texts = {n: (root / n).read_bytes() for n in names if (root / n).is_file()}
        self.assertGreater(len(texts), 100)
        known = {"evals/uses/study/tests.jsonl", "tests/test_owner_fit.py", "tests/test_tworepo.py", "tests/test_wip.py"}
        self.assertEqual([n for n, t in texts.items() if "ovf-secret" not in n and n not in known and len(t) < leaks.TEXT and b"\0" not in t[:8000]
                          and leaks.keys_in(t.decode("utf-8", "replace"))], [])


class GoingBack(World):
    def built(self):
        """Two releases; the second one through a merge, as every auxiliary chat's work comes in."""
        p = self.project()
        feats = [{"id": "F1", "check": "true", "passes": True}, {"id": "F2", "check": "true", "passes": False}]
        self.put(p, {"look.css": "calm\n", "gone.txt": "old\n", ".brain/features.json": json.dumps(feats)})
        self.assertReleased(p, *self.release(p))
        sh(p, "git", "switch", "-qc", "part")
        sh(p, "git", "rm", "-q", "gone.txt")
        self.put(p, {"look.css": "neon\n", "deep/extra.js": "x\n"})
        sh(p, "git", "switch", "-q", "claude/one")
        sh(p, "git", "merge", "-q", "--no-ff", "--no-edit", "part")
        feats[1]["passes"] = True
        self.put(p, {".brain/features.json": json.dumps(feats), ".brain/REQUESTS.md": "- his words\n", "NEEDS_YOU.md": "one thing\n"})
        self.assertReleased(p, *self.release(p))
        return p

    def back(self, p, *to):
        return self.release(p, "--back", *to, words=())

    def passes(self, p):
        return [f["passes"] for f in json.loads((p / ".brain/features.json").read_text())]

    def test_the_files_of_the_release_before_come_back_and_nothing_else_is_lost(self):
        p = self.built()
        was = sh(p, "git", "rev-parse", "HEAD")
        code, out = self.back(p)
        self.assertEqual(code, 0, out)
        self.assertIn("the files are again as released on", out)
        self.assertEqual(((p / "look.css").read_text(), (p / "gone.txt").read_text(), (p / "deep").exists()), ("calm\n", "old\n", False))
        self.assertEqual((p / ".brain/REQUESTS.md").read_text(), "- his words\n")
        self.assertEqual((p / "NEEDS_YOU.md").read_text(), "one thing\n")
        self.assertEqual(self.passes(p), [True, False])
        self.assertEqual(sh(p, "git", "status", "--porcelain"), "")
        sh(p, "git", "merge-base", "--is-ancestor", was, "HEAD")
        self.assertEqual(self.on_main("look.css"), "neon")  # not public before he or the gate had a look
        self.assertIn("they are not released yet", self.back(p)[1])
        self.assertReleased(p, *self.release(p))
        self.assertEqual(self.on_main("look.css"), "calm")
        code, out = self.back(p)  # said again: further back, never to the version he has just rejected
        self.assertEqual((code, (p / "look.css").exists(), (p / "a.txt").exists()), (0, False, True), out)
        newer = [l.split()[0] for l in out.partition("newer ones")[2].splitlines() if l.startswith("  ")]
        self.assertEqual(self.back(p, newer[0])[0], 0)  # "no, bring it back"
        self.assertEqual(((p / "look.css").read_text(), (p / "deep/extra.js").exists()), ("neon\n", True))
        self.assertEqual(self.passes(p), [True, True], "finished features that came back need no second proof")

    def test_two_releases_within_one_second_keep_their_order(self):
        """They do on a fast machine, and a sort that turns the order round leaves equal times as they were: the older one first."""
        with mock.patch.dict(os.environ, {"BRAIN_NOW": "2026-12-22T10:41:00Z"}):
            self.test_the_files_of_the_release_before_come_back_and_nothing_else_is_lost()

    def test_going_back_again_goes_further_back(self):
        p = self.built()
        self.put(p, {"look.css": "violet\n"})
        self.assertReleased(p, *self.release(p))
        for want in ("neon\n", "calm\n"):
            code, out = self.back(p)
            self.assertEqual((code, (p / "look.css").read_text()), (0, want), out)
            self.assertReleased(p, *self.release(p))
        self.put(p, {"look.css": "calm, but warmer\n"})  # a new version: its "before" is the one he had gone back to
        self.assertReleased(p, *self.release(p))
        self.assertEqual(self.back(p)[0], 0)
        self.assertEqual((p / "look.css").read_text(), "calm\n")

    def test_what_another_chat_released_is_taken_back_too(self):
        # This chat is behind main and one commit ahead. The release that followed merged main, and the bad version with it.
        p = self.project()
        self.put(p, {"a.txt": "good\n"})
        self.assertReleased(p, *self.release(p))
        o = self.clone()
        self.put(o, {"a.txt": "BAD\n"})
        self.assertReleased(o, *self.release(o))
        self.put(p, {"note.txt": "mine, not released\n"})
        (p / ".brain/REQUESTS.md").write_text("- his words of a minute ago\n")
        code, out = self.back(p)
        self.assertEqual((code, (p / "a.txt").read_text()), (0, "good\n"), out)
        self.assertReleased(p, *self.release(p))
        self.assertEqual((self.on_main("a.txt"), self.on_main(".brain/REQUESTS.md")), ("good", "- his words of a minute ago"))
        self.assertIn("main has the files of", self.back(p, sh(p, "git", "rev-parse", "HEAD"))[1])

    def test_nothing_is_chosen_where_no_record_says_what_was_there_before(self):
        # Job-search and Catnip: the release before on record was a month of work ago.
        p = self.built()
        job = self.clone("job")
        self.put(job, {"data.json": "monday\n"}, "the day's data")
        sh(job, "git", "push", "-q", "origin", "HEAD:main")
        code, out = self.back(p)
        self.assertEqual((code, (p / "look.css").read_text()), (1, "neon\n"), out)
        self.assertIn("no record says what main held before this version, so nothing was changed", out)
        self.assertRegex(out, r"releases on record[^\n]*\n  [0-9a-f]{9}  \d+ \w+, \d+:\d\d [ap]m  work\n  [0-9a-f]{9}")
        self.assertRegex(out, r"whoever made them:\n  [0-9a-f]{7,}  \d+ \w+, \d+:\d\d [ap]m  the day's data")
        self.put(p, {"look.css": "violet\n"})  # a release on top of it knows what it replaced
        self.assertReleased(p, *self.release(p))
        self.assertEqual(self.back(p)[0], 0)
        self.assertEqual(((p / "look.css").read_text(), (p / "data.json").read_text()), ("neon\n", "monday\n"))
        self.assertReleased(p, *self.release(p))
        self.assertEqual(self.back(p)[0], 1, "before that version nobody knows")
        rows = p / ".brain/log/releases.jsonl"  # rows of earlier versions do not say what they replaced
        rows.write_text("".join(json.dumps({k: v for k, v in json.loads(l).items() if k not in ("was", "back")}) + "\n" for l in rows.read_text().splitlines()))
        sh(p, "git", "commit", "-qam", "chore(brain): x")
        sh(p, "git", "push", "-q", "origin", "HEAD:main")
        self.assertIn("releases on record", self.back(p)[1])

    def test_the_first_release_has_none_before_it(self):
        p = self.project()
        sh(p, "git", "rm", "-q", "a.txt")
        self.put(p, {"README.md": "a new project\n"})
        sh(p, "git", "push", "-q", "origin", "HEAD:main")
        self.put(p, {"app.js": "1\n"})
        self.assertReleased(p, *self.release(p))
        code, out = self.back(p)
        self.assertEqual((code, (p / "app.js").exists()), (1, True), out)
        self.assertIn("what is on main now is the first release: there is none before it", out)

    def test_his_rules_and_the_way_the_chats_work_stay(self):
        p = self.project()
        self.put(p, {"look.css": "calm\n", ".gitignore": "x/\n"})
        self.assertReleased(p, *self.release(p))
        m = c.load_manifest(p)
        m["gates"][0]["command"] = "sh check.sh"
        rules = (p / "CLAUDE.md").read_text() + "\nHis rule: never neon\n"
        self.put(p, {"look.css": "neon\n", "CLAUDE.md": rules, ".claude/settings.json": "{}\n", ".gitignore": "x/\nbuild/\n", "check.sh": "mkdir -p build; echo 1 > build/o\n",
                     ".brain/project.json": json.dumps(m)})
        self.assertReleased(p, *self.release(p))
        code, out = self.back(p)
        self.assertEqual((code, (p / "look.css").read_text(), (p / "check.sh").exists()), (0, "calm\n", False), out)
        self.assertEqual(((p / "CLAUDE.md").read_text(), (p / ".claude/settings.json").read_text(), (p / ".gitignore").read_text()), (rules, "{}\n", "x/\nbuild/\n"))
        self.assertIn(f"note: that version was released with other gates (sh {self.script})", out)

    def test_a_row_written_after_the_push_is_kept(self):
        # Poker: the version he uses today writes the row when main is already pushed, so it stands on the chat's branch only.
        p = self.built()
        rows = p / ".brain/log/releases.jsonl"
        both = rows.read_text().splitlines()
        rows.write_text(both[0] + "\n")
        sh(p, "git", "commit", "-qam", "as main has it")
        sh(p, "git", "push", "-q", "origin", "HEAD:main")
        rows.write_text("\n".join(both) + "\n" + json.dumps({"at": "2026-12-22T10:00:00Z", "commit": "0" * 40, "was": "", "branch": "main"}) + "\n")
        self.put(p, {"look.css": "violet\n"})
        self.assertReleased(p, *self.release(p))
        self.assertEqual([json.loads(l)["commit"][:7] for l in rows.read_text().splitlines()][:2], [json.loads(l)["commit"][:7] for l in both])
        self.assertEqual(len(rows.read_text().splitlines()), 3, "one that never went out is dropped")
        self.assertEqual(self.back(p)[0], 0)
        self.assertEqual((p / "look.css").read_text(), "neon\n")

    def test_a_named_commit_uncommitted_work_and_no_recorded_release(self):
        p = self.built()
        first = sh(p, "git", "rev-list", "--max-parents=0", "HEAD")
        (p / "look.css").write_text("half done\n")
        code, out = self.back(p)
        self.assertEqual((code, "uncommitted changes in look.css" in out), (1, True))
        sh(p, "git", "checkout", "-q", "--", "look.css")
        self.assertEqual(self.back(p, first)[0], 0)
        self.assertFalse((p / "look.css").exists())
        self.assertEqual(self.back(p, "abc1234")[0], 1)
        (p / ".brain/log/releases.jsonl").unlink()
        sh(p, "git", "commit", "-qam", "no records")
        sh(p, "git", "push", "-q", "origin", "HEAD:main")
        code, out = self.back(p)
        self.assertEqual(code, 1)
        self.assertIn("no record says what main held before", out)
        self.assertNotIn("releases on record", out)
        self.assertRegex(out, r"\n  [0-9a-f]{7,}  \d+ \w+, \d+:\d\d [ap]m  work")
        shutil.rmtree(p / ".brain")  # and in a repository that knows nothing of the brain
        sh(p, "git", "commit", "-qam", "without the brain")
        with mock.patch.dict(os.environ, {"BRAIN_PROJECT": str(p)}):
            self.assertIn("no record says what main held before", self.release(None, "--back", words=())[1])
        self.assertFalse((p / ".brain").exists())

    def test_work_that_was_never_released_is_named_and_can_be_brought_back(self):
        p, o = self.built(), self.clone()
        self.put(o, {"theirs.txt": "x\n"})
        sh(o, "git", "push", "-q", "origin", "HEAD:main")
        sh(p, "git", "switch", "-qc", "part2")
        self.put(p, {"part.txt": "half a part\n"}, "a step of the part")
        self.put(p, {"part.txt": "a part\n"}, "The gear | part")
        sh(p, "git", "switch", "-q", "claude/one")
        sh(p, "git", "merge", "-q", "--no-ff", "-m", "Merge gear: the part | all of it", "part2")
        self.put(p, {"look.css": "neon\nhalf\n"}, "Build 25, half")
        self.put(p, {".brain/PROGRESS.md": "- noted\n"}, "only a note")
        sh(p, "git", "fetch", "-q")
        sh(p, "git", "merge", "-q", "--no-edit", "origin/main")
        first = json.loads((p / ".brain/log/releases.jsonl").read_text().splitlines()[0])["commit"]
        log = {l.split(" ", 1)[1]: l.split()[0] for l in sh(p, "git", "log", "--format=%h %s").splitlines()}
        merge, half = log["Merge gear: the part | all of it"], log["Build 25, half"]
        code, out = self.back(p, first)
        self.assertEqual((code, (p / "look.css").read_text(), (p / "part.txt").exists()), (0, "calm\n", False), out)
        self.assertIn(f"2 pieces of work on this branch were never released and are out of sight now too, the oldest first:\n"
                      f"  {merge}  Merge gear: the part | all of it (a merge)\n  {half}  Build 25, half\n", out)
        self.assertRegex(out, r"after this is released, `git cherry-pick <commit>`, or `git cherry-pick -m 1 <commit>` for a merge[^\n]*\.brain/DECISIONS\.md")
        self.assertNotRegex(out, "a step of the part|only a note|Merge remote|--back " + sh(p, "git", "rev-parse", "--short", "HEAD^"))
        row = [l for l in (p / ".brain/DECISIONS.md").read_text().splitlines() if "never released" in l]
        self.assertEqual((len(row), row[0].count("|"), merge in row[0], f"{half} Build 25, half" in row[0], "cherry-pick -m 1" in row[0]), (1, 6, True, True, True), row)
        self.assertEqual(sh(p, "git", "status", "--porcelain"), "")
        head = sh(p, "git", "rev-parse", "HEAD")
        self.assertNotIn("never released", self.back(p, half)[1], "it is in the version that comes back")
        sh(p, "git", "reset", "-q", "--hard", head)
        self.assertReleased(p, *self.release(p))
        self.assertEqual((self.on_main("look.css"), self.on_main("part.txt"), self.on_main("theirs.txt")), ("calm", "", ""), "that version and nothing else")
        self.assertIn(half, self.on_main(".brain/DECISIONS.md"))
        sh(p, "git", "cherry-pick", "-m", "1", merge)
        self.assertEqual(((p / "part.txt").read_text(), (p / "look.css").read_text()), ("a part\n", "calm\n"))

    def test_of_much_unreleased_work_the_newest_is_named_and_the_rest_counted(self):
        p = self.built()
        for i in range(10):
            self.put(p, {f"n{i}.txt": "x\n"}, f"piece {i}")
        out = self.back(p)[1]
        self.assertIn("10 pieces of work on this branch were never released and are out of sight now too, the oldest first (the newest 8 of them; all: `git log ", out)
        every = re.search(r"all: `git (log --first-parent --oneline \S+)`\):\n", out).group(1)
        self.assertEqual([l.split(" ", 1)[1] for l in sh(p, "git", *every.split()).splitlines() if " piece " in l], [f"piece {i}" for i in range(9, -1, -1)])
        self.assertEqual([i for i in range(10) if f"  piece {i}\n" in out], list(range(2, 10)))
        out = self.back(p, sh(p, "git", "rev-list", "--max-parents=0", "HEAD"))[1]  # further back before that was released
        self.assertIn("10 pieces of work", out)
        self.assertNotIn("  Back to", out)

    def test_with_everything_released_no_work_is_said_to_be_missing(self):
        p = self.built()
        out = self.back(p)[1]
        self.assertNotIn("never released", out)
        self.assertNotIn("never released", (p / ".brain/DECISIONS.md").read_text())

    def test_a_commit_that_no_release_names_is_not_called_a_release(self):
        p = self.project()
        self.put(p, {"look.css": "calm\n"})
        self.assertReleased(p, *self.release(p))
        self.put(p, {"look.css": "half way\n"}, "a step")
        step = sh(p, "git", "rev-parse", "--short=7", "HEAD")
        self.put(p, {"look.css": "neon\n"})
        self.assertReleased(p, *self.release(p))
        code, out = self.back(p, step)
        self.assertEqual((code, (p / "look.css").read_text()), (0, "half way\n"), out)
        self.assertRegex(out, rf"the files are again as in commit {step} of [^,]+, [^,]+, which no release names: look at it closely, parts of other chats may be missing in it")
        self.assertNotIn("as released on", out)
        self.assertIn("other releases on record (", out)
        self.assertNotIn("releases before that one", out)
        self.assertRegex(sh(p, "git", "log", "-1", "--format=%s", "--grep=^Back-To: "), rf"^Back to commit {step} of ")
        first = json.loads((p / ".brain/log/releases.jsonl").read_text().splitlines()[0])["commit"]
        self.assertIn("the files are again as released on", self.back(p, first)[1])
        (p / ".brain/log/releases.jsonl").unlink()
        sh(p, "git", "commit", "-qam", "no records")
        sh(p, "git", "push", "-q", "origin", "HEAD:main")
        self.assertRegex(self.back(p)[1], r"a line below can be a step in the middle of some chat's work[^\n]*\nthe last changes on main[^\n]*\n  [0-9a-f]{7,}  ")

    def test_the_version_just_taken_back_is_a_newer_one(self):
        # Memories, Poker and Job-search: what main held before the first release on record has no row of its own.
        p = self.project()
        self.put(p, {"look.css": "calm\n"})
        sh(p, "git", "push", "-q", "origin", "HEAD:main")
        self.put(p, {"look.css": "neon\n"}, "change of today")
        self.assertReleased(p, *self.release(p))
        neon = sh(p, "git", "rev-parse", "--short=9", "HEAD^")
        self.assertEqual(self.back(p)[0], 0)
        self.assertReleased(p, *self.release(p))
        code, out = self.back(p)
        self.assertEqual((code, (p / "look.css").read_text()), (1, "calm\n"), out)
        self.assertNotIn("releases on record", out)
        self.assertRegex(out, rf"newer ones[^\n]*\n  {neon}  [^\n]*change of today \(the one just taken back\)\n")
        self.assertEqual(self.back(p, neon)[0], 0)  # "no, bring it back": then nothing was taken back that he may miss
        self.assertReleased(p, *self.release(p))
        self.assertNotIn("just taken back", self.back(p)[1])

    def test_what_a_job_wrote_on_top_of_the_version_taken_back_is_offered_too(self):
        p = self.built()
        first = json.loads((p / ".brain/log/releases.jsonl").read_text().splitlines()[0])["commit"]
        job = self.clone("job")
        self.put(job, {"data.json": "monday\n"}, "the day's data")
        sh(job, "git", "push", "-q", "origin", "HEAD:main")
        self.assertEqual(self.back(p, first)[0], 0)
        self.assertReleased(p, *self.release(p))
        out = self.back(p, "HEAD")[1]
        self.assertRegex(out, r"newer ones[^\n]*\n  [0-9a-f]{9}  [^\n]*the day's data \(the one just taken back\)\n  [0-9a-f]{9}  [^\n]*  work\n")

    def test_a_going_back_he_cancelled_leaves_no_trace_in_the_next_one(self):
        p = self.built()
        self.put(p, {"menu.txt": "m\n"}, "the menu")
        here = sh(p, "git", "rev-parse", "--short=9", "HEAD")
        self.assertEqual((self.back(p)[0], self.back(p, here)[0]), (0, 0))  # "go back", and before it is released "no, bring it back"
        self.assertReleased(p, *self.release(p))
        self.assertEqual((self.on_main("look.css"), self.on_main("menu.txt")), ("neon", "m"))
        code, out = self.back(p)
        self.assertEqual((code, (p / "look.css").read_text(), (p / "menu.txt").exists()), (0, "neon\n", False), out)
        self.assertNotIn("just taken back", out)

    def rejected(self, meanwhile):
        """He took "violet" back, something else came before the release, and he says "further back": violet never comes by itself."""
        p = self.built()
        self.put(p, {"look.css": "violet\n"}, "violet")
        self.assertReleased(p, *self.release(p))
        self.put(p, {"menu.txt": "m\n"}, "the menu")
        menu = sh(p, "git", "rev-parse", "HEAD")
        self.assertEqual(self.back(p)[0], 0)
        meanwhile(p, menu)
        self.assertEqual(self.on_main("look.css"), "neon")
        code, out = self.back(p)
        self.assertNotEqual((p / "look.css").read_text(), "violet\n", out)
        self.assertRegex(out, r"newer ones[^\n]*\n  [0-9a-f]{9}  [^\n]*  \w+ \(the one just taken back\)\n")
        self.assertIn("violet", out.partition("newer ones")[2].partition("a line below")[0])
        self.assertNotIn("violet", out.partition("releases on record")[2].partition("newer ones")[0])

    def test_a_piece_brought_back_before_the_release_does_not_bring_the_rejected_version(self):
        def pick(p, menu):
            sh(p, "git", "cherry-pick", menu)
            self.assertReleased(p, *self.release(p))
        self.rejected(pick)

    def test_nor_does_what_another_chat_released_in_between(self):
        def other(p, _):
            o = self.clone()
            self.put(o, {"theirs.txt": "x\n"})
            sh(o, "git", "push", "-q", "origin", "HEAD:main")
            self.assertReleased(p, *self.release(p))
        self.rejected(other)

    def test_nor_what_a_job_wrote_after_the_release(self):
        def job(p, _):
            self.assertReleased(p, *self.release(p))
            j = self.clone("job")
            self.put(j, {"data.json": "monday\n"}, "the day's data")
            sh(j, "git", "push", "-q", "origin", "HEAD:main")
        self.rejected(job)

    def test_a_piece_whose_commit_also_wrote_the_records_comes_back_as_advised(self):
        p = self.built()
        for i in (1, 2):
            self.put(p, {f"n{i}.txt": "x\n", "NEEDS_YOU.md": f"{i} thing(s)\n"}, f"piece {i}")
        first = sh(p, "git", "rev-parse", "HEAD^")
        self.assertIn("`git checkout --ours -- <those files>`, `git add` them, `git -c core.editor=true cherry-pick --continue`", self.back(p)[1])
        self.assertReleased(p, *self.release(p))
        sh(p, "git", "cherry-pick", first, ok=False)
        self.assertEqual(sh(p, "git", "diff", "--name-only", "--diff-filter=U"), "NEEDS_YOU.md")
        sh(p, "git", "checkout", "--ours", "--", "NEEDS_YOU.md")
        sh(p, "git", "add", "NEEDS_YOU.md")
        with mock.patch.dict(os.environ, {"GIT_EDITOR": "false"}):
            sh(p, "git", "-c", "core.editor=true", "cherry-pick", "--continue", ok=False)
            os.environ.pop("GIT_EDITOR")
            sh(p, "git", "-c", "core.editor=true", "cherry-pick", "--continue", ok=False)
        self.assertEqual(((p / "n1.txt").exists(), (p / "NEEDS_YOU.md").read_text(), sh(p, "git", "status", "--porcelain")), (True, "2 thing(s)\n", ""))

    def test_two_versions_that_do_not_merge_are_named(self):
        p, o = self.project(), self.clone()
        self.put(o, {"a.txt": "theirs\n"})
        self.assertReleased(o, *self.release(o))
        self.put(p, {"a.txt": "ours\n"})
        code, out = self.back(p)
        self.assertEqual(code, 1)
        self.assertIn("not done: main has", out)
        self.assertIn("commit, then `BRAIN release --back`", out)
        self.assertEqual(((p / "a.txt").read_text(), sh(p, "git", "status", "--porcelain")), ("ours\n", ""))


class Checkpoint(World):
    """state.push_bookkeeping: records reach the remote, work does not ride along."""

    def test_a_changed_gate_command_is_not_committed_as_a_checkpoint(self):
        p = self.project()
        m = c.load_manifest(p)
        m["gates"][0]["command"] = "true"
        c.write_json(p / ".brain" / "project.json", m)
        (p / "STATUS.md").write_text("new\n")
        self.assertIn("checkpoint pushed to claude/one; 1 other uncommitted change(s)", state.push_bookkeeping(p))
        self.assertEqual(sh(p, "git", "status", "--porcelain"), "M .brain/project.json")

    def test_a_branch_without_anything_new_need_not_be_pushed_before_leaving(self):
        p = self.project()
        sh(p, "git", "fetch", "-q")
        self.assertEqual(state.repo_cleanliness(p), [])
        self.put(p, {"mine.txt": "y\n"})
        self.assertEqual(state.repo_cleanliness(p), ["branch claude/one has never been pushed"])

    def test_a_newer_main_chat_elsewhere_is_named_before_a_release(self):
        p, o = self.project(), self.clone()
        with mock.patch.dict(os.environ, {"BRAIN_SESSION_ID": "the-other", "BRAIN_NOW": "2030-01-01T10:00:00Z", "GIT_COMMITTER_DATE": "1893492000 +0000"}):
            self.put(o, {"theirs.txt": "x\n"})
            state.checkpoint(o, item="F3")
            state.push_bookkeeping(o)
        self.put(p, {"mine.txt": "y\n"})
        with mock.patch.dict(os.environ, {"BRAIN_NOW": "2030-01-01T10:20:00Z"}):
            code, out = self.release(p)
        self.assertReleased(p, code, out)
        self.assertIn("note: the newest main chat is on claude/other, 20 min ago, not here", out)

    def test_a_detached_head_is_named_and_the_work_is_saved(self):
        p = self.project()
        sh(p, "git", "switch", "-q", "--detach")
        self.put(p, {"mine.txt": "y\n"})
        note = state.push_bookkeeping(p)
        self.assertIn("detached HEAD", note)
        self.assertIn("snapshot", note)

    def test_on_main_records_go_out_also_when_others_released_first(self):
        p, o = self.project(), self.clone()
        self.put(o, {"theirs.txt": "x\n"})
        sh(o, "git", "push", "-q", "origin", "HEAD:main")
        sh(p, "git", "switch", "-q", "main")
        (p / "STATUS.md").write_text("new\n")
        self.assertIn("checkpoint pushed to main", state.push_bookkeeping(p))
        self.assertEqual((self.on_main("STATUS.md"), self.on_main("theirs.txt")), ("new", "x"))

    def test_a_git_failure_is_not_read_as_nothing_unreleased(self):
        p = self.project()
        sh(p, "git", "switch", "-q", "main")
        self.put(p, {"mine.txt": "y\n"})
        sh(p, "git", "fetch", "-q")
        self.assertIn("1 changed file(s) are not released", state.release_branch_block(p, "main"))
        real = br.run
        with mock.patch.object(br, "run", lambda q, *a, **k: subprocess.CompletedProcess(a, 124, "", "slow") if a[0] == "diff" else real(q, *a, **k)):
            self.assertIn("could not say", state.release_branch_block(p, "main"))


if __name__ == "__main__":
    unittest.main()
