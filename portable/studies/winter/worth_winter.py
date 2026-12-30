"""What is a good fruit worth to somebody who is full? Sums with walkers, no Bob (design/portable_brain/winter_copy_v1.md).
  python worth_winter.py burn seed0 lands [cold] [raw file] [meal=.7 ...] [hungry] [leave | habit] [thin]      burn 800: the new law of fat; burn 0: the old one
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


def follow(land, name, first, seed, then="always", others="always"):
    l, dice = copy.deepcopy(land), np.random.default_rng(seed)
    b = next(x for x in l.bodies if x.k == name)
    felt = [b.hunger ** 2]
    for t in range(AFTER):
        l.step([first if t == 0 and x is b else K.walk(x, dice, then if x is b else others, .1) for x in l.bodies])
        felt.append(1.0 if b.ended and b.why == "hunger" else b.hunger ** 2)
        if b.ended:
            break
    g = -10 * np.diff(felt)
    return [float((g * c ** np.arange(len(g))).sum()) for c in COUNT]


if __name__ == "__main__":
    other, hungry = {k: float(v) for k, v in (x.split("=") for x in sys.argv if "=" in x)}, "hungry" in sys.argv      # hungry: the same for somebody whose hunger is .4 to .6, to compare
    way = next((x for x in sys.argv if x in ("leave", "habit")), "back")        # back: who turned away always eats, so he comes back for it; leave: both go on as somebody who leaves fruit when full; habit: always against never, from now on
    all_ = "never" if "thin" in sys.argv else "always"                       # thin: everybody in this land leaves fruit when full, as a Bob who has not learned it yet; so he whom we ask is not fat already
    sys.argv = [x for x in sys.argv if "=" not in x and x not in ("hungry", "leave", "habit", "thin")]
    burn, s0, n, t0 = float(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), time.time()
    cold = float(sys.argv[4]) if len(sys.argv) > 4 else .25
    Mortal._obs = lambda self: None
    out, fat = {"autumn": [], "spring": []}, {"autumn": [], "spring": []}
    for s in range(s0, s0 + n):
        L = Turning(size=slope.SIZE, most=slope.MOST, cold=cold, burn=burn, **other)
        land, dice, got = turning(Ground)(s, 12, L), np.random.default_rng([s, 9]), {"autumn": 0, "spring": 0}
        while land.t < 4_000 and min(got.values()) < EACH and land.bodies:
            p = phase(land.t, L)
            q = "autumn" if .1 <= p < .4 else "spring" if .6 <= p < .9 else ""
            if land.t > 800 and q and got[q] < EACH and dice.random() < .05:
                for b in land.bodies:
                    if (.4 <= b.hunger <= .6 if hungry else b.hunger < .1) and K.ahead(b, 1):
                        side = next((x for x in (0, 2) if not K.ahead(b, x)), None)
                        if side is not None and b.dies > b.t + AFTER:
                            f = lambda first, then: follow(land, b.k, first, [s, land.t], then, all_)
                            out[q].append(np.subtract(f(1, "always"), f(side, "always")) if way == "back" else np.subtract(f(1, "never"), f(side, "never")) if way == "leave" else np.subtract(f(1, "always"), f(side, "never")))
                            got[q] += 1
                            fat[q].append(b.fat)
                            break
            land.step([K.walk(b, dice, all_, .1) for b in land.bodies])
    if len(sys.argv) > 5:
        np.savez(sys.argv[5], **{q: np.array(v).reshape(-1, len(COUNT)) for q, v in out.items()})
    for q, v in out.items():
        v = np.array(v)
        print(f"burn {burn:g} {other} {'hungry' if hungry else 'full'} {way} {q}: {len(v)} moments, his fat {np.mean(fat[q] or [0]):.1f}. Taking it minus leaving it, counting .9 | .97 | .99 | .999 a step: " + " | ".join(f"{m:+.2f} (+-{e:.2f})" for m, e in zip(v.mean(0), v.std(0) / len(v) ** .5)), flush=True)
    print(f"{time.time() - t0:.0f} s")
