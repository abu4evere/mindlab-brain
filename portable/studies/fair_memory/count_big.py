"""The count of the bigger networks (design/bigger_networks_v1.md), written before the first life, the practice ones too.  python count_big.py"""
import json

import numpy as np
from count_mend import iv, measures
from count_steps import LEVELS, X

OUT, BOBS = "D:/mindlab/portable/output/bigger_networks", range(71_000_288, 71_000_312)
ARMS = ("one64", "one256", "one1024", "bank64", "bank256", "bank1024", "told64", "told1024", "onetold64", "onetold1024")

if __name__ == "__main__":
    R = {(w, a): [json.load(open(f"{OUT}/{w}/{a}/{b}.json")) for b in BOBS] for w in LEVELS for a in ARMS}
    M = {k: [measures(r) for r in x] for k, x in R.items()}
    v = lambda w, a, k="survive": np.array([m[k] for m in M[w, a]], float)  # noqa: E731
    for k in ("survive", "back", "food"):
        print(k, *(f"{w:>8}" for w in LEVELS))
        for a in ARMS:
            print(f"  {a:12}", *(f"{v(w, a, k).mean():8.1f}" for w in LEVELS))

    def line(text, d, q=99):
        lo, hi = iv(d, q)
        print(f"   {text}: {d.mean():+.2f} [{lo:+.2f}, {hi:+.2f}] {'yes' if lo > 0 else 'no'}")
        return lo > 0
    gap = lambda w, a, b, k="survive": v(w, a, k) - v(w, b, k)  # noqa: E731
    slope = lambda a, b, k="survive": sum(x * gap(w, a, b, k) for x, w in zip(X, LEVELS)) / (X ** 2).sum()  # noqa: E731
    print("B1", line("slope of survive (bank 1024 - one 1024)", slope("bank1024", "one1024")))
    print("B2", line("at all: bank 64 - one 1024", gap("all", "bank64", "one1024")))
    print("B3", line("at a quarter: one 1024 - bank 1024", gap("quarter", "one1024", "bank1024")))
    print("B4", line("at all: one 1024 - one 64", gap("all", "one1024", "one64")))
    print("B5", line("slope of survive (bank 256 - one 1024)", slope("bank256", "one1024")))
    print("B6", line("at all: told 1024 - onetold 1024", gap("all", "told1024", "onetold1024")))
    print("beside, no line")
    for a, b in (("bank64", "one64"), ("bank256", "one256"), ("bank64", "one1024"), ("told64", "one64"), ("told1024", "one1024"), ("told1024", "onetold1024"), ("told64", "onetold64"), ("onetold64", "one64"), ("onetold1024", "one1024"), ("one256", "one64"), ("one1024", "one64")):
        line(f"slope of survive ({a} - {b})", slope(a, b))
    for w in LEVELS:
        for a, b in (("bank1024", "one1024"), ("bank256", "one256"), ("bank256", "one1024"), ("bank64", "one64"), ("bank64", "one1024"), ("one1024", "one64"), ("one256", "one64"), ("bank1024", "bank64"),
                     ("told1024", "onetold1024"), ("told64", "onetold64"), ("told64", "onetold1024"), ("onetold64", "one64"), ("onetold1024", "one1024"), ("bank1024", "onetold1024")):
            for k in ("survive", "back"):
                line(f"{w:7} {k:7} {a} - {b}", gap(w, a, b, k))
    for a, b in (("bank1024", "one1024"), ("bank256", "one1024"), ("told1024", "onetold1024")):
        m = [gap(w, a, b).mean() for w in LEVELS]
        print(f"   the mean gap {a} - {b}", [round(x, 1) for x in m], "crosses 0 between", [(LEVELS[i], LEVELS[i + 1]) for i in range(4) if m[i] * m[i + 1] < 0])
    print("rates", {a: sorted({r["rate"] for w in LEVELS for r in R[w, a]}) for a in ARMS}, "| weights of one network", {a: sorted({r["weights"] for w in LEVELS for r in R[w, a]}) for a in ARMS})
    for w in LEVELS:  # a switch is late if it comes more than 300 steps after the last change; where nothing changes every switch is a false one
        for a in ("bank64", "bank256", "bank1024"):
            S = [[min([s - e for e in [0, *r["ends"][:-1]] if s >= e]) if w != "none" else 1e9 for s in r["switched"]] for r in R[w, a]]
            print(f"   {w:7} {a:8} networks {np.mean([r['brains'] for r in R[w, a]]):.2f} (most {max(r['brains'] for r in R[w, a])}), switches a life {np.mean([len(s) for s in S]):.2f}, within 300 steps of a change {np.mean([sum(x <= 300 for x in s) for s in S]):.2f}, learning steps {np.mean([sum(r['learned']) for r in R[w, a]]):.0f} (one {np.mean([sum(r['learned']) for r in R[w, 'one' + a[4:]]]):.0f})")
