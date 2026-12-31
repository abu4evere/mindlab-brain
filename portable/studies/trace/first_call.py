"""What is a call worth to somebody who does not know the rest yet? A walker of ours in the scenes of the half call: his first move at a closed fruit is a call or another one, all later moves are by dice (or he pushes at the fruit with chance p). What he felt from there to the end of the scene, .9 a step; and how many closed scenes it takes before the difference stands out of its own noise (2 standard errors, call in one of four).
  python first_call.py long p seed steps"""
import sys

import back as K
import numpy as np

sys.path.insert(0, str(K.HERE.parent / "voice"))
import scene2 as S  # noqa: E402


def run(long, p, seed, steps=40_000):
    S.LONG["call"] = long
    land, d = S.Scene(seed, "call", "now"), np.random.default_rng([seed, 96])
    b, at, got, k = land.bodies[0], -1, [], 0
    b.reset(0)
    for _ in range(steps):
        if at != len(land.scenes):
            at, n = len(land.scenes), 0
            if land.what:
                got.append([0, 0.0, 0])
        b.hunger = max(.3, min(.7, b.hunger))                               # somewhat hungry, never starving: it is about the call
        e = [S.walk_(land.hard, (b.at[0] + S.STEPS[(b.heading + a - 1) % 4][0], b.at[1] + S.STEPS[(b.heading + a - 1) % 4][1])) for a in range(3)] if land.hard != S.NONE else None
        a = int(d.integers(4)) if n == 0 or e is None or d.random() > p else int(np.argmin(e))
        what, h = land.what, b.hunger
        b.step(a)
        if what:
            if n == 0:
                got[-1][0] = int(a == 3)
            got[-1][1] += 10 * (h ** 2 - b.hunger ** 2) * .9 ** n
            got[-1][2] |= int(b.ate == 1)
        n += 1
    x = np.array(got[:-1])
    c, o = x[x[:, 0] == 1], x[x[:, 0] == 0]
    diff, sd = c[:, 1].mean() - o[:, 1].mean(), x[:, 1].std()
    need = (2 * sd / diff) ** 2 * (1 / .25 + 1 / .75) if diff > 0 else np.inf
    return long, p, len(x), 100 * c[:, 2].mean(), 100 * o[:, 2].mean(), diff, sd, need


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    jobs = [(long, p) for long in (9, 12) for p in (0.0, .5, .9)]
    with ProcessPoolExecutor(2) as ex:
        for r in ex.map(run, *zip(*[(l, p, 7) for l, p in jobs])):
            print("scene of {} steps, pushes on with chance {}: {} closed scenes; eats after calling first {:.0f}, after another first move {:.0f} of 100; a call first is worth {:+.2f} (one scene varies by {:.2f}); stands out after about {:.0f} closed scenes".format(*r), flush=True)
