"""What he sees, step by step, to set how he knows a place at first glance (no exam, no hunger read): Bobs 4000-4005, 3,000 steps at home, 2,000 in the other house, 500 at home again. Saved for glance_look.py.   python stream.py"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "keep_rule"))
import keep as K

OUT = K.HERE.parents[1] / "output" / "glance"


def one(seed):
    L, rows = K.bob(seed, "today"), []
    w, step = L.world, L.world.step

    def tap(a):
        o = step(a)
        rows.append(o.senses.astype(np.float32))
        return o
    w.step = tap
    for h, what, n in ((0, 0, 3_000), (1, 1, 2_000), (0, 0, 500)):
        L.go((h,), what, n)
    return np.array(rows)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    X = np.array([one(s) for s in range(4000, 4006)])
    np.save(OUT / "stream.npy", X)
    print(X.shape)
