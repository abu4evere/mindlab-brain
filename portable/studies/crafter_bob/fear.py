"""Does he already expect something bad when his health is low or a zombie is beside him? One practice Bob; his own scorer is asked at every step (read only).   python fear.py 1900 seconds arm"""
import sys, time
import numpy as np
import live as L
import crafter_body as B
from portable.body import check_obs
seed, limit, arm = int(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
if arm.startswith("told "):
    import repair  # noqa: F401
    ag = L.N.born(arm, seed)
else:
    ag = L.born(arm, seed)
ACT, FACE = [], []
w, which, t, R, k = B.CrafterBody(), np.random.default_rng([seed, 88]), time.time(), [], 0
ag.attach(w)
b = ag._bundles[ag._attached_id]
Z = [16 * q + B.AT["zombie"] for q in range(8)]
while time.time() - t < limit:
    o, first = check_obs(w.reset((int(which.integers(400)), int(which.integers(2 ** 31)))), w), len(R)
    while not o.done and time.time() - t < limit:
        a = ag.act(o)
        v = float(np.ravel(b.value.v(ag.z))[0])
        ACT.append(a)
        FACE.append(type(w.env._world[(int(w.p.pos[0] + w.p.facing[0]), int(w.p.pos[1] + w.p.facing[1]))][1]).__name__ == 'Zombie')
        R.append([v, w.p.inventory["health"], o.senses[Z].max(), *o.needs, 0])
        x = check_obs(w.step(a), w)
        ag.learn(o, a, x)
        o = x
    if o.done:
        for i in range(first, len(R)):
            R[i][-1] = len(R) - i
R = np.array(R)
q = R[len(R) // 2:]
q = q[q[:, -1] > 0]
print(f"{arm}, Bob {seed}: {len(R)} steps, {(R[:, -1] == 1).sum()} deaths; second half looked at")
print("what he expects from here on, by health:   ", {f"{a}-{b_}": (round(float(q[(q[:, 1] >= a) & (q[:, 1] <= b_), 0].mean()), 2), int(((q[:, 1] >= a) & (q[:, 1] <= b_)).sum())) for a, b_ in ((1, 3), (4, 6), (7, 9))})
print("by zombie:  ", {n: (round(float(q[m, 0].mean()), 2), int(m.sum())) for n, m in (("beside him", q[:, 2] == 1), ("in sight", (q[:, 2] > 0) & (q[:, 2] < 1)), ("none in sight", q[:, 2] == 0))})
print("by steps left to live: ", {f"{a}-{b_}": round(float(q[(q[:, -1] >= a) & (q[:, -1] <= b_), 0].mean()), 2) for a, b_ in ((1, 5), (6, 20), (21, 60), (61, 1000))})
A, F, n = np.array(ACT)[len(R) // 2:], np.array(FACE)[len(R) // 2:], R[len(R) // 2:, 2]
kind = lambda m: {"walks": round(100 * np.isin(A[m], (1, 2, 3, 4)).mean()), "hits or takes": round(100 * (A[m] == 5).mean()), "sleeps or waits": round(100 * np.isin(A[m], (0, 6)).mean()), "builds or makes": round(100 * (A[m] > 6).mean())}
print("moves in % (by dice 24, 6, 12, 59): zombie beside him", kind(n == 1), " no zombie", kind(n == 0), f" he looks at the zombie ({F.sum()} steps)", kind(F))
X = np.c_[np.ones(len(q)), q[:, 1] / 9, q[:, 2] == 1, q[:, 3:6]]
c = np.linalg.lstsq(X, q[:, 0], rcond=None)[0]
print("the same with equal needs: full health instead of none", round(c[1], 2), " zombie beside him", round(c[2], 2), " spread of what he expects", round(q[:, 0].std(), 2), " one death costs about", 10 * 3 * (1 - .2 ** 2))
