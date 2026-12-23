"""Read-only: walls only (the danger that is missing in both good times). Saved runs of today's Bob (STALE-300, 144 Bobs).
Crashes into a wall per 1,000 wall chances (a move into a wall and a safe move both exist), what practice removed, and the luck in a test."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, "D:/mindlab")
from portable.worlds.snake import SnakeWorld, _DIRS
D = Path("D:/mindlab/portable/output/curiosity_wake_test"); N = 144; ch, hit = np.zeros((N, 40)), np.zeros((N, 40))
for i in range(N):
    z = np.load(D / f"snake_stale300_{1000+i}.npz"); R = z[[k for k in z.files if k != "info"][0]]
    for k in range(40):
        w = SnakeWorld(size=10, n_apples=2, life=600); w.reset((1000 + i) * 100 + k)
        for a in R[R[:, 0] == k][:, 3].astype(int):
            q = []
            for m in range(3):
                h = (w.heading + (-1, 0, 1)[m]) % 4; r, c = w.snake[0][0] + _DIRS[h][0], w.snake[0][1] + _DIRS[h][1]
                q.append("wall" if not (0 <= r < 10 and 0 <= c < 10) else "self" if (r, c) in (w.snake if (r, c) in w.apples else w.snake[:-1]) else "safe")
            if "safe" in q and "wall" in q:
                ch[i, k] += 1; hit[i, k] += q[a] == "wall"
            w.step(int(a))
f = lambda s: 1000 * hit[:, s].sum() / ch[:, s].sum()
new, old = f(slice(0, 3)), f(slice(30, 40)); print(f"lives 1-3: {new:.0f}, lives 31-40: {old:.0f}, removed by practice: {new-old:.0f}; 20% of that: {.2*(new-old):.0f}")
r = np.random.default_rng(0)
def spread(A, B, n):
    ix = r.integers(0, N, (4000, n)); g = lambda L: 1000 * hit[:, L].sum(1)[ix].sum(1) / ch[:, L].sum(1)[ix].sum(1); return np.std(g(A) - g(B))
print(f"96 Bobs, luck in a difference (SD): 10 lives against 10 {spread(np.arange(20,40,2), np.arange(21,40,2), 96):.1f}, 5 lives against 5 {spread(np.arange(30,40,2), np.arange(31,40,2), 96):.1f} per 1,000")
