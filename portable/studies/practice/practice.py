"""The creator's idea, 24 Dec 2026: "i think that will be saved by itself by practicing". A wire gets harder to change the more it was practised, all by itself; nobody says when, nothing about foods, walls or places is written into it."""
import ctypes as C
import sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "wrong_rule")]
import mixing as M  # noqa: E402

H, T, B = M.X.H, M.X.T, M.B
LIB = HERE.parents[1] / "output" / "practice_engine_2" / H.build.LIB.name
H.HERE, H.LIB, B.LIB, H.engine.LIB, H.engine._lib = HERE, LIB, LIB, LIB, None
P = lambda a: a.ctypes.data
PARTS = ("senses part", "predictor", "need head", "scorer")


def make():
    LIB.parent.mkdir(parents=True, exist_ok=True)
    H.build.HERE = HERE
    return H.build.build(LIB)


def lib():
    L = H.lib()
    L.pb_hard.restype, L.pb_hard.argtypes = None, [C.c_double, C.c_int]
    L.pb_use.restype, L.pb_use.argtypes = C.c_int64, [C.c_void_p, C.c_int, C.c_int64, C.c_void_p]
    L.pb_adam.restype, L.pb_adam.argtypes = None, [C.c_int, C.c_int, C.c_double] + [C.c_void_p] * 5
    return L


def bob(seed, K=0.0, even=False, kind="fly"):
    """One Bob in a process at a time: K and even hold for the whole engine, from his birth on."""
    lib().pb_hard(float(K), int(even))
    return M.life(seed, kind)


def practised(L):
    out = {}
    for i, name in enumerate(PARTS):
        u = np.zeros(200_000)
        out[name] = u[:lib().pb_use(L.ag._c, i, len(u), P(u))]
    return out
