"""V2-33 blind recompute (written from questions.md + amendment.md only).

Reads only output/test/*.json. Prints the data checks, the primary, the five paired
contrasts and the map manipulation checks.

Bootstrap: for each quantity a fresh numpy.random.default_rng(0) draws a 10,000 x 16
index matrix with integers(0, 16, (10000, 16)); the per-brain values are ordered by
seed 1..16; the interval is the 2.5th and 97.5th percentiles (numpy default linear
interpolation) of the resampled means (amendment A3).
"""
import json
import os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TEST = os.path.join(HERE, "output", "test")
SEEDS = list(range(1, 17))
CS_ARMS = ["EYE", "EYENEAR", "EYECLEAR", "OLD", "EYE_BLIND", "OLD_BLIND"]
FINAL_ARMS = ["EYE", "EYENEAR", "EYECLEAR"]
FRESH_LANDS = list(range(910001, 910051))
TEST_LANDS = list(range(900001, 900051))


def load(name, seed):
    with open(os.path.join(TEST, f"{name}_{seed}.json")) as f:
        return json.load(f)


# ---------------- data checks ----------------
expected = [f"{a}_CS" for a in CS_ARMS] + [f"{a}_final" for a in FINAL_ARMS]
data = {}
problems = []
present = 0
for nm in expected:
    for s in SEEDS:
        p = os.path.join(TEST, f"{nm}_{s}.json")
        if not os.path.exists(p):
            problems.append(f"missing {nm}_{s}.json")
            continue
        present += 1
        data[(nm, s)] = load(nm, s)

all_files = sorted(f for f in os.listdir(TEST) if f.endswith(".json"))
print("=== Data checks ===")
print(f"expected files: {len(expected) * len(SEEDS)}; present: {present}; json files in folder: {len(all_files)}")

ref_fresh = None
ref_test = None
machines = {}
for (nm, s), d in sorted(data.items()):
    nf, nt = len(d["fresh"]), len(d["test"])
    if nf != 50 or nt != 50:
        problems.append(f"{nm}_{s}: fresh {nf}, test {nt}")
    lf = [L["land"] for L in d["fresh"]]
    lt = [L["land"] for L in d["test"]]
    if ref_fresh is None:
        ref_fresh, ref_test = lf, lt
    if lf != ref_fresh:
        problems.append(f"{nm}_{s}: fresh land list differs")
    if lt != ref_test:
        problems.append(f"{nm}_{s}: test land list differs")
    for L in d["fresh"] + d["test"]:
        if L["survived"] not in (0, 1):
            problems.append(f"{nm}_{s}: survived = {L['survived']!r}")
    if d.get("seed") != s:
        problems.append(f"{nm}_{s}: seed field = {d.get('seed')}")
    if d.get("name") != nm:
        problems.append(f"{nm}_{s}: name field = {d.get('name')}")
    machines.setdefault(nm, {})[s] = d.get("machine")

print(f"fresh land list = 910001..910050 in order: {ref_fresh == FRESH_LANDS}")
print(f"test land list  = 900001..900050 in order: {ref_test == TEST_LANDS}")
print(f"problems found: {len(problems)}")
for p in problems[:50]:
    print("  ", p)
print("eye field per CS arm (seed 1):",
      {a: data[(f"{a}_CS", 1)].get("eye") for a in CS_ARMS})
print("machines per arm (seed: host):")
for nm in sorted(machines):
    print(f"  {nm}: " + ", ".join(f"{s}:{machines[nm][s]}" for s in SEEDS))


# ---------------- helpers ----------------
def per_brain(nm, field, part="fresh"):
    return np.array([np.mean([float(L[field]) for L in data[(nm, s)][part]]) for s in SEEDS])


def boot(vals):
    rng = np.random.default_rng(0)
    idx = rng.integers(0, 16, (10000, 16))
    means = vals[idx].mean(axis=1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    return float(vals.mean()), float(lo), float(hi)


# ---------------- primary ----------------
print()
print("=== Primary: EYE_CS fresh-land survival ===")
eye = per_brain("EYE_CS", "survived")
print("per-brain (seeds 1..16):", " ".join(f"{v:.2f}" for v in eye))
m, lo, hi = boot(eye)
print(f"mean {m:.3f}  95% CI [{lo:.3f}, {hi:.3f}]")
if lo >= 0.80:
    verdict = "ADOPTED (lower bound >= 0.80)"
elif m >= 0.50:
    verdict = "ADOPTED, WEAKER (mean >= 0.50, lower bound < 0.80)"
else:
    verdict = "NOT YET (mean < 0.50)"
print("verdict:", verdict)

# ---------------- survival per arm ----------------
print()
print("=== Fresh-land survival per CS arm (mean over brains, 95% CI) ===")
surv = {}
for a in CS_ARMS:
    v = per_brain(f"{a}_CS", "survived")
    surv[a] = v
    m, lo, hi = boot(v)
    print(f"{a:10s} mean {m:.3f}  [{lo:.3f}, {hi:.3f}]   per-brain: " + " ".join(f"{x:.2f}" for x in v))

# ---------------- paired contrasts ----------------
print()
print("=== Paired contrasts (fresh lands, by seed) ===")
contrasts = [("EYE", "OLD"), ("EYE", "EYENEAR"), ("EYECLEAR", "EYE"),
             ("EYE", "EYE_BLIND"), ("OLD", "OLD_BLIND")]
for a, b in contrasts:
    diff = surv[a] - surv[b]
    m, lo, hi = boot(diff)
    print(f"{a} - {b}: mean {m:.3f}  95% CI [{lo:.3f}, {hi:.3f}]")

# ---------------- manipulation checks ----------------
print()
print("=== Map manipulation checks (fresh lands; mean over brains of per-brain mean) ===")
for a in ["EYE", "EYENEAR", "EYECLEAR", "OLD", "EYE_BLIND"]:
    seen = per_brain(f"{a}_CS", "map_seen")
    right = per_brain(f"{a}_CS", "map_right")
    ghost = per_brain(f"{a}_CS", "map_ghost_food")
    print(f"{a:10s} map_seen {seen.mean():.3f}  map_right {right.mean():.3f}  "
          f"(right/seen {right.mean() / seen.mean():.3f})  map_ghost_food {ghost.mean():.3f}")

# ---------------- extra (not requested): test lands, final copies ----------------
print()
print("=== Extra: test-land survival (CS) and final copies (fresh / test) ===")
for a in CS_ARMS:
    v = per_brain(f"{a}_CS", "survived", "test")
    print(f"{a}_CS test lands: mean {v.mean():.3f}")
for a in FINAL_ARMS:
    vf = per_brain(f"{a}_final", "survived", "fresh")
    vt = per_brain(f"{a}_final", "survived", "test")
    print(f"{a}_final: fresh {vf.mean():.3f}  test {vt.mean():.3f}")
