"""Asked AFTER the result was seen (25 Dec 2026, 15:25), so nothing here decides anything. Raw files only.
  1. The ten lives at home, life by life: does NEW stay ahead of TODAY?   2. How uneven is the gain?   3. The whole life in apples."""
import json
from pathlib import Path
import numpy as np

OUT = Path(__file__).resolve().parents[2] / "output" / "forgetting_cure"
S, ARMS = range(3000, 3960), ("today", "new", "big", "small", "own")
A = {a: np.zeros((960, 5, 40)) for a in ARMS}                      # apples: Bob, part, life
for a in ARMS:
    for i, s in enumerate(S):
        with np.load(OUT / f"{a}_{s}.npz") as f:
            for part, k, n, end, apples in f["lives"].tolist():
                if part != 2:
                    A[a][i, part, k] = apples
D = np.random.default_rng(1).integers(0, 960, (10_000, 960))


def ci(x):
    b = x[D].mean(1)
    return f"{x.mean():+.2f} [{np.quantile(b, .025):+.2f}, {np.quantile(b, .975):+.2f}]"


home = {a: A[a][:, 4, :10] for a in ARMS}
print("1. AT HOME, apples per life, life 1 to 10")
for a in ARMS:
    print(f"   {a:6s}", " ".join(f"{x:5.2f}" for x in home[a].mean(0)))
for a in ("new", "big"):
    print(f"   {a} minus today, life by life:", " | ".join(ci(home[a][:, k] - home["today"][:, k]) for k in range(10)))
    for name, q in (("lives 1-3", slice(0, 3)), ("lives 4-7", slice(3, 7)), ("lives 8-10", slice(7, 10)), ("all ten", slice(0, 10))):
        print(f"   {a} minus today, {name}:", ci(home[a][:, q].mean(1) - home["today"][:, q].mean(1)))
school, after = {a: A[a][:, 1, 2:22].mean(1) for a in ARMS}, {a: A[a][:, 3, 2:22].mean(1) for a in ARMS}
print("2. HOW UNEVEN, exam after the trip")
for a in ("new", "big"):
    d = after[a] - after["today"]
    print(f"   {a} minus today: better {np.mean(d > 0):.0%}, the same {np.mean(d == 0):.0%}, worse {np.mean(d < 0):.0%} of the Bobs; median {np.median(d):+.2f}; first 480 {ci(d[np.r_[0:480, 0:480]])}, last 480 {ci(d[np.r_[480:960, 480:960]])}")
d = after["new"] - after["big"]
print(f"   new minus big: better {np.mean(d > 0):.0%}, the same {np.mean(d == 0):.0%}, worse {np.mean(d < 0):.0%}; median {np.median(d):+.2f}")
print("   Bobs who lost everything (under 0.5 apples a life after the trip):", {a: f"{np.mean(after[a] < .5):.0%}" for a in ARMS})
print("   does the gain come from the bad learners? new minus today, by quarter of today's own school exam:", [f"{(after['new'] - after['today'])[q].mean():+.2f}" for q in np.array_split(np.argsort(school["today"]), 4)])
print("3. POINTS LOST BY THE TRIP, apples per life:", {a: ci(after[a] - school[a]) for a in ARMS})
