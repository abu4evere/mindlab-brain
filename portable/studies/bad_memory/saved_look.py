"""Read-only look at saved Snake runs (curiosity_wake test, STALE-300 = today's Bob, and the rule before it). Nothing is run.
1. What ends his lives, early and late.  2. After how many steps without a crash does the next one come: does danger fade in a good time?"""
import json
from pathlib import Path
import numpy as np
D = Path("D:/mindlab/portable/output/curiosity_wake_test")
for arm in ("stale300", "today", "random"):
    L = [json.loads(str(np.load(p)["info"]))["lives"] for p in sorted(D.glob(f"snake_{arm}_*.npz"))]
    print(f"\n{arm}: {len(L)} Bobs, {len(L[0])} lives each")
    for lo, hi in ((0, 5), (5, 20), (20, 40)):
        x = [l for b in L for l in b[lo:hi]]
        n, st = len(x), sum(l["steps"] for l in x)
        c = {d: sum(l["death"] == d for l in x) for d in ("wall", "self", "starved", "survived")}
        print(f"  lives {lo+1:2}-{hi:2}: " + ", ".join(f"{d} {100*v/n:4.1f}%" for d, v in c.items())
              + f" | per 1,000 steps: wall {1000*c['wall']/st:.2f}, self {1000*c['self']/st:.2f} | apples {np.mean([l['apples'] for l in x]):.1f}, steps {st/n:.0f}")
    if arm == "random":
        continue
    # wall crash risk per step in lives 11-40 by time since the last wall crash; within-Bob: each Bob's own rate is the expectation
    edges = [0, 250, 500, 1000, 2000, 4000, 10**9]
    obs, exp, stp = np.zeros(6), np.zeros(6), np.zeros(6)
    per = []
    for b in L:
        s, o, since = np.zeros(6), np.zeros(6), None
        for k, l in enumerate(b):
            if since is not None and k >= 10:
                for i in range(6):
                    s[i] += max(0, min(since + l["steps"], edges[i + 1]) - max(since, edges[i]))
                if l["death"] == "wall":
                    o[np.searchsorted(edges, since + l["steps"], side="left") - 1] += 1
            since = 0 if l["death"] == "wall" else (None if since is None else since + l["steps"])
        if o.sum():
            e = s * o.sum() / s.sum(); obs += o; exp += e; stp += s; per.append((o, e))
    r = np.random.default_rng(0); O, E = (np.array([p[j] for p in per]) for j in (0, 1))
    ix = r.integers(0, len(per), (4000, len(per))); B = O[ix].sum(1) / np.maximum(E[ix].sum(1), 1e-9)
    print("  steps since his last wall crash -> crashes compared with the same Bob's own average (1 = no change)")
    for i in range(6):
        if exp[i] > 0:
            a, z = np.percentile(B[:, i], [2.5, 97.5])
            print(f"    {edges[i]:5}-{edges[i+1] if i < 5 else 'more':>5}: {obs[i]:4.0f} crashes, {stp[i]:7.0f} steps, ratio {obs[i]/exp[i]:.2f} [{a:.2f}, {z:.2f}]")
