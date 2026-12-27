"""Look 62 (design/portable_brain/pain_looks_v1.md): the main Bob, and a body that can hurt. Asked by the creator on 27 Dec 2026: "add pain and see if something changes?"
  python pain.py check
  python pain.py run 6 4400 4448
  python pain.py show 4400 4448
Nothing of Bob is changed, no old world is changed, and the exam's files are only read. Pain is a second need of the body, a number from 0 to 1 like hunger. Nobody tells him what it is, where it comes from or what to do.
What hurts is one law for every place: a BLOW, that is, he wants to step and something stops him.
  now     no pain: the main Bob as he lives today
  empty   the second need is there and always 0 (a brain with one number more is another brain; this is what the pain arms are measured against)
  sting   a blow is .5 and half of it is gone after every step
  ache    every blow adds a tenth of what is missing to 1, and it heals slowly (half of it in 35 steps)
  dice    ache, just as often as his own blows of late, but at moments thrown by dice: pain that teaches nothing
In Snake a crash is the end of a life and already throws hunger to its worst, so there it is asked differently:
  both    the crash is the worst pain as well
  instead the crash is the worst pain, and hunger stays what it was
Parts: nose = the worm's life (home 6,000 steps, exam, elsewhere, exams). eyes = the same kind of room, he sees the walls, 6,000 steps, exam. snake = 40 lives, then 20 with learning off."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "quiet_wires")]
import night as N  # noqa: E402  (first: it sets the threads and the paths)
from night import Dial, L, W, by_dice, look37, look44  # noqa: E402
from portable.body import Obs, check_obs  # noqa: E402
from portable.worlds.snake import SnakeWorld  # noqa: E402
from portable.worlds.two_houses import TwoHouses  # noqa: E402

OUT = HERE.parents[1] / "output" / "pain"
ROOM, SNAKE = ("now", "empty", "sting", "ache", "dice", "random"), ("now", "empty", "both", "instead", "random")
ARMS = {"nose": ROOM, "eyes": ROOM, "snake": SNAKE}
file = lambda part, arm, seed: OUT / arm / f"{part}_{seed}.json"


def hurting(World, arm):
    class Hurt(World):
        n_needs = 1 if arm in ("now", "random") else 2
        pain, blow, late, exam = 0.0, False, 0.0, False                     # late: how often of late a step was a blow

        def reset(self, seed):
            self.pain, self.chance = 0.0, np.random.default_rng([seed, 17])
            return super().reset(seed)

        def step(self, a):
            was = self.at
            super().step(a)
            self.blow = hit = self.at == was
            if arm == "dice":
                if not self.exam:
                    self.late += (self.blow - self.late) / 200
                hit = self.chance.random() < self.late
            if arm == "sting":
                self.pain = .5 if hit else .5 * self.pain
            elif arm in ("ache", "dice"):
                self.pain *= .98
                self.pain += .1 * (1 - self.pain) * hit
            return self._obs()

        def _obs(self):
            o = super()._obs()
            return o if self.n_needs == 1 else Obs(o.senses, np.array([o.needs[0], self.pain]), o.done)
    return Hurt


def snake_world(arm):
    class Hurt(SnakeWorld):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            self.n_needs = 1 if arm in ("now", "random") else 2

        def step(self, a):
            self.before = self._hunger
            return super().step(a)

        def _obs(self):
            o = super()._obs()
            if self.n_needs == 1:
                return o
            crash = self.death_reason in ("wall", "self")
            h = min(1.0, self.before + self.hunger_rate) if crash and arm == "instead" else o.needs[0]
            return Obs(o.senses, np.array([h, float(crash and arm != "empty")]), o.done)
    return Hurt


class Life(look37.Life.__bases__[0]):
    def __init__(self, part, seed, arm):
        self.seed, self.arm, self.k = seed, arm, 0
        if part == "nose":
            make = lambda: hurting(Dial, arm)(seed, by_dice(seed)[0])
        else:
            make = lambda: hurting(TwoHouses, arm)(look=0, good=seed % 2)
        self.w, self.test = make(), make()
        self.test.exam = True
        self.dice, self.ag = np.random.default_rng([seed, 99]), None if arm == "random" else N.born("now", seed)
        if self.ag:
            self.ag.attach(self.w)
            self.empty = {q: L.copy.deepcopy(getattr(self.ag, q)) for q in L.STATE}

    def go(self, place, steps):
        """As look36, with more to watch. Rows: hunger, starved, good bite, bad bite, blow, pain."""
        w, rows = self.w, []
        w.place = place
        while len(rows) < steps:
            o, self.k = check_obs(w.reset((self.seed * 10 + place) * 1_000_000 + self.k), w), self.k + 1
            while not o.done and len(rows) < steps:
                a = self.ag.act(o) if self.ag else int(self.dice.integers(3))
                x = check_obs(w.step(a), w)
                if self.ag:
                    self.ag.learn(o, a, x)
                rows.append((w.hunger, x.done and w.hunger >= 1 - 1e-9, w.ate == w.good, w.ate == 1 - w.good, w.blow, w.pain))
                o = x
        self.test.late = w.late
        return np.array(rows, float)


def snake(seed, arm):
    b = N.Other(seed, "random" if arm == "random" else "now")
    w, test = (snake_world(arm)(life=600) for _ in range(2))
    b.attach(w)
    for k in range(40):
        b.live(w, seed * 1_000_000 + k)

    def one_life(k):
        def f():
            n = len(b.live(test, seed * 1_000_000 + 500 + k))
            return n, test.apples_eaten, test.death_reason == "wall", test.death_reason == "self", test.death_reason not in ("wall", "self", None, "full")
        return f
    return {"after school": np.mean(b.exam(seed, [one_life(k) for k in range(20)]), 0).tolist()}


def one(job):
    part, arm, seed = job
    if part == "snake":
        r = snake(seed, arm)
    else:
        life, ex = Life(part, seed, arm), {}
        home = life.go(W.HOME, 6_000)
        if life.ag:
            ex["before"] = life.exam(W.HOME)
            if part == "nose":
                life.go(W.AWAY, by_dice(seed)[1])
                ex["after"], ex["other place"] = life.exam(W.HOME), life.exam(W.AWAY)
        m = lambda q: (np.array([100, 1_000, 1_000, 1_000, 100, 100]) * q.mean(0)).tolist()
        r = {"first 1,000": m(home[:1_000]), "last 2,000": m(home[-2_000:]), "exams": ex}
    p = file(part, arm, seed)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.with_suffix(".part").write_text(json.dumps(r))
    p.with_suffix(".part").replace(p)


def lines(part, arm, S):
    """name -> (one number for each Bob, which way is good)"""
    D = [json.loads(file(part, arm, s).read_text()) for s in S]
    if part == "snake":
        x = np.array([d["after school"] for d in D], float)
        return {"steps a life": (x[:, 0], 1), "apples a life": (x[:, 1], 1), "lives that end at a wall, %": (100 * x[:, 2], -1), "lives that end in himself, %": (100 * x[:, 3], -1)}
    f, l = np.array([d["first 1,000"] for d in D]), np.array([d["last 2,000"] for d in D])
    out = {"blows, % of his steps, first 1,000": (f[:, 4], -1), "blows, % of his steps, last 2,000": (l[:, 4], -1), "good bites of 1,000 steps": (l[:, 2], 1), "bad bites of 1,000 steps": (l[:, 3], -1),
           "hunger (0 to 100)": (l[:, 0], -1), "starved, of 1,000 steps": (l[:, 1], -1)}
    if D[0]["exams"]:
        e = {n: np.array([d["exams"][n] for d in D], float)[..., 0] for n in D[0]["exams"]}
        out["exam at home"] = (N.bal(e["before"]), 1)
        if "after" in e:
            out["exam at home after living elsewhere"], out["exam in the other place"] = (N.bal(e["after"]), 1), (N.bal(e["other place"]), 1)
            out["alone, 30 of 40 before and after, %"] = (100.0 * (((e["before"] == 1).sum(1) >= 30) & ((e["after"] == 1).sum(1) >= 30)), 1)
        out["(told) pain, mean, 0 to 100"] = (l[:, 5], 0)
    return out


def show(S):
    I = np.random.default_rng(0).integers(len(S), size=(10_000, len(S)))
    print(f"{len(S)} old Bobs ({S[0]}-{S[-1]}); in brackets: minus 'empty', 95% interval; + clearly better, ! clearly worse")
    for part, arms in ARMS.items():
        X = {a: lines(part, a, S) for a in arms}
        print(f"\n{part.upper()}\n{'':38s}" + "".join(f"{a:>30s}" for a in arms))
        for n in X["empty"]:
            row = f"{n:38s}"
            for a in arms:
                if n not in X[a]:
                    row += f"{'-':>30s}"
                    continue
                (x, good), d = X[a][n], X[a][n][0] - X["empty"][n][0]
                lo, hi = np.percentile(d[I].mean(1), [2.5, 97.5])
                mark = " " if not good or a in ("empty", "random") else "+" if (lo > 0 if good > 0 else hi < 0) else "!" if (hi < 0 if good > 0 else lo > 0) else " "
                row += (f"{x.mean():.1f}" if a in ("empty", "random") else f"{x.mean():.1f} ({d.mean():+.1f} [{lo:+.1f}, {hi:+.1f}]){mark}").rjust(30)
            print(row)


if __name__ == "__main__":
    a = sys.argv[2:]
    if sys.argv[1] == "check":
        for s in (4400, 4401):
            for part in ("nose", "snake"):
                one((part, "now", s))
                mine, old = json.loads(file(part, "now", s).read_text()), json.loads(N.file("worm" if part == "nose" else "snake", "now", s).read_text())
                print(s, part, "no pain = the saved life of the main Bob:", mine["exams"] == old["exams"] if part == "nose" else mine["after school"][:2] == old["after school"])
    elif sys.argv[1] == "run":
        jobs = [(p, q, s) for s in range(int(a[1]), int(a[2])) for p in ARMS for q in ARMS[p] if not file(p, q, s).exists()]
        print(len(jobs), "lives to go", flush=True)
        with ProcessPoolExecutor(int(a[0])) as ex:
            for i, _ in enumerate(ex.map(one, jobs), 1):
                if i % 100 == 0:
                    print(i, "done", flush=True)
        print("ALL DONE", flush=True)
    else:
        show(range(int(a[0]), int(a[1])))
