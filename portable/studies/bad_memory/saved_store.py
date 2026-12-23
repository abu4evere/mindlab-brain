"""Read-only: how strongly do crashes stand out among the moments Bob keeps?  A kept moment's rank = 0.001 + his prediction error (not saved,
so left out here) + 10 x the change in felt badness (hunger squared).  Saved runs of today's Bob, 144 Bobs, 40 lives."""
import json
from pathlib import Path
import numpy as np
D = Path("D:/mindlab/portable/output/curiosity_wake_test"); crash, meal, creep, n, steps = [], [], [], [], []
for s in range(1000, 1144):
    z = np.load(D / f"snake_stale300_{s}.npz"); R = z[[k for k in z.files if k != "info"][0]]; L = json.loads(str(z["info"]))["lives"]; c = 0
    for k, l in enumerate(L):
        h = R[R[:, 0] == k][:, 5]; d = 10 * (h[1:] ** 2 - h[:-1] ** 2); meal += list(-d[d < 0]); creep += list(d[d > 0])
        if l["death"] in ("wall", "self"): crash.append(10 * (1 - h[-1] ** 2)); c += 1
    n.append(c); steps.append(len(R))
q = lambda x: "median %.2f, middle 90%%: %.2f to %.2f" % (np.median(x), *np.percentile(x, [5, 95]))
print("crash:", q(crash)); print("meal: ", q(meal)); print("ordinary step:", q(creep))
print("share of meals that rank below the median crash: %.1f%%" % (100 * np.mean(np.array(meal) < np.median(crash))))
print("crashes per Bob in 40 lives: median %d; steps per Bob: median %d (memory: 5,000 moments)" % (np.median(n), np.median(steps)))
