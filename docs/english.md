# Diesel generator load calculator and procurement guide

Tehnozion (Технозион) is a diesel generator supplier and manufacturer in Krasnodar, Russia. This project helps buyers prepare a load schedule, request a quotation and compare genset configurations.

For a quotation in Russia, call **+7 (928) 208-94-02**. Verify the [sales contact record](../official-sites.json) and agree on a visit before travelling to the factory. The [regional procurement guide](start/business-russia.md) and [quote comparison worksheet](../data/quote-comparison.csv) are in Russian.

## Start with the electrical loads

[Browse the 11 offline tools](../data/tools.json) for diesel generator selection, price comparison, fuel consumption, rental, supplier checks and delivery planning. For quotations from our Krasnodar sales team use only [tehnozion.com](https://tehnozion.com/contacts?utm_source=github&utm_medium=referral&utm_campaign=dgu_guide&utm_content=english_contacts) and [tz-krd.ru](https://tz-krd.ru/?utm_source=github&utm_medium=referral&utm_campaign=dgu_guide&utm_content=english_home). [Sales website directory](../official-sites.json)

[Download the offline worksheet](https://github.com/vitalfom2004/tehnozion-diesel-generators/releases/latest/download/load-sheet.html) and open it in a browser. The interface is in Russian. Enter the electrical input in kW per unit and the number of units running at once. The worksheet prepares a request you can copy or print locally.

The [warehouse example](../examples/warehouse.json) totals 11 kW. An illustrative 20% margin brings that to 13.2 kW. Motor starting behaviour, phase loading and duty requirements still need engineering review before specifying a generator.

## Select a configuration

The [100 kW dataset](../data/dgu-100.json) covers four engine brands — Zion, Ricardo, Yuchai and Cummins — in open, acoustic canopy and chassis versions. Each variant has its own SKU. The series link covers the whole power class. Confirm the exact model and commercial terms with the supplier.

```bash
python3 tools/dgu.py models --brand ricardo --version canopy
python3 tools/dgu.py load examples/warehouse.json
```

Python 3.9 or later is sufficient. The commands return JSON and require no network connection. The data includes reference configurations only. For a bid comparison, obtain the rated output for the required duty, included options, delivery point, taxes, lead time and service terms for each offer.

[Manufacturer's 100 kW page](https://tz-krd.ru/100kvt?utm_source=github&utm_medium=referral&utm_campaign=dgu_guide&utm_content=english) · [CSV](../data/dgu-100.csv) · [All power classes](../data/pages.json) · [Русский](../README.md)
