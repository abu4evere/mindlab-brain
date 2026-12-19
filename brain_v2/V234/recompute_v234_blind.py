"""V2-34 blind recompute (independent checker).
Written from questions.md, amendment.md and recompute_prompt.md only; reads only output/test/*.json.
"""
import json
import os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TD = os.path.join(HERE, "output", "test")
SEEDS = list(range(1, 17))
NAMES = ["CLEAN_CS", "RANDOM", "CLEAN_SHUF_CS", "EYE_CS", "OLD_CS", "BOTH_CS",
         "NOPARENT_CS", "NOREFLEX_CS", "CLEAN-HARD_CS", "BOTH-HARD_CS", "EYE_NOREFLEX_CS",
         "BOTH_NOREFLEX_CS", "NOPARENT_NOREFLEX_CS", "CLEAN_final", "BOTH_final",
         "NOPARENT_final", "NOREFLEX_final", "CLEAN-HARD_final", "BOTH-HARD_final"]

# ---------------- data checks ----------------
data = {}
missing = []
problems = []
ref_fresh = list(range(920001, 920051))
ref_test = list(range(900001, 900051))
land_lists = set()
for n in NAMES:
    for s in SEEDS:
        p = os.path.join(TD, f"{n}_{s}.json")
        if not os.path.exists(p):
            missing.append(p)
            continue
        with open(p) as f:
            d = json.load(f)
        data[(n, s)] = d
        if d.get("seed") != s:
            problems.append(f"{n}_{s}: seed field {d.get('seed')}")
        for part, ref in (("fresh", ref_fresh), ("test", ref_test)):
            L = d[part]
            if len(L) != 50:
                problems.append(f"{n}_{s}: {part} has {len(L)} lives")
            lands = [int(x["land"]) for x in L]
            land_lists.add((part, tuple(lands)))
            if lands != ref:
                problems.append(f"{n}_{s}: {part} lands differ from {ref[0]}..{ref[-1]} in order")
            for x in L:
                if x["survived"] not in (0, 1, 0.0, 1.0):
                    problems.append(f"{n}_{s}: survived={x['survived']}")

print("=== Data checks ===")
print(f"files expected {len(NAMES) * len(SEEDS)}, present {len(data)}, missing {len(missing)}")
print(f"distinct land lists: fresh {sum(1 for p, _ in land_lists if p == 'fresh')}, "
      f"test {sum(1 for p, _ in land_lists if p == 'test')}")
print(f"problems: {len(problems)}")
for p in problems[:30]:
    print("  ", p)
machines = {}
for (n, s), d in data.items():
    machines.setdefault(d.get("machine"), 0)
    machines[d.get("machine")] += 1
print("machines (files):", machines)
names_field_ok = all(d.get("name") == n for (n, s), d in data.items())
print("name field matches file name in all files:", names_field_ok)
shuf = {n: sorted(set(bool(data[(n, s)].get("shuffle")) for s in SEEDS)) for n in NAMES}
print("shuffle flag per name:", {n: v for n, v in shuf.items() if v != [False]} or "all False",
      "| CLEAN_SHUF_CS:", shuf["CLEAN_SHUF_CS"])
bodies = {n: sorted(set(json.dumps(data[(n, s)].get("body")) for s in SEEDS)) for n in NAMES}
print("body per name:", bodies)


# ---------------- per-brain measures ----------------
def per_brain(name, fn, part="fresh"):
    return np.array([fn(data[(name, s)][part]) for s in SEEDS], dtype=float)


def surv(L):
    return float(np.mean([x["survived"] for x in L]))


def never_shelter(L):
    return float(np.mean([1.0 if x["first_shelter"] == -1 else 0.0 for x in L]))


def mean_map_seen(L):
    return float(np.mean([x["map_seen"] for x in L]))


def boot(v):
    rng = np.random.default_rng(0)
    idx = rng.integers(0, 16, (10000, 16))
    means = v[idx].mean(axis=1)
    return float(v.mean()), float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


S = {n: per_brain(n, surv) for n in NAMES}


def row(label, v):
    m, lo, hi = boot(v)
    print(f"{label:<42s} mean {m:.3f}  95% [{lo:.3f}, {hi:.3f}]")
    return m, lo, hi


print()
print("=== Primary ===")
pm, plo, phi = row("CLEAN_CS fresh survival", S["CLEAN_CS"])
print("per-brain CLEAN_CS:", " ".join(f"{x:.2f}" for x in S["CLEAN_CS"]))

print()
print("=== Learning checks ===")
_, r_lo, _ = row("CLEAN - RANDOM", S["CLEAN_CS"] - S["RANDOM"])
_, s_lo, _ = row("CLEAN - CLEAN_SHUF", S["CLEAN_CS"] - S["CLEAN_SHUF_CS"])
checks_pass = (r_lo > 0) and (s_lo > 0)
print("both lower bounds > 0:", checks_pass)

print()
print("=== Verdict ===")
if not checks_pass:
    verdict = "NOT VIABLE (learning checks fail)"
elif plo >= 0.80:
    verdict = "VIABLE"
elif pm >= 0.50:
    verdict = "WEAKER BUT USED"
else:
    verdict = "NOT VIABLE"
print(f"primary mean {pm:.3f}, lower bound {plo:.3f}, learning checks pass {checks_pass} -> {verdict}")

print()
print("=== Paired contrasts (fresh survival, _CS) ===")
C = S["CLEAN_CS"]
row("CLEAN - EYE", C - S["EYE_CS"])
row("CLEAN - OLD", C - S["OLD_CS"])
row("NOREFLEX - CLEAN (parent's part)", S["NOREFLEX_CS"] - C)
row("NOPARENT - CLEAN (reflexes' part)", S["NOPARENT_CS"] - C)
row("BOTH - NOPARENT - NOREFLEX + CLEAN", S["BOTH_CS"] - S["NOPARENT_CS"] - S["NOREFLEX_CS"] + C)
row("BOTH - EYE (bundle)", S["BOTH_CS"] - S["EYE_CS"])
row("BOTH-HARD - EYE (memory alone)", S["BOTH-HARD_CS"] - S["EYE_CS"])
row("BOTH - BOTH-HARD (nursery's part)", S["BOTH_CS"] - S["BOTH-HARD_CS"])
row("CLEAN - CLEAN-HARD (nursery in CLEAN)", C - S["CLEAN-HARD_CS"])

print()
print("=== Manipulation checks (fresh lands; mean over brains) ===")
for n in ["CLEAN_CS", "EYE_CS", "BOTH_CS", "NOPARENT_CS", "NOREFLEX_CS"]:
    ns = per_brain(n, never_shelter)
    ms = per_brain(n, mean_map_seen)
    print(f"{n:<14s} never reached shelter {ns.mean():.3f}   mean map_seen {ms.mean():.3f}")

print()
print("=== Context: every arm's fresh survival (mean, bootstrap 95%) ===")
for n in NAMES:
    row(n, S[n])
