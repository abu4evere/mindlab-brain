"""One Bob with one rule for the volume of his senses (design/portable_brain/one_bob_looks_v1.md). The creator, 27 Dec 2026: what is relevant, not what is strong; learned, not assigned by us.
  python one.py check                              the rule itself, without lives: what does he make loud after 500, 1,000, 2,000, 4,000 steps?
  python one.py run 6 4120 4168 told even dice     parts=worm,stay,snake,eyes to choose; lives that are done are skipped
  python one.py show 4120 4168 now "soft big long" told even dice
His senses are heard twice, each time half of the volume: once as they come in (nothing is ever turned down), once taken apart, where every direction is as loud as it has told, in his own life so far, about how his hunger changes at the next step.
  told   that
  even   the second half goes to all directions alike: it knows nothing about hunger
  dice   the second half goes by his hunger changes thrown together by dice: loud somewhere, but it knows nothing
All else is the Bob of the worm exam (36 numbers, 20,000 moments). Nothing of the exam's files is changed. The rule sees his senses, his moves and his hunger; no smell, wall or food is named."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "quiet_wires")]
import night as N  # noqa: E402  (first: it sets the threads and the paths)
from portable.studies.quiet_wires import brain  # noqa: E402

OUT = HERE.parents[1] / "output" / "one_bob"
ARMS = {"told": {}, "even": dict(how="even"), "dice": dict(how="dice")}


class Told(brain.Apart):
    def __init__(self, n, n_actions, how="told", plain=.5, spread=.1, ridge=30.0, seed=0):
        super().__init__(n, "soft")
        self.how2, self.plain, self.spread, self.ridge, self.dice, self.past = how, plain, spread, ridge, np.random.default_rng([seed, 73]), []
        self.k, self.x, self.u = np.zeros(n_actions), np.zeros((n_actions, n)), np.zeros(n_actions)
        self.xx, self.xu = np.zeros((n_actions, n, n)), np.zeros((n_actions, n))

    def tell(self, x, a, u):
        """What he felt, what he did, and how much better or worse it got."""
        if self.how2 == "dice":                                             # one of his own changes, but from another moment
            self.past.append(u)
            u = self.past[int(self.dice.integers(len(self.past)))]
        self.k[a] += 1
        d, e = x - self.x[a], u - self.u[a]
        self.x[a] += d / self.k[a]
        self.u[a] += e / self.k[a]
        self.xx[a] += np.outer(d, x - self.x[a])
        self.xu[a] += d * (u - self.u[a])

    def feel(self, x):
        self.n += 1
        d = x - self.m
        self.m += d / self.n
        self.felt[...] = self.m
        self.C += (np.outer(d, x - self.m) - self.C) / self.n
        if self.n % 50 == 0:
            self.T[...] = self.volume()

    def volume(self):
        n = len(self.m)
        e, V = np.linalg.eigh(self.C)
        W = V @ np.diag((np.maximum(e, 0) + self.floor) ** -.5)              # taken apart, all equally loud
        R = np.eye(n) / n
        if self.how2 != "even":
            B = [np.linalg.solve(W.T @ xx @ W + self.ridge * np.eye(n), W.T @ xu) for xx, xu in zip(self.xx, self.xu)]
            S = sum(np.outer(b, b) for b in B)
            if np.trace(S) > 0:
                R = (1 - self.spread) * S / np.trace(S) + self.spread * R
        M = W @ R @ W.T                                                      # how loud, squared
        whole = np.trace(self.C)
        M = self.plain * np.eye(n) + (1 - self.plain) * M * whole / np.trace(M @ self.C)
        e, V = np.linalg.eigh(M)
        return V @ np.diag(np.sqrt(np.maximum(e, 0))) @ V.T                  # together as loud as they came in


class Bob(brain.Bob):
    def __init__(self, seed, how="told", **k):
        self.how, self.rule = how, k
        super().__init__(seed, **N.ARMS["soft big long"])

    def attach(self, body):
        i = super().attach(body)
        if not isinstance(self.ways[i], Told):
            old, new = self.ways[i], Told(body.n_senses, body.n_actions, self.how, seed=self.seed, **self.rule)
            new.old, new.felt, new.T = old, old.felt, old.T                  # the engine reads these two
            self.ways[i] = new
        return i

    def learn(self, before, a, after):
        super().learn(before, a, after)
        self.ways[self._attached_id].tell(np.asarray(before.senses, float), a, float(np.square(before.needs).sum() - np.square(after.needs).sum()))


was_born, was_file = N.born, N.file
N.born = lambda arm, seed: Bob(seed, **ARMS[arm]) if arm in ARMS else was_born(arm, seed)
N.file = lambda part, arm, seed: OUT / arm.replace(" ", "_") / f"{part}_{seed}.json" if arm in ARMS else was_file(part, arm, seed)


def one(job):
    N.file(*job).parent.mkdir(parents=True, exist_ok=True)
    N.one(*job)


def look_at_rule(s):
    import relevant_pure as P
    out = {}
    for S, A, U, Y in (P.snake(s), P.nose(s)):
        n = S.shape[1]
        for how in ("plain", "told", "even", "dice"):
            t = Told(n, 3, how, seed=s)
            for i in range(P.CUT):
                t.feel(S[i])
                t.tell(S[i], A[i], U[i])
                if i + 1 in (500, 1_000, 2_000, 4_000):
                    X = (S - t.m) @ t.T if how != "plain" else S
                    for d in range(4):
                        Z = np.tanh(X @ np.random.default_rng([s, d]).standard_normal((n, 16)) * np.sqrt(2 / (n + 17)))
                        Z = np.c_[Z + .2 * Z.std() * np.random.default_rng([s, d, 1]).standard_normal(Z.shape), np.ones(len(Z))]
                        for name, y in Y.items():
                            f = np.linalg.solve(Z[:P.CUT].T @ Z[:P.CUT] + 1e-2 * np.eye(17), Z[:P.CUT].T @ y[:P.CUT])
                            out.setdefault((name, how, i + 1), []).append(100 * (1 - ((y[P.CUT:] - Z[P.CUT:] @ f) ** 2).sum() / ((y[P.CUT:] - y[:P.CUT].mean(0)) ** 2).sum()))
    return {k: float(np.mean(v)) for k, v in out.items()}


if __name__ == "__main__":
    a = sys.argv[2:]
    parts = next((q[6:].split(",") for q in a if q.startswith("parts=")), list(N.PARTS))
    a = [q for q in a if not q.startswith("parts=")]
    if sys.argv[1] == "check":
        with ProcessPoolExecutor(6) as ex:
            R = list(ex.map(look_at_rule, range(4400, 4406)))
        print(f"{'':26s}{'plain':>7s}" + "".join(f"{h + ' ' + str(k):>12s}" for h in ("told", "even", "dice") for k in (500, 1000, 2000, 4000)))
        for t in dict.fromkeys(k[0] for k in R[0]):
            m = lambda h, k: np.mean([r[t, h, k] for r in R])
            print(f"{t:26s}{m('plain', 4000):7.0f}" + "".join(f"{m(h, k):12.0f}" for h in ("told", "even", "dice") for k in (500, 1000, 2000, 4000)))
    elif sys.argv[1] == "run":
        jobs = [(p, q, s) for s in range(int(a[1]), int(a[2])) for q in a[3:] for p in parts if not N.file(p, q, s).exists()]
        print(len(jobs), "lives to go", flush=True)
        with ProcessPoolExecutor(int(a[0])) as ex:
            for i, _ in enumerate(ex.map(one, jobs), 1):
                if i % 48 == 0:
                    print(i, "done", flush=True)
        print("ALL DONE", flush=True)
    else:
        N.show(range(int(a[0]), int(a[1])), a[2:])
