"""How a Bob is built: the four numbers that a child will get from its parent (design/portable_brain/growing_brains_v1.md). Not one of them is about food, places or others; what he knows is never passed on.
  cells     how many numbers his picture of the moment has (24 in the first parent)
  memory    how many moments he can keep (5,000)
  speed     how far one mistake moves him, against the first parent (1)
  curious   how strongly learning progress pulls him, against the first parent (1; 0 = not at all)
The first parent is "told small" (one_bob/repair.py); the creator's yes, 27 Dec, about 23:36: "yes make him the first parent"."""
import sys
from dataclasses import astuple, dataclass, replace
from functools import lru_cache
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
for p in (str(HERE.parents[2]), str(HERE.parent / "one_bob")):
    if p not in sys.path:
        sys.path.insert(0, p)


@dataclass(frozen=True)
class Build:
    cells: int = 24
    memory: int = 5_000
    speed: float = 1.0
    curious: float = 1.0


FIRST_PARENT = Build()
LEAST, MOST = Build(4, 600, .05, 0.0), Build(96, 40_000, 20.0, 20.0)         # the engine's limits, not nature's


def born(build, seed):
    """A newborn with this build and dice of his own."""
    import repair                                                           # sets the paths and the engine
    from portable.config import Config
    c = Config()
    ag = repair.Bob(seed, base=dict(cfg=replace(c, d_z=build.cells, replay_size=build.memory, lr=c.lr * build.speed)))
    if build.curious != 1:
        was = ag.attach

        def attach(body):
            i = was(body)
            lp = ag._bundles[i].lp
            if not hasattr(lp, "plain"):
                lp.plain = lp.bonus, lp.observe
                lp.bonus = lambda region, a: build.curious * lp.plain[0](region, a)
                lp.observe = lambda *x: build.curious * lp.plain[1](*x)
            return i
        ag.attach = attach
    return ag


def child(build, dice, change=.1):
    """The parent's build, each number moved a little by dice: as often up as down, in shares and not in steps."""
    f = np.exp(dice.normal(0, change, 4))
    x = [q * m for q, m in zip(astuple(build), f)]
    lo, hi = astuple(LEAST), astuple(MOST)
    x = [min(max(q, a), b) for q, a, b in zip(x, lo, hi)]
    whole = lambda q: int(q) + int(dice.random() < q - int(q))              # a cell more or less by dice, so that small changes are not lost in rounding
    return Build(whole(x[0]), whole(x[1]), x[2], x[3])


@lru_cache(None)
def wires(cells):
    """Numbers in the shared core that learning can change."""
    ag = born(Build(cells=cells), 0)
    return sum(p.size for opt in (ag.encoder._core_opt(), ag.model.opt, ag.value.opt) for p in opt.modules[0].params.values())
