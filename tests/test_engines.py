import json
import subprocess
import sys
import unittest

from tools import engines


class EngineCatalog(unittest.TestCase):
    def test_catalog_integrity(self):
        rows = engines.lookup()
        self.assertEqual(len(rows), 465)
        self.assertEqual(len({r["sku"] for r in rows}), len(rows))
        self.assertEqual(len({r["kw"] for r in rows}), 45)
        self.assertEqual({r["brand"] for r in rows}, set(engines.BRANDS))
        self.assertEqual({r["configuration"] for r in rows}, set(engines.VERSIONS))
        for row in rows:
            with self.subTest(sku=row["sku"]):
                self.assertGreater(row["kw"], 0)
                self.assertTrue(row["engine"].strip() and row["alternator"].strip())
                sku = f"{row['brand']}-{row['kw']}-{row['configuration']}".upper()
                self.assertEqual(row["sku"], sku)
                slug = sku.lower().removesuffix("-open")
                self.assertEqual(row["product_url"], "https://tehnozion.com/catalog/" + slug)

    def test_aliases(self):
        for name, brand in [("Ючай", "Yuchai"), ("вИчАй", "Weichai"),
                            ("Вейчай", "Weichai"), ("КАММИНС", "Cummins"),
                            ("Рикардо", "Ricardo"), ("Зион", "Zion"),
                            ("Бодуэн", "Baudouin"), ("Баудуин", "Baudouin")]:
            with self.subTest(name=name):
                self.assertEqual(engines.lookup(name), engines.lookup(brand.lower()))

    def test_exact_engine_can_have_more_than_one_rating(self):
        rows = engines.lookup(engine="yc4a140l-d25", version="open")
        self.assertEqual({r["kw"] for r in rows}, {80, 100})
        self.assertEqual(engines.lookup(engine="YC4A140L"), [])
        self.assertEqual(engines.lookup("Weichai", 30), [])
        self.assertEqual(engines.lookup("Cummins", 100, engine="YC4A140L-D25"), [])

    def cli(self, *args):
        return subprocess.run([sys.executable, "-B", engines.__file__, *args],
                              capture_output=True, text=True)

    def test_combined_filters(self):
        result = self.cli("--brand", "Ючай", "--kw", "100", "--version", "canopy",
                          "--engine", "YC4A140L-D25", "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        row, = json.loads(result.stdout)
        self.assertEqual(row["sku"], "YUCHAI-100-CANOPY")
        self.assertEqual(row["kw"], 100)
        self.assertEqual(row["alternator"], "WHB-100")
        text = self.cli("--brand", "Ючай", "--kw", "100", "--version", "canopy")
        self.assertEqual(text.returncode, 0, text.stderr)
        self.assertIn("100 кВт · в кожухе", text.stdout)
        self.assertIn(row["product_url"], text.stdout)

    def test_no_silent_substitution(self):
        args = ("--brand", "Вичай", "--kw", "30")
        self.assertEqual(json.loads(self.cli(*args, "--json").stdout), [])
        self.assertIn("Точных совпадений", self.cli(*args).stdout)
        for option, value in [("--kw", "0"), ("--brand", "Юч"), ("--engine", "  "),
                              ("--version", "box")]:
            with self.subTest(option=option):
                result = self.cli(option, value)
                self.assertEqual(result.returncode, 2)
                self.assertFalse(result.stdout)


if __name__ == "__main__":
    unittest.main()
