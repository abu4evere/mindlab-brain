"""The first hours in a new world (design/memory_outside_v10.md): there the recipe is slower than one who replaces his old memories. Practice only, with the practice eyes 900 and four new throws of the dice (920 to 923).
  EYES=self python fresh.py try 4      EYES=blind python fresh.py try 4      ... show
  long     the recipe as in memory_outside_v8.md
  even     every answer gets the same share of the relived moments
  names    from days that are passed over, the answers that still hold there are relived all the same
  both     the two together
  amr, keep   told, as in known.py (memory_outside_v9.md)"""
import json
import sys
import time

import calm
import known
import numpy as np
import rivals as R
from concurrent.futures import ProcessPoolExecutor

calm.HOW.update({"long": dict(MIND=True, EXTRA=300), "even": dict(MIND=True, EXTRA=300, EVEN=True), "names": dict(MIND=True, EXTRA=300, NAMES=True), "both": dict(MIND=True, EXTRA=300, NAMES=True, EVEN=True)})
OURS, TOLD, SEEDS = ("long", "even", "names", "both"), ("amr", "keep"), range(920, 924)


def one(job):
    way, world, s = job
    t = time.time()
    if way in TOLD:
        known.one((way, world, s, {}, "known"))
    else:
        R.OUT = calm.HOME.parent / f"{calm.HOME.name}_{way}"
        if not R.file(world, "catch", s).exists():
            calm.one((way, world, "catch", s))
    return job, round(time.time() - t)


def look(way, world, s):
    R.OUT = calm.HOME.parent / f"{calm.HOME.name}_{'known' if way in TOLD else way}"
    return R.parts(world, way if way in TOLD else "catch", s)


if __name__ == "__main__":
    if sys.argv[1] == "try":
        for s in SEEDS:
            if not (calm.HOME / f"seen_{s}.npz").exists():
                (calm.HOME / f"seen_{s}.npz").symlink_to(calm.HOME / "seen_900.npz")
        with ProcessPoolExecutor(int(sys.argv[2])) as ex:
            for job, sec in ex.map(one, [(y, w, s) for s in SEEDS for w in R.WORLDS for y in OURS + TOLD]):
                print(*job, sec, "s", flush=True)
        print("FRESH DONE", flush=True)
    for w in R.WORLDS:
        V = {y: np.array([look(y, w, s) for s in SEEDS]) for y in OURS + TOLD}
        print(f"\n{w}, practice, {len(SEEDS)} lives\n{'':40s}" + "".join(f"{y:>8s}" for y in V))
        for i, name in enumerate(("whole time after the first change", "back in a known world, 10-100 steps", "back in a known world, 10-30 steps", "in a new world, 10-100 steps", "last 100 steps of every stay")):
            print(f"{name:40s}" + "".join(f"{V[y][:, i].mean():8.1f}" for y in V))
        for y in ("even", "names", "both"):
            print(f"  {y} minus long, life by life: whole", np.round(V[y][:, 0] - V["long"][:, 0], 1).tolist(), "back", np.round(V[y][:, 1] - V["long"][:, 1], 1).tolist(), "new", np.round(V[y][:, 3] - V["long"][:, 3], 1).tolist())
