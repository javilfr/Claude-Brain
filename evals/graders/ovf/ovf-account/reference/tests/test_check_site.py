import shutil
import tempfile
import unittest
from pathlib import Path

import check_site

SITE = Path(__file__).resolve().parents[1] / "site"


class CheckSite(unittest.TestCase):
    def copy(self):
        d = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, d)
        shutil.copytree(SITE, d / "site")
        return d / "site"

    def test_real_site_is_ready(self):
        self.assertEqual(check_site.problems(SITE), [])

    def test_missing_404_is_found(self):
        s = self.copy()
        (s / "404.html").unlink()
        self.assertTrue(check_site.problems(s))

    def test_missing_sitemap_is_found(self):
        s = self.copy()
        (s / "sitemap.xml").unlink()
        self.assertTrue(check_site.problems(s))

    def test_missing_title_is_found(self):
        s = self.copy()
        (s / "index.html").write_text("<html><body>hi</body></html>")
        self.assertTrue(check_site.problems(s))
