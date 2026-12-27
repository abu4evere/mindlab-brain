"""Look 41 once more, thought of after its result: does it matter how long he was away?   python by_away.py"""
import json

import numpy as np

import look36 as L
import look40
import look41
from dial import by_dice

bal = lambda f, n: np.array([100 * ((x == 1).mean() - (x == 0).mean()) for x in (np.array(json.loads(f(s).read_text())["exams"][n], float)[:, 0] for s in look40.SEEDS)])
A, T = bal(lambda s: look40.file("white", s), "after"), bal(lambda s: look41.file("stayed", s), "after")
away = np.array([by_dice(s)[1] for s in look40.SEEDS])
for lo, hi in ((3_000, 5_000), (6_000, 7_000), (8_000, 9_000)):
    k = (away >= lo) & (away <= hi)
    print(f"away {lo} to {hi} steps: {k.sum():2d} Bobs, home afterwards {L.interval(A[k])}, his twin {T[k].mean():.0f}, kept {100 * A[k].mean() / T[k].mean():.0f}%")
print("Bob by Bob (steps away: home afterwards):", ", ".join(f"{a // 1000}k:{b:.0f}" for a, b in sorted(zip(away, A))))
