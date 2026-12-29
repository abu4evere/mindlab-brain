"""Second count of the hunting Bobs (design/portable_brain/bob_hunts_v1.md), written before any result was read (29 Dec 2026, 16:14). Own way of counting, own dice.   python bob_hunts_second.py 900 948 [folder]"""
import json
import os
import random
import sys

a, b = int(sys.argv[1]), int(sys.argv[2])
out = sys.argv[3] if len(sys.argv) > 3 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "output", "bob_hunts")
arms = ["law", "dice", "none", "still", "liar", "newborn", "random"]
D = {}
for s in range(a, b):
    p = [f"{out}/{k}/{s}.json" for k in arms]
    if all(map(os.path.exists, p)):
        D[s] = {k: json.load(open(q)) for k, q in zip(arms, p)}
lands, rng = sorted(D), random.Random(77)
throws = [rng.choices(range(len(lands)), k=len(lands)) for _ in range(5_000)]


def table(arm, f):
    """per land: (sum above, sum below)"""
    t = []
    for s in lands:
        up = down = 0
        for x in D[s][arm]["lives"]:
            u, d = f(x)
            up, down = up + u, down + d
        t.append((up, down))
    return t


def compare(name, one, two, scale):
    share = lambda t, w: scale * sum(t[i][0] for i in w) / max(1e-9, sum(t[i][1] for i in w))
    every = range(len(lands))
    d = sorted(share(one, w) - share(two, w) for w in throws)
    lo, hi = d[25], d[4974]
    print(f"{name}: {share(one, every):.2f} against {share(two, every):.2f}, {share(one, every) - share(two, every):+.2f} [{lo:+.2f}, {hi:+.2f}]{' clear' if lo > 0 or hi < 0 else ''}")
    return lo > 0


def chases(age, reached=None):
    def f(x):
        q = x["asked"]
        if str(age) not in q or (reached and str(reached) not in q):
            return 0, 0
        return sum(1 for c in q[str(age)] if c[0] == 1), len(q[str(age)])
    return f


def later(x):
    return len([t for t in x["caught"] if t > 1000]), sum(x["steps"][2:])


grown = sum("2000" in x["asked"] for s in lands for x in D[s]["law"]["lives"])
full = sum(D[s]["law"]["full"] > 0 for s in lands)
print(len(lands), "lands; grown ones in law:", grown, "; limit of bodies in", full, "; readable:", grown >= 100 and full <= 5)
g = table("law", chases(2000))
birth = compare("grown against the same at birth", g, table("law", chases(0, 2000)), 100)
dice = compare("grown against moves by dice", g, table("random", chases(0)), 100)
none = compare("grown against grown without animals", g, table("none", chases(2000)), 100)
free = compare("grown against grown whose animals ran by dice", g, table("dice", chases(2000)), 100)
compare("grown against grown without curiosity", g, table("still", chases(2000)), 100)
compare("grown against grown with a lying hunger", g, table("liar", chases(2000)), 100)
L = table("law", later)
pays = compare("caught in 1,000 steps after the first 1,000, against never learning", L, table("newborn", later), 1000) & compare("the same against dice", L, table("random", later), 1000)
print("better at hunting:", birth and dice, "| by meeting animals:", birth and dice and none, "| knows how they run:", birth and dice and none and free, "| pays in his life:", pays)
