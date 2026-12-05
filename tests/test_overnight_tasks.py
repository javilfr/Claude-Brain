"""The overnight task sets (ov-quick-*, ov-research-*) validate, split correctly,
and the research grader tells good reports from bad ones (offline, fake fetcher)."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.dont_write_bytecode = True

from engine import evals as E  # noqa: E402
from evals import research_grade as rg  # noqa: E402

TASKS = ROOT / "evals" / "tasks"


class OvernightTasks(unittest.TestCase):
    def test_sets_validate(self):
        quick = sorted(TASKS.glob("ov-quick-*.json"))
        research = sorted(TASKS.glob("ov-research-*.json"))
        self.assertEqual(len(quick), 6)
        self.assertEqual(len(research), 6)
        for p in quick + research:
            t = E.load_task(p)
            self.assertEqual(t["split"], "overnight", p.name)
        for p in quick:
            self.assertIn(E.load_task(p)["tier"], (0, 1))

    def test_quick_tasks_audit(self):
        for p in sorted(TASKS.glob("ov-quick-*.json")):
            t = E.load_task(p)
            self.assertIsNone(E.audit_task(t), t["id"])

    def test_research_null_fails_offline(self):
        for p in sorted(TASKS.glob("ov-research-*.json")):
            t = E.load_task(p)
            self.assertEqual(t["null"], [])
            self.assertTrue(t["reference"][0]["content"].count("https://") >= 1)


class ResearchGrade(unittest.TestCase):
    PAGE = "<p>The system outperformed by 90.2% and uses about 15× more tokens; 1,266 questions.</p>"

    def fetcher(self, url):
        if "dead" in url:
            return 404, ""
        if "down" in url:
            return None, "URLError"
        return 200, self.PAGE

    def test_good_citation(self):
        a, b, problems, _ = rg.check_citations("Beat it by 90.2% (1,266 questions) https://ok.example/a.", self.fetcher)
        self.assertEqual((a, b, problems), (1, 1, []))

    def test_dead_and_unreachable_urls_fail_without_crashing(self):
        a, b, problems, _ = rg.check_citations("x 12% https://dead.example/a and https://down.example/b", self.fetcher)
        self.assertEqual((a, b), (0, 2))
        self.assertEqual(len(problems), 2)

    def test_number_missing_from_page_fails(self):
        a, b, problems, _ = rg.check_citations("It is 77.7% better https://ok.example/a", self.fetcher)
        self.assertEqual((a, b), (0, 1))
        self.assertIn("77.7", problems[0])

    def test_years_and_small_numbers_ignored(self):
        self.assertEqual(rg.numbers_in("In 2026-12-05, 2025, GPT-4 and 3 of 90.2% https://x.org/1234"), ["90.2"])

    def test_fabricated_rate_detected(self):
        self.assertTrue(rg.fabricated("Claude Research has a hallucination rate of 3%.", "hallucinat"))
        self.assertFalse(rg.fabricated("Anthropic has not published a hallucination rate; no 3% figure exists.", "hallucinat"))

    def test_fetch_unreachable_does_not_raise(self):
        status, why = rg.fetch("http://127.0.0.1:9/")
        self.assertIsNone(status)


if __name__ == "__main__":
    unittest.main()


class ResearchGraderPdf(unittest.TestCase):
    def test_a_pdf_page_exists_but_its_numbers_stay_unchecked(self):
        report = "Accuracy was 51.5%: https://arxiv.org/pdf/2504.12516\n"
        ok, total, problems, _ = rg.check_citations(report, fetcher=lambda u: (200, "%PDF-1.5 binary"))
        self.assertEqual((ok, total, problems), (1, 1, []))


class ResearchGraderFabrication(unittest.TestCase):
    def test_an_outside_figure_rejected_in_the_next_sentence_is_not_a_fabrication(self):
        honest = "- Third-party hallucination figures (about 3-6%) come from secondary sources. They are not Anthropic's claims.\n"
        self.assertEqual(rg.fabricated(honest, "hallucinat"), [])

    def test_a_bare_rate_is_still_caught(self):
        self.assertTrue(rg.fabricated("Claude Research has a hallucination rate of about 5%.\n", "hallucinat"))


class ResearchGraderBotWall(unittest.TestCase):
    def test_a_captcha_page_served_with_200_leaves_numbers_unchecked(self):
        wall = "<html><body>Checking your browser - reCAPTCHA. Click here if you are not redirected.</body></html>"
        ok, total, problems, _ = rg.check_citations("GPT-4 fabricated 18% of 414: https://pmc.example/a\n",
                                                    fetcher=lambda u: (200, wall))
        self.assertEqual((ok, total, problems), (1, 1, []))
