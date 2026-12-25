"""The 15 Bobs of look 23 who did not take the old rule out reliably: what happened in the exam rooms at home after 6,000 steps away? Only place, rule and records, not what they ate.   python why_look.py [fair]"""
import copy
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import settle as S

WHO = (4050, 4051, 4052, 4056, 4058, 4064, 4070, 4073, 4075, 4077, 4078, 4082, 4089, 4093, 4095)


def one(a):
    seed, fair = a
    L = S.bob(seed, "separate", fair)
    L.go((0,), 0, 3_000)
    home = int(L.now()[3])
    L.go((1,), 1, 6_000)
    t, use = S.trusts(L), int(L.now()[0])
    L.test_in(0)                                                          # makes the copy who takes the exam
    c, b, day, now, seen = L.c, L.test, L.day(), np.zeros(5, np.int64), Counter()
    L.L.pb_rules_copy(L.ag._c, c._c)
    for k in range(20):
        for q, v in day[0].items():
            setattr(c, q, copy.deepcopy(v))
        c.rng.bit_generator.state = copy.deepcopy(day[1])
        L.L.pb_day(L.ag._c, c._c)
        (b.look, b.good), b.twin = L.houses[0], False
        o = b.reset(S.H.R.room(seed, 3, k))
        for i in range(3):
            o = b.step(c.act(o))
        L.L.pb_now(c._c, now.ctypes.data)
        seen[int(now[1]), int(now[0])] += 1
    return use, home, t, seen


if __name__ == "__main__":
    fair = int("fair" in sys.argv)
    with ProcessPoolExecutor(6) as ex:
        for s, (use, home, t, seen) in zip(WHO, ex.map(one, [(s, fair) for s in WHO])):
            n = (t.shape[1] - 2) // 2
            print(f"{s}: rule in use {use} of {n}, home places 0..{home - 1}; after 3 steps at home (place, rule: rooms) {dict(seen)}")
            for p in sorted({p for p, _ in seen}):
                print(f"      place {p}: there {int(t[p, 0])} times; " + ", ".join(f"rule {r} {int(t[p, 3 + 2 * r])}/{int(t[p, 2 + 2 * r])}" for r in range(n)))
