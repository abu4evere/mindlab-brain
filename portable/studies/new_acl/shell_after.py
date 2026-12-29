"""Asked after the result of the hard fruit was seen (29 Dec 2026, 05:2x), so it decides nothing: do his first 1,000 steps already go to the trees like a newborn's who never learns, and do single Bobs carry the openings?
  python shell_after.py 740 764"""
import json
import sys
from collections import Counter

import numpy as np
from shell import ARMS, file

lands, dice = range(int(sys.argv[1]), int(sys.argv[2])), np.random.default_rng(0)
T = {a: [json.loads(file(a, s).read_text()) for s in lands] for a in ARMS}


def rate(r, ages, until):
    """Moments with a ripe hard fruit left, ahead or right, in 1,000 steps of these ages."""
    near = sum(m for q in r["tally"].values() for i in ages for m, _ in q[i])
    lo, hi = until
    return 1000 * near / max(1, sum(max(0, min(x["lived"], hi) - lo) for x in r["lives"]))


def push(r, ages):
    n = np.array([q[i] for q in r["tally"].values() for i in ages], float).reshape(-1, 2, 2).sum((0, 1))
    return 100 * n[1] / max(1, n[0])


def say(name, a, b):
    d = np.array(a) - np.array(b)
    m = d[dice.integers(len(d), size=(10_000, len(d)))].mean(1)
    print(f"{name:75s}{np.mean(a):8.2f}{np.mean(b):8.2f}   {d.mean():+.2f} [{np.percentile(m, .5):+.2f}, {np.percentile(m, 99.5):+.2f}]")


early, late = ((0,), (0, 1_000)), ((1, 2), (1_000, 10 ** 9))
print(f"{'means over lands; difference, 99 of 100':75s}")
say("moments at a hard fruit, of 1,000 of his first 1,000 steps: Bob, newborn", [rate(r, *early) for r in T["strength"]], [rate(r, *early) for r in T["newborn"]])
say("the same: Bob, random", [rate(r, *early) for r in T["strength"]], [rate(r, *early) for r in T["random"]])
say("Bob late, Bob early", [rate(r, *late) for r in T["strength"]], [rate(r, *early) for r in T["strength"]])
say("closed land: Bob late, Bob early", [rate(r, *late) for r in T["closed"]], [rate(r, *early) for r in T["closed"]])
say("pushes, of 100 moments: Bob late, Bob early", [push(r, (1, 2)) for r in T["strength"]], [push(r, (0,)) for r in T["strength"]])
say("closed land, where a push never helps: Bob late, Bob early", [push(r, (1, 2)) for r in T["closed"]], [push(r, (0,)) for r in T["closed"]])
who = [Counter(k for _, w in r["burst"] if len(w) > 1 for k in w) for r in T["strength"]]
n = [c for w in who for c in w.values()]
print(f"opened together: {sum(len(w) > 1 for r in T['strength'] for _, w in r['burst'])} fruits by {len(n)} bodies of {sum(len(r['lives']) for r in T['strength'])}; {sum(c > 1 for c in n)} of them more than once, the most {max(n)} times")
