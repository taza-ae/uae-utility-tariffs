"""Read the official pages again and say whether the figures in this repository are still on them.

For every source with a "watch" list in data/sources.json the page is fetched and each phrase is looked for:
in the visible text ("text") or in the page source ("source", for rates that sit in a page's script).

    python3 tools/check_pages.py            check and print a report
    python3 tools/check_pages.py --update   also write data/page_state.json: the last day each page was read

Exit code 1: a page lost a phrase, which means it changed where a tariff stands; a person then reads the page and
edits data/records.json. Exit code 2: no figure is known to have changed, but something was not checked: a page did
not answer in three tries, or a page that only a person can read is due for its next reading. Both open an issue
(.github/workflows/check-pages.yml), so a check that could not be made is never taken for a check that passed.
A page whose other text changed while every phrase is still there is reported as "edited" and does not fail.
Standard library only.
"""
import datetime
import hashlib
import html
import json
import os
import re
import sys
import time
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


def fetch(url, timeout=40, tries=3, pause=10):
    req = urllib.request.Request(url, headers={"User-Agent": AGENT, "Accept-Language": "en"})
    for left in range(tries - 1, -1, -1):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read().decode("utf-8", "replace")
        except Exception:                           # noqa: BLE001
            if not left:
                raise
            time.sleep(pause)


def due_by_hand(sources, today):
    """Pages a script cannot read whose last reading by a person is older than the source allows."""
    out = []
    for s in sources:
        limit = s.get("read_again_after_days")
        if limit:
            age = (today - datetime.date.fromisoformat(s["read"])).days
            if age > limit:
                out.append("%s: %s (last read on %s, %d days ago)" % (s["id"], s["url"], s["read"], age))
    return out


def exit_code(changed, unreachable, due):
    return 1 if changed else 2 if (unreachable or due) else 0


def main(argv, get=fetch, day=None):
    with open(os.path.join(ROOT, "data", "sources.json"), encoding="utf-8") as f:
        sources = json.load(f)["sources"]
    old = {}
    if os.path.exists(STATE):
        with open(STATE, encoding="utf-8") as f:
            old = json.load(f)["pages"]
    day = day or datetime.date.today()
    today = day.isoformat()
    state, changed, unreachable, edited = {}, [], [], []
    for s in sources:
        if not s["watch"]:
            continue
        try:
            page = get(s["url"])
        except Exception as e:                      # noqa: BLE001  a closed door is a result, not a crash
            before = old.get(s["id"], {"fingerprint": None, "seen": None})
            unreachable.append("%s: %s (%s; last read on %s)" % (s["id"], s["url"], str(e)[:80], before["seen"] or "no day yet"))
            state[s["id"]] = before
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
    due = due_by_hand(sources, day)
    print("Read %d of %d watched pages on %s." % (len(state) - len(unreachable), len(state), today))
    for title, items in (("CHANGED: a tariff figure is no longer where it was", changed),
                         ("Edited: other figures between the watched phrases changed; every watched phrase is still there", edited),
                         ("NOT READ: these pages did not answer, so their figures were not checked", unreachable),
                         ("DUE: a person has to read these pages again", due)):
        if items:
            print("\n%s\n- %s" % (title, "\n- ".join(items)))
    print("\nRead by hand, not by this script:\n- " + "\n- ".join("%s: %s" % (s["id"], s["url"]) for s in by_hand))
    if "--update" in argv:
        with open(STATE, "w", encoding="utf-8") as f:
            json.dump({"about": "What tools/check_pages.py last saw: a fingerprint of the figures between the watched phrases of each page.",
                       "pages": state}, f, indent=1)
            f.write("\n")
    return exit_code(changed, unreachable, due)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
