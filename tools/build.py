"""Check data/records.json and data/sources.json, then write everything that is made from them:
the bundles the two libraries read, the flat tables, the comparison, SOURCES.md and the calculator page in docs/.

    python3 tools/build.py           write
    python3 tools/build.py --check   fail if a written file is out of date
"""
import csv
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
TODAY_OF_DATA = "2026-12-24"       # the day the comparison is priced on; moved by hand with each check of the pages

SERVICES = ("electricity", "electricity_surcharge", "electricity_meter_charge", "water", "water_surcharge",
            "water_meter_charge", "vat", "sewerage", "municipality_fee")
KINDS = ("bands", "rate", "amount", "share", "none_published")
HOMES = [("flat_small", "flat", 600, 10, 60000), ("flat_family", "flat", 1500, 20, 110000),
         ("villa", "villa", 5000, 60, 250000)]


def load(name):
    with open(os.path.join(ROOT, "data", name), encoding="utf-8") as f:
        return json.load(f)


def validate(records, sources):
    ids = {s["id"] for s in sources}
    assert len(ids) == len(sources), "source ids repeat"
    seen = {}
    for r in records:
        for k in ("id", "utility", "emirates", "service", "customer", "property", "kind", "value", "unit", "from", "to",
                  "source", "where", "checked"):
            assert k in r, (r.get("id"), "lacks", k)
        assert r["service"] in SERVICES and r["kind"] in KINDS, r["id"]
        assert r["customer"] in ("expatriate", "national", "any") and r["property"] in ("flat", "villa", "any"), r["id"]
        assert r["source"] in ids and r.get("start_source", r["source"]) in ids, (r["id"], r["source"])
        assert r["from"] is None or r["to"] is None or r["from"] < r["to"], r["id"]
        if r["kind"] == "bands":
            tops = [b["up_to"] for b in r["value"]]
            assert tops[-1] is None and tops[:-1] == sorted(tops[:-1]) and r.get("period") in ("month", "day"), r["id"]
            assert all(b["rate"] >= 0 for b in r["value"]), r["id"]
        for a in seen.get(r["id"], []):            # versions of one record must not overlap
            lo = max(a["from"] or "0000", r["from"] or "0000")
            hi = min(a["to"] or "9999", r["to"] or "9999")
            assert lo >= hi, ("versions overlap", r["id"])
        seen.setdefault(r["id"], []).append(r)
    for s in sources:
        for k in ("id", "title", "publisher", "url", "read", "how", "terms", "watch"):
            assert k in s, (s["id"], "lacks", k)
        assert s["url"].startswith("http"), s["id"]
    used = {r["source"] for r in records} | {r["start_source"] for r in records if "start_source" in r}
    notes = " ".join(r.get("note", "") for r in records)
    assert all(i in used or i in notes for i in ids - {"uae_electricity"}), "a source no record names"


def value_text(r):
    if r["kind"] == "bands":
        parts, floor = [], 0
        for b in r["value"]:
            parts.append(("%s to %s: %s" % (floor, b["up_to"], b["rate"])) if b["up_to"] is not None
                         else ("above %s: %s" % (floor, b["rate"])))
            floor = b["up_to"]
        return "; ".join(parts) + (" (per day of the billing period)" if r["period"] == "day" else " (per month)")
    return str(r["value"])


def table(rows, header):
    out = io.StringIO()
    w = csv.writer(out, lineterminator="\n")
    w.writerow(header)
    w.writerows(rows)
    return out.getvalue()


def sources_md(records, sources):
    by = {}
    for r in records:
        for i in {r["source"], r.get("start_source", r["source"])} | {x["id"] for x in sources if x["id"] in r.get("note", "")}:
            by.setdefault(i, []).append(r["id"])
    s = ["# Sources", "",
         "Every figure in [`data/records.json`](data/records.json) names one of the pages below and the place on it "
         "where the figure stands. This file is written by `tools/build.py` from "
         "[`data/sources.json`](data/sources.json); edit that file, not this one.", "",
         "None of these publishers offers an open licence. A tariff is a fact set by a public decision; this "
         "repository states the figures in its own tables and links each page. It republishes no page, PDF or image "
         "of theirs.", ""]
    for x in sources:
        s.append("## %s" % x["title"])
        s.append("")
        s.append("- Publisher: %s" % x["publisher"])
        s.append("- Page: <%s>" % x["url"])
        for u in x.get("also", []):
            s.append("- Also read: <%s>" % u)
        if x.get("archive"):
            s.append("- Archived copy: <%s>" % x["archive"])
        s.append("- Read on %s: %s" % (x["read"], x["how"]))
        s.append("- Reuse terms: %s" % x["terms"])
        s.append("- Watched by the weekly check: %s" % ("yes, %d phrases" % len(x["watch"]["phrases"]) if x["watch"] else "no, read by hand" + (
            "; the check says when %d days have passed" % x["read_again_after_days"] if x.get("read_again_after_days") else "")))
        ids = sorted(set(by.get(x["id"], [])))
        s.append("- Records: %s" % (", ".join("`%s`" % i for i in ids) if ids else "none; background for the README"))
        s.append("")
    return "\n".join(s)


def outputs():
    recs, srcs = load("records.json")["records"], load("sources.json")["sources"]
    validate(recs, srcs)
    bundle = json.dumps({"records": recs, "sources": srcs}, ensure_ascii=False, separators=(",", ":")) + "\n"
    out = {"python/uae_utility_tariffs/data.json": bundle, "js/data.json": bundle,
           "js/data.js": "window.UAE_UTILITY_TARIFFS_DATA=" + bundle.strip() + ";\n"}
    header = ["id", "utility", "emirates", "service", "customer", "property", "kind", "value", "unit", "from", "to",
              "source", "source_url", "start_source", "where", "checked", "note"]
    url = {s["id"]: s["url"] for s in srcs}
    row = lambda r: [r["id"], r["utility"], "; ".join(r["emirates"]), r["service"], r["customer"], r["property"], r["kind"],
                     value_text(r), r["unit"], r["from"] or "", r["to"] or "", r["source"], url[r["source"]], r.get("start_source", ""), r["where"],
                     r["checked"], r.get("note", "")]
    out["history.csv"] = table([row(r) for r in recs], header)
    out["tariffs.csv"] = table([row(r) for r in recs if (r["from"] is None or r["from"] <= TODAY_OF_DATA)
                                and (r["to"] is None or TODAY_OF_DATA < r["to"])], header)

    first = os.path.join(ROOT, "python", "uae_utility_tariffs", "data.json")
    if not os.path.exists(first):                  # the library reads its bundle when imported
        with open(first, "w", encoding="utf-8") as f:
            f.write(bundle)
    sys.path.insert(0, os.path.join(ROOT, "python"))
    import uae_utility_tariffs as ut
    ut.DATA = json.loads(bundle)
    ut.RECORDS, ut.SOURCES = ut.DATA["records"], {s["id"]: s for s in ut.DATA["sources"]}
    rows, facts = [], {"priced_on": TODAY_OF_DATA, "homes": {}}
    for name, prop, kwh, m3, rent in HOMES:
        facts["homes"][name] = {"property": prop, "kwh": kwh, "water_m3": m3, "yearly_rent_aed": rent, "bills": []}
        for b in ut.compare(kwh, m3, prop, 30, TODAY_OF_DATA, rent):
            rows.append([name, prop, kwh, m3, b["emirate"], b["customer"], "%.2f" % b["electricity"], "%.2f" % b["water"],
                         "%.2f" % b["vat"], "%.2f" % b["utility_total"], "%.2f" % b["sewerage"],
                         "%.2f" % b["municipality_fee"], "%.2f" % b["total"]])
            facts["homes"][name]["bills"].append({k: b[k] for k in ("emirate", "customer", "electricity", "water", "vat",
                                                                    "utility_total", "sewerage", "municipality_fee", "total")})
    out["data/comparison.csv"] = table(rows, ["home", "property", "kwh", "water_m3", "emirate", "customer", "electricity_aed",
                                              "water_aed", "vat_aed", "utility_total_aed", "sewerage_aed",
                                              "fee_on_rent_aed", "total_aed"])
    facts["records"] = len(recs)
    facts["records_in_force"] = out["tariffs.csv"].count("\n") - 1
    facts["sources"] = len(srcs)
    out["data/facts.json"] = json.dumps(facts, indent=1, ensure_ascii=False) + "\n"
    out["SOURCES.md"] = sources_md(recs, srcs)
    import build_page
    out.update(build_page.page_files(out["js/data.js"], ut.__version__))
    return out


if __name__ == "__main__":
    stale = []
    for path, text in outputs().items():
        full = os.path.join(ROOT, path)
        old = open(full, encoding="utf-8").read() if os.path.exists(full) else None
        if old != text:
            stale.append(path)
            if "--check" not in sys.argv:
                with open(full, "w", encoding="utf-8") as f:
                    f.write(text)
    if "--check" in sys.argv and stale:
        sys.exit("out of date, run tools/build.py: " + ", ".join(stale))
    print("ok" if "--check" in sys.argv else "built" + (": " + ", ".join(stale) if stale else ", nothing changed"))
