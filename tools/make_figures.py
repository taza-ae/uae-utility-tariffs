"""Draw the README chart from data/comparison.csv. Standard library only. python3 tools/make_figures.py"""
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
THEMES = {
    "light": {"bg": "#ffffff", "ink": "#0f2742", "sub": "#4a6178", "line": "#d9e2ea", "e": "#1c8fb8", "w": "#7fcfc0",
              "v": "#b9c8d6", "s": "#d0643b"},
    "dark": {"bg": "#0d1b2a", "ink": "#e8eef4", "sub": "#a3b4c4", "line": "#24384d", "e": "#4fbfe6", "w": "#7fd6c2",
             "v": "#5b7085", "s": "#ec8a62"},
}
FONT = "font-family=\"-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif\""
PARTS = (("electricity_aed", "e", "Electricity with fuel surcharge"), ("water_aed", "w", "Water with fuel surcharge"),
         ("vat_aed", "v", "VAT added on top"), ("sewerage_aed", "s", "Sewerage fee"))
SHORT = {"Ajman, Umm Al Quwain, Ras Al Khaimah, Fujairah": "Ajman, UAQ, RAK, Fujairah"}


def chart(c, rows):
    w, row_h, top = 880, 44, 104
    h = top + row_h * len(rows) + 62
    x0, pw = 250, 520
    peak = max(float(r["utility_total_aed"]) + float(r["sewerage_aed"]) for r in rows)
    scale = pw / (-(-peak // 100) * 100)
    s = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" %s>' % (w, h, FONT),
         '<rect width="%d" height="%d" fill="%s"/>' % (w, h, c["bg"]),
         '<text x="24" y="34" font-size="19" font-weight="700" fill="%s">One home, seven emirates, two kinds of customer</text>' % c["ink"],
         '<text x="24" y="56" font-size="13" fill="%s">A flat using %s kWh and %s m³ in a month, priced on each published residential tariff. AED.</text>'
         % (c["sub"], "{:,}".format(int(rows[0]["kwh"])), rows[0]["water_m3"])]
    lx = 24
    for key, col, name in PARTS:
        s.append('<rect x="%d" y="72" width="11" height="11" rx="2" fill="%s"/><text x="%d" y="82" font-size="12" fill="%s">%s</text>'
                 % (lx, c[col], lx + 17, c["sub"], name))
        lx += 40 + int(len(name) * 6.4)
    for i, r in enumerate(rows):
        y = top + i * row_h
        who = "expatriate" if r["customer"] == "expatriate" else "UAE national"
        s.append('<text x="%d" y="%d" font-size="13.5" font-weight="700" text-anchor="end" fill="%s">%s</text>'
                 % (x0 - 12, y + 14, c["ink"], SHORT.get(r["emirate"], r["emirate"])))
        s.append('<text x="%d" y="%d" font-size="12" text-anchor="end" fill="%s">%s</text>' % (x0 - 12, y + 30, c["sub"], who))
        x = x0
        for key, col, _ in PARTS:
            v = float(r[key]) * scale
            if v > 0:
                s.append('<rect x="%.1f" y="%d" width="%.1f" height="26" fill="%s"/>' % (x, y + 2, max(v - 1, 0.5), c[col]))
                x += v
        s.append('<text x="%.1f" y="%d" font-size="13.5" font-weight="700" fill="%s">%s</text>'
                 % (x + 8, y + 20, c["ink"], "{:,.0f}".format(float(r["utility_total_aed"]) + float(r["sewerage_aed"]))))
    y = top + row_h * len(rows) + 14
    s.append('<text x="24" y="%d" font-size="11.5" fill="%s">Fees on rent (Dubai housing fee, Abu Dhabi municipality fee) are left out here. Abu Dhabi: VAT inside the published rates, as its tariff page says.</text>' % (y, c["sub"]))
    s.append('<text x="24" y="%d" font-size="11.5" fill="%s">Source: Taza (https://taza.ae), uae-utility-tariffs. Sharjah, UAE national: without fuel surcharge, see GAPS.md.</text>' % (y + 18, c["sub"]))
    s.append('<text x="%d" y="%d" font-size="11.5" font-weight="700" text-anchor="end" fill="%s">taza.ae</text>' % (w - 24, y + 18, c["ink"]))
    s.append("</svg>")
    return "\n".join(s) + "\n"


if __name__ == "__main__":
    rows = [r for r in csv.DictReader(open(os.path.join(ROOT, "data", "comparison.csv"), encoding="utf-8")) if r["home"] == "flat_family"]
    rows.sort(key=lambda r: -(float(r["utility_total_aed"]) + float(r["sewerage_aed"])))
    os.makedirs(os.path.join(ROOT, "img"), exist_ok=True)
    for theme, c in THEMES.items():
        with open(os.path.join(ROOT, "img", "one-home-seven-emirates-%s.svg" % theme), "w", encoding="utf-8") as f:
            f.write(chart(c, rows))
    print("figures written")
