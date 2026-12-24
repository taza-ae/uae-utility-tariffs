# Data dictionary

## `tariffs.csv` and `history.csv`

One row per record. `tariffs.csv` has the version in force on the day of the build, `history.csv` every version.

| Column | Meaning |
|---|---|
| `id` | record id, for example `abudhabi.water.expatriate.flat`. A tariff that changed has several rows with the same id and different dates |
| `utility` | `dewa`, `taqa_distribution`, `sewa`, `etihadwe`, or the body that sets a fee (`dubai_municipality`, `abu_dhabi_dmt`, `sharjah_municipality`) |
| `emirates` | the emirates the record applies to, separated by `;` |
| `service` | `electricity`, `water`, `electricity_surcharge`, `water_surcharge`, `electricity_meter_charge`, `water_meter_charge`, `vat`, `sewerage`, `municipality_fee` |
| `customer` | `national` (UAE national), `expatriate`, or `any` where one figure applies to both |
| `property` | `flat`, `villa`, or `any` |
| `kind` | `bands` (slabs), `rate` (one price per unit), `amount` (fixed sum), `share` (a fraction of something), `none_published` |
| `value` | the figure. Bands are written `0 to 2000: 0.23; 2000 to 4000: 0.28; ...` with the period they are counted over |
| `unit` | `AED per kWh`, `AED per m3`, `AED per imperial gallon`, `AED per month`, or what a share is a share of |
| `from`, `to` | first day in force and first day no longer in force (ISO dates). Empty `from`: the page gives no start date. Empty `to`: in force |
| `source`, `source_url` | the page in [SOURCES.md](SOURCES.md) |
| `start_source` | the source of the start date, when it is not the page the figure was read on; empty otherwise |
| `where` | the table, row or sentence on that page |
| `checked` | the day a person last read the figure on the page |
| `note` | conditions and doubts |

Money is in UAE dirhams; 100 fils make a dirham. Gallons are imperial gallons, 219.969 to the cubic metre, the
conversion the utilities use. Abu Dhabi's bands are daily allowances: the bill function multiplies them by the days
of the billing period.

## `data/comparison.csv`

Three example homes (`flat_small` 600 kWh and 10 m³, `flat_family` 1,500 and 20, `villa` 5,000 and 60, a 30-day
month) priced by `bill()` in each emirate for each kind of customer: `electricity_aed` and `water_aed` include fuel
surcharges, `vat_aed` is VAT added on top, `utility_total_aed` their sum, `sewerage_aed` and `fee_on_rent_aed`
(a twelfth of the yearly fee on the example rent) are what other bodies add to the same bill, `total_aed` everything.

## `data/records.json`, `data/sources.json`

The hand-kept source. A record has the columns above plus `same_record_in`, the rule id of the same figure in
dubai-home-running-costs. A source has `url`, `publisher`, `read` (date), `how` it was read, `terms`, and `watch`:
the phrases `tools/check_pages.py` looks for, or null when the page is read by hand. `read_again_after_days` is how long a reading by hand may stand before the
weekly check asks for the next one.

## `data/page_state.json`

What the weekly check last saw on each watched page, and the day it was last read. The check commits it once a month.

## `tests/vectors.json`

313 inputs to `bill()` with the expected result, shared by the Python and JavaScript tests.
