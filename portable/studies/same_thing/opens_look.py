"""Look 2 (24 Dec 2026): a new sense opens slowly. Old numbers only. Not a test, no rule.   python opens_look.py 6 a|b
Look 1: most of what he loses behind other walls comes from senses that never spoke before: they reach him through weights that are still pure dice. Here a sense opens as he hears it:
what he gets from it is its value times min(1, moments it has spoken in his life / N). The same for every sense, no meaning in it, from birth on.
today; opens 30 (N = 30); opens 100 (N = 100); opens 30 + covered (as in look 1: while he grows up a third of his senses, by dice, is covered for 50 steps at a time)"""
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import walls_look as W

H, R, ARMS = W.H, W.R, ("today", "opens 30", "opens 100", "opens 30 + covered")
WHAT = tuple(w for w in W.WHAT if "switched" not in w)


class Life(W.Life):
    def __init__(self, seed, arm):
        super().__init__(seed, arm)
        self.N, self.n = {"today": 0, "opens 30": 30, "opens 100": 100}.get(arm, 30), np.zeros(32)

    def gate(self):
        return np.minimum(1, self.n / self.N) if self.N else np.ones(32)

    def grow(self, d, what, steps, cover=False):
        ag, w, n, m = self.ag, self.world, 0, np.ones(32)
        w.twin = False

        def see(o):
            return H.Obs(o.senses * m * self.gate(), o.needs, o.done)
        while n < steps:
            w.look, w.good = self.houses[d]
            k = self.k[what] = self.k.get(what, -1) + 1
            o = w.reset(R.room(self.seed, what, k))
            self.n += o.senses != 0
            s = see(o)
            while not o.done and n < steps:
                if cover and n % 50 == 0:
                    m = (self.dice.random(32) >= 1 / 3).astype(float)
                a = ag.act(s)
                o = w.step(a)
                self.n += o.senses != 0
                x = see(o)
                ag.learn(s, a, x)
                s, n = x, n + 1


def bob(seed):
    res = []
    for arm in ARMS:
        L, out, cover = Life(seed, arm), [], "covered" in arm
        for n in (300, 700, 2_000):
            L.grow(0, 0, n, cover)
            out.append(L.test_in(0, L.gate()))
        out.append(L.test_in(2, L.gate()))
        for n in (300, 700):
            L.grow(2, 1, n)
            out.append(L.test_in(2, L.gate()))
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
    print(f"   {'lost behind the other walls (first day minus home)':52s}" + "".join(f"{H.show(H.interval(B[:, i, 3] - B[:, i, 2])):24s}" for i in range(len(ARMS))))
    for j in range(len(WHAT)):
        print(f"   minus today, {WHAT[j]:39s}{'':24s}" + "".join(f"{H.show(H.interval(B[:, i, j] - B[:, 0, j])):24s}" for i in range(1, len(ARMS))))
