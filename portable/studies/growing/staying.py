"""When does staying pay more than wandering? Walkers written by us, no Bob (design/portable_brain/seeds_world_v1.md, "Staying").
The creator, 27 Dec 2026, about 22:12 (a pasted text): a place that becomes more valuable the longer he lives there; no built-in concept of home; staying should simply become more beneficial than leaving.
Two things are looked at together, both plain nature and neither of them a word about places:
  resting    a body can stay where it is. It costs as much hunger as a step ("same"), or a third of it ("third": a resting person burns about a third of what a walking one does)
  crowding   4, 16 or 32 bodies in the same land, half of them settlers, half wanderers
Both walkers have the same nose and rest when they are full (hunger below .3). The only difference: below .5 the settler goes back to his own place when he is more than 3 cells away, the wanderer does not care where he is.
  python staying.py 6
GUESSES (22:17, before the first run)
  With 4 bodies the wanderer is less hungry, whatever resting costs (75%): there is fruit everywhere.
  With 32 and "third" the settlers are less hungry and starve less (45%): a garden saves steps, but the wanderers eat in it too.
  "third" helps the settlers more than the wanderers (65%)."""
import os
import sys
import time

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from dataclasses import replace  # noqa: E402

import numpy as np  # noqa: E402

from walkers import Land, Laws, nose  # noqa: E402

REST, MANY, LANDS, STEPS = {"same": 1 / 200, "third": 1 / 600}, (4, 16, 32), 6, 9_000


def far(b, home):
    return max(abs(b.at[0] - home[0]), abs(b.at[1] - home[1])) > 3


def live(job):
    """Last third: for settlers and wanderers: hunger, starved of 1,000 steps, good bites of 1,000 steps, part of the steps he rests; and good plants near him; then plants of 100 cells, good plants near any cell."""
    seed, rest, many = job
    land, dice, life = Land(seed, "here", many, replace(Laws(), rest=REST[rest])), np.random.default_rng([seed, 9]), 0
    for b in land.bodies:
        b.reset(seed * 1000)
    home, c, n = [b.at for b in land.bodies], np.zeros((many, 5)), land.laws.size
    for t in range(STEPS):
        a = []
        for b, h in zip(land.bodies, home):
            if b.ended:
                life += 1
                b.reset(seed * 1000 + life)
            stays = b.k % 2 == 0
            a.append(3 if b.hunger < .3 and not (stays and far(b, h)) else nose(b, dice, h if stays and b.hunger < .5 else None))
        land.step(a)
        if t >= 2 * STEPS // 3:
            if t % 100 == 0:
                g = np.pad((land.kind == land.good).astype(int), 2)
                near = np.array([[g[r:r + 5, q:q + 5].sum() for q in range(n)] for r in range(n)])
            for b, m in zip(land.bodies, a):
                c[b.k] += b.hunger, b.ended, b.ate == 1, m == 3, near[b.at]
    c /= STEPS - 2 * STEPS // 3
    c *= 100, 1000, 1000, 100, 1
    return [c[::2].mean(0), c[1::2].mean(0)], 100 * (land.kind >= 0).mean(), near.mean()


if __name__ == "__main__":
    t, rows = time.time(), [(r, m) for m in MANY for r in REST]
    with ProcessPoolExecutor(int(sys.argv[1])) as ex:
        R = iter(ex.map(live, [(s, *q) for q in rows for s in range(LANDS)]))
        print(f"{LANDS} lands each, {STEPS} steps, last third; settlers | wanderers, and settlers minus wanderers with the smallest and largest of the lands\n{'bodies, resting':18s}{'hunger':>12s}{'starved':>14s}{'good bites':>14s}{'rests %':>12s}{'good near him':>16s}{'near any':>10s}{'plants %':>10s}   hunger, difference")
        for r, m in rows:
            X = [next(R) for _ in range(LANDS)]
            q, d = np.mean([x[0] for x in X], 0), np.array([x[0][0][0] - x[0][1][0] for x in X])
            print(f"{m:3d}  {r:13s}{q[0, 0]:6.0f} |{q[1, 0]:4.0f}{q[0, 1]:8.2f} |{q[1, 1]:4.2f}{q[0, 2]:8.0f} |{q[1, 2]:4.0f}{q[0, 3]:7.0f} |{q[1, 3]:3.0f}{q[0, 4]:10.1f} |{q[1, 4]:4.1f}{np.mean([x[2] for x in X]):10.1f}{np.mean([x[1] for x in X]):10.0f}   {d.mean():+.1f} ({d.min():+.1f} to {d.max():+.1f})", flush=True)
    print(f"{time.time() - t:.0f} s")
