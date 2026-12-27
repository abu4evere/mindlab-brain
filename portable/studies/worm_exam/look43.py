"""Look 43, own-work check for "white" (senses that always move together are taken apart): is anything given to him by it? The 24 old Bobs and worlds of look 40.
  python look43.py run 6
  python look43.py show
  newborn    the exam at home before he has lived one step
  only nose  "white" has learned from 6,000 steps of random moves at home, the brain behind it is newborn
  liar       6,000 steps at home, but how a bite feels is thrown by dice, whatever he ate
  stranger   6,000 steps in the other place, never at home, then the exam at home
  ghost      6,000 steps at home with smells that belong to invisible foods (only his good bites count, against look 40)
THE RULE: something is GIVEN if newborn, only nose, liar or stranger is above 0 with its whole 95% interval.
GUESSES (26 Dec, 21:53, before the first of these lives): newborn 0, only nose 0, liar 3, stranger 0; ghost 22 good bites of 1,000 steps (look 40: 60)."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import look36 as L
import look40
import worm as W
from dial import Dial

OUT = L.OUT.with_name("worm_look_own")
file = lambda arm, seed: OUT / f"{arm}_{seed}.json"
ARMS = ("liar", "stranger", "ghost", "only nose")


class Lying(look40.Felt):
    def reset(self, seed):
        self.lie = np.random.default_rng([seed, 7])
        return super().reset(seed)

    def step(self, a):
        was, o = self.hunger, Dial.step(self, a)
        if self.ate >= 0:                                                   # the bite feels like good or like bad food by dice
            h = was + self.hunger_rate
            self.hunger = min(1.0, max(0.0, h - self.meal) if self.lie.random() < .5 else h + self.bad)
            self.ended = self.hunger >= 1 - 1e-9 or self.t >= self.life
            o = self._obs()
        return self._through(o)


def one(job):
    arm, seed = job
    life, out = look40.Life(seed, "white"), {}
    if arm == "liar":
        out["newborn"] = life.exam(W.HOME)
        life.w.__class__ = Lying
        life.go(W.HOME, 6_000)
        out["liar"] = life.exam(W.HOME)
    elif arm == "stranger":
        life.go(W.AWAY, 6_000)
        out["stranger"] = life.exam(W.HOME)
    elif arm == "ghost":
        life.w.ghost = True
        out["good bites"] = 1_000 * life.go(W.HOME, 6_000)[-2_000:, 2].mean()
    else:
        ag, life.ag = life.ag, None                                         # nobody lives here, only the nose learns
        life.go(W.HOME, 6_000)
        life.ag = ag
        assert life.front.n > 6_000
        out["only nose"] = life.exam(W.HOME)
    file(arm, seed).write_text(json.dumps(out))


if __name__ == "__main__":
    if sys.argv[1] == "run":
        OUT.mkdir(parents=True, exist_ok=True)
        jobs = [(a, s) for a in ARMS for s in look40.SEEDS if not file(a, s).exists()]
        with ProcessPoolExecutor(int(sys.argv[2])) as ex:
            list(ex.map(one, jobs))
        print("ALL DONE", len(jobs), "lives")
    else:
        D = {a: [json.loads(file(a, s).read_text()) for s in look40.SEEDS] for a in ARMS}
        for a, n in (("liar", "newborn"), ("only nose", "only nose"), ("liar", "liar"), ("stranger", "stranger")):
            x = np.array([d[n] for d in D[a]], float)[..., 0]
            b = 100 * ((x == 1).mean(1) - (x == 0).mean(1))
            print(f"{n:10s} home {L.interval(b):22s} rooms without a bite {100 * (x < 0).mean():.0f}%   {'GIVEN' if np.percentile(b[np.random.default_rng(0).integers(24, size=(10_000, 24))].mean(1), 2.5) > 0 else 'nothing given'}")
        g, n = np.array([d["good bites"] for d in D["ghost"]]), np.array([json.loads(look40.file("white", s).read_text())["home"][0] for s in look40.SEEDS])
        print(f"good bites of 1,000 steps: his nose {n.mean():.0f}, ghost nose {g.mean():.0f}, difference {L.interval(n - g)}")
