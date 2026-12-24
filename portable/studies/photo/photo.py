"""The photo (design/portable_brain/study_photo_frozen.md): the engine, the views, the picks. python photo.py builds the engine."""
import ctypes as C
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "two_houses"), str(HERE.parent / "forgetting_cure")]
import run_houses as R  # noqa: E402  first: it sets the threads
import brain  # noqa: E402
from portable.fast import build, engine  # noqa: E402

LIB = HERE.parents[1] / "output" / "photo_engine" / build.LIB.name
brain.LIB = engine.LIB = LIB
engine._lib = None

RUN, PICK, PORTION, AMOUNTS, PIECE = 8, 100, 16, (1_000, 4_000, 16_000), 1_000
WAYS = ("NONE", "ANY", "OLDEST", "EVEN pieces", "EVEN halves", "PHOTO", "SHUFFLED", "TOLD", "WRONG PHOTO", "OLD SELF")
NONE, ANY, OLDEST, PIECES, HALVES, PHOTO, SHUFFLED, TOLD, WRONG, OLDSELF = range(10)


def make():
    LIB.parent.mkdir(parents=True, exist_ok=True)
    build.HERE = HERE
    return build.build(LIB)


def lib():
    if not LIB.exists() or LIB.stat().st_mtime < max(p.stat().st_mtime for p in (HERE / "core.cpp", HERE.parent / "forgetting_cure" / "core.cpp")):
        raise RuntimeError("build the engine of this study first: python photo.py")
    L, V, I = brain.lib(), C.c_void_p, C.c_int64
    if not hasattr(L, "photo"):
        for f, r, a in ((L.pb_knowhow, I, [V, C.c_int, V, C.c_int]), (L.pb_relive, C.c_int, [V, I, V, C.c_int]), (L.pb_look, C.c_int, [V, I, V, V]), (L.pb_order, None, [V, V])):
            f.restype, f.argtypes = r, a
        L.photo = True
    return L


def keep(ag):
    """His know-how with everything that belongs to its learning, as one row of numbers."""
    x = np.empty(lib().pb_knowhow(ag._c, 0, None, 0))
    lib().pb_knowhow(ag._c, 0, x.ctypes.data, 0)
    return x


def back(ag, x):
    lib().pb_knowhow(ag._c, 0, x.ctypes.data, 1)


def relive(ag, moments):
    q = np.ascontiguousarray(moments, np.int64)
    if lib().pb_relive(ag._c, len(q), q.ctypes.data, PORTION):
        raise RuntimeError("he no longer has one of these moments")


def looks(ag, moments):
    q = np.ascontiguousarray(moments, np.int64)
    x = np.empty((len(q), 33))
    if lib().pb_look(ag._c, len(q), q.ctypes.data, x.ctypes.data):
        raise RuntimeError("he no longer has one of these moments")
    return x


def runs(kept, first):
    """The first moments of all runs of 8 that he still has without a gap, and that do not cross the move (at step `first`)."""
    whole = np.convolve(kept.astype(int), np.ones(RUN, int), "valid") == RUN
    s = np.flatnonzero(whole)
    return s[(s + RUN <= first) | (s >= first)]


class Eye:
    """The fixed random wiring: 480 cells, each on 6 of the 33 numbers; the 24 strongest are on."""

    def __init__(self, seed):
        g = np.random.default_rng([seed, 480])
        self.wire = np.zeros((33, 480))
        for c in range(480):
            self.wire[g.choice(33, 6, replace=False), c] = 1

    def __call__(self, x):
        a = np.atleast_2d(x) @ self.wire + 1e-9 * np.arange(480)  # two cells equally strong: the later one
        q = np.zeros(a.shape, np.float32)
        np.put_along_axis(q, np.argpartition(-a, 24, 1)[:, :24], 1, 1)
        return q


def some(s, n, dice):
    return dice.choice(s, min(n, len(s)), replace=False)


def pick(way, s, dice, first, end, like=None, home=None):
    """The 100 runs of a way. s: the first moments of all his runs; end: how long he has lived; like: how alike each run is to the room; home: the right house (only TOLD)."""
    if way == ANY:
        return some(s, PICK, dice)
    if way == OLDEST:
        return s[:PICK]
    if way == PIECES:
        pieces, p, t = [dice.permutation(s[s // PIECE == b]) for b in np.unique(s // PIECE)], [], 0
        while len(p) < min(PICK, len(s)):
            turn = dice.permutation([x[t] for x in pieces if t < len(x)])  # in the last round it is dice which pieces still get their turn
            p, t = p + list(turn[:PICK - len(p)]), t + 1
        return np.array(p)
    if way == HALVES:
        a, b = dice.permutation(s[s < end // 2]), dice.permutation(s[s >= end // 2])
        n = max(PICK // 2, PICK - len(b))
        a = a[:n]
        return np.r_[a, b[:PICK - len(a)]]
    if way == PHOTO:
        return s[np.lexsort((dice.random(len(s)), -like))[:PICK]]
    if way == TOLD:
        return some(s[s < first] if home else s[s >= first], PICK, dice)
    raise ValueError(way)


def days(p, dice, upto=AMOUNTS[-1]):
    """The runs p in a random order, all of them, then all again in a new order, until `upto` moments are reached."""
    o = np.concatenate([dice.permutation(p) for _ in range(-(-upto // (RUN * len(p))))])[:upto // RUN]
    return (o[:, None] + np.arange(RUN)).ravel()


def others(seed):
    """SHUFFLED: for the PHOTO copy of (house, twin, k) the four other rooms it plays: two in each house, never its own number k; every room is played four times."""
    g, plan = np.random.default_rng([seed, 8]), {(d, t, k): [] for d in (0, 1) for t in (0, 1) for k in range(R.ROOMS)}
    for d in (0, 1):
        for e in (0, 1):
            ring = g.permutation(R.ROOMS)
            for shift in 1 + g.choice(R.ROOMS - 1, 2, replace=False):
                turn = int(g.integers(2))
                for i, k in enumerate(ring):
                    for t in (0, 1):
                        plan[d, t, int(k)].append((e, t ^ turn, int(ring[(i + shift) % R.ROOMS])))
    return plan


if __name__ == "__main__":
    print("built", make())
