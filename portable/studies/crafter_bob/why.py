"""Look 64, after the result: what do they do, how do they die?   python why.py 4120 4144"""
import json, sys
import numpy as np
import live as L
from crafter_body import constants
S = range(int(sys.argv[1]), int(sys.argv[2]))
names = list(constants.actions)
for arm in L.ARMS:
    D = [json.loads(L.file(arm, s).read_text()) for s in S]
    T = [l[1] - l[0] for d in D for l in d["lives"] if l[2] == "dead"]
    thirds = [np.mean([l[1] - l[0] for d in D for l in d["lives"] if l[2] == "dead" and a <= l[0] < a + 10_000]) for a in (0, 10_000, 20_000)]
    M = np.sum([d["moves"][-2:] for d in D], (0, 1)); M = 100 * M / M.sum()
    top = np.argsort(M)[::-1][:6]
    h = np.array([d["needs"] for d in D]).mean(0)
    print(f"{arm:13s} deaths {len(T)}, of thirst/hunger-long lives over 300 steps {100 * np.mean(np.array(T) > 300):.0f}%, longest {max(T)}; mean life by thirds {np.round(thirds).astype(int).tolist()}")
    print(f"{'':13s} hunger/thirst/tired by 5,000 steps: {h.round(0).astype(int).tolist()}  health {np.mean([d['health'] for d in D], 0).round(1).tolist()}")
    print(f"{'':13s} last 10,000 steps, moves in %: " + ", ".join(f"{names[i]} {M[i]:.0f}" for i in top))
