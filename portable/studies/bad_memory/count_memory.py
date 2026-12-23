"""What is in Bob's memory after a long time in another world? For the draft of part 2 (the cure). Read-only: nothing about Bob changes.
Pilot seeds 1190-1197 only, never a test Bob, never an exam. python count_memory.py 7"""
import os

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
import sys  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

import numpy as np  # noqa: E402

from run_forget import LONG, SCHOOL, ButtonWorld, Config, FastAgent, SnakeWorld, board, check_obs, fates  # noqa: E402


def one(job):
    arm, seed = job
    snake, buttons = SnakeWorld(size=10, n_apples=2, life=600), ButtonWorld()
    ag, bad, out = FastAgent(Config(), np.random.default_rng(seed)), [], []

    def live(phase, k, w):
        obs, n = check_obs(w.reset(board(seed, phase, k)), w), 0
        while not obs.done:
            a = ag.act(obs)
            if phase == 0:
                bad.append(fates(w)[a] > 0)
            nxt = check_obs(w.step(a), w)
            ag.learn(obs, a, nxt)
            obs, n = nxt, n + 1
        return n

    def count(steps):
        m, v, kept = (np.asarray(x) for x in ag.memory())
        c, s = np.array(bad), len(bad)
        out.append([steps, kept.sum(), kept[:s][c].sum(), kept[:s][~c].sum(), c.sum(), (~c).sum(), m[:s][~c].sum(), v[:s][~c].sum(), m.sum(), v.sum()])

    ag.attach(snake)
    for k in range(SCHOOL):
        live(0, k, snake)
    count(0)
    if arm == "away":
        ag.attach(buttons)
    n, k, mark = 0, 0, 2500
    while n < LONG:
        n += live(1, k, snake if arm == "home" else buttons)
        k += 1
        if n >= mark or n >= LONG:
            count(n)
            mark = n + 2500
    return arm, seed, out


if __name__ == "__main__":
    jobs = [(a, s) for a in ("away", "home") for s in range(1190, 1198)]
    with ProcessPoolExecutor(int(sys.argv[1])) as ex:
        res = list(ex.map(one, jobs))
    for arm in ("away", "home"):
        R = [np.array(o, float) for a, _, o in res if a == arm]
        print(f"\n{arm.upper()}: 8 Bobs. In his memory (5,000 places)")
        for i in range(min(len(r) for r in R)):
            A = np.array([r[i] for r in R])
            print(f"  after {A[:, 0].mean():6.0f} steps away: school crashes {A[:, 2].mean():5.1f} of {A[:, 4].mean():5.1f} | ordinary school moments {A[:, 3].mean():6.0f} of {A[:, 5].mean():6.0f} "
                  f"({100 * A[:, 3].sum() / A[:, 5].sum():4.1f}%, Bobs {(100 * A[:, 3] / A[:, 5]).min():.0f}-{(100 * A[:, 3] / A[:, 5]).max():.0f}%) = {100 * A[:, 3].sum() / A[:, 1].sum():4.1f}% of the store")
        F, L = np.array([r[0] for r in R]), np.array([r[-1] for r in R])
        d = L - F
        print(f"  relived in the long time: ordinary school moments are {100 * d[:, 6].sum() / d[:, 8].sum():.1f}% of all draws of the part that predicts, {100 * d[:, 7].sum() / d[:, 9].sum():.1f}% of the part that scores")
