"""What is there to learn in the two halves? Walkers of ours in Bob's place, the same three ways the sound can go as in half.py.   python pays.py rooms [come|call]"""
import sys

import two as T
import numpy as np

n, halves = int(sys.argv[1]), sys.argv[2:] or ("come", "call")
MINE = {"come": (("does not care", "no", "no"), ("goes to calls", "no", "call"), ("follows him", "no", "always"), ("to who stands still", "no", "still")), "call": (("never calls", "no", "no"), ("calls at a fruit", "fruit", "no"), ("calls at any moment", .03, "no"))}
for half in halves:
    print(f"half {half}: Bob's meals in 1,000 steps (error), hunger felt; {n} rooms of 6,000 steps")
    for name, *ways in MINE[half]:
        line = ""
        for way in ("now", "late", "never"):
            r = np.array([T.meet(s, ways, ("fruit", "no") if half == "come" else ("no", "call"), 6_000, reach=(way, "never") if half == "come" else ("never", way)) for s in range(n)])
            line += f"   {way} {r[:, 0].mean():5.1f} ({r[:, 0].std(ddof=1) / n ** .5:.1f}), {r[:, 2].mean():3.0f}"
        print(f"  {name:20s}{line}", flush=True)
