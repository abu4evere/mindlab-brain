"""Food worlds nobody chose (design/unseen_worlds_v1.md): 48 worlds thrown by one rule, one new Bob in each, seven arms. The memory (v27), its mend, and the rivals are not touched.
  python unseen.py check | worlds | time | run WORKERS"""
import itertools
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

import fair
import mend
import numpy as np
from fair import v22
from portable.body import Obs, check_obs
from portable.config import Config
from portable.fast.engine import FastAgent
from portable.worlds.two_houses import RAYS

OUT = fair.ROOT / "portable/output/unseen_worlds"
WORLDS, FIRST_BOB = range(48), 71_000_048
ARMS = ("today", "today_more", "big", "forgets", "bank", "mended")
BIG = dict(d_in=32, d_z=48, d_a=12, hidden=64)


class AnyFood(v22.FourFoodsHidden):
    """FourFoodsHidden with any number of foods and of wall looks; moves, hunger, meals, bad meals and the length of a life are its own."""

    def __init__(self, kinds, looks, size, each):
        super().__init__(size=size, each=each)
        self.kinds, self.looks, self.n_senses = kinds, looks, 8 * (looks + kinds)

    def reset(self, seed):
        self._dice = np.random.default_rng(seed)
        self.at, self.heading, self.food = (self.size // 2, self.size // 2), int(self._dice.integers(4)), {}
        self.hunger, self.t, self.ate, self.ended = 0.3, 0, -1, False
        for kind in range(self.kinds):
            for _ in range(self.each):
                self._lay(kind)
        return self._obs()

    def _obs(self):
        s = np.zeros((8, self.looks + self.kinds))
        for k in range(8):
            dr, dc = RAYS[(2 * self.heading + k) % 8]
            (r, c), d = self.at, 0
            while True:
                r, c, d = r + dr, c + dc, d + 1
                if not (0 <= r < self.size and 0 <= c < self.size):
                    s[k, self.look] = 1 / d
                    break
                if (r, c) in self.food:
                    s[k, self.looks + self.food[(r, c)]] = 1 / d
                    break
        return Obs(s.ravel(), np.array([self.hunger]), self.ended)


def throw(k):
    """World number k. Every world is kept as it falls: nothing is thrown away, repaired or looked at first."""
    d = np.random.default_rng([2027, 101, k])
    size, kinds, each = int(d.integers(5, 10)), int(d.integers(2, 7)), int(d.integers(1, 3))
    sets = [c for n in range(1, kinds) for c in itertools.combinations(range(kinds), n)]
    n_rules = min(int(d.integers(2, 6)), len(sets))
    rules = [list(sets[i]) for i in d.choice(len(sets), n_rules, replace=False)]
    seen = bool(d.random() < .5)
    plan = [0]
    while len(plan) < 2 * n_rules + 2:
        plan.append(int(d.choice([r for r in range(n_rules) if r != plan[-1]])))
    mean = int(d.integers(1000, 3001))
    ends = np.cumsum([int(mean * x) for x in d.uniform(.75, 1.25, len(plan))]).tolist()
    return dict(world=k, size=size, kinds=kinds, each=each, rules=rules, seen=seen, plan=plan, ends=ends)


class Big(fair.More):
    """today_more with a brain twice as wide everywhere: as much learning as the memory, and at least as many numbers."""

    def __init__(self, w, bob):
        super().__init__("today_bob", w, bob)
        self.bank = [FastAgent(Config(**BIG), np.random.default_rng([bob, 1]))]
        self.bank[0].attach(w)


def live(k, arm, bob, steps=None):
    t0, W = time.time(), throw(k)
    w = AnyFood(W["kinds"], len(W["rules"]) if W["seen"] else 1, W["size"], W["each"])
    plan, ends = W["plan"], W["ends"]
    him = Big(w, bob) if arm == "big" else mend.make_bob(arm, w, bob)
    phase, life, born, bites, deaths, obs = -1, 0, 0, [], [], None
    for t in range(min(steps or ends[-1], ends[-1])):
        now = int(np.searchsorted(ends, t, "right"))
        if now != phase:
            phase = now
            w.good_set, w.look = tuple(W["rules"][plan[phase]]), plan[phase] if W["seen"] else 0
        if obs is None:
            obs, born = check_obs(w.reset(bob * 10000 + life), w), t
        a = him.act(obs, phase_char=str(plan[phase]))
        new = check_obs(w.step(a), w)
        him.learn(obs, a, new, phase_char=str(plan[phase]))
        if w.ate >= 0:
            bites.append((t, phase, int(w.ate in w.good_set)))
        if new.done:
            deaths.append((t, phase, t + 1 - born, int(new.needs[0] >= 1 - 1e-9)))
            life, obs = life + 1, None
        else:
            obs = new
    return dict(W, arm=arm, bob=bob, bites=bites, deaths=deaths, brains=len(him.bank), sec=round(time.time() - t0, 1))


def job(x):
    k, arm = x
    f = OUT / arm / f"{k}.json"
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(live(k, arm, FIRST_BOB + k), default=int))
    return x


def check():
    for seed in range(40):  # the same world, step for step, as the one of the first tests
        a, b, d = v22.FourFoodsHidden(look=0, good_set=(0, 2)), AnyFood(4, 2, 7, 1), np.random.default_rng(seed)
        b.good_set = (0, 2)
        x, y = a.reset(seed), b.reset(seed)
        while True:
            assert (x.senses == y.senses).all() and (x.needs == y.needs).all() and x.done == y.done
            if x.done:
                break
            m = int(d.integers(3))
            x, y = a.step(m), b.step(m)
    for k in WORLDS:
        W = throw(k)
        assert W == throw(k) and len(W["plan"]) == len(W["ends"]) and all(0 < len(r) < W["kinds"] for r in W["rules"]) and len({tuple(r) for r in W["rules"]}) == len(W["rules"])
        assert all(a != b for a, b in zip(W["plan"], W["plan"][1:])) and any(r in W["plan"][:p] for p, r in enumerate(W["plan"]))
    print("the four-food world is the old one in 40 lives; 48 worlds are in order")


if __name__ == "__main__":
    if sys.argv[1] == "check":
        check()
    if sys.argv[1] == "worlds":
        for k in WORLDS:
            W = throw(k)
            print(k, W["size"], W["kinds"], W["each"], "seen  " if W["seen"] else "hidden", W["rules"], W["plan"], W["ends"][-1])
    if sys.argv[1] == "time":  # world 900, never counted
        for arm in ARMS:
            r = live(900, arm, 71_900_020, 3000)
            print(arm, round(r["sec"] / 3, 2), "ms a step; bites", len(r["bites"]), "good", sum(b[2] for b in r["bites"]))
    if sys.argv[1] == "run":
        todo = [(k, a) for k in WORLDS for a in ARMS if not (OUT / a / f"{k}.json").exists()]
        t0, n = time.time(), 0
        with ProcessPoolExecutor(int(sys.argv[2])) as ex:
            for f in as_completed([ex.submit(job, x) for x in todo]):
                n += 1
                print(time.strftime("%H:%M"), n, "of", len(todo), *f.result(), flush=True)
        print("ALL DONE", round((time.time() - t0) / 60), "min", flush=True)
