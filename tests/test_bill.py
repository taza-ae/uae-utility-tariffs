"""Tests: bills worked out by hand from the official pages, the shared vectors, the records, the page check."""
import contextlib
import csv
import datetime
import io
import json
import os
import re
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(ROOT, "python"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import uae_utility_tariffs as ut    # noqa: E402
import check_pages    # noqa: E402

D = "2026-12-24"


def read(*path):
    with open(os.path.join(ROOT, *path), encoding="utf-8") as f:
        return f.read()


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

    def test_dubai_nationals(self):
        # Resolution 16 of 2011: 7.5, 9, 10.5 and 12.5 fils, steps at 2,000, 4,000 and 6,000 kWh, no fuel surcharge
        b = ut.bill("Dubai", "national", kwh=1500, water_m3=20, on=D, annual_rent=110000)
        self.assertEqual((b["electricity"], b["water"], b["vat"], b["sewerage"], b["municipality_fee"]), (112.5, 0, 5.63, 0, 0))
        self.assertEqual(b["total"], 118.13)
        self.assertTrue(any("housing_fee" in n for n in b["notes"]))
        b = ut.bill("Dubai", "national", "villa", kwh=7000, water_m3=100, on=D)
        self.assertEqual(b["electricity"], 150 + 180 + 210 + 125)
        self.assertEqual(b["water"], round((100 * 219.969 - 20000) * 0.015, 2))
        self.assertFalse(any("surcharge" in l["item"] for l in b["lines"]))

    def test_dubai_nationals_free_water_slab_doubled_in_october_2011(self):
        gallons = 60 * 219.969                                      # 13,198 gallons: above 10,000 and below 20,000
        self.assertEqual(ut.bill("Dubai", "national", water_m3=60, on="2011-09-30")["water"], round((gallons - 10000) * 0.015, 2))
        self.assertEqual(ut.bill("Dubai", "national", water_m3=60, on="2011-10-01")["water"], 0)
        with self.assertRaises(ValueError):
            ut.bill("Dubai", "national", kwh=100, on="2010-12-31")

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

    def test_sharjah_nationals(self):
        # 7.5 fils per kWh and 1.5 fils per gallon, one rate each; not the general slabs of SEWA's calculator
        b = ut.bill("Sharjah", "national", kwh=1500, water_m3=20, on=D)
        self.assertEqual((b["electricity"], b["water"], b["vat"], b["total"]), (112.5, 65.99, 8.92, 187.41))
        self.assertTrue(any("AED 112.00 before VAT" in n for n in b["notes"]), b["notes"])   # 1,500 x 0.06 + 4,399 x 0.005
        self.assertEqual(ut.bill("Sharjah", "national", kwh=9000, on=D)["electricity"], 675)

    def test_nationals_pay_less_in_every_emirate(self):
        for emirate in ut.EMIRATES:
            for kwh, m3 in ((600, 10), (1500, 20), (5000, 60), (12000, 200)):
                n, e = (ut.bill(emirate, c, "villa", kwh, m3, on=D)["utility_total"] for c in ("national", "expatriate"))
                self.assertLess(n, 0.4 * e, (emirate, kwh))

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
        cases = json.loads(read("tests", "vectors.json"))["cases"]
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

    def test_each_emirate_has_a_tariff_for_nationals_and_for_expatriates(self):
        self.assertEqual(len(ut.compare(1500, 20, on=D)), 8)
        for r in ut.RECORDS:
            if r["service"] in ("electricity", "water", "electricity_surcharge", "water_surcharge"):
                self.assertNotEqual(r["customer"], "any", r["id"])

    def test_the_source_of_a_2011_date_is_a_decision_of_2011(self):
        started = [r for r in ut.RECORDS if r["from"] and r["from"].startswith("2011")]
        self.assertEqual(len(started), 5)
        for r in started:
            self.assertIn(r.get("start_source", r["source"]), ("dubai_ecr16_2011", "wam_2011_dubai_water"), r["id"])

    def test_no_file_prices_a_sharjah_national_on_the_general_tariff(self):
        for row in csv.DictReader(io.StringIO(read("data", "comparison.csv"))):
            if row["emirate"] == "Sharjah" and row["customer"] == "national" and row["home"] == "flat_family":
                self.assertEqual(row["total_aed"], "187.41")
        for folder, dirs, files in os.walk(ROOT):
            dirs[:] = [d for d in dirs if d != ".git"]
            for name in files:
                if name.endswith((".md", ".txt", ".html", ".svg", ".py", ".js")) and name not in ("test_bill.py", "CHANGELOG.md"):
                    for line in read(folder, name).splitlines():
                        if "Sharjah" in line and "national" in line and "expatriate" not in line:
                            self.assertNotRegex(line, r"\b64[12]\b", name)

    def test_readme_table_is_the_comparison(self):
        readme = read("README.md")
        for r in csv.DictReader(io.StringIO(read("data", "comparison.csv"))):
            if r["home"] == "flat_family":
                bill = float(r["utility_total_aed"]) + float(r["sewerage_aed"])
                who = "UAE national" if r["customer"] == "national" else "expatriate"
                self.assertIn("| %s | %s | %s | %s | %s | %s | **%.2f** | %s |" % (
                    r["emirate"], who, r["electricity_aed"], r["water_aed"], r["vat_aed"], r["sewerage_aed"], bill,
                    r["fee_on_rent_aed"]), readme)

    def test_version_is_the_same_everywhere(self):
        v = ut.__version__
        for name, text in (("package.json", '"version": "%s"'), ("CITATION.cff", 'version: "%s"'), ("CHANGELOG.md", "## %s"),
                           ("python/pyproject.toml", 'version = "%s"'), (".zenodo.json", '"version": "%s"'),
                           (".github/editions/uae-utility-tariffs/notebook.py", 'RELEASE = "v%s"')):
            self.assertIn(text % v, read(name), name)

    def test_every_column_of_the_tables_is_described(self):
        columns = json.loads(read(".github", "editions", "uae-utility-tariffs", "columns.json"))
        for path in ("tariffs.csv", "history.csv", "data/comparison.csv"):
            header = next(csv.reader(io.StringIO(read(path))))
            self.assertEqual(list(columns[os.path.basename(path)]["columns"]), header, path)

    def test_no_private_paths(self):
        needle = "/" + "Users" + "/"
        for folder, _, files in os.walk(ROOT):
            if ".git" in folder.split(os.sep):
                continue
            for name in files:
                if name.endswith((".py", ".js", ".json", ".md", ".csv", ".yml", ".txt", ".cff")):
                    self.assertNotIn(needle, read(folder, name), name)


class CalculatorPage(unittest.TestCase):
    def test_both_languages_say_the_same_things(self):
        texts = json.loads(read("tools", "page", "text.json"))
        self.assertEqual(set(texts["en"]), set(texts["ar"]))
        self.assertEqual(len(texts["en"]["facts"]), len(texts["ar"]["facts"]))
        for key, value in texts["en"].items():
            if isinstance(value, str):
                self.assertEqual(sorted(re.findall(r"\{\w+\}", value)), sorted(re.findall(r"\{\w+\}", texts["ar"][key])), key)

    def test_the_age_of_dubais_national_tariff_is_said_beside_it(self):
        # "tariffs as published on" a day of this year alone made a decision of 2011 look like a page read today
        texts = json.loads(read("tools", "page", "text.json"))
        for path, lang in (("index.html", "en"), (os.path.join("ar", "index.html"), "ar")):
            self.assertIn("2011", texts[lang]["dubai_2011"])
            self.assertTrue(any("2011" in fact and "2023" in fact and fact in read("docs", path) for fact in texts[lang]["facts"]))
        self.assertIn('r.e === "Dubai" && customer === "national"', read("docs", "app.js"))
        for path in (("README.md",), (".github", "editions", "uae-utility-tariffs", "card.md")):
            self.assertRegex(" ".join(read(*path).replace("\n>", "\n").split()), "set by a decision of 2011, .{0,60} we found no later decision")

    def test_each_address_has_its_own_language_and_card(self):
        for path, lang in (("index.html", "en"), (os.path.join("ar", "index.html"), "ar")):
            html = read("docs", path)
            self.assertIn('<html lang="%s"' % lang, html)
            self.assertIn('property="og:image" content="https://taza-ae.github.io/uae-utility-tariffs/social.jpg"', html)
            card = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', html, re.S).group(1))
            self.assertEqual((card["inLanguage"], card["creator"]["name"]), (lang, "Taza"))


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

    def run_main(self, get, day):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = check_pages.main([], get=get, day=day)
        return code, out.getvalue()

    def test_a_page_that_does_not_answer_is_reported_and_fails(self):
        def closed(url):
            raise OSError("timed out")
        code, report = self.run_main(closed, datetime.date(2026, 12, 25))
        self.assertEqual(code, 2)
        self.assertIn("NOT READ", report)
        self.assertIn("Read 0 of 8 watched pages", report)

    def test_a_changed_page_outranks_a_silent_one(self):
        self.assertEqual(check_pages.exit_code(["x"], ["y"], []), 1)
        self.assertEqual(check_pages.exit_code([], [], []), 0)
        self.assertEqual(self.run_main(lambda url: "<html>nothing here</html>", datetime.date(2026, 12, 25))[0], 1)

    def test_a_page_read_by_hand_comes_due(self):
        sources = [{"id": "a", "url": "u", "read": "2026-12-24", "read_again_after_days": 35}, {"id": "b", "url": "u", "read": "2020-01-01"}]
        self.assertEqual(check_pages.due_by_hand(sources, datetime.date(2027, 1, 28)), [])
        self.assertEqual(len(check_pages.due_by_hand(sources, datetime.date(2027, 1, 29))), 1)


if __name__ == "__main__":
    unittest.main()
