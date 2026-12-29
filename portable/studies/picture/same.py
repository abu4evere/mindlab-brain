"""Does a Bob in this study's engine, and a Bob on whom the new part only looks, live exactly the life he lived before?   python same.py"""
import sys
import numpy as np
import adds as A
sys.path.insert(0, str(A.HERE.parent / "new_acl"))
import bob_hunts as B
from build import born as old, FIRST_PARENT

out = []
for make in (old, lambda b, s: A.born(b, s, "own"), lambda b, s: A.born(b, s, "watch")):
    B.prey.BEASTS.update(B.NUMBERS, first=20)
    land, ags, trace = B.Wild(78, 4, B.More()), {}, []
    for b in land.bodies:
        ags[b.k] = make(FIRST_PARENT, 5_780_000 + b.k)
        if hasattr(ags[b.k], "adds"):
            ags[b.k].adds.scores_ = ags[b.k].adds.gain
            ags[b.k].adds.gain = lambda: 0.0                                # looks on: laid every 50 steps, not used
        ags[b.k].attach(b)
    now = {b.k: b._obs() for b in land.bodies}
    for t in range(260):
        who = list(land.bodies)
        m = [ags[b.k].act(now[b.k]) for b in who]
        land.step(m)
        for b, a in zip(who, m):
            o = b._obs()
            if not b.ended:
                ags[b.k].learn(now[b.k], a, o)
            now[b.k] = o
        trace += m + [b.hunger for b in who]
    out.append((np.array(trace), ags[land.bodies[0].k].h.copy(), str(type(ags[land.bodies[0].k]._L))))
for o in out[1:]:
    print("the same life:", len(o[0]) == len(out[0][0]) and (o[0] == out[0][0]).all() and (o[1] == out[0][1]).all())
