import datetime
import unittest

import vacaciones


class PruebaQuedan(unittest.TestCase):
    def test_un_dia(self):
        self.assertEqual(vacaciones.quedan(datetime.date(2025, 12, 19)), 1)

    def test_bisiesto(self):
        self.assertEqual(vacaciones.quedan(datetime.date(2027, 12, 21)), 365)
