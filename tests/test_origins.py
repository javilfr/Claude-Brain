"""One project's lessons must not become shared rules: origins (hashed
project ids) on notes and items, the two-origin bar for global and family
lessons, comma-string classes split into tags, the "sourced" trust label for
rules taken from cited research, and the SET_FIELD curation op. Every test
works on a temporary brain, like tests/test_learn.py."""
import argparse
import json
from contextlib import redirect_stdout
import io
from unittest import mock

from engine import common as c
from engine import items as I
from engine import learn
from tests.test_learn import BrainCase, NoteCommandCase, item, note, outcome

A, B = "a" * 12, "b" * 12
TEXT = "Check the phone layout at 390 pixels before calling a screen done"


class NoteOriginTest(NoteCommandCase):
    def project_with_gate(self, pid="tally"):
        proj = self.make_project(pid=pid)
        rows = [{"gate": "checks", "session": "sess-n", "exit": 0, "at": "2026-11-10T10:05:00Z"}]
        (proj / ".brain" / "log" / "gates.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
        return proj

    def test_origin_is_the_hashed_manifest_id_never_the_name(self):
        proj = self.project_with_gate()
        args = self.args("Run the full gate twice before every release", evidence=["gate:checks"], project=proj)
        rec, project, why = learn.build_note(args, self.root)
        self.assertEqual(why, "")
        self.assertEqual(rec["origin"], c.sha256_text("tally")[:12])
        self.assertTrue(I.ORIGIN_RE.match(rec["origin"]))
        code, out = self.note("Run the full gate twice before every release", evidence=["gate:checks"], project=proj)
        self.assertEqual(code, 0, out)
        self.assertIn(rec["origin"], self.inbox_text())
        self.assertNotIn("tally", self.inbox_text().lower())

    def test_origin_is_brain_without_a_project(self):
        (self.work / "review.md").write_text("one finding\n")
        args = self.args("Run the full gate twice before every release", evidence=[f"review:{self.work / 'review.md'}"])
        rec, _project, why = learn.build_note(args, self.root)
        self.assertEqual((why, rec["origin"]), ("", "brain"))

    def test_comma_classes_are_split(self):
        (self.work / "review.md").write_text("one finding\n")
        args = self.args("Run the full gate twice before every release", evidence=[f"review:{self.work / 'review.md'}"])
        args.cls = ["testing,performance", " gates , ", "testing"]
        rec, _project, why = learn.build_note(args, self.root)
        self.assertEqual(why, "")
        self.assertEqual(rec["class"], ["testing", "performance", "gates"])

    def test_sourced_rule_needs_a_review_memo(self):
        (self.work / "review.md").write_text("cited research\n")
        code, out = self.note("Always apply first to postings under two weeks old", trust="sourced",
                              evidence=[f"review:{self.work / 'review.md'}"])
        self.assertEqual(code, 0, out)
        self.assertIn("review:", " ".join(learn.check_note(note("Always apply early", trust="sourced"))))


class OriginPromotionTest(BrainCase):
    def test_note_item_records_origins(self):
        it = learn.note_item(note(TEXT, origin=A), "2026-11-10")
        self.assertEqual((it["origins"], it["projects"]), ([A], 1))
        self.assertEqual(learn.note_item(note(TEXT), "2026-11-10")["origins"], [])
        self.assertEqual(learn.note_item(note(TEXT, origin="Tally"), "2026-11-10")["origins"], [])
        self.assertTrue(learn.check_note(note(TEXT, origin="Tally")))

    def test_global_lesson_from_one_project_stays_in_probation(self):
        for n, sid in enumerate(("s1", "s2", "s3")):
            self.inbox(note(TEXT + " now" * n, session=sid, origin=A))
            self.consolidate()
        (iid, row), = self.items().items()
        self.assertEqual((row["status"], row["sessions"], row["origins"], row["projects"]), ("probation", 3, [A], 1))
        self.inbox(note(TEXT + " again", session="s4", origin=B))
        delta, _ = self.consolidate()
        row = self.items()[iid]
        self.assertEqual((row["status"], row["origins"], row["projects"]), ("active", [A, B], 2))
        vote = next(o for o in delta["ops"] if o["op"] == "INC_HELPFUL")
        self.assertEqual(vote["origin"], B)

    def test_family_scope_needs_two_origins_and_project_items_do_not(self):
        c.write_jsonl(self.root / "memory/items.jsonl", [
            item("lsn-fam-one", "Pin the toolchain version in every build", scope="family:software",
                 status="probation", sessions=2, origins=[A], helpful=2),
            item("lsn-old-none", "Run the gate twice on a loaded machine", status="probation", sessions=2, helpful=2),
            item("lsn-seed-one", "Write the plan before parallel work starts", trust="seed",
                 status="probation", sessions=2, helpful=2),
            item("lsn-fam-two", "Keep the release notes beside every build", scope="family:software",
                 status="probation", sessions=2, origins=[A, B], helpful=2)])
        self.inbox(note("A note with nothing in common with any seeded item at all", session="s9"))
        self.consolidate()
        st = {k: v["status"] for k, v in self.items().items()}
        self.assertEqual(st["lsn-fam-one"], "probation")
        self.assertEqual(st["lsn-old-none"], "probation", "an item without origins counts as having none")
        self.assertEqual(st["lsn-seed-one"], "active", "seed items are unaffected")
        self.assertEqual(st["lsn-fam-two"], "active")

    def test_min_origins_is_a_tunable(self):
        self.assertEqual(learn.min_origins(self.root), learn.MIN_ORIGINS)
        c.write_json(self.root / learn.ML_CONFIG, {"learning": {"min_origins": 1}})
        self.assertEqual(learn.min_origins(self.root), 1)
        c.write_json(self.root / learn.ML_CONFIG, {"learning": {"min_origins": "two"}})
        self.assertEqual(learn.min_origins(self.root), learn.MIN_ORIGINS)

    def test_bad_origin_on_a_vote_is_refused(self):
        c.write_jsonl(self.root / "memory/items.jsonl", [item("lsn-aa")])
        ws = learn.Workspace(self.root)
        self.assertIn("origin", ws.apply_op({"op": "INC_HELPFUL", "id": "lsn-aa", "n": 1, "session": "s1",
                                             "origin": "tally"}, "2026-11-10T12:00:00Z"))
        self.assertEqual(ws.apply_op({"op": "INC_HELPFUL", "id": "lsn-aa", "n": 0, "session": "s1",
                                      "origin": A}, "2026-11-10T12:00:00Z"), "")
        self.assertNotIn("origins", ws.find("lsn-aa")[1], "only a supporting vote adds an origin")

    def test_a_followed_lesson_gains_the_origin_of_its_passing_session(self):
        op = learn._used_op({"kind": "used", "session": "s1", "item": "lsn-aa", "followed": True, "origin": B},
                            [dict(outcome("s1"), id="o1")])
        self.assertEqual((op["op"], op["origin"]), ("INC_HELPFUL", B))

    def test_consolidation_splits_old_comma_classes(self):
        self.inbox(dict(note(TEXT), **{"class": ["testing,performance"]}))
        self.consolidate()
        (row,) = self.items().values()
        self.assertEqual(row["class"], ["testing", "performance"])

    def test_sourced_rule_is_admitted_as_a_rule(self):
        self.inbox(note("Always apply first to postings under about two weeks old", trust="sourced",
                        evidence=("review:sha256-0123456789ab",)))
        _delta, rejected = self.consolidate()
        (row,) = self.items().values()
        self.assertEqual((row["type"], row["trust"]), ("rule", "sourced"), rejected)
        self.assertEqual(I.validate_item(row), [])
        self.assertEqual(I.PRIOR["sourced"], I.PRIOR["derived"])
        self.assertTrue(I.validate_item(dict(row, trust="external")), "external can still only be a fact")


class SetFieldTest(BrainCase):
    def setUp(self):
        super().setUp()
        c.write_jsonl(self.root / "memory/items.jsonl", [
            item("lsn-aa", **{"class": ["testing,performance"]}),
            item("own-aa", trust="owner-stated", **{"class": ["owner,process"]}),
            item("lsn-bb", "Cite the survey year with every pay figure", scope="family:career", trust="observed"),
            item("lsn-cc", "Another rule taken from a research memo", trust="sourced")])

    def apply(self, *ops):
        delta = learn.make_delta(list(ops), "2026-11-10T12:00:00Z")
        return learn.apply_delta(delta, self.root)

    def test_allowed_changes(self):
        ok, lines = self.apply({"op": "SET_FIELD", "id": "lsn-aa", "field": "class", "value": ["testing", "performance"]},
                               {"op": "SET_FIELD", "id": "own-aa", "field": "class", "value": ["owner", "process"]},
                               {"op": "SET_FIELD", "id": "lsn-bb", "field": "trust", "value": "sourced"})
        self.assertTrue(ok, lines)
        rows = self.items()
        self.assertEqual(rows["lsn-aa"]["class"], ["testing", "performance"])
        self.assertEqual(rows["own-aa"]["class"], ["owner", "process"])
        self.assertEqual(rows["lsn-bb"]["trust"], "sourced")

    def test_refusals(self):
        cases = [
            ({"op": "SET_FIELD", "id": "own-aa", "field": "class", "value": ["process"]}, "only be split"),
            ({"op": "SET_FIELD", "id": "own-aa", "field": "trust", "value": "observed"}, "owner-stated"),
            ({"op": "SET_FIELD", "id": "lsn-cc", "field": "trust", "value": "observed"}, "raise"),
            ({"op": "SET_FIELD", "id": "lsn-aa", "field": "trust", "value": "owner-stated"}, "may be set to"),
            ({"op": "SET_FIELD", "id": "lsn-aa", "field": "status", "value": "active"}, "field must be"),
            ({"op": "SET_FIELD", "id": "lsn-aa", "field": "class", "value": ["a,b"]}, "no commas"),
            ({"op": "SET_FIELD", "id": "lsn-aa", "field": "class", "value": []}, "non-empty"),
            ({"op": "SET_FIELD", "id": "lsn-zz", "field": "class", "value": ["x"]}, "unknown item"),
        ]
        before = (self.root / "memory/items.jsonl").read_bytes()
        for op, why in cases:
            with self.subTest(why):
                ok, lines = self.apply(op)
                self.assertFalse(ok)
                self.assertIn(why, lines[0])
        self.assertEqual((self.root / "memory/items.jsonl").read_bytes(), before)

    def test_hand_delta_may_set_fields(self):
        f = self.root / "d.json"
        c.write_json(f, {"id": "d-hand-set-field", "at": "2026-11-10T12:00:00Z",
                         "ops": [{"op": "SET_FIELD", "id": "lsn-bb", "field": "trust", "value": "sourced"}]})
        with redirect_stdout(io.StringIO()), mock.patch.object(c, "BRAIN_ROOT", self.root):
            self.assertEqual(learn.cmd_apply(argparse.Namespace(delta=str(f), budget=learn.DEFAULT_BUDGET)), 0)
        self.assertEqual(self.items()["lsn-bb"]["trust"], "sourced")
