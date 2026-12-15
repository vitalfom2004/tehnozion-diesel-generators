# Дизельные генераторы 20–1000 кВт · Технозион

Как собрать нагрузки для подбора дизельной генераторной установки (ДГУ), запросить расчёт у завода и сравнить предложения поставщиков. В справочнике есть калькулятор, образец технического задания и 12 комплектаций на 100 кВт.

**[Скачать калькулятор нагрузок](https://github.com/vitalfom2004/tehnozion-diesel-generators/releases/latest/download/load-sheet.html)** · **[Запросить подбор у завода в Краснодаре](https://tz-krd.ru/?utm_source=github&utm_medium=referral&utm_campaign=dgu_guide&utm_content=readme)** · [English guide](docs/english.md)

## С чего начать

| Задача | Что открыть |
|---|---|
| Мощность пока неизвестна | [Пример расчёта нагрузок](docs/load-calculation.md) |
| Нужна цена конкретной комплектации | [Короткая заявка и полное ТЗ](docs/specification.md) |
| В проекте указано 100 кВт | [Двигатели, альтернаторы и исполнения](docs/dgu-100.md) |
| Два предложения сильно отличаются по цене | [Таблица сравнения КП](docs/compare-offers.md) |
| Нужны данные без ручного ввода | [JSON](data/dgu-100.json) · [CSV](data/dgu-100.csv) · [Формат данных](data/README.md) |

## Как посчитать одновременную нагрузку

Скачайте HTML-файл по ссылке выше и откройте его в браузере. Введите потребляемую активную мощность одной единицы оборудования в кВт и количество работающих одновременно единиц. Калькулятор соберёт текст для инженера. Его можно скопировать или распечатать. Расчёт выполняется на вашем устройстве.

**Пример для склада.** Восемь светильников по 0,25 кВт, четыре рабочих места по 0,5 кВт и два вентилятора по 3,5 кВт вместе потребляют 11 кВт. Если ввести условный запас 20 %, получится 13,2 кВт. Для выбора номинала станции ещё нужны сведения о пусках, последовательности включения и режиме работы.

## Дизельные генераторы по мощности

Каждая ссылка открывает страницу соответствующей мощности на сайте завода «Технозион». Наличие, комплектацию, цену и сроки уточняйте в предложении на дату заказа.

[20 кВт](https://tz-krd.ru/20kvt?utm_source=github&utm_medium=referral&utm_campaign=dgu_guide&utm_content=power_20) · [30 кВт](https://tz-krd.ru/30kvt?utm_source=github&utm_medium=referral&utm_campaign=dgu_guide&utm_content=power_30) · [40 кВт](https://tz-krd.ru/40kvt?utm_source=github&utm_medium=referral&utm_campaign=dgu_guide&utm_content=power_40) · [50 кВт](https://tz-krd.ru/50kvt?utm_source=github&utm_medium=referral&utm_campaign=dgu_guide&utm_content=power_50)

[60 кВт](https://tz-krd.ru/60kvt?utm_source=github&utm_medium=referral&utm_campaign=dgu_guide&utm_content=power_60) · [80 кВт](https://tz-krd.ru/80kvt?utm_source=github&utm_medium=referral&utm_campaign=dgu_guide&utm_content=power_80) · [100 кВт](https://tz-krd.ru/100kvt?utm_source=github&utm_medium=referral&utm_campaign=dgu_guide&utm_content=power_100) · [200 кВт](https://tz-krd.ru/200kvt?utm_source=github&utm_medium=referral&utm_campaign=dgu_guide&utm_content=power_200)

[300 кВт](https://tz-krd.ru/300kvt?utm_source=github&utm_medium=referral&utm_campaign=dgu_guide&utm_content=power_300) · [500 кВт](https://tz-krd.ru/500kvt?utm_source=github&utm_medium=referral&utm_campaign=dgu_guide&utm_content=power_500) · [800 кВт](https://tz-krd.ru/800kvt?utm_source=github&utm_medium=referral&utm_campaign=dgu_guide&utm_content=power_800) · [1000 кВт](https://tz-krd.ru/1000kvt?utm_source=github&utm_medium=referral&utm_campaign=dgu_guide&utm_content=power_1000)

## Как различить две ДГУ 100 кВт

У Ricardo с двигателем 6105AZLDS есть отдельные артикулы для открытой рамы, шумозащитного кожуха и шасси. Например, **RICARDO-100-CANOPY** обозначает вариант в кожухе. Для сравнения проверьте артикул, режим мощности по паспорту и состав поставки.

[Сравнить Zion, Ricardo, Yuchai и Cummins](docs/dgu-100.md) · [Запросить расчёт на 100 кВт](https://tz-krd.ru/100kvt?utm_source=github&utm_medium=referral&utm_campaign=dgu_guide&utm_content=readme_compare)

## Для разработчиков

Python 3.9+ без дополнительных пакетов. Выполните команды из корня проекта.

```bash
python3 tools/dgu.py load examples/warehouse.json
python3 tools/dgu.py models --brand ricardo --version canopy
python3 tools/dgu.py pages
python3 -m unittest discover -s tests
```

[Справочник по данным и проверкам](data/README.md) · [История версий](CHANGELOG.md)

Проверено 16 декабря 2026 года. Сведения о моделях приведены для подготовки запроса. Для конкретной поставки сверяйте паспорт и спецификацию. Если заметили ошибку, укажите в GitHub Issues артикул, поле и публичный источник. Персональные данные и коммерческие документы передавайте напрямую поставщику.

**English.** Diesel generator load calculator, 100 kW genset configurations, request for quotation templates and a machine-readable directory of Tehnozion generator pages. [Quick start](docs/english.md)
