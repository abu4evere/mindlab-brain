"""A rule he is not using rests (25 Dec 2026, look 25). The Bob of studies/settle with the engine of build_core.py in this folder.
Every step he relives 16 old moments, and each of them teaches the rule it belongs to. So his old rule goes on changing while he is away, from fewer and fewer moments of home. Here a rule that is not in use can be left in peace."""
import ctypes as C
import sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "settle"))
import settle as S  # noqa: E402

G, K, H = S.G, S.K, S.H
LIB = HERE.parents[1] / "output" / "rest_engine" / H.build.LIB.name
S.HERE, S.LIB = HERE, LIB
G.HERE, G.LIB = HERE, LIB
K.HERE, K.LIB = HERE, LIB
H.HERE, H.LIB, K.B.LIB, H.engine.LIB, H.engine._lib = HERE, LIB, LIB, LIB, None


def make():
    return K.make()


def bob(seed, way, rest=0, **q):
    L = K.lib()
    L.pb_rest.restype = L.pb_taught.restype = None
    L.pb_rest.argtypes, L.pb_taught.argtypes = [C.c_int], [C.c_void_p]
    L.pb_rest(rest)
    return S.bob(seed, way, **q)


def taught(x):
    """Relived moments so far: of the rule in use, of another rule."""
    o = np.zeros(2, np.int64)
    x.L.pb_taught(o.ctypes.data)
    return o
