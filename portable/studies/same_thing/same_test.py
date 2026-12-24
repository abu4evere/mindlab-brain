"""Does Bob know the same food behind other walls? The lives and exams of one Bob, for every arm.
  python same_test.py pilot 6      old numbers (4000-4023), prints a table; decides how strong the old known way (decay) may be
Arms (one Bob each, the same seed, the same rooms):
  today     the Bob we have
  fades     the weights of a sense that has never spoken in his life shrink by 1 in 1,000 each step
  decay     the old known way: the weights of ALL senses shrink a bit each step, always (`pilot`: three strengths)
  both      today's Bob, but he grew up behind both kinds of walls, a room of each in turn: these walls are not new to him
Every arm grows up for 3,000 steps with the home rule. Then two roads, each from the same grown Bob:
  same rule    the other walls, the same foods are good: exams on the first day, after 300 and 1,000 steps; then an exam at home
  turned rule  the other walls, the other food is good: exams after 300 and 1,000 steps; bites counted
Exams: 20 rooms, each with the two foods exchanged as well (40), up to the first bite, learning off, the same rooms for every arm."""
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import walls_look as W

H, R = W.H, W.R
HOME, SAME, TURNED = 0, 2, 1  # houses: (his walls, his rule), (other walls, his rule), (other walls, other rule)
GROW, AGES = 3_000, (0, 300, 1_000)


class Life(W.Life):
    def __init__(self, seed, arm, strength=0.0):
        super().__init__(seed, "today")
        self.kind, self.n = arm, np.zeros(32)
        ad = self.ag._bundles[0].adapter
        self.wires = ad.params["inp.W"], ad.slow_inp["W"]
        self.keep = 0.999 if arm == "fades" else 1 - strength

    def go(self, houses, what, steps):
        """Normal lives, room after room, in the houses of the list in turn. Returns good and bad bites step by step."""
        ag, w, n, bites = self.ag, self.world, 0, []
        w.twin = False
        while n < steps:
            k = self.k[what] = self.k.get(what, -1) + 1
            w.look, w.good = self.houses[houses[k % len(houses)]]
            o = w.reset(R.room(self.seed, what, k))
            self.n += o.senses != 0
            while not o.done and n < steps:
                a = ag.act(o)
                x = w.step(a)
                self.n += x.senses != 0
                ag.learn(o, a, x)
                if self.kind in ("fades", "decay"):
                    s = self.n == 0 if self.kind == "fades" else slice(None)
                    for m in self.wires:
                        m[:32][s] *= self.keep
                bites.append(-1 if w.ate < 0 else int(w.ate == w.good))
                o, n = x, n + 1
        return bites


def road(seed, arm, strength, house, what):
    """He grows up, then lives in `house`. Exams there at AGES, and at home before and after."""
    L = Life(seed, arm, strength)
    new = L.test_in(HOME), L.test_in(SAME)
    L.go((HOME, SAME) if arm == "both" else (HOME,), 0, GROW)
    out, bites = [L.test_in(HOME)], []
    off = L.test_in(house, (L.n > 0).astype(float))
    for i, t in enumerate(AGES):
        if t:
            bites += L.go((house,), what, t - AGES[i - 1])
        out.append(L.test_in(house))
    out.append(L.test_in(HOME))
    return np.array(out), np.array(bites), np.array([*new, off])


def dice(seed, house):
    """Random moves in the same exam rooms."""
    L, g, out = W.H.R, np.random.default_rng([seed, 97]), []
    b = H.TwoHouses()
    for k in range(R.ROOMS):
        for t in (False, True):
            (b.look, b.good), b.twin = Life.homes3(seed)[house], t
            o, r, n = b.reset(R.room(seed, 3, k)), -1, 0
            while not o.done and r < 0:
                o, n = b.step(int(g.integers(3))), n + 1
                if b.ate >= 0:
                    r = int(b.ate == b.good)
            out.append((r, n))
    return np.array(out)


def homes3(seed):
    (look, good), b = R.homes(seed)
    return (look, good), b, (1 - look, good)


Life.homes3 = staticmethod(homes3)


def balance(x):
    return 100 * ((x[..., 0] == 1).mean(-1) - (x[..., 0] == 0).mean(-1))


def one(job):
    seed, arm, strength = job
    a, ab, extra = road(seed, arm, strength, SAME, 1)
    b, bb, _ = road(seed, arm, strength, TURNED, 1)
    assert np.array_equal(a[0], b[0])  # the same grown Bob on both roads
    return balance(a), balance(b), ab, bb, balance(extra)


if __name__ == "__main__" and sys.argv[1] == "pilot":
    seeds = range(4000, 4024)
    arms = [("today", 0), ("fades", 0), ("decay", 1e-3), ("decay", 3e-4), ("decay", 1e-4), ("both", 0)]
    jobs = [(s, *a) for a in arms for s in seeds]
    with ProcessPoolExecutor(int(sys.argv[2])) as ex:
        res = list(ex.map(one, jobs, chunksize=2))
    n = len(seeds)
    T = {f"{a[0]} {a[1]:g}" if a[1] else a[0]: [np.array([r[q] for r in res[i * n:(i + 1) * n]]) for q in range(5)] for i, a in enumerate(arms)}
    print(f"{n} old Bobs ({seeds[0]}-{seeds[-1]}). Balance: good minus bad first bites per 100 rooms, middle [95%]")
    names = ("at home, grown up", "other walls, same rule, first day", "   after 300 steps there", "   after 1,000 steps there", "home again")
    print(f"   {'':48s}" + "".join(f"{a:22s}" for a in T))
    for j, name in enumerate(names):
        print(f"   {name:48s}" + "".join(f"{H.show(H.interval(v[0][:, j])):22s}" for v in T.values()))
    for j, name in enumerate(("newborn at home", "newborn behind the other walls", "grown up, other walls, never-used senses off")):
        print(f"   {name:48s}" + "".join(f"{H.show(H.interval(v[4][:, j])):22s}" for v in T.values()))
    for j, name in enumerate(("", "other walls, turned rule, first day", "   after 300 steps there", "   after 1,000 steps there", "home again")):
        if name:
            print(f"   {name:48s}" + "".join(f"{H.show(H.interval(v[1][:, j])):22s}" for v in T.values()))
    for q, name in ((2, "same rule"), (3, "turned rule")):
        for t in (300, 1_000):
            print(f"   {f'{name}: good / bad bites in the first {t} steps':48s}" + "".join(f"{f'{(v[q][:, :t] == 1).sum(1).mean():.1f} / {(v[q][:, :t] == 0).sum(1).mean():.1f}':22s}" for v in T.values()))
    print("   minus today")
    t = T["today"]
    for r, road_name in ((0, "same rule"), (1, "turned rule")):
        for j, name in enumerate(names):
            if r == 0 or j:
                print(f"   {road_name + ', ' + name.strip():48s}{'':22s}" + "".join(f"{H.show(H.interval(v[r][:, j] - t[r][:, j])):22s}" for k, v in T.items() if k != "today"))
    for h, name in ((HOME, "random moves at home"), (SAME, "random moves, other walls")):
        print(f"   {name:48s}" + H.show(H.interval(np.array([balance(dice(s, h)) for s in seeds]))))
