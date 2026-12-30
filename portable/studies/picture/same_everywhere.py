"""In the growing land a Bob of everywhere.py lives exactly the life of the Bob of adds.py.   python same_everywhere.py [way]"""
import sys
import numpy as np
import picture as P
import adds as A
import everywhere as W
P.prey.BEASTS.update(P.B.NUMBERS, first=20)
out = []
for K in (A, W):
    P.A = K
    land, ags, trace = P.Q.Still(78, 5, P.B.More()), {}, []
    for b in land.bodies:
        ags[b.k] = K.born(P.FIRST_PARENT, 5_780_000 + b.k, "alone", "raw" if b.k == 1 else "usual")
        ags[b.k].adds.mixed = np.random.default_rng(5) if b.k == 2 else None
        ags[b.k].attach(b)
    now = {b.k: b._obs() for b in land.bodies}
    for t in range(420):
        who = list(land.bodies)
        m = [ags[b.k].act(now[b.k]) for b in who]
        land.step(m)
        for b, a in zip(who, m):
            o = b._obs()
            if not b.ended:
                ags[b.k].learn(now[b.k], a, o)
            now[b.k] = o
        trace += m + [b.hunger for b in who]
    out.append((np.array(trace), [ags[k].adds.R for k in (0, 1, 2)]))
print("the same life as in adds.py:", len(out[0][0]) == len(out[1][0]) and (out[0][0] == out[1][0]).all(), "| the same lines:", all((a == b).all() for a, b in zip(out[0][1], out[1][1])))
