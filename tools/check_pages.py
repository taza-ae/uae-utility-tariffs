"""Read the official pages again and say whether the figures in this repository are still on them.

For every source with a "watch" list in data/sources.json the page is fetched and each phrase is looked for:
in the visible text ("text") or in the page source ("source", for rates that sit in a page's script).

    python3 tools/check_pages.py            check, print a report, exit 1 if a page lost a phrase
    python3 tools/check_pages.py --update   also write data/page_state.json (run after the records were re-read)

A phrase that is gone means the page changed where a tariff stands: a person then reads the page and edits
data/records.json. A page whose other text changed while every phrase is still there is reported as "edited" and
does not fail. A page that cannot be reached is reported and fails only with --strict, because these sites
are sometimes closed to visitors from abroad. Standard library only.
"""
import datetime
import hashlib
import html
import json
import os
import re
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
STATE = os.path.join(ROOT, "data", "page_state.json")
AGENT = "Mozilla/5.0 (compatible; tariff-page-check; +https://github.com/taza-ae/uae-utility-tariffs)"


def squeeze(text):
    return re.sub(r"\s+", " ", text).strip()


def visible_text(page):
    page = re.sub(r"(?is)<script.*?</script>|<style.*?</style>|<!--.*?-->", " ", page)
    page = re.sub(r"<[^>]+>", " ", page)
    return squeeze(html.unescape(page))


def numbers(text):
    """The figures of a page, in order: what its fingerprint is made of."""
    return re.findall(r"\d+(?:[.,]\d+)*", text)


def check_page(page, watch):
    """-> (missing phrases, fingerprint of the figures on the page)"""
    text = squeeze(page) if watch["mode"] == "source" else visible_text(page)
    missing = [p for p in watch["phrases"] if squeeze(p) not in text]
    start = min([text.find(squeeze(p)) for p in watch["phrases"] if squeeze(p) in text] or [0])
    end = max([text.find(squeeze(p)) + len(squeeze(p)) for p in watch["phrases"] if squeeze(p) in text] or [0])
    mark = hashlib.sha256(" ".join(numbers(text[start:end])).encode("utf-8")).hexdigest()[:16]
    return missing, mark


def fetch(url, timeout=40):
    req = urllib.request.Request(url, headers={"User-Agent": AGENT, "Accept-Language": "en"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


def main(argv):
    with open(os.path.join(ROOT, "data", "sources.json"), encoding="utf-8") as f:
        sources = json.load(f)["sources"]
    old = {}
    if os.path.exists(STATE):
        with open(STATE, encoding="utf-8") as f:
            old = json.load(f)["pages"]
    today = datetime.date.today().isoformat()
    state, changed, unreachable, edited = {}, [], [], []
    for s in sources:
        if not s["watch"]:
            continue
        try:
            page = fetch(s["url"])
        except Exception as e:                      # noqa: BLE001  a closed door is a result, not a crash
            unreachable.append("%s: %s (%s)" % (s["id"], s["url"], str(e)[:80]))
            state[s["id"]] = old.get(s["id"], {"fingerprint": None, "seen": None})
            continue
        missing, mark = check_page(page, s["watch"])
        before = old.get(s["id"], {})
        if missing:
            changed.append("%s: %s\n    no longer on the page: %s" % (s["id"], s["url"], "; ".join(missing)))
        elif before.get("fingerprint") and before["fingerprint"] != mark:
            edited.append("%s: %s" % (s["id"], s["url"]))
        state[s["id"]] = {"fingerprint": mark if not missing else before.get("fingerprint"),
                          "seen": today if not missing else before.get("seen")}
    by_hand = [s for s in sources if not s["watch"]]
    print("Checked %d pages on %s." % (len(state), today))
    for title, items in (("CHANGED: a tariff figure is no longer where it was", changed),
                         ("Edited: other figures between the watched phrases changed; every watched phrase is still there", edited),
                         ("Not reached", unreachable)):
        if items:
            print("\n%s\n- %s" % (title, "\n- ".join(items)))
    print("\nRead by hand, not by this script:\n- " + "\n- ".join("%s: %s" % (s["id"], s["url"]) for s in by_hand))
    if "--update" in argv:
        with open(STATE, "w", encoding="utf-8") as f:
            json.dump({"about": "What tools/check_pages.py last saw: a fingerprint of the figures between the watched phrases of each page.",
                       "pages": state}, f, indent=1)
            f.write("\n")
    if changed or (unreachable and "--strict" in argv):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
