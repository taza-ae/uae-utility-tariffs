"""Write tests/vectors.json: inputs and answers shared by the Python and the JavaScript tests."""
import itertools
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "python"))
import uae_utility_tariffs as ut    # noqa: E402

cases = []
for emirate, customer, prop, (kwh, m3) in itertools.product(
        ut.EMIRATES, ("expatriate", "national"), ("flat", "villa"),
        ((0, 0), (350, 6), (600, 10), (2000, 27), (2001, 28), (4500, 55), (7300.5, 56.4), (12000, 180))):
    cases.append({"emirate": emirate, "customer": customer, "property": prop, "kwh": kwh, "water_m3": m3, "on": "2026-12-24"})
for on in ("2010-12-31", "2011-06-01", "2011-10-01", "2014-06-01", "2015-06-01", "2016-06-01", "2017-06-01", "2018-01-01", "2019-12-31", "2021-03-01", "2023-01-01",
           "2025-02-28", "2025-03-01", "2025-12-31", "2026-01-01", "2027-01-01"):
    for emirate, kw in (("Abu Dhabi", {}), ("Abu Dhabi", {"customer": "national", "property": "villa"}), ("Dubai", {}), ("Dubai", {"customer": "national"}), ("Sharjah", {"customer": "national"})):
        cases.append(dict({"emirate": emirate, "kwh": 2600, "water_m3": 31, "on": on}, **kw))
cases += [
    {"emirate": "Dubai", "kwh": 1200, "water_m3": 18, "on": "2026-12-13"},
    {"emirate": "Dubai", "kwh": 1200, "water_m3": 18, "on": "2026-12-13", "include_meter_charges": True, "annual_rent": 85000},
    {"emirate": "Abu Dhabi", "kwh": 900, "water_m3": 25, "days": 31, "on": "2026-12-24", "annual_rent": 120000},
    {"emirate": "Abu Dhabi", "kwh": 900, "water_m3": 25, "days": 28, "on": "2026-12-24", "abu_dhabi_vat": "on_top"},
    {"emirate": "Abu Dhabi", "customer": "national", "kwh": 900, "water_m3": 25, "on": "2026-12-24", "annual_rent": 120000},
    {"emirate": "Sharjah", "kwh": 3100, "water_m3": 40, "on": "2025-03-31"},
    {"emirate": "Sharjah", "kwh": 3100, "water_m3": 40, "on": "2025-04-01", "annual_rent": 60000},
    {"emirate": "Dubai", "customer": "national", "property": "villa", "kwh": 9000, "water_m3": 140, "on": "2026-12-24",
     "include_meter_charges": True, "annual_rent": 250000},
    {"emirate": "Fujairah", "customer": "national", "kwh": 8000, "water_m3": 70, "on": "2026-12-24", "annual_rent": 60000},
]
out = []
for c in cases:
    try:
        b = ut.bill(**c)
        out.append({"input": c, "result": {k: b[k] for k in ("electricity", "water", "vat", "utility_total", "sewerage",
                                                              "municipality_fee", "total")},
                    "lines": [[l["record"], l["amount"]] for l in b["lines"]], "notes": len(b["notes"])})
    except ValueError as e:
        out.append({"input": c, "error": True})
with open(os.path.join(HERE, "..", "tests", "vectors.json"), "w", encoding="utf-8") as f:
    json.dump({"cases": out}, f, indent=0)
    f.write("\n")
print(len(out), "cases,", sum(1 for c in out if c.get("error")), "of them refused")
