"""The calculator page, made from tools/page: docs/index.html in English and docs/ar/index.html in Arabic.
Called by tools/build.py; both addresses hold their own text, title and description, readable without a script."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = "https://taza-ae.github.io/uae-utility-tariffs/"
OUTSIDE_SCRIPT = ("title", "description", "h1", "lead", "heroalt")


def page_files(js_data, version):
    with open(os.path.join(HERE, "page", "text.json"), encoding="utf-8") as f:
        texts = json.load(f)
    with open(os.path.join(HERE, "page", "page.html"), encoding="utf-8") as f:
        template = f.read()
    with open(os.path.join(HERE, "..", "js", "index.js"), encoding="utf-8") as f:
        out = {"docs/tariffs.js": f.read(), "docs/data.js": js_data}
    for lang, path, up, other in (("en", "docs/index.html", "", "ar"), ("ar", "docs/ar/index.html", "../", "en")):
        t = texts[lang]
        address = BASE + ("ar/" if lang == "ar" else "")
        card = {"@context": "https://schema.org", "@type": "WebApplication", "name": t["h1"], "description": t["description"],
                "url": address, "inLanguage": lang, "applicationCategory": "FinanceApplication", "operatingSystem": "Any",
                "browserRequirements": "Requires JavaScript", "isAccessibleForFree": True, "softwareVersion": version,
                "image": BASE + "social.jpg", "license": "https://creativecommons.org/licenses/by/4.0/",
                "isBasedOn": "https://github.com/taza-ae/uae-utility-tariffs",
                "offers": {"@type": "Offer", "price": "0", "priceCurrency": "AED"},
                "creator": {"@type": "Organization", "name": "Taza", "url": "https://taza.ae/"}}
        values = dict({k: v for k, v in t.items() if isinstance(v, str)},
                      lang=lang, dir="rtl" if lang == "ar" else "ltr", locale="ar_AE" if lang == "ar" else "en_AE",
                      base=BASE, self=address, up=up, other_lang=other, other_name="العربية" if other == "ar" else "English",
                      other_href="ar/" if lang == "en" else "../",
                      foot=t["foot"].replace("{date}", t["date"]),
                      facts="".join("<li>%s</li>" % x for x in t["facts"]),
                      jsonld=json.dumps(card, ensure_ascii=False).replace("</", "<\\/"),
                      text=json.dumps({k: v for k, v in t.items() if k not in OUTSIDE_SCRIPT + ("facts", "sources", "foot", "date")},
                                      ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"))
        html = template
        for k, v in values.items():
            html = html.replace("{{%s}}" % k, v)
        assert "{{" not in html, (path, html[html.index("{{"):][:40])
        out[path] = html
    return out
