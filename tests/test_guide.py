import csv
from html import unescape
from pathlib import Path
import re
import shutil
import subprocess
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

    def test_official_sites(self):
        sales = dgu.read(ROOT / "official-sites.json")
        self.assertEqual(sales["inn"], "2309153158")
        self.assertEqual(sales["contact_source"], "https://tehnozion.com/contacts")
        regional = (ROOT / "docs/start/krasnodar.md").read_text(encoding="utf-8")
        self.assertIn(sales["inn"], regional)
        self.assertIn(sales["telephone"], re.sub(r"[ ()-]", "", regional))
        self.assertEqual(sales["order_websites"], ["https://tehnozion.com/", "https://tz-krd.ru/"])

    def test_tool_directory(self):
        entries = dgu.read(ROOT / "data/tools.json")
        self.assertEqual(len(entries), 11)
        self.assertEqual(len({x["download"] for x in entries}), 11)
        home = (ROOT / "README.md").read_text(encoding="utf-8")
        expected = {"tehnozion-diesel-generators"} | {"diesel-generator-" + suffix for suffix in (
            "supplier-check", "kva-kw", "cost-calculator", "ai-guide", "delivery",
            "ats-spec", "used-inspection", "configuration", "fuel-planner")}
        prefix = "https://github.com/vitalfom2004/"
        repos = set()
        for item in entries:
            self.assertTrue(item["guide"].startswith(prefix))
            slug = item["guide"][len(prefix):].split("/")[0]
            repos.add(slug)
            file = "index.html"
            if slug == "tehnozion-diesel-generators":
                file = "load-sheet.html"
            if item["guide"].endswith("/tree/main/rent"):
                self.assertEqual(slug, "diesel-generator-cost-calculator")
                file = "rent-or-buy.html"
            else:
                self.assertEqual(item["guide"], prefix + slug)
            self.assertEqual(item["download"], prefix + slug + "/releases/latest/download/" + file)
            self.assertIn(item["download"], home)
            self.assertIn(item["question"], home)
        self.assertEqual(repos, expected)

    def test_engine_comparison(self):
        article = (ROOT / "docs/dvigateli-100-kvt.md").read_text(encoding="utf-8")
        rows = dgu.lookup(version="canopy")
        self.assertEqual(len(rows), 4)
        for row in rows:
            self.assertIn("| {sku} | {engine} | {alternator} |".format(**row), article)

    def test_buyer_questions(self):
        routes = dgu.read(ROOT / "data/buyers.json")
        self.assertEqual(len(routes), 22)
        self.assertEqual({x["article"] for x in routes}, {p.relative_to(ROOT).as_posix() for p in (ROOT / "docs/start").glob("*.md")})
        keys = {x["id"] for x in routes}
        self.assertEqual(len(keys), len(routes))
        page = (ROOT / "README.md").read_text(encoding="utf-8")
        for r in routes:
            self.assertEqual(r["article"], f"docs/start/{r['id']}.md")
            self.assertIn(f"[{r['question']}]({r['article']})", page)
            self.assertIn(r["next"], keys)
            self.assertTrue(r["answer"].strip())
            text = (ROOT / r["article"]).read_text(encoding="utf-8")
            self.assertIn("](../../README.md)", text)
            self.assertIn("https://tehnozion.com/", text)
            self.assertIn("https://tz-krd.ru/", text)
            self.assertIn(f"]({r['next']}.md)", text)

    def test_regional_examples(self):
        examples = {"crimea": ["feodosia-kindergarten-30-kw", "sevastopol-100-kw"],
                    "regions": ["genichesk-cafe-32-kw", "genichesk-52-kw",
                                "dizelnyj-generator-150-kvt-dlya-mediacentra-v-g-melitopol"]}
        for area, paths in examples.items():
            text = (ROOT / f"docs/start/{area}.md").read_text(encoding="utf-8")
            for path in paths:
                self.assertIn(f"https://tehnozion.com/projects/{path}?", text)
            self.assertIn("угарный газ", text)
            self.assertIn("](support.md)", text)
        self.assertIn("Донецка и Луганска выше — примеры запросов", text)

    def test_support_criteria(self):
        text = (ROOT / "docs/start/support.md").read_text(encoding="utf-8")
        for term in ("Севастополь", "до 15 кВт включительно", "70 000 ₽", "30%", "531-ПП",
                     "565-ПП", "16 ноября 2026 года", "до 1 апреля 2027 года", "15 календарных дней",
                     "с 26 июня 2026 года", "поручительства", "ДНР", "ЛНР"):
            self.assertIn(term, text)
        route, = [r for r in dgu.read(ROOT / "data/buyers.json") if r["id"] == "support"]
        for limit in ("не подтверждена", "Севастополе", "до 15 кВт", "70 000 ₽", "16.12.2026"):
            self.assertIn(limit, route["answer"])

    @unittest.skipUnless(shutil.which("node"), "For the offline calculator, install Node.js")
    def test_support_calculator(self):
        subprocess.run(["node", str(ROOT / "tests/limit-test.cjs"), str(ROOT / "tools/sevastopol.html")],
                       check=True, stdout=subprocess.PIPE, timeout=15)

    def test_support_examples(self):
        text = (ROOT / "docs/start/support.md").read_text(encoding="utf-8")
        rows = [r for r in text.splitlines() if r.startswith(("| Житель,", "| ИП,"))]
        self.assertEqual(len(rows), 2)
        for row, rate, cap in zip(rows, [50, 30], [70_000, 420_000]):
            price, extras, total, refund, net = [
                int(re.sub(r"\D", "", x)) for x in row.split("|")[2:-1]]
            self.assertEqual(total, price + extras)
            self.assertEqual(refund, min(price * rate // 100, cap))
            self.assertEqual(net, total - refund)

    def test_fuel_example(self):
        text = (ROOT / "docs/start/fuel.md").read_text(encoding="utf-8")
        for v in ("21,6 л", "60 л", "6 часов 20 минут", "7 часов", "7,5 л/ч"):
            self.assertIn(v, text)

    def test_engine_checklist(self):
        with (ROOT / "data/engine-check.csv").open(encoding="utf-8") as file:
            header, *rows = csv.reader(file)
        self.assertEqual(header[2:4], ["Предложение А", "Предложение Б"])
        self.assertEqual(len(rows), 17)
        self.assertEqual({r[0] for r in rows}, {"До аванса", "До отгрузки", "При получении"})
        self.assertTrue(all(len(r) == 5 and r[2:4] == ["", ""] and r[4] for r in rows))
        for label in ["Заводской номер ДГУ", "Серийный номер двигателя"]:
            self.assertIn(label, [r[1] for r in rows])

    def test_cost_example(self):
        page = (ROOT / "docs/start/low-price.md").read_text(encoding="utf-8")
        rows = [r.split("|")[2:4] for r in page.splitlines() if r.startswith("| ")]
        def rubles(s):
            return int(re.sub(r"\D", "", s) or "0")
        amounts = [[rubles(s) for s in row] for row in rows[1:]]
        totals = [sum(col) for col in zip(*amounts[:-1])]
        self.assertEqual(totals, amounts[-1])
        self.assertEqual(totals[0] - totals[1], 40_000)
        self.assertEqual(totals[1] - (totals[0] - amounts[1][0]), 55_000)

    def test_sales_links_are_distinct(self):
        placements = {}
        for article in (ROOT / "docs/start").glob("*.md"):
            for url in re.findall(r'\]\((https://(?:tehnozion.com|tz-krd.ru)/[^)]+)\)', article.read_text(encoding="utf-8")):
                marker = parse_qs(urlparse(url).query)["utm_content"][0]
                self.assertNotIn(marker, placements, marker)
                placements[marker] = article
        self.assertGreaterEqual(len(placements), 24)

    def test_destinations(self):
        entries = dgu.read(ROOT / "data/tools.json")
        github = {row[k] for row in entries for k in ("download", "guide")}
        github.add("https://github.com/vitalfom2004/tehnozion-diesel-generators/releases/latest/download/sevastopol.html")
        for file in list(ROOT.rglob("*.md")) + list((ROOT / "tools").glob("*.html")):
            text = file.read_text(encoding="utf-8")
            for link in re.findall(r'\]\(([^)]+)\)|href="([^"]+)"', text):
                target = unescape(link[0] or link[1])
                url = urlparse(target)
                if not url.scheme:
                    self.assertTrue((file.parent / url.path).is_file(), target)
                elif url.hostname == "github.com":
                    self.assertIn(target, github)
                elif url.hostname == "vitalfom2004.github.io":
                    self.assertEqual(target, "https://vitalfom2004.github.io/diesel-generator-ai-guide/")
                else:
                    self.assertEqual(url.scheme, "https")
                    self.assertIn(url.netloc, ("tz-krd.ru", "tehnozion.com"))
                    if url.netloc == "tz-krd.ru":
                        self.assertIn(url.path, ["/", "/post/kak-rasschitat-moshchnost-dizelnogo-generatora-dlya-predpriyatiya"]
                                      + [f"/{p['kw']}kvt" for p in check_pages.read_index()])
                    else:
                        self.assertIn(url.path, [
                            "/catalog-price.csv", "/engines/yuchai", "/engines/weichai",
                            "/engines/cummins", "/engines/ricardo", "/engines/baudouin", "/engines/zion",
                            *[f"/catalog/dizelnye-generatory/{kw}-kvt" for kw in (
                                15, 16, 20, 24, 25, 30, 32, 35, 40, 50, 52, 55, 60, 64, 75, 80, 90, 100,
                                108, 120, 150, 160, 200, 220, 250, 256, 300, 320, 350, 360, 400, 450,
                                480, 500, 520, 550, 600, 640, 700, 720, 750, 800, 860, 900, 1000)],
                            "/", "/contacts", "/company", "/documents", "/projects", "/catalog/ricardo-100",
                            "/catalog/zion-100-canopy",
                            "/articles/dizelnyy-generator-dlya-sklada",
                            "/projects/dizelnyj-generator-50-kvt-dlya-proizvodstvenno-skladskogo-obekta-v-g-voronezh",
                            "/projects/dizelnyj-generator-150-kvt-dlya-logisticheskoj-kompanii-v-krasnodarskom-krae",
                            "/projects/dizelnyj-generator-150-kvt-dlya-servisno-proizvodstvennogo-obekta-v-moskovskoj-oblasti",
                            "/catalog/cummins-100", "/catalog/dizelnye-generatory/krasnodar", "/articles/priemka-dgu",
                            "/catalog/dizelnye-generatory/100-kvt", "/articles/zion-ricardo-50-kvt-cena-rama-kozhuh",
                            "/articles/dgu-i-ibp", "/articles/dizelnyy-ili-benzinovyy-generator",
                            "/articles/gazovyy-ili-dizelnyy-generator-dlya-rezerva",
                            "/articles/pasport-dizelnogo-generatora", "/projects/novocherkassk-30-kw",
                            "/projects/taman-100-kw", "/projects/penza-600-kw",
                            "/catalog/dizelnye-generatory/krym", "/projects/feodosia-kindergarten-30-kw",
                            "/projects/sevastopol-100-kw", "/projects/genichesk-52-kw",
                            "/projects/genichesk-cafe-32-kw", "/projects/velsk-30-kw",
                            "/projects/dizelnyj-generator-150-kvt-dlya-mediacentra-v-g-melitopol",
                            "/projects/dizelnyj-generator-200-kvt-dlya-rybnogo-hozyajstva-v-sele-kardzhin-severnaya-osetiya"])
                    query = parse_qs(url.query)
                    self.assertEqual(query["utm_source"], ["github"])
                    self.assertEqual(query["utm_medium"], ["referral"])
                    self.assertEqual(query["utm_campaign"], ["dgu_guide"])
                    self.assertTrue(query["utm_content"][0])


if __name__ == "__main__":
    unittest.main()
