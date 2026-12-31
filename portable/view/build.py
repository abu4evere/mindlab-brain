"""Puts all recorded worlds (record.py) into one page that needs nothing else: ../output/view/bob_atlas.html, and a copy where the creator's app can open it.
  python build.py [copy to]
  python build.py site D:/acl/site    the page for the website: atlas.html, and the recordings beside it in atlas/, each fetched when its world is opened (the creator's yes, 31 Dec 2026: "i like that can u put that into website too")"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT, WORLDS = HERE.parent / "output" / "view", ("home", "late", "hard", "winter", "holes", "buttons", "snake")
page = (HERE / "page.html").read_text(encoding="utf-8")


def write(to, text):
    to.parent.mkdir(parents=True, exist_ok=True)
    to.write_text(text, encoding="utf-8", newline="\n")
    print(to, len(text) // 1024, "KB")


if sys.argv[1:2] == ["site"]:
    site, url, author = Path(sys.argv[2]), "https://khudoyberdiev.com/", "Abdurashid Khudoyberdiev"
    title, desc = f"Bob's atlas: watch a small brain live in seven worlds | {author}", "Recordings of Bob, a small brain that learns only from his own life, in seven worlds. Follow him, see his hunger, and see how little reaches his nose."
    ld = {"@context": "https://schema.org", "@type": "WebPage", "name": "Bob's atlas", "description": desc, "url": url + "atlas.html", "inLanguage": "en", "author": {"@type": "Person", "name": author, "url": url + "about.html"}}
    head = f"""
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}atlas.html">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}atlas.html">
<meta property="og:image" content="{url}img/share.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="img/favicon.ico" sizes="any">
<meta name="theme-color" content="#f1ebdd">
<script type="application/ld+json">{json.dumps(ld)}</script>"""
    nav = f"""
  <nav class="back" aria-label="Site"><a href="./">{author}</a><a href="bob.html">Who Bob is</a><a href="be-bob.html">Be Bob for three minutes</a></nav>"""
    for a, b in (("<title>Bob's atlas</title><!--HEAD-->", head.strip()), ("<!--NAV-->", nav), ("<!--DATA-->", '<script>window.AT = "atlas/";</script>\n<script data-goatcounter="https://khudoyberdiev.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>')):              # the same visit counter as on the site's other pages
        assert page.count(a) == 1, a
        page = page.replace(a, b)
    write(site / "atlas.html", page)
    for w in WORLDS:
        write(site / "atlas" / f"{w}.json", (OUT / f"{w}.json").read_text())
else:
    data = "\n".join(f'<script type="application/json" id="data-{w}">{(OUT / f"{w}.json").read_text()}</script>' for w in WORLDS if (OUT / f"{w}.json").exists())
    for to in (OUT / "bob_atlas.html", *map(Path, sys.argv[1:])):
        write(to, page.replace("<!--DATA-->", data))
