"""His senses settle when he has found out that there is more than one rule (25 Dec 2026, look 24). The Bob of studies/glance with the engine of build_core.py in this folder.
And a house with foods he has never seen: the same little world with two more numbers per ray (48 senses); in a strange house the two foods stand in these."""
import ctypes as C
import sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "glance"))
import glance as G  # noqa: E402

K, H = G.K, G.H
LIB = HERE.parents[1] / "output" / "settle_engine" / H.build.LIB.name
G.HERE, G.LIB = HERE, LIB
K.HERE, K.LIB = HERE, LIB
H.HERE, H.LIB, K.B.LIB, H.engine.LIB, H.engine._lib = HERE, LIB, LIB, LIB, None
OLD_BAR, FAIR = 0.79, 0.59      # 4 of 5, 3 of 5
LONG, BACK = 20, 0              # set by tune_look.py: the last 20 bites in a place; moving the first bites to the new place added nothing
Little = H.TwoHouses


class Strange(Little):
    """`look`: 0, 1 the walls as before; + 2: the foods are the two new ones."""
    n_senses = 48

    def _obs(self):
        look, self.look = self.look, self.look & 1
        o = super()._obs()
        self.look = look
        s, t = o.senses.reshape(8, 4), np.zeros((8, 6))
        t[:, :2] = s[:, :2]
        t[:, 2 + (look & 2):4 + (look & 2)] = s[:, 2:]
        return H.Obs(t.ravel(), o.needs, o.done)


def make():
    return K.make()


def bob(seed, way, fair=0, settle=0, glance=1, strange=False, long=None, back=None, each=1):
    """One Bob at a time in a process: these switches hold for the whole engine."""
    L = K.lib()
    L.pb_bar.restype = L.pb_settle.restype = None
    L.pb_bar.argtypes, L.pb_settle.argtypes = [C.c_double, C.c_double], [C.c_int]
    L.pb_trusts.restype, L.pb_trusts.argtypes = C.c_int64, [C.c_void_p, C.c_void_p]
    L.pb_bar(OLD_BAR, FAIR if fair else OLD_BAR)
    L.pb_record.restype, L.pb_record.argtypes = None, [C.c_int] * 3
    L.pb_record((LONG if fair else 5) if long is None else long, (BACK if fair else 0) if back is None else back, each)
    L.pb_settle(settle)
    H.TwoHouses = Strange if strange else Little
    x = G.bob(seed, way, glance)
    H.TwoHouses = Little
    if strange:
        x.n = np.zeros(48)                                                 # only a counter of an older study
        look, good = x.houses[1]
        x.houses = (x.houses[0], (look | 2, good), *x.houses[2:])      # the house he moves to has the other walls and two foods he has never seen
    return x


def trusts(x):
    """place: times there, last seen, then for every rule: judged bites remembered, how many right"""
    n = int(x.now()[2])
    o = np.zeros(int(x.L.pb_trusts(x.ag._c, None)))
    x.L.pb_trusts(x.ag._c, o.ctypes.data) if len(o) else None
    return o.reshape(-1, 2 + 2 * n)
