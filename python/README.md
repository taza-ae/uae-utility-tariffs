# uae-utility-tariffs

Residential electricity and water tariffs of the seven emirates of the UAE, with a function that computes a bill.

```python
import uae_utility_tariffs as ut
ut.bill("Dubai", kwh=1200, water_m3=18)["utility_total"]
ut.compare(kwh=1500, water_m3=20)
```

Every figure has its official page: https://github.com/taza-ae/uae-utility-tariffs

Source: Taza (https://taza.ae), uae-utility-tariffs. Code MIT, data CC BY 4.0.
