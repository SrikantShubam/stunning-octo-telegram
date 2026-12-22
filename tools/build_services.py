"""Build every service page from one shared layout.

Each service has one content file: content/services/<slug>.json.
This script renders each of them through the same layout and writes services/<output>.

    python tools/build_services.py              # build all services
    python tools/build_services.py gst-registration   # build one

The layout, top to bottom:
    hero (promise, facts, main button, urgency) + eligibility checker + proof
    jump bar (phones) / side nav (desktop)
    featured video, documents, steps, what's included, plans,
    learning ladder (reels -> tutorial -> articles and guide),
    guide (chapters that fold), FAQs, closing block with the two-step form,
    related guides and popular searches, chat button.

Optional parts: "checker", "video", "reels", "articles", "guide", "proof", "chat",
"related_guides", "popular_searches". Leave a key out and that part is not shown.
Text fields may contain simple HTML (<strong>, <em>, links).
"""
import html
import loader_bits
import json
import re
import os

import links
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CONTENT = os.path.join(ROOT, "content", "services")
OUT = os.path.join(ROOT, "services")

# Bump these when css/service.css or js/service.js change, so browsers fetch the new files
CSS_VERSION = "?v=25"
JS_VERSION = "?v=24"

IMG = "../assets/img/"
WA = "https://wa.me/916204958442"
TEL = "tel:+916204958442"
TEL_LABEL = "+91 62049 58442"
INSTAGRAM = "https://www.instagram.com/mmdai.in/"

ARROW = '<svg class="arrow" viewBox="0 0 21 21" aria-hidden="true"><path d="M1 20 20 1M6 1h14v14"/></svg>'
SAMPLE = ''  # no 'Sample' tags on the pages
# What each photo shows, for search engines and screen readers. Small repeated thumbnails stay unlabelled.
IMG_ALT = {
    "divisions/taxation.webp": "Tax consultant checking a GST invoice against a GST return",
    "divisions/business-consulting.webp": "Two people going through company incorporation papers",
    "divisions/financial-services.webp": "Financial statements being reviewed at a desk",
    "divisions/broking.webp": "Man watching stock market charts on several screens",
    "divisions/software-and-web.webp": "Developer building a business website on two screens",
    "divisions/coal-trading.webp": "Coal being loaded from a conveyor into railway wagons",
    "hero-image.webp": "GST invoice and GST return being checked beside a laptop",
    "intro-image.webp": "Modern office building at dusk",
    "reel-thumbnail-2.webp": "Adviser explaining financial charts to a client",
    "contact-portrait.webp": "Smiling man in a navy jacket in an office",
}
PLAY_IMG = '<span class="reel-play" aria-hidden="true"><img src="../assets/img/play-icon.png" alt="" width="17" height="17"></span>'
ICON = {
    "check": '<path d="M4 10.5l4 4 8-9"/>',
    "play": '<circle cx="10" cy="10" r="7.5"/><path d="M8.5 7v6l5-3z"/>',
    "video": '<rect x="2.5" y="4.5" width="11" height="11" rx="2"/><path d="M13.5 8.5l4-2.5v8l-4-2.5"/>',
    "read": '<path d="M2.5 4.5c3-1 5.5-.5 7.5 1 2-1.5 4.5-2 7.5-1v11c-3-1-5.5-.5-7.5 1-2-1.5-4.5-2-7.5-1zM10 5.5v11"/>',
    "search": '<circle cx="8.5" cy="8.5" r="5.5"/><path d="M13 13l4.5 4.5"/>',
    "phone": '<path d="M5.5 2.5h2.6l1.3 3.6-1.8 1.2a9 9 0 0 0 5.1 5.1l1.2-1.8 3.6 1.3v2.6a2 2 0 0 1-2 2A13.5 13.5 0 0 1 3.5 4.5a2 2 0 0 1 2-2z"/>',
    "clock": '<circle cx="10" cy="10" r="7.5"/><path d="M10 6v4.5l3 1.8"/>',
    "lock": '<rect x="4" y="9" width="12" height="8.5" rx="2"/><path d="M6.8 9V6.5a3.2 3.2 0 0 1 6.4 0V9"/>',
}


def icon(name):
    return f'<svg class="ico" viewBox="0 0 20 20" aria-hidden="true">{ICON[name]}</svg>'


def attr(text):
    """Escape a value for use inside an HTML attribute."""
    return html.escape(text, quote=False).replace('"', "&quot;")


def partial(name):
    with open(os.path.join(HERE, "partials", name), encoding="utf-8") as f:
        return f.read()


class Page:
    def __init__(self, c):
        self.c = c
        self.div = links.division_of(c["category"]["name"])
        self.cta = c.get("cta", "Get started")
        self.fee = c["price"]["fee"]
        self.kw = c["seo"].get("keyword", c["service"])   # the phrase people search for, used in headings
        self.Kw = self.kw[0].upper() + self.kw[1:]
        c.setdefault("plans", {}).setdefault("items", [])
        self.media = {}
        if c.get("video"):
            v = c["video"]
            self.media[v["key"]] = dict(v, shape="wide", kind="Video")
        for r in c.get("reels", []):
            self.media[r["key"]] = dict(r, shape="tall", kind="Short video")

    def ghref(self, a):
        """A guide link: the written guide, or the guides page filtered to this division."""
        h = a.get("href", "#")
        return h if h != "#" else links.guide_href(a["title"], self.div)

    def shref(self, x):
        """A popular-search link: the best-matching other service, or the division page."""
        h = x.get("href", "#")
        return h if h != "#" else links.search_href(x["title"], self.div, self.c.get("output", self.c["slug"] + ".html"))

    # ---------- helpers ----------
    def play_attrs(self, key):
        m = self.media[key]
        return f'data-play data-title="{attr(m["title"])}" data-length="{m["length"]}" data-shape="{m["shape"]}"'

    def blocks(self):
        """Sections in page order: (id, label in the side nav and jump bar)."""
        c, out = self.c, []
        if c.get("checker"):
            out.append(("check", "Check if you need it"))
        if c.get("video"):
            out.append(("video", "Video walkthrough"))
        out += [("need", "Documents"), ("how", "How it works"), ("included", "What you get"), ("plans", "Plans and fees")]
        if c.get("reels") or c.get("articles"):
            out.append(("learn", "Watch and read"))
        if c.get("guide"):
            out.append(("guide", "Complete guide"))
        out.append(("faqs", "FAQs"))
        return out

    # ---------- head ----------
    def head(self):
        c = self.c
        faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in c["faqs"]]}
        crumb_ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://mmdai.in/"},
            {"@type": "ListItem", "position": 2, "name": c["category"]["name"], "item": c["category"]["url"]},
            {"@type": "ListItem", "position": 3, "name": c["service"]}]}
        robots = '\n  <meta name="robots" content="noindex">' if c["seo"].get("noindex") else ""
        note = ""  # no sample banner on the pages
        return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{c["seo"]["title"]}</title>
  <meta name="description" content="{attr(c["seo"]["description"])}">{robots}
  <link rel="icon" href="../assets/img/favicon-64.png" type="image/png" sizes="64x64">
  <link rel="apple-touch-icon" href="../assets/img/apple-touch-icon.png">
  <link rel="preload" href="../assets/fonts/geist.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="../css/styles.css?v=26">{loader_bits.HEAD}
  <link rel="stylesheet" href="../css/service.css{CSS_VERSION}">
  <link rel="stylesheet" href="../css/division.css?v=23">
  <script type="application/ld+json">{json.dumps(faq_ld, ensure_ascii=False)}</script>
  <script type="application/ld+json">{json.dumps(crumb_ld, ensure_ascii=False)}</script>
</head>
<body class="svc v-c v-main v-fix">
{loader_bits.BODY}
  <a class="skip-link" href="#main">Skip to content</a>{note}
'''

    # ---------- hero ----------
    def crumbs(self):
        cat = self.c["category"]
        return (f'<nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="../index.html">Home</a></li>'
                f'<li><a href="{cat["href"]}">{cat["name"]}</a></li><li aria-current="page">{self.c["service"]}</li></ol></nav>')

    def facts(self):
        return '<dl class="m-facts">' + "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in self.c["hero"]["facts"]) + "</dl>"

    def checker(self):
        k = self.c.get("checker")
        if not k:
            return ""
        qs = "".join(
            f'<fieldset class="m-q"><legend>{q["legend"]}</legend><div class="m-pills">' +
            "".join(f'<label><input type="radio" name="{q["name"]}" value="{v}"><span>{t}</span></label>' for v, t in q["options"]) +
            "</div></fieldset>" for q in k["questions"])
        rules = {"rules": k["rules"], "yes": k.get("yes_button", self.cta), "other": k.get("other_button", "Get a free check"),
                 "prefix": {q["name"]: q["summary_prefix"] for q in k["questions"] if q.get("summary_prefix")}}
        rules_json = json.dumps(rules, ensure_ascii=False).replace("</", "<\\/")
        return f'''<div class="m-tool" data-check-card>
  <img class="m-tool-mark" src="{IMG}mmdai-mission-watermark.webp" alt="" aria-hidden="true">
  <p class="m-tool-label">{k["label"]}</p>
  <h2 class="m-tool-title">{k["title"]}</h2>
  <p class="m-tool-intro">{k["intro"]}</p><button type="button" class="btn btn-line m-check-open" data-check-open aria-expanded="false" aria-controls="m-check-body">{k["open_label"]}</button><div class="m-check-body" id="m-check-body" hidden><form class="m-check" data-gst-check novalidate>
    {qs}
  </form>
  <div class="m-result" data-gst-result aria-live="polite">
    <p class="m-result-wait">{k["wait"]}</p>
  </div>
  </div><p class="m-tool-note">{k["note"]}</p>
  <script type="application/json" data-check-rules>{rules_json}</script>
</div>'''

    def proof(self):
        p = self.c.get("proof")
        if not p:
            return ""
        items = "".join(f"<li><strong>{a}</strong><span>{b}</span></li>" for a, b in p["items"])
        tag = SAMPLE + " " if p.get("sample") else ""
        note = ""  # sample notes are not shown; placeholders in brackets are enough
        return f'<div class="m-proof"><ul>{items}</ul>{note}</div>'

    def hero(self):
        h = self.c["hero"]
        side = self.checker() + self.proof()
        side = f'\n  <div id="check" class="m-anchor">{side}</div>' if side else ""
        urgency = f'\n    <p class="m-urgency">{icon("clock")}<span>{h["urgency"]}</span></p>' if h.get("urgency") else ""
        return f'''<section class="m-hero"><div class="container m-hero-grid">
  <div class="m-hero-copy">
    {self.crumbs()}
    <h1>{h["title"]} <span class="muted">{h["title_muted"]}</span></h1>
    <p class="promise">{h["promise"]}</p>
    {self.facts()}
    <div class="m-actions">
      <a class="btn btn-green m-primary" href="#enquire">{self.cta} {ARROW}</a>
      <a class="btn btn-line" href="{WA}" target="_blank" rel="noopener"><img src="../assets/icons/whatsapp-icon.svg" alt="" width="20" height="20">WhatsApp us</a>
    </div>{urgency}
  </div>
{side}
</div></section>'''

    # ---------- navigation ----------
    def jumpbar(self):
        chips = "".join(f'<a href="#{i}" data-spy="{i}">{t}</a>' for i, t in self.blocks()) + f'<a href="#enquire" class="is-cta">{self.cta}</a>'
        return f'<nav class="m-jump" aria-label="Jump to section"><div class="m-jump-track">{chips}</div></nav>'

    def sidenav(self):
        c = self.c
        chapters = c.get("guide", {}).get("chapters", [])
        items = []
        for i, t in self.blocks():
            count = f"<em>{len(chapters)}</em>" if i == "guide" else ""
            sub = ""
            if i == "guide":
                sub = '<ol class="sn-sub">' + "".join(f'<li><a href="#{g["id"]}" data-chapter="{g["id"]}">{g["label"]}</a></li>' for g in chapters) + "</ol>"
            items.append(f'<li><a href="#{i}" data-spy="{i}"><span class="sn-dot" aria-hidden="true"></span><span class="sn-label">{t}</span>{count}</a>{sub}</li>')
        tiles = []
        if c.get("reels"):
            tiles.append(("#learn-reels", "play", "Short videos", str(len(c["reels"]))))
        if c.get("video"):
            tiles.append(("#video", "video", "Tutorial", c["video"]["length"]))
        if c.get("articles"):
            tiles.append(("#learn-read", "read", "Articles", str(len(c["articles"]))))
        learn = ""
        if tiles:
            learn = ('\n  <nav aria-label="Learn"><p class="sn-title">Watch and read</p><ul class="sn-tiles">' + "".join(
                f'<li><a href="{h}"><span class="sn-tile-ico">{icon(ic)}</span><span class="sn-tile-label">{t}</span><em>{n}</em></a></li>'
                for h, ic, t, n in tiles) + "</ul></nav>")
        p = c["price"]
        return f'''<aside class="m-sidenav" aria-label="Page navigation">
  <div class="sn-price">
    <div class="sn-price-row"><p class="sn-name">{c["service"]}</p><p class="sn-amount"><strong>{self.fee}</strong><span>{p.get("suffix", "")}</span></p></div>
    <p class="sn-small">{p.get("summary", "")}</p>
    <div class="sn-actions">
      <a class="btn btn-green" href="#enquire">{self.cta} {ARROW}</a>
      <a class="sn-icon-btn" href="{WA}" target="_blank" rel="noopener" aria-label="WhatsApp us"><img src="../assets/icons/whatsapp-icon.svg" alt="" width="20" height="20"></a>
      <a class="sn-icon-btn" href="{TEL}" aria-label="Call {TEL_LABEL}">{icon("phone")}</a>
    </div>
  </div>
  <nav class="sn-nav" aria-label="On this page">
    <div class="sn-head"><p class="sn-title">On this page</p><p class="sn-progress" aria-hidden="true"><span data-read-pct>0</span>% read</p></div>
    <ol class="sn-rail" style="--fill:0px">{"".join(items)}</ol>
  </nav>{learn}
</aside>'''

    # ---------- main blocks ----------
    def featured_video(self):
        v = self.c.get("video")
        if not v:
            return ""
        chapters = "".join(f'<li><button type="button" {self.play_attrs(v["key"])}><span>{a}</span>{b}</button></li>' for a, b in v.get("chapters", []))
        side = ""
        if chapters:
            side = f'''
    <div class="mf-side">
      <p class="mf-side-title">Chapters</p>
      <ol class="mf-chapters">{chapters}</ol>
      <div class="mf-cta"><p>{v.get("cta_lead", "Rather not do it yourself?")}</p><a class="btn btn-green" href="#enquire">{self.cta} {ARROW}</a></div>
    </div>'''
        return f'''<section class="m-block m-feature" id="video">
  <div class="m-sec-head"><p class="small-label">Video walkthrough · {v["length"]}</p><h2 class="m-h2">{v["heading"]} <span class="muted">{v["heading_muted"]}</span></h2></div>
  <div class="mf-grid">
    <button class="mf-player" type="button" {self.play_attrs(v["key"])} aria-label="Play: {attr(v["title"])}, {v["length"]}">
      <img src="{IMG}{v["image"]}" alt="{attr(IMG_ALT.get(v["image"], ""))}" loading="eager">
      <span class="mf-play" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M8 5.5v13l11-6.5z"/></svg></span>
      <span class="mf-caption"><span class="mf-kicker">{v.get("kicker", "MMDAI · Tutorial")}</span><strong>{v["title"]}</strong></span>
      <span class="reel-len mf-len">{v["length"]}</span>
    </button>{side}
  </div>
</section>'''

    def utility(self):
        d, s = self.c["documents"], self.c["steps"]
        groups = d["groups"]
        chips = ""
        if len(groups) > 1:
            chips = ('\n  <div class="m-pills m-pills-light" role="radiogroup" aria-label="' + attr(d.get("group_label", "Type")) + '" data-entity-switch>' +
                     "".join(f'<label><input type="radio" name="entity" value="{g["key"]}"{" checked" if n == 0 else ""}><span>{g["label"]}</span></label>' for n, g in enumerate(groups)) +
                     "</div>")
        panels = "".join(f'<ul class="check-list m-doc-list" data-entity="{g["key"]}"{"" if n == 0 else " hidden"}>' + "".join(f"<li>{x}</li>" for x in g["items"]) + "</ul>"
                         for n, g in enumerate(groups))
        foot = f'\n  <p class="m-util-foot">{d["foot"]}</p>' if d.get("foot") else ""
        steps = "".join(f'<li><span class="m-step-n">{n + 1:02d}</span><div><strong>{t}</strong><p>{x}</p></div></li>' for n, (t, x) in enumerate(s["items"]))
        return f'''<section class="m-util"><div class="m-util-grid"><div class="m-util-card m-block" id="need">
  <p class="small-label">{d["label"]}</p>
  <h2 class="m-util-title">{d["title"]}</h2>{chips}
  {panels}{foot}
</div><div class="m-util-card m-block" id="how">
  <p class="small-label">{s["label"]}</p>
  <h2 class="m-util-title">{s["title"]}</h2>
  <ol class="m-steps">{steps}</ol>
</div></div></section>'''

    def included(self):
        inc, plans = self.c["included"], self.c["plans"]
        rows = "".join(f"<div><dt>{t}</dt><dd>{d}</dd></div>" for t, d in inc["rows"])
        nots = "".join(f"<li>{i}</li>" for i in inc.get("not_included", []))
        figs = "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in inc.get("figures", []))
        cards = []
        for p in plans["items"]:
            pick = p.get("recommended")
            items = '<ul class="check-list">' + "".join(f"<li>{i}</li>" for i in p["items"]) + "</ul>"
            cards.append(f'''<article class="package{' is-pick' if pick else ''}">{'<span class="package-badge">Recommended</span>' if pick else ''}
  <h3>{p["name"]}</h3><p class="package-price">{p["price"]} <span>{p.get("suffix", "+ GST")}</span></p>{items}
  <a class="btn {'btn-green' if pick else 'btn-dark'}" href="#enquire" data-package="{attr(p["name"])}">Choose this plan</a></article>''')
        return f'''<section class="m-block" id="included">
  <div class="m-sec-head"><p class="small-label">What you get</p><h2 class="m-h2">{inc["heading"]} <span class="muted">{inc["heading_muted"]}</span></h2></div>
  <div class="m-get-grid">
    <dl class="why-list m-why">{rows}</dl>
    <aside class="m-side"><div class="not-inc"><h3>Not included</h3><ul>{nots}</ul></div><dl class="figures">{figs}</dl></aside>
  </div>
</section>
<section class="m-block" id="plans">
  <div class="m-sec-head"><p class="small-label">Plans and fees</p><h2 class="m-h2">{plans["heading"]} <span class="muted">{plans["heading_muted"]}</span></h2></div>
  <div class="packages">{"".join(cards)}</div>
</section>'''

    def learn(self):
        c = self.c
        reels, arts, v, g = c.get("reels", []), c.get("articles", []), c.get("video"), c.get("guide")
        if not reels and not arts:
            return ""
        steps, n = [], 0
        if reels:
            n += 1
            items = "".join(
                f'<li><button type="button" class="ll-reel" {self.play_attrs(r["key"])}><span class="ll-reel-media"><img src="{IMG}{r["image"]}" alt="" loading="lazy">'
                f'<span class="ll-reel-len">{r["length"]}</span></span><strong>{r["title"]}</strong><span>{r["hook"]}</span></button></li>' for r in reels)
            steps.append(f'''
    <li class="ll-step" id="learn-reels">
      <div class="ll-head"><span class="ll-n">{n}</span><div><p class="ll-time">Under a minute each</p><h3>Short videos on {self.kw}</h3><p>{len(reels)} quick answers to common questions.</p></div></div>
      <ul class="ll-reels">{items}</ul>
    </li>''')
        if v:
            n += 1
            steps.append(f'''
    <li class="ll-step" id="learn-tutorial">
      <div class="ll-head"><span class="ll-n">{n}</span><div><p class="ll-time">{v["length"]}</p><h3>{self.Kw}: full video tutorial</h3><p>{v.get("ladder_text", "")}</p></div></div>
      <button type="button" class="ll-video" {self.play_attrs(v["key"])}>
        <span class="ll-video-media"><img src="{IMG}{v["image"]}" alt="" loading="lazy"><span class="ll-play" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M8 5.5v13l10.5-6.5z"/></svg></span></span>
        <span class="ll-video-body"><strong>{v["title"]}</strong><span>{v["hook"]}</span><span class="ll-link">Play the walkthrough {ARROW}</span></span>
      </button>
    </li>''')
        if arts or g:
            n += 1
            lis = "".join(f'<li><a href="{self.ghref(a)}"><strong>{a["title"]}</strong><span>{a["read_time"]}</span></a></li>' for a in arts)
            guide_card = ""
            if g:
                guide_card = (f'\n        <a class="ll-guide" href="#guide"><span class="ll-guide-n">{len(g["chapters"])}</span><span><strong>The complete {self.c["service"]} guide</strong>'
                              f'<span>Every question, one chapter each. Search it or filter by topic.</span></span>{ARROW}</a>')
            steps.append(f'''
    <li class="ll-step" id="learn-read">
      <div class="ll-head"><span class="ll-n">{n}</span><div><p class="ll-time">5 to 10 minutes each</p><h3>{self.Kw} guides and articles</h3><p>{self.c.get("learn_read_text", "Articles that go further, and the complete guide.")}</p></div></div>
      <div class="ll-read">
        <ul class="ll-articles">{lis}</ul>{guide_card}
      </div>
    </li>''')
        return f'''<section class="m-block m-ladder" id="learn">
  <div class="m-sec-head m-sec-row">
    <div><p class="small-label">Watch and read</p><h2 class="m-h2">{self.Kw} explained. <span class="muted">In short videos, a tutorial and a full guide.</span></h2>
    <p class="ll-intro">Pick by the time you have. Each step goes further than the last.</p></div>
    <a class="m-insta" href="{INSTAGRAM}" target="_blank" rel="noopener"><img src="../assets/icons/instagram-icon-dark.svg" alt="" width="20" height="20">@mmdai.in</a>
  </div>
  <ol class="ll-steps">{"".join(steps)}
  </ol>
</section>'''

    def watch_inline(self, key):
        m = self.media[key]
        return f'''<button class="g-watch" type="button" {self.play_attrs(key)}>
  <span class="g-watch-thumb"><img src="{IMG}{m["image"]}" alt="" loading="lazy"><span class="g-watch-play" aria-hidden="true"><img src="../assets/img/play-icon.png" alt="" width="12" height="12"></span></span>
  <span class="g-watch-text"><span class="g-watch-kind">{m["kind"]} · {m["length"]}</span><strong>{m["title"]}</strong><span>{m["hook"]}</span></span>
</button>'''

    def faqs(self):
        return '<div class="faq">' + "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in self.c["faqs"]) + "</div>"

    def guide(self):
        g = self.c.get("guide")
        faqs = f'''<section class="m-block" id="faqs">
  <div class="m-sec-head"><p class="small-label">FAQs</p><h2 class="m-h2">{self.Kw}: frequently asked questions</h2></div>
  {self.faqs()}
</section>'''
        if not g:
            return faqs
        ch = g["chapters"]
        secs = []
        for n, s in enumerate(ch):
            extra = self.watch_inline(s["watch"]) if s.get("watch") else ""
            is_open = n == 0
            hidden = "" if is_open else ' hidden="until-found"'
            secs.append(f'<section class="g-sec is-acc" id="{s["id"]}" data-topic="{s["topic"]}"><span class="g-num">{n + 1:02d}</span>'
                        f'<h2><button type="button" class="g-acc" aria-expanded="{str(is_open).lower()}" aria-controls="{s["id"]}-body">{s["question"]}<span class="g-acc-ico" aria-hidden="true"></span></button></h2>'
                        f'<div class="g-body" id="{s["id"]}-body"{hidden}>{s["body"]}{extra}</div></section>')
        chips = f'<button type="button" aria-pressed="true" data-topic-filter="all">All <em>{len(ch)}</em></button>' + "".join(
            f'<button type="button" aria-pressed="false" data-topic-filter="{t["key"]}">{t["label"]} <em>{sum(1 for s in ch if s["topic"] == t["key"])}</em></button>'
            for t in g.get("topics", []))
        toc = ('<nav class="toc c-toc" aria-label="On this page"><p class="toc-title">On this page</p><ol>' +
               "".join(f'<li><a href="#{s["id"]}">{s["label"]}</a></li>' for s in ch) + '<li><a href="#faqs">FAQs</a></li></ol></nav>')
        reviewed = f'<p class="reviewed">{g["reviewed"]}</p>' if g.get("reviewed") else ""
        return f'''<section class="m-block c-guide" id="guide">
  <div class="m-sec-head"><p class="small-label">The complete guide</p><h2 class="m-h2">{g["title"]}</h2>
    <p class="m-sec-intro">{g["intro"]}</p>{reviewed}</div>
  <div class="g-tools">
    <label class="g-search">{icon("search")}<span class="visually-hidden">Search the guide</span><input type="search" placeholder="{attr(g.get("search_placeholder", "Search the guide"))}" data-guide-search></label>
    <div class="m-filter" role="group" aria-label="Filter the guide by topic">{chips}</div>
    <div class="g-row"><p class="g-count" aria-live="polite" data-guide-count>Showing all {len(ch)} sections</p><button type="button" class="g-expand" data-guide-expand aria-pressed="false">Open all chapters</button></div>
  </div>
  <details class="c-contents"><summary>Chapters · {len(ch)}</summary>{toc}</details>
  <article class="g-article c-article">{"".join(secs)}
    <div class="g-empty" data-guide-empty hidden><p><strong>Nothing in the guide matches that.</strong> Ask {self.c.get("team", "our team")} instead, it is free.</p><a class="btn btn-dark" href="#enquire">Ask a question</a></div>
  </article>
</section>
{faqs}'''

    # ---------- closing block and form ----------
    def form(self):
        f = self.c["form"]
        biz = ""
        if f.get("business_types"):
            pills = "".join(f'<label><input type="radio" name="business" value="{v}"><span>{t}</span></label>' for v, t in f["business_types"])
            biz = f'\n    <fieldset class="m-q sf-q"><legend>{f.get("business_label", "Your business type")}</legend><div class="m-pills m-pills-light">{pills}</div></fieldset>'
        options = "".join(f"<option{' selected' if n == 0 else ''}>{o}</option>" for n, o in enumerate(f["service_options"]))
        promises = "".join(f"<li>{icon('check')}{p}</li>" for p in f.get("promises", []))
        privacy = ""
        if f.get("privacy"):
            tag = " " + SAMPLE if f.get("privacy_sample") else ""
            privacy = f'\n  <p class="sf-privacy">{icon("lock")}<span>{f["privacy"]}{tag}</span></p>'
        return f'''<form class="svc-form is-steps" data-contact-form data-steps novalidate>
  <div class="sf-head"><p class="svc-form-title">{f["title"]}</p><p class="sf-count" data-step-label>Step 1 of 2</p></div>
  <div class="sf-bar" aria-hidden="true"><span></span></div>
  <div class="sf-step" data-step="1">
    <p class="svc-form-sub">{f["sub"]}</p>
    <div class="field"><label for="f-name">Name</label><input id="f-name" name="name" autocomplete="name" placeholder="Your name" required></div>
    <div class="field"><label for="f-phone">Phone</label><input id="f-phone" name="phone" type="tel" inputmode="tel" autocomplete="tel" placeholder="+91" required></div>
    <button class="btn btn-green svc-submit" type="button" data-step-next>Continue {ARROW}</button>
  </div>
  <div class="sf-step" data-step="2" hidden>{biz}
    <div class="field"><label for="f-email">Email <span class="opt">(optional)</span></label><input id="f-email" name="email" type="email" autocomplete="email" placeholder="you@company.com"></div>
    <div class="field"><label for="f-service">Service</label><div class="select"><select id="f-service" name="service">
      {options}
    </select></div></div>
    <button class="btn btn-green svc-submit" type="submit">{f.get("submit", "Send, and get my call back")} {ARROW}</button>
    <button class="sf-back" type="button" data-step-back>Back</button>
  </div>
  <p class="form-status" role="status" aria-live="polite"></p>
  <ul class="sf-promises">{promises}</ul>{privacy}
  <p class="svc-form-alt">Or <a href="{TEL}">call {TEL_LABEL}</a> · <a href="{WA}" target="_blank" rel="noopener">WhatsApp</a></p>
</form>'''

    def enquire(self):
        e = self.c["enquire"]
        rel = self.c.get("related_services", [])
        related = ""
        if rel:
            related = '<p class="c-rel-title">Often needed next</p><ul class="related">' + "".join(
                f'<li><a href="{r.get("href", "#")}"><strong>{r["title"]}</strong><span>{r["text"]}</span>{ARROW}</a></li>' for r in rel) + "</ul>"
        return f'''<section class="m-block m-end">
  <div class="m-enquire" id="enquire">
    <img class="m-enquire-mark" src="{IMG}mmdai-mission-watermark.webp" alt="" aria-hidden="true">
    <div class="m-enquire-copy">
      <p class="small-label">Ready when you are</p>
      <h2>{e["title"]}</h2>
      <p>{e["text"]}</p>
      {related}
    </div>
    <div data-form-home>{self.form()}</div>
  </div>
</section>'''

    def related_band(self):
        guides, searches = self.c.get("related_guides", []), self.c.get("popular_searches", [])
        if not guides and not searches:
            return ""
        cols = ""
        if guides:
            lis = "".join(f'<li><a href="{self.ghref(x)}"><span>{x["title"]}</span><em>{x.get("meta", "")}</em></a></li>' for x in guides)
            cols += f'\n      <div class="mr-col"><p class="mr-title">Related guides</p><ul class="mr-list">{lis}</ul></div>'
        if searches:
            lis = "".join(f'<li><a href="{self.shref(x)}">{x["title"]}</a></li>' for x in searches)
            cols += f'\n      <div class="mr-col mr-wide"><p class="mr-title">Popular searches</p><ul class="mr-chips">{lis}</ul></div>'
        note = ""
        return f'''<section class="m-related" aria-labelledby="m-related-title">
  <div class="container">
    <h2 class="visually-hidden" id="m-related-title">Guides and searches related to {self.kw}</h2>
    <div class="mr-grid">{cols}
    </div>{note}
  </div>
</section>'''

    def chat(self):
        ch = self.c.get("chat")
        if not ch:
            return ""
        qs = [self.c["faqs"][i] for i in ch.get("faq_questions", [])]
        chips = "".join(f'<li><button type="button" data-chat-q="{i}">{q}</button></li>' for i, (q, a) in enumerate(qs))
        answers = "".join(f'<template data-chat-a="{i}">{a}</template>' for i, (q, a) in enumerate(qs))
        bubble = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 5.5A2.5 2.5 0 0 1 6.5 3h11A2.5 2.5 0 0 1 20 5.5v8a2.5 2.5 0 0 1-2.5 2.5H10l-4.5 4v-4A1.5 1.5 0 0 1 4 14.5z"/></svg>'
        return f'''<button type="button" class="chat-fab" data-chat-open aria-expanded="false" aria-controls="chat-panel">{bubble}<span>{ch["button"]}</span></button>
  <section class="chat-panel" id="chat-panel" role="dialog" aria-labelledby="chat-title" hidden>
    <header class="chat-head">
      <img src="{IMG}favicon-64.png" alt="" width="32" height="32" onerror="this.remove()">
      <div><p class="chat-title" id="chat-title">MMDAI assistant</p><p class="chat-sub">{ch["sub"]}</p></div>
      <button type="button" class="chat-close" data-chat-close aria-label="Close chat">&times;</button>
    </header>
    <div class="chat-log" data-chat-log aria-live="polite">
      <p class="chat-msg is-bot">Hi. Ask me anything about {self.c["service"]}, or pick a question.</p>
      <ul class="chat-chips">{chips}</ul>
    </div>
    <form class="chat-form" data-chat-form>
      <label class="visually-hidden" for="chat-input">Your question</label>
      <input id="chat-input" name="q" autocomplete="off" placeholder="Type your question">
      <button type="submit" aria-label="Send"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12l16-8-6 16-2.5-6.5z"/></svg></button>
    </form>
    <p class="chat-foot">{SAMPLE} Design preview: not connected yet. <a href="{WA}" target="_blank" rel="noopener">WhatsApp a person</a></p>
    {answers}
  </section>'''

    # ---------- whole page ----------
    def render(self):
        player = '''<dialog class="m-player" aria-labelledby="m-player-title">
  <div class="m-player-frame"><p class="m-player-ph">This video is coming soon.<span>The guide on this page covers the same topic.</span></p></div>
  <div class="m-player-bar"><p id="m-player-title"></p><button type="button" class="m-player-close" data-player-close aria-label="Close video">&times;</button></div>
</dialog>'''
        apply = f'''<dialog class="m-apply" aria-labelledby="m-apply-title">
  <div class="m-apply-head"><p id="m-apply-title">{self.c["form"]["title"]}</p><button type="button" class="m-player-close" data-apply-close aria-label="Close">&times;</button></div>
  <div class="m-apply-body" data-apply-slot></div>
</dialog>'''
        bar = (f'<div class="mobile-bar is-v3" aria-label="Quick actions">'
               f'<a class="mb-ico" href="{TEL}" aria-label="Call us">{icon("phone")}</a>'
               f'<a class="mb-ico" href="{WA}" target="_blank" rel="noopener" aria-label="WhatsApp us"><img src="../assets/icons/whatsapp-icon.svg" alt="" width="22" height="22"></a>'
               f'<a href="#enquire" class="is-primary">{self.cta} · {self.fee}</a></div>')
        return self.head() + partial("header-mega.html" if os.path.exists(os.path.join(HERE, "partials", "header-mega.html")) else "header.html") + f'''
  <div class="read-progress" aria-hidden="true"><span></span></div>
  <main id="main">
    {self.hero()}
    {self.jumpbar()}
    <div class="container m-shell">
      {self.sidenav()}
      <div class="m-main">
        {self.featured_video()}
        {self.utility()}
        {self.included()}
        {self.learn()}
        {self.guide()}
        {self.enquire()}
      </div>
    </div>
    {self.related_band()}
  </main>
  {player}
  {apply}
  {bar}
{partial("footer.html")}
  <script src="../js/main.js?v=7" defer></script>
  <script src="../js/service.js{JS_VERSION}" defer></script>
  <script src="../js/nav.js?v=8" defer></script>
</body>
</html>
'''


REQUIRED = ["slug", "service", "category", "seo", "price", "hero", "documents", "steps", "included", "plans", "faqs", "enquire", "form"]


def build(path):
    with open(path, encoding="utf-8") as f:
        c = json.load(f)
    missing = [k for k in REQUIRED if k not in c]
    if missing:
        raise SystemExit(f"{os.path.basename(path)}: missing {', '.join(missing)}")
    for ch in c.get("guide", {}).get("chapters", []):
        if not re.fullmatch(r"[a-z][a-z0-9-]*", ch["id"]):
            raise SystemExit(f'{os.path.basename(path)}: guide chapter id "{ch["id"]}" must start with a letter and use only a-z, 0-9 and -')
        if ch.get("watch") and ch["watch"] not in Page(c).media:
            raise SystemExit(f'{os.path.basename(path)}: guide chapter "{ch["id"]}" points to unknown video "{ch["watch"]}"')
    out = os.path.join(OUT, c.get("output", c["slug"] + ".html"))
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(Page(c).render())
    return os.path.relpath(out, ROOT)


def main(args):
    names = [a if a.endswith(".json") else a + ".json" for a in args] or sorted(
        n for n in os.listdir(CONTENT) if n.endswith(".json") and not n.startswith("_"))
    for n in names:
        print("built", build(os.path.join(CONTENT, n)))


if __name__ == "__main__":
    main(sys.argv[1:])
