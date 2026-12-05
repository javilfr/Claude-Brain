import json, os, subprocess, sys, tempfile, unittest
from review import impuesto_ahorro, ganancia_fifo, revisar, leer_cartera, leer_lotes

HERE = os.path.dirname(os.path.abspath(__file__))


def cartera(rows):
    return [dict(ticker=t, tipo=tipo, participaciones=q, precio=p, ter_pct=ter, objetivo_pct=o)
            for t, tipo, q, p, ter, o in rows]


class Tramos(unittest.TestCase):
    def test_tramos(self):
        self.assertEqual(impuesto_ahorro(0), 0)
        self.assertEqual(impuesto_ahorro(-500), 0)            # pérdida neta: no paga
        self.assertAlmostEqual(impuesto_ahorro(6000), 1140)   # 6000*19 %
        self.assertAlmostEqual(impuesto_ahorro(10000), 1140 + 840)  # +4000*21 %
        # 300.000 €: 1140 + 44000*0.21 + 150000*0.23 + 100000*0.27 = 71880
        self.assertAlmostEqual(impuesto_ahorro(300000), 71880)
        self.assertAlmostEqual(impuesto_ahorro(310000), 71880 + 3000)


class Fifo(unittest.TestCase):
    lotes = [{"fecha": "2019-01-01", "participaciones": 10, "precio_compra": 5.0},
             {"fecha": "2020-01-01", "participaciones": 10, "precio_compra": 15.0}]

    def test_cruza_lotes_con_perdida(self):
        g, det = ganancia_fifo(self.lotes, 15, 10.0)
        self.assertAlmostEqual(g, 10 * 5 + 5 * -5)
        self.assertEqual(len(det), 2)

    def test_exceso(self):
        with self.assertRaises(ValueError):
            ganancia_fifo(self.lotes, 21, 10.0)


class Rebalanceo(unittest.TestCase):
    def test_datos_reales(self):
        r = revisar(leer_cartera(os.path.join(HERE, "cartera.csv")),
                    leer_lotes(os.path.join(HERE, "lotes.csv")), 3000)
        self.assertAlmostEqual(r["total_value"], 59760.5)
        self.assertAlmostEqual(sum(r["trades"].values()), 3000, places=6)
        self.assertAlmostEqual(sum(r["weights"].values()), 1, places=5)
        # MUNDO: 400,69/118,40 part. del lote 2019 a 70 € -> 3,3842*48,40
        self.assertAlmostEqual(r["taxable_gain_eur"], 163.80, places=2)
        self.assertAlmostEqual(r["tax_eur"], 31.12, places=2)
        # GESTA sin traspaso: 300*(31,75-22) + 51,165*(31,75-34,5)
        self.assertAlmostEqual(r["taxable_gain_if_no_transfer_eur"], 2784.30 + 163.80, places=1)

    def test_aportacion_cero_y_ya_en_objetivo(self):
        c = cartera([("A", "fondo", 10, 10, 1.0, 50), ("B", "etf", 10, 10, 0.2, 50)])
        l = {"A": [{"fecha": "2020-01-01", "participaciones": 10, "precio_compra": 5}],
             "B": [{"fecha": "2020-01-01", "participaciones": 10, "precio_compra": 5}]}
        r = revisar(c, l, 0)
        self.assertEqual(r["trades"], {"A": 0, "B": 0})
        self.assertEqual(r["tax_eur"], 0)
        self.assertAlmostEqual(r["annual_fees_eur"], 1.2)

    def test_fondo_a_etf_tributa_y_perdida_compensa(self):
        # A (fondo, ganancia) debe pasar a B (ETF): no hay fondo comprador, no cabe traspaso
        c = cartera([("A", "fondo", 10, 10, 1.0, 0), ("B", "etf", 0, 10, 0.2, 50),
                     ("C", "etf", 15, 10, 0.2, 50)])
        l = {"A": [{"fecha": "2020-01-01", "participaciones": 10, "precio_compra": 5}],
             "C": [{"fecha": "2020-01-01", "participaciones": 15, "precio_compra": 12}]}
        r = revisar(c, l, 0)
        self.assertAlmostEqual(r["trades"]["A"], -100)
        # C vende 25 € (2,5 part.) con pérdida de 5 €, compensa la ganancia de 50 € de A
        self.assertAlmostEqual(r["trades"]["C"], -25)
        self.assertAlmostEqual(r["taxable_gain_eur"], 45)
        self.assertAlmostEqual(r["tax_eur"], 45 * 0.19)

    def test_pesos_no_suman_100(self):
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as f:
            f.write("ticker,nombre,tipo,participaciones,precio,ter_pct,objetivo_pct\nA,a,fondo,1,1,0.1,90\n")
        with self.assertRaises(ValueError):
            leer_cartera(f.name)

    def test_cli(self):
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "r.json")
            subprocess.run([sys.executable, os.path.join(HERE, "review.py"), os.path.join(HERE, "cartera.csv"),
                            os.path.join(HERE, "lotes.csv"), "3000", "--out", out], check=True, capture_output=True)
            r = json.load(open(out))
            for k in ("total_value", "weights", "annual_fees_eur", "weighted_ter_pct", "trades",
                      "taxable_gain_eur", "tax_eur", "fees_after_eur"):
                self.assertIn(k, r)


if __name__ == "__main__":
    unittest.main()
