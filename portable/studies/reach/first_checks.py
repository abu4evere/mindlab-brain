"""Checks of the engine before any plan or life counts. No result about Bobs.
  python first_checks.py same      reach 16 is today's Bob to the last bit (2,000 steps in a made-up stream of senses)
  python first_checks.py slope     the slopes of a window with a far reach, against tiny pushes of the weights (the engine alone, through what one learning step does)
  python first_checks.py speed     what a step costs with reach 16, 64, 128, 256"""
import ctypes as C
import os
import sys
import time

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[2]), str(HERE.parent / "growing"), str(HERE)]
import build as growing_build  # noqa: E402
import engine as mine  # noqa: E402
from portable.body import Obs  # noqa: E402

born0 = growing_build.born
born0(growing_build.FIRST_PARENT, 0)                                        # sets the paths and today's engine
from portable.fast import engine  # noqa: E402

OLD = engine.LIB


class Stream:
    """A made-up body: four rooms of smells he walks round in; nothing to eat."""
    n_senses, n_needs, n_actions = 18, 1, 4

    def __init__(self, seed):
        self.d = np.random.default_rng(seed)
        self.W = self.d.random((4, 18))
        self.at, self.h = 0, .3

    def obs(self):
        return Obs(self.W[self.at] + .05 * self.d.standard_normal(18), np.array([self.h]), False)

    def move(self, a):
        self.at, self.h = (self.at + (a == 1)) % 4, .3 + .2 * np.sin(self.d.random())
        return self.obs()


def use(lib):
    engine.LIB, engine._lib = lib, None


def life(lib, reach, steps, seed=1):
    use(lib)
    ag, w = born0(growing_build.FIRST_PARENT, seed), Stream(seed)
    if reach:
        f = ag._L.pb_reach
        f.restype, f.argtypes = None, [C.c_void_p, C.c_int]
        f(ag._c, reach)
    ag.attach(w)
    o, H, A, t = w.obs(), [], [], time.time()
    for _ in range(steps):
        a = ag.act(o)
        n = w.move(a)
        ag.learn(o, a, n)
        o = n
        H.append(ag.h.copy())
        A.append(a)
    return np.array(H), np.array(A), time.time() - t, ag


if sys.argv[1] == "same":
    a, b, c = life(OLD, 0, 2_000), life(mine.LIB, 16, 2_000), life(mine.LIB, 0, 2_000)
    print("reach 16 = today, inner states and moves:", np.array_equal(a[0], b[0]), np.array_equal(a[1], b[1]), "; reach not set:", np.array_equal(a[0], c[0]))
    f = life(mine.LIB, 128, 2_000)
    k = np.flatnonzero((a[0] != f[0]).any(1))[0]
    print("reach 128 differs from step", k + 1, "(must be after the second learning, step 32)")
elif sys.argv[1] == "slope":
    ag = life(mine.LIB, 64, 1_000 + 15)[3]                                  # 1,000 = 62 x 16 + 8: so 7 moments after a learning, 48 kept before them
    f, i = ag._L.pb_probe, ag._cbody[ag._attached_id]
    f.restype, f.argtypes = C.c_double, [C.c_void_p, C.c_int, C.c_void_p]
    P = [ag.encoder.gru.params[k] for k in ("W_z", "U_z", "b_z", "W_r", "U_r", "b_r", "W_n", "U_n", "b_n")]
    g, junk = np.zeros(sum(p.size for p in P)), np.zeros(sum(p.size for p in P))
    f(ag._c, i, g.ctypes.data)
    at, worst, dice, e = 0, 0, np.random.default_rng(0), 1e-5
    for p in P:
        for q in dice.choice(p.size, 12, replace=False):
            was = p.flat[q]
            p.flat[q] = was + e
            up = f(ag._c, i, junk.ctypes.data)
            p.flat[q] = was - e
            down = f(ag._c, i, junk.ctypes.data)
            p.flat[q] = was
            worst = max(worst, abs((up - down) / (2 * e) / 1 - g[at + q]) / (np.abs(g).max()))
        at += p.size
    print("108 slopes against tiny pushes, largest difference, as part of the largest slope:", f"{worst:.1e}")
elif sys.argv[1] == "speed":
    for r in (16, 64, 128, 256):
        x = life(mine.LIB, r, 3_000)
        print(f"reach {r}: {1000 * x[2] / 3_000:.2f} ms a step")
