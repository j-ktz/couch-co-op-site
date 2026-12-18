"""App page spec for Strut (tools/apppage.py). No em dashes (house style).

Strut is in an invite-only beta, so the page stays out of search, the sitemap, the home page and
llms.txt until it launches: it carries a noindex tag and tools/sitemap.py skips the folder.
Facts come from the app's own code and its server rules (checked 2026-12-17).
"""
import json as _json

URL = "https://couchcoopstudios.com/strut/"
TITLE = "Strut: Meet Guys Nearby. No Ads. Ever."
DESC = ("Strut is an app for gay, bi, trans and queer men to meet guys nearby. Message anyone, block anyone and see who viewed you, "
        "free. No ads, ever. In private beta on iPhone.")

FAQ = [
 ("How do I get in?", "Strut is invite only while it's in beta. You need the TestFlight link and an invite code from someone already on it. Each code works a set number of times."),
 ("Is it really free?", "Yes. Messages, everyone nearby, who viewed you, every filter, incognito and blocking are free, with no limits and no ads. Paid extras come later and none of them is something you need to meet someone."),
 ("Who is it for?", "Gay, bi, trans and queer men, 18 and older. Chat, dates, friends, a relationship or right now: say what you're looking for and filter by it."),
 ("Can someone find where I am?", "No. Your spot is rounded to about a third of a mile before it leaves your phone, and other people only ever see a rounded distance. You can hide your distance too."),
 ("What photos are allowed?", "Public photos stay clothed: shirtless, underwear and swimwear are fine, nudity isn't. A person looks at every photo before anyone else can see it."),
 ("How do couples work?", "Each partner has their own login. One invites the other with a code, and you share one profile that says it's a couple. Either of you can leave any time and get your own profile back."),
 ("How do I delete my account?", "In the app: Me, Account, Delete account. Your profile, photos, location and the messages you sent are deleted right away."),
]

_org = {"@type": "Organization", "name": "Couch Co-Op Studios", "url": "https://couchcoopstudios.com/"}
_ld = [
 {"@context": "https://schema.org", "@type": "SoftwareApplication", "name": "Strut", "applicationCategory": "SocialNetworkingApplication",
  "operatingSystem": "iOS", "url": URL, "description": DESC, "image": f"{URL}img/icon.png", "publisher": _org},
 {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
  {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]},
]

STRUT = dict(
 name="Strut", live=False, soon="In private beta on iPhone", dark=True,
 head=dict(
  title=TITLE,
  meta=[f'<meta name="description" content="{DESC}">',
        '<meta name="robots" content="noindex">',
        f'<link rel="canonical" href="{URL}">',
        '<meta property="og:title" content="Strut: tired of the grind?">',
        '<meta property="og:description" content="Message anyone. Block anyone. Free. No ads, ever.">',
        f'<meta property="og:url" content="{URL}">',
        '<meta property="og:type" content="website">',
        f'<meta property="og:image" content="{URL}img/icon.png">',
        '<meta name="twitter:card" content="summary">'],
  ld=[f'<script type="application/ld+json">{_json.dumps(x, ensure_ascii=False)}</script>' for x in _ld], js=[]),
 bg="#0B0A12", bg2="#141021", a="#FF6B3D", ink="#1A0B05", a2="#7A2EF7", a3="#F0509B", band="#241047",
 nav=[("What's free", "#free"), ("Privacy", "#private"), ("Questions", "#faq")],
 status="Invite-only beta",
 h1=["Tired of", "the grind?"],
 lede="Strut is for meeting guys nearby. Message anyone, block anyone and see who viewed you, free. No ads. Ever.",
 note="Made for iPhone. For gay, bi, trans and queer men, 18 and older.",
 cta2=("How to get in", "#faq"),
 screens=["grid.jpg", "profile.jpg", "chat.jpg"],
 trust=["No ads, ever", "Free messages, no limit", "Blocking is free", "Rounded distances only"],
 blocks=[
  ("stories", dict(id="free", items=[
   dict(h="Everyone nearby. Not the first few.", p=["The grid shows who's close, nearest first, with no cap on how many you can see. Filter by age, who's online, who's out tonight, singles or couples, and what they're looking for. Every filter is free."],
        screens=["grid.jpg"], alt="The Nearby grid, nearest first, with couples marked"),
   dict(h="Say hi. Keep talking.", p=["Messages are free and don't run out. So is seeing who viewed you. If someone asks you to move to another app, send money or share a code, Strut puts a warning right under the message. That check runs on your phone, so nobody reads your chats to do it."],
        screens=["chat.jpg"], alt="A chat with a made-up guy, with Strut's note to meet in public the first time"),
   dict(h="Couples get a real profile.", p=["Two people, two logins, one shared profile that says it's a couple. Singles who'd rather not see couples can hide them with one filter."],
        screens=["couple.jpg"], alt="A couple's shared profile showing both partners"),
  ])),
  ("feats", dict(alt=True, h="The promises", sub="Written down, so you can hold us to them.", items=[
   ("noads", "No ads. Ever.", "Not for free accounts, not for anyone. Nothing pops up asking you to upgrade."),
   ("users", "Blocking is free", "Block or report anyone in two taps, from a profile or a chat. There's no limit on how many."),
   ("search", "Viewed you is free", "So is every filter, and so is going incognito."),
   ("pin", "Nobody can pinpoint you", "Your spot is rounded on your phone before it's sent, and others only see a rounded distance."),
   ("lock", "Your data isn't for sale", "We never sell it, and no ad or tracking software is in the app."),
   ("camera", "Your photos stay yours", "They're used to show your profile and keep Strut safe. They are never used to train AI."),
  ])),
  ("plans", dict(id="pricing", h="Free is the whole app.", sub="Extras come later, for one fair price.", items=[
   ("Free", "$0", "Everything you need to meet someone", ["Everyone nearby, no cap", "Messages with no limit", "Who viewed you", "Every filter, and incognito", "Blocking with no limit", "No ads"], True),
   ("Strut Plus", "$4.99", "A month, when it arrives", ["Travel mode: browse a city before you land", "See who's out tonight anywhere", "Extra app icons", "Extra message sounds"], False)],
   fine="Strut Plus isn't on sale yet and the list may change. Price in US dollars.")),
  ("band", dict(id="private", h="Private by design.", bg="#241047",
   sub="Location is used only while Strut is open, and it's rounded to about a third of a mile before it leaves your phone. Sexual health info is off unless you turn it on, and you can take it down any time.",
   html='<p style="margin-top:18px"><a href="privacy.html">Read exactly what Strut stores</a> · <a href="terms.html">Community rules</a></p>',
   nos=["No ads", "No tracking", "No exact location", "No AI training on your photos"])),
  ("faq", dict(h="Questions people ask", items=FAQ)),
 ],
 finale=("Meet guys nearby. No ads. Ever.", "In private beta on iPhone. Screenshots show made-up profiles."),
 links=[("Support", "support.html"), ("Privacy", "privacy.html"), ("Community rules", "terms.html")],
 legal=["Strut is for adults 18 and older."],
)
