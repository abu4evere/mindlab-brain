"""Read-only, on the replayed saved runs of today's Bob (STALE-300, 144 Bobs).
1. At a crash with a safe move left: had the new curiosity changed his choice?   2. How small a loss could a test with N Bobs see?"""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, "D:/mindlab")
from portable.worlds.snake import SnakeWorld, _DIRS
D = Path("D:/mindlab/portable/output/curiosity_wake_test")
def kinds(w):
    out = []
    for a in range(3):
        h = (w.heading + (-1, 0, 1)[a]) % 4; r, c = w.snake[0][0] + _DIRS[h][0], w.snake[0][1] + _DIRS[h][1]
        out.append("wall" if not (0 <= r < w.size and 0 <= c < w.size) else "self" if (r, c) in (w.snake if (r, c) in w.apples else w.snake[:-1]) else "safe")
    return out
N = 144; ch, hit = np.zeros((N, 40)), np.zeros((N, 40)); tot = np.zeros(2); pushed = np.zeros(2); saved = np.zeros(2)
for i in range(N):
    z = np.load(D / f"snake_stale300_{1000+i}.npz"); key = [k for k in z.files if k != "info"][0]; R = z[key]
    for k in range(40):
        w = SnakeWorld(size=10, n_apples=2, life=600); w.reset((1000 + i) * 100 + k)
        for a, t in R[R[:, 0] == k][:, 3:5].astype(int):
            q = kinds(w)
            if "safe" in q and ("wall" in q or "self" in q):
                ch[i, k] += 1
                if q[a] != "safe":
                    hit[i, k] += 1; j = int(k >= 20); tot[j] += 1; pushed[j] += t != a; saved[j] += t != a and q[t] == "safe"
            w.step(int(a))
for j, n in enumerate(("lives 1-20", "lives 21-40")):
    print(f"{n}: {tot[j]:.0f} crashes with a safe move left; the old pull would have chosen another move in {100*pushed[j]/tot[j]:.1f}%, a safe one in {100*saved[j]/tot[j]:.1f}%")
rate = lambda h, c: 1000 * h.sum(-1) / c.sum(-1)
new = 1000 * hit[:, :3].sum() / ch[:, :3].sum(); old = 1000 * hit[:, 30:].sum() / ch[:, 30:].sum()
print(f"all crashes per 1,000 chances: lives 1-3 {new:.0f}, lives 31-40 {old:.0f}; so practice removed {new-old:.0f}")
r = np.random.default_rng(0)
O, E = np.arange(20, 40, 2), np.arange(21, 40, 2)   # odd against even lives of the same Bob: no true difference, the same practice
for n in (48, 96, 144):
    ix = r.integers(0, N, (4000, n)); f = lambda L: 1000 * hit[:, L].sum(1)[ix].sum(1) / ch[:, L].sum(1)[ix].sum(1)
    sd = np.std(f(O) - f(E)); print(f"{n} Bobs, 10 test lives each: chance spread (SD) of the difference {sd:.1f} per 1,000 = {100*sd/(new-old):.1f}% of what practice removed")
