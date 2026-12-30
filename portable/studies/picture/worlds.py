"""The copy who also learns what each move adds, in two worlds he was not made for: Snake (he sees by rays and dies at walls and at his own body) and Button World (five buttons, six lamps). design/portable_brain/worlds_v1.md; the creator, 29 Dec 2026, about 20:15: "ok"
  python worlds.py check 1|2|3        python worlds.py run workers first last [arms]        python worlds.py show first last
Each Bob lives alone, knows nothing at birth, and gets the life of looks 44 to 71 (worm_exam/look44.py, `snake`): school = 40 lives of Snake; an exam there (20 lives, learning off, empty head); 6,000 steps of Button World; the Snake exam again.
  own       the first parent as he is: he imagines three steps
  alone     the copy of picture_v1.md (everywhere.py): he takes the move that adds most, his imagination is left aside
  both      what a move adds is laid upon what his imagination says of that move, one to one
  shuffled  both, but the gains he learns from are those of other moments of his life
  liar      both, but he feels the hunger of a body that moves by dice        newborn  "own" who never learns        random  moves by dice
  both x2, both x.5   only on the practice Bobs: what a move adds counts double or half"""
import json
import sys
import time

import numpy as np

import everywhere as W
sys.path.insert(0, str(W.A.HERE.parent / "worm_exam"))
from build import FIRST_PARENT  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402

OUT, ARMS, SEED = W.A.HERE.parents[1] / "output" / "picture_worlds", ("own", "both", "alone", "shuffled", "liar", "newborn", "random"), 7_000_000
file = lambda arm, i: OUT / arm.replace(" ", "_") / f"{i}.json"


def born(arm, seed):
    if arm == "random":
        return None
    ag = W.born(FIRST_PARENT, seed, {"own": "own", "newborn": "own", "alone": "alone"}.get(arm, "with"))
    ag.learning = arm != "newborn"
    if arm == "shuffled":
        ag.adds.mixed = np.random.default_rng([seed, 74])
    if " x" in arm:
        ag.adds.weight = float(arm.split(" x")[1])
    return ag


def one(arm, i, base=SEED):
    seed, t0 = base + i, time.time()
    ag = born(arm, seed)                                                    # first: it sets the paths
    import look44
    from portable.body import Obs
    from portable.worlds.buttons import ButtonWorld
    from portable.worlds.snake import SnakeWorld

    class Life(look44.Bob):
        def __init__(self):
            self.dice, self.ag, self.ad = np.random.default_rng([seed, 99]), ag, getattr(ag, "adds", None)

        def exam(self, seed, rooms):
            if not self.ad:
                learns = ag and ag.learning
                out = super().exam(seed, rooms)
                if ag:
                    ag.learning = learns
                return out
            was = {q: getattr(self.ad, q, None) for q in ("last", "held", "now", "prev")}

            def empty(r):
                def f():
                    self.ad.last = None
                    return r()
                return f
            out = super().exam(seed, [empty(r) for r in rooms])
            self.ad.__dict__.update(was)
            return out

        def live(self, w, *a, **k):                                         # the newborn acts, but never learns
            return super().live(w, *a, **k)

    def world(World, **k):
        if arm != "liar":
            return World(**k)

        class Lied(World):
            """He gets the hunger of a double that moves by dice."""
            def reset(self, s):
                if not hasattr(self, "double"):
                    self.double, self.d, self.lives = World(**k), np.random.default_rng([seed, 98]), 0
                    self.o = self.double.reset(seed)
                return self.lie(super().reset(s))

            def step(self, a):
                self.o = self.double.step(int(self.d.integers(self.n_actions)))
                if self.o.done:
                    self.lives += 1
                    self.o = self.double.reset(seed + self.lives)
                return self.lie(super().step(a))

            def lie(self, o):
                return Obs(o.senses, self.o.needs, o.done)
        return Lied(**k)
    b = Life()
    w, test, buttons = world(SnakeWorld, life=600), world(SnakeWorld, life=600), world(ButtonWorld)

    def lives():
        def room(k):
            def f():
                n = len(b.live(test, seed * 1_000_000 + 500 + k))
                return n, test.apples_eaten
            return f
        return np.array(b.exam(seed, [room(k) for k in range(20)]), float).tolist()
    ag and ag.attach(w)
    out = {"school": []}
    for k in range(40):
        n = len(b.live(w, seed * 1_000_000 + k))
        out["school"].append([n, w.apples_eaten, w.death_reason or "clock"])
    out["exam"] = lives()
    ag and ag.attach(buttons)
    hunger, k = [], 0
    while len(hunger) < 6_000:
        hunger += b.live(buttons, seed * 1_000_000 + k, 6_000 - len(hunger), lambda w: float(np.clip(w._hunger, 0, 1)))
        k += 1
    out["buttons"] = [100 * float(np.mean(hunger[j:j + 1_000])) for j in range(0, 6_000, 1_000)]
    out["button lives"] = k
    ag and ag.attach(w)
    out["exam again"] = lives()
    if ag is not None and hasattr(ag, "adds"):
        out["same"] = ag.adds.same
    return dict(out, seconds=time.time() - t0)


def job(arm, i):
    r = one(arm, i, SEED if i < 900_000 else 0)                             # 990,000 and up: Bobs to try things on, never counted in the test
    p = file(arm, i)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.with_suffix(".part").write_text(json.dumps(r))
    p.with_suffix(".part").replace(p)
    return arm, i, r["seconds"]


apples = lambda q: float(np.mean([x[1] for x in q]))
LINES = {"SNAKE: apples a life, exam": (lambda r: apples(r["exam"]), 1), "BUTTON WORLD: hunger (100 = starving)": (lambda r: float(np.mean(r["buttons"])), -1)}
MORE = {"Snake: steps a life, exam": (lambda r: float(np.mean([x[0] for x in r["exam"]])), 1), "Snake: apples a life while he learns": (lambda r: apples(r["school"]), 1),
        "  lives 1 to 10": (lambda r: apples(r["school"][:10]), 1), "  lives 31 to 40": (lambda r: apples(r["school"][30:]), 1),
        "Snake again, after Button World": (lambda r: apples(r["exam again"]), 1), "  what he lost by it": (lambda r: apples(r["exam"]) - apples(r["exam again"]), -1),
        "Snake: of 40 lives, ended at a wall": (lambda r: sum(x[2] == "wall" for x in r["school"]), -1), "  at himself": (lambda r: sum(x[2] == "self" for x in r["school"]), -1), "  starved": (lambda r: sum(x[2] not in ("wall", "self", "clock", "full") for x in r["school"]), -1),
        "Buttons: hunger, first 1,000 steps": (lambda r: r["buttons"][0], -1), "Buttons: hunger, last 1,000 steps": (lambda r: r["buttons"][-1], -1)}


def show(seeds):
    R = {a: {i: json.loads(file(a, i).read_text()) for i in seeds if file(a, i).exists()} for a in ARMS + ("both x2", "both x.5")}
    R = {a: r for a, r in R.items() if r}
    S = [i for i in seeds if all(i in r for r in R.values())]
    pick = np.random.default_rng(0).integers(len(S), size=(10_000, len(S)))

    def say(d, good):
        lo, hi = np.percentile(d[pick].mean(1), [.5, 99.5])
        return f"{d.mean():+.2f} [{lo:+.2f}, {hi:+.2f}]" + ("" if lo * hi <= 0 else " BETTER" if (lo > 0) == (good > 0) else " WORSE")
    print(f"{len(S)} Bobs in every arm\n{'':42s}" + "".join(f"{a:>9s}" for a in R))
    for part in (LINES, MORE):
        for name, (f, good) in part.items():
            X = {a: np.array([f(R[a][i]) for i in S]) for a in R}
            print(f"{name:42s}" + "".join(f"{x.mean():9.2f}" for x in X.values()) + "   both - own " + say(X["both"] - X["own"], good))
            if part is LINES:
                print(" " * 20 + " | ".join(f"{a} - {b} {say(X[a] - X[b], good)}" for a, b in (("alone", "own"), ("both", "alone"), ("both", "shuffled"), ("both", "liar"), ("both", "random"), ("own", "random"), ("both x2", "own"), ("both x.5", "own")) if a in X and b in X))
        print()


def check(part):
    if part == "1":                                                         # the first parent lives here the very life of the test with the late Bobs (elsewhere.py)
        r = one("own", 0, 6_000_000)
        import long
        was = json.loads((long.OUT / "elsewhere" / "first" / "0.json").read_text())
        print("the life of elsewhere.py:", np.allclose(np.mean(r["exam"], 0), was["after school"], atol=0, rtol=1e-12), np.isclose(np.mean(r["buttons"]), was["buttons"][0], rtol=1e-12), np.allclose(np.mean(r["exam again"], 0), was["after Button World"], rtol=1e-12), f"{r['seconds']:.0f} s")
    else:
        for arm in {"2": ("alone", "newborn"), "3": ("both", "random"), "4": ("shuffled", "liar")}[part]:
            r = one(arm, 0, 990_000)
            print(f"{arm}: school {apples(r['school']):.2f}, exam {apples(r['exam']):.2f}, buttons {np.mean(r['buttons']):.1f}, again {apples(r['exam again']):.2f}; {r['seconds']:.0f} s", flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "check":
        check(a[1])
    elif a[0] == "run":
        jobs, t = [(w, i) for i in range(int(a[2]), int(a[3])) for w in (a[4].split(",") if len(a) > 4 else ARMS) if not file(w, i).exists()], time.time()
        with ProcessPoolExecutor(int(a[1]), max_tasks_per_child=8) as ex:
            for i, f in enumerate(as_completed([ex.submit(job, *j) for j in jobs]), 1):
                w, k, s = f.result()
                if i % 20 == 0:
                    print(f"{time.strftime('%H:%M:%S')} {w} {k}: {s:.0f} s; {i} of {len(jobs)}, about {(time.time() - t) / i * (len(jobs) - i) / 60:.0f} min to go", flush=True)
        print("WORLDS DONE", flush=True)
    else:
        show(range(int(a[1]), int(a[2])))
