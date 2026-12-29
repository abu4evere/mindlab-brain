"""A longer catching-up at a sign (design/memory_outside_v8.md): the race, in new lives.
  EYES=self python catchup.py run 4       EYES=blind ...       EYES= ... (eyes schooled with names)
  EYES=self python catchup.py show"""
import json
import sys
import time

import calm
import numpy as np
import rivals as R
from concurrent.futures import ProcessPoolExecutor

calm.HOW["long"] = dict(MIND=True, EXTRA=300)
SEEDS = range(100, 108)                                                     # eyes 0 to 7; the dice for the order of the photos, the names and the changes are new
FIRST = (("long", "catch"), ("long", "both"), ("mind", "catch"), ("mind", "swap"))
TWINS = (("long", "all+"), ("long", "recent+"))                             # they borrow the steps of ("long", "catch")
CALL = {("long", "catch"): "long", ("long", "both"): "swap long", ("mind", "catch"): "mind", ("mind", "swap"): "swap", ("long", "all+"): "all+", ("long", "recent+"): "recent+"}


def look(how, world, way, s):
    R.OUT = calm.HOME.parent / f"{calm.HOME.name}_{how}"
    return R.parts(world, way, s), len(json.loads(R.file(world, way, s).read_text())["caught"])


if __name__ == "__main__":
    if sys.argv[1] == "run":
        for s in SEEDS:
            if not (calm.HOME / f"seen_{s}.npz").exists():
                (calm.HOME / f"seen_{s}.npz").symlink_to(calm.HOME / f"seen_{s - 100}.npz")
        t = time.time()
        with ProcessPoolExecutor(int(sys.argv[2])) as ex:
            for some in (FIRST, TWINS):
                for how, r in ex.map(calm.one, [(h, w, y, s) for s in SEEDS for w in R.WORLDS for h, y in some]):
                    print(f"{time.time() - t:.0f} s", how, *r[:2], flush=True)
        print("CATCHUP DONE", flush=True)
    else:
        n = len(SEEDS)
        pick = np.random.default_rng(0).integers(n, size=(10_000, n))
        for w in R.WORLDS:
            G = {CALL[k]: [look(k[0], w, k[1], s) for s in SEEDS] for k in FIRST + TWINS}
            V = {k: np.array([p for p, _ in g]) for k, g in G.items()}
            print(f"\n{w}: right of 100 pictures never learned from, {n} nets\n{'':40s}" + "".join(f"{y:>11s}" for y in V))
            for i, name in enumerate(("whole time after the first change", "back in a known world, 10-100 steps", "back in a known world, 10-30 steps", "in a new world, 10-100 steps", "last 100 steps of every stay")):
                print(f"{name:40s}" + "".join(f"{V[y][:, i].mean():11.1f}" for y in V))
            print(f"{'signs of a change':40s}" + "".join(f"{np.mean([c for _, c in g]):11.1f}" for g in G.values()) + f"   (true ones {len(R.PLAN[w]) - 1})")
            for y in list(V)[1:]:
                d = V["long"][:, :2] - V[y][:, :2]
                lo, hi = np.percentile(d[pick].mean(1), [.5, 99.5], axis=0)
                print(f"  long minus {y:11s}" + "   ".join(f"{d[:, i].mean():+6.2f} [{lo[i]:+.2f}, {hi[i]:+.2f}]" for i in (0, 1)) + "   (whole time; back in a known world)")
