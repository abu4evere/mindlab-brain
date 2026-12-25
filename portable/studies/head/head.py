"""What is in his head when another rule takes over (25 Dec 2026, look 25). The Bob of studies/rest with the engine of build_core.py in this folder.
A Bob whose old rule and senses have not changed at all still did worse at home right after he had been in the other house: his 24 inner numbers still held the other house (studies/rest/head_look.py).
The creator, 23 Dec: "if person look at old photo that photo helps that person to remember old times". Here: he sees a place he knows, and the head he had there comes back."""
import ctypes as C
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "rest"))
import rest as E  # noqa: E402

G, K, H, S = E.G, E.K, E.H, E.S
LIB = HERE.parents[1] / "output" / "head_engine" / H.build.LIB.name
for m in (E, S, G, K):
    m.HERE, m.LIB = HERE, LIB
H.HERE, H.LIB, K.B.LIB, H.engine.LIB, H.engine._lib = HERE, LIB, LIB, LIB, None
OWN, CLEAR, OLD, PLACE = 0, 1, 2, 3


def make():
    return K.make()


def bob(seed, way, head=OWN, **q):
    L = K.lib()
    L.pb_head.restype, L.pb_head.argtypes = None, [C.c_int]
    L.pb_times.restype, L.pb_times.argtypes = C.c_int64, [C.c_void_p]
    L.pb_head(head)
    return E.bob(seed, way, **q)


def times(x):
    """How many times his head was changed so far."""
    return int(x.L.pb_times(x.ag._c))
