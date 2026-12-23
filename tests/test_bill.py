"""Tests: bills worked out by hand from the official pages, the shared vectors, the records, the page check."""
import json
import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(ROOT, "python"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import uae_utility_tariffs as ut    # noqa: E402
import check_pages    # noqa: E402

D = "2026-12-23"


class ByHand(unittest.TestCase):
    def test_dubai_as_dewa_calculator(self):
        # DEWA's own calculator, 1,200 kWh and 18 m3 at December 2026 rates: AED 531.72
        # electricity 1,200 x 0.23 = 276.00, fuel 1,200 x 0.06 = 72.00, VAT 17.40
        # water 18 x 7.70 = 138.60, fuel 18 x 1.10 = 19.80, VAT 7.92
        b = ut.bill("Dubai", kwh=1200, water_m3=18, on="2026-12-13")
        self.assertEqual((b["electricity"], b["water"], b["vat"], b["utility_total"]), (348.0, 158.4, 25.32, 531.72))
        self.assertEqual(b["sewerage"], 79.19)                      # 18 x 219.969 gallons x 0.02

    def test_dubai_slabs(self):
        b = ut.bill("Dubai", kwh=7000, water_m3=60, on=D)
        self.assertEqual(b["lines"][0]["amount"], 460 + 560 + 640 + 380)
        self.assertEqual(b["lines"][1]["amount"], round(27 * 7.7 + 27 * 8.8 + 6 * 10.12, 2))

    def test_dubai_national_is_refused(self):
        with self.assertRaises(ValueError):
            ut.bill("Dubai", "national", kwh=100, water_m3=1)

    def test_abu_dhabi_daily_allowance(self):
        # expatriate flat: 20 kWh a day at 26.8 fils, the rest at 30.5; 0.7 m3 a day at 7.84, the rest at 10.41
        b = ut.bill("Abu Dhabi", kwh=900, water_m3=25, days=30, on=D)
        self.assertEqual(b["electricity"], round(600 * 0.268 + 300 * 0.305, 2))
        self.assertEqual(b["water"], round(21 * 7.84 + 4 * 10.41, 2))
        self.assertEqual(b["vat"], 0)
        longer = ut.bill("Abu Dhabi", kwh=900, water_m3=25, days=31, on=D)
        self.assertEqual(longer["electricity"], round(620 * 0.268 + 280 * 0.305, 2))
        top = ut.bill("Abu Dhabi", kwh=900, water_m3=25, on=D, abu_dhabi_vat="on_top")
        self.assertEqual(top["vat"], round((b["electricity"] + b["water"]) * 0.05, 2))

    def test_abu_dhabi_nationals_and_villas(self):
        b = ut.bill("Abu Dhabi", "national", "villa", kwh=13000, water_m3=250, on=D, annual_rent=200000)
        self.assertEqual(b["electricity"], round(12000 * 0.067 + 1000 * 0.075, 2))
        self.assertEqual(b["water"], round(210 * 2.09 + 40 * 2.60, 2))
        self.assertEqual(b["municipality_fee"], 0)                  # nationals are exempt
        self.assertEqual(ut.bill("Abu Dhabi", kwh=0, water_m3=0, on=D, annual_rent=120000)["municipality_fee"], 500)

    def test_abu_dhabi_history(self):
        self.assertEqual(ut.bill("Abu Dhabi", kwh=1000, water_m3=30, on="2014-12-31")["utility_total"], 216)
        self.assertEqual(ut.bill("Abu Dhabi", "national", kwh=1000, water_m3=30, on="2014-12-31")["utility_total"], 50)
        a = ut.bill("Abu Dhabi", kwh=1000, water_m3=30, on="2015-06-01")
        b = ut.bill("Abu Dhabi", kwh=1000, water_m3=30, on="2016-06-01")
        self.assertEqual(a["electricity"], round(600 * 0.21 + 400 * 0.318, 2))
        self.assertEqual(a["water"], round(21 * 5.95 + 9 * 9.90, 2))
        self.assertEqual(b["water"], round(21 * 5.95 + 9 * 10.55, 2))

    def test_sharjah_as_sewa_calculator(self):
        # the calculator's own arithmetic: slabs in fils, 6 fils and 0.5 fils surcharge, VAT on the lot
        b = ut.bill("Sharjah", kwh=3100, water_m3=40, on=D)
        gallons = 40 * 219.969
        e = (2000 * 23 + 1100 * 28) / 100 + 3100 * 6 / 100
        w = (6000 * 3.5 + (gallons - 6000) * 4) / 100 + gallons * 0.5 / 100
        self.assertAlmostEqual(b["electricity"], e, places=2)
        self.assertAlmostEqual(b["water"], w, delta=0.011)
        self.assertAlmostEqual(b["vat"], (e + w) * 0.05, delta=0.011)
        self.assertAlmostEqual(b["sewerage"], gallons * 0.015, delta=0.006)
        self.assertEqual(ut.bill("Sharjah", "national", kwh=3100, water_m3=40, on=D)["sewerage"], 0)
        self.assertEqual(ut.bill("Sharjah", kwh=3100, water_m3=40, on="2025-03-31")["sewerage"], 0)

    def test_northern_emirates(self):
        for emirate in ("Ajman", "Umm Al Quwain", "Ras Al Khaimah", "Fujairah"):
            b = ut.bill(emirate, kwh=4500, water_m3=56, on=D)
            self.assertEqual(b["electricity"], round(2000 * 0.23 + 2000 * 0.28 + 500 * 0.32 + 4500 * 0.05, 2))
            self.assertEqual(b["water"], round(27 * 7.7 + 28 * 8.8 + 1 * 10.12, 2))
            n = ut.bill(emirate, "national", kwh=4500, water_m3=56, on=D)
            self.assertEqual((n["electricity"], n["water"]), (337.5, 184.8))

    def test_bad_input(self):
        for kw in ({"emirate": "Doha"}, {"emirate": "Dubai", "kwh": -1}, {"emirate": "Dubai", "customer": "tourist"},
                   {"emirate": "Dubai", "property": "tent"}, {"emirate": "Dubai", "days": 0},
                   {"emirate": "Dubai", "kwh": 10, "on": "2019-01-01"}):
            with self.assertRaises(ValueError):
                ut.bill(**kw)


class Shared(unittest.TestCase):
    def test_vectors(self):
        cases = json.load(open(os.path.join(HERE, "vectors.json"), encoding="utf-8"))["cases"]
        self.assertGreater(len(cases), 250)
        for c in cases:
            if c.get("error"):
                with self.assertRaises(ValueError):
                    ut.bill(**c["input"])
                continue
            b = ut.bill(**c["input"])
            for k, v in c["result"].items():
                self.assertEqual(b[k], v, (c["input"], k))
            self.assertEqual([[l["record"], l["amount"]] for l in b["lines"]], c["lines"])

    def test_total_is_the_sum_of_lines(self):
        for b in ut.compare(2600, 31, annual_rent=90000, on=D):
            self.assertAlmostEqual(b["total"], sum(l["amount"] for l in b["lines"]), places=2)

    def test_more_use_never_costs_less(self):
        for emirate in ut.EMIRATES:
            last = -1
            for kwh in range(0, 9001, 250):
                t = ut.bill(emirate, kwh=kwh, water_m3=kwh / 60, on=D)["total"]
                self.assertGreaterEqual(t, last)
                last = t


class Records(unittest.TestCase):
    def test_built_files_are_current(self):
        out = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "build.py"), "--check"], capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)

    def test_every_record_has_an_official_page(self):
        for r in ut.RECORDS:
            s = ut.source(r["source"])
            self.assertTrue(s["url"].startswith("http"), r["id"])
            self.assertRegex(r["checked"], r"^20\d\d-\d\d-\d\d$")
            self.assertTrue(r["where"])

    def test_every_emirate_is_covered(self):
        self.assertEqual({e for r in ut.RECORDS for e in r["emirates"]}, set(ut.EMIRATES))

    def test_no_private_paths(self):
        needle = "/" + "Users" + "/"
        for folder, _, files in os.walk(ROOT):
            if ".git" in folder.split(os.sep):
                continue
            for name in files:
                if name.endswith((".py", ".js", ".json", ".md", ".csv", ".yml", ".txt", ".cff")):
                    self.assertNotIn(needle, open(os.path.join(folder, name), encoding="utf-8").read(), name)


class PageCheck(unittest.TestCase):
    PAGE = ("<html><script>const multipliers = [23, 28,\n 32, 38];</script><table><tr><td>Up to 2,000</td><td>23</td>"
            "<td>5</td></tr><tr><td>Above 6,000</td><td>38</td><td>5</td></tr></table></html>")
    WATCH = {"mode": "text", "phrases": ["Up to 2,000 23 5", "Above 6,000 38 5"]}

    def test_phrases_found_in_text_and_source(self):
        self.assertEqual(check_pages.check_page(self.PAGE, self.WATCH)[0], [])
        source = {"mode": "source", "phrases": ["const multipliers = [23, 28, 32, 38];"]}
        self.assertEqual(check_pages.check_page(self.PAGE, source)[0], [])
        self.assertEqual(check_pages.check_page(self.PAGE, {"mode": "text", "phrases": ["const multipliers"]})[0], ["const multipliers"])

    def test_a_changed_figure_is_caught(self):
        missing, _ = check_pages.check_page(self.PAGE.replace("<td>38</td>", "<td>40</td>"), self.WATCH)
        self.assertEqual(missing, ["Above 6,000 38 5"])
        edited = self.PAGE.replace("</tr><tr>", "</tr><tr><td>9</td></tr><tr>")
        self.assertEqual(check_pages.check_page(edited, self.WATCH)[0], [])
        self.assertNotEqual(check_pages.check_page(edited, self.WATCH)[1], check_pages.check_page(self.PAGE, self.WATCH)[1])


if __name__ == "__main__":
    unittest.main()
