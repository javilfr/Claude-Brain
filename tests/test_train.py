"""`brain stream train`, `land` and `culprit`: the merge lane as a script.

Why: on the first large project eight builder chats queued for the one chat
that merged by hand, and no build reached the owner for 33 hours. These tests
run real merge rounds in temporary git repositories: good work lands, the item
that breaks a gate is sent back and the rest lands, a conflict is held, a
coordinator's green round is landed by the lead with its gate records, and a
long gate that fails later is traced to the landing that broke it.
"""
import json
import subprocess
import tempfile
from pathlib import Path

from engine import common as c
from engine import gate
from engine import streams as st
from engine import train as tr
from tests.test_streams import StreamCase, g

GATES = [{"id": "fast", "kind": "command", "command": "test ! -e src/b/bad.txt"},
         {"id": "full", "kind": "command", "command": "test ! -e src/c/slowbad.txt"}]


class RoundCase(StreamCase):
    def setUp(self):
        super().setUp()
        self.manifest(gates=GATES)
        self.write(".brain/.gitignore", "cache/\nlog/run/\n")     # as `brain init` writes it
        self.init()
        g(self.proj, "checkout", "-q", "integ")
        for sid in ("A", "B", "C"):
            self.add(sid, f"s/{sid.lower()}", [f"src/{sid.lower()}/"])
        self.save("setup")
        for sid in ("a", "b", "c"):
            g(self.proj, "branch", f"s/{sid}", "integ")

    def manifest(self, **kw):
        (self.proj / ".brain" / "project.json").write_text(json.dumps({"contract": 1, **kw}))

    def save(self, msg):
        g(self.proj, "add", "-A")
        g(self.proj, "commit", "-qm", msg)

    def work(self, branch, files, msg, back="integ", when="2026-12-01T10:30:00Z"):
        """Commit files on a branch and return to ``back``."""
        g(self.proj, "checkout", "-q", branch)
        for rel, text in files.items():
            self.write(rel, text)
        g(self.proj, "add", "--", *files)
        g(self.proj, "commit", "-qm", msg, when=when)
        g(self.proj, "checkout", "-q", back)

    def train(self, *items, **kw):
        base = dict(items=list(items), gate=None, max=None, max_runs=None, retry=None, no_search=False,
                    allow_outside=False, dry_run=False, no_fetch=True, push=False)
        base.update(kw)
        return self.run_cmd(tr.cmd_train, **base)

    def land(self, **kw):
        base = dict(source=None, anyway=False, no_fetch=True, push=False)
        base.update(kw)
        return self.run_cmd(tr.cmd_land, **base)

    def has(self, rel, ref="integ"):
        return subprocess.run(["git", "-C", str(self.proj), "cat-file", "-e", f"{ref}:{rel}"], capture_output=True).returncode == 0

    def round(self):
        return json.loads((self.proj / st.TRAIN_FILE).read_text())


class InPlaceTest(RoundCase):
    def test_accepted_work_lands_with_its_gate_records(self):
        self.work("s/a", {"src/a/x.txt": "1\n"}, "A accepted: item 1")
        self.work("s/a", {"src/a/wip.txt": "1\n"}, "WIP (not accepted)")
        self.work("s/b", {"src/b/y.txt": "1\n"}, "B accepted: item 1")
        code, out = self.train()
        self.assertEqual(code, 0, out)
        self.assertIn("round 1 green: A (1), B (1)", out)
        self.assertTrue(self.has("src/a/x.txt") and self.has("src/b/y.txt"))
        self.assertFalse(self.has("src/a/wip.txt"))                    # only up to the accepted commit
        rnd = self.round()
        self.assertTrue(rnd["green"])
        self.assertEqual([t["id"] for t in rnd["taken"]], ["A", "B"])
        self.assertEqual([r["gate"] for r in rnd["gates"]], ["fast", "full"])
        ok, why = gate.green_at_head(self.proj)                        # the records count for a release
        self.assertTrue(ok, why)
        self.assertEqual(tr.tracked_changes(self.proj), [])            # the record is committed
        code, out = self.board(check=False)
        self.assertNotIn("waiting", out)
        code, out = self.train()
        self.assertEqual(code, 0)
        self.assertIn("nothing to land", out)

    def test_the_item_that_breaks_a_gate_is_sent_back_and_the_rest_lands(self):
        self.work("s/a", {"src/a/x.txt": "1\n"}, "A accepted: item 1", when="2026-12-01T10:10:00Z")
        self.work("s/b", {"src/b/bad.txt": "1\n"}, "B accepted: item 1", when="2026-12-01T10:20:00Z")
        self.work("s/c", {"src/c/z.txt": "1\n"}, "C accepted: item 1", when="2026-12-01T10:30:00Z")
        code, out = self.train()
        self.assertEqual(code, 0, out)
        self.assertIn("sent back B: gate fast fails", out)
        self.assertIn("round 1 green: A (1), C (1)", out)
        self.assertTrue(self.has("src/a/x.txt") and self.has("src/c/z.txt"))
        self.assertFalse(self.has("src/b/bad.txt"))
        rnd = self.round()
        self.assertEqual([e["id"] for e in rnd["ejected"]], ["B"])
        code, out = self.board(check=False)
        self.assertIn("round 1 sent it back: gate fast fails", out)
        self.assertIn("B: round 1 sent it back", out.splitlines()[-1])   # the next line names it
        code, out = self.train()                                         # the same commit is not tried again
        self.assertIn("sent this same commit back", out)
        self.assertIn("nothing to land", out)
        g(self.proj, "checkout", "-q", "s/b")
        g(self.proj, "rm", "-q", "src/b/bad.txt")
        self.write("src/b/good.txt", "1\n")
        g(self.proj, "add", "-A")
        g(self.proj, "commit", "-qm", "B accepted: item 1 again")
        g(self.proj, "checkout", "-q", "integ")
        code, out = self.train()
        self.assertEqual(code, 0, out)
        self.assertIn("round 2 green: B (2)", out)
        self.assertTrue(self.has("src/b/good.txt"))

    def test_a_conflict_is_held_and_nothing_is_resolved(self):
        self.work("s/a", {"src/a/x.txt": "from A\n"}, "A accepted: item 1")
        self.write("src/a/x.txt", "from the lead\n")
        self.save("lead edit")
        self.work("s/b", {"src/b/y.txt": "1\n"}, "B accepted: item 1")
        code, out = self.train("A", "B", allow_outside=True)
        self.assertEqual(code, 0, out)
        self.assertIn("round 1 green: B (1)", out)
        rnd = self.round()
        self.assertEqual([h["id"] for h in rnd["held"]], ["A"])
        self.assertIn("conflict in src/a/x.txt", rnd["held"][0]["why"])
        self.assertEqual((self.proj / "src/a/x.txt").read_text(), "from the lead\n")

    def test_a_branch_already_red_stops_the_round_and_blames_no_item(self):
        self.write("src/b/bad.txt", "1\n")
        self.save("red before the round")
        self.work("s/a", {"src/a/x.txt": "1\n"}, "A accepted: item 1")
        code, out = self.train()
        self.assertEqual(code, 1)
        self.assertIn("integ itself fails gate fast", out)
        self.assertEqual(self.round()["ejected"], [])
        self.assertFalse(self.has("src/a/x.txt"))

    def test_holds_outside_paths_and_overlaps_stay_out_until_the_lead_says(self):
        self.work("s/a", {"src/a/x.txt": "1\n", "README.md": "edited\n"}, "A accepted: item 1")
        self.work("s/b", {"src/b/y.txt": "1\n"}, "B accepted: item 1")
        self.run_cmd(st.cmd_set, id="B", owns=None, session=None, wake=None, model=None, effort=None, hold="waits for the owner's word on the palette", branch=None)
        self.save("hold")
        code, out = self.train(dry_run=True)
        self.assertEqual(code, 0)
        self.assertIn("held A: it changed README.md outside its paths", out)
        self.assertIn("held B: held by the lead: waits for the owner's word", out)
        self.assertIn("nothing to land", out)
        code, out = self.train("A", allow_outside=True)
        self.assertEqual(code, 0, out)
        self.assertTrue(self.has("src/a/x.txt"))
        self.assertFalse(self.has("src/b/y.txt"))

    def test_an_approved_patch_rides_the_round(self):
        g(self.proj, "checkout", "-q", "s/a")
        self.write("README.md", "x\nadded by A\n")
        patch = subprocess.run(["git", "-C", str(self.proj), "diff"], capture_output=True, text=True).stdout
        g(self.proj, "checkout", "-q", "--", "README.md")
        self.write(".brain/streams/patches/A-1-readme.patch", patch)
        g(self.proj, "add", "-A")
        g(self.proj, "commit", "-qm", "A: patch for the lead")
        g(self.proj, "checkout", "-q", "integ")
        code, out = self.board(check=False)
        self.assertIn("a patch waits for the lead", out)
        code, out = self.run_cmd(st.cmd_patch, file="A-1-readme.patch", apply=False, refuse=None, approve=True)
        self.assertEqual(code, 0, out)
        self.save("approve the patch")
        code, out = self.board(check=False)
        self.assertIn("1 approved patch(es) wait", out)
        code, out = self.train()
        self.assertEqual(code, 0, out)
        self.assertIn("added by A", (self.proj / "README.md").read_text())
        self.assertTrue(self.has(".brain/streams/patches/applied/A-1-readme.patch"))
        self.assertFalse(self.has(".brain/streams/patches/approved/A-1-readme.patch"))

    def test_lane_gates_name_the_short_gate_and_the_long_one_is_traced_later(self):
        self.manifest(gates=GATES, lane={"gates": ["fast"]})
        self.save("lane gates")
        good = tr.head(self.proj)
        c.append_jsonl(gate.gates_path(self.proj), {"gate": "full", "exit": 0, "commit": good, "kind": "command"})
        self.save("full gate green here")
        self.work("s/a", {"src/a/x.txt": "1\n"}, "A accepted: item 1")
        self.assertEqual(self.train()[0], 0)
        self.work("s/b", {"src/b/y.txt": "1\n"}, "B accepted: item 1", when="2026-12-01T10:40:00Z")
        self.work("s/c", {"src/c/slowbad.txt": "1\n"}, "C accepted: item 1", when="2026-12-01T10:50:00Z")
        self.work("s/a", {"src/a/x2.txt": "1\n"}, "A accepted: item 2", when="2026-12-01T10:55:00Z")
        code, out = self.train()                           # one round carries three items; only the short gate runs
        self.assertEqual(code, 0, out)
        self.assertIn("gates fast", out)
        self.assertNotIn("gate full", out)
        ok, why = gate.green_at_head(self.proj)          # a release still needs the long gate on this work
        self.assertFalse(ok)
        code, out = self.run_cmd(tr.cmd_culprit, gate="full", good=None, bad=None, max_runs=None, dry_run=False)
        self.assertEqual(code, 0, out)
        self.assertIn("Round: merge C", out)
        self.assertIn("owner: C", out)
        self.assertIn("nothing was reverted", out)

    def test_a_gate_that_passes_on_a_second_run_is_noted_as_flaky(self):
        flag = Path(tempfile.mkdtemp()) / "ran-once"
        self.manifest(gates=[{"id": "fast", "kind": "command", "command": f"test -e {flag} || {{ touch {flag}; echo FAIL flaky_test; exit 1; }}"}])
        self.save("flaky gate")
        self.work("s/a", {"src/a/x.txt": "1\n"}, "A accepted: item 1")
        code, out = self.train(retry=1)
        self.assertEqual(code, 0, out)
        self.assertIn("passed on the second run: flaky", out)
        self.assertEqual(self.round()["flaky"], ["fast"])

    def test_a_round_refuses_a_builder_branch_and_uncommitted_changes(self):
        self.work("s/a", {"src/a/x.txt": "1\n"}, "A accepted: item 1")
        self.write("README.md", "changed and not committed\n")
        self.board(check=False)                                         # rewrites BOARD.md: a record, committed by the round itself
        code, out = self.train()
        self.assertEqual(code, 1)
        self.assertIn("1 uncommitted change(s) here (first: README.md)", out)
        g(self.proj, "checkout", "-q", "--", "README.md")
        g(self.proj, "checkout", "-q", "s/a")
        code, out = self.train()
        self.assertEqual(code, 1)
        self.assertIn("A builder's accepted commit is its place in the round", out)
        g(self.proj, "checkout", "-q", "integ")
        self.manifest()
        self.save("no gates")
        code, out = self.train()
        self.assertEqual(code, 1)
        self.assertIn("proves nothing", out)


class CoordinatorTest(RoundCase):
    def setUp(self):
        super().setUp()
        self.add("CO", "s/co", [], role="coordinator")
        self.save("coordinator")
        g(self.proj, "branch", "s/co", "integ")

    def test_the_coordinator_runs_the_round_and_the_lead_lands_it(self):
        self.work("s/a", {"src/a/x.txt": "1\n"}, "A accepted: item 1")
        self.work("s/b", {"src/b/bad.txt": "1\n"}, "B accepted: item 1")
        g(self.proj, "checkout", "-q", "s/co")
        code, out = self.train()
        self.assertEqual(code, 0, out)
        self.assertIn("it waits on s/co", out)
        self.assertIn("brain stream land", out)
        self.assertFalse(self.has("src/a/x.txt"))                       # the integration branch has not moved
        self.assertTrue(self.has("src/a/x.txt", "s/co"))
        code, out = self.run_cmd(st.cmd_board, check=False, fetch=False, json=False, digest=True)
        self.assertIn("round 1 is green", out)                          # the coordinator's own digest says so
        g(self.proj, "checkout", "-q", "integ")
        code, out = self.board(check=False)
        self.assertIn("land round 1 (A; gates green", out.splitlines()[-1])
        self.assertNotIn("CO changed", out)                             # merges are not the coordinator's own edits
        self.write(".brain/STATE.md", "the lead checkpointed meanwhile\n")
        self.save("checkpoint")
        code, out = self.land()
        self.assertEqual(code, 0, out)
        self.assertIn("landed round 1: A (1)", out)
        self.assertIn("gates fast, full are green on this work (run by CO", out)
        self.assertIn("sent back B", out)
        self.assertTrue(self.has("src/a/x.txt"))
        ok, why = gate.green_at_head(self.proj)
        self.assertTrue(ok, why)
        code, out = self.land()
        self.assertEqual(code, 0)
        self.assertIn("already in integ", out)
        code, out = self.board(check=False)
        self.assertNotIn("land round", out)

    def test_a_second_round_before_the_first_is_landed_is_landed_with_it(self):
        self.work("s/a", {"src/a/x.txt": "1\n"}, "A accepted: item 1")
        g(self.proj, "checkout", "-q", "s/co")
        self.assertEqual(self.train()[0], 0)
        self.work("s/b", {"src/b/y.txt": "1\n", ".brain/streams/BOARD.md": "B's own copy of the board\n"}, "B accepted: item 1", back="s/co")
        self.board(check=False)                                        # an untracked board here; B committed its own
        code, out = self.train()
        self.assertEqual(code, 0, out)
        self.assertIn("round 2 on integ", out)
        self.assertIn("taking B (1)", out)                             # A is on this branch already
        self.assertIn("round 2 green: A (1), B (1)", out)
        rnd = self.round()
        self.assertEqual(rnd["base"], subprocess.run(["git", "-C", str(self.proj), "rev-parse", "integ"], capture_output=True, text=True).stdout.strip())
        g(self.proj, "checkout", "-q", "integ")
        code, out = self.land()
        self.assertEqual(code, 0, out)
        self.assertIn("landed round 2: A (1), B (1)", out)
        self.assertTrue(self.has("src/a/x.txt") and self.has("src/b/y.txt"))
        self.assertTrue(gate.green_at_head(self.proj)[0])

    def test_landing_is_refused_when_the_integration_branch_changed_product_files(self):
        self.work("s/a", {"src/a/x.txt": "1\n"}, "A accepted: item 1")
        g(self.proj, "checkout", "-q", "s/co")
        self.assertEqual(self.train()[0], 0)
        g(self.proj, "checkout", "-q", "integ")
        self.write("src/other.txt", "the lead changed the product\n")
        self.save("product change on the integration branch")
        code, out = self.land()
        self.assertEqual(code, 1)
        self.assertIn("its gate does not cover the result", out)
        self.assertFalse(self.has("src/a/x.txt"))
        code, out = self.land(anyway=True)
        self.assertEqual(code, 0, out)
        self.assertIn("gate record(s) not taken over: fast, full", out)
        ok, _ = gate.green_at_head(self.proj)
        self.assertFalse(ok)

    def test_a_red_round_says_why_and_lands_nothing(self):
        self.work("s/b", {"src/b/bad.txt": "1\n"}, "B accepted: item 1")
        g(self.proj, "checkout", "-q", "s/co")
        code, out = self.train()
        self.assertEqual(code, 1)
        self.assertIn("sent back B", out)
        g(self.proj, "checkout", "-q", "integ")
        code, out = self.land()
        self.assertEqual(code, 1)
        self.assertIn("round 1 landed nothing", out)
        self.assertIn("sent back B", out)


class OwnedIntegrationTest(RoundCase):
    """The integration branch belongs to the coordinator; the lead has its own branch."""

    def setUp(self):
        super().setUp()
        self.add("CO", "integ", [], role="coordinator")
        code, out = self.add("LEAD", "lead", [], role="lead")
        self.assertEqual(code, 0, out)
        self.save("coordinator owns the integration branch")
        g(self.proj, "branch", "lead", "integ")

    def test_the_leads_records_come_in_without_a_gate_and_its_product_changes_are_gated(self):
        self.work("lead", {".brain/DECISIONS.md": "| D-1 | a ruling |\n"}, "lead: a decision")
        self.work("s/a", {"src/a/x.txt": "1\n"}, "A accepted: item 1")
        code, out = self.train()
        self.assertEqual(code, 0, out)
        self.assertIn("merged the lead's records from lead", out)
        self.assertIn("round 1 green: A (1)", out)
        self.assertTrue(self.has(".brain/DECISIONS.md"))
        self.work("lead", {"docs/plan.md": "the plan\n"}, "lead: the plan")        # nobody's folder: the lead's
        self.work("lead", {"src/b/y.txt": "the lead edits B's folder\n"}, "lead: a fix")
        code, out = self.train(dry_run=True)
        self.assertIn("held LEAD: it changed src/b/y.txt which a stream owns", out)
        g(self.proj, "checkout", "-q", "lead")
        g(self.proj, "revert", "--no-edit", "HEAD")
        g(self.proj, "checkout", "-q", "integ")
        code, out = self.train()
        self.assertEqual(code, 0, out)
        self.assertIn("LEAD", out)
        self.assertTrue(self.has("docs/plan.md"))

    def test_a_new_lead_chat_takes_the_lead_branch_over_and_nothing_else_moves(self):
        code, out = self.run_cmd(st.cmd_set, id="LEAD", owns=None, session="s2", wake=None, model=None, effort=None, hold=None, branch="lead2")
        self.assertEqual(code, 0, out)
        self.assertIn("branch", out)
        self.assertEqual(st.load(self.proj)["integration"], "integ")
        code, out = self.run_cmd(st.cmd_set, id="A", owns=None, session=None, wake=None, model=None, effort=None, hold=None, branch="s/a2")
        self.assertEqual(code, 1)
        self.assertIn("only the lead's branch may change", out)


class RegistryMergeTest(RoundCase):
    def test_two_chats_changing_the_registry_merge_without_a_conflict(self):
        base = {"integration": "integ", "cap": 4, "streams": [{"id": "A", "opened": "t1", "session": "s1", "wake": ""}]}
        mine = {"integration": "integ", "cap": 5, "streams": [{"id": "A", "opened": "t1", "session": "s1", "wake": "", "hold": "wait"},
                                                              {"id": "B", "opened": "t2"}]}
        theirs = {"integration": "integ", "cap": 4, "streams": [{"id": "A", "opened": "t1", "session": "s2", "wake": "18:00"}]}
        out = st.merge_registry(base, mine, theirs)
        self.assertEqual(out["cap"], 5)
        a = out["streams"][0]
        self.assertEqual((a["session"], a["wake"], a["hold"]), ("s2", "18:00", "wait"))
        self.assertEqual([s["id"] for s in out["streams"]], ["A", "B"])

    def test_git_uses_the_driver_on_a_real_merge(self):
        g(self.proj, "checkout", "-q", "-b", "other", "integ")
        self.run_cmd(st.cmd_set, id="A", owns=None, session="successor", wake=None, model=None, effort=None, hold=None, branch=None)
        self.save("the coordinator records a successor")
        g(self.proj, "checkout", "-q", "integ")
        self.run_cmd(st.cmd_set, id="A", owns=None, session=None, wake="18:00 UTC", model=None, effort=None, hold=None, branch=None)
        self.save("the lead records a wake-up")
        r = subprocess.run(["git", "-C", str(self.proj), "merge", "--no-edit", "other"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        a = st.find(st.load(self.proj), "A")
        self.assertEqual((a["session"], a["wake"]), ("successor", "18:00 UTC"))
