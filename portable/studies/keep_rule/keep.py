"""When his rule fails: revise it, or set a separate one beside it? (25 Dec 2026)
The creator: "Keep the old rule, but reduce confidence in using it here. One bad outcome is evidence, not proof. Repeated experience should tell Bob whether to revise the rule or learn a separate one."
And when to revise: "when the old rule repeatedly fails even under conditions where it previously worked". The other way (mine): never revise, always a separate rule.
All of it comes from his own hunger and his own view. Nobody tells him that he moved or that a rule changed, and nothing about foods, walls or places is written in. The engine: build_core.py."""
import copy
import ctypes as C
import sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "wrong_rule")]
import mixing as M  # noqa: E402

H, T, B, R = M.X.H, M.X.T, M.B, M.X.H.R
LIB = HERE.parents[1] / "output" / "keep_rule_engine" / H.build.LIB.name
H.HERE, H.LIB, B.LIB, H.engine.LIB, H.engine._lib = HERE, LIB, LIB, LIB, None
P = lambda a: a.ctypes.data
WAYS = {"today": 0, "separate": 1, "revise": 2, "told": 3, "counts": 4}
RATE, NEAR, STRONG, ENOUGH, FRESH = 0.2, 1.2, 3.0, 4, 2
HOME, MOVED, TURNED = 0, 1, 3                           # houses: 0 home, 1 other walls and other rule, 2 other walls and his rule, 3 his walls and the other rule
WHAT = {1: "another rule fits again", 2: "revised", 3: "a separate rule", 4: "another rule by the look of the place", 5: "in vain, no room for more rules"}


def make():
    LIB.parent.mkdir(parents=True, exist_ok=True)
    H.build.HERE = HERE
    return H.build.build(LIB)


def lib():
    L = H.lib()
    if not hasattr(L, "keep"):
        V, D = C.c_void_p, C.c_double
        for f, a in ((L.pb_ways2, [C.c_int, D, D, D, C.c_int, C.c_int]), (L.pb_tell, [V, C.c_int]), (L.pb_now, [V, V]), (L.pb_day, [V, V]), (L.pb_rules_copy, [V, V])):
            f.restype, f.argtypes = None, a
        for f in (L.pb_notes, L.pb_ratio):
            f.restype, f.argtypes = C.c_int64, [V, V]
        L.keep = True
    return L


class Life(M.Life):
    way = "today"

    def tell(self, r):
        if self.way == "told":
            self.L.pb_tell(self.ag._c, r)

    def go(self, houses, what, steps):
        self.tell(int(houses[0] in (MOVED, TURNED)))
        return super().go(houses, what, steps)

    def test_in(self, d):
        """As in walls_look.py, and the copy also gets his other rules, his places, and begins every room as he was that day. Also returns which rule he used at the first bite."""
        if not hasattr(self, "c"):
            self.c = H.brain.Bob("today", self.seed)
            assert self.c.attach(self.test) == 0
            self.c.learning = False
        c, b, day, out, now = self.c, self.test, self.day(), [], np.zeros(5, np.int64)
        for q, w in self.self_now().items():
            for n, a in c.parts(0)[q].items():
                a[...] = w[n]
        self.L.pb_rules_copy(self.ag._c, c._c)
        for k in range(R.ROOMS):
            for t in (False, True):
                for q, v in day[0].items():
                    setattr(c, q, copy.deepcopy(v))
                c.rng.bit_generator.state = copy.deepcopy(day[1])
                self.L.pb_day(self.ag._c, c._c)
                if self.way == "told":
                    self.L.pb_tell(c._c, int(d in (MOVED, TURNED)))
                (b.look, b.good), b.twin = self.houses[d], t
                o, r, n = b.reset(R.room(self.seed, 3, k)), -1, 0
                while not o.done and r < 0:
                    o, n = b.step(c.act(o)), n + 1
                    if b.ate >= 0:
                        r = int(b.ate == b.good)
                self.L.pb_now(c._c, P(now))
                out.append((r, n, now[0]))
        return np.array(out)

    def notes(self):
        """What he did with his rules: (moment, what, rule, place)."""
        o = np.zeros((int(self.L.pb_notes(self.ag._c, None)), 4), np.int64)
        self.L.pb_notes(self.ag._c, P(o)) if len(o) else None
        return o

    def ratio(self):
        """For every judged moment: when, how wrong the rule in use was (1 = as wrong as expecting nothing), what his hunger did, how far his expectation went the right way (1 = all of it, below 0 = the wrong way)."""
        o = np.zeros((int(self.L.pb_ratio(self.ag._c, None)), 4))
        self.L.pb_ratio(self.ag._c, P(o)) if len(o) else None
        return o

    def now(self):
        """The rule in use, the place, how many rules, how many places, how many judged moments."""
        o = np.zeros(5, np.int64)
        self.L.pb_now(self.ag._c, P(o))
        return o


def bob(seed, way="today", rate=RATE, near=NEAR, strong=STRONG, enough=ENOUGH, fresh=FRESH):
    """One Bob at a time in a process: the way holds for the whole engine, from his birth on."""
    lib().pb_ways2(WAYS.get(way, 0), rate, near, strong, enough, fresh)
    M.KIND["now"] = M.KINDS["fly"]
    x = Life(seed)
    x.way = way
    look, good = x.houses[0]
    x.houses = (*x.houses, (look, 1 - good))
    return x
