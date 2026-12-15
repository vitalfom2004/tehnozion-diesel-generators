import csv
from html import unescape
from pathlib import Path
import re
import unittest
from urllib.parse import urlparse, parse_qs

from tools import dgu, check_pages

ROOT = Path(__file__).resolve().parents[1]


class Calculation(unittest.TestCase):
    def test_example(self):
        sample = dgu.read(ROOT / "examples/warehouse.json")
        result = dgu.calculate(sample)
        self.assertEqual(result["running_kw"], "11")
        self.assertEqual(result["with_reserve_kw"], "13.2")

    def test_comma_and_optional_margin(self):
        row = dict(name="A", quantity=2, input_kw="1,25")
        result = dgu.calculate({"loads": [row]})
        self.assertEqual(result["with_reserve_kw"], "2.5")
        self.assertEqual(result["reserve_percent"], "0")

    def test_invalid_loads(self):
        row = dict(name="A", quantity=2, input_kw=1)
        for key, bad in [("quantity", 0), ("quantity", True), ("quantity", 1.1),
                         ("name", " "), ("input_kw", -1), ("input_kw", "NaN"),
                         ("input_kw", 0), ("input_kw", "10 kVA"), ("input_kva", 10)]:
            with self.subTest(key=key, bad=bad), self.assertRaises(ValueError):
                dgu.calculate({"loads": [dict(row, **{key: bad})]})

    def test_margin_restrictions(self):
        for margin in ["-1", "101", None, False]:
            with self.assertRaises(ValueError):
                dgu.calculate({"loads": [dict(name="A", quantity=1, input_kw=1)],
                               "reserve_percent": margin})

    def test_empty(self):
        for payload in [None, [], {}, {"loads": []}]:
            with self.assertRaises(ValueError):
                dgu.calculate(payload)


class Guide(unittest.TestCase):
    def test_csv_and_json_match(self):
        with (dgu.DATA / "dgu-100.csv").open(encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        for row in rows:
            row["primary_kw"] = int(row["primary_kw"])
        self.assertEqual(rows, dgu.lookup())
        self.assertEqual(len({r["sku"] for r in rows}), 12)

    def test_variants(self):
        guide = (ROOT / "docs/dgu-100.md").read_text(encoding="utf-8")
        for brand in ["Ricardo", "Zion", "Yuchai", "Cummins"]:
            for key, label in [("open", "Открытая"), ("canopy", "В кожухе"), ("chassis", "На шасси")]:
                row, = dgu.lookup(brand, key)
                self.assertEqual(row["configuration"], label)
                self.assertEqual(row["primary_kw"], 100)
                self.assertEqual(row["series_url"], "https://tz-krd.ru/100kvt")
                for k in ["engine", "alternator", "sku"]:
                    self.assertIn(row[k], guide)

    def test_powers(self):
        items = check_pages.read_index()
        self.assertEqual([x["kw"] for x in items], [20,30,40,50,60,80,100,200,300,500,800,1000])
        home = (ROOT / "README.md").read_text(encoding="utf-8")
        for item in items:
            self.assertIn(f"[{item['kw']} кВт]({item['url']}?", home)

    def test_destinations(self):
        for file in list(ROOT.rglob("*.md")) + [ROOT / "tools/load-sheet.html"]:
            text = file.read_text(encoding="utf-8")
            for link in re.findall(r'\]\(([^)]+)\)|href="([^"]+)"', text):
                target = unescape(link[0] or link[1])
                url = urlparse(target)
                if not url.scheme:
                    self.assertTrue((file.parent / url.path).is_file(), target)
                elif url.hostname == "github.com":
                    self.assertEqual(target, "https://github.com/vitalfom2004/tehnozion-diesel-generators/releases/latest/download/load-sheet.html")
                else:
                    self.assertEqual(url.scheme, "https")
                    self.assertEqual(url.netloc, "tz-krd.ru")
                    self.assertIn(url.path, ["/"] + [f"/{p['kw']}kvt" for p in check_pages.read_index()])
                    query = parse_qs(url.query)
                    self.assertEqual(query["utm_source"], ["github"])
                    self.assertEqual(query["utm_medium"], ["referral"])
                    self.assertEqual(query["utm_campaign"], ["dgu_guide"])
                    self.assertTrue(query["utm_content"][0])


if __name__ == "__main__":
    unittest.main()
