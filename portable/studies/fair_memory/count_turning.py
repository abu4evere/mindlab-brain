"""The count of the turning rules (design/turning_rules_v1.md), written before the first counted life.  python count_turning.py"""
import json

import numpy as np
from count_mend import iv, measures

OUT, BOBS, LEVELS, ARMS = "D:/mindlab/portable/output/turning_rules", range(71_000_096, 71_000_120), ("none", "half", "all"), ("today", "big", "bank", "mended", "told")

if __name__ == "__main__":
    M = {(w, a): [measures(json.load(open(f"{OUT}/{w}/{a}/{b}.json"))) for b in BOBS] for w in LEVELS for a in ARMS}
    v = lambda w, a, k: np.array([m[k] for m in M[w, a]], float)  # noqa: E731
    for w in LEVELS:
        print(w)
        for a in ARMS:
            print(f"  {a:7}", *(f"{k} {v(w, a, k).mean():7.2f}" for k in ("survive", "starved", "lives", "back", "food", "brains")))

    def line(text, d, q=99, limit=0.0):
        lo, hi = iv(d, q)
        print(f"   {text}: {d.mean():+.2f} [{lo:+.2f}, {hi:+.2f}] {'yes' if lo > limit else 'no'}")
        return lo > limit
    gap = lambda w, a, b, k="survive": v(w, a, k) - v(w, b, k)  # noqa: E731
    say = lambda name, l: print(f"{name}: {'YES' if all(l) else 'NO'} ({sum(l)} of {len(l)})")  # noqa: E731
    say("T1", [line("survive (bank - big) at all, minus the same at half", gap("all", "bank", "big") - gap("half", "bank", "big"))])
    say("T2", [line(f"survive at all: bank - {b}", gap("all", "bank", b)) for b in ("today", "big")])
    say("T3", [line("survive at none: bank - today, not more than 5 below", gap("none", "bank", "today"), 90, -5.0)])
    print("beside, no line")
    for w in LEVELS:
        for a, b in (("bank", "today"), ("bank", "big"), ("mended", "today"), ("mended", "big"), ("mended", "bank"), ("big", "today"), ("told", "today"), ("told", "big"), ("bank", "told")):
            for k in ("survive", "back"):
                line(f"{w:4} {k:7} {a} - {b}", gap(w, a, b, k))
    line("survive (mended - big) at all, minus the same at half", gap("all", "mended", "big") - gap("half", "mended", "big"))
    line("survive (bank - today) at all, minus the same at half", gap("all", "bank", "today") - gap("half", "bank", "today"))
