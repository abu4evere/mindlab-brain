"""Which picture finds the right house best in the real memories of the 48 Bobs of today's kind? For photo_draft_v4.md; no Bob is run.
Three ways to compare two views, all without knowing what a wall is: the fixed wiring of drafts 1-3 ("wiring"), the same wiring after every sense has been
brought to one scale by how much it changes in his own memory ("wiring, one scale"), and plain nearness on that scale ("no wiring, one scale").
python key_look.py"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from memory_look import OUT, RUN, TwoHouses, room  # noqa: E402

PICKS = (12, 25, 50, 100)


def look(seed):
    with np.load(OUT / f"today_bob_{seed}.npz") as f:
        lives, moves, info = f["lives"], f["moves"], json.loads(str(f["info"]))
    w, X, house, at = TwoHouses(), [], [], 0
    for part, k, twin, lo, good, n, *_ in lives:
        if part in (0, 3):
            (w.look, w.good), w.twin = (int(lo), int(good)), False
            o = w.reset(room(seed, 0 if part == 0 else 1, int(k)))
            for a in moves[at:at + n]:
                X.append(np.r_[o.senses, o.needs]), house.append(part == 3)
                o = w.step(int(a))
        at += n
    X, house = np.array(X), np.array(house)
    kept = np.unpackbits(np.frombuffer(bytes.fromhex(info["kept"]), np.uint8))[:len(X)].astype(bool)
    s = np.array([i for i in range(len(X) - RUN + 1) if kept[i:i + RUN].all() and house[i] == house[i + RUN - 1]])
    mid, wide = X[kept].mean(0), X[kept].std(0) + 1e-6
    g = np.random.default_rng([seed, 480])
    wire = np.zeros((33, 480))
    for c in range(480):
        wire[g.choice(33, 6, replace=False), c] = 1

    def cells(x):
        a = x @ wire + 1e-9 * np.arange(480)
        q = np.zeros(a.shape, np.float32)
        np.put_along_axis(q, np.argpartition(-a, 24, 1)[:, :24], 1, 1)
        return q

    one = lambda x: (x - mid) / wide  # noqa: E731
    ways = {"wiring": lambda q: cells(X[s]) @ cells(q).T, "wiring, one scale": lambda q: cells(one(X[s])) @ cells(one(q)).T,
            "no wiring, one scale": lambda q: -((one(X[s])[:, None] - one(q)[None]) ** 2).sum(2)}
    out = {}
    for door, h in (("A", (seed % 2, seed // 2 % 2)), ("B", (1 - seed % 2, 1 - seed // 2 % 2))):
        q = []
        for k in range(20):
            (w.look, w.good), w.twin = h, False
            o = w.reset(room(seed, 3, k))
            q.append(np.r_[o.senses, o.needs])
        right = house[s] == (door == "B")
        for name, f in ways.items():
            order = np.argsort(-f(np.array(q)), 0, kind="stable")
            for p in PICKS:
                out[name, p, door] = right[order[:p]].mean(0)
    return out


if __name__ == "__main__":
    with ProcessPoolExecutor(2) as ex:
        R = list(ex.map(look, range(4000, 4048)))
    print("share of the picked days that come from the right house: door A / door B | single looks with less than half right at door A / door B")
    for name, p, _ in [k for k in R[0] if k[2] == "A"]:
        a, b = (np.array([r[name, p, d] for r in R]) for d in "AB")
        print(f"  {name:22s} {p:4d} runs   {a.mean():.2f} / {b.mean():.2f}   |   {(a < .5).mean():.2f} / {(b < .5).mean():.2f}")
