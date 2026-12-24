"""Residential electricity and water bills in the seven emirates, from the published tariffs.

    import uae_utility_tariffs as ut
    ut.bill("Sharjah", kwh=1500, water_m3=20)["total"]
    ut.bill("Abu Dhabi", customer="national", property="villa", kwh=6000, water_m3=90)
    ut.compare(kwh=1500, water_m3=20)          # the same home on every tariff

Every figure is a record of data/records.json with its official source; nothing is assumed silently: what the
function had to assume is in the result's "notes". Standard library only. MIT licence, Taza (https://taza.ae).
"""
import datetime
import json
import math
import os

__version__ = "1.1.0"
_HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_HERE, "data.json"), encoding="utf-8") as _f:
    DATA = json.load(_f)
RECORDS = DATA["records"]
SOURCES = {s["id"]: s for s in DATA["sources"]}

GALLONS_PER_M3 = 219.969          # imperial gallons in a cubic metre
AREAS = {"dubai": "dubai", "abu dhabi": "abudhabi", "sharjah": "sharjah", "ajman": "northern",
         "umm al quwain": "northern", "ras al khaimah": "northern", "fujairah": "northern"}
EMIRATES = ["Abu Dhabi", "Dubai", "Sharjah", "Ajman", "Umm Al Quwain", "Ras Al Khaimah", "Fujairah"]


def _r2(x):
    return math.floor(x * 100 + 0.5 + 1e-9) / 100


def record(record_id, on=None, required=True):
    """The version of a record in force on a day (ISO date; today when left out)."""
    on = on or datetime.date.today().isoformat()
    for r in RECORDS:
        if r["id"] == record_id and (r["from"] is None or r["from"] <= on) and (r["to"] is None or on < r["to"]):
            return r
    if required:
        raise ValueError("no documented version of %s on %s" % (record_id, on))
    return None


def source(source_id):
    return SOURCES[source_id]


def _bands(quantity, bands, scale=1.0):
    """Charge band by band: each part of the quantity at the rate of the band it falls in."""
    total, floor, left = 0.0, 0.0, quantity
    for b in bands:
        top = None if b["up_to"] is None else b["up_to"] * scale
        part = left if top is None else min(left, top - floor)
        total += part * b["rate"]
        left -= part
        if top is not None:
            floor = top
        if left <= 0:
            break
    return total


def _charge(rec, quantity, days):
    if rec["kind"] == "bands":
        return _bands(quantity, rec["value"], days if rec.get("period") == "day" else 1.0)
    return quantity * rec["value"]


def bill(emirate, customer="expatriate", property="flat", kwh=0, water_m3=0, days=30, on=None, annual_rent=None,
         include_meter_charges=False, abu_dhabi_vat="included"):
    """One bill.

    emirate   one of EMIRATES
    customer  'expatriate' or 'national' (a UAE national billed at the citizens' tariff)
    property  'flat' or 'villa'; it changes the daily allowance in Abu Dhabi only
    kwh, water_m3  what the meters counted in the billing period
    days      length of the billing period; it scales the daily allowances of Abu Dhabi. Monthly slabs are
              applied as published, whatever the number of days
    on        the day whose tariff applies (ISO date); today when left out
    annual_rent  yearly rent in AED: adds the fee collected with the bill in Dubai (housing fee) and Abu Dhabi
              (municipality fee)
    include_meter_charges  add DEWA's monthly meter service charges (Dubai)
    abu_dhabi_vat  'included' (the tariff page's wording) or 'on_top' (the wording of the utility's FAQ)
    """
    key = AREAS.get(str(emirate).strip().lower())
    if key is None:
        raise ValueError("emirate must be one of: " + ", ".join(EMIRATES))
    if customer not in ("expatriate", "national"):
        raise ValueError("customer must be 'expatriate' or 'national'")
    if property not in ("flat", "villa"):
        raise ValueError("property must be 'flat' or 'villa'")
    if kwh < 0 or water_m3 < 0 or days <= 0:
        raise ValueError("kwh and water_m3 must not be negative and days must be positive")
    if abu_dhabi_vat not in ("included", "on_top"):
        raise ValueError("abu_dhabi_vat must be 'included' or 'on_top'")
    on = on or datetime.date.today().isoformat()
    lines, notes = [], []

    def add(group, item, rec, quantity, unit, amount):
        lines.append({"group": group, "item": item, "record": rec["id"], "source": rec["source"], "quantity": quantity,
                      "unit": unit, "amount": _r2(amount)})
        if rec["from"] is None and rec["service"] not in ("municipality_fee", "sewerage") and rec["to"] is None:
            note = "%s: the source gives no start date; it is the tariff published on %s" % (rec["id"], rec["checked"])
            if note not in notes:
                notes.append(note)

    def metered(service, suffixes, quantity_m3_or_kwh):
        for suffix in suffixes:
            rec = record("%s.%s%s" % (key, service, suffix), on, required=False)
            if rec:
                break
        else:
            raise ValueError("no documented %s tariff for %s customers in %s on %s"
                             % (service, customer, emirate, on))
        gallons = "gallon" in rec["unit"]
        quantity = quantity_m3_or_kwh * GALLONS_PER_M3 if gallons else quantity_m3_or_kwh
        unit = "imperial gallons" if gallons else ("kWh" if service == "electricity" else "m3")
        add(service, service, rec, quantity, unit, _charge(rec, quantity, days))
        return rec

    if key == "abudhabi":
        suffixes = [".%s.%s" % (customer, property), ".%s.any" % customer]
    elif key == "northern" or customer == "national":
        suffixes = [".%s" % customer]
    else:
        suffixes = [""]
    metered("electricity", suffixes, kwh)
    metered("water", suffixes, water_m3)

    left_out = 0.0                 # the surcharge an expatriate would pay on the same reading
    for service, group, quantity in (("electricity", "electricity", kwh), ("water", "water", water_m3)):
        rec = record("%s.%s.fuel_surcharge" % (key, service), on, required=False)
        if rec:
            q = quantity * GALLONS_PER_M3 if "gallon" in rec["unit"] else quantity
            if customer == "national":
                left_out += _r2(q * rec["value"])
            else:
                add(group, "fuel surcharge", rec, q, rec["unit"].replace("AED per ", ""), q * rec["value"])
        elif key == "dubai" and customer == "expatriate":
            raise ValueError("Dubai's fuel surcharge is not documented here before October 2019")
    if key == "sharjah" and customer == "national":
        notes.append("sharjah.electricity.national: no source says whether the fuel surcharge is billed to UAE nationals, so "
                     "it is left out; at the general rates it would add AED %.2f before VAT" % left_out)
    if key == "dubai" and include_meter_charges:
        for service in ("electricity", "water"):
            rec = record("dubai.%s.meter_charge" % service, on, required=False)
            if rec:
                add(service, "meter service charge", rec, 1, "month", rec["value"])

    electricity = _r2(sum(l["amount"] for l in lines if l["group"] == "electricity"))
    water = _r2(sum(l["amount"] for l in lines if l["group"] == "water"))
    vat = 0.0
    vat_rec = record("%s.vat" % key, on, required=False)
    if vat_rec:
        if key == "abudhabi" and abu_dhabi_vat == "included":
            notes.append("abudhabi.vat: the tariff page says charges are inclusive of VAT at 5%, so nothing is added; "
                         "the utility's FAQ reads the other way (abu_dhabi_vat='on_top')")
        elif key == "dubai":
            vat = _r2(_r2(electricity * vat_rec["value"]) + _r2(water * vat_rec["value"]))
        else:
            vat = _r2((electricity + water) * vat_rec["value"])
            if key == "northern":
                notes.append("northern.vat: the utility's tariff page does not mention VAT; the UAE standard rate is added")
    if vat:
        lines.append({"group": "vat", "item": "VAT", "record": vat_rec["id"], "source": vat_rec["source"],
                      "quantity": _r2(electricity + water), "unit": "AED", "amount": vat})

    sewerage = 0.0
    rec = record("%s.sewerage" % key, on, required=False)
    if rec and rec["kind"] == "rate" and customer == "expatriate":
        gallons = water_m3 * GALLONS_PER_M3
        add("sewerage", "sewerage fee", rec, gallons, "imperial gallons", gallons * rec["value"])
        sewerage = lines[-1]["amount"]
    elif rec and rec["kind"] == "none_published":
        notes.append("abudhabi.sewerage: no sewerage charge for homes is on the published tariff")
    elif key == "northern":
        notes.append("sewerage in these emirates is billed by other bodies and is not in this file; see GAPS.md")

    fee = 0.0
    if annual_rent:
        rec = record("dubai.housing_fee" if key == "dubai" else "%s.municipality_fee" % key, on, required=False)
        if rec and customer == "expatriate":
            add("municipality_fee", "housing fee" if key == "dubai" else "municipality fee", rec, annual_rent,
                "AED of yearly rent", annual_rent * rec["value"] / 12)
            fee = lines[-1]["amount"]
            if key == "abudhabi":
                notes.append("abudhabi.municipality_fee: charged on the rent or the rental index, whichever is higher")
        elif rec and key == "dubai":
            notes.append("dubai.housing_fee: left out for UAE nationals, to whom it does not apply; see GAPS.md")
        elif not rec and key in ("sharjah", "northern"):
            notes.append("no fee on rent is collected with this utility's bill in the sources of this file")

    utility = SOURCES[lines[0]["source"]]["publisher"]
    for l in lines:
        l["quantity"] = round(l["quantity"], 3)
    return {"emirate": emirate, "utility": utility, "customer": customer, "property": property, "on": on, "days": days,
            "kwh": kwh, "water_m3": water_m3, "lines": lines, "electricity": electricity, "water": water, "vat": vat,
            "utility_total": _r2(electricity + water + vat), "sewerage": sewerage, "municipality_fee": fee,
            "total": _r2(electricity + water + vat + sewerage + fee), "notes": notes}


def compare(kwh, water_m3, property="flat", days=30, on=None, annual_rent=None):
    """The same consumption on every tariff: Abu Dhabi, Dubai, Sharjah and the four northern emirates (one tariff),
    for expatriates and for UAE nationals."""
    out = []
    for emirate in ("Abu Dhabi", "Dubai", "Sharjah", "Ajman"):
        for customer in ("expatriate", "national"):
            try:
                b = bill(emirate, customer, property, kwh, water_m3, days, on, annual_rent)
            except ValueError:
                continue
            if emirate == "Ajman":
                b["emirate"] = "Ajman, Umm Al Quwain, Ras Al Khaimah, Fujairah"
            out.append(b)
    return out
