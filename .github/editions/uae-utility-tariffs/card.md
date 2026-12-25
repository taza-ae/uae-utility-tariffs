<!--hf-->
<p align="center"><a href="https://github.com/taza-ae/uae-utility-tariffs"><img src="img/cover.png" alt="UAE utility tariffs: electricity and water rates of the seven emirates side by side, each figure with its official page. By Taza." width="100%"></a></p>

[![DOI](https://zenodo.org/badge/DOI/{{DOI}}.svg)](https://doi.org/{{DOI}})
<!--/hf-->

# UAE utility tariffs

What electricity and water cost at home in Dubai (DEWA), Abu Dhabi (ADDC), Sharjah (SEWA) and the northern emirates
(EtihadWE): the **residential tariffs of the seven emirates, side by side**, for UAE nationals and expatriates, with fuel surcharges, VAT, sewerage fees and the fees charged on rent, each figure with the official
page it was read from and the date it was checked, and a history of past tariffs.

**The same flat, 1,500 kWh and 20 m³ in a month, costs an expatriate AED 730 in Dubai, AED 708 in Sharjah, AED 603
in the four northern emirates and AED 592 in Abu Dhabi; a UAE national pays AED 118 for it in Dubai, AED 147 in Abu
Dhabi and AED 187 in the other five.** Utility bill with fuel surcharge, VAT and sewerage, without fees charged on
rent; tariffs as published on 24 December 2026. Dubai's rates for nationals were set by a decision of 2011, the federal
tables repeat them up to 2023, and we found no later decision.

**[Bill calculator](https://taza-ae.github.io/uae-utility-tariffs/)** ·
[Map of Dubai homes](https://taza.ae/) ·
[GitHub]({{GITHUB_URL}}) (bill function in Python and JavaScript, weekly check of the official pages) ·
[DOI {{DOI}}](https://doi.org/{{DOI}}) ·
<!--hf-->[Kaggle edition](https://www.kaggle.com/datasets/{{KAGGLE_ID}}/uae-utility-tariffs)<!--/hf--><!--kaggle-->[Hugging Face edition](https://huggingface.co/datasets/{{HF_ID}}/uae-utility-tariffs)<!--/kaggle-->

*Information from public sources, not advice. A utility's own page and your own bill prevail.*

## This edition

Synced from GitHub release [{{REF}}]({{RELEASE_URL}}). {{ROWS:tariffs.csv}} records in force, {{ROWS:history.csv}} versions in the history:

{{TABLE:tariffs.csv:id=Record,customer=Customer,property=Home,value=Tariff,unit=Unit,checked=Read on}}

Gallons are imperial gallons, 219.969 to the cubic metre. Abu Dhabi's bands are daily allowances. What is missing
or uncertain (whether Sharjah adds its fuel surcharge for UAE nationals, among others) is in `GAPS.md`.

## About Taza

Taza built the best map of Dubai property in the world: open, free, with an AI chat, on every sale and lease registered in Dubai. **[Open the map](https://taza.ae/)**

Nobody knows Dubai property better. We find the right home, buy it with you, handle payment, mortgage and visas, then furnish, let and manage it. Thousands of clients since 2019. **[What we do for you](https://taza.ae/about/)**

## How to credit

> Source: Taza (https://taza.ae), uae-utility-tariffs

Data and text CC BY 4.0. The official pages stay their publishers'; `SOURCES.md` lists each with its terms.

To cite: Taza, "UAE utility tariffs: electricity and water rates of the seven emirates, with official sources",
{{GITHUB_URL}}, doi:{{DOI}}.

```bibtex
@misc{taza_uae_utility_tariffs,
  author       = {{Taza}},
  title        = {UAE utility tariffs: electricity and water rates of the seven emirates, with official sources},
  year         = {2026},
  howpublished = {\url{https://github.com/taza-ae/uae-utility-tariffs}},
  doi          = {{{DOI}}},
  note         = {Source: Taza (https://taza.ae), uae-utility-tariffs}
}
```
