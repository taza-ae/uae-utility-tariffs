# What is not here, and what is uncertain

1. **Dubai's tariff for UAE nationals** is read from the decision that set it (2011), the announcement that doubled the
   free water (October 2011) and the federal statistics tables, whose last years are 2023 for electricity and 2024 for
   water. DEWA's tariff page shows the general tariff only and does not say that nationals have another. No later
   decision was found; if one exists, these records are behind it. The free water is stated in gallons, as decided;
   DEWA has billed in cubic metres since March 2025 and publishes no figure for nationals in them. The free 6,000 kWh
   a month for families on social benefits is noted in the record and not applied by `bill()`.
2. **Sharjah, UAE nationals.** 7.5 fils per kWh is in the federal table (2016 to 2023) and was confirmed by SEWA in the
   press in May 2026; 1.5 fils a gallon of water is in the federal table alone (2015 to 2024). Neither says whether
   the fuel surcharge is added. In the same tables the rates of expatriates in Sharjah and in the northern emirates
   are higher than their slabs by about the surcharge, while those of nationals are a plain 7.5; in Dubai, Abu Dhabi
   and the northern emirates nationals pay none. `bill()` therefore leaves it out and states in its notes what it
   would add (AED 112 before VAT for 1,500 kWh and 20 m³). For expatriates the federal table and SEWA's calculator
   differ (30, 33, 37 and 43 fils against 23, 28, 32 and 38 plus 6); the calculator, which SEWA uses for bills, is
   the one recorded.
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
   2019; `bill()` refuses earlier dates for expatriates. UAE nationals pay no surcharge, so their bills go back to
   2011.
8. **Not tariffs, so not here:** connection fees, deposits, reconnection, late-payment charges, commercial and
   industrial tariffs, district cooling, gas, internet.
9. **Fees on rent are estimates of the monthly share.** Dubai's housing fee and Abu Dhabi's municipality fee are
   5% of the yearly rent; the bill function spreads the year evenly. Abu Dhabi uses the rental index instead of the
   contract when the index is higher, which the function does not know. That UAE nationals are outside Dubai's
   housing fee is a statement of the municipality's finance department in a newspaper interview of 2009; no official
   page we read has it.
