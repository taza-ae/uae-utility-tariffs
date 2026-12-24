# What is not here, and what is uncertain

1. **Dubai's tariff for UAE nationals.** DEWA's slab-tariff page was read by hand for the residential table
   used here; the rates DEWA applies to UAE nationals' homes were not read from an official page for this release,
   and DEWA's site refuses automated reading. `bill("Dubai", "national")` raises an error and does not guess.
2. **Sharjah, nationals and expatriates.** SEWA's public bill calculator has one residential option, labelled for
   both, and its rates are recorded here as `customer = any`. If SEWA bills citizens differently in practice, the
   calculator does not show it.
3. **Sharjah and the northern emirates give no start dates.** The pages state today's tariff without the day it
   began; `from` is empty for those records and `bill()` applies them to any date.
4. **VAT in Abu Dhabi.** The tariff page of TAQA Distribution says its rates include VAT; its own VAT page says
   VAT is charged on the bill. The bill function follows the tariff page and adds nothing; `abu_dhabi_vat="on_top"`
   gives the other reading, 5% higher.
   Etihad Water and Electricity's page does not mention VAT at all; 5% on top is taken from the general UAE rule.
5. **Abu Dhabi between 2018 and 2025.** The rates of 1 January 2017 are on the utility's page today; no page was
   found that confirms each year in between, so the record runs from 2017 without a break.
6. **Sewerage outside Dubai and Sharjah.** Abu Dhabi publishes no sewerage fee for homes. In the northern emirates
   sewerage is run by other companies with their own prices (Ajman, for one), which are not on a page a script or a
   careful reader could cite for all four emirates; none is recorded.
7. **Dubai before October 2019.** The fuel surcharge is published month by month and documented here from October
   2019; `bill()` refuses earlier Dubai dates.
8. **Not tariffs, so not here:** connection fees, deposits, reconnection, late-payment charges, commercial and
   industrial tariffs, district cooling, gas, internet.
9. **Fees on rent are estimates of the monthly share.** Dubai's housing fee and Abu Dhabi's municipality fee are
   5% of the yearly rent; the bill function spreads the year evenly. Abu Dhabi uses the rental index instead of the
   contract when the index is higher, which the function does not know.
