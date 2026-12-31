"""The practice Bobs of lesson_back_v1.md: the copy that learns from his relief, with the reach of back.py. Everything else of him and all scenes are those of own_eyes.py, half9.py, half.py, ahead.py. PRACTICE BOBS ONLY, never counted. Bob himself is not changed."""
import sys

import back as K
import numpy as np

sys.path[:0] = [str(K.HERE.parent / "voice"), str(K.HERE.parent / "ahead")]
import own_eyes as O  # noqa: E402


class Reach(O.Exact):
    b, cut = 0.0, False

    def solve(self, X, a, g, nxt, live, at):
        goes, hold = (live > 0) & (np.r_[at[1:], -1] == at + 1), O.HOLD      # is the next kept moment the one that came after?
        while True:
            w = K.worths(X, a, g, nxt, live, goes, self.k, hold, self.b, self.cut)
            if hold > 10 or np.abs(X @ w.T).max() <= np.abs(g).max() / (1 - O.FAR) + 1e-9:
                return w
            hold *= 10


def born(b, seed, cut=False):
    ag = O.copy_("both alone again held", O.W.born(O.V.FIRST_PARENT, seed, "own"), seed)
    if b is not None:                                                       # None: the copy as he was, by his own old code
        ag.adds.__class__ = Reach
        ag.adds.b, ag.adds.cut = float(b), cut
    return ag


NAMES = {"copy": None, "reach0": 0.0, "reach5": .5, "reach9": .9, "reach10": 1.0}


def into(H):
    """ahead.py (and with it half.py) asks H.born(who, seed)."""
    H.born, was = lambda who, seed: born(NAMES[who], seed) if who in NAMES else was(who, seed), H.born
    H.COUNTS.update({n: .9 for n in NAMES})


if __name__ == "__main__":
    import time

    import half9 as N
    into(N.V.H)
    t = time.time()
    r = {w: N.V.live(w, "call", "now", 31_000_002, 900, 300, True) for w in ("copy", "reach0", "reach9")}
    print("reach 0 lives the very life of the copy as he was:", all(r["copy"][q] == r["reach0"][q] for q in ("exams", "life", "went")), "| reach .9 lives another:", r["copy"]["life"] != r["reach9"]["life"], {w: round(x["seconds"], 1) for w, x in r.items()})
