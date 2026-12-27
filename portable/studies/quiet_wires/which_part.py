"""Look 55, only to find the reason: "soft big" comes home and knows less of home. Which part of him changed? Parts of the day he left are put back, for one exam each (as worm_exam/look42.py did for "white"). Nothing of this may go into Bob.
  python which_part.py 4400 4424 "soft big"
  taking apart   how his senses are taken apart (it goes on learning while he is away)
  senses         the wires of his senses part
  know-how       his predictor, need head and scorer
  everything     must be the exam before he left, room by room (check)
And: which worlds are "turned around"? The line from bad to good smell at home against the same line in the other place: -1 = what smells good at home smells bad there, and the other way round; +1 = the same rule in both."""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import night as N
from night import L, W, by_dice

sys.path.insert(0, str(N.HERE.parent / "worm_exam"))
from look42 import wires  # noqa: E402

PARTS = {"as he is": (), "taking apart": ("eye",), "senses": ("senses",), "taking apart and senses": ("eye", "senses"), "know-how": ("know",), "know-how and senses": ("know", "senses"), "everything": ("eye", "senses", "know")}
TURNED = -.5


def turn(seed):
    w = N.Dial(seed, by_dice(seed)[0])
    p, (a, b) = w.pattern, w.goods
    h, o = p[a] - p[1 - a], p[2 + b] - p[3 - b]
    return float(h @ o / np.linalg.norm(h) / np.linalg.norm(o))


def one(job):
    arm, seed = job
    life, away = N.Worm(seed, arm), by_dice(seed)[1]
    life.go(W.HOME, 6_000)
    before, a = life.exam(W.HOME), life.ag.ways[0]
    w = {**wires(life.ag), "eye": [a.felt, a.T]}
    home = {k: [x.copy() for x in v] for k, v in w.items()}
    life.go(W.AWAY, away)
    now, out = {k: [x.copy() for x in v] for k, v in w.items()}, {}
    for name, back in PARTS.items():
        for k in w:
            for x, new in zip(w[k], (home if k in back else now)[k]):
                x[...] = new
        out[name] = [x[0] for x in life.exam(W.HOME)]
    assert out["everything"] == [x[0] for x in before], seed
    b = lambda q: 100 * (np.mean(np.array(q) == 1) - np.mean(np.array(q) == 0))
    return [b(out[n]) for n in PARTS]


if __name__ == "__main__":
    S = range(int(sys.argv[1]), int(sys.argv[2]))
    with ProcessPoolExecutor(6) as ex:
        X = np.array(list(ex.map(one, [(sys.argv[3], s) for s in S])))
    t = np.array([turn(s) for s in S]) < TURNED
    print(f"{sys.argv[3]}: everything put back is the exam before he left, room by room, for all {len(S)}; turned-around worlds: {t.sum()}")
    for i, n in enumerate(PARTS):
        print(f"{n:26s}{L.interval(X[:, i]):22s} minus as he is {L.interval(X[:, i] - X[:, 0]):24s} | turned-around worlds {X[t, i].mean():.0f}, the others {X[~t, i].mean():.0f}")
