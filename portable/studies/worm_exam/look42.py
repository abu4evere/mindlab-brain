"""Look 42: which part of him loses home? The 24 old Bobs of look 40 with "white", the same lives. When he comes home, parts of the day he left are put back, only for one exam each. Only to find the reason; nothing of this may go into Bob.
  python look42.py
  as he is     nothing put back (must be look 40)
  senses       the wires of his senses part (and of his way in, and "white")
  know-how     his predictor, need head and scorer
  everything   must be the exam before he left, room by room (check)
Known before this: he comes home with 43% of his stored moments from home, 82 of 100 of his bites there among them, and a third of his reliving went to home while he was away (diary.py). Reliving teaches the know-how, not the senses part.
A warning: an old part beside new ones may fail only because they no longer fit each other. A "no" is weaker than a "yes".
GUESSES (26 Dec, 21:50, before the first exam; as he is 55): senses put back 72, know-how put back 62."""
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import look36 as L
import look40
import worm as W
from dial import by_dice

PARTS = {"as he is": (), "senses": ("senses",), "know-how": ("know",), "everything": ("senses", "know")}


def wires(ag):
    b, e = ag._bundles[ag._attached_id], ag.encoder
    opts = {"senses": [e._core_opt(), e._adapter_opt(b.adapter)], "know": [b.model.opt, b.head.opt, b.value.opt]}
    out = {k: [m.params[n] for o in os for m in o.modules for n in m.params] for k, os in opts.items()}
    out["senses"] += [e.slow["gru"][k] for k in e.slow["gru"]] + [b.adapter.slow_inp[k] for k in b.adapter.slow_inp]
    return out


def one(seed):
    life, away = look40.Life(seed, "white"), by_dice(seed)[1]
    life.go(W.HOME, 6_000)
    before, f = life.exam(W.HOME), life.front
    w = wires(life.ag)
    home, eye = {k: [a.copy() for a in v] for k, v in w.items()}, (f.m.copy(), f.W.copy())
    life.go(W.AWAY, away)
    now, eye_now, out = {k: [a.copy() for a in v] for k, v in w.items()}, (f.m, f.W), {}
    for name, back in PARTS.items():
        for k in w:
            for a, new in zip(w[k], (home if k in back else now)[k]):
                a[...] = new
        f.m, f.W = eye if "senses" in back else eye_now
        out[name] = [x[0] for x in life.exam(W.HOME)]
    assert out["everything"] == [x[0] for x in before], seed
    return [100 * (np.mean(np.array(out[n]) == 1) - np.mean(np.array(out[n]) == 0)) for n in PARTS], 100 * (np.mean([x[0] == 1 for x in before]) - np.mean([x[0] == 0 for x in before]))


if __name__ == "__main__":
    with ProcessPoolExecutor(6) as ex:
        R = list(ex.map(one, look40.SEEDS))
    X, B = np.array([r[0] for r in R]), np.array([r[1] for r in R])
    print("everything put back is the exam before he left, room by room, for all", len(R))
    for i, n in enumerate(PARTS):
        print(f"{n:12s}{L.interval(X[:, i]):22s} minus as he is {L.interval(X[:, i] - X[:, 0])}")
    print(f"{'before':12s}{L.interval(B)}")
