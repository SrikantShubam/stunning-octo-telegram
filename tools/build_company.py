"""The About page (about/index.html), design C.

One page holds the story, leadership, team, values, how we work, partners and company facts,
built from the landing page's look.

    python tools/build_company.py     (run after build_divisions.py, which writes the menu partial)
"""
import loader_bits
import json
import os
import re

from build_services import ARROW, IMG, ROOT, TEL, TEL_LABEL, WA, partial

OUT = os.path.join(ROOT, "about")
CSS_V = "?v=11"
with open(os.path.join(ROOT, "content", "divisions.json"), encoding="utf-8") as f:
    DIVS = json.load(f)["divisions"]
SVC_COUNT = len([n for n in os.listdir(os.path.join(ROOT, "content", "services")) if n.endswith(".json") and not n.startswith("_")])

FACTS = [("Incorporated", "2024", "Ranchi, Jharkhand"), ("Divisions", "6", "One team, one point of contact"),
         ("Services", str(SVC_COUNT), "Each with a fixed scope"), ("People", "16", "Across six divisions, in Ranchi")]
REG = [("Company", "MMD Anaalytics India Private Limited"), ("CIN", "U19209JH2024PTC023313"), ("GSTIN", "20AASCM5515H1ZI"),
       ("NSE authorised person", "AP3054006333, through Bajaj Broking"), ("Mutual fund distribution", "AMFI ARN-163403, EUIN E667896"),
       ("Registered office", "202, Sulakshana by Maurya Homes, Argora-Kathal More Road, Ranchi 835303")]
LEADERS = [
    ("[Founder name]", "Founder and Director", "Leads the company and the taxation and business consulting desks.", ["[Qualification]", "[Years] in practice"], "contact-portrait.webp"),
    ("[Name]", "Head, Taxation", "Reviews every return and notice reply before it is filed.", ["[CA, ICAI no.]"], "divisions/taxation.webp"),
    ("[Name]", "Head, Financial Services and Broking", "Runs mutual fund distribution and the Bajaj Broking desk.", ["[NISM certification]", "[ARN]"], "divisions/financial-services.webp"),
    ("[Name]", "Head, Software and Web", "Scopes and delivers websites, apps and integrations.", ["[Experience]"], "divisions/software-and-web.webp"),
]
VALUES = [
    ("Integrity", "We tell you when a service is not right for you, even if it means less work for us.", "A free first call, with no pressure to buy."),
    ("Transparency", "The scope, what we need from you and the full fee are in writing before we start.", "Fixed fees on every service page."),
    ("Compliance", "Every filing, account and contract follows the rules that apply to it, and we show you which ones.", "Nothing is filed without your approval."),
    ("Customer focus", "One person owns your work and keeps you updated until it is done.", "Reminders before the next due date."),
]
STEPS = [
    ("Enquiry", "Call, WhatsApp or the form. We ask a few questions about what you need."),
    ("Scope", "We confirm which service fits and what is included."),
    ("Proposal", "The fee, timeline and documents needed, in writing."),
    ("Documents", "You share them by WhatsApp or email. We check them first."),
    ("Delivery", "We do the work. You review and approve before anything is filed or sent."),
    ("Ongoing support", "Reminders, renewals and answers when questions come up."),
]
PARTNERS = [
    ("Bajaj Broking", "Stock broker", "MMDAI is an authorised partner of Bajaj Broking (Bajaj Financial Securities Ltd, SEBI INZ000218931) since April 2025, NSE AP3054006333, for the cash and F&O segments. Bajaj Broking opens your accounts, holds your funds and securities and executes your trades. MMDAI does neither."),
    ("Mutual fund houses", "AMFI-registered distributor", "MMDAI is an AMFI-registered mutual fund distributor, ARN-163403 (EUIN E667896). We are paid by the fund house as a distributor and do not give investment advice."),
    ("[Other affiliation]", "[Relationship]", "[Add each verifiable affiliation, described precisely: who does what, and what MMDAI is and is not responsible for.]"),
]
# 16 people: placeholders until the owner sends names, roles, bios and photos.
# img None shows a "photo coming" avatar. Leaders (lead=True) get the leadership section with a quote.
def _p(name, role, div, lead=False, img=None, bio="", creds=(), quote="", linkedin="#"):
    return {"name": name, "role": role, "div": div, "lead": lead, "img": img, "creds": list(creds), "quote": quote,
            "bio": bio or f"[Two or three lines on what {name if name != '[Name]' else 'this person'} handles for clients, and their background.]",
            "linkedin": linkedin, "email": "contact@mmdai.in"}


TEAM = [
    _p("Nilesh Purayar", "Co-founder, Managing Director and Chief Financial Officer", "leadership", True, "https://mmdai.in/images/team/nilesh-purayar.webp",
       "ACCA-qualified finance professional with more than 8 years of experience.", ["ACCA", "NISM Series V-A", "NISM Series VIII"],
       "[A line in Nilesh's own words about how he works with clients.]", "https://www.linkedin.com/in/nilu7662/"),
    _p("Sanket Aryan", "Co-founder and Chief Executive Officer", "leadership", True, "https://mmdai.in/images/team/sanket-aryan.webp",
       "Business leader with over 6 years of experience across multinational corporations.", ["6+ years in business leadership"],
       "[A line in Sanket's own words about why MMDAI started.]", "https://www.linkedin.com/in/sanket-aryan-911040196/"),
    _p("[Name]", "Head, Taxation", "taxation"),
    _p("[Name]", "Head, Business Consulting", "business-consulting"),
    _p("[Name]", "Head, Financial Services and Broking", "financial-services"),
    _p("[Name]", "Head, Software and Web", "software-web"),
    _p("[Name]", "Head, Coal Trading", "coal-trading"),
    _p("[Name]", "Tax associate", "taxation"),
    _p("[Name]", "GST executive", "taxation"),
    _p("[Name]", "Accounts and compliance executive", "business-consulting"),
    _p("[Name]", "Company secretarial associate", "business-consulting"),
    _p("[Name]", "Relationship manager", "financial-services"),
    _p("[Name]", "Broking operations", "financial-services"),
    _p("[Name]", "Full-stack developer", "software-web"),
    _p("[Name]", "UI designer", "software-web"),
    _p("[Name]", "Logistics coordinator", "coal-trading"),
]
DIV_NAMES = {"leadership": "MMDAI", "taxation": "Taxation", "business-consulting": "Business Consulting",
             "financial-services": "Financial Services and Broking", "software-web": "Software and Web", "coal-trading": "Coal Trading"}
TEAM_FILTERS = [("all", "Everyone")] + [(k, v) for k, v in DIV_NAMES.items() if k != "leadership"]
AVATAR = '<svg viewBox="0 0 80 80" aria-hidden="true"><circle cx="40" cy="30" r="14"/><path d="M12 76c2-16 14-24 28-24s26 8 28 24z"/></svg>'

MISSION = "To become a trusted financial, trading and technology services partner delivering value-driven solutions to individuals and businesses across India."
VISION = "One team that a family or business anywhere in India can call for tax, company, investment, technology and supply needs, and trust to get it right."


def menu_header():
    """The mega-menu header, with its links pointed from /about/ to /services/."""
    h = partial("header-mega.html")
    return re.sub(r'href="(?!\.\./|https?:|#|mailto:|tel:)([^"]+)"', r'href="../services/\1"', h)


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
  <link rel="stylesheet" href="../css/styles.css?v=24">{loader_bits.HEAD}
  <link rel="stylesheet" href="../css/division.css?v=22">
  <link rel="stylesheet" href="../css/company.css{CSS_V}">
</head>
<body class="dv co {cls}">
{loader_bits.BODY}
  <a class="skip-link" href="#main">Skip to content</a>
{menu_header()}
  <main id="main">{body}
  </main>
{partial("footer.html")}
  <script src="../js/main.js?v=5" defer></script>
  <script src="../js/nav.js?v=8" defer></script>
{profile_dialog()}
  {TEAM_JS}
</body>
</html>
'''


def crumbs():
    return '<nav class="dv-crumbs container" aria-label="Breadcrumb"><a href="../index.html">Home</a><span>/</span><span aria-current="page">About MMDAI</span></nav>'


def head(label, h2, sub="", extra=""):
    sub = f" <span>{sub}</span>" if sub else ""
    return f'<div class="dv-head{" dv-head-row" if extra else ""}"><div><p class="dv-label">{label}</p><h2>{h2}{sub}</h2></div>{extra}</div>'


def initials(name):
    return "".join(w[0] for w in re.sub(r"[\[\]]", "", name).split()[:2]).upper() or "?"


# ---------------------------------------------------------------- shared components
def divisions_bento():
    tiles = ""
    for i, d in enumerate(DIVS):
        n = sum(1 for g in d["groups"] for _ in g["services"])
        tiles += f'''<li class="co-bento-item{" is-wide" if i in (0, 5) else ""}"><a href="../services/{d["slug"]}.html">
          <img src="{IMG}{d["image"]}" alt="" loading="lazy"><span class="co-bento-copy"><em>{n} services</em><strong>{d["name"]}</strong><span>{d["tagline"]}</span></span><span class="co-bento-go">{ARROW}</span></a></li>'''
    return f'<ul class="co-bento">{tiles}</ul>'




def src(img):
    return img if img.startswith("http") else IMG + img


def pic(p):
    return f'<img src="{src(p["img"])}" alt="" loading="lazy">' if p["img"] else f'<span class="co-avatar">{AVATAR}</span>'


def leadership(dark=False):
    """The six leaders, each with a quote. Cards open the profile pop-up."""
    cards = ""
    for i, p in enumerate(t for t in TEAM if t["lead"]):
        idx = TEAM.index(p)
        chips = "".join(f"<li>{c}</li>" for c in p["creds"])
        cards += f'''<li class="co-lead is-first"><button type="button" class="co-lead-btn" data-profile="{idx}" aria-haspopup="dialog">
          <span class="co-lead-img">{pic(p)}</span>
          <span class="co-lead-copy"><em class="dv-label">{p["role"]}</em><strong>{p["name"]}</strong>
          <q>{p["quote"]}</q><ul class="co-chips{" is-dark" if dark else ""}">{chips}</ul><span class="co-lead-more">View profile {ARROW}</span></span></button></li>'''
    return f'<ul class="co-leads{" is-dark" if dark else ""}">{cards}</ul>'


def team_grid(dark=False):
    """The rest of the team, filterable by division. Cards open the profile pop-up."""
    chips = "".join(f'<button type="button" class="co-tf{" is-on" if k == "all" else ""}" data-team-filter="{k}" aria-pressed="{"true" if k == "all" else "false"}">{t}</button>' for k, t in TEAM_FILTERS)
    cards = "".join(f'''<li class="co-person" data-team="{p["div"]}"><button type="button" class="co-person-btn" data-profile="{i}" aria-haspopup="dialog">
          <span class="co-person-img">{pic(p)}</span><strong>{p["name"]}</strong><em>{p["role"]}</em><span class="co-person-div">{DIV_NAMES[p["div"]]}</span></button></li>'''
                    for i, p in enumerate(TEAM) if not p["lead"])
    return (f'<div class="co-team{" is-dark" if dark else ""}" data-team-box><div class="co-tfs" role="toolbar" aria-label="Filter the team">{chips}</div>'
            f'<ul class="co-people">{cards}</ul><p class="co-team-note">Click anyone to see their profile. Photos are added as each person approves them.</p></div>')


def profile_dialog():
    data = json.dumps([{**p, "img": src(p["img"]) if p["img"] else "", "divname": DIV_NAMES[p["div"]]} for p in TEAM], ensure_ascii=False)
    return f'''
  <dialog class="co-dialog" id="co-profile" aria-labelledby="co-profile-name">
    <div class="co-dialog-inner">
      <button type="button" class="co-dialog-x" data-profile-close aria-label="Close profile">×</button>
      <div class="co-dialog-img" data-p-img></div>
      <div class="co-dialog-copy">
        <p class="dv-label" data-p-div></p>
        <h2 id="co-profile-name" data-p-name></h2>
        <p class="co-dialog-role" data-p-role></p>
        <blockquote class="co-dialog-quote" data-p-quote></blockquote>
        <p class="co-dialog-bio" data-p-bio></p>
        <ul class="co-chips" data-p-creds></ul>
        <div class="co-dialog-links">
          <a class="btn btn-dark" data-p-linkedin href="https://www.linkedin.com/company/mmd-anaalytics-india-private-limited/" target="_blank" rel="noopener"><img src="../assets/icons/linkedin-icon.svg" alt="" width="18" height="18" class="co-in-ico">LinkedIn</a>
          <a class="btn dv-btn-ghost" data-p-email href="mailto:contact@mmdai.in">Email</a>
        </div>
        <nav class="co-dialog-nav"><button type="button" data-profile-step="-1">{ARROW} Previous</button><button type="button" data-profile-step="1">Next {ARROW}</button></nav>
      </div>
    </div>
  </dialog>
  <script type="application/json" id="co-team-data">{data}</script>'''


TEAM_JS = """<script>
(function () {
  var data = JSON.parse(document.getElementById('co-team-data').textContent);
  var dlg = document.getElementById('co-profile'), cur = 0, opener = null;
  function q(s) { return dlg.querySelector(s); }
  function show(i) {
    cur = (i + data.length) % data.length; var p = data[cur];
    q('[data-p-img]').innerHTML = p.img ? '<img src="' + p.img + '" alt="">' : document.querySelector('.co-avatar').outerHTML;
    q('[data-p-div]').textContent = p.divname;
    q('[data-p-name]').textContent = p.name;
    q('[data-p-role]').textContent = p.role;
    q('[data-p-quote]').textContent = p.quote ? '\\u201c' + p.quote + '\\u201d' : '';
    q('[data-p-quote]').hidden = !p.quote;
    q('[data-p-bio]').textContent = p.bio;
    q('[data-p-creds]').innerHTML = p.creds.map(function (c) { return '<li>' + c + '</li>'; }).join('');
    q('[data-p-linkedin]').href = p.linkedin;
    q('[data-p-linkedin]').hidden = !p.linkedin || p.linkedin === '#';
    q('[data-p-email]').href = 'mailto:' + p.email;
  }
  document.addEventListener('click', function (e) {
    var b = e.target.closest('[data-profile]');
    if (b) { opener = b; show(+b.getAttribute('data-profile')); dlg.showModal(); return; }
    if (e.target.closest('[data-profile-close]') || e.target === dlg) dlg.close();
    var s = e.target.closest('[data-profile-step]'); if (s) show(cur + +s.getAttribute('data-profile-step'));
    var f = e.target.closest('[data-team-filter]');
    if (f) {
      var box = f.closest('[data-team-box]'), k = f.getAttribute('data-team-filter');
      box.querySelectorAll('[data-team-filter]').forEach(function (x) { x.classList.toggle('is-on', x === f); x.setAttribute('aria-pressed', x === f); });
      box.querySelectorAll('[data-team]').forEach(function (p) { p.hidden = k !== 'all' && p.getAttribute('data-team') !== k; });
    }
  });
  dlg.addEventListener('keydown', function (e) { if (e.key === 'ArrowRight') show(cur + 1); if (e.key === 'ArrowLeft') show(cur - 1); });
  dlg.addEventListener('close', function () { if (opener) opener.focus(); });
})();
</script>"""


def stepper(vertical=False):
    lis = "".join(f'<li><span class="co-step-n">{i:02d}</span><strong>{t}</strong><p>{p}</p></li>' for i, (t, p) in enumerate(STEPS, 1))
    return f'<ol class="co-steps{" is-vertical" if vertical else ""}">{lis}</ol>'




def partner_cards(dark=False):
    cards = "".join(f'''<li class="co-partner"><span class="co-partner-logo">{initials(n)}</span><p class="dv-label">{r}</p><h3>{n}</h3><p>{t}</p></li>''' for n, r, t in PARTNERS)
    return f'<ul class="co-partners{" is-dark" if dark else ""}">{cards}</ul>'


def fact_sheet(glass=False):
    rows = "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in REG)
    return f'<dl class="co-facts{" is-glass" if glass else ""}">{rows}</dl>'


def values_list():
    lis = "".join(f'<li><span class="co-val-n">{i:02d}</span><div><h3>{t}</h3><p>{p}</p><em>{proof}</em></div></li>' for i, (t, p, proof) in enumerate(VALUES, 1))
    return f'<ol class="co-values">{lis}</ol>'


def values_cards():
    icons = ["⚖", "◎", "✓", "♥"]
    lis = "".join(f'<li><span class="co-vcard-ico" aria-hidden="true">{icons[i]}</span><h3>{t}</h3><p>{p}</p><em>{proof}</em></li>' for i, (t, p, proof) in enumerate(VALUES))
    return f'<ul class="co-vcards">{lis}</ul>'


def cta(dark=True):
    return f'''<section class="dv-cta-wrap container">
    <div class="dv-cta">
      <img class="dv-cta-mark" src="{IMG}mmdai-mission-watermark.webp" alt="" aria-hidden="true">
      <div><p class="dv-label">Work with us</p><h2>Tell us what you need. We call you back within one working day.</h2></div>
      <div class="dv-cta-actions">
        <a class="btn btn-green" href="../contact/index.html">Book a free consultation {ARROW}</a>
        <a class="dv-icon-btn" href="{WA}" target="_blank" rel="noopener" aria-label="WhatsApp us"><img src="../assets/icons/whatsapp-icon.svg" alt="" width="22" height="22"></a>
        <a class="dv-icon-btn" href="{TEL}" aria-label="Call {TEL_LABEL}"><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M6.6 2.8 8.4 6a1 1 0 0 1-.2 1.2L7 8.4a10.6 10.6 0 0 0 4.6 4.6l1.2-1.2a1 1 0 0 1 1.2-.2l3.2 1.8a1 1 0 0 1 .5 1.1l-.6 2.3a1.5 1.5 0 0 1-1.6 1.1C9 17.4 2.6 11 2.1 4.5A1.5 1.5 0 0 1 3.2 2.9l2.3-.6a1 1 0 0 1 1.1.5Z"/></svg></a>
      </div>
    </div>
  </section>'''




# ---------------------------------------------------------------- the About page
def about_page():
    glance = "".join(f"<div><dt>{k}</dt><dd><strong>{v}</strong> {s}</dd></div>" for k, v, s in FACTS)
    tabs = "".join(f'<a href="#{i}">{t}</a>' for i, t in [("overview", "Overview"), ("leadership", "Leadership"), ("team", "Team"), ("values", "Values"), ("how-we-work", "How we work"), ("partners", "Partners"), ("details", "Company details")])
    faqs = [("Is MMDAI a CA firm?", "MMDAI is a private limited company. Tax filings are reviewed by [a qualified chartered accountant, ICAI no.]. Audits are signed by an independent auditor."),
            ("Do you only work with clients in Jharkhand?", "No. Most work is done online, so we serve clients across India. Our office is in Ranchi if you want to meet."),
            ("How is MMDAI related to Bajaj Broking?", "MMDAI is an authorised person of Bajaj Broking. Accounts are opened with Bajaj Broking, which holds your money and shares."),
            ("How do you charge?", "Each service has a fixed fee on its page. You get the scope and fee in writing before we start.")]
    faq = "".join(f'<details class="dv-faq"><summary>{q}</summary><p>{a}</p></details>' for q, a in faqs)
    return f'''
  {crumbs()}
  <section class="container co-c-hero" id="overview">
    <div class="co-c-copy">
      <p class="dv-label">About MMDAI</p>
      <h1>We help India file, invest, build <span>and grow.</span></h1>
      <p class="dv-lead">Founded in 2024 by Nilesh Purayar and Sanket Aryan. Six divisions, from taxation and company registration to investing, broking, software and coal supply. Clients across India; office in Ranchi.</p>
      <div class="dv-actions"><a class="btn btn-dark" href="../services/index.html">See all services {ARROW}</a><a class="btn dv-btn-ghost" href="#team">Meet the team</a></div>
    </div>
    <div class="co-collage" aria-hidden="true"><img src="{IMG}divisions/taxation.webp" alt=""><img src="{IMG}divisions/software-and-web.webp" alt=""><img src="{IMG}divisions/coal-trading.webp" alt=""><span class="co-collage-badge"><strong>2024</strong>Incorporated in Ranchi</span></div>
  </section>
  <nav class="co-tabs" aria-label="On this page"><div class="container">{tabs}</div></nav>
  <section class="dv-section container co-split">
    <div><p class="dv-label">At a glance</p><h2 class="h3">MMDAI in four lines.</h2></div>
    <dl class="co-glance">{glance}</dl>
  </section>
  <section class="dv-section container" id="leadership">{head("Leadership", "Our founders.", "In their own words.")}{leadership()}</section>
  <section class="dv-section container" id="team">{head("Our team", "The team of 16.", "Click anyone to see their profile.")}{team_grid()}</section>
  <section class="dv-section container" id="values">{head("Our values", "Four values.", "Each with a promise you can check.")}{values_cards()}</section>
  <section class="dv-section container" id="how-we-work">{head("How we work", "Six steps, every service.")}{stepper()}</section>
  <section class="dv-section container" id="partners">{head("Partners", "Who we work with.")}{partner_cards()}</section>
  <section class="dv-section container co-split co-facts-wrap" id="details">
    <div><p class="dv-label">Company details</p><h2 class="h3">On the record.</h2></div>{fact_sheet()}
  </section>
  <section class="dv-section container dv-faqs">{head("Questions", "About MMDAI.")}<div class="dv-faq-list">{faq}</div></section>
  {cta()}'''


def main():
    os.makedirs(OUT, exist_ok=True)
    title, desc = "About MMDAI: Tax, Company, Investing, Software, Coal | MMDAI", "MMDAI is a Ranchi company serving clients across India in six divisions: taxation, business consulting, financial services, broking, software and coal."
    with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write(page(title, desc, about_page(), "co-c"))
    print("built about/index.html")


if __name__ == "__main__":
    main()
