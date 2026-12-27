"""After the council (26 Dec 2026): what their stricter bars would say about the 24 old Bobs of looks 36 and 37.   python bars.py
Kept, against his own score before he left, and against his twin who never left; Bobs who do it alone with 27, 30 or 32 of 40 rooms before AND after; how he does in the other place."""
import json
from pathlib import Path

import numpy as np

I = np.random.default_rng(0).integers(24, size=(10_000, 24))
ci = lambda f: "[{:.0f}, {:.0f}]".format(*np.percentile(f, [2.5, 97.5]))
for name in ("worm_look", "worm_look_mixed"):
    R = lambda a: [json.loads((Path(__file__).resolve().parents[2] / "output" / name / f"{a}_{s}.json").read_text()) for s in range(4096, 4120)]
    e = lambda a, n: np.array([d["exams"][n] for d in R(a)], float)[..., 0]
    bal = lambda x: 100 * ((x == 1).mean(1) - (x == 0).mean(1))
    a, b, t, o = (e(*k) for k in (("worm", "home, after 6,000"), ("worm", "home, after 12,000"), ("stayed", "home, after 12,000"), ("worm", "other place, after 12,000")))
    A, B, T, O = map(bal, (a, b, t, o))
    print(f"{name:16s} kept of his own {100 * B.mean() / A.mean():.0f}% {ci(100 * B[I].mean(1) / A[I].mean(1))} | of his twin's {100 * B.mean() / T.mean():.0f}% {ci(100 * B[I].mean(1) / T[I].mean(1))} | other place {O.mean():.0f} {ci(O[I].mean(1))}")
    for n in (27, 30, 32):
        one, two, el = (a == 1).sum(1) >= n, (b == 1).sum(1) >= n, (o == 1).sum(1) >= n
        print(f"   {n} of 40 rooms: before {one.sum()}, after {two.sum()}, both {(one & two).sum()}, both and the other place too {(one & two & el).sum()} of 24")
