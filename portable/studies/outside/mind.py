"""Nearness in his own mind (design/memory_outside_v7.md): the race.
  EYES= python mind.py run 4 8     EYES=self ...   EYES=blind ...     (EYES empty: eyes schooled with names)
  EYES=self python mind.py show 8"""
import json
import sys
import time

import calm
import numpy as np
import rivals as R
from concurrent.futures import ProcessPoolExecutor

WAYS = ("catch", "swap", "all+", "recent+")
MINE = calm.HOME.parent / f"{calm.HOME.name}_mind"


def parts(home, world, way, s):
    R.OUT = home
    return R.parts(world, way, s)


if __name__ == "__main__":
    n = int(sys.argv[-1])
    if sys.argv[1] == "run":
        t = time.time()
        with ProcessPoolExecutor(int(sys.argv[2])) as ex:
            for some in (WAYS[:2], WAYS[2:]):                               # the twins borrow the steps of the first
                for how, r in ex.map(calm.one, [("mind", w, y, s) for s in range(n) for w in R.WORLDS for y in some]):
                    print(f"{time.time() - t:.0f} s", *r[:2], flush=True)
        print("MIND DONE", flush=True)
    else:
        pick = np.random.default_rng(0).integers(n, size=(10_000, n))
        for w in R.WORLDS:
            V = {("mind" if y == "catch" else y): np.array([parts(MINE, w, y, s) for s in range(n)]) for y in WAYS}
            V["catch"] = np.array([parts(calm.HOME, w, "catch", s) for s in range(n)])
            print(f"\n{w}: right of 100 pictures never learned from, {n} nets\n{'':40s}" + "".join(f"{y:>9s}" for y in V))
            for i, name in enumerate(("whole time after the first change", "back in a known world, 10-100 steps", "back in a known world, 10-30 steps", "in a new world, 10-100 steps", "last 100 steps of every stay")):
                print(f"{name:40s}" + "".join(f"{V[y][:, i].mean():9.1f}" for y in V))
            for y in ("all+", "recent+", "swap", "catch"):
                d = V["mind"][:, :2] - V[y][:, :2]
                lo, hi = np.percentile(d[pick].mean(1), [.5, 99.5], axis=0)
                print(f"  mind minus {y:9s}" + "   ".join(f"{d[:, i].mean():+5.2f} [{lo[i]:+.2f}, {hi[i]:+.2f}]" for i in (0, 1)) + "   (whole time; back in a known world)")
            for name, home in (("mind", MINE), ("catch", calm.HOME)):
                R.OUT = home
                J = [json.loads(R.file(w, "catch", s).read_text()) for s in range(n)]
                print(f"  {name}: {np.mean([len(j['caught']) for j in J]):.1f} signs for {len(R.PLAN[w]) - 1} changes")
