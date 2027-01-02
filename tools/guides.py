#!/usr/bin/env python3
"""Answer-first guide pages (SEO + AI answers). Run from the repo root: python3 tools/guides.py
Each guide: one question, the answer in the first paragraph, sources, and the app as one honest option.
"""
import html, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://couchcoopstudios.com"
PUB = {"@type": "Organization", "name": "Couch Co-Op Studios", "url": "https://couchcoopstudios.com/"}
CREDIT = "Apple, the Apple logo and iPhone are trademarks of Apple Inc., registered in the U.S. and other countries. App Store is a service mark of Apple Inc."
HOUSE = "Small apps that each do one job well. No ads, fair prices, and only the data the app needs."
e = lambda s: html.escape(s, quote=True)


def page(slug, file, app, theme, title, desc, h1, answer_html, body_html, faq, sources, note, date="2026-10-12"):
    url = f"{SITE}/{slug}/guide/{file}"
    og_img = {"statecount": f"{SITE}/statecount/img/og.jpg", "stashday": f"{SITE}/stashday/hero.jpg", "tabbed": f"{SITE}/tabbed/og-image.png",
              "goodeggclub": f"{SITE}/goodeggclub/img/today.jpg", "combcheck": f"{SITE}/combcheck/img/home.jpg"}[slug]
    ld = [{"@context": "https://schema.org", "@type": "Article", "headline": h1, "description": desc, "datePublished": date, "dateModified": date,
           "author": PUB, "publisher": PUB, "mainEntityOfPage": url, "image": og_img},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Couch Co-Op Studios", "item": f"{SITE}/"},
              {"@type": "ListItem", "position": 2, "name": app, "item": f"{SITE}/{slug}/"},
              {"@type": "ListItem", "position": 3, "name": h1, "item": url}]}]
    if faq:
        ld.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]})
    faq_html = ""
    if faq:
        faq_html = '<h2>Quick answers</h2><div class="lp-faq">' + "".join(f'<details><summary>{e(q)}</summary><div class="a"><p>{e(a)}</p></div></details>' for q, a in faq) + "</div>"
    src = "<h2>Sources</h2><ul>" + "".join(f'<li><a href="{u}">{e(t)}</a></li>' for t, u in sources) + "</ul>" if sources else ""
    paper, ink, muted, card, line, accent = theme
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{url}">
<meta property="og:type" content="article"><meta property="og:site_name" content="{e(app)}"><meta property="og:title" content="{e(h1)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{og_img}">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(h1)}"><meta name="twitter:description" content="{e(desc)}"><meta name="twitter:image" content="{og_img}">
<link rel="icon" href="/{slug}/img/icon.png"><link rel="stylesheet" href="/assets/lp.css">
<style>:root{{--lp-paper:{paper};--lp-ink:{ink};--lp-muted:{muted};--lp-card:{card};--lp-line:{line};--lp-accent:{accent};--lp-accent-ink:#fff}}
body{{margin:0;background:{paper};color:{ink};font:18px/1.6 -apple-system,BlinkMacSystemFont,"SF Pro Text",system-ui,sans-serif}}
header.g{{max-width:720px;margin:0 auto;padding:18px 20px;display:flex;justify-content:space-between;align-items:center}}
header.g a{{color:{ink};text-decoration:none;font-weight:700;display:flex;gap:10px;align-items:center}} header.g img{{width:30px;height:30px;border-radius:8px}}
</style>
{''.join(f'<script type="application/ld+json">{json.dumps(o, ensure_ascii=False)}</script>' for o in ld)}
</head><body class="lp">
<header class="g"><a href="/{slug}/"><img src="/{slug}/img/icon.png" alt="">{e(app)}</a><a href="/" style="font-weight:500;color:{muted}">All apps</a></header>
<main class="lp-article"><p class="crumbs"><a href="/">Apps</a> / <a href="/{slug}/">{e(app)}</a> / Guide</p>
<h1>{e(h1)}</h1><div class="answer">{answer_html}</div>{body_html}{faq_html}{src}<p class="note">{note}</p><p class="note">Published {date}.</p></main>
<footer data-brand-footer style="max-width:680px;margin:0 auto;padding:24px 16px 40px;text-align:center;font:14px -apple-system,sans-serif;opacity:.6">© 2026 {e(app)} · <a href="mailto:support@couchcoopstudios.com" style="color:inherit">support@couchcoopstudios.com</a> · <a href="/" style="color:inherit">All apps</a></footer>
<!-- lp:legal --><div class="lp-legal"><p>{e(HOUSE)}</p><p>{e(CREDIT)}</p></div><!-- /lp:legal -->
</body></html>"""


def cta(slug, app, line, soon=True, appid=None):
    act = '<span class="lp-soon" style="padding:8px 14px;font-size:14px">Coming soon to the App Store</span>' if soon else f'<a href="/{slug}/">See {e(app)}</a>'
    if appid:
        act = f'<a href="https://apps.apple.com/app/id{appid}">Get {e(app)} on the App Store</a>'
    return f'<div class="cta"><img src="/{slug}/img/icon.png" alt=""><div><b>{e(app)}</b><p style="margin:4px 0 8px;font-size:16px">{e(line)}</p>{act}</div></div>'


def write(slug, file, text):
    d = ROOT / slug / "guide"; d.mkdir(exist_ok=True)
    (d / file).write_text(text); print("wrote", slug, file)


# ---------------- Statecount
sc_body = f"""
<h2>Two different "183-day rules"</h2>
<p>People say "the 183-day rule" for two separate tests.</p>
<table><thead><tr><th>Test</th><th>Who it's about</th><th>The day count</th></tr></thead><tbody>
<tr><td><b>State residency</b> (New York, for example)</td><td>People domiciled elsewhere who keep a home in the state</td><td>New York treats you as a resident if you keep a permanent place of abode there for substantially all of the year <b>and</b> spend 184 days or more in the state.</td></tr>
<tr><td><b>Federal substantial presence test</b> (IRS)</td><td>People who aren't US citizens or green card holders</td><td>At least 31 days this year, and 183 days over three years counting all days this year, a third of last year's days and a sixth of the year before.</td></tr>
</tbody></table>
<p>Other states have their own versions. Many use a similar "more than 183 days plus a home" test, but the details differ.</p>
<h2>How a day is counted</h2>
<p>The key word is <b>presence</b>, not nights. New York's tax department puts it in one line: "Any part of a day is a day for this purpose." The IRS says you are treated as present on any day you are physically present in the country.</p>
<table><thead><tr><th>What happened (example)</th><th>How it usually counts</th></tr></thead><tbody>
<tr><td>You drove into New York for lunch and left at 3 PM</td><td>A New York day, under New York's rule</td></tr>
<tr><td>You flew out of New York at 7 AM</td><td>A New York day</td></tr>
<tr><td>You were in New Jersey and New York on the same date</td><td>Each state applies its own rule, so one date can count in both</td></tr>
<tr><td>A layover under 24 hours, between two places outside the US</td><td>Not counted for the IRS test (an exception)</td></tr>
</tbody></table>
<p>There are other exceptions (for example, some commuters from Canada or Mexico, and certain visa holders for the IRS test), so check the exact rule that applies to you.</p>
<h2>Why a day-by-day record matters</h2>
<p>If a tax department asks where you were, you're the one who has to show it, and memory doesn't hold up well a year later. Practitioners commonly point to records like receipts, calendars and phone location history. A record kept as you go, with where each entry came from, is easier to stand behind than one rebuilt from a credit card statement.</p>
{cta("statecount", "Statecount", "Keeps a private, day-by-day record of the state or country you were in, with alerts before a limit you set. Your location never leaves your phone.", soon=False)}
"""
sc_faq = [("Does part of a day count as a day?", "Under many state rules, yes. New York's tax department says any part of a day is a day for its residency count. The IRS treats you as present on any day you are physically in the US, with some exceptions."),
          ("Is the 183-day rule the same in every state?", "No. Each state sets its own test, and the federal substantial presence test is a separate rule with its own weighted formula."),
          ("Does Statecount tell me if I'm a resident?", "No. Statecount keeps records. It is not tax or legal advice. A tax professional can tell you how the rules apply to you.")]
sc_src = [("New York State Department of Taxation and Finance: definitions of resident, nonresident and part-year resident", "https://www.tax.ny.gov/pit/file/pit_definitions.htm"),
          ("IRS: Substantial presence test", "https://www.irs.gov/individuals/international-taxpayers/substantial-presence-test"),
          ("IRS Publication 519: U.S. Tax Guide for Aliens", "https://www.irs.gov/publications/p519")]
write("statecount", "how-the-183-day-rule-counts-a-day.html", page("statecount", "how-the-183-day-rule-counts-a-day.html", "Statecount",
      ("#FFFFFF", "#1C1C1E", "#5F6368", "#EEF3F9", "rgba(0,0,0,.10)", "#1E5799"),
      "How the 183-Day Rule Counts a Day (State and IRS)", "Under many residency rules, any part of a day in a place counts as a full day there. Here's how New York and the IRS count days, with examples and sources.",
      "How the 183-day rule counts a day",
      "<p><b>Under many residency rules, any part of a day in a place counts as a full day there.</b> New York's tax department says it plainly: \"Any part of a day is a day for this purpose.\" So a morning flight out or a lunch stop can each add a day. There are exceptions, so check the rule that applies to you with a tax professional.</p>",
      sc_body, sc_faq, sc_src, "Statecount keeps records. It is not tax or legal advice. Rules change and have exceptions: confirm with a tax professional."))

# ---------------- Stashday
bills = [("Car registration", 268, 10), ("Holiday gifts", 900, 5), ("Car insurance", 1200, 26), ("Vet checkup", 300, 26)]
rows = ""; total = 0
for n, amt, pays in bills:
    per = amt / pays; total += per
    rows += f"<tr><td>{n}</td><td>${amt:,}</td><td>{pays}</td><td>${per:,.2f}</td></tr>"
rows += f"<tr><td><b>Set aside each paycheck</b></td><td></td><td></td><td><b>${total:,.2f}</b></td></tr>"
sd_body = f"""
<h2>The method, step by step</h2>
<ol><li><b>List every bill that doesn't come monthly:</b> car registration, insurance, holidays and birthdays, the vet, subscriptions you pay yearly, property tax.</li>
<li><b>Write down each amount and due date.</b> Use last year's amount if you don't know this year's.</li>
<li><b>Count the paychecks left before each due date.</b> Paid every two weeks, that's roughly one paycheck per two weeks between now and the bill.</li>
<li><b>Divide each bill by its paychecks.</b> That's the amount for that fund each payday.</li>
<li><b>Add them up.</b> That total is the one number to move into savings every payday.</li></ol>
<h2>A worked example (made-up numbers)</h2>
<table><thead><tr><th>Bill</th><th>Amount</th><th>Paychecks until due</th><th>Per paycheck</th></tr></thead><tbody>{rows}</tbody></table>
<p class="note">Example only. Your bills, dates and paychecks will differ.</p>
<h2>The biweekly bonus: three-paycheck months</h2>
<p>Paid every two weeks, you get 26 paychecks in most years (27 in some). Since a year has 12 months, two months bring a third paycheck. That extra check is a good moment to catch up on a fund that started late, or to get ahead on next year's big bill.</p>
<h2>When a bill is close and the fund is behind</h2>
<p>A bill due soon with few paychecks left needs a bigger amount per payday. You can either accept a higher number for a few paydays, or move that bill to next year's plan and cover this one from savings. Starting early is what keeps each payday's number small.</p>
{cta("stashday", "Stashday", "Does this math for you: add your bills once and see one number to set aside each payday. No bank login.", appid="6820572606")}
"""
sd_faq = [("How much should I put in a sinking fund each paycheck?", "Divide the bill's amount by the number of paychecks left before it's due, then add up all your funds. That total is what to set aside each payday."),
          ("How many paychecks do biweekly earners get a year?", "26 in most years, and 27 in some, depending on how the paydays fall. That means two months a year usually bring a third paycheck."),
          ("Is a sinking fund the same as an emergency fund?", "No. A sinking fund is for a bill you know is coming. An emergency fund is for the ones you don't see coming.")]
write("stashday", "sinking-funds-biweekly-paycheck.html", page("stashday", "sinking-funds-biweekly-paycheck.html", "Stashday",
      ("#FBF8F3", "#12201A", "#5d6a63", "#FFFFFF", "#E6E0D3", "#16805F"),
      "How to Plan Sinking Funds on a Biweekly Paycheck", "Divide each irregular bill by the paychecks left before it's due, add them up, and set aside that one number every payday. A worked example for biweekly pay.",
      "How to plan sinking funds on a biweekly paycheck",
      f"<p><b>Divide each irregular bill by the number of paychecks left before it's due, add the results, and set aside that total every payday.</b> Paid every two weeks, a $520 bill due in a year needs $20 a paycheck. In the example below, four common bills come to <b>${total:,.2f}</b> a paycheck.</p>",
      sd_body, sd_faq, [], "Stashday does arithmetic for the bills you enter. It is not financial advice."))

# ---------------- Tabbed
tb_body = f"""
<h2>1. Check what your exam allows</h2>
<p>Rules on tabs, highlighting and notes in the code book vary by state and testing provider. Read your candidate handbook first, so the book you practice with is the book they'll let you bring.</p>
<h2>2. Tab the book before exam day</h2>
<p>Tab the parts you'll reach for most, so you can open close to the answer and finish with the index. A common starting set:</p>
<ul><li><b>Article 100</b> (definitions)</li><li><b>Articles 210 and 220</b> (branch circuits and load calculations)</li><li><b>Articles 230 and 240</b> (services and overcurrent protection)</li><li><b>Article 250</b> (grounding and bonding)</li><li><b>Articles 300, 310 and 314</b> (wiring methods, conductors and ampacity tables, boxes)</li><li><b>Article 430</b> (motors) and <b>Article 450</b> (transformers)</li><li><b>Chapter 9 tables</b> and <b>Annex C</b> (conduit and tubing fill)</li></ul>
<p>Use one color per group and keep the tabs readable from the edge. Some candidates add a tab for each table they use in calculations.</p>
<h2>3. Use the index, not the table of contents</h2>
<p>Pick the most specific word in the question ("receptacle", "bathroom", "ground-fault") and look it up in the index. It points to the section, and your tab gets you to the right part of the book quickly.</p>
<h2>4. Practice against a clock</h2>
<p>Divide your exam's time limit by its number of questions. That's your average time per question. Practice lookups until most take less than that, and skip anything that's eating your time. You can come back to it at the end.</p>
<h2>5. For calculations, write the reference first</h2>
<p>Before doing the math, note the section or table you're using. It keeps you from mixing up tables, and it lets you check your work quickly if time allows.</p>
{cta("tabbed", "Tabbed", "Journeyman exam prep for electricians and plumbers. Timed lookup drills for your own tabbed code book, practice questions that cite the code section, and exams in your state's format.", soon=False)}
"""
tb_faq = [("Are journeyman electrician exams open book?", "Many are, but not all, and the rules on tabs and notes vary. Check your state's candidate handbook."),
          ("What should I tab in the NEC?", "Most people tab the articles they use most (definitions, branch circuits and load calculations, services, overcurrent protection, grounding and bonding, wiring methods and conductors, motors, transformers) plus the Chapter 9 tables and Annex C."),
          ("How do I get faster at looking things up?", "Practice with a timer, start from the index with the most specific word in the question, and skip anything that runs long.")]
# Replaced Jan 2, 2027 by hand-checked pages; do not regenerate.
if False: write("tabbed", "find-answers-fast-open-book-electrical-exam.html", page("tabbed", "find-answers-fast-open-book-electrical-exam.html", "Tabbed",
      ("#ECE6D6", "#14181F", "#59616d", "#F6F4EE", "#D8D0BB", "#0064D2"),
      "How to Find Answers Fast in an Open-Book Electrical Exam", "Tab your code book before exam day, start from the index, and practice lookups against a clock. A practical guide for journeyman electrician candidates.",
      "How to find answers fast in an open-book electrical exam",
      "<p><b>Tab your code book before exam day, start every lookup from the index, and practice against a clock.</b> Most journeyman electrician exams are open book with a time limit, so the skill that matters is finding the right section quickly, not memorizing it.</p>",
      tb_body, tb_faq, [], "Tabbed is an independent study aid, not affiliated with or approved by NFPA or any licensing board. NEC® and National Electrical Code® are registered trademarks of the National Fire Protection Association, Quincy, MA. Check your own exam's rules."))


# ---------------- Good Egg Club
ge_body = f"""
<h2>What to write down</h2>
<table><thead><tr><th>Write down</th><th>Why it helps</th></tr></thead><tbody>
<tr><td><b>Date and egg count</b></td><td>The one thing you need every day. Everything else is built from it.</td></tr>
<tr><td><b>Which hen, when you know</b></td><td>Lets you see who is laying and who has gone quiet.</td></tr>
<tr><td><b>Odd eggs</b> (soft shell, tiny, double yolk)</td><td>One odd egg is normal. A pattern is worth a closer look.</td></tr>
<tr><td><b>Eggs given away, sold, eaten or broken</b></td><td>Shows what you really have left, not just what was laid.</td></tr>
<tr><td><b>Feed and other costs</b></td><td>Lets you work out what each egg costs you.</td></tr>
<tr><td><b>Notes</b> (molt, broody, new hens, a cold snap)</td><td>Explains dips in the count when you look back months later.</td></tr>
</tbody></table>
<h2>Work out your cost per egg</h2>
<p>Add up what you spent over a stretch of time, divide by the eggs laid in that same stretch, and multiply by 12 for the cost of a dozen.</p>
<table><thead><tr><th>Example month</th><th>Number</th></tr></thead><tbody>
<tr><td>Feed, bedding and treats</td><td>$54.00</td></tr>
<tr><td>Eggs laid</td><td>90</td></tr>
<tr><td><b>Cost per egg</b> ($54.00 / 90)</td><td><b>$0.60</b></td></tr>
<tr><td><b>Cost per dozen</b> ($0.60 x 12)</td><td><b>$7.20</b></td></tr>
</tbody></table>
<p>Those numbers are made up to show the sums. Yours will depend on your flock, your feed and the season. Count the month the same way every time, or the comparison means nothing.</p>
<h2>Why the count goes up and down</h2>
<p>Laying slows in the short days of winter, during a molt, when a hen goes broody, and as hens get older. A log turns "it feels like fewer eggs" into a line you can read, and it shows you when the numbers are back.</p>
<h2>Keep it quick</h2>
<p>A log you skip is no use, so make logging a five-second job: tap the egg count when you collect, and add detail only when something is odd. Good Egg Club lets you count from the Home Screen, an Apple Watch or Siri, and keeps a page for every hen.</p>
{cta("goodeggclub", "Good Egg Club", "An egg and flock log for iPhone and Apple Watch. Tap the carton to count eggs, keep a page for every hen and see who is laying. Pay once, no ads, no account.", soon=False)}
"""
ge_faq = [("How often should I log eggs?", "Once a day is enough: collect, count and tap. If you collect twice, log each time or add them up first."),
          ("Do I need to know which hen laid which egg?", "No. A flock total is a good start. Per-hen records help most when you have a few hens that look alike or you suspect one has stopped laying."),
          ("How do I work out what an egg costs me?", "Add feed, bedding and other costs for a period, divide by the eggs laid in the same period, and multiply by 12 for a dozen."),
          ("Is an egg log medical or veterinary advice?", "No. It is a record. If a bird looks sick, ask a vet.")]
ge_src = [("Michigan State University Extension: why chickens stop laying eggs", "https://www.canr.msu.edu/news/why-chickens-stop-laying-eggs"),
          ("Penn State Extension: backyard poultry", "https://extension.psu.edu/backyard-poultry")]
write("goodeggclub", "how-to-keep-a-backyard-chicken-egg-log.html", page("goodeggclub", "how-to-keep-a-backyard-chicken-egg-log.html", "Good Egg Club",
      ("#FFF5EB", "#46190A", "#6B4A3A", "#F9E6D2", "rgba(70,25,10,.14)", "#AA0A1F"),
      "How to Keep a Backyard Chicken Egg Log (and Work Out Cost per Egg)", "What to write down about your flock's eggs, how to work out cost per egg and per dozen, and why the daily count rises and falls through the year.",
      "How to keep a backyard chicken egg log",
      "<p><b>Write down the date and the egg count every day, and add the hen, odd eggs, costs and notes when you have them.</b> Divide your costs by the eggs laid over the same stretch to get your cost per egg. A simple log also explains the dips: winter, molting, broody hens and age.</p>",
      ge_body, ge_faq, ge_src, "Good Egg Club is a record-keeping tool. It does not give veterinary advice. Cost figures in the examples are made up.", date="2026-12-08"))

# ---------------- Combcheck
cc_body = f"""
<h2>What to write down at every inspection</h2>
<table><thead><tr><th>Check</th><th>What to note</th></tr></thead><tbody>
<tr><td><b>Date, weather, time</b></td><td>Makes visits comparable, and explains a grumpy colony.</td></tr>
<tr><td><b>Queen</b></td><td>Seen, or signs of her: fresh eggs and young larvae.</td></tr>
<tr><td><b>Brood pattern</b></td><td>Solid and even, or spotty. How many frames of brood.</td></tr>
<tr><td><b>Stores</b></td><td>Honey and pollen. Does the colony have enough food for the next week or two?</td></tr>
<tr><td><b>Space</b></td><td>Room to lay and to store, or crowded and likely to swarm.</td></tr>
<tr><td><b>Temper</b></td><td>Calm, nervous or defensive, so you can compare season to season.</td></tr>
<tr><td><b>Mites</b></td><td>The count and how you took it.</td></tr>
<tr><td><b>Anything you did</b></td><td>Fed, added a box, treated, moved frames, requeened.</td></tr>
<tr><td><b>Next time</b></td><td>The one thing to look for on the next visit.</td></tr>
</tbody></table>
<h2>How often to inspect</h2>
<p>How often to open a hive depends on the season, your climate and the colony. Your local club, bee inspector or mentor can tell you what suits your area. Whatever the schedule, writing each visit down is what makes the next one easier.</p>
<h2>How to count varroa mites with an alcohol wash</h2>
<ol>
<li>Collect a bee sample from a brood frame, using the sample size your mite-count kit or local guidance calls for. Make sure the queen is not on it.</li>
<li>Put them in a jar with a mesh lid and cover them with rubbing alcohol or another wash liquid.</li>
<li>Shake the jar for the time the instructions give, so the mites let go.</li>
<li>Pour the liquid through the mesh into a white container and count the mites.</li>
<li>Divide the mites by the number of bees in the sample and multiply by 100. As an example of the sum only, 6 mites in a sample of 300 bees is 2 mites per 100 bees.</li>
</ol>
<p>The bees in the sample do not survive an alcohol wash. Some beekeepers use a sugar roll instead, which keeps the bees alive but can be less exact. When a count is high enough to act on depends on the season and your region, so check local guidance and your bee inspector before you decide anything.</p>
<h2>Keep the numbers where you can find them</h2>
<p>A count means little on its own. Written down with the date, it shows whether mites are climbing and whether a treatment worked. Combcheck keeps each hive's visits, mite counts and treatments in one place, with big buttons and voice notes for gloved hands.</p>
{cta("combcheck", "Combcheck", "A hive log for backyard beekeepers: walk your yard one hive at a time, tap big buttons and see what to check next. No account, no ads, no subscription.", soon=False)}
"""
cc_faq = [("What should I record on a hive inspection?", "Date and weather, queen or signs of her, brood pattern, stores, space, temper, mite count, anything you did and what to check next time."),
          ("How do I do a varroa alcohol wash?", "Collect a bee sample in a jar with a mesh lid, cover it with alcohol, shake, pour the liquid through the mesh and count the mites. Use the sample size and timing in your kit's instructions or local guidance."),
          ("How do I turn a mite count into mites per 100 bees?", "Divide the mites by the number of bees in the sample and multiply by 100. For example, 6 mites in a sample of 300 bees is 2 per 100."),
          ("Does Combcheck tell me how to treat mites?", "No. It keeps your records. Follow product labels, local rules and your bee inspector.")]
cc_src = [("Honey Bee Health Coalition: varroa", "https://honeybeehealthcoalition.org/varroa/")]
write("combcheck", "what-to-record-at-a-hive-inspection.html", page("combcheck", "what-to-record-at-a-hive-inspection.html", "Combcheck",
      ("#FFF9EA", "#12262A", "#4C6468", "#E8F1EF", "rgba(18,38,42,.14)", "#16424A"),
      "What to Record at a Hive Inspection (and How to Count Varroa Mites)", "A checklist of what to write down at every hive inspection, how often to inspect, and how to count varroa mites with an alcohol wash and turn it into mites per 100 bees.",
      "What to record at a hive inspection",
      "<p><b>At every inspection, write down the date and weather, the queen or signs of her, brood pattern, stores, space, temper, your mite count, what you did and what to check next time.</b> To count varroa, wash a bee sample in alcohol, count the mites and divide by the number of bees, times 100.</p>",
      cc_body, cc_faq, cc_src, "Combcheck is a record-keeping tool. It does not diagnose disease or recommend treatments. Follow product labels, local rules and your bee inspector.", date="2026-12-08"))

# ---------------- Statecount: tax-season guides (2026-12-19)
SC_THEME = ("#FFFFFF", "#1C1C1E", "#5F6368", "#EEF3F9", "rgba(0,0,0,.10)", "#1E5799")
SC_NOTE = "Statecount keeps records. It is not tax or legal advice. Rules change and have exceptions: confirm with a tax professional."
SC_CTA = cta("statecount", "Statecount", "Keeps a private, day-by-day record of the state or country you were in, with alerts before a limit you set. Your location never leaves your phone.", soon=False)

rec_body = f"""
<h2>Why the record is on you</h2>
<p>In a New York statutory residency audit, the day count is a central question, and the taxpayer is the one expected to show where they were. New York's Nonresident Audit Guidelines describe how auditors review a day count and the records behind it. Other states with day-count tests work in a similar way.</p>
<h2>Records commonly used to back up a day count</h2>
<table><thead><tr><th>Record</th><th>What it shows</th><th>Watch out for</th></tr></thead><tbody>
<tr><td>Credit and debit card statements</td><td>Where you bought something, and when</td><td>Days with no purchases leave gaps</td></tr>
<tr><td>Phone records and location history</td><td>Where your phone was</td><td>Hard to pull up a year later if you didn't keep it</td></tr>
<tr><td>Travel records (flights, tolls, train tickets)</td><td>When you moved between places</td><td>Only cover travel days</td></tr>
<tr><td>Calendars and diaries</td><td>Your plans, written at the time</td><td>Plans change; a note made later carries less weight</td></tr>
<tr><td>Medical, gym and work records</td><td>Where you were for an appointment or a shift</td><td>Scattered across many places</td></tr>
</tbody></table>
<h2>What makes a record easier to stand behind</h2>
<ul>
<li><b>Kept as you go.</b> A log written on the day is more believable than one rebuilt from statements months later.</li>
<li><b>Every day covered.</b> Gaps are where questions start, so fill them while you still remember.</li>
<li><b>Shows where each entry came from.</b> An automatic location entry and a hand-typed fix are different kinds of evidence. Keep them labeled.</li>
<li><b>Backed by something else.</b> A day log works best next to the receipts, tickets and statements that support it.</li>
</ul>
{SC_CTA}
"""
rec_faq = [("What records show where I was on a given day?", "Commonly used records include card statements, phone records and location history, travel tickets and tolls, calendars kept at the time, and medical or work records."),
           ("Is a spreadsheet enough?", "It depends on how it was made. A log kept day by day, with supporting records, is easier to stand behind than one rebuilt later. A tax professional can tell you what your state expects."),
           ("Does Statecount send my location anywhere?", "No. Statecount works out the state or country on your phone and has no account or servers. Its App Store privacy label is Data Not Collected.")]
rec_src = [("New York State: Nonresident Audit Guidelines (2021)", "https://www.tax.ny.gov/pdf/2021/misc/nonresident-audit-guidelines-2021.pdf"),
           ("New York State: definitions of resident, nonresident and part-year resident", "https://www.tax.ny.gov/pit/file/pit_definitions.htm")]
write("statecount", "records-that-prove-where-you-were.html", page("statecount", "records-that-prove-where-you-were.html", "Statecount", SC_THEME,
      "What Records Prove Where You Were? (Residency Day Counts)", "If a state asks you to back up a day count, these are the records commonly used, what each one shows, and what makes a day-by-day log easier to stand behind.",
      "What records prove where you were for a residency day count",
      "<p><b>The records most often used to back up a day count are card statements, phone and location records, travel tickets and tolls, and a calendar or log kept at the time.</b> A log kept day by day, with supporting records, is easier to stand behind than one rebuilt months later. Ask a tax professional what your state expects.</p>",
      rec_body, rec_faq, rec_src, SC_NOTE, date="2026-12-19"))

sch_body = f"""
<h2>The rule in one line</h2>
<p>Visitors who don't need a long-stay visa can spend up to <b>90 days in any 180-day period</b> in the Schengen area. It's a rolling window: on any given day, look back 180 days and count the days you were in the Schengen area. That count can't go over 90.</p>
<h2>How the days are counted</h2>
<table><thead><tr><th>Situation</th><th>How it counts</th></tr></thead><tbody>
<tr><td>The day you arrive</td><td>Counts as a day of stay</td></tr>
<tr><td>The day you leave</td><td>Also counts as a day of stay</td></tr>
<tr><td>Moving between two Schengen countries</td><td>One shared count: France, Spain and Germany all add to the same 90</td></tr>
<tr><td>Days in a non-Schengen country (for example, Ireland)</td><td>Don't count toward the 90</td></tr>
</tbody></table>
<h2>Example</h2>
<p>You spend 60 days in France and Italy, leave for a month, then come back. On the day you return, count your Schengen days in the 180 days before. If it's 60, you have 30 left, and older days drop out of the window as time passes.</p>
<p>The European Commission runs an official short-stay calculator for checking a past or planned trip. Since the EU's Entry/Exit System started in October 2025, entries and exits are also recorded electronically at the border.</p>
{SC_CTA}
"""
sch_faq = [("Do the arrival and departure days count?", "Yes. Under the Schengen rules, the day you enter and the day you leave both count as days of stay."),
           ("Does the 90-day count reset every 180 days?", "No. It's a rolling window. On any day, you look back over the previous 180 days, so older days drop out one at a time."),
           ("Does Statecount check the Schengen rule for me?", "Statecount records the country you were in each day and counts days against a limit you set. It doesn't decide which rules apply to you.")]
sch_src = [("European Commission: Short-stay calculator", "https://home-affairs.ec.europa.eu/policies/schengen/border-crossing/short-stay-calculator_en"),
           ("European Commission: Short-stay calculator user manual (PDF)", "https://home-affairs.ec.europa.eu/system/files/2020-09/short_stay_schengen_calculator_user_manual_en.pdf")]
write("statecount", "schengen-90-180-rule-how-to-count-days.html", page("statecount", "schengen-90-180-rule-how-to-count-days.html", "Statecount", SC_THEME,
      "Schengen 90/180 Rule: How to Count Your Days", "Visitors can spend 90 days in any 180-day period in the Schengen area. Here's how the rolling window works, why arrival and departure days both count, and an example.",
      "The Schengen 90/180 rule: how to count your days",
      "<p><b>You can stay up to 90 days in any 180-day period in the Schengen area, and both the day you arrive and the day you leave count.</b> It's a rolling window, so on any day you look back 180 days and add up your Schengen days. Check your own case with the official EU calculator.</p>",
      sch_body, sch_faq, sch_src, "Statecount keeps records. It is not legal or immigration advice. Rules change and have exceptions: check with the official sources.", date="2026-12-19"))
