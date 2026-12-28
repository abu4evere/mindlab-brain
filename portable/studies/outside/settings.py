"""How much does the catching-up net hang on the numbers I chose? One number changed at a time, new dice (nets 100 to 107), world "many" and "turned". python settings.py run 4 8 | show 8"""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import rivals as R  # first, because it tells numpy to use one core
import numpy as np

BASE = R.OUT.parent / "outside_settings"
SETS = {"as chosen": {}, "days of 50": dict(DAY=50), "days of 200": dict(DAY=200), "last 20 asked": dict(HEAR=20), "last 80 asked": dict(HEAR=80), "a seventh": dict(AGAINST=.15), "a third": dict(AGAINST=.35), "25 lessons": dict(EXTRA=25), "300 lessons": dict(EXTRA=300)}


def one(job):
    what, world, way, s = job
    for k, v in (dict(DAY=100, HEAR=40, AGAINST=.25, EXTRA=100) | SETS[what]).items():
        setattr(R, k, v)
    R.OUT = BASE / what
    if not R.file(world, way, s).exists():
        R.life(world, way, s)


if __name__ == "__main__":
    n = int(sys.argv[-1])
    if sys.argv[1] == "run":
        t = time.time()
        with ProcessPoolExecutor(int(sys.argv[2])) as ex:
            list(ex.map(one, [(k, w, "catch", 100 + s) for s in range(n) for w in R.WORLDS for k in SETS] + [("as chosen", w, "swap", 100 + s) for s in range(n) for w in R.WORLDS]))
            list(ex.map(one, [("as chosen", w, "all+", 100 + s) for s in range(n) for w in R.WORLDS]))
        print(f"ALL DONE {time.time() - t:.0f} s")
    else:
        print(f"{'':18s}" + "".join(f"{w + a:>26s}" for w in R.WORLDS for a in (", whole time", ", back in a known")))
        for k, y in [(k, "catch") for k in SETS] + [("as chosen", "swap"), ("as chosen", "all+")]:
            R.OUT = BASE / k
            print(f"{k if y == 'catch' else y:18s}" + "".join(f"{np.mean([R.parts(w, y, 100 + s)[i] for s in range(n)]):26.1f}" for w in R.WORLDS for i in (0, 1)))
