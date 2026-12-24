"""Look 6 (24 Dec 2026): as look 5 (tell_look.py), plain view only, with one more rule: a sense that never said anything at home stays silent (left: as in look 5, right: with the rule).
  python silent_look.py 6

The old self looks at the bites of the days in B (learning off). A small committee, five little need heads that learned only from his 3,000 moments at home, each with another start and other dice, says what each bite
will feel like. Two kinds of committee: one hears his inner state, one the plain view. New foods (V, W): they should disagree with each other. Old foods (X, Y): they should agree, and be wrong."""
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import bring_look as K

H = K.H


class Head:
    """One hidden layer of 32, Adam, 16 moments at a time, half of them bites (bites are rare)."""

    def __init__(self, X, y, bite, g, steps=4_000, lr=5e-3):
        n = X.shape[1]
        self.p = [g.normal(0, n ** -0.5, (n, 32)), np.zeros(32), g.normal(0, 32 ** -0.5, (32, 1)), np.zeros(1)]
        m, v = [np.zeros_like(a) for a in self.p], [np.zeros_like(a) for a in self.p]
        mine = [g.choice(i, len(i)) for i in (np.flatnonzero(bite), np.flatnonzero(~bite))]  # his own draw of the days
        for t in range(1, steps + 1):
            i = np.r_[g.choice(mine[0], 8), g.choice(mine[1], 8)]
            h = np.tanh(X[i] @ self.p[0] + self.p[1])
            d = 2 * (h @ self.p[2] + self.p[3] - y[i, None]) / len(i)
            b = (d @ self.p[2].T) * (1 - h * h)
            for j, q in enumerate((X[i].T @ b, b.sum(0), h.T @ d, d.sum(0))):
                m[j] = 0.9 * m[j] + 0.1 * q
                v[j] = 0.999 * v[j] + 0.001 * q * q
                self.p[j] -= lr * m[j] / (1 - 0.9 ** t) / (np.sqrt(v[j] / (1 - 0.999 ** t)) + 1e-8)

    def __call__(self, X):
        return (np.tanh(X @ self.p[0] + self.p[1]) @ self.p[2] + self.p[3])[:, 0]


def auc(a, b):
    """How often a number of a is higher than one of b."""
    return np.mean((a[:, None] > b[None]) + 0.5 * (a[:, None] == b[None]))


def bob(seed):
    L = K.Life(seed)
    home = L.live(0, 0, K.HOME, K.OLD)
    A = K.Life(seed)
    A.live(0, 0, K.HOME, K.OLD)
    away = A.live(1, 1, K.AWAY, K.BOTH)
    ag, real, one = L.ag, L.ag.plan_fn, np.eye(3)
    ag.learning = False

    def look(film):
        X, last = [], None
        for s, n, a, s2, n2, ate in film:
            ag.plan_fn = lambda *_, a=a: (a, 0)
            ag.act(H.Obs(s, np.array([n]), False))
            X.append(np.r_[ag.z, one[a], s, one[a]])
        return np.array(X), np.array([n2 - n for _, n, _, _, n2, _ in film]), np.array([f[5] for f in film])

    X, y, ate = look(home)
    Z, u, eat = look(away)
    good, old, new, out = L.houses[0][1], (eat == 0) | (eat == 1), eat >= 2, []
    for quiet in (False, True):
        A, C = X[:, 27:], Z[:, 27:].copy()
        if quiet:
            C[:, ~A.any(0)] = 0
        m, sd = A.mean(0), A.std(0) + 0.05  # the same scale for every number, from his days at home
        A, C = (A - m) / sd, (C - m) / sd
        heads = [Head(A, y, ate >= 0, np.random.default_rng([seed, 21, i])) for i in range(5)]
        at, said = (np.array([h(q) for h in heads]) for q in (A, C))
        mean, apart = said.mean(0), said.std(0)
        out.append((at.mean(0)[ate == good].mean(), at.mean(0)[ate == 1 - good].mean(), at.std(0)[ate >= 0].mean(), mean[eat == good].mean(), mean[eat == 1 - good].mean(), apart[old].mean(),
                    mean[new].mean(), apart[new].mean(), auc(np.abs(mean)[old], np.abs(mean)[new]), y[ate == good].mean(), y[ate == 1 - good].mean(), u[eat == good].mean(), u[eat == 1 - good].mean()))
    return np.array(out)


if __name__ == "__main__":
    with ProcessPoolExecutor(int(sys.argv[1])) as ex:
        X = np.array(list(ex.map(bob, range(4024, 4048))))
    say = lambda t, i, s=100: print(f"   {t:88s} {H.show(H.interval(s * X[:, 0, i])):26s} {H.show(H.interval(s * X[:, 1, i]))}")
    print(f"{len(X)} Bobs. What a bite feels like, in hundredths of hunger (a full Bob feels less of a good bite)")
    print(f"   {'':88s} {'as in look 5':26s} unknown senses stay silent")
    say("at home, good food: what he felt", 9), say("at home, good food: the committee says", 0), say("at home, bad food: what he felt", 10), say("at home, bad food: the committee says", 1), say("   how far apart the five are", 2)
    say("in B, the food that was good at home: what he felt", 11), say("in B, the food that was good at home: the committee says", 3)
    say("in B, the food that was bad at home: what he felt", 12), say("in B, the food that was bad at home: the committee says", 4), say("   how far apart the five are", 5)
    say("in B, a new food: the committee says", 6), say("   how far apart the five are", 7)
    say("old or new food, told by how much the committee says (50 = dice, 100 = always right)", 8)
