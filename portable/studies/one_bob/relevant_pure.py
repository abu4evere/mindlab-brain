"""No Bob lives here. The creator's answer of 27 Dec 2026 to "how does the brain decide what to listen to": "what seems most relevant to its current situation, not necessarily the strongest signal ... learned through experience, not assigned by us."
Question: if the volume of every sense came from how much it has told about his own hunger so far, would ONE rule be right for the nose and for Snake?
As in quiet_wires/pure.py: one frozen chance layer like his (16 lines), then the best straight guess of what matters; explained share of steps never used for any fit (100 = always right). 8 old numbers, 6,000 steps of simple moves: 4,000 to learn from, 2,000 to look at.
  plain    as the senses come in (the main Bob)
  soft     taken apart, all directions equally loud (the worm Bob)
  told     taken apart; then every direction as loud as it helps to guess, from his own life so far, how his hunger changes at the next step, for each of his three moves; a tenth of the volume stays spread over everything, so nothing is ever switched off
  added    (seen after the first four: told alone spoils Snake) nothing is turned down: half of the volume is plain, the other half goes to what tells about his hunger
  added d  the same with the dice
  dice     the same, but the hunger changes are mixed by dice: loudness that knows nothing
Nobody says what a wall, a smell or a food is; "told" sees only his senses, his moves and his hunger.   python relevant_pure.py"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "quiet_wires")]
import night as N  # noqa: E402
from portable.worlds.snake import SnakeWorld  # noqa: E402

CUT, STEPS = 4_000, 6_000


def live(w, s, move, look):
    d, k, S, A, U, G = np.random.default_rng(s), 0, [], [], [], []
    o = w.reset(s)
    for _ in range(STEPS):
        a = move(o.senses, d)
        S.append(o.senses), A.append(a), G.append(look(w, o.senses))
        x = w.step(a)
        U.append(float(o.needs[0] ** 2 - x.needs[0] ** 2))
        o = x
        if o.done:
            k += 1
            o = w.reset(1000 * s + k)
    return np.array(S), np.array(A), np.array(U), np.array(G, float)


def snake(s):
    def move(x, d):
        x = x.reshape(8, 3)
        free = [a for a, r in ((0, 6), (1, 0), (2, 2)) if max(x[r, 0], x[r, 1]) < 1]
        see = [a for a in free if x[{0: 6, 1: 0, 2: 2}[a], 2] > 0]
        return int(d.choice(see or free or [1])) if d.random() > .1 else int(d.integers(3))
    def look(w, x):
        x = x.reshape(8, 3)[[0, 2, 6]]
        return np.r_[x[:, 0] >= 1, x[:, 1] >= 1, x[:, 2]]
    S, A, U, G = live(SnakeWorld(life=600), s, move, look)
    return S, A, U, {"Snake: wall beside": G[:, :3], "Snake: body beside": G[:, 3:6], "Snake: apple seen": G[:, 6:]}


def nose(s):
    def look(w, x):
        r = w.raw()[:, 2 * w.place:2 * w.place + 2]
        return [r[0, w.good] - r[1, w.good], r[:, w.good].sum() - r[:, 1 - w.good].sum()]
    S, A, U, G = live(N.Dial(s, N.by_dice(s)[0]), s, lambda x, d: int(d.integers(3)), look)
    return S, A, U, {"nose: good, which side": G[:, :1], "nose: good or bad": G[:, 1:]}


def ways(S, A, U, s):
    m, C = S[:CUT].mean(0), np.cov(S[:CUT].T)
    e, V = np.linalg.eigh(C)
    e = np.maximum(e, 0)
    loud = lambda T: T * np.sqrt(np.trace(C) / np.trace(T.T @ C @ T))
    W = V @ np.diag((e + 1e-3) ** -.5)                                     # taken apart: every direction equally loud
    def told(u):
        R = np.zeros((len(m), len(m)))
        for a in range(3):
            q = A[:CUT] == a
            Z, y = (S[:CUT][q] - m) @ W, u[q] - u[q].mean()
            b = np.linalg.solve(Z.T @ Z + 30 * np.eye(len(m)), Z.T @ y)
            R += np.outer(b, b)
        l, Q = np.linalg.eigh(.9 * R / np.trace(R) + .1 * np.eye(len(m)) / len(m))
        return loud(W @ Q @ np.diag(np.sqrt(l)))
    def both(T):                                                            # half of the volume plain, half T
        e2, V2 = np.linalg.eigh(np.eye(len(m)) + T @ T.T)
        return loud(V2 @ np.diag(np.sqrt(e2)) @ V2.T)
    u = U[:CUT]
    mixed = told(np.random.default_rng(s).permutation(u))
    return {"added": (m, both(told(u))), "added d": (m, both(mixed)), "plain": (0, np.eye(len(m))), "soft": (m, loud(W @ V.T)), "told": (m, told(u)), "dice": (m, told(np.random.default_rng(s).permutation(u)))}


def one(s):
    out = {}
    for S, A, U, Y in (snake(s), nose(s)):
        n = S.shape[1]
        for name, (m, T) in ways(S, A, U, s).items():
            X = (S - m) @ T
            for d in range(6):
                Z = np.tanh(X @ np.random.default_rng([s, d]).standard_normal((n, 16)) * np.sqrt(2 / (n + 17)))
                Z = Z + .2 * Z.std() * np.random.default_rng([s, d, 1]).standard_normal(Z.shape)      # some noise on every line, as for a slow learner
                Z = np.c_[Z, np.ones(len(Z))]
                for t, y in Y.items():
                    f = np.linalg.solve(Z[:CUT].T @ Z[:CUT] + 1e-2 * np.eye(17), Z[:CUT].T @ y[:CUT])
                    out.setdefault((t, name), []).append(100 * (1 - ((y[CUT:] - Z[CUT:] @ f) ** 2).sum() / ((y[CUT:] - y[:CUT].mean(0)) ** 2).sum()))
    return {k: float(np.mean(v)) for k, v in out.items()}


if __name__ == "__main__":
    with ProcessPoolExecutor(6) as ex:
        R = list(ex.map(one, range(4400, 4408)))
    names = ("plain", "soft", "told", "dice", "added", "added d")
    print(f"{'':26s}" + "".join(f"{n:>8s}" for n in names) + "     numbers of 8 where added is better than plain / than soft")
    for t in dict.fromkeys(k[0] for k in R[0]):
        v = {n: np.array([r[t, n] for r in R]) for n in names}
        print(f"{t:26s}" + "".join(f"{v[n].mean():8.0f}" for n in names) + f"     {(v['added'] > v['plain']).sum()} / {(v['added'] > v['soft']).sum()}")
