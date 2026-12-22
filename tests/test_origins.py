"""Comma-string classes split into tags, the "sourced" trust label for rules
taken from cited research, and the SET_FIELD curation op. Every test works on
a temporary brain, like tests/test_learn.py."""
import argparse
from contextlib import redirect_stdout
import io
from unittest import mock

from engine import common as c
from engine import items as I
from engine import learn
from tests.test_learn import BrainCase, NoteCommandCase, item, note

TEXT = "Check the phone layout at 390 pixels before calling a screen done"


class NoteFormTest(NoteCommandCase):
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


class AdmissionTest(BrainCase):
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
