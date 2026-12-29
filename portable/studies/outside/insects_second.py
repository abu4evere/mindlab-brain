"""The race of memory_outside_v12.md counted a second time, from the kept answers only, without the first program. Written before any result of the race was read.
  python insects_second.py <folder with long/1200.npz ...> <the csv>"""
import csv
import sys
from pathlib import Path
from statistics import mean

import numpy as np

folder, table = Path(sys.argv[1]), sys.argv[2]
names = [float(line[-1]) for line in csv.reader(open(table))]
N, FIRST, TURN, NETS = len(names), 2000, 26568, list(range(1200, 1208))
assert N == 79986, N
long_row, i = [False] * N, 0
while i < N:                                                                # rows of 20 or more of one name
    j = i
    while j < N and names[j] == names[i]:
        j += 1
    if j - i >= 20:
        long_row[i:j] = [True] * (j - i)
    i = j
long_row = np.array(long_row)


def answers(way):
    return [np.load(folder / way / f"{s}.npz")["right"].astype(int) for s in (NETS[:1] if way == "sam" else NETS)]


def interval(values, seed):
    g, v = np.random.default_rng(seed), np.asarray(values)
    m = np.sort([v[g.integers(0, len(v), len(v))].mean() for _ in range(20000)])
    return m[100], m[-101]


A = {w: answers(w) for w in ("long", "all", "plain", "throw", "recent", "sam", "nse")}
for rows in (True, False):
    use = np.ones(N, bool) if rows else ~long_row
    print("\nALL MOMENTS" if rows else "\nWITHOUT LONG ROWS")
    for w, a in A.items():
        cut = lambda lo, hi: round(100 * mean(float(r[lo:hi][use[lo:hi]].mean()) for r in a), 2)
        print(f"{w:7s} from the first {cut(0, N)}  whole {cut(FIRST, N)}  new {cut(FIRST, TURN)}  known again {cut(TURN, N)}")
    for w in list(A)[1:]:
        for part, lo, hi in (("whole", FIRST, N), ("new", FIRST, TURN), ("known again", TURN, N)):
            B = A[w] * len(NETS) if w == "sam" else A[w]
            d = [100 * (a.astype(float) - b) for a, b in zip(A["long"], B)]
            per_net = [x[lo:hi][use[lo:hi]].mean() for x in d]
            both, blocks = np.mean(d, 0), []
            for c in range(0, N, 2000):
                k = np.arange(max(c, lo), min(c + 2000, hi))
                k = k[use[k]]
                if len(k) >= 200:
                    blocks.append(both[k].mean())
            n, b = interval(per_net, 11), interval(blocks, 12)
            word = "clearly better" if n[0] > 0 and b[0] > 0 else "clearly worse" if n[1] < 0 and b[1] < 0 else "open"
            print(f"  long - {w:7s}{part:12s}{np.mean(per_net):+6.2f}  nets {n[0]:+.2f} {n[1]:+.2f}  stretches ({len(blocks)}) {b[0]:+.2f} {b[1]:+.2f}  {word}")
