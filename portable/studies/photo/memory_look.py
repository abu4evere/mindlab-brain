"""A look for photo_draft_v4.md: what is really in the memory of the 48 Bobs of today's kind when they come home, and what would the picture find in it?
No Bob is run. Their lives (two_houses, try 1, already read) are played again from the saved moves; `kept` says which moments they still have.
python memory_look.py"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from portable.worlds.two_houses import TwoHouses  # noqa: E402

OUT, RUN, PICK = HERE.parents[1] / "output" / "two_houses", 8, 100


def room(seed, what, k):
    return (seed * 10 + what) * 1_000_000 + k


def look(seed):
    with np.load(OUT / f"today_bob_{seed}.npz") as f:
        lives, moves, info = f["lives"], f["moves"], json.loads(str(f["info"]))
    w, X, house, life, at = TwoHouses(), [], [], [], 0
    for j, (part, k, twin, lo, good, n, *_) in enumerate(lives):
        if part in (0, 3):
            (w.look, w.good), w.twin = (int(lo), int(good)), False
            o = w.reset(room(seed, 0 if part == 0 else 1, int(k)))
            for a in moves[at:at + n]:
                X.append(np.r_[o.senses, o.needs]), house.append(part == 3), life.append(j)
                o = w.step(int(a))
        at += n
    X, house, life = np.array(X), np.array(house), np.array(life)
    kept = np.unpackbits(np.frombuffer(bytes.fromhex(info["kept"]), np.uint8))[:len(X)].astype(bool)
    g = np.random.default_rng([seed, 480])
    wire = np.zeros((33, 480))
    for c in range(480):
        wire[g.choice(33, 6, replace=False), c] = 1

    def key(x):
        a = np.atleast_2d(x) @ wire + 1e-9 * np.arange(480)
        q = np.zeros(a.shape, np.float32)
        np.put_along_axis(q, np.argpartition(-a, 24, 1)[:, :24], 1, 1)
        return q

    n = len(X)
    ok = np.array([i + RUN <= n and kept[i:i + RUN].all() and house[i] == house[i + RUN - 1] for i in range(n)])
    s = np.flatnonzero(ok)
    K, r = key(X[s]), {"kept A": (kept & ~house).sum(), "kept": kept.sum(), "starts A": (ok & ~house).sum(), "starts B": (ok & house).sum()}

    def days(p):  # different moments in the runs that begin at p, and how many lives they come from
        m = np.unique((p[:, None] + np.arange(RUN)).ravel())
        return len(m), len(np.unique(life[m]))

    A = seed % 2, seed // 2 % 2
    for door, h in (("A", A), ("B", (1 - A[0], 1 - A[1]))):
        right = house[s] == (door == "B")
        q = []
        for k in range(20):
            (w.look, w.good), w.twin = h, False
            o = w.reset(room(seed, 3, k))
            sim = K @ key(np.r_[o.senses, o.needs])[0]
            top = np.argsort(-sim, kind="stable")[:PICK]
            q.append((right[top].mean(), *days(s[top]), sim[top].mean()))
        r[f"photo {door}: right house"], r[f"photo {door}: different moments"], r[f"photo {door}: lives"], r[f"photo {door}: cells shared"] = np.mean(q, 0)
        r[f"photo {door}: first room only"] = q[0][0]
        r[f"any {door}: right house"] = right.mean()
        t = s[right]
        r[f"told {door}: different moments"] = days(t[g.choice(len(t), min(PICK, len(t)), replace=False)])[0]
    for name, p in (("oldest", s[:PICK]), ("newest", s[-PICK:])):
        r[f"{name}: from A"], r[f"{name}: different moments"] = (~house[p]).mean(), days(p)[0]
    good = X[:, 32]
    r["bites kept A"] = sum(1 for i in np.flatnonzero(kept[:-1] & ~house[:-1]) if life[i] == life[i + 1] and abs(good[i + 1] - good[i] - 0.005) > 1e-6)
    return r


if __name__ == "__main__":
    with ProcessPoolExecutor(2) as ex:
        R = list(ex.map(look, range(4000, 4048)))
    print("48 Bobs of today's kind on the day they come home; mean [smallest, largest]")
    for k in R[0]:
        v = np.array([x[k] for x in R], float)
        print(f"  {k:32s} {v.mean():8.2f}   [{v.min():.2f}, {v.max():.2f}]")
