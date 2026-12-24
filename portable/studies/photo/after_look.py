"""Looks after the result of part 1 (23 Dec 2026). Not planned, no rule: they only help to choose what to draft next.

  python after_look.py

1. OLD SELF: the picture opens one of his 30 old copies. What if it opened one from the right house, and what if not?
2. PHOTO, 16,000 moments: rooms at home by how many of the 100 picked runs were really from home.
3. Every way after 16,000 moments: among the rooms where he bit, how many first bites were right? (50% = he knows nothing)"""
import numpy as np

import run_photo as Q
from run_photo import P
from analyse_houses import interval, show

S = list(Q.SEEDS)
L = [Q.load(Q.OUT, s) for s in S]


def shares(r):
    return [100 * np.mean(r[:, 9] == b) for b in (1, 0, -1)] if len(r) else [np.nan] * 3


print("1. OLD SELF: rooms by the house of the copy that was opened (all Bobs together; good/bad/none)")
for d in (0, 1):
    right = []
    for hit in (True, False):
        r = np.concatenate([x[0][(x[0][:, 0] == P.OLDSELF) & (x[0][:, 5] == d) & (((x[0][:, 4] < x[4]["first"] // P.PIECE) == (d == 0)) == hit)] for x in L])
        right.append(len(r))
        print(f"   rooms in {'AB'[d]}, copy from the {'right' if hit else 'wrong'} house: {len(r)} rooms,", "/".join(f"{v:.0f}" for v in shares(r)), f"balance {shares(r)[0] - shares(r)[1]:.1f}")
    print(f"   -> the picture opened the right house in {100 * right[0] / sum(right):.0f}% of the rooms in {'AB'[d]}")

print("\n2. PHOTO at home, 16,000 moments: rooms by the share of picked runs from home (all Bobs together)")
rows = []
for r, _, who, picks, info in L:
    home = {tuple(w[1:]): np.mean(p[p >= 0] < info["first"]) for w, p in zip(who, picks) if w[0] == P.PHOTO}
    x = r[(r[:, 0] == P.PHOTO) & (r[:, 4] == 16_000) & (r[:, 5] == 0)]
    rows += [(home[tuple(q[1:4])], q[9]) for q in x]
rows = np.array(rows)
for lo, hi in ((0, .25), (.25, .5), (.5, .75), (.75, .9), (.9, 1.01)):
    x = rows[(rows[:, 0] >= lo) & (rows[:, 0] < hi)][:, 1]
    print(f"   {100 * lo:.0f}-{min(100, 100 * hi):.0f}% from home: {len(x)} rooms, good {100 * np.mean(x == 1):.0f}, bad {100 * np.mean(x == 0):.0f}, none {100 * np.mean(x == -1):.0f}, balance {100 * (np.mean(x == 1) - np.mean(x == 0)):.1f}")

print("\n3. Right among the first bites, Bob by Bob (home; B)")
for w, m in [(P.NONE, 0)] + [(w, 16_000) for w in (P.ANY, P.OLDEST, P.PIECES, P.HALVES, P.PHOTO, P.SHUFFLED, P.TOLD, P.WRONG)] + [(P.OLDSELF, None)]:
    v = []
    for r, *_ in L:
        x = r[(r[:, 0] == w) & ((r[:, 4] == m) if m is not None else True) & (r[:, 9] >= 0)]
        v.append([100 * np.mean(x[x[:, 5] == d][:, 9] == 1) for d in (0, 1)])
    v = np.array(v)
    print(f"   {P.WAYS[w]:12s}", show(interval(v[:, 0])), "; ", show(interval(v[:, 1])))
