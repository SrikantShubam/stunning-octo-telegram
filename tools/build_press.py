"""Company news: press/index.html and one page per announcement at press/<slug>.html.

Each announcement is a JSON file in content/press/: title, date, place, summary, html, an optional
image {src, alt, caption} (leave src empty for a text-only page) and an optional cta. Only real
events; dates the owner has not confirmed stay in [brackets]. Guides live in guides/ (build_guides.py).

    python tools/build_press.py     (run after build_divisions.py, which writes the menu partial)
"""
import glob
import html as H
import loader_bits
import json
import os

from build_company import menu_header
from build_services import ARROW, IMG, ROOT, partial

OUT = os.path.join(ROOT, "press")
CSS_V = "?v=4"
ABOUT = ("MMDAI (MMD Anaalytics India Private Limited) was founded in 2024 in Ranchi, Jharkhand. Its six divisions cover "
         "taxation, business consulting, financial services, broking, software and web, and coal trading, for clients across India.")


def load_news():
    out = []
    for p in sorted(glob.glob(os.path.join(ROOT, "content", "press", "*.json"))):
        with open(p, encoding="utf-8") as f:
            out.append(json.load(f))
    return out   # TODO: sort by date once real dates are in


def img(src):
    return src if src.startswith(("http", "../")) else IMG + src


def page(title, desc, body):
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
  <link rel="stylesheet" href="../css/press.css{CSS_V}">
</head>
<body class="dv">
{loader_bits.BODY}
  <a class="skip-link" href="#main">Skip to content</a>
{menu_header()}
  <main id="main">{body}
  </main>
{partial("footer.html")}
  <script src="../js/main.js?v=6" defer></script>
  <script src="../js/nav.js?v=8" defer></script>
</body>
</html>
'''


def news_index(items):
    def row(p):
        im = (p.get("image") or {}).get("src")
        end = f'<img src="{img(im)}" alt="" loading="lazy">' if im else ARROW
        return f'<a class="pr-news{" has-img" if im else ""}" href="{p["slug"]}.html"><span class="pr-date">{p["date"]}</span><div><h3>{p["title"]}</h3><p>{p["summary"]}</p></div>{end}</a>'
    return f'''
  <nav class="dv-crumbs container" aria-label="Breadcrumb"><a href="../index.html">Home</a><span>/</span><a href="../guides/index.html">Press &amp; Insights</a><span>/</span><span aria-current="page">Company news</span></nav>
  <header class="container pr-hero">
    <p class="dv-label">Press</p>
    <h1>Company news.</h1>
    <p class="dv-lead">Announcements from MMDAI. For media enquiries, write to <a href="mailto:contact@mmdai.in">contact@mmdai.in</a>.</p>
  </header>
  <section class="container pr-press pr-news-list">{"".join(row(p) for p in items)}</section>
  <section class="container dv-section"><a class="pr-all" href="../guides/index.html">Read our guides {ARROW}</a></section>'''


def news_page(p):
    im = p.get("image") or {}
    fig = ""
    if im.get("src"):
        cap = f'<figcaption>{im["caption"]}</figcaption>' if im.get("caption") else ""
        fig = f'<figure class="container pr-art-img"><img src="{img(im["src"])}" alt="{H.escape(im.get("alt", ""))}">{cap}</figure>'
    cta = p.get("cta")
    cta = f'''<aside class="pr-help">
        <div><p class="dv-label">Next step</p><p>{cta["text"]}</p></div>
        <a class="btn btn-green" href="{cta["href"]}">{cta["label"]} {ARROW}</a>
      </aside>''' if cta else ""
    return f'''
  <nav class="dv-crumbs container" aria-label="Breadcrumb"><a href="../index.html">Home</a><span>/</span><a href="index.html">Company news</a><span>/</span><span aria-current="page">{p["date"]}</span></nav>
  <article class="pr-article">
    <header class="container pr-art-head">
      <p class="pr-tag">Company news</p>
      <h1>{p["title"]}</h1>
      <p class="pr-dek">{p["summary"]}</p>
      <p class="pr-meta"><span>{p["date"]}</span><span>{p.get("place", "Ranchi")}</span></p>
    </header>
    {fig}
    <div class="container pr-art-body">
      {p["html"]}
      {cta}
      <section class="pr-about">
        <p class="dv-label">About MMDAI</p><p>{ABOUT} <a href="../about/index.html">More about us</a>.</p>
        <p class="dv-label">Media enquiries</p><p><a href="mailto:contact@mmdai.in">contact@mmdai.in</a></p>
      </section>
    </div>
  </article>'''


def main():
    os.makedirs(OUT, exist_ok=True)
    items = load_news()
    with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write(page("Company news | MMDAI", "Announcements and company news from MMDAI.", news_index(items)))
    print("wrote press/index.html")
    for p in items:
        with open(os.path.join(OUT, p["slug"] + ".html"), "w", encoding="utf-8", newline="\n") as f:
            f.write(page(f'{p["title"]} | MMDAI', p["summary"], news_page(p)))
        print("wrote press/" + p["slug"] + ".html")


if __name__ == "__main__":
    main()
