"""Does Bob know the same thing in another place? Look 1 (24 Dec 2026). Old numbers only, our two-houses world. Not a test, no rule.
  python walls_look.py 6 a|b      a = 4024-4047, b = 4000-4023

He grows up at home (3,000 steps). Then the same foods with the same rule stand behind the OTHER walls, which he has never seen. How much does he still know (learning off)? And how fast is he
at home there when he goes on living and learning (300 and 1,000 steps)? A newborn needs as long as he needed at home.
today    the Bob we have
quiet    born with silent senses: the weights from the senses into him start at 0 instead of by dice. A sense that never says anything never gets a weight, so new walls stay silent by themselves
covered  while he grows up a third of his senses, drawn by dice again every 50 steps, is covered. In exams and in the new place nothing is covered"""
import copy
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "come_home"))
import home as H  # noqa: E402

R, HOME, ARMS = H.R, 3_000, ("today", "quiet", "covered")
WHAT = ("at home, 300 steps old", "at home, 1,000 steps old", "at home, 3,000 steps old", "other walls, first day", "other walls, first day, senses that never spoke switched off", "other walls, after 300 steps there", "other walls, after 1,000 steps there")


class Life(H.Life):
    def __init__(self, seed, arm):
        super().__init__(seed)
        (look, good), b = self.houses
        self.houses, self.arm, self.ever = ((look, good), b, (1 - look, good)), arm, np.zeros(32, bool)
        self.dice = np.random.default_rng([seed, 41])
        if arm == "quiet":
            ad = self.ag._bundles[0].adapter
            ad.params["inp.W"][...] = 0
            ad.slow_inp["W"][...] = 0

    def grow(self, d, what, steps, cover=False):
        ag, w, n, m = self.ag, self.world, 0, np.ones(32)
        w.twin = False
        see = lambda o: H.Obs(o.senses * m, o.needs, o.done)
        while n < steps:
            w.look, w.good = self.houses[d]
            k = self.k[what] = self.k.get(what, -1) + 1
            o = w.reset(R.room(self.seed, what, k))
            while not o.done and n < steps:
                if cover and n % 50 == 0:
                    m = (self.dice.random(32) >= 1 / 3).astype(float)
                self.ever |= o.senses != 0
                a = ag.act(see(o))
                x = w.step(a)
                ag.learn(see(o), a, see(x))
                o, n = x, n + 1

    def test_in(self, d, mask=None):
        if not hasattr(self, "c"):
            self.c = H.brain.Bob("today", self.seed)
            assert self.c.attach(self.test) == 0
            self.c.learning = False
        c, b, day, out, m = self.c, self.test, self.day(), [], np.ones(32) if mask is None else mask
        for q, w in self.self_now().items():
            for n, a in c.parts(0)[q].items():
                a[...] = w[n]
        for k in range(R.ROOMS):
            for t in (False, True):
                for q, v in day[0].items():
                    setattr(c, q, copy.deepcopy(v))
                c.rng.bit_generator.state = copy.deepcopy(day[1])
                (b.look, b.good), b.twin = self.houses[d], t
                o, r, n = b.reset(R.room(self.seed, 3, k)), -1, 0
                while not o.done and r < 0:
                    o, n = b.step(c.act(H.Obs(o.senses * m, o.needs, o.done))), n + 1
                    if b.ate >= 0:
                        r = int(b.ate == b.good)
                out.append((r, n))
        return np.array(out)


def bob(seed):
    res = []
    for arm in ARMS:
        L, out = Life(seed, arm), []
        for n in (300, 700, 2_000):
            L.grow(0, 0, n, arm == "covered")
            out.append(L.test_in(0))
        out += [L.test_in(2), L.test_in(2, L.ever.astype(float))]
        for n in (300, 700):
            L.grow(2, 1, n)
            out.append(L.test_in(2))
        res.append(out)
    return np.array(res)


if __name__ == "__main__":
    seeds = range(4024, 4048) if sys.argv[2] == "a" else range(4000, 4024)
    with ProcessPoolExecutor(int(sys.argv[1])) as ex:
        X = np.array(list(ex.map(bob, seeds)))  # Bob, arm, what, room, (first bite, steps)
    B = 100 * ((X[..., 0] == 1).mean(-1) - (X[..., 0] == 0).mean(-1))
    print(f"{len(X)} Bobs ({seeds[0]}-{seeds[-1]}). The same foods, the same rule. Balance = good minus bad first bites per 100 rooms.")
    print(f"   {'':62s}" + "".join(f"{a:24s}" for a in ARMS))
    for j, name in enumerate(WHAT):
        print(f"   {name:62s}" + "".join(f"{H.show(H.interval(B[:, i, j])):24s}" for i in range(len(ARMS))))
    print(f"   {'lost behind the other walls (first day minus home)':62s}" + "".join(f"{H.show(H.interval(B[:, i, 3] - B[:, i, 2])):24s}" for i in range(len(ARMS))))
    for j in (2, 3, 5, 6):
        print(f"   minus today, {WHAT[j]:49s}{'':24s}" + "".join(f"{H.show(H.interval(B[:, i, j] - B[:, 0, j])):24s}" for i in range(1, len(ARMS))))
    print(f"   {'no bite, at home / first day behind the other walls':62s}" + "".join(f"{100 * np.mean(X[:, i, 2, :, 0] == -1):3.0f}% / {100 * np.mean(X[:, i, 3, :, 0] == -1):3.0f}%{'':13s}" for i in range(len(ARMS))))
