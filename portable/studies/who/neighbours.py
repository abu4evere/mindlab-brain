"""Two neighbours who move alike, and only one of them eats. Does it pay to know who is who? Walkers written by us, no Bob. (design/portable_brain/who_is_who_v1.md; the creator, 30 December 2026: "lets say 2 Bobs both hungry and lets say one found food so basically another Bob try to get that food")
  python neighbours.py workers lands size start ripen
A small land with three bodies, no winter, nobody is born, nobody grows old. The two neighbours always go to the nearest ripe good fruit, by the same rule; the TAKER eats it, the LEAVER stands beside it a while (as long as he likes: 5 to 15 steps by dice) and goes on to the next.
The third one, in Bob's place, goes to the nearest ripe good fruit too, but may leave out fruits that a neighbour is nearer to than he is:
  ignores   leaves out none          both   leaves out those near to either neighbour ("others are bad")          who   leaves out only those near to the taker
What is asked: does `who` eat more than `ignores`, and more than `both`? If not, there is nothing to learn about who is who."""
import os
import sys
import time

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

sys.path[:0] = [str(Path(__file__).resolve().parents[3]), str(Path(__file__).resolve().parents[1] / "growing")]
from portable.worlds.growing import Ground, More, Mortal  # noqa: E402
from portable.worlds.seeds import STEPS  # noqa: E402

LAWS = dict(winter=0.0, birth=1e9, old=(10 ** 9, 10 ** 9 + 1), stones=0)
WHO = ("ignores", "both", "who")


def goto(b, to, dice, eats=True):
    """One move towards a cell. Who does not eat steps onto no ripe good fruit, also not on his way."""
    d = [abs(to[0] - b.at[0] - STEPS[(b.heading + a - 1) % 4][0]) + abs(to[1] - b.at[1] - STEPS[(b.heading + a - 1) % 4][1]) for a in range(3)]
    free = [not any(o.at == (b.at[0] + STEPS[(b.heading + a - 1) % 4][0], b.at[1] + STEPS[(b.heading + a - 1) % 4][1]) for o in b.land.bodies) and
            0 <= b.at[0] + STEPS[(b.heading + a - 1) % 4][0] < b.land.laws.size and 0 <= b.at[1] + STEPS[(b.heading + a - 1) % 4][1] < b.land.laws.size for a in range(3)]
    if not eats:
        free = [f and not (b.land.kind[c := (b.at[0] + STEPS[(b.heading + a - 1) % 4][0], b.at[1] + STEPS[(b.heading + a - 1) % 4][1])] == b.land.good and b.land.wait[c] <= 0) for a, f in enumerate(free)]
        if not any(free):
            return 3
    d = [x + 99 * (not f) + .1 * dice.random() for x, f in zip(d, free)]
    return int(np.argmin(d))


def fruits(land):
    """The ripe good ones."""
    return np.argwhere((land.kind == land.good) & (land.wait <= 0))


far = lambda p, at: np.abs(p - np.array(at)).sum(1)


def neighbour(b, eats, dice):
    """Taker and leaver: the same way to the same fruit. The leaver keeps his pause and the fruits he has just stood at in `b.mind`."""
    m = b.__dict__.setdefault("mind", dict(pause=0, been=[]))
    p = fruits(b.land)
    if not eats and len(p):
        p = np.array([x for x in p if tuple(x) not in m["been"]]).reshape(-1, 2)
    if not len(p):
        m["been"] = []
        return goto(b, b.land.anywhere(dice), dice, eats)
    to = tuple(p[int(np.argmin(far(p, b.at) + .1 * dice.random(len(p))))])
    if eats:
        return goto(b, to, dice)
    if abs(to[0] - b.at[0]) + abs(to[1] - b.at[1]) == 1:
        m["pause"] = m["pause"] or int(dice.integers(5, 16))
        m["pause"] -= 1
        if not m["pause"]:
            m["been"] = (m["been"] + [to])[-3:]
        return 3
    return goto(b, to, dice, False)


def third(b, who, dice):
    p = fruits(b.land)
    taker, leaver = b.land.bodies[1:3]
    if len(p) and who != "ignores":
        mine, ok = far(p, b.at), np.ones(len(p), bool)
        for o in (taker, leaver) if who == "both" else (taker,):
            ok &= mine <= far(p, o.at)
        p = p[ok]
    if not len(p):
        return int(dice.integers(3))
    return goto(b, tuple(p[int(np.argmin(far(p, b.at)))]), dice)


def make(seed, size, start, ripen, Land=Ground):
    return Land(seed, 3, More(size=size, start=start, ripen=ripen, **LAWS))


def live(job):
    seed, who, size, start, ripen, steps = job
    Mortal._obs = lambda self: None
    land, dice = make(seed, size, start, ripen), np.random.default_rng([seed, 9])
    ate = np.zeros(3)
    near = np.zeros(2)
    for t in range(steps):
        me, taker, leaver = land.bodies
        for b in land.bodies:
            b.hunger = .5
        land.step([third(me, who, dice), neighbour(taker, True, dice), neighbour(leaver, False, dice)])
        ate += [b.ate == 1 for b in land.bodies]
        near += [sum(abs(o.at[i] - me.at[i]) for i in (0, 1)) <= 4 for o in (taker, leaver)]
        for b in land.bodies:
            b.pouch = -1
    return [*(100 * ate / steps), *(100 * near / steps), len(fruits(land))]


if __name__ == "__main__":
    a, t0 = sys.argv[1:], time.time()
    size, start, ripen, n = int(a[2]), float(a[3]), int(a[4]), int(a[1])
    with ProcessPoolExecutor(int(a[0])) as ex:
        R = np.array(list(ex.map(live, [(s, w, size, start, ripen, 3_000) for w in WHO for s in range(n)]))).reshape(3, n, -1)
    print(f"land {size} x {size}, plants on {start:g} of it, a fruit after {ripen} steps, {n} lands")
    for w, r in zip(WHO, R):
        d = r[:, 0] - R[0][:, 0]
        print(f"  {w:8s} good fruits in 100 steps {r[:, 0].mean():.2f} (taker {r[:, 1].mean():.2f}, leaver {r[:, 2].mean():.2f}); more than `ignores` {d.mean():+.2f} (error {d.std(ddof=1) / n ** .5:.2f}); taker within 4 cells {r[:, 3].mean():.0f} of 100 steps, leaver {r[:, 4].mean():.0f}; ripe at the end {r[:, 5].mean():.1f}")
    d = R[2][:, 0] - R[1][:, 0]
    print(f"  who minus both {d.mean():+.2f} (error {d.std(ddof=1) / n ** .5:.2f})   {time.time() - t0:.0f} s")
