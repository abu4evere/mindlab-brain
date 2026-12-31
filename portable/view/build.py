"""Puts all recorded worlds (record.py) into one page that needs nothing else: ../output/view/bob_atlas.html, and a copy where the creator's app can open it.
  python build.py [copy to]"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "output" / "view"
data = "\n".join(f'<script type="application/json" id="data-{p.stem}">{p.read_text()}</script>' for w in ("home", "late", "hard", "winter", "holes", "buttons", "snake") if (p := OUT / f"{w}.json").exists())
page = (HERE / "page.html").read_text(encoding="utf-8").replace("<!--DATA-->", data)
for to in (OUT / "bob_atlas.html", *map(Path, sys.argv[1:])):
    to.parent.mkdir(parents=True, exist_ok=True)
    to.write_text(page, encoding="utf-8", newline="\n")
    print(to, len(page) // 1024, "KB")
