"""A sum without a Bob: how should the ears change when the world does? (design/portable_brain/one_bob_looks_v1.md, look 66)
Button World, random moves: land A, land B (all meanings dealt anew), land A again; 3,000 steps each. Only one of the six lamps tells anything about food. How much of the volume that goes by "what told about hunger" lies on that lamp? 17% = he knows nothing.
  carry   everything he ever lived counts the same (the rule of look 63)
  fade    what is long ago counts less (half in 1,400 steps; "told fresh" of look 65)
  new     every life begins with empty ears
  when    the creator, 27 Dec 2026: he keeps every old way of listening, and each counts as much as it still helps him to foresee his hunger now; an empty one is always among them
  when, button by button   the same, but a miss counts against how sure things are with that button here: food where never any food comes is a clear miss. Added at 19:07 after the first 80 times (when_pure_out.txt), so it is counted on other lands
  python when_pure.py 80          python when_pure.py 50 200     how many, from which number
"""
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from portable.worlds.buttons import ButtonWorld  # noqa: E402

AT, RIDGE, SPREAD, NA, N, LIFE = (100, 200, 400, 800, 1_600, 3_000), 30.0, .1, 5, 6, 3_000


def live(land, dice):
    """The land by its number, the moves by other dice."""
    w, d = ButtonWorld(life=LIFE), np.random.default_rng(dice)
    o, X, A, U = w.reset(land), [], [], []
    while not o.done and len(X) < LIFE:
        a = int(d.integers(NA))
        x = w.step(a)
        X.append(o.senses); A.append(a); U.append(float(np.square(o.needs).sum() - np.square(x.needs).sum()))
        o = x
    return np.array(X, float), np.array(A), np.array(U), int(w.enabling_lamp)


def learn(X, A, U, w=None):
    """For every move: its mean, the mean of the lamps, and what every lamp adds."""
    w, out = np.ones(len(X)) if w is None else w, []
    for a in range(NA):
        q, v = A == a, w[A == a]
        if v.sum() < 1:
            out.append((np.full(N, .5), 0.0, np.zeros(N)))
            continue
        mx, mu = v @ X[q] / v.sum(), v @ U[q] / v.sum()
        Z = 2 * (X[q] - mx)                                                  # a lamp is on half of the time: 2 makes it equally loud as one
        out.append((mx, mu, np.linalg.solve((Z * v[:, None]).T @ Z + RIDGE * np.eye(N), (Z * v[:, None]).T @ (U[q] - mu))))
    return out


def loud(way):
    S = sum(np.outer(b, b) for _, _, b in way)
    t = np.trace(S)
    return (1 - SPREAD) * S / t + SPREAD * np.eye(N) / N if t > 0 else np.eye(N) / N


foresee = lambda way, X, A: np.array([way[a][1] + 2 * (x - way[a][0]) @ way[a][2] for x, a in zip(X, A)])


def one(s):
    A1, B, A2 = live(50_000 + s, [s, 1]), live(60_000 + s, [s, 2]), live(50_000 + s, [s, 3])
    out, old = {}, []
    for name, (X, A, U, lamp), before in (("A", A1, []), ("B, new", B, [A1]), ("A again", A2, [A1, B])):
        PX, PA, PU = (np.concatenate([b[i] for b in before]) if before else np.zeros((0, N) if i == 0 else 0, int if i == 1 else float) for i in range(3))
        err_new = np.zeros(len(X))                                           # the empty one learns as he goes: each stretch foreseen from what came before it
        for i in range(0, len(X), 50):
            err_new[i:i + 50] = (U[i:i + 50] - foresee(learn(X[:i], A[:i], U[:i]), X[i:i + 50], A[i:i + 50])) ** 2
        err_old = [(U - foresee(w, X, A)) ** 2 for w in old]
        for t in AT:
            x, a, u = X[:t], A[:t], U[:t]
            now = learn(x, a, u)
            allx, alla, allu = np.r_[PX, x], np.r_[PA, a], np.r_[PU, u]
            E = np.array([err_new[:t].sum()] + [e[:t].sum() for e in err_old])
            p = np.exp(-(E - E.min()) / (2 * E.min() / t + 1e-12))
            p /= p.sum()
            V = np.array([np.sum(err_new[:t] * (a == b)) / max((a == b).sum(), 1) for b in range(NA)])
            L = np.array([sum(np.sum(e[:t] * (a == b)) / (2 * V[b] + 1e-9) for b in range(NA)) for e in [err_new] + err_old])
            p2 = np.exp(-(L - L.min()))
            p2 /= p2.sum()
            R = dict(carry=loud(learn(allx, alla, allu)), fade=loud(learn(allx, alla, allu, .5 ** (np.arange(len(allu))[::-1] / 1_400))), new=loud(now), when=sum(q * loud(w) for q, w in zip(p, [now] + old)), when2=sum(q * loud(w) for q, w in zip(p2, [now] + old)))
            for k, r in R.items():
                out[name, k, t] = 100 * r[lamp, lamp]
        old.append(learn(X, A, U))
    return out


if __name__ == "__main__":
    t0, R = time.time(), [one(s) for s in range(*((int(sys.argv[2]), int(sys.argv[2]) + int(sys.argv[1])) if len(sys.argv) > 2 else (int(sys.argv[1]),)))]
    print(f"{len(R)} times; share of the told volume on the lamp that matters, %; 17 = knows nothing; {time.time() - t0:.0f} s")
    print(f"{'':16s}" + "".join(f"{'step ' + str(t):>12s}" for t in AT))
    for land in ("A", "B, new", "A again"):
        for k in ("carry", "fade", "new", "when", "when2"):
            print(f"{land:9s}{k:7s}" + "".join(f"{np.mean([r[land, k, t] for r in R]):12.0f}" for t in AT))
