"""Utility pages: thank-you/index.html and the site-wide 404.html.

404.html is served by the host for any missing address, at any depth, so its links are written from
the site root ("/services/...") instead of relative ("../services/..."). It only looks right when
served from a web server, not opened as a file.

    python tools/build_misc.py     (run after build_divisions.py, which writes the menu partial)
"""
import loader_bits
import json
import os

from build_company import menu_header
from build_services import ARROW, ROOT, TEL, TEL_LABEL, WA, partial

CSS_V = "?v=1"
REPLY = "[within one working day]"
with open(os.path.join(ROOT, "content", "divisions.json"), encoding="utf-8") as f:
    DIVS = json.load(f)["divisions"]

POPULAR = [("GST registration", "services/gst-registration-improved.html"),
           ("Income tax return filing", "services/income-tax-return-filing.html"),
           ("Company registration", "services/private-limited-company-registration.html"),
           ("Demat account opening", "services/demat-account-opening.html"),
           ("All services", "services/index.html"),
           ("Guides", "guides/index.html")]


def page(title, body, desc, root=False):
    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{desc}">
  <meta name="robots" content="noindex">
  <link rel="icon" href="../assets/img/favicon-64.png" type="image/png" sizes="64x64">
  <link rel="preload" href="../assets/fonts/geist.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="../css/styles.css?v=23">{loader_bits.HEAD}
  <link rel="stylesheet" href="../css/division.css?v=21">
  <link rel="stylesheet" href="../css/misc.css{CSS_V}">
</head>
<body class="dv ms">
{loader_bits.BODY}
  <a class="skip-link" href="#main">Skip to content</a>
{menu_header()}
  <main id="main">{body}
  </main>
{partial("footer.html")}
  <script src="../js/main.js?v=5" defer></script>
  <script src="../js/nav.js?v=6" defer></script>
</body>
</html>
'''
    if root:   # every "../x" becomes "/x" so the page works at any depth
        html = html.replace('"../', '"/')
    return html


def thank_you():
    steps = [("We read your request", "A person, not a bot, reads it and passes it to the right team."),
             ("We call you back", f"Someone from that team calls you {REPLY}, on the number you gave."),
             ("You decide", "We explain what needs doing, how long it takes and what it costs. No obligation.")]
    st = "".join(f'<li><span>{n:02d}</span><div><strong>{t}</strong><p>{s}</p></div></li>' for n, (t, s) in enumerate(steps, 1))
    return f'''
  <section class="container ms-hero">
    <span class="ms-tick" aria-hidden="true"><svg viewBox="0 0 20 20"><path d="M4 10.5l4 4 8-9"/></svg></span>
    <h1>Thank you. We have your request.</h1>
    <p class="dv-lead">The right team will call you {REPLY}. Keep your phone close, and check WhatsApp too.</p>
  </section>
  <section class="container ms-grid">
    <div><p class="dv-label">What happens next</p><ol class="ms-steps">{st}</ol></div>
    <aside class="ms-card">
      <p class="dv-label">Want to speed it up?</p>
      <p>Send your documents or notice on WhatsApp now, so we can look before we call.</p>
      <a class="btn btn-green" href="{WA}" target="_blank" rel="noopener">Send on WhatsApp {ARROW}</a>
      <p class="ms-card-foot">In a hurry? Call <a href="{TEL}">{TEL_LABEL}</a></p>
    </aside>
  </section>
  <section class="container ms-links"><p class="dv-label">While you wait</p><div>
    <a href="../guides/index.html">Read our guides {ARROW}</a><a href="../services/index.html">See all services {ARROW}</a><a href="../index.html">Back to home {ARROW}</a>
  </div></section>'''


def not_found():
    pop = "".join(f'<li><a href="../{h}">{t} {ARROW}</a></li>' for t, h in POPULAR)
    divs = "".join(f'<li><a href="../services/{d["slug"]}.html"><strong>{d["name"]}</strong><span>{d["tagline"]}</span></a></li>' for d in DIVS)
    return f'''
  <section class="container ms-hero ms-404">
    <p class="ms-code" aria-hidden="true">404</p>
    <h1>This page has moved or never existed.</h1>
    <p class="dv-lead">The link may be old or mistyped. These will get you where you were going.</p>
    <div class="dv-actions"><a class="btn btn-dark" href="../index.html">Go to home {ARROW}</a><a class="btn dv-btn-ghost" href="../contact/index.html">Ask us instead</a></div>
  </section>
  <section class="container ms-grid ms-grid-404">
    <div><p class="dv-label">Popular</p><ul class="ms-pop">{pop}</ul></div>
    <div><p class="dv-label">Our divisions</p><ul class="ms-divs">{divs}</ul></div>
  </section>'''


def main():
    os.makedirs(os.path.join(ROOT, "thank-you"), exist_ok=True)
    with open(os.path.join(ROOT, "thank-you", "index.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write(page("Thank you | MMDAI", thank_you(), "Your request has reached MMDAI. Here is what happens next."))
    print("wrote thank-you/index.html")
    with open(os.path.join(ROOT, "404.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write(page("Page not found | MMDAI", not_found(), "This page could not be found.", root=True))
    print("wrote 404.html")


if __name__ == "__main__":
    main()
