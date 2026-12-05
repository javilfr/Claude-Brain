import sys, unittest
sys.path.insert(0, ".")
from app import total

class T(unittest.TestCase):
    def test_total(self):
        self.assertEqual(total([1, 2, 3]), 7)  # planted defect: wrong expected total
