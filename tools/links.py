"""Where placeholder links ("#") in the content should point, so no page ships a dead link.

    guide_href(title, division)       a written guide (content/guides/*.json) by its title, else the guides
                                      page filtered to that division (guides/index.html#<division>)
    search_href(text, division, self) the service page that best matches a "popular search" (this page's
                                      enquiry form if it is this service), else the guides page for that division.

Paths are written from a page one folder down (services/, about/ ...). Set an explicit "href" in the
content to override either.
"""
import glob
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

with open(os.path.join(ROOT, "content", "divisions.json"), encoding="utf-8") as f:
    DIVS = json.load(f)["divisions"]
DIV_BY_NAME = {d["name"]: d["slug"] for d in DIVS}

GUIDES = {}
for p in glob.glob(os.path.join(ROOT, "content", "guides", "*.json")):
    with open(p, encoding="utf-8") as f:
        g = json.load(f)
    GUIDES[g["title"].lower()] = g["slug"]

STOP = set("""a an and the of in on for to with by from at or vs is are how what why when which your my our do does can
    online india ranchi jamshedpur dhanbad bokaro hazaribagh deoghar giridih jharkhand bihar near me best top
    service services company companies cost fee fees price charges step steps check status rate rates new""".split())


def words(s):
    out = set()
    for w in re.findall(r"[a-z0-9]+", s.lower()):
        if w in STOP or len(w) < 2:
            continue
        out.add(w[:-1] if w.endswith("s") and len(w) > 3 else w)
    return out


SERVICES = []   # (file, division, words)
for p in sorted(glob.glob(os.path.join(ROOT, "content", "services", "*.json"))):
    if os.path.basename(p).startswith("_"):
        continue
    with open(p, encoding="utf-8") as f:
        c = json.load(f)
    file = c.get("output", c["slug"] + ".html")
    kw = words(c["service"] + " " + c["slug"].replace("-", " ")) | words(" ".join((c.get("seo") or {}).get("keywords", [])) if isinstance((c.get("seo") or {}).get("keywords"), list) else "")
    SERVICES.append((file, DIV_BY_NAME[c["category"]["name"]], kw))


def division_of(category_name):
    return DIV_BY_NAME.get(category_name, "")


def guide_href(title, division):
    slug = GUIDES.get(title.lower())
    return f"../guides/{slug}.html" if slug else f"../guides/index.html#{division}"


def search_href(text, division, self_file=""):
    """Best-matching service page. When the search names this page's own service, its enquiry form."""
    w = words(text)
    best, score = None, 0
    for file, div, kw in SERVICES:
        hit = len(w & kw)
        s = hit * 2 + (div == division) + (file == self_file)
        if hit and s > score:
            best, score = file, s
    if best == self_file:
        return "#enquire"
    return f"../services/{best}" if best else f"../guides/index.html#{division}"
