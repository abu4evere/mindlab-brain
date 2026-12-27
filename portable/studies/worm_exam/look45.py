"""Look 45: "white" helps his nose (look 40) and does harm in Snake, Button World and with eyes (look 44). What if nobody decides for him? "beside": he gets his senses as they are AND, beside them, the same senses taken apart. Which of the two he uses, he has to learn himself, in every body.
  python look45.py run 6
  python look45.py show
The same 24 old Bobs (4096-4119): the worm's practice worlds as in look 40, Snake, Button World and eyes as in look 44; their "now" and "white" are taken from there.
THE WORDS as in look 44, beside minus now: HARM if on the bad side of 0 with the whole 95% interval, HELP if on the good side, else "not clear".
GUESSES (26 Dec, 22:03, before the first of these lives). Worm: home 72, after living elsewhere 42, other place 62 (white 83 / 55 / 75, now 47 / 28 / 31). Beside minus now: Snake apples after school -0.8, not clear; hunger in Button World +1, not clear; eyes, house A -1, not clear. Harm in at least one line: 40%.
What could go wrong: twice as many numbers, and the loud half may drown the quiet one."""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np

import look36 as L  # first: it sets the threads
import look38
import look40
import look44
from front import White

OUT, SEEDS = L.OUT.with_name("worm_look_beside"), look44.SEEDS
file = lambda part, seed: OUT / f"{part}_{seed}.json"


class Beside(White):
    def __init__(self, n, dice):
        super().__init__(n, dice)
        self.extra = n

    def __call__(self, x, learn):
        return np.append(x, super().__call__(x, learn))


class Bob(look44.Bob):
    def body(self, World, *a, **k):
        n = World(*a, **k).n_senses
        front = Beside(n, None)

        def wide(w):                                                        # the world makes its n numbers, he gets n + extra
            class Wide(type(w)):
                def reset(self, seed):
                    return self._wide(super().reset, seed)

                def step(self, a):
                    return self._wide(super().step, a)

                def _wide(self, f, x):
                    self.n_senses = n
                    o = f(x)
                    self.n_senses = n + front.extra
                    return o
            w.__class__, w.n_senses = Wide, n + front.extra
            return w
        return [wide(look44.through(World, front, learns, *a, **k)) for learns in (True, False)]


def one(part, seed):
    if part == "worm":
        look40.FRONTS["beside"], look40.OUT = Beside, OUT
        look40.one("beside", seed)
        look40.file("beside", seed).replace(file(part, seed))
    else:
        file(part, seed).write_text(json.dumps({"snake": look44.snake, "eyes": look44.eyes}[part](Bob(seed, "beside"), seed)))


def show():
    I = np.random.default_rng(0).integers(len(SEEDS), size=(10_000, len(SEEDS)))
    J = lambda f: [json.loads(f(s).read_text()) for s in SEEDS]

    def line(name, now, white, beside, good):
        d = beside - now
        lo, hi = np.percentile(good * d[I].mean(1), [2.5, 97.5])
        print(f"{name:42s}now {now.mean():6.1f}   white {white.mean():6.1f}   beside {L.interval(beside):24s}beside - now {L.interval(d):24s}{'HELP' if lo > 0 else 'HARM' if hi < 0 else 'not clear'}")
    bal = lambda D, n: (lambda x: 100 * ((x == 1).mean(1) - (x == 0).mean(1)))(np.array([d["exams"][n] for d in D], float)[..., 0])
    N, H, B = J(lambda s: look38.file("worm", s)), J(lambda s: look40.file("white", s)), J(lambda s: file("worm", s))
    for n in ("before", "after", "other place"):
        line(f"Worm: {n}", bal(N, n), bal(H, n), bal(B, n), 1)
    r = lambda n: (np.array([d["exams"][n] for d in B], float)[..., 0] == 1).sum(1) >= 30
    print("Worm: alone, 30 of 40 before and after:", (r("before") & r("after")).sum(), "of 24 (now 3, white 12)")
    lines = [("Snake: apples a life, after school", "snake", "after school", 1, 1), ("Snake: steps a life, after school", "snake", "after school", 0, 1), ("Button World: hunger (100 = starving)", "snake", "buttons", 0, -1),
             ("Snake: apples a life, after Button World", "snake", "after Button World", 1, 1), ("Snake: steps a life, after Button World", "snake", "after Button World", 0, 1)]
    lines += [(f"Eyes, {n}", "eyes", n, None, 1) for n in ("house A", "house A, after B", "house B")]
    for name, part, key, i, good in lines:
        x = [np.array([d[key] if i is None else d[key][i] for d in D], float) for D in (J(lambda s: look44.file(part, "now", s)), J(lambda s: look44.file(part, "white", s)), J(lambda s: file(part, s)))]
        line(name, *x, good)


if __name__ == "__main__":
    if sys.argv[1] == "run":
        OUT.mkdir(parents=True, exist_ok=True)
        jobs, t = [(p, s) for s in SEEDS for p in ("worm", "snake", "eyes") if not file(p, s).exists()], time.time()
        print(len(jobs), "lives to go", flush=True)
        with ProcessPoolExecutor(int(sys.argv[2])) as ex:
            for i, f in enumerate(as_completed([ex.submit(one, *j) for j in jobs]), 1):
                f.result()
                if i % 24 == 0:
                    print(time.strftime("%H:%M:%S"), i, "of", len(jobs), f"in {(time.time() - t) / 60:.1f} min", flush=True)
        print("ALL DONE", flush=True)
    else:
        show()
