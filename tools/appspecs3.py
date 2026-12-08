"""App page spec for Wishmallow (tools/apppage.py). No em dashes (house style)."""
import landing

NAVY = "#0B1A4A"
URL = "https://couchcoopstudios.com/wishmallow/"
TITLE = "Wishmallow: Cozy Dollhouse Life Sim for iPhone"
DESC = ("A cozy 3D dollhouse for iPhone: build a little house, wish for furniture and watch your pals "
        "cook, nap and chat. No ads, no timers.")

WISHMALLOW = dict(
 name="Wishmallow", live=False, soon="Coming soon on the App Store",
 head=dict(
  title=TITLE,
  meta=[f'<meta name="description" content="{DESC}">',
        f'<link rel="canonical" href="{URL}">',
        '<meta property="og:title" content="Wishmallow: a cozy dollhouse that grants wishes">',
        '<meta property="og:description" content="Build a little 3D house, wish for any piece of furniture and watch your pals live in it. Pay once. No ads, no timers.">',
        f'<meta property="og:url" content="{URL}">',
        '<meta property="og:type" content="website">',
        f'<meta property="og:image" content="{URL}img/icon.png">',
        '<meta name="twitter:card" content="summary">'],
  ld=[
    '<script type="application/ld+json">{"@context": "https://schema.org", "@type": "SoftwareApplication", "name": "Wishmallow", "operatingSystem": "iOS", "applicationCategory": "GameApplication", "description": "A cozy 3D dollhouse for iPhone: build a little house, wish for furniture and watch your pals cook, nap and chat. No ads, no timers.", "url": "https://couchcoopstudios.com/wishmallow/", "image": "https://couchcoopstudios.com/wishmallow/img/icon.png", "publisher": {"@type": "Organization", "name": "Couch Co-Op Studios", "url": "https://couchcoopstudios.com/"}}</script>',
    '<script type="application/ld+json">{"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": "How do wishes work?", "acceptedAnswer": {"@type": "Answer", "text": "You type a few words. They go to our wish helper, where Claude, an AI from Anthropic, picks the shape, colors and pattern from the game\'s own pieces. If the helper can\'t be reached, the game designs the piece on your phone instead."}}, {"@type": "Question", "name": "Is it safe for kids?", "acceptedAnswer": {"@type": "Answer", "text": "Wishmallow is made for all ages. The wish helper keeps everything cute and turns down wishes that aren\'t, and every wished item has a Report button."}}, {"@type": "Question", "name": "Do I need an account?", "acceptedAnswer": {"@type": "Answer", "text": "No. There\'s no sign-up and nothing to log in to. Your house is saved on your phone."}}, {"@type": "Question", "name": "Is it a subscription?", "acceptedAnswer": {"@type": "Answer", "text": "No. Mallow Magic is a one-time $6.99, and the free game never runs out or makes you wait."}}]}</script>',
    '<script type="application/ld+json">{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Apps", "item": "https://couchcoopstudios.com/"}, {"@type": "ListItem", "position": 2, "name": "Wishmallow", "item": "https://couchcoopstudios.com/wishmallow/"}]}</script>'],
  js=[]),
 bg="#FBF3E4", bg2="#F4E6CF", a="#F6A9B8", ink=NAVY, a2="#FFD25E", a3="#7DB36A", band="#2C2A4A",
 nav=[("Wishes", "#wish"), ("Pricing", "#pricing")],
 status="A cozy 3D dollhouse",
 h1=["A little house", "that grants wishes."],
 lede="Build a cozy house room by room, wish for any piece of furniture you can dream up, and watch your pals cook, nap, read and chat in it.",
 note="Made for iPhone, and for iPhone Duo. Pay once. No ads, no timers.",
 screens=["room.jpg", "build.jpg", "wish.jpg"],
 trust=["No ads", "No timers or energy", "No account", "Pay once"],
 blocks=[
  ("stories", dict(id="wish", items=[
   dict(h="Wish for anything.", p=["Type a wish like \"a strawberry bed\" or \"a sleepy cloud lamp\" and it appears with a poof, ready to place. You can wish for new pals too."],
        screens=["wish.jpg"], alt="The Make a wish screen, with a strawberry bed under My wishes"),
   dict(h="Your pals live their own little lives.", p=["Pals cook, eat, nap, watch TV, read, dance and chat with each other. Each one has moods, likes and a bedtime, and they take the stairs like anyone else."],
        screens=["room.jpg"], alt="Mochi and Pip eating lunch together at the kitchen table"),
   dict(h="Build it your way.", p=["Add rooms and floors, paint the walls, lay the floors and arrange every piece. Then set your house in a meadow, on a beach, in the mountains, on a city rooftop or in Future Tokyo."],
        screens=["build.jpg"], alt="Build mode in the kitchen, with the furniture drawer open and Pip cooking"),
  ])),
  ("feats", dict(alt=True, h="Small comforts, all the way down.", items=[
   ("spark", "Day, night and weather", "The light follows a gentle clock from sunrise to the lamps coming on at night. Pick rain or snow in Settings for a cozier day."),
   ("camera", "Photo mode", "Hide every button for a clean picture of your house, then save it to Photos or share it."),
   ("home", "A pal on your Home Screen", "A widget shows how a pal is doing. Give them a snack or a pat without opening the game."),
   ("repeat", "Made for iPhone Duo", "Fold it shut to peek in on your pals, open it up to build."),
  ])),
  ("plans", dict(id="pricing", h="Free to play. Pay once for more.", items=[
   ("Free", "$0", "The whole game, a little smaller", ["One floor and up to 5 rooms", "Up to 3 pals", "3 furniture wishes and 1 pal wish a day", "Photo mode and the Home Screen widget"], False),
   ("Mallow Magic", "$6.99", "One-time purchase", ["Up to 3 floors and 15 rooms", "Up to 8 pals", "30 furniture wishes and 10 pal wishes a day", "Restore it any time on a new phone"], True)],
   fine="Mallow Magic is a one-time purchase, not a subscription. There are no coins, no energy and no timers to pay down. Prices in US dollars.")),
  ("band", dict(h="No account. No ads. No tracking.", bg="#2C2A4A",
   sub="Your house is saved on your iPhone. The only thing that ever leaves it is a wish you choose to make, and you can turn wishes off.",
   html='<p style="margin-top:18px"><a href="privacy.html">Read exactly what it stores and sends</a></p>', nos=["No account", "No ads", "No analytics", "No tracking"])),
  ("faq", dict(h="Frequently asked questions", items=[
   ("How do wishes work?", "You type a few words. They go to our wish helper, where Claude, an AI from Anthropic, picks the shape, colors and pattern from the game's own pieces. If the helper can't be reached, the game designs the piece on your phone instead."),
   ("Is it safe for kids?", "Wishmallow is made for all ages. The wish helper keeps everything cute and turns down wishes that aren't, and every wished item has a Report button."),
   ("Do I need an account?", "No. There's no sign-up and nothing to log in to. Your house is saved on your phone."),
   ("Is it a subscription?", "No. Mallow Magic is a one-time $6.99, and the free game never runs out or makes you wait."),
  ])),
 ],
 finale=("A little house that grants wishes.", "Coming soon on the App Store. Free to play, with no ads and no timers."),
 links=[("Support", "support.html"), ("Privacy", "privacy.html")],
 legal=["Claude is a trademark of Anthropic. Wishmallow is not affiliated with or endorsed by Anthropic."],
)


EGG_URL = "https://couchcoopstudios.com/goodeggclub/"
EGG_DESC = ("Good Egg Club is an egg and flock log for backyard chickens: tap the carton to count eggs, keep a page for every hen "
            "and see who is laying. No ads.")

EGGONOMICS = dict(
 name="Good Egg Club", live=True, appid="6841160565",
 head=dict(
  title="Good Egg Club: Chicken &amp; Egg Tracker App for iPhone",
  meta=[f'<meta name="description" content="{EGG_DESC}">',
        '<meta name="apple-itunes-app" content="app-id=6841160565">',
        f'<link rel="canonical" href="{EGG_URL}">',
        '<meta property="og:title" content="Good Egg Club: the egg log that is happy to see you">',
        '<meta property="og:description" content="Tap the carton to count eggs, keep a page for every hen and see who is laying. Pay once. No ads, no account.">',
        f'<meta property="og:url" content="{EGG_URL}">',
        '<meta property="og:type" content="website">',
        f'<meta property="og:image" content="{EGG_URL}img/icon.png">',
        '<meta name="twitter:card" content="summary">'],
  ld=[], js=[]),
 bg="#FFF5EB", bg2="#F9E6D2", a="#AA0A1F", ink="#FFFFFF", a2="#FDC43D", a3="#E58A3C", band="#46190A",
 nav=[("Your flock", "#flock"), ("Pricing", "#pricing")],
 status="An egg and flock log",
 h1=["Welcome to", "the club."],
 lede="The egg log that is happy to see you. Found an egg? Tap the carton. Count from your Home Screen, your watch or Siri, keep a page for every hen and see who is laying.",
 note="Made for iPhone and Apple Watch. Pay once. No ads, no account.",
 screens=["today.jpg", "flock.jpg", "report.jpg"],
 trust=["No ads", "No account", "No subscription", "Backup included"],
 blocks=[
  ("stories", dict(id="flock", items=[
   dict(h="Every hen has her own page.", p=["Add her photo, breed and egg color, then keep her weight and health notes. Hens who have passed keep their place in the forever flock."],
        screens=["flock.jpg"], alt="A list of hens with their breed, egg color and egg count"),
   dict(h="See who is laying.", p=["This week against last week, your streaks and your star layer, plus a picture of your week to share."],
        screens=["report.jpg"], alt="The farm report with this week, last week and the star layer"),
   dict(h="Do your hens pay for themselves?", p=["Log feed and other costs and the eggs you sell, and see what each egg costs you. Part of Pro."],
        screens=["money.jpg"], alt="The Money screen with the price of a dozen this month"),
  ])),
  ("feats", dict(alt=True, h="The little jobs, too.", items=[
   ("spark", "Hatch countdown", "Count down to hatch day, with candling and lockdown reminders."),
   ("repeat", "Chores", "Water, feed and cleaning, ticked off with a gentle reminder."),
   ("home", "Egg basket", "What you have left after eating, giving, selling or breaking."),
   ("camera", "Sticker book", "Collect stickers as the eggs add up."),
  ])),
  ("plans", dict(id="pricing", h="Free to use. Pay once for more.", items=[
   ("Free", "$0", "Counting and your flock", ["Widgets, Apple Watch and Siri", "Up to 6 hens", "Basket, notes, chores and hatches", "Backup to a file you keep"], False),
   ("Pro", "$4.99", "One-time purchase", ["Egg costs and sales", "No limit on hens", "The whole year in the farm report", "Spreadsheet export and iCloud sync"], True)],
   fine="Pro is a one-time purchase, not a subscription. Prices in US dollars.")),
  ("band", dict(h="No account. No ads. No tracking.", bg="#46190A",
   sub="Your records stay on your devices, and in your own iCloud if you turn sync on.",
   html='<p style="margin-top:18px"><a href="privacy.html">Read exactly what it stores</a></p>', nos=["No account", "No ads", "No analytics", "No tracking"])),
  ("faq", dict(h="Frequently asked questions", items=[
   ("Is it a subscription?", "No. Pro is a one-time purchase, and the free app does not run out."),
   ("Do I need an account?", "No. There is no sign-up and nothing to log in to."),
   ("Can I move to a new phone?", "Yes. Back up to a file in Settings and restore it on the new phone, or turn on iCloud sync with Pro."),
   ("Does it give health advice?", "No. It is a log. For a sick bird, ask a vet."),
   ("Does it work on Apple Watch?", "Yes. Count eggs from your wrist, the Home Screen or Siri, and it all lands in the same log on your iPhone."),
  ])),
  ("guides", dict(h="Guides for backyard flocks", sub="Short, plain answers to the questions flock keepers ask.", items=[
   ("guide/how-to-keep-a-backyard-chicken-egg-log.html", "How to keep a backyard chicken egg log", "What to write down, and how to work out your cost per egg and per dozen."),
  ])),
 ],
 finale=("Welcome to the Good Egg Club.", "Free for up to six hens. Screenshots show example data."),
 links=[("Support", "support.html"), ("Privacy", "privacy.html")],
 legal=[],
)


COMB_URL = "https://couchcoopstudios.com/combcheck/"
COMB_DESC = ("Combcheck is a hive log for backyard beekeepers: walk your yard one hive at a time, tap big buttons, "
             "and see what to check next. No account and no ads.")

COMBCHECK = dict(
 name="Combcheck", live=True, appid="6841700944", dark=True,
 head=dict(
  title="Combcheck: Beekeeping Log &amp; Hive Inspection App",
  meta=[f'<meta name="description" content="{COMB_DESC}">',
        '<meta name="apple-itunes-app" content="app-id=6841700944">',
        f'<link rel="canonical" href="{COMB_URL}">',
        '<meta property="og:title" content="Combcheck: your bee season, one visit at a time">',
        '<meta property="og:description" content="Walk your yard one hive at a time and see what to check next. No account, no ads.">',
        f'<meta property="og:url" content="{COMB_URL}">',
        '<meta property="og:type" content="website">',
        f'<meta property="og:image" content="{COMB_URL}img/icon.png">',
        '<meta name="twitter:card" content="summary">'],
  ld=[], js=[]),
 bg="#0F2E33", bg2="#0A2226", a="#FFC857", ink="#12262A", a2="#5E9E96", a3="#9FC4BF", band="#16424A",
 nav=[("Your yard", "#yard"), ("Pricing", "#pricing")],
 status="A hive log for beekeepers",
 h1=["Your season,", "one visit at a time."],
 lede="Walk your bee yard hive by hive. Tap big buttons, say a note, and see what to look for next time.",
 note="Made for iPhone. No account, no ads, no subscription.",
 screens=["home.jpg", "visit.jpg", "hive.jpg"],
 trust=["No ads", "No account", "No subscription", "Backup included"],
 blocks=[
  ("stories", dict(id="yard", items=[
   dict(h="Big buttons at the hive.", p=["Brood frames, eggs, queen, temper, stores and mite counts, one hive at a time. A quiet visit takes one tap: same as last time."],
        screens=["visit.jpg"], alt="A hive visit with large buttons for eggs and queen"),
   dict(h="See each colony build.", p=["Every visit adds a bar for that hive, and the home screen says what is due: eggs, food, a mite count or another look."],
        screens=["home.jpg"], alt="Three hives with a bar for each visit and the next thing to check"),
   dict(h="Queen, honey and feeding.", p=["Keep her marking color and year, log harvests and feedings, and see the season's honey, jars sold and costs."],
        screens=["hive.jpg", "season.jpg"], alt="A hive page and the season report"),
  ])),
  ("plans", dict(id="pricing", h="Two hives at no cost. Pay once for more.", items=[
   ("Free", "$0", "Up to two hives", ["Visits, voice notes and reminders", "Queen, honey, feeding and sales logs", "Widget and Siri", "Backup to a file you keep"], False),
   ("Pro", "$6.99", "One-time purchase", ["No limit on hives", "Mite chart with your treatments", "Spreadsheet and PDF export"], True)],
   fine="Pro is a one-time purchase, not a subscription. Prices in US dollars.")),
  ("band", dict(h="No account. No ads. No tracking.", bg="#16424A",
   sub="Your records stay on your iPhone. Combcheck does not sync between devices.",
   html='<p style="margin-top:18px"><a href="privacy.html">Read exactly what it stores</a></p>', nos=["No account", "No ads", "No analytics", "No tracking"])),
  ("faq", dict(h="Frequently asked questions", items=[
   ("Is it a subscription?", "No. Pro is a one-time purchase."),
   ("Does it work with no signal?", "Yes. Your records are on your phone, so there is nothing to connect to."),
   ("Can I move to a new iPhone?", "Yes. Save a backup file in Settings and restore it on the new phone."),
   ("Does it tell me how to treat mites?", "No. It keeps your records. Follow product labels, local rules and your bee inspector."),
   ("Can I log a mite count?", "Yes. Each visit can hold a mite count, and Pro adds a mite chart that shows your treatments alongside the counts."),
  ])),
  ("guides", dict(h="Guides for beekeepers", sub="A checklist and a how-to, in plain words.", items=[
   ("guide/what-to-record-at-a-hive-inspection.html", "What to record at a hive inspection", "A checklist, and how to count varroa mites with an alcohol wash."),
  ])),
 ],
 finale=("Know what to check next.", "Free for two hives. Screenshots show example data."),
 links=[("Support", "support.html"), ("Privacy", "privacy.html")],
 legal=["Combcheck is a record-keeping tool. It does not diagnose disease or recommend treatments."],
)


# Structured data for search engines and AI answer tools, built from each spec's own copy (live apps).
import json as _json


def _ld(spec, url, desc, cat, sub):
    store = f"https://apps.apple.com/app/id{spec['appid']}"
    faqs = next(b[1]["items"] for b in spec["blocks"] if b[0] == "faq")
    org = {"@type": "Organization", "name": "Couch Co-Op Studios", "url": "https://couchcoopstudios.com/"}
    items = [
        {"@context": "https://schema.org", "@type": "SoftwareApplication", "name": spec["name"], "applicationCategory": cat,
         "applicationSubCategory": sub, "operatingSystem": "iOS", "url": url, "description": desc, "image": f"{url}img/icon.png",
         "publisher": org, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
         "installUrl": store, "downloadUrl": store, "sameAs": [store]},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Apps", "item": "https://couchcoopstudios.com/"},
            {"@type": "ListItem", "position": 2, "name": spec["name"], "item": url}]},
    ]
    return [f'<script type="application/ld+json">{_json.dumps(x, ensure_ascii=False)}</script>' for x in items]


EGGONOMICS["head"]["ld"] = _ld(EGGONOMICS, EGG_URL, EGG_DESC, "LifestyleApplication", "Chicken and egg tracker")
COMBCHECK["head"]["ld"] = _ld(COMBCHECK, COMB_URL, COMB_DESC, "LifestyleApplication", "Beekeeping log")
