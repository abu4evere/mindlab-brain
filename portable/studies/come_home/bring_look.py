"""Look 4 (23 Dec 2026): something worth bringing home. Old numbers 4024-4047, born again into the little world of four_foods.py. Not a test, no rule.
  python bring_look.py 6

At home (3,000 steps) there are X and Y. Then he lives in B (6,000 steps): X and Y are the other way round there, and there are two new foods, V and W, one good, one bad, the same everywhere.
Then he comes home, and now V and W are there too. Two exams at home: the old foods, and the new foods."""
import copy
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import home as H
from four_foods import FourFoods

R, HOME, AWAY = H.R, 3_000, 6_000
OLD, NEW, BOTH = (0, 1), (2, 3), (0, 1, 2, 3)
ARMS = ("the old self, as he left", "today's Bob, back from B", "the old self gets B's days, everything in them", "the old self gets B's days, we hide the bites that contradict home", "new foods at home, never away")


class Life(H.Life):
    def __init__(self, seed):
        self.seed, self.houses, self.moves, self.k = seed, R.homes(seed), [], {}
        self.world, self.test = (FourFoods(good_new=seed // 4 % 2) for _ in range(2))
        self.L, self.ag = H.lib(), H.brain.Bob("today", seed)
        for f, a in ((self.L.pb_guest, [H.C.c_void_p, H.C.c_int, H.C.c_int]),):
            f.restype, f.argtypes = None, a
        assert self.ag.attach(self.world) == 0

    def live(self, d, what, steps, kinds):
        ag, w, film, n = self.ag, self.world, [], 0
        w.twin, w.kinds = False, kinds
        while n < steps:
            w.look, w.good = self.houses[d]
            k = self.k[what] = self.k.get(what, -1) + 1
            o = w.reset(R.room(self.seed, what, k))
            while not o.done and n < steps:
                a = ag.act(o)
                x = w.step(a)
                ag.learn(o, a, x)
                film.append((o.senses, float(o.needs[0]), a, x.senses, float(x.needs[0]), w.ate))
                o, n = x, n + 1
        return film

    def given(self, film, hide):
        """Days another self of his lived, given to him moment by moment. hide: kinds whose bites he only sees; the hunger he feels is then counted on without them."""
        ag, real, g, last = self.ag, self.ag.plan_fn, self.L.pb_guest, None
        self.L.pb_lesson(ag._c, 0, 0), self.L.pb_ways(ag._c, 0, 1)
        for s, n, a, s2, n2, ate in film:
            if last is None or n != last:  # a new life
                h = n
            last, feel = n2, ate not in hide
            h2 = min(0.99, max(0.0, h + (n2 - n if feel else 1 / 200)))
            ag.plan_fn = lambda *_, a=a: (a, 0)
            g(ag._c, 1, int(feel))
            o = H.Obs(s, np.array([h]), False)
            assert ag.act(o) == a
            ag.learn(o, a, H.Obs(s2, np.array([h2]), False))
            h = h2
        g(ag._c, 0, 1)
        ag.plan_fn = real

    def exam(self, kinds, d=0):
        self.test.kinds = kinds
        w, day, out = self.self_now(), self.day(), []
        if not hasattr(self, "c"):
            self.c = H.brain.Bob("today", self.seed)
            assert self.c.attach(self.test) == 0
            self.c.learning = False
        c, b = self.c, self.test
        for q in H.ALL:
            for n, a in c.parts(0)[q].items():
                a[...] = w[q][n]
        for k in range(R.ROOMS):
            for t in (False, True):
                for q, v in day[0].items():
                    setattr(c, q, copy.deepcopy(v))
                c.rng.bit_generator.state = copy.deepcopy(day[1])
                (b.look, b.good), b.twin = self.houses[d], t
                o, r, n = b.reset(R.room(self.seed, 3, k)), -1, 0
                while not o.done and r < 0:
                    o, n = b.step(c.act(o)), n + 1
                    if b.ate >= 0:
                        r = int(b.right(b.ate))
                out.append((r, n))
        return np.array(out)


def bob(seed):
    out = []

    def new():
        L = Life(seed)
        L.live(0, 0, HOME, OLD)
        return L

    def put(L):
        out.append((L.exam(OLD), L.exam(NEW)))

    put(new())
    L = new()
    film = L.live(1, 1, AWAY, BOTH)
    put(L)
    for hide in ((), OLD):
        L = new()
        L.given(film, hide)
        put(L)
    L = new()
    L.live(0, 2, AWAY, BOTH)
    put(L)
    return np.array(out)


if __name__ == "__main__":
    with ProcessPoolExecutor(int(sys.argv[1])) as ex:
        X = np.array(list(ex.map(bob, range(4024, 4048))))  # Bob, arm, exam, room, (first bite, steps)
    B = np.array([[[H.balance(e) for e in a] for a in x] for x in X])
    print(f"{len(X)} Bobs. Two exams at home, 40 rooms each. Balance = good minus bad first bites per 100 rooms.")
    for i, name in enumerate(ARMS):
        r = X[:, i, :, :, 0]
        print(f"   {name:68s} old foods {H.show(H.interval(B[:, i, 0])):22s} new foods {H.show(H.interval(B[:, i, 1])):22s} both {H.show(H.interval(B[:, i].mean(1))):22s} no bite {100 * np.mean(r[:, 0] == -1):2.0f} / {100 * np.mean(r[:, 1] == -1):2.0f}")
    print("   hidden bites minus the old self, both exams:", H.show(H.interval((B[:, 3] - B[:, 0]).mean(1))), "  minus everything given:", H.show(H.interval((B[:, 3] - B[:, 2]).mean(1))))
