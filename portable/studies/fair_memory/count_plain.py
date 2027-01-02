"""The count of the plain learner (design/plain_learner_v1.md), written before the first counted life.  python count_plain.py"""
import json

import numpy as np
from count_mend import iv, measures
from count_steps import LEVELS, X

OUT, BOBS, ARMS = "D:/mindlab/portable/output/plain_learner", range(71_000_240, 71_000_288), ("single", "wide", "wide_store", "bank", "told")

if __name__ == "__main__":
    R = {(w, a): [json.load(open(f"{OUT}/{w}/{a}/{b}.json")) for b in BOBS] for w in LEVELS for a in ARMS}
    M = {k: [measures(r) for r in x] for k, x in R.items()}
    v = lambda w, a, k: np.array([m[k] for m in M[w, a]], float)  # noqa: E731

    def bites(r):
        one, two = (set(x) for x in r["rules"])
        n = np.zeros(4)
        for k, (_, p, g) in zip(r["which"], r["bites"]):
            if p >= 1:
                n[0 if k in one & two else 3 if k not in one | two else 1 if g else 2] += 1
        return 1000 * n / (r["ends"][-1] - r["ends"][0])
    print("per 1,000 steps after the first change: always good / good under one rule, in its time / in the wrong time / always bad")
    for w in LEVELS:
        print(w)
        for a in ARMS:
            print(f"  {a:10}", *(f"{k} {v(w, a, k).mean():7.2f}" for k in ("survive", "lives", "back", "food", "brains")), "| bites", *(f"{x:5.1f}" for x in np.mean([bites(r) for r in R[w, a]], 0)))

    def line(text, d, q=99):
        lo, hi = iv(d, q)
        print(f"   {text}: {d.mean():+.2f} [{lo:+.2f}, {hi:+.2f}] {'yes' if lo > 0 else 'no'}")
        return lo > 0
    gap = lambda w, a, b, k="survive": v(w, a, k) - v(w, b, k)  # noqa: E731
    slope = lambda a, b, k="survive": sum(x * gap(w, a, b, k) for x, w in zip(X, LEVELS)) / (X ** 2).sum()  # noqa: E731
    print("P1", line("slope of survive (bank - wide)", slope("bank", "wide")))
    print("P2", line("at all: bank - wide", gap("all", "bank", "wide")))
    print("P3", line("at a quarter: wide - bank", gap("quarter", "wide", "bank")))
    print("P4", line("slope of survive (told - wide)", slope("told", "wide")))
    print("beside, no line")
    for w in LEVELS:  # a switch is late if it comes more than 300 steps after the last change; where nothing changes every switch is a false one
        S = [[min([s - e for e in [0, *r["ends"][:-1]] if s >= e]) if w != "none" else 1e9 for s in r["switched"]] for r in R[w, "bank"]]
        print(f"   {w:7} switches of the bank a life {np.mean([len(s) for s in S]):.2f}, of them within 300 steps of a change {np.mean([sum(x <= 300 for x in s) for s in S]):.2f} (5 changes)")
    for a, b in (("bank", "wide_store"), ("told", "wide_store"), ("bank", "single"), ("told", "single"), ("wide", "single")):
        line(f"slope of survive ({a} - {b})", slope(a, b))
    for w in LEVELS:
        for a, b in (("bank", "wide"), ("told", "wide"), ("bank", "wide_store"), ("bank", "single"), ("wide", "single"), ("told", "bank")):
            for k in ("survive", "back"):
                line(f"{w:7} {k:7} {a} - {b}", gap(w, a, b, k))
    m = [gap(w, "bank", "wide").mean() for w in LEVELS]
    print("   the mean gap", [round(x, 1) for x in m], "crosses 0 between", [(LEVELS[i], LEVELS[i + 1]) for i in range(4) if m[i] * m[i + 1] < 0])
