"""Integrity checks for the buyer's RFQ and sales directory."""
import csv
import json
from pathlib import Path
import re
import subprocess
import sys
import unittest

from tools import dgu

ROOT = Path(__file__).resolve().parents[1]
GUIDES = ROOT / "docs/start"


def article(key):
    return (GUIDES / (key + ".md")).read_text(encoding="utf-8")


class Procurement(unittest.TestCase):
    def test_sales_identity(self):
        response = subprocess.check_output(
            [sys.executable, "-B", str(ROOT / "tools/dgu.py"), "contacts"],
            cwd=ROOT / "tests", timeout=10)
        sales = dgu.read(ROOT / "official-sites.json")
        self.assertEqual(json.loads(response), sales)
        self.assertEqual(sales["telephone"], "+79282089402")
        self.assertEqual(sales["ogrn"], "1162375052707")
        self.assertEqual(sales["email"], "info@tehnozion.com")
        text = article("sales-contacts")
        for key in ["organization", "inn", "ogrn", "email", "telephone", "contact_source"]:
            self.assertIn(sales[key], text)
        self.assertIn("Краснодар, ул. Тополиная, д. 19", text)
        for key in ("business-russia", "price-100-delivered", "warehouse-procurement"):
            self.assertIn("](sales-contacts.md)", article(key))
            self.assertIn(sales["telephone"], re.sub(r"[ ()-]", "", article(key)))

    def test_published_domains_and_phone_numbers(self):
        allowed = {"github.com", "vitalfom2004.github.io", "tehnozion.com", "tz-krd.ru"}
        files = [ROOT / "README.md", ROOT / "official-sites.json"]
        files.extend((ROOT / "docs").rglob("*.md"))
        files.extend((ROOT / "data").glob("*.*"))
        files.extend((ROOT / "tools").glob("*.html"))
        phone = re.compile(r"(?<!\d)(?:\+?7|8)(?:[\s().–-]*[0-9]){10}(?!\d)")
        for file in files:
            with self.subTest(file=file.name):
                text = file.read_text(encoding="utf-8")
                hosts = re.findall(r"\b(?:[a-z0-9-]+[.])+(?:ru|com|io|рф)\b", text.lower())
                self.assertFalse(set(hosts) - allowed)
                for number in phone.findall(text):
                    self.assertEqual(re.sub(r"\D", "", number), "79282089402")

    def test_quote_fields(self):
        with (dgu.DATA / "quote-comparison.csv").open(encoding="utf-8", newline="") as src:
            header, *rows = csv.reader(src)
        self.assertEqual(header[2:4], ["Предложение А", "Предложение Б"])
        self.assertEqual(len(rows), 21)
        self.assertTrue(all(len(r) == 5 and r[2:4] == ["", ""] and r[4] for r in rows))
        self.assertEqual(len({r[1] for r in rows}), len(rows))
        self.assertEqual(sum(r[0] == "Сумма в рублях" for r in rows), 8)
        for key in ["business-russia", "warehouse-procurement", "price-100-delivered"]:
            self.assertIn("](../../data/quote-comparison.csv)", article(key))

    def test_quote_example(self):
        text = article("price-100-delivered")
        offers = [s for s in text.splitlines() if s.startswith("| ")][4:]
        def amounts(row):
            return [int(re.sub(r"\D", "", s)) for s in row.split("|")[2:4]]
        a, b = amounts(offers[0])
        transport = int(offers[1].split("|")[2].replace(" ", ""))
        self.assertIn("Уточнить", offers[2])
        self.assertEqual(amounts(offers[3]), [a + transport, b])
        diff = b - a - transport
        self.assertEqual(diff, 18000)
        for amount in (diff, a + transport + 12000, diff - 12000,
                       a + transport + 25000, 25000 - diff):
            self.assertIn(f"{amount:,} ₽".replace(",", " "), text)
        for version in ("open", "canopy"):
            model, = dgu.lookup("zion", version)
            for key in ("sku", "engine", "alternator"):
                self.assertIn(model[key], text)

    def test_warehouse_example(self):
        text = article("warehouse-procurement")
        fields = [line.split("|")[3:5] for line in text.splitlines() if line.startswith("| ")][1:7]
        for col in (0, 1):
            values = [float(row[col].split("=")[-1].strip(" *").replace(",", ".")) for row in fields]
            self.assertEqual(sum(values[:-1]), values[-1])
