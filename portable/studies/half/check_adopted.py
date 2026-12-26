"""Is the Bob in portable/ (26 Dec 2026) the one who won? The main engine lives the lives of the real test again: every move, hunger, end and the last weights must be those saved.
  python check_adopted.py 6      12 of the 720 Bobs as HERE with the main engine; 3 of them as today's Bob (`before_here`) and 3 as HERE with the engine of the study (its files import the old Bob by name now)"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import run_half as H
from portable.config import Config, before_here
from portable.fast import build, engine

K, R = H.K, H.R
T = H.OUT.with_name("half_adopted")
STUDY = K.B.LIB, None, K.B.Bob


class Main(engine.FastAgent):
    """The Bob of portable/, only with the two reading helpers that the study's runner asks for."""
    cfgs = {"here": Config, "today": before_here}

    def __init__(self, kind, seed):
        super().__init__(self.cfgs[kind](), np.random.default_rng(seed))

    mine = property(lambda s: s._bundles)

    def parts(self, i):
        b = self._bundles[i]
        return {"senses": self.encoder.gru.params, "predictor": b.model.params, "scorer": b.value.params, "need head": b.head.params, "in-and-out part": b.adapter.params}


def one(job):
    who, arm, seed = job
    engine.LIB, engine._lib, K.B.Bob = (build.LIB, None, Main) if who == "main" else STUDY
    out = T / who
    if not R.done(R.path(out, arm, seed)):
        K.trips(arm, seed, out, H.ROUNDS)
    with np.load(R.path(out, arm, seed)) as x, np.load(R.path(H.OUT, arm, seed)) as y:
        same = all(np.array_equal(x[q], y[q]) for q in ("lives", "moves", "need"))
        return who, arm, seed, same, json.loads(str(x["info"]))["weights"] == json.loads(str(y["info"]))["weights"], len(x["moves"])


if __name__ == "__main__":
    S = [int(s) for s in np.random.default_rng(26).choice(list(H.SEEDS), 12, replace=False)]
    jobs = [("main", "here", s) for s in S] + [("main", "today", s) for s in S[:3]] + [("study", "here", s) for s in S[:3]]
    with ProcessPoolExecutor(int(sys.argv[1])) as ex:
        bad = 0
        for r in ex.map(one, jobs):
            bad += not (r[3] and r[4])
            print(*r[:3], "moves, hunger and ends the same:", r[3], " last weights the same:", r[4], f" ({r[5]} steps)", flush=True)
    print("ALL THE SAME" if not bad else f"{bad} DIFFER")
