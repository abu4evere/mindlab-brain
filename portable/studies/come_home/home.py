"""Can he come home better than he left? Tools for the looks (23 Dec 2026). A Bob lives, or he is shown a life that is written down, and an exam at home by a copy of him."""
import copy
import ctypes as C
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "two_houses"), str(HERE.parent / "forgetting_cure")]
import run_houses as R  # noqa: E402  first: it sets the threads
import brain  # noqa: E402
from analyse_houses import interval, show  # noqa: E402,F401
from portable.body import Obs  # noqa: E402
from portable.fast import build, engine  # noqa: E402
from portable.worlds.two_houses import TwoHouses  # noqa: E402

LIB = HERE.parents[1] / "output" / "come_home_engine" / build.LIB.name
brain.LIB = engine.LIB = LIB
engine._lib = None
ALL = R.SENSES + R.KNOWHOW


def make():
    LIB.parent.mkdir(parents=True, exist_ok=True)
    build.HERE = HERE
    return build.build(LIB)


def lib():
    if not LIB.exists() or LIB.stat().st_mtime < (HERE / "core.cpp").stat().st_mtime:
        raise RuntimeError("build the engine of this study first: python build_core.py")
    L = brain.lib()
    if not hasattr(L, "home"):
        for f, a in ((L.pb_lesson, [C.c_void_p, C.c_int, C.c_int]), (L.pb_ways, [C.c_void_p, C.c_int, C.c_int])):
            f.restype, f.argtypes = None, a
        L.home = True
    return L


class Life:
    def __init__(self, seed):
        self.seed, self.houses, self.world, self.test, self.moves, self.k = seed, R.homes(seed), TwoHouses(), TwoHouses(), [], {}
        self.L, self.ag = lib(), brain.Bob("today", seed)
        assert self.ag.attach(self.world) == 0

    def live(self, d, what, steps, exactly=False, note=None):
        """Normal lives in house d (what: 0 first house, 1 second house: whose rooms) until `steps` are full; exactly=True cuts the last life off. Returns the film: (view before, need, move, view after, need, over)."""
        ag, w, film, n = self.ag, self.world, [], 0
        w.twin = False
        while n < steps:
            w.look, w.good = self.houses[d]
            k = self.k[what] = self.k.get(what, -1) + 1
            o = w.reset(R.room(self.seed, what, k))
            while not o.done and not (exactly and n >= steps):
                a = ag.act(o)
                x = w.step(a)
                ag.learn(o, a, x)
                film.append((o.senses, o.needs, a, x.senses, x.needs, x.done))
                self.moves.append(a)
                o, n = x, n + 1
                if note:
                    note(n)
        return film

    def shown(self, film, feel, steps):
        """He goes through a life that is written down, again and again until `steps`: he does not choose. feel=False: he only sees it, his need stands still."""
        ag, real, flat = self.ag, self.ag.plan_fn, np.array([0.3])
        for i in range(steps):
            s, n, a, s2, n2, over = film[i % len(film)]
            ag.plan_fn = lambda *_, a=a: (a, 0)
            o = Obs(s, n if feel else flat, False)
            assert ag.act(o) == a
            ag.learn(o, a, Obs(s2, n2 if feel else flat, over and feel))
        ag.plan_fn = real

    def rehearse(self, steps):
        """Only his know-how works on the moments he has; nothing new comes in."""
        ag, k = self.ag, self.ag.cfg.replay_batch
        recent, whole = map(int, ag._sizes)
        for _ in range(steps):
            old = ag.rng.random(k) < ag.cfg.replay_old_share
            m = int(old.sum())
            u = ag.rng.random(m) if m else np.zeros(1)
            rec = ag.rng.integers(0, recent, size=k - m) if m < k else np.zeros(1, np.int64)
            uni = ag.rng.integers(0, whole, size=k)
            self.L.pb_learn3(ag._c, k, *(x.ctypes.data for x in (old, u, rec, uni)))

    def self_now(self):
        return {q: {i: v.copy() for i, v in self.ag.parts(0)[q].items()} for q in ALL}

    def day(self):
        return {q: copy.deepcopy(getattr(self.ag, q)) for q in R.STATE}, copy.deepcopy(self.ag.rng.bit_generator.state)

    def exam(self, w, day, d=0):
        """40 rooms of house d by a second Bob with these weights, learning off, up to the first bite. Returns 1 good, 0 bad, -1 none, and the steps."""
        if not hasattr(self, "c"):
            self.c = brain.Bob("today", self.seed)
            assert self.c.attach(self.test) == 0
            self.c.learning = False
        c, b, out = self.c, self.test, []
        for q in ALL:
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
                        r = int(b.ate == b.good)
                out.append((r, n))
        return np.array(out)


def balance(x):
    return 100 * (np.mean(x[:, 0] == 1) - np.mean(x[:, 0] == 0))
