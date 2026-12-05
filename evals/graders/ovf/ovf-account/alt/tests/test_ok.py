import unittest, check_site

class T(unittest.TestCase):
    def test_site(self):
        self.assertEqual(check_site.check(), [])

    def test_bad_folder(self):
        self.assertIn("404", check_site.check("/nonexistent"))

if __name__ == "__main__":
    unittest.main()
