"""The two reasons of look 63 (design/portable_brain/one_bob_looks_v1.md): with his nose not clearly worse than the worm Bob in any line; in Snake, Button World and with eyes not clearly worse than the main Bob in any line.
  python pairs.py 4120 4168 told even dice"""
import sys

import numpy as np

import one
from one import N

S, arms = range(int(sys.argv[1]), int(sys.argv[2])), sys.argv[3:]
I = np.random.default_rng(0).integers(len(S), size=(10_000, len(S)))
X = {a: N.numbers(a, S) for a in ["now", "soft big long", *arms]}
for a in arms:
    print(f"\n{a}, {len(S)} old Bobs")
    fine = True
    for rival, wanted in (("soft big long", ("nose",)), ("now", ("Snake", "Button", "eyes")), ("soft big long", ("Snake", "Button", "eyes"))):
        for n in X[a]:
            if n.startswith(wanted) and n in X[rival]:
                (x, good), d = X[a][n], X[a][n][0] - X[rival][n][0]
                lo, hi = np.percentile(d[I].mean(1), [2.5, 97.5])
                worse, better = (hi < 0, lo > 0) if good > 0 else (lo > 0, hi < 0)
                counts = rival == "now" or wanted == ("nose",)
                fine &= not (worse and counts)
                print(f"  against {'worm Bob' if rival != 'now' else 'main Bob'}{'' if counts else ' (told)'}: {n:42s}{x.mean():7.1f} against {X[rival][n][0].mean():6.1f}  {d.mean():+6.1f} [{lo:+.1f}, {hi:+.1f}]{'  CLEARLY WORSE' if worse else '  better' if better else ''}")
    print("  ->", "stays in" if fine else "out")
