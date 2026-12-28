"""Look 68 (design/portable_brain/seeds_world_v1.md): one old Bob alone in the seeds land for 21,000 steps. Do plants stand thicker where he goes, only because he goes there? Old Bobs: a hint, no test.
  python look68.py run 6 4120 4144        lives that are done are skipped
  python look68.py show 4120 4144
  here          the Bob "told small" (one_bob/repair.py), his seeds fall where he is
  dice          the same Bob in the same land, his seeds fall anywhere
  main here     the main Bob, as he is
  lying here    as "here", but whether a bite helps or harms him is by dice
  newborn here  as "here", but he never learns
  random here   random moves
All in thirds of 7,000 steps."""
import json
import os
import sys
import time

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[2]), str(HERE.parent / "one_bob")]
from portable.body import check_obs  # noqa: E402
from portable.worlds.seeds import Dweller, Land  # noqa: E402

OUT, STEPS, THIRD = HERE.parents[1] / "output" / "seeds_look68", 21_000, 7_000
ARMS = {"here": ("told small", "here"), "dice": ("told small", "dice"), "main here": ("now", "here"), "lying here": ("told small", "here"), "newborn here": ("told small", "here"), "random here": (None, "here")}
file = lambda arm, s: OUT / arm.replace(" ", "_") / f"{s}.json"
NAMES = ("good bites", "bad bites", "starved", "hunger", "plants %", "good plants %", "own seeds %", "near him", "near any cell")


class Lying(Dweller):
    def _move(self, a):
        was = self.hunger
        super()._move(a)
        if self.ate >= 0:
            L, h = self.land.laws, was + self.land.laws.hunger_rate
            self.hunger = min(1.0, max(0.0, h - L.meal) if self._dice.random() < .5 else h + L.bad)
            self.ended = self.hunger >= 1 - 1e-9


def one(arm, seed, steps=STEPS):
    import repair                                                           # first of all it sets the paths and the engine
    who, rule = ARMS[arm]
    t0, land, dice, ag = time.time(), Land(seed, rule), np.random.default_rng([seed, 99]), None
    if arm == "lying here":
        land.bodies = [Lying(land, 0)]
    w, k, out, n = land.bodies[0], 0, [], land.laws.size
    if who:
        ag = repair.N.born(who, seed)
        ag.attach(w)
        ag.learning = arm != "newborn here"
    o = check_obs(w.reset(seed * 1000), w)
    count, places, third = np.zeros(6), [], min(THIRD, steps // 3)
    for t in range(1, steps + 1):
        a = ag.act(o) if ag else int(dice.integers(3))
        x = check_obs(w.step(a), w)
        if ag and ag.learning:
            ag.learn(o, a, x)
        count += (w.ate == 1, w.ate == 0, x.done, w.hunger, w.ate == 1 and w.sower == 0, 1)
        places.append(w.at)
        if x.done:                                                          # a new body somewhere in the same land; nobody tells him
            k += 1
            x = check_obs(w.reset(seed * 1000 + k), w)
        o = x
        if t % third == 0:
            good = land.kind == land.good
            g = np.pad(good.astype(int), 2)
            near = np.array([[g[r:r + 5, c:c + 5].sum() for c in range(n)] for r in range(n)])
            last = np.array(places[-1000:])
            out.append([*(1000 * count[:3] / third), 100 * count[3] / third, 100 * (land.kind >= 0).mean(), 100 * good.mean(), 100 * count[4] / max(1, count[0]), near[last[:, 0], last[:, 1]].mean(), near.mean()])
            count, places = np.zeros(6), places[-1000:]
    return dict(thirds=[[float(q) for q in r] for r in out], last=[[int(q) for q in p] for p in places[-1000:]], plants=land.kind.tolist(), by=land.by.tolist(), good=int(land.good), seconds=time.time() - t0)


def keep(arm, seed):
    r, p = one(arm, seed), file(arm, seed)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p.with_suffix(".part"), "w") as f:
        json.dump(r, f)
        f.flush()
        os.fsync(f.fileno())
    p.with_suffix(".part").replace(p)


def show(seeds):
    X = {a: np.array([json.loads(file(a, s).read_text())["thirds"] for s in seeds]) for a in ARMS if all(file(a, s).exists() for s in seeds)}
    I = np.random.default_rng(0).integers(len(seeds), size=(10_000, len(seeds)))
    band = lambda d: "{:+.2f} ({:+.2f} to {:+.2f})".format(d.mean(), *np.quantile(d[I].mean(1), (.025, .975)))
    ratio = lambda x: x[:, 2, 7] / np.maximum(x[:, 2, 8], 1e-9)
    print(len(seeds), "Bobs; bites and deaths of 1,000 steps; 'near' = good plants within 2 cells\n" + f"{'':22s}" + "".join(f"{n:>14s}" for n in NAMES) + f"{'near / any':>12s}")
    for a, x in X.items():
        for i in (0, 2):
            print(f"{a if i == 0 else '':14s}{('first', '', 'last')[i]:8s}" + "".join(f"{v:14.2f}" for v in x[:, i].mean(0)) + (f"{ratio(x).mean():12.2f}" if i == 2 else ""))
    print("\nlast third, Bob by Bob, the difference and its 95% interval")
    for a, b in (("here", "dice"), ("here", "main here"), ("here", "lying here"), ("here", "newborn here"), ("here", "random here")):
        if a in X and b in X:
            p, q = X[a], X[b]
            print(f"  {a} against {b:14s} near/any {band(ratio(p) - ratio(q))}   good minus bad bites {band(p[:, 2, 0] - p[:, 2, 1] - q[:, 2, 0] + q[:, 2, 1])}   hunger {band(p[:, 2, 3] - q[:, 2, 3])}   starved {band(p[:, 2, 2] - q[:, 2, 2])}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "run":
        jobs, t = [(q, s) for s in range(int(a[2]), int(a[3])) for q in ARMS if not file(q, s).exists()], time.time()
        print(len(jobs), "lives to go", flush=True)
        with ProcessPoolExecutor(int(a[1])) as ex:
            for i, f in enumerate(as_completed([ex.submit(keep, *j) for j in jobs]), 1):
                f.result()
                if i % 24 == 0:
                    print(time.strftime("%H:%M:%S"), i, "of", len(jobs), f"in {(time.time() - t) / 60:.1f} min", flush=True)
        print("ALL DONE", flush=True)
    elif a[0] == "try":                                                     # one practice Bob, only to see that it runs
        for q in ARMS:
            r = one(q, 1900, 1_500)
            print(q, f"{r['seconds']:.1f} s", np.round(r["thirds"][-1], 1))
    else:
        show(range(int(a[1]), int(a[2])))
