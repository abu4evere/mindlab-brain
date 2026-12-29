"""Asked after the count (29 Dec 2026, 17:18), no line of ours: is the smell of a thing 5 steps away enough to find it? A walker written by us with Bob's own two nostrils and nothing else, in the very same questions at birth. It knows which smell to follow (Bob has to learn that): to the side that smells more of it; if it smells less than a step ago, it turns.   python reach_nose.py 900 948"""
import sys

import numpy as np
import prey
import reach as Q


def by_nose(thing):
    def mover(me):
        smell, last = me.land.beast_smell if thing == "animal" else me.land.pattern[me.land.good], [0.0]

        def move(o):
            l, r = o.senses[:2 * Q.B.KINDS].reshape(2, Q.B.KINDS) @ smell
            less, last[0] = l + r < last[0], l + r
            return 0 if l > r * (1 if less else 1.05) else 2 if r > l * (1 if less else 1.05) else 1
        return move
    return mover


prey.BEASTS.update(Q.B.NUMBERS, first=20)
S = {t: np.zeros(12) for t in Q.THINGS[:2]}
n = 0
for s in range(int(sys.argv[1]), int(sys.argv[2])):
    land = Q.Still(s, Q.B.FIRST, Q.B.More())
    for b in land.bodies[:2]:                                               # two starting bodies a land are enough: 1,920 questions for each number
        n += 1
        for t in S:
            S[t] += Q.reach(land, b, by_nose(t))
for i, t in enumerate(S):
    print(f"by nose alone, {t:7s} from 1, 2, 3, 5: of 100 " + "  ".join(f"{100 * v / (Q.TIMES * n):.1f}" for v in S[t][4 * i:4 * i + 4]) + "   the same walk with nothing there: " + "  ".join(f"{100 * v / (Q.TIMES * n):.1f}" for v in S[t][8:]))
