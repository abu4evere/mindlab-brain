"""The count of the wider brain (design/wider_brain_v1.md), written before the first counted life.  python count_wide.py"""
import json

import numpy as np
from count_mend import iv, measures

OUT, WORLDS, SAFE_BOBS = "D:/mindlab/portable/output/wider_brain", range(48, 120), range(71_000_192, 71_000_216)
ARMS = ("today", "today_more", "wide", "big")

if __name__ == "__main__":
    M = {("thrown", a): [measures(json.load(open(f"{OUT}/thrown/{a}/{k}.json"))) for k in WORLDS] for a in ARMS}
    M.update({(w, a): [measures(json.load(open(f"{OUT}/{w}/{a}/{b}.json"))) for b in SAFE_BOBS] for w in ("buttons", "snake") for a in ("today", "wide", "big")})
    v = lambda w, a, k: np.array([m[k] for m in M[w, a]], float)  # noqa: E731
    for w, a in M:
        print(f"{w:8} {a:10}", *(f"{k} {v(w, a, k).mean():7.2f}" for k in ("survive", "starved", "lives", "back", "food")))

    def line(text, d, q=99, limit=0.0):
        lo, hi = iv(d, q)
        print(f"   {text}: {d.mean():+.2f} [{lo:+.2f}, {hi:+.2f}] {'yes' if lo > limit else 'no'} | better {int((d > 0).sum())}, worse {int((d < 0).sum())}, same {int((d == 0).sum())}")
        return lo > limit
    gap = lambda w, a, b, k="survive": v(w, a, k) - v(w, b, k)  # noqa: E731
    say = lambda name, l: print(f"{name}: {'YES' if all(l) else 'NO'} ({sum(l)} of {len(l)})")  # noqa: E731
    say("W1", [line("thrown survive wide - today", gap("thrown", "wide", "today"))])
    say("W2", [line("thrown survive big - today_more", gap("thrown", "big", "today_more"))])
    say("W3", [line("buttons survive wide - today, not more than 5 below", gap("buttons", "wide", "today"), 90, -5.0),
               line("snake food wide - today, not more than a tenth below", gap("snake", "wide", "today", "food"), 90, -.1 * v("snake", "today", "food").mean())])
    print("beside, no line")
    for a, b in (("wide", "today_more"), ("big", "today"), ("big", "wide"), ("today_more", "today")):
        line(f"thrown survive {a} - {b}", gap("thrown", a, b))
    for a, b in (("wide", "today"), ("big", "today_more"), ("big", "today"), ("big", "wide"), ("today_more", "today")):
        line(f"thrown back {a} - {b}", gap("thrown", a, b, "back"))
    line("width and practice together more than each alone (survive)", gap("thrown", "big", "wide") - gap("thrown", "today_more", "today"))
    for w, k in (("buttons", "survive"), ("buttons", "food"), ("snake", "food"), ("snake", "starved")):
        line(f"{w} {k} big - today", gap(w, "big", "today", k))
        line(f"{w} {k} wide - today", gap(w, "wide", "today", k))
