"""Read-only: replays the SAVED moves of today's Bob (STALE-300) through the Snake world (no brain runs) and asks, for every crash into a
wall or into himself: was there a safe move left on that step?  And how did his risk per chance change with practice?
A "chance" = a step on which at least one of the three moves would crash that way while at least one other move is safe."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, "D:/mindlab")
from portable.worlds.snake import SnakeWorld, _DIRS
D = Path("D:/mindlab/portable/output/curiosity_wake_test")
seeds = range(1000, 1144)
BIN = ((0, 5), (5, 10), (10, 20), (20, 30), (30, 40))
def kinds(w):
    out = []
    for a in range(3):
        h = (w.heading + (-1, 0, 1)[a]) % 4; r, c = w.snake[0][0] + _DIRS[h][0], w.snake[0][1] + _DIRS[h][1]
        if not (0 <= r < w.size and 0 <= c < w.size): out.append("wall"); continue
        body = w.snake if (r, c) in w.apples else w.snake[:-1]
        out.append("self" if (r, c) in body else "safe")
    return out
ch = {k: np.zeros((len(seeds), 5)) for k in ("wall", "self")}; hit = {k: np.zeros((len(seeds), 5)) for k in ch}; trapped = {k: np.zeros((len(seeds), 5)) for k in ch}
length, prior, secs, bad = [], [], [], 0
for i, s in enumerate(seeds):
    z = np.load(D / f"snake_stale300_{s}.npz"); info = json.loads(str(z["info"])); key = [k for k in z.files if k != "info"][0]; R = z[key]; secs.append(info["seconds"])
    acts, life = R[:, 3].astype(int), R[:, 0].astype(int); nself = 0
    for k, l in enumerate(info["lives"]):
        w = SnakeWorld(size=10, n_apples=2, life=600); w.reset(s * 100 + k); b = next(j for j, (x, y) in enumerate(BIN) if x <= k < y)
        for a in acts[life == k]:
            q = kinds(w); safe = "safe" in q
            for d in ("wall", "self"):
                if d in q and safe:
                    ch[d][i, b] += 1; hit[d][i, b] += q[a] == d
                elif q[a] == d: trapped[d][i, b] += 1
            n = len(w.snake); w.step(int(a))
        bad += (w.death_reason != l["death"]) or (w.apples_eaten != l["apples"])
        if w.death_reason == "self":
            length.append(n); prior.append(nself); nself += 1
print("lives that do not match the saved record:", bad, "| seconds per Bob (40 lives), median", np.median(secs))
rng = np.random.default_rng(0); ix = rng.integers(0, len(seeds), (4000, len(seeds)))
for d in ("wall", "self"):
    print(f"\n{d}: crashes per 1,000 chances (a safe move existed), and the share of {d} crashes with no safe move at all")
    for j, (x, y) in enumerate(BIN):
        r = 1000 * hit[d][ix, j].sum(1) / ch[d][ix, j].sum(1); t = trapped[d][:, j].sum()
        print(f"  lives {x+1:2}-{y:2}: {1000*hit[d][:, j].sum()/ch[d][:, j].sum():6.1f} [{np.percentile(r, 2.5):.1f}, {np.percentile(r, 97.5):.1f}]  chances per Bob {ch[d][:, j].mean():6.0f}  no way out {100*t/(t+hit[d][:, j].sum()):.0f}%")
print("\nlength when he bites himself: median", np.median(length), "| body crashes per Bob in 40 lives:", len(length) / len(seeds))
