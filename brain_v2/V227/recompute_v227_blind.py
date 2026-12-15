"""V2-27 blind recompute, written only from recompute_prompt.md and the raw files.
Not derived from analyse_v227.py (never opened)."""
import json
import numpy as np

BASE = "D:/mindlab/brain_v2/V227/output/test"
ARMS = ["TODAY", "HURT", "ADAPT", "NOHARM"]
SEEDS = list(range(1, 17))
MEASURES = ["bites_per_1000", "trap_per_1000", "meals_per_1000", "survived",
            "reflex_share", "avoided_after_first_bite", "home"]


def per_seed(arm, seed):
    d = json.load(open(f"{BASE}/{arm}_{seed}.json"))
    assert d.get("arm", arm) == arm and int(d.get("seed", seed)) == seed
    lives = d["lives"]
    n = len(lives)
    out = {"n_lives": n, "machine": d.get("machine")}
    for k in ["bites_per_1000", "trap_per_1000", "meals_per_1000", "survived"]:
        out[k] = float(np.mean([float(l[k]) for l in lives]))
    sb = sum(l["bites"] for l in lives)
    sr = sum(l["reflex_bites"] for l in lives)
    se = sum(l["enc_after"] for l in lives)
    sa = sum(l["avoid_after"] for l in lives)
    out["reflex_share"] = sr / sb if sb > 0 else float("nan")
    out["avoided_after_first_bite"] = sa / se if se > 0 else float("nan")
    out["home"] = float(d["home_survival"])
    return out


data = {a: [per_seed(a, s) for s in SEEDS] for a in ARMS}
for a in ARMS:
    ns = [r["n_lives"] for r in data[a]]
    print(f"{a}: seeds={len(ns)}, lives per seed min={min(ns)} max={max(ns)}, "
          f"machines={sorted(set(str(r['machine']) for r in data[a]))}")


def vec(arm, m):
    return np.array([r[m] for r in data[arm]], dtype=float)


rng = np.random.default_rng(0)
IDX = rng.integers(0, 16, size=(10000, 16))


def contrast(a, b, m):
    diff = vec(a, m) - vec(b, m)
    boots = diff[IDX].mean(axis=1)
    lo, hi = np.percentile(boots, [2.5, 97.5])
    p = float(np.mean(boots >= 0))
    return float(diff.mean()), float(lo), float(hi), p


print()
print("PRIMARY (paired by seed, 16 seeds x 50 lives; bootstrap 10,000, default_rng(0))")
prim = {}
for m in ["bites_per_1000", "trap_per_1000"]:
    d, lo, hi, p = contrast("HURT", "TODAY", m)
    prim[m] = p
    print(f"  HURT - TODAY {m}: mean {d:.6f}  95% CI [{lo:.6f}, {hi:.6f}]  p(>=0) = {p:.4f}")
ps = sorted(prim.values())
both = ps[0] <= 0.025 and ps[1] <= 0.05
print(f"  smaller p = {ps[0]:.4f} (<= 0.025? {ps[0] <= 0.025}); larger p = {ps[1]:.4f} "
      f"(<= 0.05? {ps[1] <= 0.05})  -> BOTH PASS: {both}")

print()
print("SECONDARIES")
for m in ["bites_per_1000", "trap_per_1000"]:
    d, lo, hi, p = contrast("ADAPT", "HURT", m)
    print(f"  ADAPT - HURT {m}: mean {d:.6f}  95% CI [{lo:.6f}, {hi:.6f}]  p(>=0) = {p:.4f}")
d, lo, hi, p = contrast("HURT", "TODAY", "home")
print(f"  HURT - TODAY home survival: mean {d:.6f}  95% CI [{lo:.6f}, {hi:.6f}]  "
      f"lower end > -0.03? {lo > -0.03}")

print()
print("PER-ARM MEANS over 16 seeds (each seed = mean/ratio over its 50 lives)")
print("  " + "measure".ljust(26) + "".join(a.rjust(12) for a in ARMS))
for m in MEASURES:
    row = []
    for a in ARMS:
        v = vec(a, m)
        nn = int(np.sum(~np.isnan(v)))
        row.append(f"{np.nanmean(v):.4f}" + ("" if nn == 16 else f"(n={nn})"))
    print("  " + m.ljust(26) + "".join(s.rjust(12) for s in row))

print()
print("PER-SEED VALUES (for checking)")
for m in MEASURES:
    for a in ARMS:
        print(f"  {m} {a}: " + " ".join(f"{x:.4f}" for x in vec(a, m)))
