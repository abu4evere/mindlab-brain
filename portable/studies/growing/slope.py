"""Look 71 (design/portable_brain/growing_brains_v1.md): does it matter in the growing land how a Bob is built? 48 first ones in each land, every one built a little differently by dice around the first parent (build.py); a child gets its parent's
build with a small change by dice and nothing the parent has learned. Counted are the first ones only: how long each lived against how it was built. A hint, no test.
  python slope.py run 6 100 124 8000 [price,price]     workers, lands from, to, steps; what is done is skipped
  python slope.py show 100 124
The price: a brain like the first parent's costs what a step always cost; at price 0.2 a brain of twice that size makes him hungry 20% faster, one of half the size 10% slower. Size = half his wires, half his memory, both against the first parent's.
Beside the four numbers every first one has a fifth, "nothing", by the same dice, that no one ever reads: what it seems to do is luck."""
import json
import os
import sys
import time

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
from dataclasses import astuple, replace  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[2]), str(HERE)]
from build import FIRST_PARENT, born, child, wires  # noqa: E402
from portable.worlds import growing  # noqa: E402
from portable.worlds.growing import Ground, More, Mortal  # noqa: E402

OUT = HERE.parents[1] / "output" / "growing_look71"
FIRST, SIZE, MOST, SPREAD, PRICES = 48, 62, 240, .5, ("0", "0.2")            # the land of look 70
NAMES = ("cells", "memory", "speed", "curious", "nothing")
file = lambda price, s: OUT / f"price_{price}" / f"{s}.json"


def size(b):
    return (wires(b.cells) / wires(FIRST_PARENT.cells) + b.memory / FIRST_PARENT.memory) / 2


class Priced(Mortal):
    burns = 1.0

    def cost(self):
        return super().cost() * self.burns


def one(price, seed, steps, first=FIRST):
    growing.Mortal = Priced
    t0, land, dice = time.time(), Ground(seed, first, replace(More(), size=SIZE, most=MOST)), np.random.default_rng([seed, 97])
    brains, now, built, nothing = {}, {}, {}, {}

    def wake(b):
        built[b.k] = child(built[b.parent.k], dice) if b.parent else child(FIRST_PARENT, dice, SPREAD)
        nothing[b.k] = float(np.exp(dice.normal(0, SPREAD))) if not b.parent else None
        b.burns = 1 + float(price) * (size(built[b.k]) - 1)
        ag = brains[b.k] = born(built[b.k], 2_000_000 + 10_000 * seed + b.k)      # numbers of their own
        ag.attach(b)
        now[b.k] = b._obs()
    for b in land.bodies:
        wake(b)
    lives, bodies = [], []
    note = lambda b, t: lives.append(dict(name=b.k, parent=b.parent.k if b.parent else -1, generation=b.generation, born=t - b.t, lived=b.t, why=b.why, children=b.children, build=astuple(built[b.k]), nothing=nothing[b.k], burns=b.burns))
    for t in range(1, steps + 1):
        who = list(land.bodies)
        a = [brains[b.k].act(now[b.k]) for b in who]
        out = land.step(a)
        obs = {b.k: o for b, o in zip(land.bodies, out)}
        for b, m in zip(who, a):
            if b.ended:
                note(b, t)
                brains.pop(b.k)
                now.pop(b.k)
            else:
                brains[b.k].learn(now[b.k], m, obs[b.k])
                now[b.k] = obs[b.k]
        for b in land.born:
            wake(b)
        if t % 1_000 == 0:
            bodies.append(len(land.bodies))
        if not land.bodies:
            break
    for b in land.bodies:
        note(b, t)
    return dict(lives=lives, bodies=bodies, end=t, full=land.full, seconds=time.time() - t0)


def keep(price, seed, steps):
    r, p = one(price, seed, steps), file(price, seed)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p.with_suffix(".part"), "w") as f:
        json.dump(r, f)
    os.replace(p.with_suffix(".part"), p)
    return price, seed, r


def slopes(X, y, land):
    """Least squares on all numbers together, every land with a middle of its own."""
    lands = np.unique(land)
    X, y = X.copy(), y.astype(float).copy()
    for s in lands:
        X[land == s] -= X[land == s].mean(0)
        y[land == s] -= y[land == s].mean()
    return np.linalg.lstsq(X, y, rcond=None)[0]


def show(seeds):
    for price in PRICES:
        R = [(s, json.loads(file(price, s).read_text())) for s in seeds if file(price, s).exists()]
        if not R:
            continue
        F = [(s, x) for s, r in R for x in r["lives"] if x["parent"] < 0]
        X = np.log([[*x["build"], x["nothing"]] / np.array([*astuple(FIRST_PARENT), 1]) for _, x in F])
        land, lived, kids = np.array([s for s, _ in F]), np.array([x["lived"] for _, x in F]), np.array([x["children"] for _, x in F])
        print(f"\nprice {price}: {len(R)} lands, {len(F)} first ones, lived {lived.mean():.0f} steps in the middle, had a child {(kids > 0).mean():.0%}; bodies every 1,000 steps {np.round(np.mean([(r['bodies'] + [0] * 99)[:len(max((q['bodies'] for _, q in R), key=len))] for _, r in R], 0), 1).tolist()}; limit reached {sum(r['full'] for _, r in R)}")
        lands, dice = np.unique(land), np.random.default_rng(0)
        groups = [np.flatnonzero(land == s) for s in lands]
        for what, y in (("steps lived", lived), ("children", kids)):
            f = slopes(X, y, land)
            B = []
            for _ in range(2_000):
                q = [groups[i] for i in dice.integers(len(groups), size=len(groups))]
                B.append(slopes(X[np.concatenate(q)], y[np.concatenate(q)], np.concatenate([np.full(len(g), i) for i, g in enumerate(q)])))
            lo, hi = np.percentile(B, [.5, 99.5], axis=0)
            print(f"  {what}: what a doubling does [99 of 100, over lands]")
            for i, n in enumerate(NAMES):
                k = np.log(2)
                print(f"    {n:8s}{k * f[i]:+9.2f} [{k * lo[i]:+.2f}, {k * hi[i]:+.2f}]{'  clear' if lo[i] * hi[i] > 0 else ''}")
        print("  steps lived by thirds, small / middle / big")
        for i, n in enumerate(NAMES):
            o = np.argsort(np.argsort(X[:, i])) * 3 // len(X)
            print(f"    {n:8s}" + " / ".join(f"{lived[o == g].mean():.0f}" for g in range(3)))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "run":
        prices, t = a[5].split(",") if len(a) > 5 else list(PRICES), time.time()
        with ProcessPoolExecutor(int(a[1])) as ex:
            for f in as_completed([ex.submit(keep, p, s, int(a[4])) for p in prices for s in range(int(a[2]), int(a[3])) if not file(p, s).exists()]):
                p, s, r = f.result()
                print(f"{time.strftime('%H:%M:%S')} price {p} land {s}: {r['bodies'][-1] if r['bodies'] else 0} alive at step {r['end']} ({r['seconds']:.0f} s)", flush=True)
        print(f"ALL DONE in {time.time() - t:.0f} s")
    else:
        show(range(int(a[1]), int(a[2])))
