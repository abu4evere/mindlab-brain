"""After look 62: some arms straight against each other (the table measures everything against 'empty'). Seen afterwards, so hints.   python more62.py"""
import numpy as np

import pain as P

S = range(4400, 4448)
I = np.random.default_rng(0).integers(48, size=(10_000, 48))
for part, pairs in {"nose": [("ache", "now"), ("sting", "now"), ("ache", "dice"), ("sting", "dice")], "eyes": [("ache", "now"), ("sting", "now"), ("ache", "dice"), ("sting", "dice")], "snake": [("instead", "now"), ("both", "now"), ("instead", "both")]}.items():
    for a, b in pairs:
        A, B = P.lines(part, a, S), P.lines(part, b, S)
        print(f"\n{part}: {a} minus {b}")
        for n in A:
            d = A[n][0] - B[n][0]
            lo, hi = np.percentile(d[I].mean(1), [2.5, 97.5])
            print(f"  {n:38s}{d.mean():+6.1f} [{lo:+.1f}, {hi:+.1f}]{'  clear' if lo > 0 or hi < 0 else ''}")
