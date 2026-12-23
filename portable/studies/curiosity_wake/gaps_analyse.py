"""Reads gaps.py's reruns. For each T and two clocks (own steps; visits to this situation), replays the choices as if STALE's pull
had been there: a "test" is a step where it would have changed the choice (the tested button's clock then restarts). Open loop:
he does not learn from these pretend tests. SAME jobs: the share of steps that would be tests (cost). NEW jobs: in lives he lost,
how many tests before he died, and how many of them on the feeder or its switch."""
import glob, sys
import numpy as np
from portable_path import ButtonWorld, life_seed
NEVER = 10**6


def replay(R, T, clock, cap=1.0):
    step, visits, last, out = 0, {}, {}, []
    for k, t, r, a, h, mf, *x in R:
        r, a = int(r), int(a); s, pull = np.array(x[:5]), np.array(x[5:10]); visits[r] = visits.get(r, 0) + 1
        now = step if clock == "steps" else visits[r]
        n = np.array([now - last.get((r, b), -NEVER) for b in range(5)])
        score = s + np.maximum(pull, mf * np.sqrt(np.minimum(1, n / T)))
        c = int(np.argmax(score)); test = score[c] > score[a] + 1e-9
        out.append((k, t, a, c if test else -1, h)); last[(r, c if test else a)] = now; step += 1
    return out


def gap(R):
    s = R[:, 6:11] + R[:, 11:16]; a = R[:, 3].astype(int); o = np.sort(s, 1); return o[:, -1] - o[:, -2]


same = [np.load(f)["R"] for f in sorted(glob.glob("D:/mindlab/portable/output/curiosity_wake/gaps_same_*.npz"))]
new = [(int(f[-7:-4]), np.load(f)) for f in sorted(glob.glob("D:/mindlab/portable/output/curiosity_wake/gaps_new_*.npz"))]
g = np.concatenate([gap(R[R[:, 1] > 1500]) for R in same]); print("same jobs, settled: gap best - second best, 10/50/90%:", np.round(np.percentile(g, [10, 50, 90]), 2))
G = [];
for s, d in new:
    for k, (steps, ok) in enumerate(d["lives"]):
        if k and not ok: R = d["R"][d["R"][:, 0] == k][-150:]; G.append(gap(R))
print(f"new jobs, last 150 steps of {len(G)} lost lives: gap 10/50/90%:", np.round(np.percentile(np.concatenate(G), [10, 50, 90]), 2), "| median per life:", np.round([np.median(x) for x in G], 2))
for clock in ("steps", "visits"):
    for T in (300, 1000, 3000, 10000, 30000):
        cost = [np.mean([o[3] >= 0 for o in replay(R, T, clock) if o[1] > 1500]) for R in same]
        tests, useful, dead = [], [], 0
        for s, d in new:
            out = replay(d["R"], T, clock)
            for k, (steps, ok) in enumerate(d["lives"]):
                if not k or ok: continue
                w = ButtonWorld(); w.reset(life_seed(s, k)); f = w.roles.index("feeder"); good = {f} | {b for b in range(5) if w.roles[b] == "switch" and w.lamp_of[b] == w.enabling_lamp}
                L = [o for o in out if o[0] == k and o[1] <= steps - 30][-180:]; q = [o[3] for o in L if o[3] >= 0]
                tests.append(len(q)); useful.append(sum(b in good for b in q))
        print(f"clock {clock:6s} T {T:5d}: settled same-job steps that are tests {np.mean(cost):.1%} | lost lives, 210-30 steps before death: tests {np.median(tests):.0f} (min {min(tests)}), on the feeder or its switch {np.median(useful):.0f} (none in {sum(u == 0 for u in useful)} of {len(useful)})")
