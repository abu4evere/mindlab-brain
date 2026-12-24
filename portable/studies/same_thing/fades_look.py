"""Look 3 (24 Dec 2026): why is the gain of look 2 gone after 300 steps? Old numbers only. Not a test, no rule.   python fades_look.py 6 a|b
My explanation: when a new sense opens, its weights are still dice, so the same noise comes, only later. If that is right, it should help when unused wires FADE:
the weights of a sense that has never spoken in his life shrink by 1 in 1,000 every step (after 3,000 steps a twentieth is left). When the sense speaks for the first time the fading stops, and it learns from almost nothing.
today; opens 30 (look 2); fades. Also asked: does he still know his home after 1,000 steps behind the other walls?"""
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import opens_look as O

W, H, R, ARMS = O.W, O.H, O.R, ("today", "opens 30", "fades")
WHAT = ("at home, 1,000 steps old", "at home, 3,000 steps old", "other walls, first day", "other walls, after 100 steps there", "other walls, after 300 steps there", "other walls, after 1,000 steps there", "home again, after 1,000 steps there")


class Life(O.Life):
    def __init__(self, seed, arm):
        super().__init__(seed, "today" if arm == "fades" else arm)
        if arm == "fades":
            ad, real = self.ag._bundles[0].adapter, self.ag.learn
            wires = ad.params["inp.W"], ad.slow_inp["W"]

            def learn(o, a, x):
                real(o, a, x)
                for w in wires:
                    w[:32][self.n == 0] *= 0.999
            self.ag.learn = learn


def bob(seed):
    res = []
    for arm in ARMS:
        L, out = Life(seed, arm), []
        for n in (1_000, 2_000):
            L.grow(0, 0, n)
            out.append(L.test_in(0, L.gate()))
        out.append(L.test_in(2, L.gate()))
        for n in (100, 200, 700):
            L.grow(2, 1, n)
            out.append(L.test_in(2, L.gate()))
        out.append(L.test_in(0, L.gate()))
        res.append(out)
    return np.array(res)


if __name__ == "__main__":
    seeds = range(4024, 4048) if sys.argv[2] == "a" else range(4000, 4024)
    with ProcessPoolExecutor(int(sys.argv[1])) as ex:
        X = np.array(list(ex.map(bob, seeds)))
    B = 100 * ((X[..., 0] == 1).mean(-1) - (X[..., 0] == 0).mean(-1))
    print(f"{len(X)} Bobs ({seeds[0]}-{seeds[-1]}). The same foods, the same rule. Balance = good minus bad first bites per 100 rooms.")
    print(f"   {'':52s}" + "".join(f"{a:24s}" for a in ARMS))
    for j, name in enumerate(WHAT):
        print(f"   {name:52s}" + "".join(f"{H.show(H.interval(B[:, i, j])):24s}" for i in range(len(ARMS))))
    for j in range(len(WHAT)):
        print(f"   minus today, {WHAT[j]:39s}{'':24s}" + "".join(f"{H.show(H.interval(B[:, i, j] - B[:, 0, j])):24s}" for i in range(1, len(ARMS))))
