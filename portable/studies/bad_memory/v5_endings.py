"""The council's decision table (round 3): how often would each ending of the real test come up? Pretend tests from the 96 spare Bobs that already lived; no new Bob is born.
300 pretend tests, 1,000 draws each. python v5_endings.py 960 1 ; python v5_endings.py 576 2 (size, start of the random numbers)"""
import json
import sys
from collections import Counter

import numpy as np

import council2_checks as c

R = json.load(open("D:/mindlab/portable/output/try_again.json")) | json.load(open("D:/mindlab/portable/output/try_big_fresh.json"))
c.ARMS = ("today", "b_fresh", "o_fresh")

if __name__ == "__main__":
    T, n, g, ends = c.table(R), int(sys.argv[1]), np.random.default_rng(int(sys.argv[2])), Counter()
    for _ in range(300):
        pick, i, one = g.integers(0, 96, n), g.multinomial(n, np.full(n, 1 / n), 1000).astype(float), np.ones((1, n))
        B, M = ({a: c.rates(T[a][pick], j) for a in c.ARMS} for j in (i, one))
        low = lambda a, z, k: np.percentile(B[a][k] - B[z][k], 2.5)  # noqa: E731
        guard = lambda a, k: np.percentile(B[a][k] - B["today"][k], 97.5) < 14 and M[a][k][0] <= M["today"][k][0]  # noqa: E731
        six = lambda a: all([low(a, "today", "ap_b") > 0, low(a, "today", "kept") > 0, guard(a, "wall"), guard(a, "bite"), low(a, "today", "ap_s") / M["today"]["ap_s"][0] > -.25, low(a, "today", "bw") > -5])  # noqa: E731
        ends["NEW passes" if six("o_fresh") else "NEW fails", "BIG passes" if six("b_fresh") else "BIG fails",
             "NEW above BIG" if low("o_fresh", "b_fresh", "ap_b") > 0 else "BIG above NEW" if low("b_fresh", "o_fresh", "ap_b") > 0 else "open"] += 1
    print(n, "Bobs:", "; ".join(f"{', '.join(k)}: {v / 3:.0f}%" for k, v in ends.most_common()))
