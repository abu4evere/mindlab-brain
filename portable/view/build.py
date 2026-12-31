"""Puts all recorded worlds (record.py) into one page that needs nothing else: ../output/view/bob_atlas.html, and a copy where the creator's app can open it.
  python build.py [copy to]
  python build.py site D:/acl/site    the page for the website: atlas.html, and the recordings beside it in atlas/, each fetched when its world is opened (the creator's yes, 31 Dec 2026: "i like that can u put that into website too")"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT, WORLDS = HERE.parent / "output" / "view", ("home", "late", "hard", "winter", "holes", "buttons", "snake")
page = (HERE / "page.html").read_text(encoding="utf-8")


def window(start=100, steps=500, rows=16, cols=40):
    """A small piece of the people's land for the site's home page: the part of the map with most Bobs in it in these steps, everything in it as recorded."""
    d = json.loads((OUT / "home.json").read_text())
    n, bobs, count = d["size"], [], [[0] * d["size"] for _ in range(d["size"])]
    for p in d["people"]:
        r, c, h, path = p["r"], p["c"], p["h"], [(p["r"], p["c"], p["h"])]
        for k in p["way"]:
            k = "abcdefgh".index(k)                                         # nobody is carried anywhere in this land
            h = k % 4
            r, c = r + (k < 4) * (-1, 0, 1, 0)[h], c + (k < 4) * (0, 1, 0, -1)[h]
            path.append((r, c, h))
        bobs.append((p, path))
        for r, c, _ in path[max(0, start - p["b"]):max(0, start + steps - p["b"])]:
            count[r][c] += 1
    r0, c0 = max(((a, b) for a in range(n - rows + 1) for b in range(n - cols + 1)), key=lambda q: sum(sum(row[q[1]:q[1] + cols]) for row in count[q[0]:q[0] + rows]))
    inside = lambda i: 0 <= i // n - r0 < rows and 0 <= i % n - c0 < cols
    here = lambda i: (i // n - r0) * cols + i % n - c0
    first, changes, q = {i: k for i, k in d["first"] if inside(i)}, [], d["changes"]
    for t, i, k in zip(q[::3], q[1::3], q[2::3]):
        if inside(i) and t <= start:
            first[i] = k
        elif inside(i) and t <= start + steps:
            changes += [t - start, here(i), k]
    out = []
    for p, path in bobs:
        a, b = max(0, start - p["b"]), start + steps - p["b"]
        part = path[a:b + 1]
        if any(0 <= r - r0 < rows and 0 <= c - c0 < cols for r, c, _ in part):
            out.append(dict(b=max(0, p["b"] - start), at=[part[0][0] - r0, part[0][1] - c0, part[0][2]], way=p["way"][a:b], hunger=[p["hunger"][min(len(p["hunger"]) - 1, max(0, i - 1) // 10)] for i in range(a, a + len(part), 10)]))
    return json.dumps(dict(rows=rows, cols=cols, steps=steps, first=[x for i, k in first.items() if k for x in (here(i), k)], changes=changes, bobs=out), separators=(",", ":"))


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
    write(site / "atlas" / "window.json", window())
else:
    data = "\n".join(f'<script type="application/json" id="data-{w}">{(OUT / f"{w}.json").read_text()}</script>' for w in WORLDS if (OUT / f"{w}.json").exists())
    for to in (OUT / "bob_atlas.html", *map(Path, sys.argv[1:])):
        write(to, page.replace("<!--DATA-->", data))
