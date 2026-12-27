"""Is anything given to him? Any Bob of night.py, in the worm's practice worlds (as worm_exam/look43.py did for "white").
  python own_work.py run 6 4400 4424 "soft" ...
  python own_work.py show 4400 4424 "soft" ...
  newborn    the exam at home before he has lived one step
  only nose  his way in has felt 6,000 steps of random moves at home, the brain behind it is newborn
  liar       6,000 steps at home, but how a bite feels is thrown by dice, whatever he ate
  stranger   6,000 steps in the other place, never at home, then the exam at home
  ghost      6,000 steps at home with smells that belong to invisible foods (his good bites count, against his own life with a true nose)
THE RULE: something is GIVEN if newborn, only nose, liar or stranger is above 0 with its whole 95% interval."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import night as N
from night import L, W, Dial

ARMS = ("liar", "stranger", "ghost", "only nose")
file = lambda bob, arm, seed: N.OUT / bob.replace(" ", "_") / f"own_{arm.replace(' ', '_')}_{seed}.json"


class Lying(Dial):
    def reset(self, seed):
        self.lie = np.random.default_rng([seed, 7])
        return super().reset(seed)

    def step(self, a):
        was, o = self.hunger, super().step(a)
        if self.ate >= 0:                                                   # the bite feels like good or like bad food by dice
            h = was + self.hunger_rate
            self.hunger = min(1.0, max(0.0, h - self.meal) if self.lie.random() < .5 else h + self.bad)
            self.ended = self.hunger >= 1 - 1e-9 or self.t >= self.life
            o = self._obs()
        return o


def one(job):
    bob, arm, seed = job
    life, out = N.Worm(seed, bob, ghost=arm == "ghost"), {}
    if arm == "liar":
        out["newborn"] = life.exam(W.HOME)
        life.w.__class__ = Lying
        life.go(W.HOME, 6_000)
        out["liar"] = life.exam(W.HOME)
    elif arm == "stranger":
        life.go(W.AWAY, 6_000)
        out["stranger"] = life.exam(W.HOME)
    elif arm == "ghost":
        out["good bites"] = 1_000 * life.go(W.HOME, 6_000)[-2_000:, 2].mean()
    else:
        ag, w = life.ag, life.w
        if ag.front:
            w.place, n, k = W.HOME, 0, 0
            while n < 6_000:                                                # nobody lives here, only his way in learns
                o, k = w.reset(seed * 10_000_000 + k), k + 1
                while not o.done and n < 6_000:
                    ag.ways[0].feel(np.asarray(o.senses, float))
                    o, n = w.step(int(life.dice.integers(3))), n + 1
        out["only nose"] = life.exam(W.HOME)
    p = file(bob, arm, seed)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.with_suffix(".part").write_text(json.dumps(out))
    p.with_suffix(".part").replace(p)


if __name__ == "__main__":
    a = sys.argv[2:]
    if sys.argv[1] == "run":
        jobs = [(b, q, s) for b in a[3:] for s in range(int(a[1]), int(a[2])) for q in ARMS if not file(b, q, s).exists()]
        with ProcessPoolExecutor(int(a[0])) as ex:
            list(ex.map(one, jobs))
        print("ALL DONE", len(jobs), "lives")
    else:
        S = range(int(a[0]), int(a[1]))
        I = np.random.default_rng(0).integers(len(S), size=(10_000, len(S)))
        for bob in a[2:]:
            D = {q: [json.loads(file(bob, q, s).read_text()) for s in S] for q in ARMS}
            print(f"{bob} ({len(S)} old Bobs)")
            for q, n in (("liar", "newborn"), ("only nose", "only nose"), ("liar", "liar"), ("stranger", "stranger")):
                x = np.array([d[n] for d in D[q]], float)[..., 0]
                b = N.bal(x)
                print(f"  {n:10s} home {L.interval(b):24s} rooms without a bite {100 * (x < 0).mean():.0f}%   {'GIVEN' if np.percentile(b[I].mean(1), 2.5) > 0 else 'nothing given'}")
            g, n = np.array([d["good bites"] for d in D["ghost"]]), np.array([json.loads(N.file("worm", bob, s).read_text())["home"][0] for s in S])
            print(f"  good bites of 1,000 steps: his nose {n.mean():.0f}, ghost nose {g.mean():.0f}, difference {L.interval(n - g)}")
