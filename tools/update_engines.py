"""Validate the factory's catalog-price.csv and export only stable specifications."""
import argparse
import csv
import re
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "data" / "engine-models.csv"
FIELDS = ["sku", "brand", "kw", "configuration", "engine", "alternator", "product_url"]
VERSIONS = {"Открытая": "open", "В кожухе": "canopy",
            "На шасси": "chassis", "В контейнере": "container"}
BRANDS = {"Yuchai", "Weichai", "Cummins", "Ricardo", "Baudouin", "Zion"}


def export_rows(source):
    seen = set()
    rows = []
    for line, item in enumerate(csv.DictReader(source, delimiter=";"), 2):
        brand, power = item["Марка двигателя"], item["Мощность, кВт"]
        variant = VERSIONS.get(item["Исполнение"])
        if brand not in BRANDS or not variant or not re.fullmatch(r"[1-9][0-9]*", power or ""):
            raise ValueError(f"Строка {line}. Проверьте марку, кВт и исполнение")
        sku = f"{brand}-{power}-{variant}".upper()
        url = "https://tehnozion.com/catalog/" + sku.lower().removesuffix("-open")
        if sku in seen or sku != item["Артикул"] or url != item["Карточка"]:
            raise ValueError(f"Строка {line}. Дубль или расхождение артикула и ссылки")
        seen.add(sku)
        codes = item["Двигатель"], item["Альтернатор"]
        if not all(re.fullmatch(r"[0-9A-Za-zА-Яа-я][0-9A-Za-zА-Яа-я ./-]*", s or "") for s in codes):
            raise ValueError(f"Строка {line}. Проверьте маркировки")
        rows.append((sku, brand, int(power), variant, *codes, url))
    if {r[1] for r in rows} != BRANDS:
        raise ValueError("Неполная выгрузка. Нужны все шесть марок")
    return sorted(rows, key=lambda r: (r[2], r[1], list(VERSIONS.values()).index(r[3])))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path, help="Путь к новому файлу для проверки")
    args = parser.parse_args()
    with args.source.open(encoding="utf-8-sig", newline="") as src:
        rows = export_rows(src)
    if args.output.resolve() == OUT:
        parser.error("Сначала выгрузите во временный файл и сравните изменения")
    with args.output.open("x", encoding="utf-8", newline="") as dst:
        writer = csv.writer(dst, lineterminator="\n")
        writer.writerow(FIELDS)
        writer.writerows(rows)
    print(f"Артикулов — {len(rows)}, мощностей — {len({r[2] for r in rows})}")


if __name__ == "__main__":
    main()
