"""Does he need more practice, not more signs? Practice only: four lives with the eyes of the practice net 900 (other dice for the order, the names and the changes).
  EYES=self python steady.py run 4      EYES=self python steady.py show
  dose     nearness in his own mind (mind.py), and the 100 extra lessons at the old recipe's steps too
  long     300 extra lessons at a sign, not 100
  steady1  one extra lesson on every step besides, steady2 two
Every way has its twin that relives everything (all+), with the very same extra lessons."""
import sys

import calm
import numpy as np
import rivals as R
from concurrent.futures import ProcessPoolExecutor

calm.HOW.update(dose=dict(MIND=True, ALSO=calm.HOME), long=dict(MIND=True, EXTRA=300), steady1=dict(MIND=True, STEADY=1), steady2=dict(MIND=True, STEADY=2))
HOWS, SEEDS = ("plain", "mind", "dose", "long", "steady1", "steady2"), (900, 910, 911, 912)

if __name__ == "__main__":
    for s in SEEDS[1:]:
        if not (calm.HOME / f"seen_{s}.npz").exists():
            (calm.HOME / f"seen_{s}.npz").symlink_to(calm.HOME / "seen_900.npz")
    if sys.argv[1] == "run":
        with ProcessPoolExecutor(int(sys.argv[2])) as ex:
            for hows, way in ((HOWS[:1], "catch"), (HOWS[1:], "catch"), (HOWS, "all+")):
                for how, r in ex.map(calm.one, [(h, w, way, s) for h in hows for w in R.WORLDS for s in SEEDS]):
                    print(how, *r[:2], flush=True)
        print("STEADY DONE", flush=True)
    else:
        for w in R.WORLDS:
            print(f"\n{w}, {len(SEEDS)} practice lives (one pair of eyes){'':6s}whole    back   first  end of stay   signs | all+ with the same lessons: whole    back")
            for h in HOWS:
                out = []
                for way in ("catch", "all+"):
                    R.OUT = calm.HOME if h == "plain" else calm.HOME.parent / f"{calm.HOME.name}_{h}"
                    out.append(np.array([R.parts(w, way, s) for s in SEEDS]))
                import json
                signs = np.mean([len(json.loads(R.file(w, "catch", s).read_text())["caught"]) for s in SEEDS])
                a, b = out[0].mean(0), out[1].mean(0)
                print(f"{h:46s}{a[0]:8.1f}{a[1]:8.1f}{a[2]:8.1f}{a[4]:13.1f}{signs:8.1f} |{b[0]:34.1f}{b[1]:8.1f}")
