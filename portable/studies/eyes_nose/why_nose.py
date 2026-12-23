"""Why does he not use the nose? A look inside 8 spare Bobs (1800-1807), body fog + two tips, lives as in pilot.py. Read-only: nothing is changed in him.
1 how loud: how much each kind of number moves (its variance), because his senses part is taught to guess the next raw numbers, all with the same weight.
2 does it arrive: a straight-line reader (ridge) is taught on lives 101-110 to read things from his inner state (24 numbers), and tested on lives 111-120. Share explained (R2), 100 = perfect.
  Beside it the same reader on the raw numbers, and on the inner state of a twin that never learned.
python why_nose.py 2"""
import os

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
import sys  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

import numpy as np  # noqa: E402

import pilot as p  # noqa: E402


def one(seed):
    world, X = p.EyesNoseSnake(2, "two", False, size=10, n_apples=2, life=600), []
    ag, raw = p.FastAgent(p.Config(), np.random.default_rng(seed)), p.FastAgent(p.Config(), np.random.default_rng(seed))
    ag.attach(world)
    raw.attach(world)
    raw.learning = False
    for k in range(p.LIVES):
        obs = p.check_obs(world.reset(seed * 1000 + k), world)
        while not obs.done:
            a = ag.act(obs)
            if k >= 100:
                raw.act(obs)
                X.append((k, obs.senses.copy(), ag.z.copy(), raw.z.copy()))
            nxt = p.check_obs(world.step(a), world)
            ag.learn(obs, a, nxt)
            obs = nxt
    k, S, Z, N = (np.array(v) for v in zip(*X))
    want = {"left tip minus right tip": S[:, 24] - S[:, 25], "smell, both tips": S[:, 24] + S[:, 25], "an apple beside or before him (rays)": S[:, 2:24:3].max(1),
            "a wall next to him (rays)": S[:, 0:24:3].max(1), "his own body around him (rays, sum)": S[:, 1:24:3].sum(1)}
    fit, out = k < 110, {}
    for name, y in want.items():
        for src, F in (("raw", S), ("code", Z), ("newborn", N)):
            m, s = F[fit].mean(0), F[fit].std(0) + 1e-9
            A = (F - m) / s
            w = np.linalg.solve(A[fit].T @ A[fit] + 1.0 * np.eye(A.shape[1]), A[fit].T @ (y[fit] - y[fit].mean()))
            e = y[~fit] - y[fit].mean() - A[~fit] @ w
            out[name, src] = 100 * (1 - (e ** 2).mean() / y[~fit].var())
    loud = {"wall numbers": S[:, 0:24:3].var(0).mean(), "body numbers": S[:, 1:24:3].var(0).mean(), "apple numbers": S[:, 2:24:3].var(0).mean(), "one tip": S[:, 24:].var(0).mean(), "left minus right": (S[:, 24] - S[:, 25]).var()}
    return seed, out, loud


if __name__ == "__main__":
    with ProcessPoolExecutor(int(sys.argv[1]), max_tasks_per_child=1) as ex:
        R = list(ex.map(one, range(1800, 1808)))
    print("how loud (variance), mean of 8 Bobs:", {k: float(f"{np.mean([r[2][k] for r in R]):.2g}") for k in R[0][2]})
    print(f"{'share explained, median of 8 Bobs':42s} raw  his code  newborn code")
    for name in dict.fromkeys(k for k, _ in R[0][1]):
        print(f"  {name:40s}" + "".join(f"{np.median([r[1][name, s] for r in R]):7.0f}" for s in ("raw", "code", "newborn")))
