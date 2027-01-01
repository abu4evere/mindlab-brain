"""One finished life of the 48 worlds, lived again through wide.py: today and big must be the same bites (world 44, the shortest)."""
import json

import unseen


def same():
    for a in ("today", "big"):
        r, old = unseen.live(44, a, 71_000_092, 2500), json.load(open(unseen.OUT / a / "44.json"))
        assert [list(b) for b in r["bites"]] == [b for b in old["bites"] if b[0] < 2500] and len(r["bites"]) > 20, a
    return "today and big live the same life as in the test of the 48 worlds"
