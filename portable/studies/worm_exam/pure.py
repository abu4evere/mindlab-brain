"""No Bob here, only the air. How much does what the nose feels look like the smell of ONE food, the nearest one? (1 = exactly that smell; the smells themselves are about 0.8 alike)
  air      all he smells now
  change   what is different from one step before (a smell that stays the same has faded away)
Random moves in the plain room (7, 2 good, 2 bad), 24 old Bobs' smells. `named`: how often the remembered pure smell that fits best is the one of the nearest food (guessing: 50 of 100).
  python pure.py"""
import numpy as np

from dial import FALL, Dial

cos = lambda a, b: a @ b / max(1e-12, np.linalg.norm(a) * np.linalg.norm(b))
print("smells carry | nearest food 1-2 steps away: air, change (named right of 100) | 3 or more: air, change")
for reach in FALL:
    R = {(near, what): [] for near in (True, False) for what in ("air", "change")}
    for s in range(4096, 4120):
        w, dice = Dial(s, ((7, 2, 2, reach),) * 2), np.random.default_rng(s)
        w.reset(s)
        old = None
        while not w.ended:
            w.step(int(dice.integers(3)))
            air = w.smells().reshape(2, 6).sum(0)
            d, k = min((np.hypot(p[0] - w.at[0], p[1] - w.at[1]), k) for p, k in w.food.items())
            if old is not None and w.ate < 0 and not w.stopped:
                for what, v in (("air", air), ("change", air - old)):
                    fit = [cos(v, w.pattern[j]) for j in (0, 1)]
                    fit = np.abs(fit) if what == "change" else fit          # nearer or further away, the same smell
                    R[d < 2.5, what].append((fit[k], np.argmax(fit) == k))
            old = air
    print(f"{reach:12s} |", " | ".join(", ".join("{:.2f} ({:.0f})".format(np.mean([x[0] for x in R[n, q]]), 100 * np.mean([x[1] for x in R[n, q]])) for q in ("air", "change")) for n in (True, False)))
