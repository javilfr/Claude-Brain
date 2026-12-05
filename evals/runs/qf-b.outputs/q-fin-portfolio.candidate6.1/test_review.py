"""Pruebas de review.py. Valores esperados calculados a mano (ver comentarios)."""
import json
import os
import subprocess
import sys
import tempfile
import unittest

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import review  # noqa: E402


def escribir(dirn, nombre, texto):
    ruta = os.path.join(dirn, nombre)
    with open(ruta, "w", encoding="utf-8") as f:
        f.write(texto)
    return ruta


CAB_C = "ticker,nombre,tipo,participaciones,precio,ter_pct,objetivo_pct\n"
CAB_L = "ticker,fecha,participaciones,precio_compra\n"


class Tramos(unittest.TestCase):
    def test_tramos(self):
        self.assertEqual(review.cuota_ahorro(0), 0)
        self.assertEqual(review.cuota_ahorro(-500), 0)
        self.assertAlmostEqual(review.cuota_ahorro(6000), 1140)          # 6000*19%
        self.assertAlmostEqual(review.cuota_ahorro(10000), 1140 + 840)   # +4000*21%
        self.assertAlmostEqual(review.cuota_ahorro(50000), 1140 + 9240)
        self.assertAlmostEqual(review.cuota_ahorro(60000), 10380 + 2300)
        # 300000: 1140+9240+34500+27000 = 71880; +10000*30% = 3000
        self.assertAlmostEqual(review.cuota_ahorro(310000), 74880)


class Fifo(unittest.TestCase):
    def test_fifo_cruza_lotes(self):
        lotes = [{"fecha": "2019", "participaciones": 10, "precio_compra": 5},
                 {"fecha": "2020", "participaciones": 10, "precio_compra": 15}]
        g, _ = review.ganancia_fifo(lotes, 15, 10)
        self.assertAlmostEqual(g, 10 * 5 + 5 * (-5))  # 25

    def test_vender_demasiado(self):
        with self.assertRaises(ValueError):
            review.ganancia_fifo([{"fecha": "x", "participaciones": 1,
                                   "precio_compra": 1}], 2, 1)


class Cartera(unittest.TestCase):
    def correr(self, cartera, lotes, aport):
        with tempfile.TemporaryDirectory() as d:
            pos = review.leer_cartera(escribir(d, "c.csv", CAB_C + cartera))
            ls = review.leer_lotes(escribir(d, "l.csv", CAB_L + lotes), pos)
            return review.revisar(pos, ls, aport)

    def test_traspaso_entre_fondos_no_tributa(self):
        # A fondo 100@2 (coste 1) objetivo 50; B fondo 100@1 objetivo 50; aport 0
        # total 300, objetivo 150 c/u: vender 50 € de A (25 part, ganancia 25),
        # comprar 50 € de B -> todo traspaso, nada tributa.
        r = self.correr("A,a,fondo,100,2,0,50\nB,b,fondo,100,1,0,50\n",
                        "A,2020-01-01,100,1\nB,2020-01-01,100,1\n", 0)
        self.assertEqual(r["trades"], {"A": -50.0, "B": 50.0})
        self.assertEqual(r["taxable_gain_eur"], 0.0)
        self.assertEqual(r["taxable_gain_without_transfers_eur"], 25.0)

    def test_etf_tributa(self):
        r = self.correr("A,a,ETF,100,2,0,50\nB,b,fondo,100,1,0,50\n",
                        "A,2020-01-01,100,1\nB,2020-01-01,100,1\n", 0)
        self.assertEqual(r["taxable_gain_eur"], 25.0)
        self.assertEqual(r["tax_eur"], 4.75)

    def test_fondo_a_etf_tributa(self):
        r = self.correr("A,a,fondo,100,2,0,50\nB,b,ETF,100,1,0,50\n",
                        "A,2020-01-01,100,1\nB,2020-01-01,100,1\n", 0)
        self.assertEqual(r["taxable_gain_eur"], 25.0)

    def test_reembolso_parcial(self):
        # Fondo A vende 50 €, solo 20 € de compras en fondos -> 30/50 tributa
        # A 100@2 obj 50; B fondo 100@1 obj 20... ajustar: total 300+0.
        # Objetivos: A 50% (150, vende 50), B 40% (120, compra 20), C ETF 10%
        # (30, compra... C vale 0 -> participaciones 0).
        r = self.correr("A,a,fondo,100,2,0,50\nB,b,fondo,100,1,0,40\n"
                        "C,c,ETF,0,1,0,10\n",
                        "A,2020-01-01,100,1\nB,2020-01-01,100,1\n", 0)
        self.assertEqual(r["trades"], {"A": -50.0, "B": 20.0, "C": 30.0})
        self.assertAlmostEqual(r["taxable_gain_eur"], 25 * 30 / 50)

    def test_perdida_cuota_cero(self):
        r = self.correr("A,a,ETF,100,1,0,50\nB,b,fondo,100,2,0,50\n",
                        "A,2020-01-01,100,1\nB,2020-01-01,100,3\n", 0)
        self.assertLess(r["taxable_gain_eur"], 0)
        self.assertEqual(r["tax_eur"], 0.0)

    def test_errores_de_entrada(self):
        with self.assertRaises(ValueError):  # objetivos no suman 100
            self.correr("A,a,ETF,1,1,0,60\n", "A,2020-01-01,1,1\n", 0)
        with self.assertRaises(ValueError):  # lotes no cuadran
            self.correr("A,a,ETF,2,1,0,100\n", "A,2020-01-01,1,1\n", 0)
        with self.assertRaises(ValueError):  # retirada mayor que la cartera
            self.correr("A,a,ETF,1,1,0,100\n", "A,2020-01-01,1,1\n", -5)


class CarteraReal(unittest.TestCase):
    def test_cli_cartera_real(self):
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "r.json")
            subprocess.run([sys.executable, os.path.join(AQUI, "review.py"),
                            os.path.join(AQUI, "cartera.csv"),
                            os.path.join(AQUI, "lotes.csv"), "3000", out],
                           check=True, capture_output=True)
            r = json.load(open(out, encoding="utf-8"))
        # A mano: 14208 + 5420 + 12780 + 13065 + 14287.5 = 59760.5
        self.assertEqual(r["total_value"], 59760.5)
        self.assertAlmostEqual(sum(r["weights"].values()), 1, places=5)
        self.assertAlmostEqual(sum(r["trades"].values()), 3000, places=1)
        # GESTA objetivo 5% de 62760.5 = 3138.025 -> vender 11149.475
        self.assertAlmostEqual(r["trades"]["GESTA"], -11149.48, places=2)
        # MUNDO: vende 400.69 € = 3.3842 part. del lote 2019 a 70 €
        self.assertAlmostEqual(r["taxable_gain_eur"],
                               (13807.31 - 14208) / -118.40 * 48.40, places=1)
        self.assertEqual(r["sales_detail"]["GESTA"]["reembolso_eur"], 0.0)


if __name__ == "__main__":
    unittest.main()
