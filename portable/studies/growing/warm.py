"""If bodies keep each other warm in winter, does it pay to stay near others? Walkers written by us, no Bob; a sum to think with, no change of the land (design/portable_brain/roundtable_need_2026-12-28.md).
ChatGPT named it (28 Dec): in winter a body burns more, less so with others at its side. Here warmth fades like a smell (1 / distance squared), because nobody in the land stands still for long.
  python warm.py 2 6 12000        workers, lands, steps
  cold c: in winter a step costs 1 + c x (1 - warmth) times as much; warmth = sum over others of 1 / distance squared, at most 1. Known to nobody.
Two kinds of walkers in one land, half and half, children are like their parent: the loner (nose of walkers.py: goes for good fruit) and the joiner (the same, but in winter and below hunger .5 he goes where it smells more of bodies, and stays when it is warm).
GUESSES (28 Dec, 19:07, before the first run): with cold 1 joiners have more children than loners 25%; with cold 3 45%. Joiners bite less often 75%. Fewer bodies with cold 90%.
  Out (19:08): with cold 1 the people dies out in 4 of 6 lands, with cold 3 in all. So a second, kinder way was added:
  python warm.py 3 6 12000 save    winter costs what it costs today, and warmth saves: a step costs 1 - s x warmth, s = 0.5 and 0.8; the joiner looks for others below hunger .7
GUESS (19:09, before it ran): with 0.8 joiners have more children than loners 35%."""
import os
import sys
import time

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

sys.path[:0] = [str(Path(__file__).resolve().parents[3]), str(Path(__file__).parent)]
from portable.worlds import growing  # noqa: E402
from portable.worlds.growing import Ground, More, Mortal  # noqa: E402
from portable.worlds.seeds import STEPS  # noqa: E402
from walkers import nose  # noqa: E402

SAVE = "save" in sys.argv or os.environ.get("SAVE") == "1"
COLD = (0.5, 0.8) if SAVE else (0.0, 1.0, 3.0)
if SAVE:
    os.environ["SAVE"] = "1"


def winter(land):
    L = land.laws
    return land.t % L.year >= L.year * (1 - L.winter)


def warmth(b, r=None, c=None):
    r, c = b.at if r is None else (r, c)
    return sum(1 / max(1., (o.at[0] - r) ** 2 + (o.at[1] - c) ** 2) for o in b.land.bodies if o is not b and not o.ended)


class Warm(Mortal):
    cold = 0.0

    def cost(self):
        c = super().cost()
        if SAVE:
            return c * (1 - self.cold * min(1., warmth(self))) if winter(self.land) else c
        return c * (1 + self.cold * (1 - min(1., warmth(self)))) if self.cold and winter(self.land) else c

    def _obs(self):                                                         # walkers do not need it
        return None


def joins(b, dice):
    if not winter(b.land) or b.hunger > (.7 if SAVE else .5) or b.stopped:
        return nose(b, dice)
    if warmth(b) >= .5:
        dr, dc = STEPS[b.heading]
        p = (b.at[0] + dr, b.at[1] + dc)
        n = b.land.laws.size
        ripe = 0 <= p[0] < n and 0 <= p[1] < n and b.land.kind[p] >= 0 and b.land.wait[p] <= 0
        return nose(b, dice) if ripe or b.pouch >= 0 or b.at in b.land.buried else 3
    (dr, dc), (r, c) = STEPS[b.heading], b.at
    left, right = (warmth(b, r + .5 * dr + s * .5 * dc, c + .5 * dc - s * .5 * dr) for s in (-1, 1))
    ahead, back = warmth(b, r + dr, c + dc), warmth(b, r - dr, c - dc)
    return (0 if left > right else 2) if back > ahead or abs(left - right) > .3 * max(left, right) else 1


def live(job):
    seed, cold, steps = job
    growing.Mortal, Warm.cold = Warm, cold
    land, dice = Ground(seed, 12, More()), np.random.default_rng([seed, 9])
    kind = {b.k: b.k % 2 for b in land.bodies}
    N = np.zeros((2, 6))                                                    # body-steps, good bites, children, hunger, starved, winter warmth
    many, w_steps = [], np.zeros(2)
    for t in range(steps):
        if not land.bodies:
            break
        land.step([(joins if kind[b.k] else nose)(b, dice) for b in land.bodies])
        for b in land.born:
            kind[b.k] = kind[b.parent.k]
            N[kind[b.k], 2] += 1
        for b in land.dead:
            N[kind[b.k], 4] += b.why == "hunger"
        cold_now = winter(land)
        for b in land.bodies:
            k = kind[b.k]
            N[k, :2] += 1, b.ate == 1
            N[k, 3] += b.hunger
            if cold_now:
                N[k, 5] += min(1., warmth(b))
                w_steps[k] += 1
        many.append(len(land.bodies))
    j = [kind[b.k] for b in land.bodies]
    return N, w_steps, np.mean(many[-steps // 4:]) if len(many) == steps else 0, np.mean(j) if j else np.nan


if __name__ == "__main__":
    t, w, n, steps = time.time(), *map(int, sys.argv[1:4])
    with ProcessPoolExecutor(w) as ex:
        R = list(ex.map(live, [(s, c, steps) for c in COLD for s in range(400, 400 + n)]))
    print(f"{n} lands, {steps} steps; loners | joiners\n{'cold':>5s}{'bodies at the end':>19s}{'joiners, % at the end, land by land':>40s}{'children / 1000 steps':>24s}{'good bites / 1000':>20s}{'starved / 1000':>17s}{'hunger %':>12s}{'warmth in winter':>18s}")
    for i, c in enumerate(COLD):
        r = R[i * n:(i + 1) * n]
        N, W = sum(x[0] for x in r), sum(x[1] for x in r)
        q = 1000 * N / N[:, :1]
        say = " ".join("  -" if np.isnan(x[3]) else f"{100 * x[3]:3.0f}" for x in r)
        print(f"{c:5.1f}{np.mean([x[2] for x in r]):19.1f}{say:>40s}{q[0, 2]:14.3f} |{q[1, 2]:6.3f}{q[0, 1]:12.2f} |{q[1, 1]:6.2f}{q[0, 4]:9.3f} |{q[1, 4]:6.3f}{q[0, 3] / 10:6.0f} |{q[1, 3] / 10:3.0f}{N[0, 5] / W[0]:11.2f} |{N[1, 5] / W[1]:5.2f}")
    print(f"{time.time() - t:.0f} s")
