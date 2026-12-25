<p align="center"><a href="https://taza.ae/?utm_source=github&utm_medium=referral&utm_campaign=uae-utility-tariffs&utm_content=readme-cover"><img src="img/cover.webp" alt="UAE utility tariffs: electricity and water rates of the seven emirates side by side, each figure with its official page. By Taza." width="100%"></a></p>

# UAE utility tariffs

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25604639.svg)](https://doi.org/10.5281/zenodo.25604639)

What electricity and water cost at home in **Dubai (DEWA), Abu Dhabi (ADDC, now TAQA Distribution), Sharjah (SEWA),
Ajman, Umm Al Quwain, Ras Al Khaimah and Fujairah (EtihadWE)**: the residential tariffs side by side, for expatriates
and for UAE nationals, with fuel surcharges, VAT, sewerage fees and the fees charged on rent. Each figure has the page
it was read from and the date it was checked.

**[Open the bill calculator](https://taza-ae.github.io/uae-utility-tariffs/)** ·
[in Arabic](https://taza-ae.github.io/uae-utility-tariffs/ar/): enter the kWh and cubic metres of your bill and
see the same month in all seven emirates.

> **The same flat, 1,500 kWh and 20 m³ in a month, costs an expatriate AED 730 in Dubai, AED 708 in Sharjah, AED 603
> in the four northern emirates and AED 592 in Abu Dhabi. A UAE national pays AED 118 for it in Dubai, AED 147 in Abu
> Dhabi and AED 187 in the other five.** Utility bill with fuel surcharge, VAT and sewerage, without the fees charged
> on rent; tariffs as published on 24 December 2026. Dubai's rates for nationals were set by a decision of 2011, the
> federal tables repeat them up to 2023, and we found no later decision.

Written by [Taza](https://taza.ae/?utm_source=github&utm_medium=referral&utm_campaign=uae-utility-tariffs&utm_content=readme): the best map of Dubai property, open and free, with AI chat. Open data and tools from the people who know Dubai homes best. Whoever compares a home in Dubai with one in Sharjah or Abu Dhabi ends up
comparing bills too; this is the table we wanted for that. The repository also has the history of the tariffs, a
function that computes a bill (Python and JavaScript, one shared test suite) and a weekly check of the official pages.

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
| **Electricity, UAE nationals** | 7.5 / 9 / 10.5 / 12.5 fils per kWh, steps at 2,000, 4,000 and 6,000 kWh, no surcharge | 6.7 fils up to 30 kWh a day in a flat (400 in a villa), 7.5 fils above | 7.5 fils per kWh, no slabs; the surcharge is [an open question](GAPS.md) | 7.5 fils per kWh, no slabs, no surcharge |
| **Water, expatriates** | AED 7.70 / 8.80 / 10.12 per m³, steps at 27 and 54 m³, plus AED 1.10 surcharge | AED 7.84 up to 0.7 m³ a day in a flat (5 in a villa), AED 10.41 above | 3.5 / 4 / 4.6 fils per gallon, steps at 6,000 and 12,000 gallons, plus 0.5 fils | AED 7.70 / 8.80 / 10.12 per m³, steps at 27 and 55 m³ |
| **Water, UAE nationals** | free up to 20,000 gallons (91 m³) a month, 1.5 fils per gallon above | AED 2.09 up to 0.7 m³ a day in a flat (7 in a villa), AED 2.60 above | 1.5 fils per gallon | AED 3.30 per m³ (1.5 fils per gallon) |
| VAT 5% | added on the bill | inside the published rates, as the tariff page says | added on the bill | added on the bill |
| Sewerage | 2 fils per gallon of water in 2026, 2.8 fils from 2027; not for homes of UAE nationals | no fee published for homes | 1.5 fils per gallon for non-citizens | not charged by the utility |
| Fee on rent | housing fee, 5% of yearly rent, on the DEWA bill, expatriates | municipality fee, 5% of yearly rent (or of the rental index if higher), expatriate tenants | none on the bill | none on the bill |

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
| Ajman, Umm Al Quwain, Ras Al Khaimah, Fujairah | expatriate | 420.00 | 154.00 | 28.70 | 0.00 | **602.70** | 0.00 |
| Abu Dhabi | expatriate | 435.30 | 156.80 | 0.00 | 0.00 | **592.10** | 458.33 |
| Ajman, Umm Al Quwain, Ras Al Khaimah, Fujairah | UAE national | 112.50 | 66.00 | 8.93 | 0.00 | **187.43** | 0.00 |
| Sharjah | UAE national | 112.50 | 65.99 | 8.92 | 0.00 | **187.41** | 0.00 |
| Abu Dhabi | UAE national | 105.30 | 41.80 | 0.00 | 0.00 | **147.10** | 0.00 |
| Dubai | UAE national | 112.50 | 0.00 | 5.63 | 0.00 | **118.13** | 0.00 |

What the table shows:

- **For expatriates the four utilities are close.** Three of them use the same electricity slabs, 23 to 38 fils;
  what separates them is the fuel surcharge (6, 6 and 5 fils) and the sewerage fee. Abu Dhabi has no surcharge and
  two rates set per day; its bill is the lowest of the four in all three example homes, and the gap widens
  with use, because the other utilities' slabs keep rising and Abu Dhabi's stop at 30.5 fils.
- **UAE nationals pay between a sixth and a third of the expatriate bill.** Every emirate has a separate tariff for
  their homes, from 6.7 to 12.5 fils per kWh. Dubai's is the lowest bill of all in the three example homes, because
  its first 20,000 gallons of water a month are free.
- **Two of those tariffs are easy to miss.** DEWA's tariff page and SEWA's bill calculator show the general rates only.
  Dubai's national rates stand in Executive Council Resolution 16 of 2011, and the federal statistics tables repeat
  them; Sharjah's stand in the same federal tables, and SEWA confirmed the 7.5 fils in the press in May 2026. If SEWA
  adds its fuel surcharge for nationals too, which no source says, Sharjah's AED 187 would be AED 305.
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

Both read the same records and return the same numbers to the fil: `tests/vectors.json` holds 313 cases that the
Python tests and the JavaScript tests both run. A case the data cannot answer (an expatriate's Dubai bill before
October 2019, any Dubai bill before 2011) raises an error and says why; it does not guess.

## History

[`history.csv`](history.csv) has every version of every record with the dates it applied, and
[HISTORY.md](HISTORY.md) tells it in words. The outline:

- **Abu Dhabi** moved from one flat rate (15 fils and AED 2.20 for expatriates; 5 fils and free water for nationals)
  to daily allowances with two rates on 1 January 2015, raised them in 2016 and again on 1 January 2017. The 2017
  rates still stand.
- **Dubai's** electricity slabs, for expatriates and for nationals, date from 1 January 2011; the free water of
  nationals went from 10,000 to 20,000 gallons a month in October 2011. The fuel surcharge moved from 6.5 to 5 fils in 2021 and
  to 6 fils in August 2022; water went from gallons to cubic metres on 1 March 2025; the sewerage fee, 1 fil a
  gallon since 2015, rises in steps to 2.8 fils in 2027.
- **Sharjah** began charging non-citizens a sewerage fee of 1.5 fils a gallon on 1 April 2025.

## The weekly check

`tools/check_pages.py` fetches each official page that can be read by a script and looks for the exact phrases the
figures were read from, for example the row `Up to 2,000 23 5` on the EtihadWE page or the rate list inside SEWA's
calculator. A phrase that is gone [opens an issue](.github/workflows/check-pages.yml); a person then reads the page
and edits the record. Eight pages are watched this way. A page that does not answer opens an issue of its own, so a
check that could not be made does not pass for one that found nothing. DEWA's page opens in a browser and refuses a
script, so a person reads it; the same check raises it when 35 days have passed since the last reading.
[SOURCES.md](SOURCES.md) says for each page which of the two it is, and
[`data/page_state.json`](data/page_state.json) has the day each watched page was last read.

## Files

| File | What it is |
|---|---|
| [`tariffs.csv`](tariffs.csv) | the tariff in force today, one row per record |
| [`history.csv`](history.csv) | every version of every record, with `from` and `to` dates |
| [`data/records.json`](data/records.json), [`data/sources.json`](data/sources.json) | the hand-kept source of both tables |
| [`data/comparison.csv`](data/comparison.csv) | three example homes priced in every emirate |
| [`python/`](python), [`js/`](js) | the bill function, twice |
| [`docs/`](docs) | the calculator page, English and Arabic; it runs the same `js/index.js` |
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

**Do UAE nationals pay less?** In every emirate. Electricity is 6.7 to 7.5 fils per kWh in Abu Dhabi, 7.5 fils in
Sharjah and the northern emirates, and 7.5 to 12.5 fils in Dubai, a quarter to a third of the expatriate rates before
fuel surcharge. Nationals are also outside the sewerage fees of Dubai and Sharjah, Abu Dhabi's municipality fee and
Dubai's housing fee.

**How much is the DEWA bill of a UAE national?** 1,500 kWh and 20 m³ cost AED 118.13 with VAT: 1,500 x 7.5 fils, no
fuel surcharge, and water free up to 20,000 gallons a month.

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

In a paper, please cite the DOI: https://doi.org/10.5281/zenodo.25604639

```bibtex
@misc{taza_uae_utility_tariffs,
  author       = {{Taza}},
  title        = {UAE utility tariffs: electricity and water rates of the seven emirates, with official sources},
  year         = {2026},
  howpublished = {\url{https://github.com/taza-ae/uae-utility-tariffs}},
  doi          = {10.5281/zenodo.25604639},
  note         = {Source: Taza (https://taza.ae), uae-utility-tariffs}
}
```

Records, tables, charts and text: CC BY 4.0. Code: MIT. See [LICENSE.md](LICENSE.md) and [CITATION.cff](CITATION.cff).
The official pages stay their publishers'; this repository states their figures and links them.

## Also on

[Zenodo](https://doi.org/10.5281/zenodo.25604639) ·
[Hugging Face](https://huggingface.co/datasets/taza-ae/uae-utility-tariffs) ·
[Kaggle](https://www.kaggle.com/datasets/tazaae/uae-utility-tariffs)

## About Taza

Taza built the best map of Dubai property in the world: open, free, with an AI chat, on every sale and lease registered in Dubai. **[Open the map](https://taza.ae/?utm_source=github&utm_medium=referral&utm_campaign=uae-utility-tariffs&utm_content=about)**

Nobody knows Dubai property better. We find the right home, buy it with you, handle payment, mortgage and visas, then furnish, let and manage it. Thousands of clients since 2019. **[What we do for you](https://taza.ae/about/?utm_source=github&utm_medium=referral&utm_campaign=uae-utility-tariffs&utm_content=about)**

## More open data from Taza

- [Dubai cooling costs](https://github.com/taza-ae/dubai-cooling-costs): what the heat adds to a home's electricity
  bill, month by month, as an open model, with a calculator
- [Dubai home running costs](https://github.com/taza-ae/dubai-home-running-costs): DEWA tariffs, the housing and
  sewerage fees, Salik and parking as data, with Python and JavaScript libraries
- [Property rules of the seven emirates](https://github.com/taza-ae/uae-emirates-property-rules): ownership, fees,
  rent rises and notice side by side, each with its source
- [Dubai climate at home](https://github.com/taza-ae/dubai-climate): balcony evenings, hot nights and humidity by
  month since 1940
- [All open data and tools from Taza](https://taza.ae/open-data/?utm_source=github&utm_medium=referral&utm_campaign=uae-utility-tariffs&utm_content=readme), also on [GitHub](https://github.com/taza-ae)
