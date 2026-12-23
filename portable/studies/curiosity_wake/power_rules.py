"""How often would a version that changes NOTHING fail the draft's "it costs little" rules, by bad luck alone? Resampled from saved
runs: TODAY's and the new version's Bobs are drawn separately from the same saved Bobs (no help from pairing: once the choices
differ, two lives with one seed go their own ways). Also with a true loss added."""
import glob, json
import numpy as np
g = np.random.default_rng(0)
S = [json.load(open(f))["lives"] for f in sorted(glob.glob("D:/mindlab/portable/output/button_random/same_*.json"))]
surv = {w: np.array([np.mean([x["survived"] for x in L[a:5]]) for L in S]) for w, a in (("lives 3-5", 2), ("lives 2-5", 1))}
meal = np.array([1000 * sum(x["meals"] for x in L[2:5]) / sum(x["steps"] for x in L[2:5]) for L in S])
snake = []
for f in sorted(glob.glob("D:/mindlab/portable/output/candidate_b_val/snake/candidate_seed_*.json")):
    L = json.load(open(f))["lives"]
    if len(L) >= 40: snake.append(np.mean([x["apples"] for x in L[20:40]]))
snake = np.array(snake)
print(f"saved Bobs: same jobs {len(S)}, survival lives 3-5 {surv['lives 3-5'].mean():.3f} (sd over Bobs {surv['lives 3-5'].std(ddof=1):.3f}), meals {meal.mean():.1f} (sd {meal.std(ddof=1):.1f}); Snake {len(snake)}, apples {snake.mean():.2f} (sd {snake.std(ddof=1):.2f})")


def passes(x, n, limit, loss=0.0, relative=False, M=1500, B=600):
    ok = 0
    for _ in range(M):
        a, b = x[g.integers(0, len(x), n)], x[g.integers(0, len(x), n)] * (1 - loss if relative else 1) - (0 if relative else loss)
        i = g.integers(0, n, (B, n)); m = (b - a)[i].mean(1) / (a[i].mean(1) if relative else 1)
        ok += np.percentile(m, 2.5) > limit
    return ok / M


for n in (48, 96):
    for w in surv:
        print(f"same jobs, survival {w}, {n} Bobs:", "; ".join(f"limit -{l:.0%}: no loss passes {passes(surv[w], n, -l):.0%}, true loss 5 points {passes(surv[w], n, -l, 0.05):.0%}, 10 points {passes(surv[w], n, -l, 0.10):.0%}" for l in (0.05, 0.10)))
    print(f"same jobs, meals, {n} Bobs:", "; ".join(f"limit -{l:.0%}: " + ", ".join(f"true loss {t:.0%} passes {passes(meal, n, -l, t, True):.0%}" for t in (0, .05, .10, .15)) for l in (0.15, 0.20)))
for n in (144,):
    print(f"Snake, apples, {n} Bobs: limit -25%: " + ", ".join(f"true loss {t:.0%} passes {passes(snake, n, -.25, t, True):.0%}" for t in (0, .05, .10, .25)))
