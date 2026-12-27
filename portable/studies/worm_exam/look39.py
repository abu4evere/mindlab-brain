"""Look 39: is it true that smells which carry far are hard for him, and WHY? (Look 38 only hinted at it, seen afterwards; and pure.py says that the air names the nearest food just as well when smells carry far.)
  python look39.py run 6
  python look39.py show
The same room for all (7, 2 good, 2 bad), the same 24 old Bobs, home 6,000 steps, then the exam at home. Mixed smells unless said.
  short, far         how far smells carry (normal is look 37: 51)
  far, stretched     like far, but every sense number is shifted and stretched by a fixed amount, so that it moves as much as with short: is it only that the differences are small?
  short, own / far, own   every smell has its own number (the easy nose; normal is look 36: 80). This is the most that "he knows every smell when he meets it" could bring: the creator's idea of 26 Dec, 21:20, if it worked perfectly.
GUESSES (26 Dec, 21:21, before the first of these lives): short 65, far 25, far stretched 45, short own 88, far own 60."""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np

import look36 as L
import look37
import worm as W
from dial import Dial

OUT, SEEDS = L.OUT.with_name("worm_look_why"), range(4096, 4120)
ARMS = {"short": ("short", 0, 0), "far": ("far", 0, 0), "far, stretched": ("far", 1, 0), "short, own": ("short", 0, 1), "far, own": ("far", 0, 1)}
file = lambda arm, seed: OUT / f"{arm.replace(', ', '_')}_{seed}.json"
room = lambda reach: ((7, 2, 2, reach),) * 2


def spread(seed, reach):
    """Middle and spread of each of the 12 smell numbers, over two walks of random moves."""
    w, dice, x = Dial(seed, room(reach)), np.random.default_rng([seed, 47]), []
    for k in range(2):
        w.reset(seed * 100 + k)
        while not w.ended:
            x.append(w.step(int(dice.integers(3))).senses[:12])
    return np.mean(x, 0), np.std(x, 0)


class Nose(Dial):
    def __init__(self, seed, arm, **k):
        reach, stretch, own = ARMS[arm]
        self.fit = spread(seed, "far") + spread(seed, "short") if stretch else None
        super().__init__(seed, room(reach), **k)
        if own:
            self.pattern = np.eye(4, 6)                                      # smell k wakes only receptor k
    def smells(self):
        x = super().smells()
        if self.fit is not None and hasattr(self, "fall"):
            m, s, m2, s2 = self.fit
            x = (x - m) / s * s2 + m2
        return x


class Life(look37.Life.__bases__[0]):
    def __init__(self, seed, arm):
        real = W.Worm
        W.Worm = lambda goods, ghost: Nose(seed, arm)
        try:
            super().__init__(seed, "worm")
        finally:
            W.Worm = real


def one(arm, seed):
    life = Life(seed, arm)
    a = life.go(W.HOME, 6_000)[-2_000:]
    file(arm, seed).write_text(json.dumps({"exam": life.exam(W.HOME), "bites": [1_000 * a[:, 2].mean(), 1_000 * a[:, 3].mean()]}))


if __name__ == "__main__":
    if sys.argv[1] == "run":
        OUT.mkdir(parents=True, exist_ok=True)
        jobs, t = [(a, s) for s in SEEDS for a in ARMS if not file(a, s).exists()], time.time()
        with ProcessPoolExecutor(int(sys.argv[2])) as ex:
            for f in as_completed([ex.submit(one, *j) for j in jobs]):
                f.result()
        print("ALL DONE", len(jobs), f"lives in {(time.time() - t) / 60:.1f} min")
    else:
        X = {}
        for a in ARMS:
            D = [json.loads(file(a, s).read_text()) for s in SEEDS]
            b = np.array([d["exam"] for d in D], float)[..., 0]
            X[a] = 100 * ((b == 1).mean(1) - (b == 0).mean(1))
            print(f"{a:16s} balance {L.interval(X[a]):22s} good bites {np.mean([d['bites'][0] for d in D]):.0f}, bad {np.mean([d['bites'][1] for d in D]):.0f} of 1,000 steps")
        for a, b in (("short", "far"), ("far, stretched", "far"), ("far, own", "far"), ("short, own", "short"), ("short, own", "far, own")):
            print(f"{a + ' minus ' + b:34s}{L.interval(X[a] - X[b])}")
        for r in ("short", "normal", "far"):
            print("how much a smell number moves,", r, np.mean([spread(s, r)[1] for s in SEEDS]).round(3), "| its middle", np.mean([spread(s, r)[0] for s in SEEDS]).round(2))
