"""The simplest rival, only the last moments, with its best length (design/memory_outside_v14.md). EYES= | self | blind
  python shortest.py same          with 200 moments it must live the old life of recent+ (v8)
  python shortest.py practice 4 20,10,5    so many moments, eyes 900, dice 920 to 923
  python shortest.py race 4 50     that length, eyes 0 to 7, the lives of v8 (dice 100 to 107)
  python shortest.py show 50"""
import json
import sys

import calm
import catchup
import known
import numpy as np
import rivals as R
from concurrent.futures import ProcessPoolExecutor

W, SEEDS, base = R.WORLDS, catchup.SEEDS, lambda how: calm.HOME.parent / f"{calm.HOME.name}_{how}"
NAMES = ("whole time", "back in a known world", "back, first 30 steps", "in a new world", "end of every stay")


def race(job):
    return known.one((job[0], job[1], job[2], {}, "known"))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "same":
        for w in W:
            old = json.loads((base("long") / w / "recent+" / "100.json").read_text())
            new = known.life(w, "recent200", 100, json.loads((base("long") / w / "catch" / "100.json").read_text())["caught"])
            print(w, "the same life:", old["right"] == new["right"] and old["ends"] == new["ends"], flush=True)
    elif a[0] == "practice":
        with ProcessPoolExecutor(int(a[1])) as ex:
            out = list(ex.map(race, [(f"recent{m}", w, s) for m in a[2].split(",") for w in W for s in range(920, 924)]))
        for m in a[2].split(","):
            for w in W:
                print(calm.HOME.name, w, f"recent{m}", dict(zip(NAMES, np.mean([p for j, p, _ in out if j[:2] == (f"recent{m}", w)], 0).round(1).tolist())), flush=True)
    elif a[0] == "race":
        with ProcessPoolExecutor(int(a[1])) as ex:
            list(ex.map(race, [(f"recent{a[2]}", w, s) for w in W for s in SEEDS]))
        print("SHORTEST DONE", flush=True)
    if a[0] in ("race", "show"):
        n, way = len(SEEDS), f"recent{a[2] if a[0] == 'race' else a[1]}"
        pick, held = np.random.default_rng(0).integers(n, size=(10_000, n)), []
        for w in W:
            V = {}
            for k, how, y in (("long", "long", "catch"), ("all+", "long", "all+"), ("recent+ (200)", "long", "recent+"), (way, "known", way)):
                R.OUT = base(how)
                V[k] = np.array([R.parts(w, y, s) for s in SEEDS])
            print(f"\n{calm.HOME.name}, {w}, {n} nets, the lives of v8")
            for i, name in enumerate(NAMES):
                d = V["long"][:, i] - V[way][:, i]
                lo, hi = np.percentile(d[pick].mean(1), [.5, 99.5])
                print(f"  {name:24s}" + "  ".join(f"{k} {v[:, i].mean():.1f}" for k, v in V.items()) + f"   long minus {way} {d.mean():+.2f} [{lo:+.2f}, {hi:+.2f}]{'' if lo * hi <= 0 else ' CLEAR' if lo > 0 else ' CLEARLY WORSE'}")
                held += [lo > 0] if i < 2 else []
        print("  It holds, also against the best length:", all(held), held)
