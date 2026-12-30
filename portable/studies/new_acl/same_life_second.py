"""The second count of same_life.py (design/portable_brain/same_life_v1.md); written before the first counted life, shares nothing with it.
  python same_life_second.py 900 948"""
import random
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2] / "output"
place = {"law": ROOT / "bob_nose" / "law", **{k: ROOT / "bob_same_life" / k for k in ("looks_on", "by_itself", "mixed", "lives_by")}}
lands = [s for s in range(int(sys.argv[1]), int(sys.argv[2])) if all((p / f"{s}.npz").exists() for p in place.values())]
table, same = {}, {k: 0 for k in place}
for s in lands:
    books = {}
    for k, p in place.items():
        z = np.load(p / f"{s}.npz")
        people = {}
        for name, age, good, bad, *_ in z["exams"].tolist():
            people.setdefault(name, []).append((age, good - bad))
        table[k, s], books[k] = people, z["book"]
    for k in place:
        same[k] += books[k].shape == books["law"].shape and bool((books[k] == books["law"]).all())


def score(k, s, lo, hi):
    per = [[x for age, x in rows if lo <= age <= hi] for rows in table[k, s].values()]
    per = [sum(x) / len(x) for x in per if x]
    return sum(per) / len(per) * 100 / 16 if per else None


def ways(v, times=4000):
    v = [x for x in v if x is not None]
    if len(v) < 2:
        return "too few"
    rnd = random.Random(2)
    b = sorted(sum(rnd.choices(v, k=len(v))) / len(v) for _ in range(times))
    return f"{sum(v) / len(v):+.1f} [{b[int(.005 * times)]:+.1f}, {b[int(.995 * times) - 1]:+.1f}]"


def minus(a, b, w):
    x = [(score(a, s, *w), score(b, s, *w)) for s in lands]
    return ways([p - q if None not in (p, q) else None for p, q in x])


print(len(lands), "lands; the same life as ordinary Bob in so many of them:", same)
for w in ((480, 1007), (1008, 2016)):
    print(w, {k: ways([score(k, s, *w) for s in lands]) for k in place})
    for name, a, b in (("1. by itself minus ordinary", "by_itself", "law"), ("1. by itself minus mixed", "by_itself", "mixed"), ("2. looks on minus ordinary", "looks_on", "law"), ("3. lives by it minus ordinary", "lives_by", "law")):
        print("  ", name, minus(a, b, w))
