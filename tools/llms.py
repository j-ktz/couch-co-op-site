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
text = ["# Couch Co-Op Studios", "", "> A small independent studio making iPhone apps with fair prices, clear privacy and real support.",
        "", "Contact: support@couchcoopstudios.com", "", "## On the App Store", ""] + live + ["", "## Coming soon (not yet available to download)", ""] + soon + [""]
(ROOT / "llms.txt").write_text("\n".join(text))
print("wrote llms.txt:", len(live), "live,", len(soon), "coming soon")
