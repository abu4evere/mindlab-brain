"""Tools for the looks "when what he knows is wrong" (24 Dec 2026). He grew up in a house; the same foods now stand behind other walls and the OTHER food is good."""
import ctypes as C
import sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "same_thing"), str(HERE.parent / "come_home")]
import home as H  # noqa: E402

LIB = HERE.parents[1] / "output" / "wrong_rule_engine" / H.build.LIB.name
H.HERE, H.LIB = HERE, LIB
H.brain.LIB = H.engine.LIB = LIB
H.engine._lib = None
import walls_test as T  # noqa: E402


def make():
    LIB.parent.mkdir(parents=True, exist_ok=True)
    H.build.HERE = HERE
    return H.build.build(LIB)


class Life(T.Life):
    def __init__(self, seed, arm="today"):
        super().__init__(seed, "random" if arm == "random" else "today")
        if not hasattr(self.L, "wrong"):
            self.L.pb_since.restype = self.L.pb_half.restype = None
            self.L.pb_since.argtypes, self.L.pb_half.argtypes = [C.c_void_p, C.c_int64], [C.c_void_p, C.c_int]
            self.L.wrong = True

    def lived(self):
        return int(self.L.pb_memory(self.ag._c, None, None, None))

    def only_new_days(self):
        self.L.pb_since(self.ag._c, self.lived())

    def half(self, on=True):
        self.L.pb_half(self.ag._c, int(on))

    def reborn(self, *parts):
        """These parts of his know-how are as in a newborn again (help from outside)."""
        baby, ag = H.brain.Bob("today", self.seed + 50_000), self.ag
        assert baby.attach(self.test) == 0
        opts = {"predictor": ag.model.opt, "scorer": ag.value.opt, "need head": ag._bundles[0].head.opt}
        for q in parts:
            for n, a in ag.parts(0)[q].items():
                a[...] = baby.parts(0)[q][n]
            opts[q]._m[...] = 0
            opts[q]._v[...] = 0
