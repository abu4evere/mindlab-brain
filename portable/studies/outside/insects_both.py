"""The recipe and one who only knows the last 1,000 moments, side by side on the real recordings (design/memory_outside_v16.md). A look, no test.
  python insects_both.py run 4 | show"""
import sys
import time

import insects as I
import numpy as np
import rivals as R
from both import likely, louder
from concurrent.futures import ProcessPoolExecutor

OUT, KINDS, H = I.OUT.parent / "outside_insects_both", ("long", "recent", "long_twin", "recent_twin"), 10
WAYS = ("long", "recent", "long twice", "recent twice", "evenly", "together")
file = lambda kind, s: OUT / kind / f"{s}.npz"


def life(job):
    kind, s = job
    t0, p, way = time.time(), file(kind, s), kind.split("_")[0]
    if not p.exists():
        X, y = I.stream(I.RACE, I.READY)
        start, relive = (np.random.default_rng([s, k, 13 if "twin" in kind else 12]) for k in (1, 2))
        brain = I.Recipe(start, relive, 33, len(X) + R.NEW, way, (), I.RECENT if way == "recent" else 0)
        said = np.zeros((len(X), 10), np.float32)
        for a in range(0, len(X) - R.NEW + 1, R.NEW):
            said[a:a + R.NEW] = likely(brain.net, X[a:a + R.NEW])
            brain.learn(X[a:a + R.NEW], y[a:a + R.NEW])
        p.parent.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(p, said=said, truth=y)
    z = np.load(p)
    right = z["said"].argmax(1) == z["truth"]
    old = I.file(I.RACE, way, s)
    return f"{kind:12s} {s}  {100 * right.mean():.2f}  {time.time() - t0:.0f} s" + (f"  the life of v12: {(right == np.load(old)['right']).mean() == 1}" if "twin" not in kind and old.exists() else "")


def ways(s):
    Z = {k: np.load(file(k, s)) for k in KINDS}
    y, P = Z["long"]["truth"], {k: Z[k]["said"].astype(float) for k in KINDS}
    heard = [P[k][np.arange(len(y)), y].reshape(-1, R.NEW) for k in ("long", "recent")]
    q = np.repeat(louder(heard, H), R.NEW)[:, None]
    M = {"long": P["long"], "recent": P["recent"], "long twice": P["long"] + P["long_twin"], "recent twice": P["recent"] + P["recent_twin"], "evenly": P["long"] + P["recent"], "together": (1 - q) * P["long"] + q * P["recent"]}
    return {k: 100. * (v.argmax(1) == y) for k, v in M.items()}, q[:, 0]


def show():
    A = [ways(s) for s in I.SEEDS]
    V, q = {k: np.array([a[0][k] for a in A]) for k in WAYS}, np.array([a[1] for a in A])
    at, ok = np.arange(V["long"].shape[1]), {}
    parts = {"from the first": at >= 0, "whole": at >= I.START, "new": (at >= I.START) & (at < I.TURN), "known again": at >= I.TURN}
    print("named right of 100, before it was learned\n" + " " * 16 + "".join(f"{w:>14s}" for w in WAYS))
    for k, m in parts.items():
        print(f"{k:16s}" + "".join(f"{V[w][:, m].mean():14.2f}" for w in WAYS))
    for w in WAYS[:-1]:
        text = []
        for k in ("whole", "new", "known again"):
            D, m, b = V["together"] - V[w], parts[k], at // I.BLOCK
            nets, blocks = D[:, m].mean(1), np.array([D[:, m & (b == c)].mean() for c in np.unique(b[m]) if (m & (b == c)).sum() >= 200])
            (a1, b1), (a2, b2) = I.clear(nets, np.random.default_rng(0)), I.clear(blocks, np.random.default_rng(1))
            ok[w, k] = 1 if a1 > 0 and a2 > 0 else -1 if b1 < 0 and b2 < 0 else 0
            text.append(f"{k} {nets.mean():+.2f} nets [{a1:+.2f}, {b1:+.2f}] stretches [{a2:+.2f}, {b2:+.2f}] {('-', 'CLEAR', 'CLEARLY WORSE')[ok[w, k]]}")
        print(f"  together minus {w:13s}" + "   ".join(text))
    f = lambda *who: all(ok[w, "whole"] == 1 for w in who)
    print("better than each alone:", f("long", "recent"), "| more than having two nets:", f("long twice", "recent twice"), "| the choosing helps:", f("evenly"))
    print(f"recent is the louder one in {100 * (q > .5).mean():.0f} of 100 moments (new {100 * (q[:, parts['new']] > .5).mean():.0f}, known again {100 * (q[:, parts['known again']] > .5).mean():.0f})")


if __name__ == "__main__":
    if sys.argv[1] == "run":
        with ProcessPoolExecutor(int(sys.argv[2])) as ex:
            for r in ex.map(life, [(k, s) for k in KINDS for s in I.SEEDS]):
                print(r, flush=True)
        print("PAIR DONE", flush=True)
    else:
        show()
