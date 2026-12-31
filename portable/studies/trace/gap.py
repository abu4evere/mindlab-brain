"""Before any new practice Bob: where does what he THINKS a moment is worth part from what really came after it? (The gap between b = 0 and b = 1; Allen and others 2024 use it to find out whether somebody lacks a memory.) Lives of check numbers (31,000,000 to 31,000,003, never counted) of the copy as he is. Lines laid at three quarters of his life, tried on the last quarter, which they have not seen.
  python gap.py call|holes5|holes20|snake number"""
import sys

import numpy as np
import reach as T

O, K = T.O, T.K


def data(p):
    """His kept moments as the lines get them (as in own_eyes.lay), at this point of his life."""
    got = {}
    was = p.solve

    def catch(X, a, g, nxt, live, at):
        got.update(X=X, a=a, g=g, nxt=nxt, live=live, at=at)
        return was(X, a, g, nxt, live, at)
    p.solve = catch
    keep = p.R
    p.lay()
    p.R, p.solve = keep, was
    return got


def judge(q, k):
    X, a, g, live, at = q["X"], q["a"], q["g"], q["live"], q["at"]
    goes = (live > 0) & (np.r_[at[1:], -1] == at + 1)
    G = np.zeros(len(g))
    for t in range(len(g) - 1, -1, -1):
        G[t] = g[t] + (.9 * G[t + 1] if goes[t] else 0.0)
    n = int(.7 * len(g))
    test = np.arange(n, len(g) - 40)                                        # the last 40: what came after them is not known to its end
    out = []
    for b in (0.0, .5, .9, 1.0):
        go = goes[:n].copy()
        go[-1] = False
        w = K.worths(X[:n], a[:n], g[:n], q["nxt"][:n], live[:n], go, k, O.HOLD, b)
        e = (X[test] * w[a[test]]).sum(1)
        out.append((100 * (1 - np.square(G[test] - e).mean() / G[test].var()), 100 * np.corrcoef(G[test], e)[0, 1], e.mean() - G[test].mean()))
    return np.array(out).T


def one(q):
    what, i = q
    if what == "call":
        import half9 as N
        made = []
        N.V.H.born = lambda who, seed: made.append(T.born(None, seed)) or made[0]
        N.V.live("copy", "call", "now", i, 8_000, 8_000, "window")
        ag = made[0]
    elif what == "snake":
        made, was = [], O.V.born
        O.V.born = lambda name, seed: made.append(T.born(None, seed)) or made[0]
        O.V.one("copy", i - 7_000_000)
        O.V.born, ag = was, made[0]
    else:
        import ahead as H
        made = []
        H.born = lambda who, seed: made.append(T.born(None, seed)) or made[0]
        H.live("copy", "meal", int(what[5:]), i, 8_000, 8_000, "window")
        ag = made[0]
    p = ag.adds
    return what, i, judge(data(p), p.k)


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    print("In a part of his life he did not learn from, b = 0, .5, .9, 1: how much of what really came (.9 a step) he foretells, of 100 (below 0: worse than always saying the mean) | do the two go together, -100 to 100 | how much too much he thinks")
    with ProcessPoolExecutor(3) as ex:
        for r in ex.map(one, [(w, i) for w in sys.argv[1].split(",") for i in (31_000_000, 31_000_001, 31_000_002, 31_000_003)]):
            print(f"{r[0]:8s} {r[1]}  " + "  |  ".join(" ".join(f"{x:6.{n}f}" for x in row) for row, n in zip(r[2], (0, 0, 2))), flush=True)
