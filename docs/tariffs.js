// Residential electricity and water bills in the seven emirates, from the published tariffs.
// The same arithmetic as python/uae_utility_tariffs. Node: require("./js"); browser: window.UaeUtilityTariffs
// after loading js/data.js. MIT licence, Taza (https://taza.ae).
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory(require("./data.json"));
  else root.UaeUtilityTariffs = factory(root.UAE_UTILITY_TARIFFS_DATA);
})(typeof self !== "undefined" ? self : this, function (DATA) {
  "use strict";
  var RECORDS = DATA.records, SOURCES = {};
  DATA.sources.forEach(function (s) { SOURCES[s.id] = s; });
  var GALLONS_PER_M3 = 219.969;
  var AREAS = {"dubai": "dubai", "abu dhabi": "abudhabi", "sharjah": "sharjah", "ajman": "northern",
    "umm al quwain": "northern", "ras al khaimah": "northern", "fujairah": "northern"};
  var EMIRATES = ["Abu Dhabi", "Dubai", "Sharjah", "Ajman", "Umm Al Quwain", "Ras Al Khaimah", "Fujairah"];

  function r2(x) { return Math.floor(x * 100 + 0.5 + 1e-9) / 100; }
  function r3(x) { return Math.round(x * 1000) / 1000; }
  function today() { return new Date().toISOString().slice(0, 10); }

  function record(id, on, required) {
    on = on || today();
    for (var i = 0; i < RECORDS.length; i++) {
      var r = RECORDS[i];
      if (r.id === id && (r.from === null || r.from <= on) && (r.to === null || on < r.to)) return r;
    }
    if (required !== false) throw new Error("no documented version of " + id + " on " + on);
    return null;
  }
  function bands(quantity, list, scale) {
    var total = 0, floor = 0, left = quantity;
    for (var i = 0; i < list.length; i++) {
      var top = list[i].up_to === null ? null : list[i].up_to * scale;
      var part = top === null ? left : Math.min(left, top - floor);
      total += part * list[i].rate;
      left -= part;
      if (top !== null) floor = top;
      if (left <= 0) break;
    }
    return total;
  }
  function charge(rec, quantity, days) {
    if (rec.kind === "bands") return bands(quantity, rec.value, rec.period === "day" ? days : 1);
    return quantity * rec.value;
  }

  // o: {emirate, customer, property, kwh, water_m3, days, on, annual_rent, include_meter_charges, abu_dhabi_vat}
  function bill(o) {
    o = o || {};
    var emirate = o.emirate, customer = o.customer || "expatriate", property = o.property || "flat";
    var kwh = o.kwh || 0, water = o.water_m3 || 0, days = o.days == null ? 30 : o.days;
    var vatMode = o.abu_dhabi_vat || "included";
    var key = AREAS[String(emirate).trim().toLowerCase()];
    if (!key) throw new Error("emirate must be one of: " + EMIRATES.join(", "));
    if (customer !== "expatriate" && customer !== "national") throw new Error("customer must be 'expatriate' or 'national'");
    if (property !== "flat" && property !== "villa") throw new Error("property must be 'flat' or 'villa'");
    if (kwh < 0 || water < 0 || days <= 0) throw new Error("kwh and water_m3 must not be negative and days must be positive");
    if (vatMode !== "included" && vatMode !== "on_top") throw new Error("abu_dhabi_vat must be 'included' or 'on_top'");
    var on = o.on || today(), lines = [], notes = [];

    function add(group, item, rec, quantity, unit, amount) {
      lines.push({group: group, item: item, record: rec.id, source: rec.source, quantity: quantity, unit: unit, amount: r2(amount)});
      if (rec.from === null && rec.service !== "municipality_fee" && rec.service !== "sewerage" && rec.to === null) {
        var note = rec.id + ": the source gives no start date; it is the tariff published on " + rec.checked;
        if (notes.indexOf(note) < 0) notes.push(note);
      }
    }
    function metered(service, suffixes, quantity) {
      var rec = null;
      for (var i = 0; i < suffixes.length && !rec; i++) rec = record(key + "." + service + suffixes[i], on, false);
      if (!rec) throw new Error("no documented " + service + " tariff for " + customer + " customers in " + emirate + " on " + on);
      var gallons = rec.unit.indexOf("gallon") >= 0;
      var q = gallons ? quantity * GALLONS_PER_M3 : quantity;
      add(service, service, rec, q, gallons ? "imperial gallons" : (service === "electricity" ? "kWh" : "m3"), charge(rec, q, days));
    }

    var suffixes = key === "abudhabi" ? ["." + customer + "." + property, "." + customer + ".any"]
      : key === "northern" || customer === "national" ? ["." + customer] : [""];
    metered("electricity", suffixes, kwh);
    metered("water", suffixes, water);

    var leftOut = 0;                 // the surcharge an expatriate would pay on the same reading
    [["electricity", kwh], ["water", water]].forEach(function (p) {
      var rec = record(key + "." + p[0] + ".fuel_surcharge", on, false);
      if (rec) {
        var q = rec.unit.indexOf("gallon") >= 0 ? p[1] * GALLONS_PER_M3 : p[1];
        if (customer === "national") leftOut += r2(q * rec.value);
        else add(p[0], "fuel surcharge", rec, q, rec.unit.replace("AED per ", ""), q * rec.value);
      } else if (key === "dubai" && customer === "expatriate") throw new Error("Dubai's fuel surcharge is not documented here before October 2019");
    });
    if (key === "sharjah" && customer === "national") {
      notes.push("sharjah.electricity.national: no source says whether the fuel surcharge is billed to UAE nationals, so it is left out; at the general rates it would add AED " + leftOut.toFixed(2) + " before VAT");
    }
    if (key === "dubai" && o.include_meter_charges) {
      ["electricity", "water"].forEach(function (service) {
        var rec = record("dubai." + service + ".meter_charge", on, false);
        if (rec) add(service, "meter service charge", rec, 1, "month", rec.value);
      });
    }
    function sum(group) { return r2(lines.reduce(function (a, l) { return a + (l.group === group ? l.amount : 0); }, 0)); }
    var electricity = sum("electricity"), waterTotal = sum("water"), vat = 0;
    var vatRec = record(key + ".vat", on, false);
    if (vatRec) {
      if (key === "abudhabi" && vatMode === "included") {
        notes.push("abudhabi.vat: the tariff page says charges are inclusive of VAT at 5%, so nothing is added; the utility's FAQ reads the other way (abu_dhabi_vat='on_top')");
      } else if (key === "dubai") {
        vat = r2(r2(electricity * vatRec.value) + r2(waterTotal * vatRec.value));
      } else {
        vat = r2((electricity + waterTotal) * vatRec.value);
        if (key === "northern") notes.push("northern.vat: the utility's tariff page does not mention VAT; the UAE standard rate is added");
      }
    }
    if (vat) lines.push({group: "vat", item: "VAT", record: vatRec.id, source: vatRec.source, quantity: r2(electricity + waterTotal), unit: "AED", amount: vat});

    var sewerage = 0, rec = record(key + ".sewerage", on, false);
    if (rec && rec.kind === "rate" && customer === "expatriate") {
      var gallons = water * GALLONS_PER_M3;
      add("sewerage", "sewerage fee", rec, gallons, "imperial gallons", gallons * rec.value);
      sewerage = lines[lines.length - 1].amount;
    } else if (rec && rec.kind === "none_published") {
      notes.push("abudhabi.sewerage: no sewerage charge for homes is on the published tariff");
    } else if (key === "northern") {
      notes.push("sewerage in these emirates is billed by other bodies and is not in this file; see GAPS.md");
    }

    var fee = 0;
    if (o.annual_rent) {
      rec = record(key === "dubai" ? "dubai.housing_fee" : key + ".municipality_fee", on, false);
      if (rec && customer === "expatriate") {
        add("municipality_fee", key === "dubai" ? "housing fee" : "municipality fee", rec, o.annual_rent, "AED of yearly rent", o.annual_rent * rec.value / 12);
        fee = lines[lines.length - 1].amount;
        if (key === "abudhabi") notes.push("abudhabi.municipality_fee: charged on the rent or the rental index, whichever is higher");
      } else if (rec && key === "dubai") {
        notes.push("dubai.housing_fee: left out for UAE nationals, to whom it does not apply; see GAPS.md");
      } else if (!rec && (key === "sharjah" || key === "northern")) {
        notes.push("no fee on rent is collected with this utility's bill in the sources of this file");
      }
    }
    var utility = SOURCES[lines[0].source].publisher;
    lines.forEach(function (l) { l.quantity = r3(l.quantity); });
    return {emirate: emirate, utility: utility, customer: customer, property: property, on: on, days: days, kwh: kwh,
      water_m3: water, lines: lines, electricity: electricity, water: waterTotal, vat: vat,
      utility_total: r2(electricity + waterTotal + vat), sewerage: sewerage, municipality_fee: fee,
      total: r2(electricity + waterTotal + vat + sewerage + fee), notes: notes};
  }

  function compare(o) {
    var out = [];
    ["Abu Dhabi", "Dubai", "Sharjah", "Ajman"].forEach(function (emirate) {
      ["expatriate", "national"].forEach(function (customer) {
        var b;
        try { b = bill(Object.assign({}, o, {emirate: emirate, customer: customer})); } catch (e) { return; }
        if (emirate === "Ajman") b.emirate = "Ajman, Umm Al Quwain, Ras Al Khaimah, Fujairah";
        out.push(b);
      });
    });
    return out;
  }
  return {bill: bill, compare: compare, record: record, EMIRATES: EMIRATES, GALLONS_PER_M3: GALLONS_PER_M3, data: DATA};
});
