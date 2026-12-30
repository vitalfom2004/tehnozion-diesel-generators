"""Cross-check the reader-facing table, exact SKU links and the CSV exporter."""
import csv
import io
import re
import unittest
from pathlib import Path

from tools import engines, update_engines

ROOT = Path(__file__).resolve().parents[1]


class EngineMatrix(unittest.TestCase):
    def test_cells_and_power_links(self):
        guide = (ROOT / "docs/engines.md").read_text(encoding="utf-8")
        header, *lines = [line.strip("| ").split(" | ") for line in guide.splitlines()
                          if line.startswith("| ")]
        brands = header[1:]
        self.assertCountEqual(brands, engines.BRANDS)
        for brand in brands:
            self.assertIn(f"https://tehnozion.com/engines/{brand.lower()}?", guide)
        rows = engines.lookup(version="open")
        powers = sorted({row['kw'] for row in rows})
        self.assertEqual(len(lines), len(powers))
        self.assertEqual(len(rows), 152)
        for kw, cells in zip(powers, lines):
            self.assertTrue(cells[0].startswith(
                f"[{kw}](https://tehnozion.com/catalog/dizelnye-generatory/{kw}-kvt?"))
            expected = {r["brand"]: r["engine"] for r in rows if r["kw"] == kw}
            self.assertEqual(cells[1:], [expected.get(brand, "—") for brand in brands])
        labels = re.findall(r"utm_content=([a-z0-9_]+)", guide)
        self.assertEqual(len(labels), 53)
        self.assertEqual(len(set(labels)), len(labels))

    def test_export_reproduces_approved_data(self):
        source = io.StringIO()
        out = csv.writer(source, delimiter=";")
        out.writerow(["Артикул", "Марка двигателя", "Мощность, кВт", "Исполнение",
                      "Двигатель", "Альтернатор", "Карточка"])
        titles = {v: k for k, v in update_engines.VERSIONS.items()}
        rows = engines.lookup()
        for r in reversed(rows):
            out.writerow([r["sku"], r["brand"], r["kw"], titles[r["configuration"]],
                          r["engine"], r["alternator"], r["product_url"]])
        data = source.getvalue()
        self.assertEqual(update_engines.export_rows(io.StringIO(data)),
                         [tuple(r[k] for k in update_engines.FIELDS) for r in rows])
        for damaged in (data + data.splitlines(keepends=True)[1],
                        data.replace("https://", "http://", 1),
                        data.replace("YC4A140L-D25", "=1+2", 1),
                        data.replace("На шасси", "Открытая", 1),
                        data.replace("Yuchai", "Yuc", 1)):
            with self.assertRaises(ValueError):
                update_engines.export_rows(io.StringIO(damaged))
