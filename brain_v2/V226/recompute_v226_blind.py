"""V2-26 blind recompute, written from recompute_prompt.md only (analysis script not opened)."""
import json
import numpy as np

BASE = "D:/mindlab/brain_v2/V226/output/test"
ARMS = ["ALONE", "SEE", "COPY", "NAIVE", "EXPOSED", "COPY-CH6OFF"]
SEEDS = list(range(1, 17))

data = {}   # data[arm][metric] = np.array over seeds
pop = {}    # pop[arm] = list of (seed, lives, events, machine)
for arm in ARMS:
    m = {k: [] for k in ["meals_after", "meals_present", "found_median", "found_share", "old_survival", "total"]}
    pop[arm] = []
    for s in SEEDS:
        d = json.load(open(f"{BASE}/{arm}_{s}.json"))
        ev = [e for life in d["lives"] for e in life["events"]]
        ma = np.array([e["meals_after"] for e in ev], float)
        mp = np.array([e["meals_present"] for e in ev], float)
        fnd = [e["found"] for e in ev if e["found"] is not None]
        m["meals_after"].append(ma.mean())
        m["meals_present"].append(mp.mean())
        m["total"].append((ma + mp).mean())
        m["found_median"].append(float(np.median(fnd)) if fnd else float("nan"))
        m["found_share"].append(len(fnd) / len(ev))
        m["old_survival"].append(float(d["old_survival"]))
        pop[arm].append((s, len(d["lives"]), len(ev), d.get("machine")))
    data[arm] = {k: np.array(v) for k, v in m.items()}


def boot(diff):
    rng = np.random.default_rng(0)
    idx = rng.integers(0, 16, size=(10000, 16))
    means = diff[idx].mean(axis=1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    p = float((means <= 0).mean())
    return diff.mean(), lo, hi, p


def show(name, a, b, metric):
    diff = data[a][metric] - data[b][metric]
    mean, lo, hi, p = boot(diff)
    print(f"{metric}: {a} - {b} = {mean:+.4f}  95% CI [{lo:+.4f}, {hi:+.4f}]  one-sided p = {p:.4f}  (n = 16 seeds)")
    return mean, lo, hi, p


print("=== Population ===")
for arm in ARMS:
    lv = [x[1] for x in pop[arm]]
    evn = [x[2] for x in pop[arm]]
    machines = sorted(set(str(x[3]) for x in pop[arm]))
    print(f"{arm}: 16 seeds; lives per file min {min(lv)} max {max(lv)} total {sum(lv)}; "
          f"events per file min {min(evn)} max {max(evn)} total {sum(evn)}; machines {machines}")
print()
print("Events per file:")
for arm in ARMS:
    print(f"  {arm}: " + " ".join(f"s{x[0]}:{x[2]}" for x in pop[arm]))
print()

print("=== 1. PRIMARY (meals_after) ===")
r1 = show("", "COPY", "ALONE", "meals_after")
r2 = show("", "COPY", "NAIVE", "meals_after")
ps = sorted([r1[3], r2[3]])
both = ps[0] <= 0.025 and ps[1] <= 0.05
print(f"smaller p = {ps[0]:.4f} (<= 0.025?), larger p = {ps[1]:.4f} (<= 0.05?) -> BOTH PASS: {both}")
print()

print("=== 2. Secondaries ===")
show("", "COPY", "SEE", "meals_after")
show("", "COPY", "EXPOSED", "meals_after")
show("", "COPY", "COPY-CH6OFF", "meals_after")
show("", "COPY", "ALONE", "old_survival")
print()

print("=== 3. Per-arm means over 16 seeds ===")
print(f"{'arm':<12}{'meals_after':>12}{'meals_pres':>12}{'found_share':>12}{'found_med':>11}{'old_surv':>10}{'total':>10}")
for arm in ARMS:
    d = data[arm]
    print(f"{arm:<12}{d['meals_after'].mean():>12.4f}{d['meals_present'].mean():>12.4f}"
          f"{d['found_share'].mean():>12.4f}{np.nanmean(d['found_median']):>11.3f}"
          f"{d['old_survival'].mean():>10.4f}{d['total'].mean():>10.4f}")
nan_fm = {a: int(np.isnan(data[a]['found_median']).sum()) for a in ARMS}
print(f"seeds with no found event (found_median NaN, excluded from its mean): {nan_fm}")
print()

print("=== 4. Total meals at the moved patch per event (meals_present + meals_after) ===")
for arm in ARMS:
    print(f"  {arm}: {data[arm]['total'].mean():.4f}")
show("", "COPY", "ALONE", "total")
