"""The versions of Bob in "the cure for forgetting" (design/portable_brain/study_forgetting_cure_frozen.md). Bob himself (portable/core) is not changed.
The arithmetic is done by core.cpp in this folder, a copy of portable/fast/core.cpp with four switches. python brain.py builds it."""
import contextlib
import ctypes as C
import dataclasses
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from portable import agent as agent_mod  # noqa: E402
from portable.config import before_here as Config  # noqa: E402
from portable.core import model as model_mod, value as value_mod  # noqa: E402
from portable.fast import build, engine  # noqa: E402

LIB = HERE.parents[1] / "output" / "forgetting_cure_engine" / build.LIB.name
engine.LIB, engine._lib = LIB, None

#         relives the older half evenly, refreshes inner states, own predictor and scorer per body, inner cells of predictor and scorer
KINDS = {"today": (0, 0, 0, 32), "new": (1, 1, 1, 32), "big": (1, 1, 0, 73), "small": (1, 1, 0, 32), "own": (1, 0, 1, 32)}


def make():
    LIB.parent.mkdir(parents=True, exist_ok=True)
    build.HERE = HERE
    return build.build(LIB)


def lib():
    if not LIB.exists() or LIB.stat().st_mtime < (HERE / "core.cpp").stat().st_mtime:
        raise RuntimeError("build the engine of this study first: python brain.py")
    L = engine.lib()
    if not hasattr(L, "cure"):
        for f, a in ((L.pb_cells, [C.c_int]), (L.pb_ways, [C.c_void_p, C.c_int, C.c_int]), (L.pb_own, [C.c_void_p, C.c_int, C.c_void_p, C.c_void_p])):
            f.restype, f.argtypes = None, a
        L.cure = True
    return L


@contextlib.contextmanager
def cells(n):
    """While open, predictor, scorer and the need head on the predictor are made with n inner cells; nothing else changes."""
    real = {k: getattr(agent_mod, k) for k in ("ActionModel", "Value", "NeedHead")}
    for k, cls in (("ActionModel", model_mod.ActionModel), ("Value", value_mod.Value), ("NeedHead", model_mod.NeedHead)):
        setattr(agent_mod, k, lambda *a, cls=cls: cls(*a[:-2], dataclasses.replace(a[-2], hidden=n), a[-1]))
    lib().pb_cells(n)
    try:
        yield
    finally:
        for k, cls in real.items():
            setattr(agent_mod, k, cls)
        lib().pb_cells(0)


class Bob(engine.FastAgent):
    def __init__(self, kind, seed):
        even, fresh, self.own, self.n = KINDS[kind]
        with cells(self.n):
            super().__init__(Config(), np.random.default_rng(seed))
        assert (self.cfg.lp_wake, self.cfg.lp_stale_t, self.cfg.hidden) == ("stale", 300, 32)
        lib().pb_ways(self._c, even, fresh)
        self.mine = {}  # body -> (predictor, scorer)

    def attach(self, body):
        with cells(self.n):
            i = super().attach(body)
            if i not in self.mine:
                if not self.mine or not self.own:  # his first body has the parts he was born with; shared means the same parts for every body
                    self.mine[i] = self.model, self.value
                else:  # `spawn` leaves the brain's own dice where they are
                    g, = self.rng.spawn(1)
                    m, v = self.mine[i] = agent_mod.ActionModel(self.cfg, g), agent_mod.Value(self.cfg, g)
                    lib().pb_own(self._c, self._cbody[i], engine._with_opt(m.opt)[0], engine._with_opt(v.opt)[0])
        return i

    def parts(self, i):
        """The weights he uses in body i, by part."""
        b, (m, v) = self._bundles[i], self.mine[i]
        return {"senses": self.encoder.gru.params, "predictor": m.params, "scorer": v.net.params, "need head": b.head.params, "in-and-out part": b.adapter.params}


if __name__ == "__main__":
    print("built", make())
