// The page: reads the inputs, prices the month with js/index.js (copied here as tariffs.js) and draws the seven rows.
(function () {
  "use strict";
  var U = window.UaeUtilityTariffs, T = window.PAGE_TEXT, $ = function (id) { return document.getElementById(id); };
  var PARTS = ["electricity", "water", "sewerage", "vat", "fee"];
  var RIMS = ["#b9812a", "#1f5f78", "#c9532c", "#cfc8ba"];
  var LIMITS = {kwh: [0, 100000], m3: [0, 5000], rent: [0, 10000000], days: [1, 100]};
  var good = {kwh: 1500, m3: 20, rent: 0, days: 30};

  function fill(s, v) { return s.replace(/\{(\w+)\}/g, function (_, k) { return v[k]; }); }
  function n0(x) { return Math.round(x).toLocaleString("en-US"); }
  function n2(x) { return x.toLocaleString("en-US", {minimumFractionDigits: 2, maximumFractionDigits: 2}); }
  function northern(e) { return e !== "Abu Dhabi" && e !== "Dubai" && e !== "Sharjah"; }
  function radio(name) { return document.querySelector("input[name=" + name + "]:checked").value; }

  function read(id) {
    var raw = $(id).value.trim(), v = Number(raw), lim = LIMITS[id];
    var empty = raw === "" && !$(id).validity.badInput, ok = !empty && isFinite(v) && v >= lim[0] && v <= lim[1] && !$(id).validity.badInput;
    if (id === "days" && v !== Math.floor(v)) ok = false;
    if (empty && id === "rent") { ok = true; v = 0; }
    $(id + "-e").hidden = ok;
    $(id).setAttribute("aria-invalid", ok ? "false" : "true");
    if (!ok) $(id + "-e").textContent = fill(T.bad, {a: n0(lim[0]), b: n0(lim[1])});
    if (ok) good[id] = v;
    return good[id];
  }

  function price(emirate, customer, o, extra) {
    var b = U.bill({emirate: emirate, customer: customer, property: o.property, kwh: o.kwh + (extra || 0), water_m3: o.m3, days: o.days,
      annual_rent: o.rent || null, abu_dhabi_vat: o.vattop ? "on_top" : "included", include_meter_charges: o.meters});
    b.parts = {electricity: b.electricity, water: b.water, sewerage: b.sewerage, vat: b.vat, fee: b.municipality_fee};
    return b;
  }
  function lineName(l, emirate) {
    if (l.item === "fuel surcharge") return T["l_fuel_" + l.group];
    if (l.item === "meter service charge") return T["l_meter_" + l.group];
    if (l.group === "vat") return T.l_vat;
    if (l.group === "sewerage") return T.l_sewerage;
    if (l.group === "municipality_fee") return emirate === "Dubai" ? T.l_fee_dubai : T.l_fee_abudhabi;
    return T["l_" + l.group];
  }
  function quantity(l) {
    if (l.group === "vat" || l.group === "municipality_fee" || l.unit === "month") return "";
    var gallons = l.unit.indexOf("gallon") >= 0;
    if (gallons) return " <small>" + fill(T.gallons, {n: n0(l.quantity)}) + "</small>";
    return "";
  }
  function dial(i, share) {
    var a = (-125 + 250 * Math.min(1, share)) * Math.PI / 180, x = 23 + 12.5 * Math.sin(a), y = 23 - 12.5 * Math.cos(a), ticks = "";
    for (var k = 0; k <= 5; k++) {
      var t = (-125 + 50 * k) * Math.PI / 180;
      ticks += "<path d=\"M" + (23 + 13 * Math.sin(t)).toFixed(1) + " " + (23 - 13 * Math.cos(t)).toFixed(1) + "L" + (23 + 15.5 * Math.sin(t)).toFixed(1) + " " + (23 - 15.5 * Math.cos(t)).toFixed(1) + "\"/>";
    }
    return "<svg class=\"dial\" viewBox=\"0 0 46 46\" aria-hidden=\"true\"><circle cx=\"23\" cy=\"23\" r=\"22\" fill=\"" + RIMS[i % 4] +
      "\"/><circle cx=\"23\" cy=\"23\" r=\"17.5\" fill=\"#fbfaf7\"/><g stroke=\"#9aa3ad\" stroke-width=\"1.2\">" + ticks +
      "</g><path d=\"M23 23L" + x.toFixed(1) + " " + y.toFixed(1) + "\" stroke=\"#0b2545\" stroke-width=\"2.2\" stroke-linecap=\"round\"/><circle cx=\"23\" cy=\"23\" r=\"2.8\" fill=\"#8a6420\"/></svg>";
  }

  var opened = {};
  function draw() {
    var customer = radio("customer"), other = customer === "national" ? "expatriate" : "national";
    var o = {kwh: read("kwh"), m3: read("m3"), rent: read("rent"), days: read("days"), property: radio("property"),
      vattop: $("vattop").checked, meters: $("meters").checked};
    $("kwh-r").value = o.kwh; $("m3-r").value = o.m3;
    $("gal").textContent = fill(T.gallons, {n: n0(o.m3 * U.GALLONS_PER_M3)});
    document.querySelectorAll("[data-ex]").forEach(function (b) {
      b.setAttribute("aria-pressed", b.getAttribute("data-ex") === [o.kwh, o.m3, o.property].join(",") ? "true" : "false");
    });

    var list = U.EMIRATES.map(function (e, i) {
      return {e: e, i: i, b: price(e, customer, o), other: price(e, other, o), more: price(e, customer, o, 100)};
    });
    var max = Math.max.apply(null, list.map(function (r) { return Math.max(r.b.total, r.other.total); })) || 1;
    var step = Math.pow(10, Math.floor(Math.log10(max)));
    var full = [1, 1.5, 2, 3, 4, 5, 6, 8, 10].map(function (k) { return k * step; }).filter(function (v) { return v >= max; })[0];
    list.sort(function (a, b) { return b.b.total - a.b.total || a.i - b.i; });

    var hi = list[0], lo = list[list.length - 1], place = function (r) { return northern(r.e) ? T.northern_short : T.emirates[r.e]; };
    $("summary").textContent = hi.b.total === 0 ? T.summary_same
      : fill(T.summary, {a: place(hi), x: n0(hi.b.total), b: place(lo), y: n0(lo.b.total)});

    $("rows").innerHTML = list.map(function (r) {
      var b = r.b, segs = PARTS.filter(function (p) { return b.parts[p] > 0; });
      var label = segs.map(function (p) { return T["p_" + p] + " " + n0(b.parts[p]); }).join(", ");
      var open = "", utility = T.utilities[northern(r.e) ? "northern" : r.e];
      if (r.e === "Sharjah" && customer === "national" && b.kwh + b.water_m3 > 0) {
        var sur = Math.round(o.kwh * U.record("sharjah.electricity.fuel_surcharge").value * 100) / 100 +
          Math.round(o.m3 * U.GALLONS_PER_M3 * U.record("sharjah.water.fuel_surcharge").value * 100) / 100;
        open = "<p class=\"open\">" + fill(T.sharjah_open, {n: n0(b.total + sur * 1.05)}) + "</p>";
      }
      if (r.e === "Dubai" && customer === "national") open = "<p class=\"open\">" + T.dubai_2011 + "</p>";
      return "<div class=\"row\"><div class=\"head\">" + dial(r.i, b.total / full) +
        "<div class=\"name\">" + T.emirates[r.e] + "<small>" + utility + "</small></div>" +
        "<div class=\"sum\">" + fill(T.aed, {n: n0(b.total)}) + "<small>" + fill(T["other_" + other], {n: n0(r.other.total)}) + "</small></div></div>" +
        "<div class=\"track\" role=\"img\" aria-label=\"" + (label || "0") + "\" title=\"" + label + "\">" +
        (customer === "national" ? "<span class=\"ghost\" style=\"width:" + (100 * r.other.total / full) + "%\"></span>" : "") +
        "<span class=\"bar\" style=\"width:" + (100 * b.total / full) + "%\">" + segs.map(function (p) {
          return "<i style=\"flex:" + b.parts[p] + " 1 0;background:var(--" + p + ")\"></i>"; }).join("") + "</span></div>" + open +
        "<details data-e=\"" + r.e + "\"" + (opened[r.e] ? " open" : "") + "><summary>" + T.lines + "</summary><table><tbody>" +
        b.lines.map(function (l) {
          return "<tr><td>" + lineName(l, r.e) + quantity(l) + "</td><td><a href=\"" + sourceUrl(l.source).replace(/&/g, "&amp;") +
            "\" rel=\"noopener\">" + T.source + "</a></td><td class=\"n\">" + n2(l.amount) + "</td></tr>";
        }).join("") + "</tbody></table><p class=\"hint\">" + fill(T.next, {n: n2(r.more.total - b.total)}) +
        (r.e === "Abu Dhabi" && !o.vattop ? " " + T.vat_inside : "") + "</p></details></div>";
    }).join("");
    $("ghost").hidden = customer !== "national";

    var used = PARTS.filter(function (p) { return list.some(function (r) { return r.b.parts[p] > 0; }); });
    $("legend").innerHTML = used.map(function (p) { return "<span><i style=\"background:var(--" + p + ")\"></i>" + T["p_" + p] + "</span>"; }).join("");
    $("thead").innerHTML = "<th scope=\"col\">" + T.t_emirate + "</th>" + used.map(function (p) { return "<th scope=\"col\" class=\"n\">" + T["p_" + p] + "</th>"; }).join("") +
      "<th scope=\"col\" class=\"n\">" + T.t_total + "</th>";
    $("tbody").innerHTML = list.map(function (r) {
      return "<tr><td>" + T.emirates[r.e] + "</td>" + used.map(function (p) { return "<td class=\"n\">" + n2(r.b.parts[p]) + "</td>"; }).join("") +
        "<td class=\"n\"><strong>" + n2(r.b.total) + "</strong></td></tr>";
    }).join("");

    // the address keeps the inputs, so a month can be sent to someone and survives a change of language
    var q = "?kwh=" + o.kwh + "&m3=" + o.m3 + "&who=" + customer + "&home=" + o.property + (o.rent ? "&rent=" + o.rent : "") +
      (o.days !== 30 ? "&days=" + o.days : "") + (o.vattop ? "&vat=on_top" : "") + (o.meters ? "&meters=1" : "");
    var link = $("other-lang");
    link.href = link.getAttribute("href").split("?")[0] + q;
    if (started) try { history.replaceState(null, "", q); } catch (e) { /* opened from disk */ }
  }
  function sourceUrl(id) { return U.data.sources.filter(function (s) { return s.id === id; })[0].url; }

  var started = false;
  (function start() {
    var q = new URLSearchParams(location.search);
    if (q.get("lang") === "ar" && document.documentElement.lang !== "ar") { location.replace("ar/"); return; }
    ["kwh", "m3", "rent", "days"].forEach(function (id) { if (q.get(id) !== null && isFinite(Number(q.get(id)))) $(id).value = Number(q.get(id)); });
    [["who", "customer"], ["home", "property"]].forEach(function (p) {
      var el = [].filter.call(document.getElementsByName(p[1]), function (x) { return x.value === q.get(p[0]); })[0];
      if (el) el.checked = true;
    });
    $("vattop").checked = q.get("vat") === "on_top"; $("meters").checked = q.get("meters") === "1";
    if (q.get("rent") || q.get("days") || q.get("vat") || q.get("meters")) document.querySelector("form details").open = true;
    draw();
    started = true;
  })();

  $("kwh-r").addEventListener("input", function () { $("kwh").value = this.value; });
  $("m3-r").addEventListener("input", function () { $("m3").value = this.value; });
  $("f").addEventListener("input", draw);
  $("f").addEventListener("submit", function (e) { e.preventDefault(); });
  document.querySelector(".chips").addEventListener("click", function (e) {
    var b = e.target.closest("[data-ex]");
    if (!b) return;
    var v = b.getAttribute("data-ex").split(",");
    $("kwh").value = v[0]; $("m3").value = v[1];
    document.querySelector("input[name=property][value=" + v[2] + "]").checked = true;
    draw();
  });
  $("rows").addEventListener("toggle", function (e) { opened[e.target.getAttribute("data-e")] = e.target.open; }, true);
})();
