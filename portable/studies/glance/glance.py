"""He knows a place again at first glance (25 Dec 2026, look 23). The Bob of studies/keep_rule, with the engine of build_core.py in this folder."""
import ctypes as C
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "keep_rule"))
import keep as K  # noqa: E402

H = K.H
LIB = HERE.parents[1] / "output" / "glance_engine" / H.build.LIB.name
K.HERE, K.LIB = HERE, LIB
H.HERE, H.LIB, K.B.LIB, H.engine.LIB, H.engine._lib = HERE, LIB, LIB, LIB, None
RATE, NEAR, REAL = 0.2, 1.2, 30


def make():
    return K.make()


def bob(seed, way, glance=1, rate=RATE, near=NEAR, real=REAL, **k):
    """One Bob at a time in a process: these switches hold for the whole engine."""
    L = K.lib()
    L.pb_glance.restype = L.pb_still.restype = None
    L.pb_glance.argtypes, L.pb_still.argtypes = [C.c_int, C.c_int], [C.c_int]
    L.pb_glance(glance, real)
    L.pb_still(0)
    return K.bob(seed, way, rate=rate, near=near, **k)


def still(L, on=1):
    L.L.pb_still(on)
