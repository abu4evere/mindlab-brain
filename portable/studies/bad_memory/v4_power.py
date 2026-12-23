"""How often would the real test of draft v4 pass, by the rules the council asked for? Pretend tests: Bobs are drawn from the 96 spare Bobs that already lived (1900-1995); no new Bob is born.
400 pretend tests per size and candidate, 1,000 bootstrap draws each (the real test uses 10,000). Same way as again_power.py and council2_checks.py, now for NEW and for BIG + FRESH.
python v4_power.py"""
import json
import sys

import numpy as np

import council2_checks as c

R = json.load(open("D:/mindlab/portable/output/try_again.json")) | json.load(open("D:/mindlab/portable/output/try_big_fresh.json"))
c.ARMS = ("today", "even", "own", "e_fresh", "b_fresh", "o_fresh")
RULES = ("1 more apples", "2 bigger share kept", "3 walls", "4 bites", "5 school -25%", "6 Button World", "ALL SIX", "beats the other brain", "beats EVEN+FRESH", "beats OWN")

if __name__ == "__main__":
    T, g = c.table(R), np.random.default_rng(0)
    n0 = len(T["today"])
    assert n0 == 96
    for n in map(int, sys.argv[1:] or (576,)):
        ok = {a: np.zeros(len(RULES)) for a in ("o_fresh", "b_fresh")}
        for _ in range(400):
            pick, i, one = g.integers(0, n0, n), g.multinomial(n, np.full(n, 1 / n), 1000).astype(float), np.ones((1, n))
            B, M = ({a: c.rates(T[a][pick], j) for a in c.ARMS} for j in (i, one))
            low = lambda a, z, k: np.percentile(B[a][k] - B[z][k], 2.5)  # noqa: E731
            guard = lambda a, k: np.percentile(B[a][k] - B["today"][k], 97.5) < 14 and M[a][k][0] <= M["today"][k][0]  # noqa: E731
            for a, z in (("o_fresh", "b_fresh"), ("b_fresh", "o_fresh")):
                six = [low(a, "today", "ap_b") > 0, low(a, "today", "kept") > 0, guard(a, "wall"), guard(a, "bite"), low(a, "today", "ap_s") / M["today"]["ap_s"][0] > -.25, low(a, "today", "bw") > -5]
                ok[a] += [*six, all(six), low(a, z, "ap_b") > 0, low(a, "e_fresh", "ap_b") > 0, low(a, "own", "ap_b") > 0]
        for a, v in ok.items():
            print(f"{n} Bobs, {a}:", " | ".join(f"{k} {x / 4:.0f}%" for k, x in zip(RULES, v)))
