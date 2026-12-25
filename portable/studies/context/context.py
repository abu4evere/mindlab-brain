"""Is the old knowledge wrong, or does it only not apply here? (24 Dec 2026)
The creator's rule: "A connection should become harder when it consistently proves useful, and softer when new evidence repeatedly contradicts it."
The other rule (mine, liked by the creator): "protect old knowledge while allowing new knowledge to form alongside it": the wire stays hard, and a spare cell that was silent until now learns the new thing.
Both work wire by wire and cell by cell, from his own pushes and his own surprise. Nobody tells him that he moved or that a rule changed, and nothing about foods, walls or places is written in."""
import ctypes as C
import sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "wrong_rule")]
import mixing as M  # noqa: E402

H, T, B = M.X.H, M.X.T, M.B
LIB = HERE.parents[1] / "output" / "context_engine" / H.build.LIB.name
H.HERE, H.LIB, B.LIB, H.engine.LIB, H.engine._lib = HERE, LIB, LIB, LIB, None
P = lambda a: a.ctypes.data
PARTS = ("senses part", "predictor", "need head", "scorer")
SPARES, MEM, LINE, BIG = 100, 100.0, 0.5, 4.0
MOVED, RIGHT_WALLS_OTHER_RULE = 1, 3                    # houses: 0 home, 1 other walls and other rule, 2 other walls and his rule, 3 his walls and other rule
old_cells, old_with = M.cells, M.with_cells


def make():
    LIB.parent.mkdir(parents=True, exist_ok=True)
    H.build.HERE = HERE
    return H.build.build(LIB)


def lib():
    L = H.lib()
    if not hasattr(L, "context"):
        for f, a in ((L.pb_rule, [C.c_double, C.c_int, C.c_int, C.c_double, C.c_double]), (L.pb_spare, [C.c_int, C.c_double, C.c_double, C.c_double]), (L.pb_adam, [C.c_int, C.c_int, C.c_double] + [C.c_void_p] * 6), (L.pb_mix_copy, [C.c_void_p] * 2)):
            f.restype, f.argtypes = None, a
        L.pb_seen.restype, L.pb_seen.argtypes = C.c_int64, [C.c_void_p, C.c_int, C.c_int64, C.c_void_p, C.c_void_p]
        L.pb_took.restype, L.pb_took.argtypes = C.c_int64, [C.c_void_p, C.c_void_p]
        L.context = True
    return L


def cells(kind, n, seed):
    if kind != "spare":
        return old_cells(kind, n, seed)
    W, b, k = old_cells("fly", 200, seed)
    return np.concatenate([W, np.zeros((24, n - 200))], 1), np.zeros(n), k


class with_cells:
    """As in mixing.py; for a Bob with spare cells he is born with exactly the dice of the Bob without them, and the spare cells' wires are put in as zeros."""

    def __init__(self, kind, n, scorer, seed):
        self.kind, self.extra, self.inner = kind, n - 200, old_with(kind, n, scorer, seed)

    def __enter__(self):
        self.inner.__enter__()
        if self.kind == "spare":
            self.lin = B.model_mod.Linear
            plain, more = self.lin, self.extra

            def linear(i, o, rng):
                if i not in (24, 30):
                    return plain(i, o, rng)
                x = plain(i - more, o, rng) if i - more in (24, 30) else BASE(i + 200, o, rng)
                for d in (x.params, x.grads):
                    d["W"] = np.ascontiguousarray(np.insert(d["W"], 224, np.zeros((more, o)), axis=0))
                x.n_in = i + 200 + more
                return x
            B.model_mod.Linear = linear

    def __exit__(self, *e):
        if self.kind == "spare":
            B.model_mod.Linear = self.lin
        return self.inner.__exit__(*e)


BASE = B.model_mod.Linear
M.cells, M.with_cells = cells, with_cells


class Life(M.Life):
    def test_in(self, d, mask=None):
        if self.ag.how[0] == "spare":
            if not hasattr(self, "c"):
                self.c = B.Bob("today", self.seed)
                assert self.c.attach(self.test) == 0
                self.c.learning = False
            lib().pb_mix_copy(self.ag._c, self.c._c)
        return super().test_in(d, mask)

    def took(self):
        w = np.zeros(SPARES + 1, np.int64)
        return w[:lib().pb_took(self.ag._c, P(w))]

    def felt(self, part):
        h, s = np.zeros(200_000), np.zeros(200_000)
        n = lib().pb_seen(self.ag._c, PARTS.index(part), len(h), P(h), P(s))
        return h[:n], s[:n]


def bob(seed, K=0.0, soften=False, spare=False, apply=True, amp=2.0, radius=1.0, spares=SPARES, mem=MEM, line=LINE, big=BIG):
    """One Bob at a time in a process: the rules hold for the whole engine, from his birth on."""
    L = lib()
    L.pb_rule(float(K), int(soften), int(apply), mem, line)
    L.pb_spare(spares if spare else 0, amp, radius, big)
    M.KIND["now"] = ("spare", 200 + spares, False, 0) if spare else M.KINDS["fly"]
    x = Life(seed)
    look, good = x.houses[0]
    x.houses = (*x.houses, (look, 1 - good))
    return x
