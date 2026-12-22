"""Guides (the blog): guides/index.html and one page per guide at guides/<slug>.html.

A written guide is a JSON file in content/guides/. Its "blocks" render in order; every block type is
optional, so a plain text post and a full multimedia post use the same template:

    section   {id, heading, html}                       a heading and its text (listed in "On this page")
    image     {src, alt, caption}                       a figure; src is under assets/img/ or a full URL
    video     {youtube, title, length, poster, chapters} a YouTube video, loaded only when played
    audio     {src, title, length}                      an audio clip or podcast episode
    callout   {tone: tip|warning, title, text}          a highlighted note
    quote     {text, cite}                              a pull quote (only real, attributed words)
    download  {title, text, file, size}                 a file to download (hidden link until file is set)
    html      {html}                                    anything else, such as an embed

Top-level options: cover, audio (src, or tts: true to read the page aloud in the browser), takeaways,
faqs, services, tags, author, reviewer. The hub also lists the guide titles the service pages already
promise (content/services/*.json "articles"), without a link until each is written.

    python tools/build_guides.py     (run after build_divisions.py, which writes the menu partial)
"""
import glob
import html as H
import loader_bits
import json
import os

from build_company import menu_header
from build_services import ARROW, IMG, ROOT, partial

OUT = os.path.join(ROOT, "guides")
CSS_V = "?v=3"
SHOW = 12
CONTENT = os.path.join(ROOT, "content", "guides")
SVC = os.path.join(ROOT, "content", "services")
with open(os.path.join(ROOT, "content", "divisions.json"), encoding="utf-8") as f:
    DIVS = json.load(f)["divisions"]
DIV = {d["slug"]: d for d in DIVS}
DIV_BY_NAME = {d["name"]: d for d in DIVS}


def load_guides():
    out = []
    for p in sorted(glob.glob(os.path.join(CONTENT, "*.json"))):
        with open(p, encoding="utf-8") as f:
            out.append(json.load(f))
    return out


GUIDES = load_guides()


def img(src):
    return src if src.startswith(("http", "../")) else IMG + src


def listing(written):
    """Written guides first, then up to two promised titles per service, interleaved across divisions."""
    out = [{"title": g["title"], "read": g["read_time"], "div": g["division"], "href": g["slug"] + ".html"} for g in written]
    seen = {g["title"] for g in written}
    per = {}
    for n in sorted(os.listdir(SVC)):
        if not n.endswith(".json") or n.startswith("_"):
            continue
        with open(os.path.join(SVC, n), encoding="utf-8") as f:
            c = json.load(f)
        d = DIV_BY_NAME[c["category"]["name"]]["slug"]
        for a in (c.get("articles") or [])[:2]:
            per.setdefault(d, []).append({"title": a["title"], "read": a.get("read_time", ""), "div": d})
    queues = [per[d["slug"]] for d in DIVS if d["slug"] in per]
    while any(queues):
        for q in queues:
            if q:
                g = q.pop(0)
                if g["title"] not in seen:
                    seen.add(g["title"])
                    out.append(g)
    return out


def page(title, desc, body, js="", body_cls=""):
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
  <link rel="stylesheet" href="../css/styles.css?v=26">{loader_bits.HEAD}
  <link rel="stylesheet" href="../css/division.css?v=23">
  <link rel="stylesheet" href="../css/press.css?v=4">
  <link rel="stylesheet" href="../css/guide.css{CSS_V}">
</head>
<body class="dv {body_cls}">
{loader_bits.BODY}
  <a class="skip-link" href="#main">Skip to content</a>
{menu_header()}
  <main id="main">{body}
  </main>
{partial("footer.html")}
  <script src="../js/main.js?v=7" defer></script>
  <script src="../js/nav.js?v=8" defer></script>{js}
</body>
</html>
'''


# ---------------------------------------------------------------- hub
FILTER_JS = f"""
  <script>
  (function () {{
    var root = document.querySelector('[data-hub]'); if (!root) return;
    var items = [].slice.call(root.querySelectorAll('[data-div]')), more = root.querySelector('[data-more]'), f = 'all', shown = {SHOW};
    function draw() {{
      var m = items.filter(function (i) {{ return f === 'all' || i.dataset.div === f; }});
      items.forEach(function (i) {{ i.hidden = true; }});
      m.slice(0, shown).forEach(function (i) {{ i.hidden = false; }});
      more.hidden = m.length <= shown;
      root.querySelector('[data-count]').textContent = m.length + (m.length === 1 ? ' guide' : ' guides');
    }}
    root.querySelectorAll('[data-f]').forEach(function (b) {{
      b.addEventListener('click', function () {{
        root.querySelectorAll('[data-f]').forEach(function (x) {{ x.setAttribute('aria-pressed', x === b); }});
        f = b.dataset.f; shown = {SHOW}; draw();
      }});
    }});
    more.addEventListener('click', function () {{ shown += {SHOW}; draw(); }});
    function fromHash() {{
      var b = root.querySelector('[data-f="' + location.hash.slice(1) + '"]');
      if (b) {{ b.click(); root.scrollIntoView(); }} else draw();
    }}
    addEventListener('hashchange', fromHash);
    fromHash();
  }})();
  </script>"""


def news_strip():
    import build_press
    items = build_press.load_news()
    rows = "".join(f'<a class="pr-news" href="../press/{p["slug"]}.html"><span class="pr-date">{p["date"]}</span><div><h3>{p["title"]}</h3><p>{p["summary"]}</p></div>{ARROW}</a>' for p in items)
    return f'''<section class="container dv-section pr-press" id="news">
    <div class="pr-bar"><h2 class="h3">Company news</h2><a class="pr-all" href="mailto:contact@mmdai.in">Media enquiries {ARROW}</a></div>
    {rows}
  </section>'''


def hub(gs):
    a = GUIDES[0]
    feat = f'''<a class="pr-feature" href="{a["slug"]}.html">
      <img src="{img(a["cover"]["src"])}" alt="{H.escape(a["cover"].get("alt", ""))}" loading="lazy">
      <div><p class="pr-tag">{DIV[a["division"]]["name"]}</p><h2>{a["title"]}</h2><p>{a["dek"]}</p><span class="pr-read">{a["read_time"]} {ARROW}</span></div>
    </a>'''
    chips = '<button type="button" data-f="all" aria-pressed="true">All</button>' + "".join(
        f'<button type="button" data-f="{d["slug"]}" aria-pressed="false">{d["name"]}</button>' for d in DIVS)

    def card(g):
        inner = f'<p class="pr-tag">{DIV[g["div"]]["name"]}</p><h3>{g["title"]}</h3><span class="pr-read">{g["read"]}{" " + ARROW if g.get("href") else ""}</span>'
        if g.get("href"):
            return f'<a class="pr-card" href="{g["href"]}" data-div="{g["div"]}">{inner}</a>'
        return f'<div class="pr-card is-soon" data-div="{g["div"]}">{inner}</div>'
    return f'''
  <nav class="dv-crumbs container" aria-label="Breadcrumb"><a href="../index.html">Home</a><span>/</span><span aria-current="page">Press &amp; Insights</span></nav>
  <header class="container pr-hero">
    <p class="dv-label">Press &amp; Insights</p>
    <h1>Plain-language guides on tax, GST, business and investing.</h1>
    <p class="dv-lead">Written by the MMDAI team for people who would rather understand a rule than be told about it. Plus news from the company.</p>
  </header>
  <section class="container">{feat}</section>
  <section class="container dv-section" data-hub id="all-guides">
    <div class="pr-bar"><h2 class="h3">All guides</h2><span class="pr-count" data-count></span></div>
    <div class="pr-chips" role="group" aria-label="Filter by division">{chips}</div>
    <div class="pr-grid">{"".join(card(g) for g in gs)}</div>
    <button class="btn btn-outline pr-more" type="button" data-more>Show more</button>
  </section>
  {news_strip()}'''


# ---------------------------------------------------------------- guide page
ICON = {
    "play": '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M6 4l10 6-10 6z"/></svg>',
    "pause": '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M5 4h3.5v12H5zM11.5 4H15v12h-3.5z"/></svg>',
    "head": '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M3 12v-1a7 7 0 0 1 14 0v1"/><rect x="2.5" y="11.5" width="4" height="5.5" rx="1.5"/><rect x="13.5" y="11.5" width="4" height="5.5" rx="1.5"/></svg>',
    "down": '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M10 3v10M5.5 8.5 10 13l4.5-4.5M4 16.5h12"/></svg>',
    "link": '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M8.5 11.5a3.5 3.5 0 0 0 5 0l2.5-2.5a3.5 3.5 0 0 0-5-5l-1 1"/><path d="M11.5 8.5a3.5 3.5 0 0 0-5 0L4 11a3.5 3.5 0 0 0 5 5l1-1"/></svg>',
    "tip": '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M10 2.5a5.5 5.5 0 0 0-3 10.1V15h6v-2.4a5.5 5.5 0 0 0-3-10.1zM8 17.5h4"/></svg>',
    "warn": '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M10 3 18 17H2zM10 8.5v4M10 14.5v.5"/></svg>',
}


def b_section(b):
    return f'<section class="gd-sec" id="{b["id"]}"><h2>{b["heading"]}</h2>{b["html"]}</section>'


def b_image(b):
    cap = f'<figcaption>{b["caption"]}</figcaption>' if b.get("caption") else ""
    return f'<figure class="gd-fig"><img src="{img(b["src"])}" alt="{H.escape(b.get("alt", ""))}" loading="lazy">{cap}</figure>'


def b_video(b):
    ch = "".join(f'<li><button type="button" data-t="{t}"><span>{t}</span>{label}</button></li>' for t, label in b.get("chapters", []))
    ch = f'<details class="gd-chapters"><summary>Chapters</summary><ol>{ch}</ol></details>' if ch else ""
    yt = b.get("youtube", "")
    return f'''<figure class="gd-video" data-video data-yt="{yt}">
      <button class="gd-video-poster" type="button" aria-label="Play video: {H.escape(b["title"])}"{"" if yt else " disabled"}>
        <img src="{img(b["poster"])}" alt="" loading="lazy">
        <span class="gd-video-play">{ICON["play"]}</span>
        <span class="gd-video-meta"><strong>{b["title"]}</strong><span>{b.get("length", "")}{"" if yt else " · [video link to be added]"}</span></span>
      </button>
      {ch}
    </figure>'''


def b_audio(b):
    return f'''<figure class="gd-audio-clip"><figcaption>{ICON["head"]}<strong>{b["title"]}</strong><span>{b.get("length", "")}</span></figcaption>
      <audio controls preload="none" src="{b["src"]}"></audio></figure>'''


def b_callout(b):
    tone = b.get("tone", "tip")
    return f'<aside class="gd-callout is-{tone}">{ICON["warn" if tone == "warning" else "tip"]}<div><strong>{b["title"]}</strong><p>{b["text"]}</p></div></aside>'


def b_quote(b):
    return f'<blockquote class="gd-quote"><p>{b["text"]}</p><cite>{b["cite"]}</cite></blockquote>'


def b_download(b):
    inner = f'<span class="gd-dl-ico">{ICON["down"]}</span><span><strong>{b["title"]}</strong><em>{b["text"]}</em></span><span class="gd-dl-size">{b.get("size", "")}</span>'
    if b.get("file"):
        return f'<a class="gd-download" href="{b["file"]}" download>{inner}</a>'
    return f'<div class="gd-download is-soon">{inner}<span class="gd-dl-soon">[file to be added]</span></div>'


BLOCKS = {"section": b_section, "image": b_image, "video": b_video, "audio": b_audio, "callout": b_callout,
          "quote": b_quote, "download": b_download, "html": lambda b: b["html"]}


def listen_bar(g):
    a = g.get("audio") or {}
    if a.get("src"):
        return f'<div class="gd-listen">{ICON["head"]}<span>Listen to this guide</span><audio controls preload="none" src="{a["src"]}"></audio></div>'
    if a.get("tts"):
        return f'''<div class="gd-listen" data-tts hidden>
        <button type="button" class="gd-listen-btn" data-tts-play aria-label="Listen to this guide">{ICON["play"]}{ICON["pause"]}</button>
        <div class="gd-listen-text"><strong>Listen to this guide</strong><span data-tts-state>{g["read_time"].replace("read", "listen")}</span></div>
        <div class="gd-listen-bar"><i data-tts-bar></i></div>
        <button type="button" class="gd-listen-speed" data-tts-speed>1x</button>
      </div>'''
    return ""


def guide_page(g, gs):
    d = DIV[g["division"]]
    secs = [b for b in g["blocks"] if b["type"] == "section"]
    toc = "".join(f'<li><a href="#{b["id"]}">{b["heading"]}</a></li>' for b in secs)
    body = "".join(BLOCKS[b["type"]](b) for b in g["blocks"])
    take = "".join(f"<li>{t}</li>" for t in g.get("takeaways", []))
    take = f'<div class="gd-take"><p class="dv-label">Key takeaways</p><ul>{take}</ul></div>' if take else ""
    cover = g.get("cover") or {}
    cover = (f'<figure class="container gd-cover"><img src="{img(cover["src"])}" alt="{H.escape(cover.get("alt", ""))}">'
             + (f'<figcaption>{cover["caption"]}</figcaption>' if cover.get("caption") else "") + "</figure>") if cover.get("src") else ""
    faqs = "".join(f'<details class="dv-faq"><summary>{q}</summary><p>{a}</p></details>' for q, a in g.get("faqs", []))
    faqs = f'<section class="gd-sec gd-faqs" id="questions"><h2>Questions</h2>{faqs}</section>' if faqs else ""
    svcs = "".join(f'<a class="gd-svc" href="{s["href"]}"><strong>{s["title"]}</strong><span>{s["text"]}</span>{ARROW}</a>' for s in g.get("services", []))
    svcs = f'<section class="gd-block"><p class="dv-label">Services for this</p><div class="gd-svcs">{svcs}</div></section>' if svcs else ""
    rel = [x for x in gs if x["div"] == g["division"] and x["title"] != g["title"]][:4]
    rel = "".join((f'<li><a href="{x["href"]}">{x["title"]}</a><span>{x["read"]}</span></li>' if x.get("href") else f'<li><span class="is-soon">{x["title"]}</span><span>{x["read"]}</span></li>') for x in rel)
    tags = "".join(f"<li>{t}</li>" for t in g.get("tags", []))
    au, rv = g.get("author", {}), g.get("reviewer", {})
    people = f'<div class="gd-people"><div><span>Written by</span><strong>{au.get("name", "")}</strong><em>{au.get("role", "")}</em></div>' + (
        f'<div><span>Reviewed by</span><strong>{rv["name"]}</strong><em>{rv.get("role", "")}</em></div>' if rv else "") + "</div>"
    share = f'''<div class="gd-share"><p class="dv-label">Share</p>
        <a data-share="wa" href="https://wa.me/" target="_blank" rel="noopener">WhatsApp</a>
        <a data-share="li" href="https://www.linkedin.com/" target="_blank" rel="noopener">LinkedIn</a>
        <a data-share="x" href="https://x.com/" target="_blank" rel="noopener">X</a>
        <button type="button" data-share="copy">{ICON["link"]}<span>Copy link</span></button></div>'''
    return f'''
  <div class="gd-progress" aria-hidden="true"><i data-progress></i></div>
  <nav class="dv-crumbs container" aria-label="Breadcrumb"><a href="../index.html">Home</a><span>/</span><a href="index.html">Guides</a><span>/</span><span aria-current="page">{d["name"]}</span></nav>
  <article>
    <header class="container gd-head">
      <a class="pr-tag" href="../services/{d["slug"] if os.path.exists(os.path.join(ROOT, "services", d["slug"] + ".html")) else "index"}.html">{d["name"]}</a>
      <h1>{g["title"]}</h1>
      <p class="pr-dek">{g["dek"]}</p>
      <p class="pr-meta"><span>{g["read_time"]}</span><span>Updated {g["updated"]}</span>{"<span>Reviewed by " + rv["name"] + "</span>" if rv else ""}</p>
      {listen_bar(g)}
    </header>
    {cover}
    <div class="container gd-layout">
      <aside class="gd-aside">
        <details class="gd-toc" open><summary>On this page</summary><ol>{toc}{'<li><a href="#questions">Questions</a></li>' if faqs else ""}</ol></details>
        {share}
      </aside>
      <div class="gd-body" data-read>
        {take}
        {body}
        {faqs}
        <aside class="pr-help">
          <div><p class="dv-label">Need a hand?</p><p>Tell us what happened and we will tell you the fastest way to fix it. The first call is free.</p></div>
          <a class="btn btn-green" href="../contact/index.html">Talk to our team {ARROW}</a>
        </aside>
        {people}
        {"<ul class='gd-tags'>" + tags + "</ul>" if tags else ""}
        {svcs}
        <section class="gd-block"><p class="dv-label">More on {d["name"].lower()}</p><ul class="gd-rel">{rel}</ul></section>
      </div>
    </div>
  </article>'''


GUIDE_JS = """
  <script src="../js/guide.js?v=1" defer></script>"""


def main():
    os.makedirs(OUT, exist_ok=True)
    gs = listing(GUIDES)
    with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write(page("Tax, GST, Company and Investing Guides | MMDAI", "Plain-language guides on income tax, GST, company registration, investing, demat accounts and coal buying in India, plus MMDAI company news from Ranchi.", hub(gs), FILTER_JS))
    print("wrote guides/index.html")
    for g in GUIDES:
        with open(os.path.join(OUT, g["slug"] + ".html"), "w", encoding="utf-8", newline="\n") as f:
            f.write(page(g.get("seo_title") or f'{g["title"]} | MMDAI', g["dek"], guide_page(g, gs), GUIDE_JS, "gd"))
        print("wrote guides/" + g["slug"] + ".html")
    print(len(gs), "guides listed,", len(GUIDES), "written")


if __name__ == "__main__":
    main()
