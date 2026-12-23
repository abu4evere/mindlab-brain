"""Read-only, saved 3D Snake study (48 seeds): does the wall danger learned in flat Snake come along into the 3D body?"""
import json
from pathlib import Path
import numpy as np
F = sorted(Path("D:/mindlab/portable/output/snake3d_main").glob("seed_*.json")); X = [json.loads(p.read_text()) for p in F]
r = np.random.default_rng(0); ix = r.integers(0, len(X), (10000, len(X)))
print(len(X), "seeds; crashes per 1,000 steps (both boards together)")
for kind in ("wall", "self"):
    for lo, hi in ((0, 5), (0, 20), (0, 40), (80, 120)):
        c, s = {}, {}
        for arm in ("snake", "buttons", "fresh"):
            L = [[l for b in ("cross_layer", "same_layer") for l in d[b][arm][lo:hi]] for d in X]
            c[arm] = np.array([sum(l["death_reason"] == kind for l in x) for x in L]); s[arm] = np.array([sum(l["steps"] for l in x) for x in L])
        q = {a: 1000 * c[a].sum() / s[a].sum() for a in c}
        def ci(a, b):
            d = 1000 * (c[a][ix].sum(1) / s[a][ix].sum(1) - c[b][ix].sum(1) / s[b][ix].sum(1)); return f"{q[a]-q[b]:+.1f} [{np.percentile(d,2.5):+.1f}, {np.percentile(d,97.5):+.1f}]"
        print(f"  {kind} lives {lo+1:3}-{hi:3}: flat-Snake Bob {q['snake']:.1f}, Button Bob {q['buttons']:.1f}, newborn {q['fresh']:.1f} | Snake - newborn {ci('snake','fresh')} | Snake - Button {ci('snake','buttons')}")
