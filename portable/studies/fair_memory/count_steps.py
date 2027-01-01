"""The count of the steps in between (design/steps_between_v1.md), written before the first counted life.  python count_steps.py"""
import json

import numpy as np
from count_mend import iv, measures

OUT, BOBS, LEVELS, ARMS = "D:/mindlab/portable/output/steps_between", range(71_000_216, 71_000_240), ("none", "quarter", "half", "three", "all"), ("today", "wide", "bank", "told")
X = np.array([0, .25, .5, .75, 1]) - .5

if __name__ == "__main__":
    M = {(w, a): [measures(json.load(open(f"{OUT}/{w}/{a}/{b}.json"))) for b in BOBS] for w in LEVELS for a in ARMS}
    v = lambda w, a, k: np.array([m[k] for m in M[w, a]], float)  # noqa: E731
    for w in LEVELS:
        print(w)
        for a in ARMS:
            print(f"  {a:6}", *(f"{k} {v(w, a, k).mean():7.2f}" for k in ("survive", "starved", "lives", "back", "food", "brains")))

    def line(text, d, q=99, limit=0.0):
        lo, hi = iv(d, q)
        print(f"   {text}: {d.mean():+.2f} [{lo:+.2f}, {hi:+.2f}] {'yes' if lo > limit else 'no'}")
        return lo > limit
    gap = lambda w, a, b, k="survive": v(w, a, k) - v(w, b, k)  # noqa: E731
    slope = lambda a, b, k="survive": sum(x * gap(w, a, b, k) for x, w in zip(X, LEVELS)) / (X ** 2).sum()  # noqa: E731
    say = lambda name, l: print(f"{name}: {'YES' if all(l) else 'NO'} ({sum(l)} of {len(l)})")  # noqa: E731
    say("S1", [line("slope of survive (bank - wide) over the five levels", slope("bank", "wide"))])
    say("S2", [line("survive at all: bank - wide", gap("all", "bank", "wide"))])
    say("S3", [line("survive at a quarter: wide - bank", gap("quarter", "wide", "bank"))])
    print("beside, no line")
    print("bites after the first change, per 1,000 steps: always good / good under one rule, eaten in its time / the same, in the wrong time / always bad")
    for w in LEVELS:
        for a in ARMS:
            B = []
            for b in BOBS:
                r = json.load(open(f"{OUT}/{w}/{a}/{b}.json"))
                one, two = (set(x) for x in r["rules"])
                n = np.zeros(4)
                for k, (_, p, g) in zip(r["which"], r["bites"]):
                    if p >= 1:
                        n[0 if k in one & two else 3 if k not in one | two else 1 if g else 2] += 1
                B.append(1000 * n / (r["ends"][-1] - r["ends"][0]))
            print(f"  {w:7} {a:6}", *(f"{x:6.1f}" for x in np.mean(B, 0)))
    for w in LEVELS:
        for a, b in (("bank", "wide"), ("bank", "today"), ("wide", "today"), ("told", "wide"), ("bank", "told")):
            for k in ("survive", "back"):
                line(f"{w:7} {k:7} {a} - {b}", gap(w, a, b, k))
    g = {w: gap(w, "bank", "wide") for w in LEVELS}
    line("the last step of (bank - wide) minus the mean of the three before", g["all"] - g["three"] - (g["three"] - g["none"]) / 3)
    for a, b in (("bank", "today"), ("told", "wide"), ("told", "bank")):
        line(f"slope of survive ({a} - {b})", slope(a, b))
    m = [g[w].mean() for w in LEVELS]
    print("   the mean gap", [round(x, 1) for x in m], "crosses 0 between", [(LEVELS[i], LEVELS[i + 1]) for i in range(4) if m[i] * m[i + 1] < 0])
