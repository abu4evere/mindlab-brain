"""Checks of the rules he can keep, revise or set aside.   python check_keep.py"""
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import keep as K

S, PAST = 4024, K.HERE.parents[1] / "output"


def live(L):
    a = L.go((0,), 0, 3_000)
    return [np.concatenate([a] + [L.go((K.MOVED,), 1, n) for n in (300, 200, 500)]), L.test_in(0)[:, :2], L.test_in(1)[:, :2]]


def lives(which):
    if which in ("today", "counts"):
        return live(K.bob(S, which))
    if which == "soft":                                                  # the lives of look 21, today's Bob: exams there after 1,000, 2,000 more, then home
        L = K.bob(S)
        L.go((0,), 0, 3_000)
        L.go((1,), 1, 1_000)
        return L.test_in(0), L.test_in(1)
    if which in ("one rule, only new days", "a second rule, only new days"):
        L = K.bob(S, "told" if which[0] == "a" else "today")
        a = L.go((0,), 0, 3_000)
        L.only_new_days()
        b = L.go((K.TURNED,), 1, 700)
        return [a, b, L.test_in(K.TURNED)[:, :2], np.array(L.now()[[0, 2]])]
    if which == "copy":
        L = K.bob(S, "told")
        L.go((0,), 0, 1_000)
        a = L.test_in(0)[:, :2]
        L.tell(1)
        w = L.test_in(0)                                                 # told rule 0 in the exam
        L.houses = (L.houses[0], *([L.houses[0]] * 3))                   # house 3 is home too, but he is told rule 1
        return a, w[:, :2], L.test_in(3)
    L = K.bob(S, which)                                                  # revise, separate: the rule at home is turned
    L.go((0,), 0, 3_000)
    n0 = len(L.notes())
    out = [n0]
    for _ in range(15):
        L.go((K.TURNED,), 1, 100)
        if len(L.notes()) > n0:
            break
    m0 = L.ag.memory()[0].copy()
    N = L.notes()
    L.go((K.TURNED,), 1, 300)
    m1 = L.ag.memory()[0]
    return out + [N, L.notes(), m1[:2_900].sum() - m0[:2_900].sum(), m1[len(m0):].sum()]


if __name__ == "__main__":
    J = ("today", "counts", "soft", "one rule, only new days", "a second rule, only new days", "copy", "revise", "separate")
    with ProcessPoolExecutor(6) as ex:
        r = dict(zip(J, ex.map(lives, J)))
    same = lambda a, b: all(np.array_equal(x, y) for x, y in zip(a, b))
    old, mine = np.load(PAST / "wrong_rule" / "rest_look.npy")[1, 0, 0, -3], 100 * r["today"][0][3_000:, 0].mean()
    look21, bal = np.load(PAST / "context" / "read_4024.npy")[0, 0], lambda x: 100 * ((x[:, 0] == 1).mean() - (x[:, 0] == 0).mean())
    res = [("off: the same life as in look 12", abs(old - mine) < 1e-9, f"{mine:.4f}"),
           ("off: the same exams as in look 21 (home and there, 1,000 away)", (bal(r["soft"][0]), bal(r["soft"][1])) == (look21[1], look21[2]), f"{bal(r['soft'][0]):.1f} {bal(r['soft'][1]):.1f}"),
           ("he judges and sorts places, but never acts on it: the same life and exams, every number", same(r["today"], r["counts"]), ""),
           ("a second rule that is an exact copy and relives only the new days = today's Bob who relives only the new days, every number", same(r["one rule, only new days"][:3], r["a second rule, only new days"][:3]) and r["a second rule, only new days"][3].tolist() == [1, 2], f"hunger {100 * r['a second rule, only new days'][1][:, 0].mean():.2f}"),
           ("the copy of a rule takes the exam just like the rule", same(r["copy"][:1], r["copy"][1:2]) and np.array_equal(r["copy"][0], r["copy"][2][:, :2]) and set(r["copy"][2][:, 2]) == {1}, ""),
           ("he revises: his old days are not relived any more", r["revise"][3] == 0 and r["revise"][4] > 0 and 2 in r["revise"][1][:, 1], f"{r['revise'][3]} old, {r['revise'][4]} new"),
           ("he sets a separate rule: his old days go on being relived", r["separate"][3] > 0 and 3 in r["separate"][1][:, 1], f"{r['separate'][3]} old, {r['separate'][4]} new")]
    for name, good, more in res:
        print(f"{'ok  ' if good else 'BAD '} {name}  {more}")
    for w in ("revise", "separate"):
        print(w, "what he did (moment, what, rule, place):", r[w][2].tolist())
    sys.exit(not all(x[1] for x in res))
