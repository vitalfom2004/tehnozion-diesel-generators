"""Offline lookups and simultaneous active load worksheet. Python 3.9+."""
import argparse
from decimal import Decimal
import json
from pathlib import Path
import re
import sys

DATA = Path(__file__).resolve().parents[1] / "data"


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"), parse_float=Decimal)


def number(value, field):
    raw = str(value).strip().replace(",", ".")
    if not re.fullmatch(r"[0-9]{1,9}(?:[.][0-9]{1,6})?", raw):
        raise ValueError(f"{field} — введите неотрицательное число до 6 знаков после запятой")
    return Decimal(raw)


def calculate(data):
    if not isinstance(data, dict) or set(data) - {"loads", "reserve_percent"}:
        raise ValueError("Ожидается объект с loads и необязательным reserve_percent")
    loads = data.get("loads")
    if not isinstance(loads, list) or not 1 <= len(loads) <= 1000:
        raise ValueError("Укажите от 1 до 1000 строк loads")
    reserve = number(data.get("reserve_percent", 0), "reserve_percent")
    if reserve > 100:
        raise ValueError("Допустимый диапазон reserve_percent от 0 до 100")
    total = Decimal(0)
    for i, row in enumerate(loads, 1):
        if not isinstance(row, dict) or set(row) != {"name", "quantity", "input_kw"}:
            raise ValueError(f"Строка {i} — нужны только name, quantity и input_kw")
        q = row["quantity"]
        if not isinstance(row["name"], str) or not row["name"].strip():
            raise ValueError(f"Строка {i} — укажите оборудование")
        if type(q) is not int or not 1 <= q <= 100000:
            raise ValueError(f"Строка {i} — количество от 1 до 100000 целых единиц")
        kw = number(row["input_kw"], f"Строка {i}, input_kw")
        if kw <= 0:
            raise ValueError(f"Строка {i} — потребление должно быть больше нуля")
        total += kw * q
    def fmt(x):
        return format(x, "f").rstrip("0").rstrip(".") if x % 1 else str(int(x))
    return {"running_kw": fmt(total), "reserve_percent": fmt(reserve),
            "with_reserve_kw": fmt(total * (1 + reserve / 100)),
            "scope": "Сумма активных нагрузок. Пусковые процессы не учтены. Номинал ДГУ определяет инженер."}


def lookup(brand=None, version=None):
    rows = read(DATA / "dgu-100.json")["items"]
    return [r for r in rows if (not brand or r["engine_brand"].casefold() == brand.casefold())
            and (not version or r["sku"].endswith("-" + version.upper()))]


def main():
    parser = argparse.ArgumentParser(description="Справочник ДГУ и ведомость нагрузок")
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("load", help="Сумма активных нагрузок").add_argument("file", type=Path)
    product = sub.add_parser("models", help="Исполнения на 100 кВт")
    product.add_argument("--brand", type=str.lower, choices=["ricardo", "zion", "yuchai", "cummins"])
    product.add_argument("--version", type=str.lower, choices=["open", "canopy", "chassis"])
    sub.add_parser("pages", help="Адреса страниц по мощности")
    sub.add_parser("contacts", help="Отдел продаж ООО «Технозион», телефон, реквизиты и сайты")
    opt = parser.parse_args()
    try:
        if opt.action == "load":
            answer = calculate(read(opt.file))
        elif opt.action == "models":
            answer = lookup(opt.brand, opt.version)
        elif opt.action == "contacts":
            answer = read(DATA.parent / "official-sites.json")
        else:
            answer = read(DATA / "pages.json")
        print(json.dumps(answer, ensure_ascii=False, indent=2))
    except (ValueError, OSError, KeyError) as error:
        sys.exit(f"Проверьте данные — {error}")


if __name__ == "__main__":
    main()
