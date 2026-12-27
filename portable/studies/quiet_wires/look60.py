"""Look 60, the table: every line of the nose, with hunger and starving (soft big's from look 59's files).  python look60.py 4120 4264 "soft big two" ..."""
import json
import sys

import numpy as np

import fewer_bites as F
import night as N
from night import L

S = range(int(sys.argv[1]), int(sys.argv[2]))


def lines(arm):
    x = {n.replace("nose: ", ""): v for n, (v, _) in N.numbers(arm, S).items() if n.startswith("nose") and "twin" not in n}
    d = [json.loads(N.file("worm", arm, s).read_text()) for s in S]
    if "hunger" in d[0]:
        x["hunger (0 to 100)"], x["starved, of 1,000 steps"] = np.array([q["hunger"] for q in d]).T
    else:
        R = np.stack([np.load(F.file(arm, s))["r"] for s in S])[:, -2_000:]
        x["hunger (0 to 100)"], x["starved, of 1,000 steps"] = 100 * R[..., 0].mean(1), 1_000 * R[..., 1].mean(1)
    return x


base = lines("soft big")
print(f"{len(S)} old Bobs ({S[0]}-{S[-1]}); in brackets: minus soft big, 95% interval; ! clearly worse, + clearly better")
for a in sys.argv[3:]:
    x, bad = lines(a), 0
    print(a)
    for n in base:
        good, d = -1 if n.startswith(("bad", "hunger", "starved")) else 1, x[n] - base[n]
        lo, hi = np.percentile(d[np.random.default_rng(0).integers(len(S), size=(10_000, len(S)))].mean(1), [2.5, 97.5])
        w = hi < 0 if good > 0 else lo > 0
        bad += w
        print(f"  {n:36s}{base[n].mean():7.1f} {x[n].mean():7.1f}  ({d.mean():+.1f} [{lo:+.1f}, {hi:+.1f}]) {'!' if w else '+' if (lo > 0 if good > 0 else hi < 0) else ''}")
    print("  TAKEN" if not bad and 3 * x["alone, 30 of 40 before and after"].mean() > 200 else "  NOT TAKEN")
