# Changelog

## 1.1.1

No change to the data, the tables or the code: the release that is archived on Zenodo, so that this work can be cited
by DOI.

## 1.1.0

Corrections
- **Sharjah, UAE nationals.** Releases 1.0.0 and 1.0.1 priced them on the general tariff (AED 641.53 for 1,500 kWh and
  20 m³). They have their own: 7.5 fils per kWh and 1.5 fils a gallon, AED 187.41 for the same home.
- **Dubai, UAE nationals.** Added from Executive Council Resolution 16 of 2011: 7.5, 9, 10.5 and 12.5 fils, no fuel
  surcharge, 10,000 gallons of water free, 20,000 from October 2011. `bill("Dubai", "national")` answers now. The README and the
  calculator say that the decision is of 2011 and that we found no later one.
- Dubai's housing fee is no longer added for UAE nationals.
- The start date 1 January 2011 of Dubai's tariffs names the resolution that set it (new column `start_source`).

New
- A calculator page in English and Arabic: one month priced in the seven emirates.
- The weekly check opens an issue when a page does not answer or a reading by hand is overdue; before, it stayed
  silent. Once a month it commits the day each page was last read.
- 313 shared test cases; tests for each correction above.

## 1.0.1

Text only: no tariff, table or calculation changed.

- README: UAE nationals pay a quarter to a third of the expatriate bill where a national tariff is published, not a
  fourfold gap throughout; Abu Dhabi's bill is the lowest of the four in all three example homes.
- README and GAPS: 5% VAT in the northern emirates is an assumption, because the utility's page does not mention VAT;
  Abu Dhabi's fee uses the rental index when it is higher than the contract; Dubai's meter charges are left out of
  the examples.
- DATA and the edition settings: the names of services and utilities as they stand in the tables.
- Links to dubai-cooling-costs and to the Hugging Face and Kaggle editions.

## 1.0.0

- 61 records from 15 official sources: Dubai, Abu Dhabi, Sharjah and the four northern emirates; 32 in force.
- Abu Dhabi history from before 2015 to the 2017 rates; Dubai fuel surcharge from October 2019, the move to cubic
  metres and the sewerage steps to 2027.
- `bill()` and `compare()` in Python and JavaScript, 271 shared test cases.
- Weekly check of seven official pages.
