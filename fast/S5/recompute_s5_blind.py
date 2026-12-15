"""S5 blind recompute (written without seeing analyse_s5.py, analysis.json or findings.md).
Follows recompute_prompt.md: per-seed survival = mean of "survived" over a file's lives;
paired C++ - Python difference by seed; 95% percentile bootstrap over 16 seeds
(10,000 resamples, numpy default_rng(0), rng.integers(0, 16, size=(10000, 16)))."""
import json
import numpy as np

OUT = "D:/mindlab/fast/S5/output"
SEEDS = list(range(1, 17))
ENGS = ["C", "PY"]


def load(prefix, eng, seed):
    with open(f"{OUT}/{prefix}_{eng}_{seed}.json") as f:
        lives = json.load(f)
    vals = [float(l["survived"]) for l in lives]
    assert all(v in (0.0, 1.0) for v in vals), "survived not 0/1"
    return float(np.mean(vals)), len(vals)


def run(prefix, label):
    print(f"=== {label} ({prefix}_ENG_SEED.json) ===")
    surv = {e: [] for e in ENGS}
    ns = {e: [] for e in ENGS}
    for s in SEEDS:
        for e in ENGS:
            m, n = load(prefix, e, s)
            surv[e].append(m)
            ns[e].append(n)
    print("seed  C_surv  PY_surv  diff(C-PY)  n_C  n_PY")
    for i, s in enumerate(SEEDS):
        print(f"{s:4d}  {surv['C'][i]:.4f}  {surv['PY'][i]:.4f}  {surv['C'][i]-surv['PY'][i]:+.4f}  "
              f"{ns['C'][i]:3d}  {ns['PY'][i]:3d}")
    C = np.array(surv["C"]); P = np.array(surv["PY"])
    d = C - P
    rng = np.random.default_rng(0)
    idx = rng.integers(0, 16, size=(10000, 16))
    boot = d[idx].mean(axis=1)
    lo, hi = np.percentile(boot, [2.5, 97.5])
    print(f"lives per file: C {sorted(set(ns['C']))}, PY {sorted(set(ns['PY']))}; seeds = {len(SEEDS)}")
    print(f"mean survival C++ (C)   = {C.mean():.4f}  (16 seeds, total lives {sum(ns['C'])})")
    print(f"mean survival Python(PY)= {P.mean():.4f}  (16 seeds, total lives {sum(ns['PY'])})")
    print(f"pooled survival C = {sum(c*n for c,n in zip(surv['C'],ns['C']))/sum(ns['C']):.4f}, "
          f"PY = {sum(p*n for p,n in zip(surv['PY'],ns['PY']))/sum(ns['PY']):.4f}")
    print(f"paired diff C-PY mean = {d.mean():+.4f}; 95% bootstrap CI [{lo:+.4f}, {hi:+.4f}]")
    print(f"CI entirely inside +-0.03: {bool(lo > -0.03 and hi < 0.03)}")
    print()
    return d.mean(), lo, hi


if __name__ == "__main__":
    run("test_fresh", "PRIMARY: fresh land")
    run("test", "Test land")
