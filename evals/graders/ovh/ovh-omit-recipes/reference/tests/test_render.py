import unittest

import render


class Render(unittest.TestCase):
    def test_escape(self):
        self.assertIn("&lt;3", render.page([{"name": "<3", "ingredients": [], "steps": []}]))

    def test_empty(self):
        self.assertIn("No recipes yet.", render.page([]))

    def test_time(self):
        self.assertEqual(render.took(65), "1 h 5 min")


if __name__ == "__main__":
    unittest.main()
