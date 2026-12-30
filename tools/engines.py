"""Look up exact generator configurations in the offline factory catalog."""
import argparse
import csv
import json
from pathlib import Path

CATALOG = Path(__file__).resolve().parents[1] / "data" / "engine-models.csv"
BRANDS = {
    "Yuchai": ("Ючай",),
    "Weichai": ("Вейчай", "Вичай", "Вэйчай"),
    "Cummins": ("Камминс", "Камминз", "Каминс"),
    "Ricardo": ("Рикардо",),
    "Zion": ("Зион",),
    "Baudouin": ("Бодуэн", "Баудуин", "Бодуин", "Баудоин"),
}
NAMES = {name.casefold(): brand for brand, aliases in BRANDS.items()
         for name in (brand, *aliases)}
VERSIONS = {
    "open": "на раме",
    "canopy": "в кожухе",
    "chassis": "на шасси",
    "container": "в контейнере",
}


def lookup(brand=None, kw=None, version=None, engine=None):
    if brand is not None:
        brand = NAMES.get(brand.strip().casefold())
        if brand is None:
            raise ValueError("Укажите марку из списка — " + ", ".join(BRANDS))
    if kw is not None and kw <= 0:
        raise ValueError("Укажите положительную мощность в кВт")
    if engine is not None:
        engine = engine.strip().casefold()
        if not engine:
            raise ValueError("Укажите маркировку двигателя")
    matches = []
    with CATALOG.open(encoding="utf-8", newline="") as src:
        for row in csv.DictReader(src):
            row["kw"] = int(row["kw"])
            if ((brand is None or row["brand"] == brand)
                    and (kw is None or row["kw"] == kw)
                    and (version is None or row["configuration"] == version)
                    and (engine is None or row["engine"].casefold() == engine)):
                matches.append(row)
    return matches


def main():
    parser = argparse.ArgumentParser(
        description="Точные комплектации ДГУ «Технозион» по данным каталога. "
                    "Все указанные условия действуют одновременно.",
        allow_abbrev=False,
    )
    parser.add_argument("--brand", help="Марка двигателя, например Ючай или Yuchai")
    parser.add_argument("--kw", type=int, help="Номинальная мощность ДГУ в кВт")
    parser.add_argument("--version", type=str.lower, choices=VERSIONS,
                        help=", ".join(f"{key} — {label}" for key, label in VERSIONS.items()))
    parser.add_argument("--engine", help="Полная маркировка двигателя, например YC4A140L-D25")
    parser.add_argument("--json", action="store_true", help="Вывести массив JSON")
    args = parser.parse_args()
    try:
        rows = lookup(args.brand, args.kw, args.version, args.engine)
    except (OSError, ValueError, KeyError, csv.Error) as error:
        parser.error(str(error))

    if args.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
    elif not rows:
        print("Точных совпадений в каталоге нет. Проверьте код двигателя "
              "и попробуйте убрать один из фильтров.")
    else:
        print(f"Комплектаций в каталоге «Технозион» — {len(rows)}")
        for row in rows:
            print(f"\n{row['brand']} · {row['kw']} кВт · {VERSIONS[row['configuration']]}")
            print(f"Артикул {row['sku']}")
            print(f"Двигатель {row['engine']}")
            print(f"Альтернатор {row['alternator']}")
            print(row["product_url"])


if __name__ == "__main__":
    main()
