#!/usr/bin/env python3
"""Write llms.txt, a plain summary of the studio's apps for AI tools. Run from the repo root: python3 tools/llms.py"""
import pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from hub import APPS  # noqa: E402
SITE = "https://couchcoopstudios.com"
live, soon = [], []
for a in APPS:
    page = (ROOT / a["slug"] / "index.html").read_text()
    ids = re.findall(r"apps\.apple\.com/(?:[a-z]{2}/)?app/(?:[a-z0-9-]+/)?id(\d+)", page)
    store = f' App Store: https://apps.apple.com/app/id{a.get("appid") or ids[0]}' if a["live"] and (a.get("appid") or ids) else ""
    (live if a["live"] else soon).append(f'- [{a["name"]}]({SITE}/{a["slug"]}/): {a["line"]}{store}')
# Each guide page is written by hand or by its own script; this list only points AI tools to them.
GUIDES = [("Texas journeyman electrician exam", "texas-journeyman-electrician-exam"), ("Colorado journeyman electrician exam", "colorado-journeyman-electrician-exam"),
          ("Michigan journeyman electrician exam", "michigan-journeyman-electrician-exam"), ("How to find answers fast in an open-book electrical exam", "find-answers-fast-open-book-electrical-exam")]
guides = [f"- [{n}]({SITE}/tabbed/guide/{f}.html)" for n, f in GUIDES]
text = ["# Couch Co-Op Studios", "", "> A small independent studio making iPhone apps with fair prices, clear privacy and real support.",
        "", "Contact: support@couchcoopstudios.com", "", "## On the App Store", ""] + live + ["", "## Free electrician exam guides", ""] + guides + ["", "## Coming soon (not yet available to download)", ""] + soon + [""]
(ROOT / "llms.txt").write_text("\n".join(text))
print("wrote llms.txt:", len(live), "live,", len(soon), "coming soon")
