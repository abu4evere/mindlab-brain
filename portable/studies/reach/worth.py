"""Before anybody changes what Bob guesses: is there anything in his land that a sense of place could help him guess? (28 Dec 2026, a check, no study.)

Bobs of today live in lands 77 and 78 (check lands, used by nothing else). Then other people's tools (boosted trees) guess what a body smells k steps later, from
  now      what he smells now
  moves    the same, and where his own moves take him in these k steps (seen from him)
  place    the same, and what he smelled the last time he was there (at most 1 cell away, 50 steps ago or more), and how long ago that was
Learned from half of the bodies of a land, asked about the others. 0 = no better than the mean, 1 = perfect."""
import sys
import numpy as np
import reach
from reach import DIR, long

OUT = reach.Path(__file__).resolve().parents[2] / "output" / "reach"


def record(seed, steps):
    rec, old = {}, long.Quick._obs

    def obs(self):
        o = old(self)
        rec.setdefault(self.k, []).append((self.t, *self.at, self.heading, *o.senses[:12]))
        return o
    long.Quick._obs = obs
    try:
        reach.live("mixed", seed, steps, read=False)
    finally:
        long.Quick._obs = old
    np.savez_compressed(OUT / f"worth_{seed}.npz", **{str(k): np.array(v, np.float32) for k, v in rec.items() if len(v) > 400})


def rows(R, k, dice):
    out = []
    for name, r in R.items():
        t, p, h, s = r[:, 0].astype(int), r[:, 1:3], r[:, 3].astype(int), np.log(r[:, 4:] + 1e-3)
        both = np.log(r[:, 4:10] + r[:, 10:16] + 1e-3)
        for u in range(60 + int(dice.integers(7)), len(r) - k, 7):
            f = DIR[h[u]]
            v = p[u + k] - p[u]
            old = np.flatnonzero(np.abs(p[:u - 49] - p[u + k]).max(1) <= 1)
            m = np.append(both[old[-1]], u - old[-1]) if len(old) else np.full(7, np.nan)
            out.append((name, *s[u], v @ f, v[0] * f[1] - v[1] * f[0], (h[u + k] - h[u]) % 4, *m, *both[u + k]))
    return np.array(out)


def ask(job):
    """What can be guessed `k` steps ahead in land `seed`."""
    from sklearn.ensemble import HistGradientBoostingRegressor as Trees
    seed, k = job
    R = {int(n): v.astype(float) for n, v in np.load(OUT / f"worth_{seed}.npz").items()}
    D = rows(R, k, np.random.default_rng(0))
    seen, test, say = np.isfinite(D[:, 16]), np.isin(D[:, 0], list(R)[::2]), []
    for part in (np.ones(len(D), bool), seen):
        tr, te = part & ~test, part & test
        for cols in (slice(1, 13), slice(1, 16), slice(1, 23)):
            e = v = 0
            for j in range(23, 29):
                g = Trees(max_iter=80).fit(D[tr, cols], D[tr, j]).predict(D[te, cols])
                e, v = e + ((D[te, j] - g) ** 2).sum(), v + ((D[te, j] - D[tr, j].mean()) ** 2).sum()
            say.append(1 - e / v)
    return f"land {seed}, {len(R)} bodies, {k:3d} steps later: all moments now {say[0]:.2f} moves {say[1]:.2f} place {say[2]:.2f} | only where he was before ({100 * seen.mean():.0f} of 100) now {say[3]:.2f} moves {say[4]:.2f} place {say[5]:.2f}"


if __name__ == "__main__":
    if sys.argv[1] == "record":
        record(int(sys.argv[2]), int(sys.argv[3]))
    else:
        for s in sys.argv[2:]:
            for k in (1, 3, 10, 20, 50):
                print(ask((int(s), k)), flush=True)
