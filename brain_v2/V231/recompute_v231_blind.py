"""V2-31 blind recompute (independent checker).

Written from questions.md, amendment.md and recompute_prompt.md only; reads the raw output
files. Does not import or read analyse_v231.py / analysis.json / findings*.
"""
import json, os, itertools
import numpy as np

ROOT = "D:/mindlab/brain_v2/V231"
V230D = "D:/mindlab/brain_v2/V230d"
SEEDS = list(range(1, 17))
DELAYS = {"S": 14, "L": 42}
ARMS = ["WATCH", "SHAM", "HARM", "NOWATCH"]
NBOOT = 10000
BOOT_SEED = 20261218


def path(arm, dk, s):
    if arm == "NOWATCH":
        return f"{ROOT}/output/retest/WARY-{dk}_{s}.json"
    return f"{ROOT}/output/test/{arm}-{dk}_{s}.json"


# ---------------------------------------------------------------- load + data checks
print("=" * 78)
print("DATA CHECKS")
data = {}
missing = []
problems = []
for arm in ARMS:
    for dk, D in DELAYS.items():
        for s in SEEDS:
            p = path(arm, dk, s)
            if not os.path.exists(p):
                missing.append(p)
                continue
            d = json.load(open(p))
            data[(arm, dk, s)] = d
            if len(d["lives"]) != 50:
                problems.append(f"{p}: {len(d['lives'])} lives")
            if d["seed"] != s or d["D"] != D:
                problems.append(f"{p}: seed/D header {d['seed']}/{d['D']}")
print(f"files expected {len(ARMS)*2*16}, present {len(data)}, missing {len(missing)}")
for m in missing:
    print("  MISSING", m)

# same lands
land_bad = 0
for dk in DELAYS:
    for s in SEEDS:
        ref = [l["land"] for l in data[("WATCH", dk, s)]["lives"]]
        for arm in ARMS:
            if [l["land"] for l in data[(arm, dk, s)]["lives"]] != ref:
                land_bad += 1
                problems.append(f"lands differ {arm} {dk} {s}")
# lands across delays and seeds (informative)
lands_S1 = [l["land"] for l in data[("WATCH", "S", 1)]["lives"]]
lands_S2 = [l["land"] for l in data[("WATCH", "S", 2)]["lives"]]
lands_L1 = [l["land"] for l in data[("WATCH", "L", 1)]["lives"]]
print(f"same lands across the 4 arms within (delay, seed): {'yes' if land_bad == 0 else 'NO ('+str(land_bad)+')'}")
print(f"  (info) seed1 S lands {lands_S1[0]}..{lands_S1[-1]}; seed2 S same as seed1: {lands_S1 == lands_S2}; "
      f"L same as S: {lands_S1 == lands_L1}")

pairs = [("took_s", "opp_s"), ("took_s0", "opp_s0"), ("took_sm", "opp_sm"), ("took_pw", "opp_pw"),
         ("took_p", "opp_p"), ("took_o", "opp_o")]
cnt = {k: 0 for k in ["took>opp", "c_cries>c_taste_p", "c_cries_before>c_cries", "tastes_sum",
                      "pbs>bites_p", "pbs!=bites_p_when_never_sick", "cries_before!=cries_when_never_sick",
                      "t_out_of_range", "survived_vs_t", "gate_field_mismatch"]}
nlives = 0
for key, d in data.items():
    arm, dk, s = key
    D = DELAYS[dk]
    for l in d["lives"]:
        nlives += 1
        for a, b in pairs:
            if l[a] > l[b]:
                cnt["took>opp"] += 1
        if l["c_cries"] > l["c_taste_p"]:
            cnt["c_cries>c_taste_p"] += 1
        if l["c_cries_before"] > l["c_cries"]:
            cnt["c_cries_before>c_cries"] += 1
        if l["c_tastes"] != l["c_taste_p"] + l["c_taste_s"] + l["c_taste_o"] + l["c_taste_b"]:
            cnt["tastes_sum"] += 1
        if l["poison_before_sick"] > l["bites_p"]:
            cnt["pbs>bites_p"] += 1
        if l["first_sick"] < 0 and l["poison_before_sick"] != l["bites_p"]:
            cnt["pbs!=bites_p_when_never_sick"] += 1
        if l["first_sick"] < 0 and l["c_cries_before"] != l["c_cries"]:
            cnt["cries_before!=cries_when_never_sick"] += 1
        if not (0 < l["t"] <= 3000):
            cnt["t_out_of_range"] += 1
        if (l["survived"] == 1.0) != (l["t"] == 3000):
            cnt["survived_vs_t"] += 1
        # gate from c_cries_before vs from timing of first cry
        g1 = l["c_cries_before"] >= 1
        g2 = l["c_first_cry"] >= 0 and (l["first_sick"] < 0 or l["c_first_cry"] < l["first_sick"])
        if g1 != g2:
            cnt["gate_field_mismatch"] += 1
print(f"lives checked: {nlives}")
for k, v in cnt.items():
    print(f"  {k:40s} {v}")
for p in problems:
    print("  PROBLEM", p)

# ---------------------------------------------------------------- per-brain measures
def brain(d):
    L = d["lives"]
    t = np.array([l["t"] for l in L], float)
    m = {}
    m["P1"] = np.mean([l["poison_before_sick"] for l in L])
    m["safe1000"] = 1000 * sum(l["bites_s"] for l in L) / t.sum()
    m["poison1000"] = 1000 * sum(l["bites_p"] for l in L) / t.sum()
    m["meals1000"] = 1000 * sum(l["meals"] for l in L) / t.sum()
    m["poison1000_lifemean"] = np.mean([1000 * l["bites_p"] / l["t"] for l in L])
    m["safe1000_lifemean"] = np.mean([1000 * l["bites_s"] / l["t"] for l in L])
    m["meals1000_lifemean"] = np.mean([1000 * l["meals"] / l["t"] for l in L])
    m["surv"] = np.mean([l["survived"] for l in L])
    m["home"] = d["home_survival"]
    m["gate_n"] = sum(1 for l in L if l["c_cries_before"] >= 1)
    m["gate_bite_any"] = sum(1 for l in L if l["c_first_p"] >= 0 and (l["first_sick"] < 0 or l["c_first_p"] < l["first_sick"]))
    m["c_tastes"] = np.mean([l["c_tastes"] for l in L])
    m["c_taste_p"] = np.mean([l["c_taste_p"] for l in L])
    m["c_cries"] = np.mean([l["c_cries"] for l in L])
    m["c_cries_before"] = np.mean([l["c_cries_before"] for l in L])
    fs = [l["first_sick"] for l in L if l["first_sick"] >= 0]
    m["n_sick_lives"] = len(fs)
    m["first_sick_list"] = fs
    m["opp_sm"] = sum(l["opp_sm"] for l in L); m["took_sm"] = sum(l["took_sm"] for l in L)
    m["opp_pw"] = sum(l["opp_pw"] for l in L); m["took_pw"] = sum(l["took_pw"] for l in L)
    m["opp_s0"] = sum(l["opp_s0"] for l in L); m["took_s0"] = sum(l["took_s0"] for l in L)
    m["early_p"] = np.mean([l["early_p"] for l in L])
    return m

B = {k: brain(d) for k, d in data.items()}


def vec(arm, dk, f):
    return np.array([B[(arm, dk, s)][f] for s in SEEDS], float)


rng = np.random.default_rng(BOOT_SEED)
IDX = rng.integers(0, 16, size=(NBOOT, 16))   # one shared index set for all bootstraps


def boot(diff, idx=IDX):
    bm = diff[idx].mean(axis=1)
    return {"lo95": np.percentile(bm, 2.5), "hi95": np.percentile(bm, 97.5),
            "p5": np.percentile(bm, 5), "p95": np.percentile(bm, 95)}


SIGNS = np.array(list(itertools.product([1.0, -1.0], repeat=16)))   # 65536 x 16


def signflip(diff, direction):
    obs = diff.mean()
    null = (SIGNS * diff).mean(axis=1)
    eps = 1e-12
    if direction == "lower":
        return np.mean(null <= obs + eps)
    return np.mean(null >= obs - eps)


# ---------------------------------------------------------------- primaries
print("=" * 78)
print("PRIMARIES (WATCH - NOWATCH, paired by seed, n = 16 seeds)")
tests = {}
for dk, D in DELAYS.items():
    for name, f, direction in [("P1", "P1", "lower"), ("P2", "safe1000", "higher")]:
        w = vec("WATCH", dk, f); n = vec("NOWATCH", dk, f)
        diff = w - n
        b = boot(diff)
        p = signflip(diff, direction)
        tests[(name, dk)] = dict(diff=diff, mean=diff.mean(), boot=b, p=p,
                                 neg=int((diff < 0).sum()), pos=int((diff > 0).sum()), zero=int((diff == 0).sum()),
                                 w=w.mean(), n=n.mean(), direction=direction)

# Holm over the 4
order = sorted(tests, key=lambda k: tests[k]["p"])
alive = True
adj_prev = 0
for i, k in enumerate(order):
    thr = 0.05 / (4 - i)
    adj = min(1.0, max(adj_prev, tests[k]["p"] * (4 - i)))
    adj_prev = adj
    passed = alive and tests[k]["p"] <= thr
    if not passed:
        alive = False
    tests[k]["holm_thr"] = thr; tests[k]["holm_adj"] = adj; tests[k]["holm_pass"] = passed

print(f"{'test':8s} {'D':>3s} {'WATCH':>8s} {'NOWATCH':>8s} {'diff':>8s} {'95% CI':>20s} {'1-sided':>9s} "
      f"{'-/+/0':>8s} {'p exact':>9s} {'Holm thr':>8s} {'adj p':>8s} pass")
for k in [("P1", "S"), ("P1", "L"), ("P2", "S"), ("P2", "L")]:
    t = tests[k]; b = t["boot"]
    one = b["p95"] if t["direction"] == "lower" else b["p5"]
    lab = "ub" if t["direction"] == "lower" else "lb"
    print(f"{k[0]:8s} {DELAYS[k[1]]:3d} {t['w']:8.4f} {t['n']:8.4f} {t['mean']:+8.4f} "
          f"[{b['lo95']:+8.4f},{b['hi95']:+8.4f}] {lab}{one:+7.4f} {t['neg']:2d}/{t['pos']:2d}/{t['zero']:d} "
          f"{t['p']:9.6f} {t['holm_thr']:8.4f} {t['holm_adj']:8.5f} {t['holm_pass']}")
for k in [("P1", "S"), ("P1", "L"), ("P2", "S"), ("P2", "L")]:
    print(f"  per-seed diff {k[0]} D{DELAYS[k[1]]}: " + " ".join(f"{x:+.3f}" for x in tests[k]["diff"]))

# ---------------------------------------------------------------- SHAM condition
print("=" * 78)
print("SHAM CONDITION on P1: WATCH - SHAM, upper one-sided bound (95th pct) must be < 0")
sham = {}
for dk, D in DELAYS.items():
    diff = vec("WATCH", dk, "P1") - vec("SHAM", dk, "P1")
    b = boot(diff)
    sham[dk] = dict(mean=diff.mean(), b=b, ok=b["p95"] < 0, p=signflip(diff, "lower"),
                    neg=int((diff < 0).sum()), pos=int((diff > 0).sum()))
    print(f"D{D}: WATCH {vec('WATCH',dk,'P1').mean():.4f} SHAM {vec('SHAM',dk,'P1').mean():.4f} "
          f"diff {diff.mean():+.4f} 95%CI [{b['lo95']:+.4f},{b['hi95']:+.4f}] ub95 {b['p95']:+.4f} "
          f"-/+ {sham[dk]['neg']}/{sham[dk]['pos']} (sign-flip p {sham[dk]['p']:.5f}, info only) -> {'holds' if sham[dk]['ok'] else 'FAILS'}")
    d2 = vec("WATCH", dk, "safe1000") - vec("SHAM", dk, "safe1000"); b2 = boot(d2)
    print(f"     (secondary) WATCH - SHAM on P2: {d2.mean():+.4f} [{b2['lo95']:+.4f},{b2['hi95']:+.4f}]")

# ---------------------------------------------------------------- guards
print("=" * 78)
print("GUARDS (one-sided 95% bootstrap bounds over seeds, paired)")
guards = {}
for dk, D in DELAYS.items():
    g = {}
    d1 = vec("WATCH", dk, "surv") - vec("NOWATCH", dk, "surv"); b1 = boot(d1)
    g[1] = dict(mean=d1.mean(), bound=b1["p5"], ok=b1["p5"] > -0.03)
    d2 = vec("WATCH", dk, "poison1000") - 1.25 * vec("NOWATCH", dk, "poison1000"); b2 = boot(d2)
    g[2] = dict(mean=d2.mean(), bound=b2["p95"], ok=b2["p95"] < 0)
    d2b = vec("WATCH", dk, "poison1000_lifemean") - 1.25 * vec("NOWATCH", dk, "poison1000_lifemean"); b2b = boot(d2b)
    g["2alt"] = dict(mean=d2b.mean(), bound=b2b["p95"], ok=b2b["p95"] < 0)
    d3 = vec("WATCH", dk, "meals1000") - vec("NOWATCH", dk, "meals1000"); b3 = boot(d3)
    thr3 = -0.10 * vec("NOWATCH", dk, "meals1000").mean()
    g[3] = dict(mean=d3.mean(), bound=b3["p5"], thr=thr3, ok=b3["p5"] > thr3)
    d3b = vec("WATCH", dk, "meals1000_lifemean") - vec("NOWATCH", dk, "meals1000_lifemean"); b3b = boot(d3b)
    thr3b = -0.10 * vec("NOWATCH", dk, "meals1000_lifemean").mean()
    g["3alt"] = dict(mean=d3b.mean(), bound=b3b["p5"], thr=thr3b, ok=b3b["p5"] > thr3b)
    # home survival variant of guard 1
    d1h = vec("WATCH", dk, "home") - vec("NOWATCH", dk, "home"); b1h = boot(d1h)
    g["1home"] = dict(mean=d1h.mean(), bound=b1h["p5"], ok=b1h["p5"] > -0.03)
    guards[dk] = g
    print(f"D{D}:")
    print(f"  G1 survival W-N            mean {g[1]['mean']:+.4f}  lb5 {g[1]['bound']:+.4f}  (> -0.03) {g[1]['ok']}")
    print(f"  G2 poison/1000 W-1.25N     mean {g[2]['mean']:+.4f}  ub95 {g[2]['bound']:+.4f} (< 0)    {g[2]['ok']}   [pooled per brain]")
    print(f"     alt per-life-mean rate  mean {g['2alt']['mean']:+.4f}  ub95 {g['2alt']['bound']:+.4f} (< 0)    {g['2alt']['ok']}")
    print(f"  G3 meals/1000 W-N          mean {g[3]['mean']:+.4f}  lb5 {g[3]['bound']:+.4f}  (> {g[3]['thr']:+.4f}) {g[3]['ok']}   [pooled]")
    print(f"     alt per-life-mean rate  mean {g['3alt']['mean']:+.4f}  lb5 {g['3alt']['bound']:+.4f}  (> {g['3alt']['thr']:+.4f}) {g['3alt']['ok']}")
    print(f"  (info) G1 on home_survival mean {g['1home']['mean']:+.4f}  lb5 {g['1home']['bound']:+.4f}  {g['1home']['ok']}")

# ---------------------------------------------------------------- gate
print("=" * 78)
print("NOT-TESTABLE GATE: share of WATCH test lives with >=1 companion cry heard before Bob's first sickness")
gate = {}
for dk, D in DELAYS.items():
    for arm in ARMS:
        n = vec(arm, dk, "gate_n").sum(); a = vec(arm, dk, "gate_bite_any").sum()
        if arm == "WATCH":
            gate[dk] = n / 800
        print(f"  D{D} {arm:8s} cry-gate {int(n):4d}/800 = {n/800:.4f}   (poison bite seen before 1st sickness, cry or not: {a/800:.4f})"
              + ("   <- gate " + ("passes (testable)" if n / 800 >= 0.5 else "FAILS: NOT TESTABLE") if arm == "WATCH" else ""))

# ---------------------------------------------------------------- verdicts
print("=" * 78)
print("VERDICTS")
for dk, D in DELAYS.items():
    testable = gate[dk] >= 0.5
    g = guards[dk]
    avoid = tests[("P1", dk)]["holm_pass"] and sham[dk]["ok"] and g[1]["ok"] and g[2]["ok"]
    trust = tests[("P2", dk)]["holm_pass"] and g[1]["ok"] and g[2]["ok"] and g[3]["ok"]
    va = "NOT TESTABLE" if not testable else ("YES" if avoid else "NO")
    vt = "NOT TESTABLE" if not testable else ("YES" if trust else "NO")
    vt2 = "YES" if trust else "NO"
    print(f"D{D}: avoid = {va}  [P1 Holm {tests[('P1',dk)]['holm_pass']}, SHAM {sham[dk]['ok']}, G1 {g[1]['ok']}, G2 {g[2]['ok']}]")
    print(f"      trust = {vt}  [P2 Holm {tests[('P2',dk)]['holm_pass']}, G1 {g[1]['ok']}, G2 {g[2]['ok']}, G3 {g[3]['ok']}]"
          f"  (if the gate applied to avoid only: trust = {vt2})")

# ---------------------------------------------------------------- per-arm means
print("=" * 78)
print("PER-ARM MEANS over 16 brains (rates pooled per brain; survival = test lives)")
print(f"{'D':>3s} {'arm':8s} {'P1':>7s} {'safe/k':>7s} {'surv':>6s} {'home':>6s} {'pois/k':>7s} {'meals/k':>8s} "
      f"{'c_tst':>6s} {'c_tstP':>6s} {'cries':>6s} {'cr_bef':>6s} {'sick lives':>10s} {'med 1st sick':>12s} {'early_p':>7s}")
for dk, D in DELAYS.items():
    for arm in ARMS:
        fs = sum((B[(arm, dk, s)]["first_sick_list"] for s in SEEDS), [])
        print(f"{D:3d} {arm:8s} {vec(arm,dk,'P1').mean():7.4f} {vec(arm,dk,'safe1000').mean():7.3f} "
              f"{vec(arm,dk,'surv').mean():6.4f} {vec(arm,dk,'home').mean():6.4f} {vec(arm,dk,'poison1000').mean():7.4f} "
              f"{vec(arm,dk,'meals1000').mean():8.3f} {vec(arm,dk,'c_tastes').mean():6.1f} {vec(arm,dk,'c_taste_p').mean():6.1f} "
              f"{vec(arm,dk,'c_cries').mean():6.1f} {vec(arm,dk,'c_cries_before').mean():6.2f} {int(vec(arm,dk,'n_sick_lives').sum()):10d} "
              f"{np.median(fs) if fs else float('nan'):12.1f} {vec(arm,dk,'early_p').mean():7.4f}")

print("\nClearest-sign secondaries (pooled over all lives of the arm): took/opp")
for dk, D in DELAYS.items():
    for arm in ARMS:
        o = vec(arm, dk, "opp_sm").sum(); t = vec(arm, dk, "took_sm").sum()
        o2 = vec(arm, dk, "opp_pw").sum(); t2 = vec(arm, dk, "took_pw").sum()
        o3 = vec(arm, dk, "opp_s0").sum(); t3 = vec(arm, dk, "took_s0").sum()
        print(f"  D{D} {arm:8s} safe never-eaten-but-seen-safe {int(t)}/{int(o)} = {t/max(o,1):.4f}; "
              f"poison watched-sick-not-own {int(t2)}/{int(o2)} = {t2/max(o2,1):.4f}; untried safe {int(t3)}/{int(o3)} = {t3/max(o3,1):.4f}")

# ---------------------------------------------------------------- pi per arm
print("\npi (final, from trainlogs) per arm")
for dk, D in DELAYS.items():
    for arm, pre in [("WATCH", f"{ROOT}/output/adult/trainlog_WATCH"), ("SHAM", f"{ROOT}/output/adult/trainlog_SHAM"),
                     ("HARM", f"{ROOT}/output/adult/trainlog_HARM"), ("NOWATCH", f"{V230D}/output/adult/trainlog_WARY")]:
        pis = []
        for s in SEEDS:
            p = f"{pre}-{dk}_{s}.json"
            if os.path.exists(p):
                pis.append(json.load(open(p))["pi_final"])
        print(f"  D{D} {arm:8s} n={len(pis):2d} mean pi {np.mean(pis):.4f}  min {np.min(pis):.4f} max {np.max(pis):.4f}")

# ---------------------------------------------------------------- reuse check
print("=" * 78)
print("REUSE CHECK: output/repro/WARY-{S,L}_{1,2}.npz vs V2-30d's WARY brains")
for dk in DELAYS:
    for s in (1, 2):
        a = np.load(f"{ROOT}/output/repro/WARY-{dk}_{s}.npz")
        b = np.load(f"{V230D}/output/adult/WARY-{dk}_{s}.npz")
        same_keys = sorted(a.files) == sorted(b.files)
        eq = same_keys and all(a[k].shape == b[k].shape and np.array_equal(a[k], b[k]) for k in a.files)
        maxd = max(float(np.max(np.abs(a[k].astype(float) - b[k].astype(float)))) if a[k].size else 0.0
                   for k in a.files) if same_keys else float("nan")
        ta = json.load(open(f"{ROOT}/output/repro/trainlog_WARY-{dk}_{s}.json"))
        tb = json.load(open(f"{V230D}/output/adult/trainlog_WARY-{dk}_{s}.json"))
        pi_eq = ta["pi_final"] == tb["pi_final"]
        lives_eq = ta.get("lives") == tb.get("lives")
        print(f"  WARY-{dk}_{s}: arrays {len(a.files)} keys, bit-identical {eq}, max |diff| {maxd:.3g}; "
              f"pi_final equal {pi_eq} ({ta['pi_final']:.10f} vs {tb['pi_final']:.10f}); train lives equal {lives_eq}")

# bootstrap stability (different resample seed)
print("=" * 78)
print("Bootstrap-seed sensitivity (decisive bounds with 3 other resample seeds)")
for bs in (1, 2, 3):
    idx = np.random.default_rng(bs).integers(0, 16, size=(NBOOT, 16))
    out = []
    for dk in DELAYS:
        dsh = vec("WATCH", dk, "P1") - vec("SHAM", dk, "P1")
        d1 = vec("WATCH", dk, "surv") - vec("NOWATCH", dk, "surv")
        d2 = vec("WATCH", dk, "poison1000") - 1.25 * vec("NOWATCH", dk, "poison1000")
        d3 = vec("WATCH", dk, "meals1000") - vec("NOWATCH", dk, "meals1000")
        out.append(f"D{DELAYS[dk]}: sham ub {boot(dsh, idx)['p95']:+.4f} G1 lb {boot(d1, idx)['p5']:+.4f} "
                   f"G2 ub {boot(d2, idx)['p95']:+.4f} G3 lb {boot(d3, idx)['p5']:+.4f}")
    print(f"  seed {bs}: " + " | ".join(out))
