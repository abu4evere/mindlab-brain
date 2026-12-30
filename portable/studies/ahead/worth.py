"""What is a trip through a hole worth? Sums before any Bob (design/portable_brain/hungry_ground_v1.md). Walkers written by us live in the land with holes; at moments with a hole one step away and hunger from .1 to .6 the land is copied, and he goes in once, and once he does not.
From there on he lives `AFTER` steps by his walk and never goes in again. What he felt = hunger times hunger, relief = 10 x how much less of it (body.py, config.py), each later step counting .9, .97 or 1 as much as the one before. When he starves his count ends there, as it does for Bob.
  python worth.py workers rising   the first form of the land, in which hunger goes on rising in the water: worth_out.txt (.9, .97, 1 a step) and worth_far_out.txt (.98, .99, .995). By the rule none of the three costs
  python worth.py workers          the land as it is now, hunger stands still in the water: worth_still_out.txt (.9, .97, .99 a step). Again none: for the good walker a late meal is worth less than the fruits he would find meanwhile. It is not the hurt that keeps him out
  python worth.py workers poor 1600   the same, and a fruit needs 1,600 steps to ripen instead of 400: a poor land. worth_poor_<steps>_out.txt
THE SECOND RULE, written 12:43, before these sums: cost .10. Of 800, 1,600 and 3,200 steps the smallest for which, for BOTH walkers and on average over the moments, going in is worth more than staying out at 1, 5 and 20 steps for somebody who counts .97, and at 60 steps for somebody who counts .99. What it is worth to .97 at 60 is only told
  nose    knows which smell is good and goes after it        dice    moves by dice.        Bob's own skill lies between the two
THE RULE FOR THE COST, written before the first sum (council, 30 Dec 2026): the greatest of .05, .10, .15 for which going in is worth more than staying out, counting .97 a step, on average over these moments, for BOTH walkers and at all four ways (1, 5, 20, 60)."""
import copy
import os
import sys
import time

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[2]), str(HERE.parent / "growing")]
from portable.worlds.holes import Holed  # noqa: E402
from portable.worlds.seeds import Laws  # noqa: E402
from walkers import nose  # noqa: E402

COSTS, WAYS, COUNT, MEAL, AFTER, LANDS, EACH = (.05, .10, .15), (1, 5, 20, 60), (.9, .97, 1.0), .7, 300, range(990_100, 990_112), 40
Holed.rising = "rising" in sys.argv                                         # the first form of the land (12:39, 12:41): hunger goes on rising in the water
if "far" in sys.argv or not Holed.rising:                                   # what is it worth to somebody who counts .99 a step?
    COUNT = (.9, .97, .99)
    COSTS, WAYS, LANDS, EACH = COSTS, WAYS, LANDS[:6], 20
POOR = int(sys.argv[sys.argv.index("poor") + 1]) if "poor" in sys.argv else 400
if POOR != 400:
    COSTS = (.10,)


def walk(b, dice, who):
    """His own walk, but never into a hole."""
    a = int(dice.integers(3)) if who == "dice" else nose(b, dice)
    q = b.beside()
    return a if q < 0 or a != q else int(dice.choice([x for x in range(3) if x != q]))


def after(land, way, cost, first, who, seed):
    """What he feels from now on, one number a step, until he starves or `AFTER` steps are over."""
    l = copy.deepcopy(land)
    l.way, l.cost, b, dice, felt = way, cost, l.bodies[0], np.random.default_rng(seed), [land.bodies[0].hunger ** 2]
    for t in range(AFTER):
        l.step([first if t == 0 else walk(b, dice, who)])
        felt.append(b.hunger ** 2)
        if b.ended:
            break
    g = 10 * -np.diff(felt)
    return [float((g * c ** np.arange(len(g))).sum()) for c in COUNT] + [float(b.ended), len(g)]


def life(job):
    who, seed = job
    land, dice, out, k = Holed(seed, 1, 0.0, MEAL, laws=Laws(ripen=POOR)), np.random.default_rng([seed, 9]), [], 0
    b = land.bodies[0]
    b.reset(seed * 1000)
    while len(out) < EACH and land.t < 20_000:
        q = b.beside()
        if q >= 0 and .1 <= b.hunger <= .6 and land.t > 500:
            s, other = [seed, 52, land.t], int(dice.choice([x for x in range(3) if x != q]))
            stay = after(land, 1, 0.0, other, who, s)
            out.append([b.hunger, stay] + [after(land, w, c, q, who, s) for w in WAYS for c in COSTS])
        land.step([walk(b, dice, who)])
        if b.ended:
            k += 1
            b.reset(seed * 1000 + k)
    return who, seed, out


if __name__ == "__main__":
    t0 = time.time()
    with ProcessPoolExecutor(int(sys.argv[1])) as ex:
        R = list(ex.map(life, [(w, s) for w in ("nose", "dice") for s in LANDS]))
    good, second = {c: [] for c in COSTS}, []
    for who in ("nose", "dice"):
        rows = [m for w, _, o in R if w == who for m in o]
        h = np.array([m[0] for m in rows])
        stay, go = np.array([m[1] for m in rows]), np.array([m[2:] for m in rows]).reshape(len(rows), len(WAYS), len(COSTS), -1)
        print(f"\n{who}: {len(rows)} moments in {len(LANDS)} lands, hunger {h.mean():.2f}. Going in minus staying out, counting {COUNT[0]} | {COUNT[1]} | {COUNT[2]} a step (in brackets for .97: hunger .1 to .3, .3 to .6); of 100 trips he starves within {AFTER} steps, going in / staying out")
        for i, w in enumerate(WAYS):
            for j, c in enumerate(COSTS):
                d = go[:, i, j, :3] - stay[:, :3]
                lo, hi = h < .3, h >= .3
                good[c].append(d[:, 1].mean())
                second.append(d[:, 2 if w == 60 else 1].mean())
                print(f"  way {w:2d}, cost {c:.2f}:  {d[:, 0].mean():+.2f} | {d[:, 1].mean():+.2f} ({d[lo, 1].mean():+.2f}, {d[hi, 1].mean():+.2f}) | {d[:, 2].mean():+.2f}     pays in {100 * (d[:, 1] > 0).mean():.0f} of 100 moments (.97), {100 * (d[:, 0] > 0).mean():.0f} (.9)     starved {100 * go[:, i, j, 3].mean():.0f} / {100 * stay[:, 3].mean():.0f}")
    if POOR != 400:
        sys.exit(f"\nBy the second rule {POOR} steps {'will do' if min(second) > 0 else 'will not do'}: the least of the eight worths is {min(second):+.2f}   ({time.time() - t0:.0f} s)")
    fit = [c for c in COSTS if min(good[c]) > 0]
    print("\nBy the rule the cost is", max(fit) if fit else "none of the three", f"   ({time.time() - t0:.0f} s)")
