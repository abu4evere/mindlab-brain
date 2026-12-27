"""Look 36, for the draft of the worm exam (design/portable_brain/worm_exam_draft_v1.md): can the main Bob live by his nose alone at all? Old Bobs; not a test, no rule for pass or fail.
  python look36.py run 6
  python look36.py show
24 old Bobs (4096-4119), the main Bob as he is (Config()). The world: worm.py, no eyes. An exam: 20 rooms and their twins (the two foods exchanged), learning off, every room begun with an EMPTY head (all inner numbers zero, as at birth), until his first bite.
  worm      home 6,000 steps, exam, other place with other smells 6,000, exam at home and there, home again 1,000
  stayed    his twin: home 12,000 steps, the exam at the same moments
  stranger  never at home: other place 12,000 steps, then the exam at home
  ghost     home 6,000 steps, but the smells belong to invisible foods that feed nobody
  random    random moves, home 6,000 steps
Balance = 100 x (good first bites - bad first bites) / rooms: 100 always the good one, 0 = chance.
GUESSES (26 Dec, 20:27, written before any Bob lived in this world; then one practice Bob, 1900, was tried for 1,500 steps to see that it runs: his first ten bites were good ones)
  He eats by his nose: in his last 2,000 steps at home clearly more good bites than random and than ghost (85%); hunger 25, ghost 38, random 41.
  Balance at home after 6,000 steps: 45 (it was 62 with walls to see); in the other place after 6,000 steps there: 45.
  Home after 6,000 steps in the other place: 22, about half; clearly above 0 (80%). The twin who stayed: 52. The stranger: 0."""
import copy
import json
import os
import sys
import time

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402

import numpy as np  # noqa: E402

import worm as W  # noqa: E402
from portable.body import check_obs  # noqa: E402
from portable.config import Config  # noqa: E402
from portable.fast.engine import FastAgent  # noqa: E402

OUT, SEEDS = W.Path(__file__).resolve().parents[2] / "output" / "worm_look", range(4096, 4120)
ARMS, ROOMS, STAY = ("worm", "stayed", "stranger", "ghost", "random"), 20, 6_000
STATE = ("h", "h_slow", "prev_action", "prev_needs", "z", "region")


class Life:
    def __init__(self, seed, arm):
        self.seed, self.arm, self.k = seed, arm, 0
        self.w, self.test = W.Worm(W.goods(seed), ghost=arm == "ghost"), W.Worm(W.goods(seed), ghost=arm == "ghost")
        self.dice, self.ag = np.random.default_rng([seed, 99]), None
        if arm != "random":
            self.ag = FastAgent(Config(), np.random.default_rng(seed))
            self.ag.attach(self.w)
            self.empty = {q: copy.deepcopy(getattr(self.ag, q)) for q in STATE}

    def go(self, place, steps):
        """Rows: hunger, starved, good bite, bad bite."""
        w, rows = self.w, []
        w.place = place
        while len(rows) < steps:
            o, self.k = check_obs(w.reset((self.seed * 10 + place) * 1_000_000 + self.k), w), self.k + 1
            while not o.done and len(rows) < steps:
                a = self.ag.act(o) if self.ag else int(self.dice.integers(3))
                x = check_obs(w.step(a), w)
                if self.ag:
                    self.ag.learn(o, a, x)
                rows.append((w.hunger, x.done and w.hunger >= 1 - 1e-9, w.ate == w.good, w.ate == 1 - w.good))
                o = x
        return np.array(rows, float)

    def exam(self, place):
        """His first bite in every room (1 good, 0 bad, -1 none) and the steps until then."""
        ag, w, out = self.ag, self.test, []
        own = {q: copy.deepcopy(getattr(ag, q)) for q in STATE}, copy.deepcopy(ag.rng.bit_generator.state)
        ag.learning, w.place = False, place
        for k in range(ROOMS):
            for twin in (False, True):
                for q, v in self.empty.items():
                    setattr(ag, q, copy.deepcopy(v))
                ag.rng.bit_generator.state = np.random.default_rng([self.seed, 77, k]).bit_generator.state
                w.twin = twin
                o, n = w.reset((self.seed * 10 + 3 + place) * 1_000_000 + k), 0
                while not o.done and w.ate < 0:
                    o, n = w.step(ag.act(o)), n + 1
                out.append((-1 if w.ate < 0 else int(w.ate == w.good), n))
        for q, v in own[0].items():
            setattr(ag, q, v)
        ag.rng.bit_generator.state, ag.learning = own[1], True
        return out


def file(arm, seed):
    return OUT / f"{arm}_{seed}.json"


def one(arm, seed):
    L, ex, lived = Life(seed, arm), {}, {}

    def keep(name, a):
        lived[name] = [100 * a[:, 0].mean(), a[:, 1].sum(), 1_000 * a[:, 2].mean(), 1_000 * a[:, 3].mean()]
    first = W.AWAY if arm == "stranger" else W.HOME
    if L.ag:
        ex["home, newborn"] = L.exam(W.HOME)
    keep("first 6,000 steps, the last 2,000", L.go(first, STAY)[-2_000:])
    if L.ag:
        ex["home, after 6,000"] = L.exam(W.HOME)
    if arm in ("worm", "stayed", "stranger"):
        keep("second 6,000 steps, the last 2,000", L.go(W.AWAY if arm == "worm" else first, STAY)[-2_000:])
        ex["home, after 12,000"], ex["other place, after 12,000"] = L.exam(W.HOME), L.exam(W.AWAY)
        if arm != "stranger":
            b = L.go(W.HOME, 1_000)
            keep("home again, first 200", b[:200]), keep("home again, 1,000", b)
    p = file(arm, seed)
    p.with_suffix(".part").write_text(json.dumps({"exams": ex, "lived": lived}))
    p.with_suffix(".part").replace(p)


def run(workers):
    OUT.mkdir(parents=True, exist_ok=True)
    jobs, t = [(a, s) for s in SEEDS for a in ARMS if not file(a, s).exists()], time.time()
    print(len(jobs), "lives to go", flush=True)
    with ProcessPoolExecutor(workers) as ex:
        for i, f in enumerate(as_completed([ex.submit(one, *j) for j in jobs]), 1):
            f.result()
            if i % 24 == 0:
                print(time.strftime("%H:%M:%S"), i, "of", len(jobs), f"in {(time.time() - t) / 60:.1f} min", flush=True)
    print("ALL DONE", flush=True)


def interval(x):
    m = x[np.random.default_rng(0).integers(len(x), size=(10_000, len(x)))].mean(1)
    return f"{x.mean():.1f} [{np.percentile(m, 2.5):.1f}, {np.percentile(m, 97.5):.1f}]"


def show():
    D, X = {a: [json.loads(file(a, s).read_text()) for s in SEEDS] for a in ARMS}, {}
    for a in ARMS:
        for n in D[a][0]["exams"]:
            b = np.array([d["exams"][n] for d in D[a]], float)
            X[a, "balance: " + n] = 100 * ((b[..., 0] == 1).mean(1) - (b[..., 0] == 0).mean(1))
            X[a, "steps to the first bite: " + n] = b[..., 1].mean(1)
            X[a, "rooms without a bite, %: " + n] = 100 * (b[..., 0] < 0).mean(1)
        for i, q in enumerate(("hunger", "starved", "good bites of 1,000 steps", "bad bites of 1,000 steps")):
            for n in D[a][0]["lived"]:
                X[a, f"{q}: {n}"] = np.array([d["lived"][n][i] for d in D[a]])
    names = list(dict.fromkeys(n for _, n in X))
    print(f"{'24 old Bobs, no eyes':72s}" + "".join(f"{a:24s}" for a in ARMS))
    for n in names:
        print(f"{n:72s}" + "".join(f"{interval(X[a, n]) if (a, n) in X else '-':24s}" for a in ARMS))
    d = lambda t, a, m, b, n: print(f"{t:72s}{interval(X[a, m] - X[b, n])}")
    g, h = "good bites of 1,000 steps: first 6,000 steps, the last 2,000", "balance: home, after 12,000"
    d("good bites: nose minus random moves", "worm", g, "random", g)
    d("good bites: nose minus ghost nose", "worm", g, "ghost", g)
    d("home after living elsewhere: worm minus stranger", "worm", h, "stranger", h)
    d("home after living elsewhere: worm minus his twin who stayed", "worm", h, "stayed", h)
    print("Bob by Bob, balance at home before / after living elsewhere:", " ".join(f"{a:.0f}/{b:.0f}" for a, b in sorted(zip(X["worm", "balance: home, after 6,000"], X["worm", h]))))


if __name__ == "__main__":
    run(int(sys.argv[2])) if sys.argv[1] == "run" else show()
