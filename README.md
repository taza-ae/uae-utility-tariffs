<p align="center"><a href="https://taza.ae/"><img src="img/cover.webp" alt="UAE utility tariffs: electricity and water rates of the seven emirates side by side, each figure with its official page. By Taza." width="100%"></a></p>

# UAE utility tariffs

Residential **electricity and water tariffs of the seven emirates, side by side**: the slabs for UAE nationals and for
expatriates, fuel surcharges, VAT, sewerage fees and the fees charged on rent, each figure with the official page it
was read from and the date it was checked; a history of past tariffs where an official source documents them; a
function that computes a bill (Python and JavaScript, one shared test suite); and a weekly check that flags when an
official page changes.

> **The same flat, 1,500 kWh and 20 m³ in a month, costs an expatriate AED 730 in Dubai, AED 708 in Sharjah, AED 603
> in the four northern emirates and AED 592 in Abu Dhabi. A UAE national pays AED 147 for it in Abu Dhabi and AED 187
> in the northern emirates.** Utility bill with fuel surcharge, VAT and sewerage, without the fees charged on rent;
> tariffs as published on 23 December 2026.

Written by [Taza](https://taza.ae/), a Dubai company that makes a free map of Dubai homes and publishes open data
about the city and the country around it. Whoever compares a home in Dubai with one in Sharjah or Abu Dhabi ends up
comparing bills too; this is the table we wanted for that.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/one-home-seven-emirates-dark.svg">
  <img src="img/one-home-seven-emirates-light.svg" alt="Bar chart: the monthly utility bill of the same flat in each emirate, for expatriates and UAE nationals, split into electricity, water, VAT and sewerage." width="100%">
</picture>

*Information from public sources, not advice. A utility's own page and your own bill prevail.*

## Four utilities, seven emirates

| | Dubai | Abu Dhabi | Sharjah | Ajman, Umm Al Quwain, Ras Al Khaimah, Fujairah |
|---|---|---|---|---|
| Utility | DEWA | TAQA Distribution (formerly ADDC and AADC) | SEWA | Etihad Water and Electricity |
| Slabs counted | per month | per day of the billing period | per month | per month |
| **Electricity, expatriates** | 23 / 28 / 32 / 38 fils per kWh, steps at 2,000, 4,000 and 6,000 kWh | 26.8 fils up to 20 kWh a day in a flat (200 in a villa), 30.5 fils above | 23 / 28 / 32 / 38 fils, the same steps | 23 / 28 / 32 / 38 fils, the same steps |
| Fuel surcharge | 6 fils per kWh | none | 6 fils per kWh | 5 fils per kWh |
| **Electricity, UAE nationals** | not in this file, see [GAPS.md](GAPS.md) | 6.7 fils up to 30 kWh a day in a flat (400 in a villa), 7.5 fils above | one residential tariff for both on SEWA's calculator | 7.5 fils per kWh, no slabs, no surcharge |
| **Water, expatriates** | AED 7.70 / 8.80 / 10.12 per m³, steps at 27 and 54 m³, plus AED 1.10 surcharge | AED 7.84 up to 0.7 m³ a day in a flat (5 in a villa), AED 10.41 above | 3.5 / 4 / 4.6 fils per gallon, steps at 6,000 and 12,000 gallons, plus 0.5 fils | AED 7.70 / 8.80 / 10.12 per m³, steps at 27 and 55 m³ |
| **Water, UAE nationals** | not in this file | AED 2.09 up to 0.7 m³ a day in a flat (7 in a villa), AED 2.60 above | as above | AED 3.30 per m³ |
| VAT 5% | added on the bill | inside the published rates, as the tariff page says | added on the bill | added on the bill |
| Sewerage | 2 fils per gallon of water in 2026, 2.8 fils from 2027 | no fee published for homes | 1.5 fils per gallon for non-citizens | not charged by the utility |
| Fee on rent | housing fee, 5% of yearly rent, on the DEWA bill | municipality fee, 5% of yearly rent (or of the rental index if higher), expatriate tenants | none on the bill | none on the bill |

A gallon here is the imperial gallon the utilities bill in: 219.969 to the cubic metre. Dubai also has meter
charges of AED 5 a month each for electricity and water, left out of the examples below. Every cell is a record in
[`tariffs.csv`](tariffs.csv) with its page and the date it was read; past values are in [`history.csv`](history.csv).

## One home in each emirate

A flat using 1,500 kWh and 20 m³ in a 30-day month, rent AED 110,000 a year (the last column, charged in a twelfth
each month, is not part of the utility's own price). AED. Made by `tools/build.py` into
[`data/comparison.csv`](data/comparison.csv), which also has a small flat and a villa.

| Emirate | Customer | Electricity | Water | VAT on top | Sewerage | Utility bill | Fee on rent |
|---|---|---:|---:|---:|---:|---:|---:|
| Dubai | expatriate | 435.00 | 176.00 | 30.55 | 87.99 | **729.54** | 458.33 |
| Sharjah | expatriate | 435.00 | 175.98 | 30.55 | 65.99 | **707.52** | 0.00 |
| Sharjah | UAE national | 435.00 | 175.98 | 30.55 | 0.00 | **641.53** | 0.00 |
| Ajman, Umm Al Quwain, Ras Al Khaimah, Fujairah | expatriate | 420.00 | 154.00 | 28.70 | 0.00 | **602.70** | 0.00 |
| Abu Dhabi | expatriate | 435.30 | 156.80 | 0.00 | 0.00 | **592.10** | 458.33 |
| Ajman, Umm Al Quwain, Ras Al Khaimah, Fujairah | UAE national | 112.50 | 66.00 | 8.93 | 0.00 | **187.43** | 0.00 |
| Abu Dhabi | UAE national | 105.30 | 41.80 | 0.00 | 0.00 | **147.10** | 0.00 |

What the table shows:

- **For expatriates the four utilities are close.** Three of them use the same electricity slabs, 23 to 38 fils;
  what separates them is the fuel surcharge (6, 6 and 5 fils) and the sewerage fee. Abu Dhabi has no surcharge and
  two rates set per day; its bill is the lowest of the four in all three example homes, and the gap widens
  with use, because the other utilities' slabs keep rising and Abu Dhabi's stop at 30.5 fils.
- **UAE nationals pay a quarter to a third of the expatriate bill** where a national tariff is published. Abu Dhabi and the northern emirates publish separate national rates of
  6.7 to 7.5 fils per kWh. SEWA's public calculator has one residential tariff for both.
- **The fee on rent is larger than the tariff differences.** At AED 110,000 a year it is AED 458 a month in Dubai
  and for expatriate tenants in Abu Dhabi, more than half of the utility bill itself.

## Compute a bill

Python (standard library only):

```python
import sys; sys.path.insert(0, "python")
import uae_utility_tariffs as ut

b = ut.bill("Dubai", kwh=1200, water_m3=18, on="2026-12-13")
b["utility_total"]          # 531.72, the figure DEWA's own calculator gives
b["sewerage"]               # 79.19, charged by Dubai Municipality on the same bill
[(l["record"], l["amount"]) for l in b["lines"]]   # each line names its record

ut.bill("Abu Dhabi", "national", "villa", kwh=13000, water_m3=250, days=31)
ut.bill("Abu Dhabi", kwh=1000, water_m3=30, on="2014-12-31")    # the tariff in force on a past date
ut.compare(kwh=1500, water_m3=20, annual_rent=110000)           # every emirate, both kinds of customer
```

JavaScript (Node or a browser, no dependencies):

```js
const { bill, compare } = require("./js/index.js");   // in a page: js/data.js, then js/index.js, then UaeUtilityTariffs.bill
bill({ emirate: "Sharjah", kwh: 3100, water_m3: 40 }).total;
```

Both read the same records and return the same numbers to the fil: `tests/vectors.json` holds 271 cases that the
Python tests and the JavaScript tests both run. A case the data cannot answer (a Dubai bill for a UAE national, a
Dubai bill before October 2019) raises an error and says why; it does not guess.

## History

[`history.csv`](history.csv) has every version of every record with the dates it applied, and
[HISTORY.md](HISTORY.md) tells it in words. The outline:

- **Abu Dhabi** moved from one flat rate (15 fils and AED 2.20 for expatriates; 5 fils and free water for nationals)
  to daily allowances with two rates on 1 January 2015, raised them in 2016 and again on 1 January 2017. The 2017
  rates still stand.
- **Dubai's** electricity slabs date from 1 January 2011. The fuel surcharge moved from 6.5 to 5 fils in 2021 and
  to 6 fils in August 2022; water went from gallons to cubic metres on 1 March 2025; the sewerage fee, 1 fil a
  gallon since 2015, rises in steps to 2.8 fils in 2027.
- **Sharjah** began charging non-citizens a sewerage fee of 1.5 fils a gallon on 1 April 2025.

## The weekly check

`tools/check_pages.py` fetches each official page that can be read by a script and looks for the exact phrases the
figures were read from, for example the row `Up to 2,000 23 5` on the EtihadWE page or the rate list inside SEWA's
calculator. A phrase that is gone fails the run and
[opens an issue](.github/workflows/check-pages.yml); a person then reads the page and edits the record. Seven pages
are watched this way. DEWA's pages refuse automated reading and are read by hand in the monthly check of
[dubai-home-running-costs](https://github.com/taza-ae/dubai-home-running-costs); [SOURCES.md](SOURCES.md) says for
each page which of the two it is.

## Files

| File | What it is |
|---|---|
| [`tariffs.csv`](tariffs.csv) | the tariff in force today, one row per record |
| [`history.csv`](history.csv) | every version of every record, with `from` and `to` dates |
| [`data/records.json`](data/records.json), [`data/sources.json`](data/sources.json) | the hand-kept source of both tables |
| [`data/comparison.csv`](data/comparison.csv) | three example homes priced in every emirate |
| [`python/`](python), [`js/`](js) | the bill function, twice |
| [`tools/`](tools) | build, test vectors, figures, the page check |
| [SOURCES.md](SOURCES.md) | every official page, the date read, its reuse terms |
| [DATA.md](DATA.md) | the columns and the units |
| [GAPS.md](GAPS.md) | what is not here and what is uncertain |

Rebuild and test:

```bash
python3 tools/build.py && python3 tools/make_vectors.py && python3 tools/make_figures.py
python3 -m unittest discover -s tests && node tests/test_js.mjs
```

## Questions

**Is electricity cheaper in Abu Dhabi than in Dubai?** For an expatriate in a flat using up to 20 kWh a day,
yes: 26.8 fils against 23 fils plus 6 fils fuel surcharge plus VAT, which is 30.45 fils in Dubai's first slab. A
heavy user pays 30.5 fils in Abu Dhabi against up to 46.2 fils in Dubai's top slab.

**Do UAE nationals pay less?** In Abu Dhabi and the northern emirates, by published tariff: about a quarter of the
expatriate rate for electricity. Nationals are also outside Dubai's sewerage fee, Sharjah's sewerage fee and Abu
Dhabi's municipality fee.

**Why are Sharjah and Dubai so close?** Their electricity slabs are the same, 23, 28, 32 and 38 fils, and Sharjah's
water slabs of 3.5, 4 and 4.6 fils a gallon are the rates Dubai used until March 2025.

**Which utility serves Ajman, Umm Al Quwain, Ras Al Khaimah and Fujairah?** Etihad Water and Electricity, the
federal utility, with one tariff for the four.

**Is VAT included?** DEWA and SEWA add 5% on the bill, and the same is assumed for Etihad Water
and Electricity, whose page does not mention VAT. Abu Dhabi's tariff page states
its rates with VAT inside; pass `abu_dhabi_vat="on_top"` to see the other reading, explained in [GAPS.md](GAPS.md).

**What about cooling?** District cooling is billed by separate companies and is not a utility tariff. What
cooling adds to a Dubai bill month by month, on own units or on district cooling, is in
[dubai-cooling-costs](https://github.com/taza-ae/dubai-cooling-costs).

## How to credit

> Source: Taza (https://taza.ae), uae-utility-tariffs

Records, tables, charts and text: CC BY 4.0. Code: MIT. See [LICENSE.md](LICENSE.md) and [CITATION.cff](CITATION.cff).
The official pages stay their publishers'; this repository states their figures and links them.

## Also on

[Hugging Face](https://huggingface.co/datasets/taza-ae/uae-utility-tariffs) ·
[Kaggle](https://www.kaggle.com/datasets/tazaae/uae-utility-tariffs)

## More open data from Taza

- [Dubai cooling costs](https://github.com/taza-ae/dubai-cooling-costs): what the heat adds to a home's electricity
  bill, month by month, as an open model, with a calculator
- [Dubai home running costs](https://github.com/taza-ae/dubai-home-running-costs): DEWA tariffs, the housing and
  sewerage fees, Salik and parking as data, with Python and JavaScript libraries
- [Property rules of the seven emirates](https://github.com/taza-ae/uae-emirates-property-rules): ownership, fees,
  rent rises and notice side by side, each with its source
- [Dubai climate at home](https://github.com/taza-ae/dubai-climate): balcony evenings, hot nights and humidity by
  month since 1940
- [All open data and tools from Taza](https://taza.ae/open-data/), also on [GitHub](https://github.com/taza-ae)
