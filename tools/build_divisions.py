"""Build the services menu, the six division pages, the calculator pages and the all-services directory.

Reads content/divisions.json (divisions, groups, SEO, audiences, cases, deadlines and so on) and the
service content files in content/services/. Writes:

    services/<division-slug>.html        one overview page per division
    services/index.html                  all services, grouped by division, with a filter
    services/<calculator-page>.html      calculator pages (tax, investment, coal)
    tools/partials/header-mega.html      the header with the mega menu, used by build_services.py

Run this first, then build_services.py:
    python tools/build_divisions.py
    python tools/build_services.py
"""
import datetime
import loader_bits
import json
import os

import links
import re

from build_services import ARROW, CONTENT, ICON, IMG, IMG_ALT, OUT, ROOT, TEL, TEL_LABEL, WA, attr, partial

CSS_V = "?v=23"
JS_V = "?v=8"
CHEVRON = '<svg class="mm-chev" viewBox="0 0 12 12" aria-hidden="true"><path d="M2.5 4.5 6 8l3.5-3.5"/></svg>'
PIN = '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M10 18s6-5.6 6-10A6 6 0 0 0 4 8c0 4.4 6 10 6 10z"/><circle cx="10" cy="8" r="2.2"/></svg>'
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
SITE = "https://mmdai.in"
ADDRESS = {"street": "202, Sulakshana by Maurya Homes, Argora-Kathal More Road", "city": "Ranchi", "pin": "835303", "region": "Jharkhand"}
TEAM_URL = "../about/index.html#team"
CALC_PAGES = {"taxation": ("tax-calculators.html", "Tax calculators"),
              "financial-services": ("investment-calculators.html", "Investment calculators"),
              "coal-trading": ("coal-calculators.html", "Coal calculators")}
# How people search for each division, used in its section headings
SEARCH_NAME = {"taxation": "Tax services", "business-consulting": "Company registration and compliance services", "software-web": "Website and software development services",
               "coal-trading": "Coal supply services", "financial-services": "Investment services", "broking": "Demat and trading account services"}
SCHEMA_TYPE = {"taxation": "AccountingService", "business-consulting": "ProfessionalService", "financial-services": "FinancialService",
               "broking": "FinancialService", "software-web": "ProfessionalService", "coal-trading": "LocalBusiness"}
TODAY = datetime.date.today().isoformat()


def strip(s):
    return re.sub(r"<[^>]+>", "", s or "").strip()


def load_services():
    out = {}
    for n in os.listdir(CONTENT):
        if n.endswith(".json") and not n.startswith("_"):
            with open(os.path.join(CONTENT, n), encoding="utf-8") as f:
                c = json.load(f)
            time = next((strip(v) for k, v in c["hero"].get("facts", []) if k.lower().startswith(("time", "typical time"))), "")
            time = re.sub(r"\s*Sample$", "", time)
            out[c["slug"]] = {
                "slug": c["slug"], "title": c["service"], "href": c.get("output", c["slug"] + ".html"),
                "promise": strip(c["hero"].get("promise", "")), "fee": c["price"]["fee"],
                "suffix": c["price"].get("suffix", ""), "time": time, "faqs": c.get("faqs", []), "articles": c.get("articles", []),
            }
    return out


SVC = load_services()
with open(os.path.join(ROOT, "content", "divisions.json"), encoding="utf-8") as f:
    _DATA = json.load(f)
DIVS = _DATA["divisions"]
PLANNED = _DATA.get("planned", {})


def svc(slug):
    return SVC.get(slug) or {"slug": slug, "title": PLANNED.get(slug, slug.replace("-", " ").capitalize()), "href": slug + ".html",
                             "promise": "", "fee": "", "suffix": "", "time": "", "faqs": [], "articles": []}


def div_href(d):
    return f'{d["slug"]}.html'


def all_services(d):
    """Services with a written page. The menu also lists planned ones."""
    return [svc(s) for g in d["groups"] for s in g["services"] if s in SVC]


def fee_line(s):
    if not s["fee"]:
        return ""
    fee = s["fee"] + (f' <small>{s["suffix"]}</small>' if s["suffix"] else "")
    return f"From {fee}" if s["fee"][0] == "₹" else fee


# ---------------------------------------------------------------- menu

# Line icons for the six divisions, shown in the phone menu (24px, stroke drawn in the text colour)
def _ico(paths):
    return f'<i class="mm-ico" aria-hidden="true"><svg viewBox="0 0 24 24">{paths}</svg></i>'
DIV_ICONS = {
    "taxation": _ico('<path d="M6 3h12v18l-3-2-3 2-3-2-3 2z"/><path d="M9 8h6M9 12h6M9 16h3"/>'),
    "business-consulting": _ico('<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M9 7V5a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v2M3 13h18"/>'),
    "software-web": _ico('<path d="m8 8-4 4 4 4M16 8l4 4-4 4M13.5 5l-3 14"/>'),
    "coal-trading": _ico('<path d="M3 17h18l-2-6H5z"/><path d="M8 11l2-4 3 2 2-3 2 5"/><circle cx="7" cy="19.5" r="1.5"/><circle cx="17" cy="19.5" r="1.5"/>'),
    "financial-services": _ico('<path d="M3 20h18"/><path d="m4 15 5-5 4 3 7-7"/><path d="M15 6h5v5"/>'),
    "broking": _ico('<path d="M7 3v18M17 3v18"/><rect x="5" y="7" width="4" height="8" rx="1"/><rect x="15" y="9" width="4" height="6" rx="1"/>'),
}

# Social links at the end of the phone menu (only the confirmed accounts; add X once it is confirmed)
SOCIALS = [
    ("LinkedIn", "https://www.linkedin.com/company/mmd-anaalytics-india-private-limited/",
     '<rect x="3" y="3" width="18" height="18" rx="3"/><path d="M8 10v7M8 7v.01M12 17v-7M12 13a3 3 0 0 1 6 0v4"/>'),
    ("Instagram", "https://www.instagram.com/mmdai.in/",
     '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><path d="M17.5 6.5v.01"/>'),
    ("WhatsApp", None,
     '<path d="M4 20l1.3-4A8 8 0 1 1 8 18.7z"/><path d="M9 9.5c0 3 2.5 5.5 5.5 5.5l1-1.5-2-1-1 .8a4 4 0 0 1-2-2l.8-1-1-2z"/>'),
]


def socials_row():
    items = "".join(
        f'<li><a href="{url or WA}" target="_blank" rel="noopener" aria-label="MMDAI on {name}"><svg viewBox="0 0 24 24" aria-hidden="true">{paths}</svg></a></li>'
        for name, url, paths in SOCIALS)
    return f'<div class="mm-social"><p>Follow MMDAI</p><ul>{items}</ul></div>'

SEARCH_ICON = '<svg class="mm-sico" viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/></svg>'


# Short forms people type, added as hidden search words when a title contains the long form
SEARCH_ALIASES = {
    "income tax": "itr", "tax deducted": "tds", "tcs": "tax collected", "gst": "goods and services tax",
    "mutual fund": "mf", "sip": "mutual fund", "portfolio management": "pms", "alternative investment": "aif",
    "futures and options": "f&o fno derivatives", "limited liability": "llp", "one person": "opc",
    "private limited": "pvt ltd company registration", "udyam": "msme", "website": "web site", "demat": "dp",
}


THEME_ICONS = ('<svg class="t-moon" viewBox="0 0 24 24" aria-hidden="true"><path d="M20 14.5A8.5 8.5 0 0 1 9.5 4a8.5 8.5 0 1 0 10.5 10.5z"/></svg>'
               '<svg class="t-sun" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2.5v2M12 19.5v2M2.5 12h2M19.5 12h2M5.3 5.3l1.4 1.4M17.3 17.3l1.4 1.4M18.7 5.3l-1.4 1.4M6.7 17.3l-1.4 1.4"/></svg>')


def theme_button(cls=""):
    return f'<button class="theme-btn{cls}" type="button" data-theme-toggle aria-label="Switch to dark mode">{THEME_ICONS}</button>'


def search_box(entries):
    """The menu's service search: a box, an empty results list, and the index nav.js searches.
    Index rows are [title, href (relative to /services/), division, group]."""
    for e in entries:
        low = (e[0] + " " + e[3]).lower()
        e.append(" ".join(v for k, v in SEARCH_ALIASES.items() if k in low))
    data = json.dumps(entries, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return (f'<div class="mm-search" role="search">{SEARCH_ICON}'
            f'<input type="search" placeholder="Search services, e.g. GST or demat" aria-label="Search services" autocomplete="off" data-mm-search>'
            f'<ul class="mm-results" data-mm-results hidden></ul></div>'
            f'<script type="application/json" data-mm-index>{data}</script>')


def menu(current=""):
    divs = ""
    entries = []
    for d in DIVS:
        active = d["slug"] == (current or DIVS[0]["slug"])
        groups = ""
        for g in d["groups"]:
            # planned services link to the division page until their own page is written
            for s_ in map(svc, g["services"]):
                href = s_["href"] if s_["slug"] in SVC else div_href(d) + "#services"
                if not any(e[0] == s_["title"] and e[2] == d["name"] for e in entries):
                    entries.append([s_["title"], href, d["name"], g["label"]])
            items = "".join(f'<li><a href="{s["href"] if s["slug"] in SVC else div_href(d) + "#services"}">{s["title"]}</a></li>' for s in map(svc, g["services"]))
            groups += f'<div class="mm-group"><p class="mm-glabel">{g["label"]}</p><ul>{items}</ul></div>'
        # a wide banner from assets/img/mega/ when there is one (see briefs/mega-menu-images.md), else the division photo
        wide = "mega/" + os.path.basename(d["image"])
        has_wide = os.path.exists(os.path.join(ROOT, "assets", "img", wide))
        img = (f'<a class="mm-pane-img{" is-wide" if has_wide else ""}" href="{div_href(d)}"><img src="{IMG}{wide if has_wide else d["image"]}" alt="" loading="lazy">'
               f'<span class="mm-pane-img-copy"><strong>{d["name"]}</strong><em>{d["tagline"]}</em></span>'
               f'<span class="mm-pane-img-cta">See {d["name"]} services {ARROW}</span></a>')
        divs += f'''
          <div class="mm-div{' is-active' if active else ''}" data-div="{d["slug"]}">
            <button class="mm-div-btn" type="button" aria-expanded="{'true' if active else 'false'}" aria-controls="mm-a-{d["slug"]}">{DIV_ICONS.get(d["slug"], "")}<strong>{d["name"]}</strong><span>{d["tagline"]}</span>{CHEVRON}</button>
            <div class="mm-pane{' is-active' if active else ''}" id="mm-a-{d["slug"]}">{img}
              <div class="mm-pane-head"><p class="mm-pane-intro">{d["intro"]}</p><a class="mm-overview" href="{div_href(d)}">{d["name"]} overview {ARROW}</a></div>
              <div class="mm-groups">{groups}</div>
            </div>
          </div>'''
    return f'''  <header class="site-header mm-header">
    <div class="container header-inner">
      <a href="../index.html" class="brand" aria-label="MMDAI home">
        <img src="../assets/img/mmdai-header-logo.png" alt="MMDAI" width="148" height="31">
      </a>
      {theme_button(" is-phone")}
      <button class="nav-toggle" aria-expanded="false" aria-controls="site-nav" aria-label="Open menu">
        <span></span><span></span><span></span>
      </button>
      <nav id="site-nav" class="site-nav mm-nav" aria-label="Main">
        <ul class="mm-top">
          <li class="mm-item">
            <button class="mm-trigger" type="button" aria-expanded="false" aria-controls="mm-panel">Our services {CHEVRON}</button>
            <div class="mm-panel mm-va" id="mm-panel" data-mm-variant="a">
              <div class="mm-inner">
                {search_box([[d["name"] + " overview", div_href(d), d["name"], ""] for d in DIVS] + entries)}
                <div class="mm-divs">{divs}
                </div>
                <div class="mm-foot"><a href="index.html">All services, A to Z {ARROW}</a><span>Not sure where to start? <a href="{WA}" target="_blank" rel="noopener">Ask us on WhatsApp</a></span></div>
              </div>
            </div>
          </li>
          <li><a href="../about/index.html">Company</a></li>
          <li><a href="../guides/index.html">Press &amp; Insights</a></li>
          <li><a href="../contact/index.html">Contact us</a></li>
          <li class="mm-search-item"><button class="mm-search-btn" type="button" aria-label="Search services" aria-expanded="false">{SEARCH_ICON}</button></li>
          <li class="theme-item">{theme_button()}</li>
        </ul>
        <div class="mm-hsearch" data-mm-hsearch hidden><div class="mm-search">{SEARCH_ICON}<input type="search" placeholder="Search services, e.g. GST, demat, coal supply" aria-label="Search services" autocomplete="off" data-mm-search><ul class="mm-results" data-mm-results hidden></ul></div><button class="mm-hsearch-close" type="button" aria-label="Close search"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg></button></div>
        {socials_row()}
        <a class="btn btn-green mm-cta" href="../contact/index.html">Talk to our team {ARROW}</a>
      </nav>
    </div>
  </header>'''


# ---------------------------------------------------------------- shared page shell
def head(title, desc, extra=""):
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{attr(desc)}">
  <meta name="robots" content="noindex">
  <link rel="icon" href="../assets/img/favicon-64.png" type="image/png" sizes="64x64">
  <link rel="preload" href="../assets/fonts/geist.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="../css/styles.css?v=26">{loader_bits.HEAD}
  <link rel="stylesheet" href="../css/division.css{CSS_V}">{extra}
</head>'''


def page(title, desc, body, current="", body_cls="dv", extra_head="", extra_js=""):
    return f'''{head(title, desc, extra_head)}
<body class="{body_cls}">
{loader_bits.BODY}
  <a class="skip-link" href="#main">Skip to content</a>
{menu(current)}
  <main id="main">{body}
  </main>
{partial("footer.html")}
  <script src="../js/main.js?v=7" defer></script>
  <script src="../js/nav.js{JS_V}" defer></script>{extra_js}
</body>
</html>
'''


def crumbs(*trail):
    parts = ['<a href="../index.html">Home</a>']
    for name, href in trail[:-1]:
        parts.append(f'<a href="{href}">{name}</a>')
    parts.append(f'<span aria-current="page">{trail[-1][0]}</span>')
    return f'<nav class="dv-crumbs container" aria-label="Breadcrumb">{"<span>/</span>".join(parts)}</nav>'


def cta(d):
    phone = f'<svg viewBox="0 0 20 20" aria-hidden="true">{ICON["phone"]}</svg>'
    team = d["team"].capitalize() if d else "Our team"
    return f'''<section class="dv-cta-wrap container">
    <div class="dv-cta">
      <img class="dv-cta-mark" src="{IMG}mmdai-mission-watermark.webp" alt="" aria-hidden="true">
      <div>
        <p class="dv-label">Not sure which service you need?</p>
        <h2>Tell us about it. {team} calls you back within one working day.</h2>
      </div>
      <div class="dv-cta-actions">
        <a class="btn btn-green" href="../contact/index.html">Book a free consultation {ARROW}</a>
        <a class="dv-icon-btn" href="{WA}" target="_blank" rel="noopener" aria-label="WhatsApp us" title="WhatsApp us"><img src="../assets/icons/whatsapp-icon.svg" alt="" width="22" height="22"></a>
        <a class="dv-icon-btn" href="{TEL}" aria-label="Call {TEL_LABEL}" title="Call {TEL_LABEL}">{phone}</a>
      </div>
    </div>
  </section>'''


# ---------------------------------------------------------------- division page sections
def jsonld(d):
    svcs = all_services(d)
    faq = [{"@type": "Question", "name": strip(q), "acceptedAnswer": {"@type": "Answer", "text": strip(a)}} for q, a in d.get("search_faqs", [])]
    graph = [
        {"@type": SCHEMA_TYPE.get(d["slug"], "ProfessionalService"), "@id": SITE + "/#org", "name": "MMDAI", "url": SITE + "/", "telephone": TEL_LABEL.replace(" ", ""),
         "image": f'{SITE}/assets/img/{d["image"]}',
         "address": {"@type": "PostalAddress", "streetAddress": ADDRESS["street"], "addressLocality": ADDRESS["city"],
                     "postalCode": ADDRESS["pin"], "addressRegion": ADDRESS["region"], "addressCountry": "IN"},
         "areaServed": [{"@type": "Country", "name": "India"}] + [{"@type": "City", "name": a} for a in d["local"]["areas"]],
         "hasOfferCatalog": {"@type": "OfferCatalog", "name": f'{d["name"]} services',
                             "itemListElement": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": x["title"], "url": f'{SITE}/services/{x["href"]}'}} for x in svcs]}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Our services", "item": SITE + "/services/"},
            {"@type": "ListItem", "position": 3, "name": d["name"], "item": f'{SITE}/services/{div_href(d)}'}]},
    ]
    if faq:
        graph.append({"@type": "FAQPage", "mainEntity": faq})
    return '\n  <script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False) + "</script>"


def hero(d, n):
    h1 = f'{d["seo"]["h1"]} <span>{d["seo"].get("sub", d["tagline"])}</span>'
    trust = "".join(f"<li>{t}</li>" for t in ["Clients across India", f"{n} services" + (", fixed fees" if d.get("fixed_fees") else ""), "Office in Ranchi"])
    return f'''<section class="dv-hero container">
    <div class="dv-hero-copy">
      <p class="dv-label">{d["name"]}</p>
      <h1>{h1}</h1>
      <p class="dv-lead">{d["intro"]}</p>
      <div class="dv-actions"><a class="btn btn-dark" href="#services">See all {n} services {ARROW}</a><a class="btn dv-btn-ghost" href="../contact/index.html">Book a free consultation</a></div>
      <ul class="dv-trust">{trust}</ul>
    </div>
    <figure class="dv-hero-img"><img src="{IMG}{d["image"]}" alt="{IMG_ALT.get(d["image"], "")}" width="640" height="480"></figure>
  </section>'''


def deadlines(d):
    upcoming = [x for x in d.get("deadlines", []) if x["date"] >= TODAY][:5]
    if not upcoming:
        return ""
    items = ""
    for x in upcoming:
        _, m, day = x["date"].split("-")
        items += (f'<li><a href="{svc(x["slug"])["href"]}"><time datetime="{x["date"]}">'
                  f'<strong>{int(day)}</strong>{MONTHS[int(m) - 1]}</time><span>{x["label"]}</span></a></li>')
    return f'''<section class="container dv-dates-wrap" aria-labelledby="dv-dates"><div class="dv-dates" style="--dv-dates-img:url('{IMG}{d["image"]}')">
    <div class="dv-dates-head"><p class="dv-label">Coming up</p><h2 id="dv-dates">{d.get("deadlines_title", "Deadlines")}</h2></div>
    <ol class="dv-dates-list">{items}</ol>
  </div></section>'''


def service_card(s, tag=""):
    meta = "".join(f"<span>{x}</span>" for x in [fee_line(s), s["time"]] if x)
    tag = f'<span class="dv-card-tag">{tag}</span>' if tag else ""
    return f'''<li><a class="dv-card" href="{s["href"]}">
          {tag}<strong>{s["title"]}</strong><p>{s["promise"]}</p>
          <span class="dv-card-meta">{meta}</span><span class="dv-card-go">View service {ARROW}</span></a></li>'''


def services_block(d):
    cards = "".join(service_card(svc(s), g["label"]) for g in d["groups"] for s in g["services"] if s in SVC)
    cols = " dv-cards-3" if len(all_services(d)) in (3, 5, 6, 9) else ""
    return f'''<section class="dv-section container" id="services" aria-labelledby="dv-svc">
    <div class="dv-head"><p class="dv-label">Services</p><h2 id="dv-svc">{SEARCH_NAME[d["slug"]]} in Ranchi and across India. <span>Each page has the documents, steps, fees and a full guide.</span></h2></div>
    <ul class="dv-cards{cols}">{cards}</ul>
  </section>'''


def fee_table(d):
    rows = "".join(f'<tr><th scope="row"><a href="{s["href"]}">{s["title"]}</a></th><td>{fee_line(s)}</td><td>{s["time"]}</td>'
                   f'<td><a class="dv-fee-go" href="{s["href"]}" aria-label="{s["title"]}: full fee details">{ARROW}</a></td></tr>' for s in all_services(d))
    note = d.get("fee_note", "Each service page has the full fee breakdown.")
    return f'''<section class="dv-section container dv-fees" aria-labelledby="dv-fees">
    <div class="dv-head"><p class="dv-label">Fees</p><h2 id="dv-fees">{SEARCH_NAME[d["slug"]]}: fees at a glance. <span>In writing, before we start.</span></h2></div>
    <div class="dv-fee-wrap"><table class="dv-fee-table"><thead><tr><th scope="col">Service</th><th scope="col">Fee</th><th scope="col">Time</th><th><span class="sr-only">Details</span></th></tr></thead><tbody>{rows}</tbody></table></div>
    <p class="dv-fee-note">{note}</p>
  </section>'''


def audiences(d):
    tiles = "".join(f'<li><a class="dv-aud has-img" href="{svc(a["slug"])["href"]}"><img src="{IMG}{a["image"]}" alt="" loading="lazy">'
                    f'<span class="dv-aud-copy"><strong>{a["who"]}</strong><span>{a["need"]}</span><em>{svc(a["slug"])["title"]} {ARROW}</em></span></a></li>'
                    for a in d.get("audiences", []))
    if not tiles:
        return ""
    return f'''<section class="dv-section container" aria-labelledby="dv-aud">
    <div class="dv-head"><p class="dv-label">Who we help</p><h2 id="dv-aud">Who we help. <span>{SEARCH_NAME[d["slug"]]} for your situation.</span></h2></div>
    <ul class="dv-auds">{tiles}</ul>
  </section>'''


def cases(d):
    cards = "".join(f'''<li class="dv-case"><p class="dv-case-tag">{svc(c["slug"])["title"]}</p><h3>{c["problem"]}</h3><p>{c["fix"]}</p><a class="dv-more" href="{svc(c["slug"])["href"]}">How we handle it {ARROW}</a></li>''' for c in d.get("cases", []))
    if not cards:
        return ""
    return f'''<section class="dv-section container" aria-labelledby="dv-cases">
    <div class="dv-head"><p class="dv-label">Typical cases</p><h2 id="dv-cases">Common problems we solve. <span>And how we handle them.</span></h2></div>
    <ul class="dv-cases">{cards}</ul>
  </section>'''


def calc_links(d):
    items = d.get("calculators", [])
    if not items or d["slug"] not in CALC_PAGES:
        return ""
    page_url = CALC_PAGES[d["slug"]][0]
    cards = "".join(f'''<li><a class="dv-calc" href="{page_url}#{c["id"]}"><span class="dv-calc-ico" aria-hidden="true">{c["icon"]}</span><strong>{c["title"]}</strong><span>{c["text"]}</span><em>Open calculator {ARROW}</em></a></li>''' for c in items)
    return f'''<section class="dv-section container dv-calcs" aria-labelledby="dv-calcs">
    <div class="dv-head dv-head-row"><div><p class="dv-label">Free tools</p><h2 id="dv-calcs">Free {CALC_PAGES[d["slug"]][1].lower()}. <span>Work it out first.</span></h2></div><a class="dv-more" href="{page_url}">All calculators {ARROW}</a></div>
    <ul class="dv-calc-list">{cards}</ul>
  </section>'''


def also(d):
    lis = "".join(f'<li><a href="{s["href"]}">{s["title"]} {ARROW}</a></li>' for s in map(svc, d.get("also", [])) if s["slug"] in SVC)
    return f'<div class="dv-also container"><p>Often needed alongside:</p><ul>{lis}</ul></div>' if lis else ""


def instagram(d):
    ig = d.get("instagram") or {}
    if not ig.get("enabled") or not ig.get("reels"):
        return ""
    reels = "".join(f'''<a class="reel" href="{r["url"]}" target="_blank" rel="noopener"><img src="{IMG}{r["image"]}" alt="" loading="lazy"><span class="reel-play" aria-hidden="true"><img src="../assets/img/play-icon.png" alt="" width="17" height="17"></span><span class="reel-caption"><span class="reel-sub">{r["sub"]}</span>{r["title"]}</span></a>''' for r in ig["reels"])
    return f'''<section class="dv-section dv-insta" aria-labelledby="dv-ig">
    <div class="container dv-insta-head">
      <div><p class="dv-label">Watch on Instagram</p><h2 id="dv-ig">{ig["title"]}</h2><p>{ig["text"]}</p></div>
      <a class="btn btn-dark dv-insta-follow" href="{ig["url"]}" target="_blank" rel="noopener"><img src="../assets/icons/instagram-icon-light.svg" alt="" width="22" height="22">Follow {ig["handle"]}</a>
    </div>
    <div class="container dv-insta-reels"><div class="reels" data-reels>{reels}</div>
      <button class="reel-pause dv-reel-pause" type="button" data-reels-toggle aria-pressed="false">Pause videos</button></div>
  </section>'''


def steps(d):
    items = [
        ("Tell us what you need", "A call or WhatsApp message is enough. We ask a few questions and confirm which service fits."),
        ("Scope and fee in writing", "You get the work, what we need from you and the full fee before anything starts."),
        ("We do the work", f'{d["team"].capitalize()} handles it. Nothing is filed, sent or shipped without your approval.'),
        ("We stay on hand after", "Reminders before the next due date, and answers when a question comes up."),
    ]
    lis = "".join(f'<li><span class="dv-step-n">{i}</span><strong>{t}</strong><p>{p}</p></li>' for i, (t, p) in enumerate(items, 1))
    return f'''<section class="dv-section container" aria-labelledby="dv-how">
    <div class="dv-head"><p class="dv-label">How we work</p><h2 id="dv-how">How our {SEARCH_NAME[d["slug"]][0].lower() + SEARCH_NAME[d["slug"]][1:]} work. <span>Four steps, whichever you pick.</span></h2></div>
    <ol class="dv-steps">{lis}</ol>
  </section>'''


def local(d):
    areas = "".join(f"<li>{a}</li>" for a in d["local"]["areas"])
    street = ADDRESS["street"].replace(", Argora", "<br>Argora")
    text = d["local"].get("text", "We work by phone, WhatsApp, email and video call, so it does not matter where you are.")
    return f'''<section class="dv-section container dv-local" aria-labelledby="dv-local">
    <div class="dv-local-copy">
      <p class="dv-label">Where we work</p>
      <h2 id="dv-local">Clients across India. <span>An office in Ranchi you can visit.</span></h2>
      <address>{street}<br>{ADDRESS["city"]} - {ADDRESS["pin"]}, {ADDRESS["region"]}</address>
      <div class="dv-local-actions"><a class="btn btn-dark" href="{d["local"]["maps"]}" target="_blank" rel="noopener">{PIN}Get directions</a><a class="btn dv-btn-ghost" href="{TEL}">Call {TEL_LABEL}</a></div>
    </div>
    <div class="dv-local-areas">
      <p>Anywhere in India</p>
      <p class="dv-local-big">{text}</p>
      <p>In person in Jharkhand</p>
      <ul>{areas}</ul>
    </div>
  </section>'''


def team_link(d):
    return f'''<section class="container dv-team" aria-labelledby="dv-team">
    <div class="dv-team-faces" aria-hidden="true"><img src="{IMG}contact-portrait.webp" alt=""><img src="{IMG}testimonial-portrait.png" alt=""><span>+</span></div>
    <div class="dv-team-copy"><h2 id="dv-team">{d.get("team_line", "Meet the team.")}</h2><p>Our {d["name"].lower()} team, their qualifications and what each of them handles.</p></div>
    <a class="btn btn-dark" href="{TEAM_URL}">Meet the team {ARROW}</a>
  </section>'''


def blog(d):
    b = d.get("blog") or {}
    if not b.get("enabled"):
        return ""
    seen, posts = set(), []
    lists = [[(a, s) for a in s["articles"]] for s in all_services(d)]  # one article from each service in turn
    while any(lists) and len(posts) < b.get("max", 6):
        for lst in lists:
            if lst and len(posts) < b.get("max", 6):
                a, s = lst.pop(0)
                if a["title"] not in seen:
                    seen.add(a["title"])
                    posts.append((a, s))
    if not posts:
        return ""
    cards = "".join(f'''<li><a class="dv-post" href="{a.get("href", "#") if a.get("href", "#") != "#" else links.guide_href(a["title"], d["slug"])}"><span class="dv-post-tag">{s["title"]}</span><strong>{a["title"]}</strong><span class="dv-post-meta">{a.get("read_time", "")}</span></a></li>''' for a, s in posts)
    return f'''<section class="dv-section container" aria-labelledby="dv-blog">
    <div class="dv-head dv-head-row"><div><p class="dv-label">Read</p><h2 id="dv-blog">{b.get("title", "From the blog")}. <span>Plain-English guides on {d["name"].lower()}.</span></h2></div><a class="dv-more" href="../guides/index.html">All articles {ARROW}</a></div>
    <ul class="dv-posts">{cards}</ul>
  </section>'''


def search_faqs(d):
    picks = list(d.get("search_faqs", []))
    seen = {strip(q) for q, _ in picks}
    for s in all_services(d):
        if s["faqs"] and strip(s["faqs"][0][0]) not in seen and len(picks) < 8:
            picks.append(s["faqs"][0])
    items = "".join(f'<details class="dv-faq"><summary>{q}</summary><p>{a}</p></details>' for q, a in picks)
    return f'''<section class="dv-section container dv-faqs" aria-labelledby="dv-faq">
    <div class="dv-head"><p class="dv-label">Questions</p><h2 id="dv-faq">{SEARCH_NAME[d["slug"]]}: frequently asked questions.</h2></div>
    <div class="dv-faq-list">{items}</div>
  </section>'''


def division_page(d):
    n = len(all_services(d))
    body = f'''
  {crumbs(("Our services", "index.html"), (d["name"], ""))}
  {hero(d, n)}
  {deadlines(d)}
  {services_block(d)}
  {fee_table(d)}
  {audiences(d)}
  {cases(d)}
  {calc_links(d)}
  {also(d)}
  {instagram(d)}
  {steps(d)}
  {local(d)}
  {team_link(d)}
  {blog(d)}
  {search_faqs(d)}
  {cta(d)}'''
    return page(d["seo"]["title"], d["seo"]["description"], body, d["slug"], f'dv dv-a dv-{d["slug"]}', jsonld(d))


# ---------------------------------------------------------------- calculators
def radios(name, opts, checked):
    return "".join(f'<label class="calc-chip"><input type="radio" name="{name}" value="{v}"{" checked" if v == checked else ""}><span>{t}</span></label>' for v, t in opts)


def pitch(slug, line):
    s = svc(slug)
    return (f'<aside class="calc-pitch"><p>{line}</p><p class="calc-pitch-fee">{s["title"]}: {fee_line(s)}</p><div><a class="btn btn-green" href="{s["href"]}">Get started {ARROW}</a>'
            f'<a class="dv-icon-btn calc-wa" href="{WA}" target="_blank" rel="noopener" aria-label="WhatsApp us"><img src="../assets/icons/whatsapp-icon.svg" alt="" width="22" height="22"></a></div></aside>')


def field(label, name, value, note=""):
    small = f"<small>{note}</small>" if note else ""
    return f'<label class="calc-field"><span>{label}</span><input name="{name}" inputmode="decimal" value="{value}">{small}</label>'


def chips(legend, name, opts, checked):
    return f'<fieldset class="calc-field"><legend>{legend}</legend><div class="calc-chips">{radios(name, opts, checked)}</div></fieldset>'


MF_RISK = "Mutual fund investments are subject to market risks, read all scheme related documents carefully."

CALCS = {
    "income-tax": lambda: ("Income tax: new vs old regime", "data-calc-it", f'''
        <p class="calc-sub">FY 2025-26. Enter yearly figures in rupees.</p>
        {field("Total yearly income", "income", "1500000")}
        <label class="calc-check"><input type="checkbox" name="salaried" checked><span>Most of it is salary or pension (standard deduction applies)</span></label>
        {field("Deductions you can claim in the old regime", "deductions", "200000", "80C, 80D, HRA, home loan interest and similar, added together.")}
        {chips("Your age", "age", [("0", "Below 60"), ("60", "60 to 79"), ("80", "80 or more")], "0")}
        <p class="calc-help">Estimate only. Capital gains taxed at special rates, and marginal relief on surcharge, are not included.</p>''', '''
        <div class="calc-cols">
          <div class="calc-col" data-col-new><p>New regime</p><strong data-new></strong><span data-new-taxable></span></div>
          <div class="calc-col" data-col-old><p>Old regime</p><strong data-old></strong><span data-old-taxable></span></div>
        </div>
        <p class="calc-verdict" data-verdict></p>
        <p class="calc-small">Tax includes 4% health and education cess.</p>''', pitch("income-tax-return-filing", "Want this filed correctly, with every deduction checked?")),
    "gst": lambda: ("GST calculator", "data-calc-gst", f'''
        <p class="calc-sub">Add GST to a price, or take it out of a price that includes GST.</p>
        {field("Amount", "amount", "10000")}
        {chips("GST rate", "rate", [("3", "3%"), ("5", "5%"), ("18", "18%"), ("40", "40%")], "18")}
        {chips("The amount is", "mode", [("add", "Before GST"), ("remove", "Including GST")], "add")}
        {chips("Sale is", "supply", [("intra", "Within the state"), ("inter", "To another state")], "intra")}''', '''
        <dl class="calc-dl"><div><dt>Price before GST</dt><dd data-base></dd></div><div><dt>GST</dt><dd data-gst></dd></div><div class="calc-total"><dt>Total</dt><dd data-total></dd></div></dl>
        <p class="calc-verdict" data-split></p>''', pitch("gst-return-filing", "Need a GSTIN, or your monthly returns filed?")),
    "sip": lambda: ("SIP calculator", "data-calc-sip", f'''
        <p class="calc-sub">What a monthly SIP could grow to, at a return you assume.</p>
        {field("Monthly SIP amount", "monthly", "5000")}
        {field("Years", "years", "10")}
        {field("Assumed yearly return (%)", "rate", "10", "An assumption for illustration, not a forecast.")}''', f'''
        <dl class="calc-dl"><div><dt>You invest</dt><dd data-invested></dd></div><div><dt>Estimated gain</dt><dd data-gain></dd></div><div class="calc-total"><dt>Estimated value</dt><dd data-value></dd></div></dl>
        <p class="calc-small">Returns are not guaranteed and can be negative. {MF_RISK}</p>''', pitch("sip-investment", "Want help setting up the SIP, KYC and mandate?")),
    "lumpsum": lambda: ("Lump sum calculator", "data-calc-lump", f'''
        <p class="calc-sub">What a one-time investment could grow to, at a return you assume.</p>
        {field("Amount invested", "amount", "100000")}
        {field("Years", "years", "10")}
        {field("Assumed yearly return (%)", "rate", "10", "An assumption for illustration, not a forecast.")}''', f'''
        <dl class="calc-dl"><div><dt>You invest</dt><dd data-invested></dd></div><div><dt>Estimated gain</dt><dd data-gain></dd></div><div class="calc-total"><dt>Estimated value</dt><dd data-value></dd></div></dl>
        <p class="calc-small">Returns are not guaranteed and can be negative. {MF_RISK}</p>''', pitch("mutual-fund-investment", "Want help with KYC and investing through us?")),
    "cost-per-heat": lambda: ("Coal cost per heat", "data-calc-heat", '''
        <p class="calc-sub">Compare offers by what you pay for heat, not per tonne. Use landed prices on the same basis.</p>
        <div class="calc-offers">
          <fieldset class="calc-offer"><legend>Offer A</legend><label><span>Price per tonne (₹)</span><input name="p1" inputmode="decimal" value="6000"></label><label><span>GCV (kcal/kg)</span><input name="g1" inputmode="decimal" value="5000"></label></fieldset>
          <fieldset class="calc-offer"><legend>Offer B</legend><label><span>Price per tonne (₹)</span><input name="p2" inputmode="decimal" value="5200"></label><label><span>GCV (kcal/kg)</span><input name="g2" inputmode="decimal" value="4000"></label></fieldset>
          <fieldset class="calc-offer"><legend>Offer C (optional)</legend><label><span>Price per tonne (₹)</span><input name="p3" inputmode="decimal" value=""></label><label><span>GCV (kcal/kg)</span><input name="g3" inputmode="decimal" value=""></label></fieldset>
        </div>
        <p class="calc-help">Compare prices before GST (input credit is usually claimable) and GCV on the same basis, for example both as received.</p>''', '''
        <ul class="calc-heat" data-heat-list></ul>
        <p class="calc-verdict" data-heat-verdict></p>''', pitch("coal-sourcing-and-quality-testing", "Want the GCV tested before you pay for it?")),
}


def calc_help(d):
    """Explanation and FAQs under the calculators, from content/calculators.json."""
    with open(os.path.join(ROOT, "content", "calculators.json"), encoding="utf-8") as f:
        c = json.load(f)[d["slug"]]
    secs = "".join(f'<h2>{x["title"]}</h2>{x["html"]}' for x in c["sections"])
    faqs = "".join(f'<details class="dv-faq"><summary>{q}</summary><p>{a}</p></details>' for q, a in c["faqs"])
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": strip(a)}} for q, a in c["faqs"]]}
    html = f'''
  <section class="container calc-help">{secs}
    <h2>{c["faq_title"]}</h2>
    <div class="calc-faqs">{faqs}</div>
  </section>'''
    return c, html, f'\n  <script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>'


def calc_page(d):
    url, title = CALC_PAGES[d["slug"]]
    ids = [c["id"] for c in d.get("calculators", []) if c["id"] in CALCS]
    blocks, jump = "", ""
    for cid in ids:
        name, hook, form, out, pit = CALCS[cid]()
        jump += f'<a href="#{cid}">{name}</a>'
        blocks += f'''
  <section class="container calc-block" id="{cid}" aria-labelledby="calc-{cid}-h">
    <div class="calc-card" {hook}>
      <div class="calc-form">
        <h2 id="calc-{cid}-h">{name}</h2>{form}
      </div>
      <div class="calc-out" aria-live="polite">{out}
        {pit}
      </div>
    </div>
  </section>'''
    info, help_html, ld = calc_help(d)
    body = f'''
  {crumbs((d["name"], div_href(d)), (title, ""))}
  <section class="container calc-hero">
    <p class="dv-label">Free tools</p>
    <h1>{info["h1"]} <span>{info["h1_muted"]}</span></h1>
    <p class="calc-lead">{info["lead"]}</p>
    <nav class="calc-jump" aria-label="Calculators">{jump}</nav>
  </section>{blocks}{help_html}
  {cta(d)}'''
    return page(info["seo_title"], info["description"], body, d["slug"], "dv calc", extra_head=ld, extra_js='\n  <script src="../js/calculators.js?v=3" defer></script>')


# ---------------------------------------------------------------- all services, A to Z
def directory():
    total = sum(len(all_services(d)) for d in DIVS)
    groups = ""
    for d in DIVS:
        rows = ""
        for s in all_services(d):
            rows += f'''<li><a class="dv-row" href="{s["href"]}" data-dv-text="{attr((s["title"] + " " + s["promise"] + " " + d["name"]).lower())}">
          <span class="dv-row-name"><strong>{s["title"]}</strong><span>{s["promise"]}</span></span>
          <span class="dv-row-fee">{fee_line(s)}</span><span class="dv-row-time">{s["time"]}</span><span class="dv-row-go">{ARROW}</span></a></li>'''
        groups += f'''<div class="dv-rgroup"><div class="dv-dir-head"><h2 class="dv-glabel">{d["name"]}</h2><a class="dv-more" href="{div_href(d)}">{d["name"]} overview {ARROW}</a></div><ul class="dv-rows">{rows}</ul></div>'''
    body = f'''
  {crumbs(("All services", ""))}
  <section class="container calc-hero">
    <p class="dv-label">All services</p>
    <h1>Every MMDAI service. <span>Six divisions, {total} services, clients across India.</span></h1>
    <label class="dv-filter dv-dir-filter"><span class="sr-only">Filter services</span><input type="search" placeholder="Filter services, e.g. GST, demat, website" data-dv-filter></label>
  </section>
  <section class="container dv-section dv-dir">{groups}
    <p class="dv-empty" data-dv-empty hidden>No service matches. <a href="{WA}" target="_blank" rel="noopener">Ask us on WhatsApp</a>.</p>
  </section>
  {cta(None)}'''
    return page("All 58 Services: Tax, Company, Software, Coal | MMDAI",
                f"All {total} MMDAI services across taxation, business consulting, software and web, coal trading, financial services and broking. Clients across India.",
                body, "", "dv dv-directory")


def write(name, html):
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
        f.write(html)
    print("built", os.path.join("services", name))


def main():
    for d in DIVS:
        write(div_href(d), division_page(d))
        if d["slug"] in CALC_PAGES and d.get("calculators"):
            write(CALC_PAGES[d["slug"]][0], calc_page(d))
    write("index.html", directory())
    header = os.path.join(ROOT, "tools", "partials", "header-mega.html")
    with open(header, "w", encoding="utf-8", newline="\n") as f:
        f.write(menu() + "\n")
    print("built tools/partials/header-mega.html")
    update_home(menu())
    planned = sorted({s for d in DIVS for g in d["groups"] for s in g["services"]} - set(SVC))
    print(f"{len(planned)} planned services in the menu (they link to their division page until written)")


def update_home(header_html):
    """Put the mega-menu header into the hand-written home page, with links pointed from the site root."""
    path = os.path.join(ROOT, "index.html")
    with open(path, encoding="utf-8") as f:
        home = f.read()
    h = re.sub(r'(href|src)="\.\./', r'\1="', header_html)
    h = re.sub(r'href="(?!https?:|#|mailto:|tel:|[a-z-]+/)([^"]+)"', r'href="services/\1"', h)
    home = re.sub(r'  <header class="site-header[^"]*">.*?</header>', lambda m: h.rstrip("\n"), home, count=1, flags=re.S)
    home = re.sub(r'\n  <link rel="stylesheet" href="css/division\.css[^"]*">', "", home)
    home = home.replace('<link rel="stylesheet" href="css/styles.css?v=26">',
                        f'<link rel="stylesheet" href="css/styles.css?v=26">\n  <link rel="stylesheet" href="css/division.css{CSS_V}">', 1)
    home = re.sub(r'\n  <script src="js/nav\.js[^"]*" defer></script>', "", home)
    home = home.replace('<script src="js/main.js?v=7" defer></script>',
                        f'<script src="js/main.js?v=7" defer></script>\n  <script src="js/nav.js{JS_V}" defer></script>', 1)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(home)
    print("updated the header in index.html")


if __name__ == "__main__":
    main()
