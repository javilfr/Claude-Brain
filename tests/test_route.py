"""Tests for engine/route.py: sizing on the labelled set, and the exact
assignment against brute force."""
import itertools
import json
import random
import unittest
from pathlib import Path

from engine import route

EVAL = Path(__file__).resolve().parents[1] / "evals" / "routing.jsonl"


def rows():
    return [json.loads(line) for line in EVAL.read_text(encoding="utf-8").splitlines() if line.strip()]


class Classify(unittest.TestCase):
    def test_eval_set_size_and_shape(self):
        data = rows()
        self.assertGreaterEqual(len(data), 70)
        for r in data:
            self.assertIn(r["tier"], (0, 1, 2, 3))
            self.assertTrue(r["text"].strip())

    def test_trigger_phrases_all_correct(self):
        for r in (r for r in rows() if r.get("trigger")):
            with self.subTest(text=r["text"]):
                got = route.classify(r["text"])
                self.assertEqual(got["tier"], r["tier"])
                if "class" in r:
                    self.assertEqual(got["task_class"], r["class"])

    def test_never_oversize_small_requests(self):
        for r in (r for r in rows() if r["tier"] <= 1):
            with self.subTest(text=r["text"]):
                self.assertLessEqual(route.classify(r["text"])["tier"], 1)

    def test_overall_accuracy(self):
        data = rows()
        hits = sum(route.classify(r["text"])["tier"] == r["tier"] for r in data)
        self.assertGreaterEqual(hits / len(data), 0.85, f"tier accuracy {hits}/{len(data)}")

    def test_resume_uses_recorded_tier(self):
        self.assertEqual(route.classify("Continue", {"tier": 3})["tier"], 3)
        self.assertEqual(route.classify("sigue", {})["tier"], 2)
        self.assertEqual(route.classify("start running", {"family": "knowledge"})["family"], "knowledge")

    def test_a_message_that_begins_with_continue_is_sized_like_the_bare_word(self):
        for more in ("Continue. Get everything in place first, tell me where we are, and then go on until everything is done.",
                     "Sigue. Ponlo todo en su sitio, dime dónde estamos y luego termina todo lo que falta.",
                     "Continúa y no pares hasta que todo lo que falta esté hecho de verdad", "Go on until all the open things are done and released"):
            for size in (2, 3):
                got = route.classify(more, {"tier": size})
                self.assertEqual((got["tier"], got["task_class"]), (size, "resume"), more)
        for other in ("The continue button is broken on the checkout page, please fix it today", "Continue button is broken on the checkout page, please fix it today",
                      "Sigue fallando el login cuando entro con mi correo de la universidad"):
            self.assertNotEqual(route.classify(other, {"tier": 3})["task_class"], "resume", other)

    def test_manifest_family_default(self):
        self.assertEqual(route.classify("make it shorter", {"family": "language"})["family"], "language")

    def test_typo_tolerance(self):
        self.assertEqual(route.classify("contniue")["task_class"], "resume")
        self.assertEqual(route.classify("trnaslate the whole website to japanese")["family"], "language")

    def test_a_question_followed_by_work_is_not_an_answer(self):
        # Final review 2026-11-11, D11.
        self.assertGreaterEqual(route.classify("can you explain how the scheduler works and then rebuild it")["tier"], 1)
        self.assertGreaterEqual(route.classify("explica como funciona y luego rehaz el modulo")["tier"], 1)
        self.assertEqual(route.classify("how do I fix this?")["tier"], 0)

    def test_new_finance_and_personal_rows_all_correct(self):
        new = [r for r in rows() if r.get("family") in ("finance", "personal") or "portfolio website" in r["text"]]
        self.assertGreaterEqual(len(new), 40)
        for r in new:
            with self.subTest(text=r["text"]):
                got = route.classify(r["text"])
                self.assertEqual((got["tier"], got["family"]), (r["tier"], r["family"]))
                if "class" in r:
                    self.assertEqual(got["task_class"], r["class"])

    def test_finance_routing(self):
        self.assertEqual(route.classify("What is the S&P 500 PE ratio today?")["family"], "finance")
        self.assertEqual(route.classify("What is the S&P 500 PE ratio today?")["tier"], 0)
        bt = route.classify("Backtest a 60/40 portfolio since 2000")
        self.assertEqual((bt["family"], bt["task_class"]), ("finance", "finance.backtest"))
        self.assertGreaterEqual(bt["tier"], 1)
        tool = route.classify("build me a portfolio tracker app")
        self.assertEqual((tool["tier"], tool["family"], tool["task_class"]), (2, "finance", "finance.tool"))
        self.assertEqual(route.classify("build a portfolio website for my photography")["family"], "software")

    def test_task_verbs_make_tasks_and_questions_stay_answers(self):
        for q in ("backtest a momentum strategy", "calcula mi hipoteca", "calculate my retirement savings",
                  "compare two index funds"):
            with self.subTest(q=q):
                self.assertGreaterEqual(route.classify(q)["tier"], 1)
        for q in ("should I invest in crypto?", "¿Qué es la inflación?", "how can I sleep better?"):
            with self.subTest(q=q):
                self.assertEqual(route.classify(q)["tier"], 0)

    def test_personal_classes(self):
        self.assertEqual(route.classify("make a study plan to learn guitar")["task_class"], "personal.learning")
        self.assertEqual(route.classify("plan a trip to Japan")["task_class"], "personal.advice")
        self.assertEqual(route.classify("build the whole travel journal: phases, waves, everything")["family"], "software")

    def test_exact_words_beat_one_edit_matches_for_family(self):
        # Found in the CB-202 trial: 'tests' matched 'tesis' (thesis) and a
        # Python tool was routed to long-form writing.
        for q in ("New project: a small command-line unit converter in Python (km/miles, kg/lb, C/F) with tests",
                  "New project: a Flask service with tests", "Build a CLI in Rust"):
            with self.subTest(q=q):
                self.assertEqual(route.classify(q)["family"], "software")
        self.assertEqual(route.classify("New project: a thesis on Roman roads")["family"], "knowledge")
        self.assertEqual(route.classify("Write my tesis chapter")["family"], "knowledge")


def brute_assign(tasks, budget):
    best = None
    for combo in itertools.product(*[range(len(t["options"])) for t in tasks]):
        cost = sum(t["options"][k]["cost"] for t, k in zip(tasks, combo))
        q = sum(t["options"][k]["quality"] for t, k in zip(tasks, combo))
        if cost <= budget and (best is None or q > best[0] + 1e-9 or (abs(q - best[0]) <= 1e-9 and cost < best[1])):
            best = (q, cost)
    return best


class Assign(unittest.TestCase):
    def test_matches_brute_force(self):
        for seed in range(60):
            r = random.Random(seed)
            tasks = [{"id": f"t{i}", "options": [
                {"model": m, "effort": e, "cost": r.randint(1, 30), "quality": round(r.random(), 3)}
                for m, e in r.sample([("haiku", "low"), ("sonnet", "medium"), ("opus", "medium"), ("opus", "high")],
                                     r.randint(1, 4))]} for i in range(r.randint(1, 5))]
            budget = r.randint(5, 90)
            got = route.assign(tasks, budget)
            ref = brute_assign(tasks, budget)
            with self.subTest(seed=seed):
                if ref is None:
                    self.assertFalse(got["feasible"])
                    self.assertEqual(got["cost"], sum(min(o["cost"] for o in t["options"]) for t in tasks))
                else:
                    self.assertTrue(got["feasible"])
                    self.assertAlmostEqual(got["quality"], ref[0], places=6)
                    self.assertEqual(got["cost"], ref[1])
                    self.assertEqual(sum(o["cost"] for o in got["choice"].values()), got["cost"])
                    self.assertLessEqual(got["cost"], budget)

    def test_large_budget_is_fast(self):
        tasks = [{"id": f"t{i}", "options": [{"model": "a", "effort": "low", "cost": 100_000 + i, "quality": 0.6},
                                             {"model": "b", "effort": "high", "cost": 400_000 + i, "quality": 0.9}]}
                 for i in range(40)]
        got = route.assign(tasks, 8_000_000)
        self.assertTrue(got["feasible"])
        self.assertLessEqual(got["cost"], 8_000_000)

    def test_bad_input(self):
        for tasks, budget in (([], 10), ([{"id": "a", "options": []}], 10),
                              ([{"id": "a", "options": [{"cost": 1.5, "quality": 1}]}], 10),
                              ([{"id": "a", "options": [{"cost": 1, "quality": 1}]}], -1)):
            with self.assertRaises(ValueError):
                route.assign(tasks, budget)


if __name__ == "__main__":
    unittest.main()
