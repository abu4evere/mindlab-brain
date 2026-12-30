"""How loud is the lesson of the land where fat is heavy? Sums with walkers, no Bob (design/portable_brain/heavy_fat_v1.md).
  python worth_heavy.py workers lands weight,weight [first land]
A land of `busy` walkers (walkers_heavy.py): so walks who has learned nothing yet. At moments when one of them is full (hunger under .1) and no ripe good fruit is within 4 cells of him the whole land is copied twice, and all live 400 steps on:
  piece   for the next 20 steps he stands still, or walks on; then he is busy again in both
  habit   from now on he stands still whenever he is full and nothing is near (`smells`), or he goes on as before (`busy`)
What he felt: hunger times hunger, 10 x how much less of it, each later step counting .97, .99, .995 or .999 of the one before. Above zero: standing still is better for him."""
import copy
import sys
import time

import numpy as np

import walkers_heavy as K
from portable.worlds.growing import Ground, Mortal
from portable.worlds.winter import Turning, turning

COUNT, AFTER, EACH, PIECE = (.97, .99, .995, .999), 400, 8, 20


def follow(land, name, still, way, seed):
    l, dice = copy.deepcopy(land), np.random.default_rng(seed)
    b = next(x for x in l.bodies if x.k == name)
    felt = [b.hunger ** 2]
    for t in range(AFTER):
        moves = []
        for x in l.bodies:
            on = True
            if x is b and still:
                on = t >= PIECE if way == "piece" else b.hunger >= K.FULL or K.around(b) > 0
            moves.append(K.nose(x, dice) if on else 3)
        l.step(moves)
        felt.append(1.0 if b.ended and b.why == "hunger" else b.hunger ** 2)
        if b.ended:
            break
    g = -10 * np.diff(felt)
    return [float((g * c ** np.arange(len(g))).sum()) for c in COUNT]


def one(job):
    import slope
    s, w = job
    Mortal._obs = lambda self: None
    L = Turning(size=slope.SIZE, most=slope.MOST, cold=.25, burn=400, weight=w)
    land, dice, out = turning(Ground)(s, 12, L), np.random.default_rng([s, 9]), []
    while land.t < 4_000 and len(out) < EACH and land.bodies:
        if land.t > 400 and dice.random() < .03:
            for b in land.bodies:
                if b.hunger < K.FULL and K.around(b) == 0 and b.dies > b.t + AFTER:
                    out.append([b.fat] + [v for way in ("piece", "habit") for v in np.subtract(follow(land, b.k, True, way, [s, land.t]), follow(land, b.k, False, way, [s, land.t]))])
                    break
        land.step([K.nose(b, dice) for b in land.bodies])
    return out


if __name__ == "__main__":
    a, t0 = sys.argv[1:], time.time()
    n, first = int(a[1]), int(a[3]) if len(a) > 3 else 500
    W = [float(x) for x in a[2].split(",")]
    with K.ProcessPoolExecutor(int(a[0])) as ex:
        R = iter(list(ex.map(one, [(s, w) for w in W for s in range(first, first + n)])))
    for w in W:
        v = np.array([x for _ in range(n) for x in next(R)])
        for i, way in enumerate(("piece", "habit")):
            x = v[:, 1 + 4 * i:5 + 4 * i]
            print(f"weight {w:g}, {way}: {len(x)} moments, his fat {v[:, 0].mean():.1f}. Standing still minus walking on, counting .97 | .99 | .995 | .999: " + " | ".join(f"{m:+.3f} (+-{e:.3f})" for m, e in zip(x.mean(0), x.std(0) / len(x) ** .5)) + f"   it jumps by {x.std(0).round(2).tolist()}")
    print(f"{time.time() - t0:.0f} s")
