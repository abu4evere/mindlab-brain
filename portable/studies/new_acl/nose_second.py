"""The second count of nose.py (design/portable_brain/nose_v1.md); written before the first counted life, shares nothing with it.
  python nose_second.py 900 948"""
import random
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[2] / "output" / "bob_nose"
KINDS, lands = ["law", "late", "liar", "newborn"], range(int(sys.argv[1]), int(sys.argv[2]))
lands = [s for s in lands if all((HERE / k / f"{s}.npz").exists() for k in KINDS)]
table = {}                                                                  # kind, land -> name -> list of (age, good, bad)
walk = {}
for k in KINDS:
    for s in lands:
        z = np.load(HERE / k / f"{s}.npz")
        people = {}
        for name, age, good, bad, _, _ in z["exams"].tolist():
            people.setdefault(name, []).append((age, good, bad))
        table[k, s] = people
        w = {}
        for name, age, move, gl, gr, bl, br, hunger, ate in z["book"].tolist():
            if move in (0, 2) and gl != gr and age >= 1008:
                w.setdefault(name, []).append((gl > gr) == (move == 0))
        walk[k, s] = w


def score(k, s, lo, hi):
    per = []
    for rows in table[k, s].values():
        r = [(g - b) / 16 * 100 for age, g, b in rows if lo <= age <= hi]
        if r:
            per.append(sum(r) / len(r))
    return sum(per) / len(per) if per else None


def ways(values, times=4000):
    v = [x for x in values if x is not None]
    rnd = random.Random(1)
    b = sorted(sum(rnd.choices(v, k=len(v))) / len(v) for _ in range(times))
    return f"{sum(v) / len(v):+.1f} [{b[int(.005 * times)]:+.1f}, {b[int(.995 * times) - 1]:+.1f}] of {len(v)} lands"


print(len(lands), "lands")
for k in KINDS:
    print("grown, 1,008 to 2,016:", k, ways([score(k, s, 1008, 2016) for s in lands]))
minus = lambda a, b, lo, hi: [None if None in (x := (score(a, s, lo, hi), score(b, s, lo, hi))) else x[0] - x[1] for s in lands]
print("1. law minus newborn:", ways(minus("law", "newborn", 1008, 2016)))
print("2. law minus liar:", ways(minus("law", "liar", 1008, 2016)))
print("3. law minus late at 480 to 720:", ways(minus("law", "late", 480, 720)))
for k in KINDS:
    per = []
    for s in lands:
        v = [sum(x) / len(x) for x in walk[k, s].values() if len(x) >= 10]
        per.append(100 * sum(v) / len(v) if v else None)
    print("all his turns from 1,008 on, to the stronger good:", k, ways(per))
