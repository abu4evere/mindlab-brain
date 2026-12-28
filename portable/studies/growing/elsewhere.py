"""Do late Bobs of the long look live better only in their own land, or anywhere? (design/portable_brain/long_look_v1.md, "Worlds they never lived in".) A hint, no test.
  python elsewhere.py run 10 96 [price,price]     workers, how many threes; lives that are done are skipped
  python elsewhere.py show 96
A three: a newborn built like a late Bob taken by lot, one like the first parent, one thrown by dice on the same place of the same tree (long.pick). Each lives alone, knows nothing, and gets the same worlds: 40 lives of Snake, an exam there with
learning off, 6,000 steps of Button World, and the Snake exam again. It is the `snake` life of looks 44 to 66, unchanged. Nothing costs him anything for his brain there: these worlds have no price."""
import json
import os
import sys
import time

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402

import numpy as np  # noqa: E402

import long  # noqa: E402
from build import FIRST_PARENT, born  # noqa: E402

SEED = 6_000_000
file = lambda who, i: long.OUT / "elsewhere" / who.replace(" ", "_") / f"{i}.json"      # who: "first", "late 0.2", "dice 0.2"
LINES = {"Snake: apples a life": (("after school", 1), 1), "Snake: steps a life": (("after school", 0), 1), "Button World: hunger (100 = starving)": (("buttons", 0), -1), "Snake again: apples a life": (("after Button World", 1), 1)}


def one(who, i, build):
    ag = born(build, SEED + i)                                              # first: it sets the paths
    import night as N
    t, b = time.time(), object.__new__(N.Other)
    b.arm, b.dice, b.ag = "", np.random.default_rng([SEED + i, 99]), ag
    r = N.look44.snake(b, SEED + i)
    long.save(file(who, i), dict(r, build=[build.cells, build.memory, build.speed, build.curious], seconds=time.time() - t))


def show(n):
    R = {}
    for w in ["first"] + [f"{g} {p}" for p in long.PRICES for g in ("late", "dice")]:
        if all(file(w, i).exists() for i in range(n)):
            R[w] = [json.loads(file(w, i).read_text()) for i in range(n)]
    pick = np.random.default_rng(0).integers(n, size=(10_000, n))
    for name, ((a, b), good) in LINES.items():
        X = {w: np.array([r[a][b] for r in x]) for w, x in R.items()}
        print(f"\n{name}: first parent {X['first'].mean():.2f}")
        for p in long.PRICES:
            if f"late {p}" not in X or f"dice {p}" not in X:
                continue
            line = f"  price {p:5s} late {X[f'late {p}'].mean():.2f}, dice {X[f'dice {p}'].mean():.2f}"
            for other in ("first", f"dice {p}"):
                d = X[f"late {p}"] - X[other]
                lo, hi = np.percentile(d[pick].mean(1), [.5, 99.5])
                line += f" | late - {other.split()[0]} {d.mean():+.2f} [{lo:+.2f}, {hi:+.2f}]{'' if lo * hi <= 0 else ' clearly better' if (lo > 0) == (good > 0) else ' clearly worse'}"
            print(line)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "run":
        n, prices, t = int(a[2]), a[3].split(",") if len(a) > 3 else long.PRICES, time.time()
        jobs = [("first", i, FIRST_PARENT) for i in range(n)]
        for p in prices:
            for i, (x, y) in enumerate(long.pick(p, n=n)):
                jobs += [(f"late {p}", i, x), (f"dice {p}", i, y)]
        jobs = [j for j in jobs if not file(j[0], j[1]).exists()]
        print(len(jobs), "lives to go", flush=True)
        with ProcessPoolExecutor(int(a[1])) as ex:
            for i, f in enumerate(as_completed([ex.submit(one, *j) for j in jobs]), 1):
                f.result()
                if i % 48 == 0:
                    print(f"{time.strftime('%H:%M:%S')} {i} of {len(jobs)}, about {(time.time() - t) / i * (len(jobs) - i) / 60:.0f} min to go", flush=True)
        print("ALL DONE", flush=True)
    else:
        show(int(a[1]))
