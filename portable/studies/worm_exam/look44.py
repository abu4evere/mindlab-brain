"""Look 44: does "white" (senses that always move together are taken apart) do harm in the worlds Bob already knows? The main Bob (Config()) as he is, against the same Bob with "white"; 24 old Bobs (4096-4119). Not a test, no result about new Bobs.
  python look44.py run 6
  python look44.py show
  snake    school: 40 lives in Snake; exam: 20 lives, learning off, empty head; then 6,000 steps in Button World; the Snake exam again
  eyes     the two houses with his eyes (32 numbers, no smell): house A 6,000 steps, exam (20 rooms and twins, first bite); house B 6,000 steps, exam at A and at B
Every body has its own "white", as it has its own way in. Arms: now, white, and random moves (Snake and Button World).
THE WORDS: HARM if white minus now is on the bad side of 0 with its whole 95% interval, in any line. HELP if on the good side. Else "not clear"; with 24 Bobs that is not the same as "no harm".
GUESSES (26 Dec, 21:57, before the first of these lives; white minus now): Snake apples after school +0.5, not clear; after Button World not clear; hunger in Button World the same; eyes, house A +10, help; what stays of A not clear. Any harm at all: 35%.
After the guesses one practice Bob (1900) was tried to see that it runs: with "white" he ate less in Snake (1.6 apples, now 5.0) and kept less of house A (55, now 100). The guesses stay as they were.
What could go wrong: numbers that hardly ever change are made as loud as the others, also when they mean nothing."""
import copy
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np

import look36 as L  # first: it sets the threads
from front import White
from portable.body import Obs, check_obs
from portable.config import Config
from portable.fast.engine import FastAgent
from portable.worlds.buttons import ButtonWorld
from portable.worlds.snake import SnakeWorld
from portable.worlds.two_houses import TwoHouses

OUT, SEEDS, ARMS = L.OUT.with_name("worm_look_harm"), range(4096, 4120), {"snake": ("now", "white", "random"), "eyes": ("now", "white")}
file = lambda part, arm, seed: OUT / f"{part}_{arm}_{seed}.json"


def through(World, front, learns, *a, **k):
    """The same world; what he gets is what the front makes of it (nothing, if there is no front)."""
    class Felt(World):
        def reset(self, seed):
            return self._front(super().reset(seed))

        def step(self, a):
            return self._front(super().step(a))

        def _front(self, o):
            return o if front is None else Obs(front(o.senses, learns), o.needs, o.done)
    return Felt(*a, **k)


class Bob:
    def __init__(self, seed, arm):
        self.arm, self.dice = arm, np.random.default_rng([seed, 99])
        self.ag = None if arm == "random" else FastAgent(Config(), np.random.default_rng(seed))

    def body(self, World, *a, **k):
        """The world he lives in and its double for exams."""
        w = World(*a, **k)
        front = White(w.n_senses, None) if self.arm == "white" else None
        return through(World, front, True, *a, **k), through(World, front, False, *a, **k)

    def attach(self, w):
        if self.ag:
            self.ag.attach(w)

    def live(self, w, seed, most=10**9, watch=lambda w: None, first=False):
        """One life, or `most` steps of it, or (first) until the first bite. What `watch` says after each step."""
        o, rows = check_obs(w.reset(seed), w), []
        while not o.done and len(rows) < most:
            a = self.ag.act(o) if self.ag else int(self.dice.integers(w.n_actions))
            x = check_obs(w.step(a), w)
            if self.ag and self.ag.learning:
                self.ag.learn(o, a, x)
            rows.append(watch(w))
            o = x
            if first and w.ate >= 0:
                break
        return rows

    def exam(self, seed, rooms):
        """rooms: functions, each one a room. Learning off, an empty head before every room, afterwards everything as before."""
        if not self.ag:
            return [r() for r in rooms]
        ag = self.ag
        own = {q: copy.deepcopy(getattr(ag, q)) for q in L.STATE}, copy.deepcopy(ag.rng.bit_generator.state)
        empty, ag.learning, out = FastAgent(ag.cfg, np.random.default_rng(0)), False, []  # ag.cfg since 27 Dec 2026: before, a Bob with a bigger brain got the empty head of a small one
        for k, r in enumerate(rooms):
            for q in L.STATE:
                setattr(ag, q, copy.deepcopy(getattr(empty, q)))
            ag.rng.bit_generator.state = np.random.default_rng([seed, 77, k]).bit_generator.state
            out.append(r())
        for q, v in own[0].items():
            setattr(ag, q, v)
        ag.rng.bit_generator.state, ag.learning = own[1], True
        return out


def snake(b, seed):
    (w, test), (buttons, _) = b.body(SnakeWorld, life=600), b.body(ButtonWorld)

    def lives():
        def one(k):
            def f():
                n = len(b.live(test, seed * 1_000_000 + 500 + k))
                return n, test.apples_eaten
            return f
        return np.mean(b.exam(seed, [one(k) for k in range(20)]), 0).tolist()
    b.attach(w)
    for k in range(40):
        b.live(w, seed * 1_000_000 + k)
    out = {"after school": lives()}
    b.attach(buttons)
    hunger, k = [], 0
    while len(hunger) < 6_000:
        hunger += b.live(buttons, seed * 1_000_000 + k, 6_000 - len(hunger), lambda w: float(np.clip(w._hunger, 0, 1)))
        k += 1
    out["buttons"] = [100 * float(np.mean(hunger)), k]
    b.attach(w)
    out["after Button World"] = lives()
    return out


def eyes(b, seed):
    w, test = b.body(TwoHouses)
    out, houses, k = {}, ((0, seed % 2), (1, seed // 2 % 2)), [0]

    def go(house, steps):
        w.look, w.good = houses[house]
        n = 0
        while n < steps:
            n += len(b.live(w, (seed * 10 + house) * 1_000_000 + k[0], steps - n))
            k[0] += 1

    def exam(house):
        def room(i, twin):
            def f():
                test.look, test.good, test.twin = *houses[house], twin
                b.live(test, (seed * 10 + 3 + house) * 1_000_000 + i, first=True)
                return -1 if test.ate < 0 else int(test.ate == test.good)
            return f
        x = np.array(b.exam(seed, [room(i, t) for i in range(20) for t in (False, True)]))
        return 100 * float((x == 1).mean() - (x == 0).mean())
    b.attach(w)
    out["newborn"] = exam(0)
    go(0, 6_000)
    out["house A"] = exam(0)
    go(1, 6_000)
    out["house A, after B"], out["house B"] = exam(0), exam(1)
    return out


def one(part, arm, seed):
    r = {"snake": snake, "eyes": eyes}[part](Bob(seed, arm), seed)
    p = file(part, arm, seed)
    p.with_suffix(".part").write_text(json.dumps(r))
    p.with_suffix(".part").replace(p)


def show():
    D = {(p, a): [json.loads(file(p, a, s).read_text()) for s in SEEDS] for p in ARMS for a in ARMS[p]}
    lines = [("Snake: apples a life, after school", "snake", "after school", 1, 1), ("Snake: steps a life, after school", "snake", "after school", 0, 1), ("Button World: hunger (100 = starving)", "snake", "buttons", 0, -1),
             ("Snake: apples a life, after Button World", "snake", "after Button World", 1, 1), ("Snake: steps a life, after Button World", "snake", "after Button World", 0, 1)]
    lines += [(f"Eyes, {n}", "eyes", n, None, 1) for n in ("newborn", "house A", "house A, after B", "house B")]
    I = np.random.default_rng(0).integers(len(SEEDS), size=(10_000, len(SEEDS)))
    for name, part, key, i, good in lines:
        X = {a: np.array([d[key] if i is None else d[key][i] for d in D[part, a]], float) for a in ARMS[part]}
        d = X["white"] - X["now"]
        lo, hi = np.percentile(good * d[I].mean(1), [2.5, 97.5])
        word = "-" if key == "newborn" else "HELP" if lo > 0 else "HARM" if hi < 0 else "not clear"
        print(f"{name:42s}now {L.interval(X['now']):24s}white {L.interval(X['white']):24s}" + (f"random {X['random'].mean():6.1f}  " if "random" in X else " " * 15) + f"white - now {L.interval(d):24s}{word}")


if __name__ == "__main__":
    if sys.argv[1] == "run":
        OUT.mkdir(parents=True, exist_ok=True)
        jobs, t = [(p, a, s) for s in SEEDS for p in ARMS for a in ARMS[p] if not file(p, a, s).exists()], time.time()
        print(len(jobs), "lives to go", flush=True)
        with ProcessPoolExecutor(int(sys.argv[2])) as ex:
            for i, f in enumerate(as_completed([ex.submit(one, *j) for j in jobs]), 1):
                f.result()
                if i % 20 == 0:
                    print(time.strftime("%H:%M:%S"), i, "of", len(jobs), f"in {(time.time() - t) / 60:.1f} min", flush=True)
        print("ALL DONE", flush=True)
    else:
        show()
