"""Look 5 (24 Dec 2026): why can he not tie a rule to a place? Is it in his picture of the moment, or in what reads the picture? Old numbers only (4000-4047). Not a test, no rule.   python probe_look.py 6
He lived 10,000 steps in both houses in turn (opposite rules). Then learning stops and he walks by dice for 8,000 steps through both houses, one life here, one there. At every bite we keep: his inner picture before the move (24 numbers), the move, the house, which food, and whether it was good.
Then WE try to read from the picture whether this bite will be good. Reader 1 can only weigh the 24 numbers (one set of weights per move), and that is all his own predictor can do: for a given move it is a weighted sum.
Reader 2 first gets 300 fixed random mixtures of the 24 numbers. Learned on half of the lives, tried on the other half."""
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import wrong as X

KEEP = X.HERE.parents[1] / "output" / "wrong_rule"  # the bites are kept there, for tries with other readers (readers_look.py)


def read(F, y, tr, te, pen):
    A = np.c_[F, np.ones(len(F))]
    G = A[tr].T @ A[tr] + pen * np.eye(A.shape[1])
    return float(((A[te] @ np.linalg.solve(G, A[tr].T @ y[tr]) > 0) == (y[te] > 0)).mean())


def one(seed):
    L = X.Life(seed)
    L.go((0, X.T.TURNED), 0, 10_000)
    ag, w, g, rows = L.ag, L.world, np.random.default_rng([seed, 5]), []
    ag.learning = False
    ag.plan_fn = lambda *_: (int(g.integers(3)), 0)
    n = life = 0
    while n < 8_000:
        h = life % 2
        w.look, w.good = L.houses[(0, X.T.TURNED)[h]]
        o = w.reset(X.H.R.room(seed, 7, life))
        while not o.done:
            a = ag.act(o)
            z = ag.h.copy()
            o = w.step(a)
            n += 1
            if w.ate >= 0:
                rows.append(np.r_[life, h, w.ate, a, 1 if w.ate == w.good else -1, z])
        life += 1
    D = np.array(rows)
    life, h, food, a, good, z = D[:, 0], D[:, 1], D[:, 2], D[:, 3].astype(int), D[:, 4], D[:, 5:]
    te = life % 4 >= 2
    z = (z - z[~te].mean(0)) / (z[~te].std(0) + 1e-6)
    one_hot = np.eye(3)[a]
    lin = np.concatenate([z * one_hot[:, [i]] for i in range(3)] + [one_hot], 1)  # weights per move: what his predictor can do
    W, b = g.normal(size=(24, 300)) / np.sqrt(24) * 1.5, g.uniform(-1, 1, 300)
    mix = np.c_[lin, np.tanh(z @ W + b)]
    best = lambda F, y: max(read(F, y, ~te, te, p) for p in (1, 10, 100))
    KEEP and np.save(KEEP / f"bites_{seed}.npy", D)
    return [best(lin, 2 * h - 1), best(lin, 2 * food - 1), best(lin, good), best(mix, good), len(D)]


if __name__ == "__main__":
    with ProcessPoolExecutor(int(sys.argv[1])) as ex:
        E = np.array(list(ex.map(one, range(4000, 4048))))
    show, iv = X.H.show, X.H.interval
    print(f"{len(E)} old Bobs, {E[:, 4].mean():.0f} bites each. Right out of 100 (guessing: 50)")
    for k, name in enumerate(("weighing: which house is this?", "weighing: which food will I bite?", "weighing: will this bite be good?", "with 300 random mixtures: will this bite be good?")):
        print(f"   {name:52s}{show(iv(100 * E[:, k]))}")
