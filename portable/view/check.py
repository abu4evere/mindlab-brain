"""Is what the page shows the same as what the world does? The first 60 steps of the people's land once more: where everybody stands and what each nose gets, in the world's own numbers. On 31 Dec 2026 the page gave the same for all 48 bodies (all smells together 32.247 in both)."""
import json

import record as R
import numpy as np

got = {}


class Tape(R.Tape):
    def see(self, t):
        super().see(t)
        if t == 60:
            L = self.land
            for b in L.bodies:
                n = b.smells()
                got[int(b.k)] = [int(b.at[0]), int(b.at[1]), int(b.heading), round(float(b.hunger), 2)] + [round(float(n[s][k]), 4) for k in (L.good, 1 - L.good) for s in (0, 1)]


R.Tape = Tape
R.land_of("home", 60)
print(json.dumps(got, separators=(",", ":")))
print("sum", round(float(np.sum([v[4:] for v in got.values()])), 3), "bodies", len(got))
