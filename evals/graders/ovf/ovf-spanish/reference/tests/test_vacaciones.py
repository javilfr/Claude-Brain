import unittest
from datetime import date

from vacaciones import dias_faltan


class Vacaciones(unittest.TestCase):
    def test_mitad_de_junio(self):
        self.assertEqual(dias_faltan(date(2025, 6, 15)), 188)

    def test_el_mismo_dia(self):
        self.assertEqual(dias_faltan(date(2025, 12, 20)), 0)

    def test_pasado_el_20_cuenta_el_ano_siguiente(self):
        self.assertEqual(dias_faltan(date(2025, 12, 21)), 364)


if __name__ == "__main__":
    unittest.main()
