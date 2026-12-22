"""The Contact page (contact/index.html).

A short call-back form (topic optional, name, phone) with optional details folded inside it, so one
submission carries everything. The form uses the site's [data-contact-form] handler in js/main.js;
js/contact.js runs the desk board clock, the live ticket and the details toggle.

    python tools/build_contact.py     (run after build_divisions.py, which writes the menu partial)
"""
import loader_bits
import json
import os

from build_company import menu_header, REG
from build_services import ARROW, IMG, ROOT, TEL, TEL_LABEL, WA, partial

OUT = os.path.join(ROOT, "contact")
CSS_V = "?v=7"
with open(os.path.join(ROOT, "content", "divisions.json"), encoding="utf-8") as f:
    DIVS = json.load(f)["divisions"]

EMAIL = "contact@mmdai.in"
ADDRESS = "202, Sulakshana by Maurya Homes<br>Argora-Kathal More Road<br>Ranchi 835303, Jharkhand"
HOURS = "[Monday to Saturday, 10 am to 7 pm]"
REPLY = "[within one working day]"
MAP_Q = "Sulakshana+by+Maurya+Homes,+Argora+Kathal+More+Road,+Ranchi"
MAP_EMBED = f"https://www.google.com/maps?q={MAP_Q}&output=embed"
MAP_LINK = f"https://www.google.com/maps/search/?api=1&query={MAP_Q}"

SVG = {
    "phone": '<path d="M5.5 2.5h2.6l1.3 3.6-1.8 1.2a9 9 0 0 0 5.1 5.1l1.2-1.8 3.6 1.3v2.6a2 2 0 0 1-2 2A13.5 13.5 0 0 1 3.5 4.5a2 2 0 0 1 2-2z"/>',
    "chat": '<path d="M10 2.5a7.5 7.5 0 0 0-6.4 11.4L2.5 17.5l3.7-1a7.5 7.5 0 1 0 3.8-14z"/><path d="M7.2 8.3c.3 1.8 2.6 4 4.4 4.4l.9-1-1.3-.8-.6.5c-.7-.3-1.6-1.2-1.9-1.9l.5-.6-.8-1.3z"/>',
    "mail": '<rect x="2.5" y="4.5" width="15" height="11" rx="2"/><path d="m3 5.5 7 5.5 7-5.5"/>',
    "pin": '<path d="M10 18s6-5.4 6-10a6 6 0 0 0-12 0c0 4.6 6 10 6 10z"/><circle cx="10" cy="8" r="2.2"/>',
    "clock": '<circle cx="10" cy="10" r="7.5"/><path d="M10 6v4.5l3 1.8"/>',
    "check": '<path d="M4 10.5l4 4 8-9"/>',
}


def ext(h):
    return ' target="_blank" rel="noopener"' if h.startswith("http") else ""


def ico(n):
    return f'<svg class="ct-ico" viewBox="0 0 20 20" aria-hidden="true">{SVG[n]}</svg>'


CHANNELS = [  # icon, label, value, href, note
    ("phone", "Call", TEL_LABEL, TEL, HOURS),
    ("chat", "WhatsApp", TEL_LABEL, WA, "Send documents and questions any time"),
    ("mail", "Email", EMAIL, f"mailto:{EMAIL}", f"Reply {REPLY}"),
    ("pin", "Visit", "Argora, Ranchi", MAP_LINK, "Call before you come so the right person is in"),
]
FAQS = [
    ("Is the first call free?", "Yes. We find out what you need and tell you which service fits, or if none does. There is no charge and no obligation."),
    ("Do I need to visit the office?", "No. Most clients never do. Documents can be shared on WhatsApp or email, and calls and video meetings cover the rest."),
    ("Which number do I call for broking or mutual funds?", f"The same one, {TEL_LABEL}. Tell us what it is about and we connect you to the right desk."),
    ("I have a notice with a deadline. Can you help quickly?", "Yes. Say so in the message or on the call, and send the notice on WhatsApp. Urgent notices are looked at first."),
]


def page(title, desc, body, cls):
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{desc}">
  <meta name="robots" content="noindex">
  <link rel="icon" href="../assets/img/favicon-64.png" type="image/png" sizes="64x64">
  <link rel="preload" href="../assets/fonts/geist.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="../css/styles.css?v=25">{loader_bits.HEAD}
  <link rel="stylesheet" href="../css/division.css?v=22">
  <link rel="stylesheet" href="../css/contact.css{CSS_V}">
</head>
<body class="dv ct {cls}">
{loader_bits.BODY}
  <a class="skip-link" href="#main">Skip to content</a>
{menu_header()}
  <main id="main">{body}
  </main>
{partial("footer.html")}
  <script src="../js/main.js?v=6" defer></script>
  <script src="../js/nav.js?v=8" defer></script>
  <script src="../js/contact.js?v=3" defer></script>
</body>
</html>
'''


def crumbs(light=False):
    c = "dv-crumbs container" + (" ct-crumbs-light" if light else "")
    return f'<nav class="{c}" aria-label="Breadcrumb"><a href="../index.html">Home</a><span>/</span><span aria-current="page">Contact</span></nav>'


def office(map_first=False):
    m = f'<div class="ct-map"><iframe src="{MAP_EMBED}" title="MMDAI office on Google Maps" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe></div>'
    card = f'''<div class="ct-office-card">
      <p class="dv-label">Office</p>
      <address>{ADDRESS}</address>
      <p class="ct-line">{ico("clock")}<span>{HOURS}</span></p>
      <p class="ct-line">{ico("phone")}<a href="{TEL}">{TEL_LABEL}</a></p>
      <a class="btn btn-dark" href="{MAP_LINK}" target="_blank" rel="noopener">Get directions {ARROW}</a>
    </div>'''
    return f'<div class="ct-office{" is-overlay" if map_first else ""}">{m}{card}</div>'


def faqs():
    q = "".join(f'<details class="dv-faq"><summary>{a}</summary><p>{b}</p></details>' for a, b in FAQS)
    return f'<section class="dv-section container dv-faqs"><div class="dv-head"><p class="dv-label">Questions</p><h2 class="h2">Before you get in touch.</h2></div><div class="dv-faq-list">{q}</div></section>'


# ---------------------------------------------------------------- request composer with a live ticket
# Office hours drive the open/closed light on the desk board: [placeholder until the owner confirms].
OPEN = {"days": [1, 2, 3, 4, 5, 6], "from": 10, "to": 19}   # Monday=1 ... Sunday=7, 24-hour clock, IST
URGENCY = [("urgent", "Urgent", "A deadline this week"), ("month", "This month", "Needs doing soon"), ("explore", "Exploring", "Just want advice")]
REPLY_BY = [("Call", "phone"), ("WhatsApp", "chat"), ("Email", "mail")]
SLOTS = ["Morning", "Afternoon", "Evening"]


def desk_board():
    rows = "".join(f'<li><span class="ct-desk-n">{n:02d}</span><strong>{d["name"]}</strong><em>{d["tagline"]}</em></li>' for n, d in enumerate(DIVS, 1))
    return f"""<div class="ct-board" data-board data-open='{json.dumps(OPEN)}'>
      <div class="ct-board-top">
        <span class="ct-board-title">MMDAI desks</span>
        <span class="ct-board-clock"><span data-clock>--:--</span> IST, Ranchi</span>
      </div>
      <p class="ct-board-state" data-state><i></i><span>Office hours {HOURS}</span></p>
      <ol class="ct-desks">{rows}</ol>
      <p class="ct-board-foot">Every request is read by a person and routed to one desk.</p>
    </div>"""


def composer():
    """Short form first (topic chips optional, name, phone). The extra details are offered only after sending."""
    topics = "".join(f'<label class="ct-chip"><input type="radio" name="service" value="{d["name"]}" data-div="{d["slug"]}"><span>{d["name"]}</span></label>' for d in DIVS)
    topics += '<label class="ct-chip"><input type="radio" name="service" value="Not sure yet" data-div="any" checked><span>Not sure yet</span></label>'
    needs = ""
    for d in DIVS:
        chips = "".join(f'<label class="ct-chip"><input type="radio" name="need" value="{t}"><span>{t}</span></label>' for t, _ in d["needs"][:6])
        needs += f'<div class="ct-needs" data-needs="{d["slug"]}" hidden>{chips}</div>'
    needs += '<div class="ct-needs is-always"><label class="ct-chip"><input type="radio" name="need" value="Something else"><span>Something else</span></label></div>'
    urg = "".join(f'<label class="ct-seg"><input type="radio" name="urgency" value="{v}" data-label="{t}"><span><strong>{t}</strong><em>{e}</em></span></label>' for v, t, e in URGENCY)
    rep = "".join(f'<label class="ct-seg is-ico"><input type="radio" name="reply" value="{t}"><span>{ico(c)}<strong>{t}</strong></span></label>' for t, c in REPLY_BY)
    slot = "".join(f'<label class="ct-chip"><input type="radio" name="slot" value="{t}"><span>{t}</span></label>' for t in SLOTS)
    return f"""<form class="ct-composer" data-contact-form data-composer novalidate>
      <div class="ct-quick" data-quick>
        <div class="ct-quick-head"><p class="ct-form-title">Get a call back</p><span class="ct-time">{ico("clock")}Takes 20 seconds</span></div>
        <fieldset class="ct-pick"><legend>What is it about? <span class="opt">(optional)</span></legend><div class="ct-chiprow">{topics}</div></fieldset>
        <div class="ct-row">
          <div class="field"><label for="b-name">Name</label><input id="b-name" name="name" autocomplete="name" placeholder="Your name" required></div>
          <div class="field"><label for="b-phone">Phone</label><input id="b-phone" name="phone" type="tel" inputmode="tel" autocomplete="tel" placeholder="+91" required></div>
        </div>
        <button class="ct-more-toggle" type="button" data-more-open aria-expanded="false" aria-controls="ct-more-body"><span class="ct-plus" aria-hidden="true"></span><span><strong>Add details for a faster call</strong><em>Optional: what you need, how soon, how to reply</em></span></button>
        <div class="ct-more-body" id="ct-more-body" data-more-body hidden>
          <p class="ct-mini">What do you need?</p><p class="ct-hint" data-need-hint>Pick a topic above to see common requests.</p>{needs}
          <p class="ct-mini">How soon?</p><div class="ct-segs">{urg}</div>
          <p class="ct-mini">Reply by</p><div class="ct-segs">{rep}</div>
          <p class="ct-mini">Best time</p><div class="ct-chiprow">{slot}</div>
          <div class="field"><label for="b-email">Email <span class="opt">(optional)</span></label><input id="b-email" name="email" type="email" autocomplete="email" placeholder="you@company.com"></div>
          <div class="field"><label for="b-msg">Anything else <span class="opt">(optional)</span></label><textarea id="b-msg" name="message" rows="3" placeholder="A deadline, a notice number, a quantity"></textarea></div>
        </div>
        <button class="btn btn-green ct-submit" type="submit">Get my call back {ARROW}</button>
        <p class="ct-privacy">The first call is free. We use your number only to call you back. <a href="../legal/privacy-policy.html">Privacy policy</a></p>
      </div>
      <p class="form-status" role="status" aria-live="polite"></p>
      <div class="ct-done" data-done hidden><p class="ct-form-title">Request received.</p><p>Keep the request number on the ticket. If you call or WhatsApp us, quote it and we will find your request straight away.</p><a class="btn btn-dark" href="{WA}" target="_blank" rel="noopener">Send documents on WhatsApp {ARROW}</a></div>
    </form>"""


def ticket():
    rows = [("Topic", "service"), ("Name", "name"), ("Phone", "phone"), ("Need", "need"), ("Timing", "urgency"), ("Reply by", "reply")]
    li = "".join(f'<div><dt>{k}</dt><dd data-t="{v}">&mdash;</dd></div>' for k, v in rows)
    return f"""<aside class="ct-ticket" data-ticket aria-label="Your request summary">
      <div class="ct-ticket-head"><span class="ct-ticket-logo"><img src="{IMG}mmdai-footer-mark.png" alt="" width="28" height="23"><img src="{IMG}mmdai-footer-wordmark.png" alt="MMDAI" width="85" height="18"></span><span>Request <b data-ref>MMD-0000</b></span></div>
      <p class="ct-ticket-route">Routed to <strong data-t-route>the right desk</strong></p>
      <dl class="ct-ticket-rows">{li}</dl>
      <div class="ct-ticket-cut" aria-hidden="true"></div>
      <div class="ct-ticket-foot"><span class="ct-barcode" aria-hidden="true"></span><span>First call free<br>Fee in writing before work</span></div>
      <span class="ct-stamp" aria-hidden="true">Received</span>
    </aside>"""


def reg_ticker():
    items = "".join(f'<span><em>{k}</em>{v}</span>' for k, v in REG if k != "Registered office")
    dup = items.replace("<span>", '<span aria-hidden="true">')
    return f'<div class="ct-ticker" aria-label="Company registration details"><div class="ct-ticker-track">{items}{dup}</div></div>'


def contact_page():
    other = "".join(f'<a class="ct-way" href="{h}"{ext(h)}>{ico(i)}<span><em>{l}</em><strong>{v}</strong></span><span class="ct-way-go">{ARROW}</span></a>' for i, l, v, h, n in CHANNELS)
    return f"""
  <section class="ct-b2-hero">
    <div class="container">
      {crumbs().replace("dv-crumbs container", "dv-crumbs")}
      <div class="ct-b2-grid">
        <div>
          <p class="dv-label">Contact</p>
          <h1>Tell us once. <span>We route it to the right desk.</span></h1>
          <p class="dv-lead">Your name and number is all it takes. Six desks, one team in Ranchi, clients across India.</p>
          <a class="btn btn-green" href="#compose">Get a call back {ARROW}</a>
        </div>
        {desk_board()}
      </div>
    </div>
  </section>
  <section class="container ct-compose" id="compose">
    {composer()}
    {ticket()}
  </section>
  <section class="dv-section container">
    <div class="dv-head"><p class="dv-label">Prefer to talk</p><h2 class="h2">Skip the form.</h2></div>
    <div class="ct-ways">{other}</div>
  </section>
  {reg_ticker()}
  <section class="dv-section container">{office(map_first=True)}</section>
  {faqs()}"""


def main():
    os.makedirs(OUT, exist_ok=True)
    title = "Contact MMDAI: Call, WhatsApp or Visit Us in Ranchi | MMDAI"
    desc = f"Contact MMDAI for tax, company, investing, broking, software and coal services. Call {TEL_LABEL}, WhatsApp or email {EMAIL}. Office in Ranchi; clients across India."
    with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write(page(title, desc, contact_page(), "ct-page"))
    print("built contact/index.html")


if __name__ == "__main__":
    main()
