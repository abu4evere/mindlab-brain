"""The Bob of studies/head with an engine in which we can read one of his rules and put it back (25 Dec 2026, look 29). For marks and for looking, never for him."""
import ctypes as C
import sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "head"))
import head as D  # noqa: E402

E, G, K, H, S = D.E, D.G, D.K, D.H, D.S
LIB = HERE.parents[1] / "output" / "before_engine" / H.build.LIB.name
for m in (D, E, S, G, K):
    m.HERE, m.LIB = HERE, LIB
H.HERE, H.LIB, K.B.LIB, H.engine.LIB, H.engine._lib = HERE, LIB, LIB, LIB, None
SENSES = ("senses", "in-and-out part")


def make():
    return K.make()


def bob(seed):
    """Look 25's best Bob ("alone, clear")."""
    L = K.lib()
    L.pb_rule_read.restype, L.pb_rule_read.argtypes = C.c_int64, [C.c_void_p, C.c_int, C.c_void_p]
    L.pb_rule_write.restype, L.pb_rule_write.argtypes = None, [C.c_void_p, C.c_int, C.c_void_p]
    return D.bob(seed, "separate", head=D.CLEAR, fair=1, settle=1, glance=1)


def read(x, r):
    o = np.zeros(int(x.L.pb_rule_read(x.ag._c, r, None)))
    x.L.pb_rule_read(x.ag._c, r, o.ctypes.data)
    return o


def write(x, r, w):
    assert len(w) == int(x.L.pb_rule_read(x.ag._c, r, None))
    x.L.pb_rule_write(x.ag._c, r, w.ctypes.data)


def read_senses(x):
    p = x.ag.parts(0)
    return {q: {n: a.copy() for n, a in p[q].items()} for q in SENSES}


def write_senses(x, w):
    p = x.ag.parts(0)
    for q in SENSES:
        for n, a in p[q].items():
            a[...] = w[q][n]
