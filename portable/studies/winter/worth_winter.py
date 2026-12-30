"""What is a good fruit worth to somebody who is full? Sums with walkers, no Bob (design/portable_brain/winter_copy_v1.md).
  python worth_winter.py burn seed0 lands      burn 800: the new law of fat; burn 0: the old one
On a land of `always` walkers (walkers_winter.py), at moments when one of them is full (hunger under .1) and a ripe good fruit lies one step ahead of him, the whole land is copied: once he takes it, once he turns away. Then all live 300 steps on.
What he felt: hunger times hunger, 10 x how much less of it, each later step counting .9, .97, .99 or .999 of the one before. In autumn (the year falling) and in spring (rising)."""
import copy
import sys
import time

import numpy as np

import walkers_winter as K
from portable.worlds.growing import Ground, Mortal
from portable.worlds.winter import Turning, phase, turning
import slope

COUNT, AFTER, EACH = (.9, .97, .99, .999), 300, 12


def follow(land, name, first, seed):
    l, dice = copy.deepcopy(land), np.random.default_rng(seed)
    b = next(x for x in l.bodies if x.k == name)
    felt = [b.hunger ** 2]
    for t in range(AFTER):
        l.step([first if t == 0 and x is b else K.walk(x, dice, "always") for x in l.bodies])
        felt.append(1.0 if b.ended and b.why == "hunger" else b.hunger ** 2)
        if b.ended:
            break
    g = -10 * np.diff(felt)
    return [float((g * c ** np.arange(len(g))).sum()) for c in COUNT]


if __name__ == "__main__":
    burn, s0, n, t0 = float(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), time.time()
    Mortal._obs = lambda self: None
    out = {"autumn": [], "spring": []}
    for s in range(s0, s0 + n):
        L = Turning(size=slope.SIZE, most=slope.MOST, cold=.25, burn=burn)
        land, dice, got = turning(Ground)(s, 12, L), np.random.default_rng([s, 9]), {"autumn": 0, "spring": 0}
        while land.t < 4_000 and min(got.values()) < EACH and land.bodies:
            p = phase(land.t, L)
            q = "autumn" if .1 <= p < .4 else "spring" if .6 <= p < .9 else ""
            if land.t > 800 and q and got[q] < EACH and dice.random() < .05:
                for b in land.bodies:
                    if b.hunger < .1 and K.ahead(b, 1):
                        side = next((x for x in (0, 2) if not K.ahead(b, x)), None)
                        if side is not None and b.dies > b.t + AFTER:
                            out[q].append(np.subtract(follow(land, b.k, 1, [s, land.t]), follow(land, b.k, side, [s, land.t])))
                            got[q] += 1
                            break
            land.step([K.walk(b, dice, "always") for b in land.bodies])
    for q, v in out.items():
        v = np.array(v)
        print(f"burn {burn:g} {q}: {len(v)} moments. Taking it minus leaving it, counting .9 | .97 | .99 | .999 a step: " + " | ".join(f"{m:+.2f} (+-{e:.2f})" for m, e in zip(v.mean(0), v.std(0) / len(v) ** .5)), flush=True)
    print(f"{time.time() - t0:.0f} s")
