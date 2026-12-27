"""Look 40: two parts of a brain that treat the senses before he thinks (front.py), on old Bobs, with the creator's yes (26 Dec, about 21:33). The same 24 old Bobs and worlds as look 38; Bob as he is = look 38's worm.
  python look40.py run 6
  python look40.py show
  used     he gets used to things: every sense against its own usual (my idea)
  known    he knows things again: he keeps 12 patterns that make up what he feels, and feels how much of each is there now (the creator's idea)
  both     first used, then known
  white    a third way, not promised to the creator, only to compare: used, and senses that always move together are taken apart
All of them for all senses alike; nothing about smells or food is written in. The body, the rest of the brain and the dice are the same. In an exam they do not learn, like everything else.
Before any Bob, front_test.py: a single layer reads the good from the bad smell better after all of them (far smells: now .81, used .99, known .94, white 1.00). 24 patterns of whole moments ("Known" in front.py) brought almost nothing there (.83) and are not tried.
GUESSES (26 Dec, 21:36, before the first of these lives; home before he leaves / home after living elsewhere / other place; now 47 / 28 / 31)
  used 60 / 32 / 48, known 55 / 35 / 38, both 62 / 34 / 48, white 65 / 34 / 52. What I fear: "his usual" moves when he moves, and then what he knows of home no longer fits."""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np

import look36 as L
import look37
import look38
import worm as W
from dial import Dial, by_dice
from front import Both, Parts, Used, White
from portable.body import Obs

OUT, SEEDS, FRONTS = L.OUT.with_name("worm_look_front"), range(4096, 4120), {"used": Used, "known": Parts, "both": Both(Parts), "white": White}
file = lambda arm, seed: OUT / f"{arm}_{seed}.json"


class Felt(Dial):
    """The same world; what he gets is what the front makes of it."""
    def __init__(self, seed, places, front, learns, **k):
        super().__init__(seed, places, **k)
        self.front, self.learns, self.n_senses = front, learns, 13 + front.extra

    def _through(self, o):
        return Obs(self.front(o.senses, self.learns), o.needs, o.done)

    def reset(self, seed):
        return self._through(super().reset(seed))

    def step(self, a):
        return self._through(super().step(a))


class Life(look37.Life.__bases__[0]):
    def __init__(self, seed, arm):
        real, places = W.Worm, by_dice(seed)[0]
        self.front, made = FRONTS[arm](13, np.random.default_rng([seed, 53])), []

        def world(goods, ghost):
            made.append(Felt(seed, places, self.front, learns=not made))    # the first is the one he lives in, the second is for exams
            return made[-1]
        W.Worm = world
        try:
            super().__init__(seed, "worm")
        finally:
            W.Worm = real
        assert self.w.learns and not self.test.learns and self.w.front is self.test.front


def one(arm, seed):
    life, away, ex = Life(seed, arm), by_dice(seed)[1], {}
    home = life.go(W.HOME, 6_000)[-2_000:]
    ex["before"] = life.exam(W.HOME)
    life.go(W.AWAY, away)
    ex["after"], ex["other place"] = life.exam(W.HOME), life.exam(W.AWAY)
    p = file(arm, seed)
    p.with_suffix(".part").write_text(json.dumps({"home": [1_000 * home[:, 2].mean(), 1_000 * home[:, 3].mean()], "exams": ex}))
    p.with_suffix(".part").replace(p)


def show():
    bal, X, F = lambda x: 100 * ((x == 1).mean(1) - (x == 0).mean(1)), {}, {}
    for a in ("now", *FRONTS):
        D = [json.loads((look38.file("worm", s) if a == "now" else file(a, s)).read_text()) for s in SEEDS]
        e = {n: np.array([d["exams"][n] for d in D], float)[..., 0] for n in ("before", "after", "other place")}
        X[a], F[a] = {n: bal(x) for n, x in e.items()}, [np.mean([d["home"][i] for d in D]) for i in (0, 1)]
        ok = ((e["before"] == 1).sum(1) >= 30) & ((e["after"] == 1).sum(1) >= 30)
        print(f"{a:6s}", " | ".join(f"{n} {L.interval(x)}" for n, x in X[a].items()), f"| kept of his own {100 * X[a]['after'].mean() / X[a]['before'].mean():.0f}% | alone {ok.sum()} of 24 | good bites {F[a][0]:.0f}, bad {F[a][1]:.0f}")
    print("minus now, the same Bobs:")
    for a in FRONTS:
        print(f"{a:6s}", " | ".join(f"{n} {L.interval(X[a][n] - X['now'][n])}" for n in X[a]))
    far = np.array([by_dice(s)[0][0][3] for s in SEEDS])
    for r in ("short", "normal", "far"):
        print(f"smells carry {r:7s} at home, before he leaves:", ", ".join(f"{a} {X[a]['before'][far == r].mean():.0f}" for a in X))


if __name__ == "__main__":
    if sys.argv[1] == "run":
        OUT.mkdir(parents=True, exist_ok=True)
        jobs, t = [(a, s) for s in SEEDS for a in FRONTS if not file(a, s).exists()], time.time()
        print(len(jobs), "lives to go", flush=True)
        with ProcessPoolExecutor(int(sys.argv[2])) as ex:
            for i, f in enumerate(as_completed([ex.submit(one, *j) for j in jobs]), 1):
                f.result()
                if i % 12 == 0:
                    print(time.strftime("%H:%M:%S"), i, "of", len(jobs), f"in {(time.time() - t) / 60:.1f} min", flush=True)
        print("ALL DONE", flush=True)
    else:
        show()
