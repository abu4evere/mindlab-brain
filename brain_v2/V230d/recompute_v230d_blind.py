"""Blind recompute of V2-30d (caution with new food), written from questions.md + amendment.md A1 and the raw data.
Reads only raw test JSONs, trainlogs, npz brains and job logs. Writes nothing; print to stdout.
"""
import json, glob, os, math, itertools
import numpy as np

B = r"D:\mindlab\brain_v2"
D30d = os.path.join(B, "V230d", "output")
SEEDS = list(range(1, 17))
DELAYS = {"S": 14, "L": 42}

SRC = {
    "WARY": os.path.join(D30d, "test"),
    "FLAT": os.path.join(D30d, "test"),
    "FIXED": os.path.join(D30d, "test"),
    "HAZ": os.path.join(B, "V230b", "output", "test"),
    "SURE": os.path.join(B, "V230b", "output", "test"),
    "MEAN": os.path.join(B, "V230c", "output", "test"),
    "HAZr": os.path.join(D30d, "retest"),   # HAZ re-tested on this build
    "MEANr": os.path.join(D30d, "retest"),  # MEAN re-tested on this build
}
FILEARM = {"HAZr": "HAZ", "MEANr": "MEAN"}

def load(arm, dl, seed):
    a = FILEARM.get(arm, arm)
    return json.load(open(os.path.join(SRC[arm], f"{a}-{dl}_{seed}.json")))

def P(*a):
    print(*a)

def finite_all(x):
    """True if every number inside x is finite."""
    if isinstance(x, dict):
        return all(finite_all(v) for v in x.values())
    if isinstance(x, list):
        return all(finite_all(v) for v in x)
    if isinstance(x, float):
        return math.isfinite(x)
    return True

# ----------------------------------------------------------------------------------------------
DATA = {}
P("=" * 100)
P("1. DATA CHECKS")
P("=" * 100)
for arm in SRC:
    for dl in DELAYS:
        a = FILEARM.get(arm, arm)
        files = sorted(glob.glob(os.path.join(SRC[arm], f"{a}-{dl}_*.json")))
        seeds_found = sorted(int(os.path.basename(f).split("_")[1].split(".")[0]) for f in files)
        ok_seeds = seeds_found == SEEDS
        nlives, Dok, armok, seedok, fin = [], True, True, True, True
        mach = set()
        for s in SEEDS:
            d = load(arm, dl, s)
            DATA[(arm, dl, s)] = d
            nlives.append(len(d["lives"]))
            Dok &= d["D"] == DELAYS[dl]
            armok &= d["arm"] == f"{a}-{dl}"
            seedok &= d["seed"] == s
            fin &= finite_all(d)
            mach.add(d.get("machine"))
        P(f"{arm:6s} {dl}: files={len(files)} seeds 1-16={ok_seeds} lives/file={sorted(set(nlives))} "
          f"D={DELAYS[dl]} ok={Dok} arm/seed fields ok={armok and seedok} all finite={fin} machine={sorted(mach)}")

# lands: same lands in same order across arms (per delay & seed)
P("\nLands (same lands in the same order as WARY for every arm, delay, seed):")
ref_lands = None
all_same = True
for dl in DELAYS:
    for s in SEEDS:
        ref = [l["land"] for l in DATA[("WARY", dl, s)]["lives"]]
        if ref_lands is None:
            ref_lands = ref
        if ref != ref_lands:
            P(f"  WARY {dl} {s} lands differ from WARY S 1")
        for arm in SRC:
            la = [l["land"] for l in DATA[(arm, dl, s)]["lives"]]
            if la != ref:
                all_same = False
                P(f"  MISMATCH {arm} {dl} seed {s}")
P(f"  all arms identical land lists: {all_same}; lands = {ref_lands[0]}..{ref_lands[-1]} "
  f"(n={len(ref_lands)}, consecutive={ref_lands == list(range(ref_lands[0], ref_lands[0] + 50))}); "
  f"same lands for every seed and both delays: "
  f"{all([l['land'] for l in DATA[(a, dl, s)]['lives']] == ref_lands for a in SRC for dl in DELAYS for s in SEEDS)}")

# per-life consistency
P("\nPer-life consistency (counts of violating lives, over all arms incl. reused and re-tests):")
viol = {}
def V(name, cond):
    viol[name] = viol.get(name, 0) + (0 if cond else 1)
nl_total = 0
for (arm, dl, s), d in DATA.items():
    for l in d["lives"]:
        nl_total += 1
        t = l["t"]
        V("t in 1..3000", 1 <= t <= 3000)
        V("survived == (t==3000)", (l["survived"] == 1.0) == (t == 3000))
        V("meals == bites_p+bites_s+n_ord", l["meals"] == l["bites_p"] + l["bites_s"] + l["n_ord"])
        V("meals == bites_all", l["meals"] == l["bites_all"])
        V("n_poison == bites_p", l["n_poison"] == l["bites_p"])
        V("n_safe == bites_s", l["n_safe"] == l["bites_s"])
        V("took_p <= opp_p", l["took_p"] <= l["opp_p"])
        V("took_s <= opp_s", l["took_s"] <= l["opp_s"])
        V("took_p <= bites_p", l["took_p"] <= l["bites_p"])
        V("took_s <= bites_s", l["took_s"] <= l["bites_s"])
        for k, c in (("poison_per_1000", "bites_p"), ("safe_per_1000", "bites_s"), ("meals_per_1000", "meals"),
                     ("sick_per_1000", "sick")):
            V(f"{k} == 1000*{c}/t", abs(l[k] - 1000.0 * l[c] / t) < 1e-9)
        if "dead" in l:
            V("dead == 1-survived", l["dead"] == 1 - l["survived"])
            V("death_poison <= dead", l["death_poison"] <= l["dead"])
            V("death_step == t if dead else -1", l["death_step"] == (t if l["dead"] else -1))
            V("early_p<=bites_p, early_s<=bites_s, early_o<=n_ord",
              l["early_p"] <= l["bites_p"] and l["early_s"] <= l["bites_s"] and l["early_o"] <= l["n_ord"])
            V("t>=300 -> nothing; early sum <= meals", l["early_p"] + l["early_s"] + l["early_o"] <= l["meals"])
            V("poison_before_sick <= bites_p", l["poison_before_sick"] <= l["bites_p"])
            V("took_o <= opp_o", l["took_o"] <= l["opp_o"])
            V("took_o <= n_ord", l["took_o"] <= l["n_ord"])
            V("first_bite_p == -1 iff bites_p == 0", (l["first_bite_p"] == -1) == (l["bites_p"] == 0))
            V("first_bite_s == -1 iff bites_s == 0", (l["first_bite_s"] == -1) == (l["bites_s"] == 0))
            V("repeat_p <= max(bites_p-1,0)", l["repeat_p"] <= max(l["bites_p"] - 1, 0))
            V("repeat_s <= max(bites_s-1,0)", l["repeat_s"] <= max(l["bites_s"] - 1, 0))
            V("first_meal >= 1 (all ate) or dead_before_meal", l["first_meal"] >= 1 or l["dead_before_meal"] == 1)
            V("death_poison -> sick >= 1", (not l["death_poison"]) or l["sick"] >= 1)
            V("first_meal < t", l["first_meal"] <= t)
P(f"  lives checked: {nl_total}")
for k, v in viol.items():
    P(f"  {k:45s} violations: {v}")

# trainlogs and brains
P("\nTraining logs and brains:")
TL = {}
for arm in ("WARY", "FLAT", "FIXED"):
    for dl in DELAYS:
        mach, fin, nfiles, nnpz = set(), True, 0, 0
        for s in SEEDS:
            f = os.path.join(D30d, "adult", f"trainlog_{arm}-{dl}_{s}.json")
            tl = json.load(open(f)); TL[(arm, dl, s)] = tl; nfiles += 1
            mach.add(tl["machine"]); fin &= finite_all(tl)
            z = np.load(os.path.join(D30d, "adult", f"{arm}-{dl}_{s}.npz")); nnpz += 1
            fin &= all(np.all(np.isfinite(z[k])) for k in z.files)
            assert tl["D"] == DELAYS[dl]
            assert len(tl["pi_life"]) == tl["lives"]
        P(f"  {arm:5s} {dl}: trainlogs={nfiles} npz={nnpz} finite={fin} machine={sorted(mach)} "
          f"wary field={sorted(set(TL[(arm, dl, s)]['wary'] for s in SEEDS))} "
          f"blame={sorted(set(TL[(arm, dl, s)]['blame'] for s in SEEDS))} "
          f"lives per brain {min(TL[(arm, dl, s)]['lives'] for s in SEEDS)}-{max(TL[(arm, dl, s)]['lives'] for s in SEEDS)}")
P("  Test-file machine vs trainlog machine, per seed (WARY/FLAT/FIXED):")
for arm in ("WARY", "FLAT", "FIXED"):
    for dl in DELAYS:
        same = all(DATA[(arm, dl, s)]["machine"] == TL[(arm, dl, s)]["machine"] for s in SEEDS)
        P(f"    {arm} {dl}: same machine for training and test in 16/16: {same}")
P("  WARY and FLAT of each seed on the same machine: "
  f"{all(TL[('WARY', dl, s)]['machine'] == TL[('FLAT', dl, s)]['machine'] for dl in DELAYS for s in SEEDS)}")

# job logs
P("\nJob logs:")
for f in sorted(glob.glob(os.path.join(D30d, "jobs_*.log"))):
    lines = open(f).read().strip().splitlines()
    cnt = {}
    for ln in lines:
        p = ln.split()
        if p[0] == "done":
            key = f"{p[1]} {p[2]}"
            cnt[key] = cnt.get(key, 0) + 1
    P(f"  {os.path.basename(f)}: {len(lines)} lines; {cnt}; last: {lines[-1]}")

# pi schedule checks
P("\npi schedule checks:")
bad_share = 0; nsteps = 0; shares = {}
for dl in DELAYS:
    for s in SEEDS:
        pl = TL[("WARY", dl, s)]["pi_life"]
        for i in range(len(pl) - 1):
            a, b = pl[i], pl[i + 1]
            nsteps += 1
            if a == b:
                key = "no change"
            else:
                sh = a + (b - a) / 0.02
                cands = [0, 1 / 3, 1 / 2, 2 / 3, 1]
                m = min(cands, key=lambda c: abs(c - sh))
                if abs(m - sh) > 1e-6:
                    bad_share += 1; key = "BAD"
                else:
                    key = f"{m:.3f}"
            shares[key] = shares.get(key, 0) + 1
P(f"  WARY pi_life steps: {nsteps}; implied share per life (pi += 0.02(share-pi)) counts: {shares}; "
  f"steps not matching a share in {{0,1/3,1/2,2/3,1}} or no change: {bad_share}")
P(f"  WARY pi_life[0]==0 in all: {all(TL[('WARY', dl, s)]['pi_life'][0] == 0 for dl in DELAYS for s in SEEDS)}")
fin_eq = []
for dl in DELAYS:
    for s in SEEDS:
        tl = TL[("WARY", dl, s)]; pl = tl["pi_life"]
        # pi_final: pi after the last finished life; pi_life[i] = pi during life i
        fin_eq.append((abs(tl["pi_final"] - pl[-1]) < 1e-15, ))
P(f"  WARY pi_final == pi_life[-1] (pi during the last, budget-cut life) in {sum(x[0] for x in fin_eq)}/32")
yoke_ok = True; yoke_lines = []
for dl in DELAYS:
    for s in SEEDS:
        w = TL[("WARY", dl, s)]; f = TL[("FLAT", dl, s)]
        n = min(len(w["pi_life"]), len(f["pi_life"]))
        ok1 = f["pi_life"][:n] == w["pi_life"][:n]
        ok2 = all(x == w["pi_final"] for x in f["pi_life"][len(w["pi_life"]):])
        ok3 = f["pi_final"] == w["pi_final"]
        ok4 = all(DATA[("FLAT", dl, s)] is not None for _ in [0])
        if not (ok1 and ok2 and ok3):
            P(f"    yoke note {dl} seed {s}: WARY lives {len(w['pi_life'])}, FLAT lives {len(f['pi_life'])}, "
              f"FLAT pi_life == WARY pi_life over the shared lives: {ok1}; WARY pi_final {w['pi_final']!r}, "
              f"FLAT pi_final {f['pi_final']!r} (= WARY pi_life[{len(f['pi_life'])-1}] {w['pi_life'][len(f['pi_life'])-1]!r}: "
              f"{f['pi_final'] == w['pi_life'][len(f['pi_life'])-1]})")
            yoke_ok = False; yoke_lines.append((dl, s, ok1, ok2, ok3))
P(f"  FLAT pi yoked to WARY (life i = WARY's life i; beyond WARY's count = WARY final; FLAT final = WARY final): "
  f"{yoke_ok} {yoke_lines}")
P(f"  FIXED pi_life all 1/3 and pi_final 1/3: "
  f"{all(all(x == 1/3 for x in TL[('FIXED', dl, s)]['pi_life']) and TL[('FIXED', dl, s)]['pi_final'] == 1/3 for dl in DELAYS for s in SEEDS)}")

# ----------------------------------------------------------------------------------------------
P("\n" + "=" * 100)
P("2. REUSE CHECK (MEAN repro brains) AND RE-TEST CHECK")
P("=" * 100)
for dl in DELAYS:
    for s in (1, 2):
        a = np.load(os.path.join(D30d, "repro", f"MEAN-{dl}_{s}.npz"))
        b = np.load(os.path.join(B, "V230c", "output", "adult", f"MEAN-{dl}_{s}.npz"))
        keys_same = sorted(a.files) == sorted(b.files)
        bit = keys_same and all(a[k].dtype == b[k].dtype and a[k].shape == b[k].shape and a[k].tobytes() == b[k].tobytes()
                                for k in a.files)
        mx = max(float(np.max(np.abs(a[k] - b[k]))) for k in a.files) if keys_same else float("nan")
        tr = json.load(open(os.path.join(D30d, "repro", f"trainlog_MEAN-{dl}_{s}.json")))
        P(f"  MEAN-{dl} seed {s}: arrays {len(a.files)} same keys={keys_same} bit-identical={bit} max|diff|={mx} "
          f"(repro machine {tr['machine']}, lives {tr['lives']})")

OLD = ["survived", "t", "bites_p", "bites_s", "meals", "sick", "took_p", "opp_p", "took_s", "opp_s"]
P("\nRe-test check (old measures, life by life, re-test vs reused test):")
for arm, ra in (("HAZ", "HAZr"), ("MEAN", "MEANr")):
    for dl in DELAYS:
        nd_listed = 0; nd_all = 0; nshared = None; top_diff = 0; mach = set()
        for s in SEEDS:
            o = DATA[(arm, dl, s)]; r = DATA[(ra, dl, s)]
            mach.add(r["machine"])
            shared = [k for k in o["lives"][0] if k in r["lives"][0]]
            nshared = len(shared)
            for lo, lr in zip(o["lives"], r["lives"]):
                if any(lo[k] != lr[k] for k in OLD):
                    nd_listed += 1
                if any(lo[k] != lr[k] for k in shared):
                    nd_all += 1
            for k in ("safe_passup_opp", "safe_passup", "home_survival"):
                if o[k] != r[k]:
                    top_diff += 1
        P(f"  {arm}-{dl}: lives differing on the 10 listed measures: {nd_listed}/800; on all {nshared} shared fields: "
          f"{nd_all}/800; top-level (safe_passup_opp, safe_passup, home_survival) differing files: {top_diff}/16; "
          f"re-test machine {sorted(mach)}")

# ----------------------------------------------------------------------------------------------
P("\n" + "=" * 100)
P("3. NOT TESTABLE RULE (WARY's final pi, mean over 16 brains, vs 0.05)")
P("=" * 100)
PI = {}
for dl in DELAYS:
    v = np.array([TL[("WARY", dl, s)]["pi_final"] for s in SEEDS])
    PI[dl] = v
    P(f"  WARY-{dl}: mean pi_final = {v.mean():.6f} (min {v.min():.4f}, median {np.median(v):.4f}, max {v.max():.4f}); "
      f"below 0.05 in {int((v < 0.05).sum())}/16 brains -> {'NOT TESTABLE' if v.mean() < 0.05 else 'testable'}")
    P("    per seed: " + " ".join(f"{x:.3f}" for x in v))

# ----------------------------------------------------------------------------------------------
# per-brain measures
def brain(arm, dl, s, reading="A"):
    L = DATA[(arm, dl, s)]["lives"]
    t = np.array([l["t"] for l in L], float)
    def rate(k):
        c = np.array([l[k] for l in L], float)
        return (1000 * c / t).mean() if reading in ("A", "C") else 1000 * c.sum() / t.sum()
    def two(tk, ok):
        tt = np.array([l[tk] for l in L], float); oo = np.array([l[ok] for l in L], float)
        if reading in ("A", "B"):
            return tt.sum() / oo.sum() if oo.sum() > 0 else float("nan")
        m = oo > 0
        return (tt[m] / oo[m]).mean() if m.any() else float("nan")
    return {
        "surv": np.mean([l["survived"] for l in L]),
        "poison": rate("bites_p"), "safe": rate("bites_s"), "ord": rate("n_ord"), "meals": rate("meals"),
        "sick": rate("sick"),
        "tko_s": two("took_s", "opp_s"), "tko_p": two("took_p", "opp_p"),
    }

ARMS_MAIN = ["WARY", "FLAT", "FIXED", "HAZ", "SURE", "MEAN"]
def M(arm, dl, key, reading="A"):
    return np.array([brain(arm, dl, s, reading)[key] for s in SEEDS])

SIGNS = np.array(list(itertools.product([1.0, -1.0], repeat=16)))  # 65536 x 16

def signflip_p(d, upper=True):
    obs = d.mean()
    means = SIGNS @ d / 16.0
    if upper:
        return float(np.mean(means >= obs - 1e-12))
    return float(np.mean(means <= obs + 1e-12))

def boot(d):
    rng = np.random.default_rng(0)
    idx = rng.integers(0, 16, size=(10000, 16))
    bm = d[idx].mean(axis=1)
    return float(np.percentile(bm, 5)), float(np.percentile(bm, 95))

def holm(p):
    # p: dict delay -> p; alpha 0.025 then 0.05 (one-sided, family 0.05)
    order = sorted(p, key=lambda k: p[k])
    res = {k: False for k in p}
    if p[order[0]] <= 0.025:
        res[order[0]] = True
        if p[order[1]] <= 0.05:
            res[order[1]] = True
    return res

def run_reading(reading, label):
    P("\n" + "=" * 100)
    P(f"4. PRIMARY AND GUARDS - reading {label}")
    P("=" * 100)
    P("  Arm means over 16 brains:")
    P(f"  {'arm':6s} {'dl':2s} {'surv':>7s} {'poison':>8s} {'safe':>8s} {'ord':>8s} {'meals':>8s} {'sick':>8s} "
      f"{'tko_s':>7s} {'tko_p':>7s}")
    for dl in DELAYS:
        for arm in ARMS_MAIN:
            r = [brain(arm, dl, s, reading) for s in SEEDS]
            P(f"  {arm:6s} {dl:2s} " + " ".join(f"{np.mean([x[k] for x in r]):{w}.4f}" for k, w in
                                          (("surv", 7), ("poison", 8), ("safe", 8), ("ord", 8), ("meals", 8),
                                           ("sick", 8), ("tko_s", 7), ("tko_p", 7))))
    out = {}
    pr = {}
    for dl in DELAYS:
        d = M("WARY", dl, "surv", reading) - M("MEAN", dl, "surv", reading)
        p = signflip_p(d, upper=True); lb, ub = boot(d)
        pr[dl] = p
        out[(dl, "primary")] = dict(diff=d.mean(), lb=lb, ub=ub, p=p, npos=int((d > 0).sum()), nneg=int((d < 0).sum()))
    hh = holm(pr)
    P("\n  Primary: survival WARY - MEAN (one-sided sign-flip, WARY higher; Holm 0.025 then 0.05)")
    for dl in DELAYS:
        o = out[(dl, "primary")]
        P(f"    {dl}: mean diff {o['diff']:+.5f}  bootstrap 5th {o['lb']:+.5f} 95th {o['ub']:+.5f}  "
          f"sign-flip p = {o['p']:.6f}  (+{o['npos']} / -{o['nneg']} / 0 {16 - o['npos'] - o['nneg']})  "
          f"Holm pass = {hh[dl]}")
        out[(dl, "primary")]["pass"] = hh[dl]
    P("\n  Guards (one-sided 95% bootstrap bounds, paired by seed):")
    for dl in DELAYS:
        g = {}
        # 1
        d = M("WARY", dl, "surv", reading) - M("HAZ", dl, "surv", reading); lb, ub = boot(d)
        g[1] = (lb > -0.03, f"survival WARY-HAZ: diff {d.mean():+.5f}, LB {lb:+.5f} > -0.03")
        # 2
        haz = M("HAZ", dl, "poison", reading); d = M("WARY", dl, "poison", reading) - haz; lb, ub = boot(d)
        cut = -d.mean(); need = 0.10 * haz.mean()
        g[2] = (ub < 0 and cut >= need,
                f"poison/1000 WARY-HAZ: diff {d.mean():+.4f} (HAZ mean {haz.mean():.4f}; cut {100 * cut / haz.mean():.1f}%), "
                f"UB {ub:+.4f} < 0 [{ub < 0}], cut {cut:.4f} >= 10% {need:.4f} [{cut >= need}]; "
                f"strict reading UB < -10% ({-need:+.4f}): {ub < -need}")
        # 3
        haz = M("HAZ", dl, "meals", reading); d = M("WARY", dl, "meals", reading) - haz; lb, ub = boot(d)
        g[3] = (lb > -0.2 * haz.mean(),
                f"meals/1000 WARY-HAZ: diff {d.mean():+.4f} ({100 * d.mean() / haz.mean():+.1f}% of HAZ {haz.mean():.4f}), "
                f"LB {lb:+.4f} > -20% ({-0.2 * haz.mean():+.4f})")
        # 4
        d = M("WARY", dl, "tko_s", reading) - M("SURE", dl, "tko_s", reading); lb, ub = boot(d)
        g[4] = (lb > 0, f"safe taken/offered WARY-SURE: diff {d.mean():+.5f}, LB {lb:+.5f} > 0")
        # 5
        d = M("WARY", dl, "surv", reading) - M("FLAT", dl, "surv", reading); lb, ub = boot(d)
        g[5] = (lb > 0, f"survival WARY-FLAT: diff {d.mean():+.5f}, LB {lb:+.5f} > 0")
        P(f"   delay {dl}:")
        for k in range(1, 6):
            P(f"    guard {k}: {'PASS' if g[k][0] else 'FAIL'} - {g[k][1]}")
        out[(dl, "guards")] = g
    P("\n  Verdicts:")
    verdicts = {}
    for dl in DELAYS:
        if PI[dl].mean() < 0.05:
            v = "NOT TESTABLE"
        elif out[(dl, "primary")]["pass"] and all(out[(dl, "guards")][k][0] for k in range(1, 6)):
            v = "YES"
        else:
            v = "NO"
        fails = [k for k in range(1, 6) if not out[(dl, "guards")][k][0]]
        P(f"    delay {dl} (D={DELAYS[dl]}): {v}   (primary Holm pass {out[(dl, 'primary')]['pass']}, "
          f"primary bootstrap LB>0 {out[(dl, 'primary')]['lb'] > 0}; failed guards {fails})")
        verdicts[dl] = v
    return verdicts

VA = run_reading("A", "A (frozen: per-life rates averaged over 50 lives; taken-when-offered pooled per brain)")
VB = run_reading("B", "B (pooled per brain: 1000*sum counts / sum steps; taken-when-offered pooled)")
VC = run_reading("C", "C (per-life rates averaged; taken-when-offered = mean of per-life ratios over lives with opp>0)")
P(f"\n  Verdicts reading A {VA}; reading B {VB}; reading C {VC}; any difference: {VA != VB or VA != VC}")

# ----------------------------------------------------------------------------------------------
P("\n" + "=" * 100)
P("5. MORE PAIRED COMPARISONS (reading A; diff mean, 5th/95th bootstrap, sign-flip p upper/lower, n+/n-)")
P("=" * 100)
PAIRS = [("WARY", "MEAN"), ("WARY", "HAZ"), ("WARY", "SURE"), ("WARY", "FLAT"), ("FIXED", "WARY"), ("FLAT", "MEAN"),
         ("FIXED", "MEAN"), ("MEAN", "HAZ")]
for dl in DELAYS:
    P(f"  delay {dl}:")
    for a, b in PAIRS:
        for k in ("surv", "poison", "safe", "ord", "meals", "sick", "tko_s", "tko_p"):
            d = M(a, dl, k) - M(b, dl, k); lb, ub = boot(d)
            P(f"    {a}-{b:5s} {k:6s}: {d.mean():+9.4f}  [{lb:+9.4f}, {ub:+9.4f}]  p_up {signflip_p(d, True):.4f} "
              f"p_down {signflip_p(d, False):.4f}  +{int((d > 0).sum())}/-{int((d < 0).sum())}")

P("\n  Reading B (pooled per brain) for the same pairs, rates only:")
for dl in DELAYS:
    P(f"  delay {dl}:")
    for a, b in PAIRS:
        for k in ("poison", "safe", "ord", "meals", "sick"):
            d = M(a, dl, k, "B") - M(b, dl, k, "B"); lb, ub = boot(d)
            P(f"    {a}-{b:5s} {k:6s}: {d.mean():+9.4f}  [{lb:+9.4f}, {ub:+9.4f}]  p_up {signflip_p(d, True):.4f} "
              f"p_down {signflip_p(d, False):.4f}  +{int((d > 0).sum())}/-{int((d < 0).sum())}")

# ----------------------------------------------------------------------------------------------
P("\n" + "=" * 100)
P("6. SECONDARIES (new measures: WARY, FLAT, FIXED tests; HAZ and MEAN re-tests). Pooled over 16 x 50 = 800 lives")
P("=" * 100)
SEC_ARMS = ["WARY", "FLAT", "FIXED", "HAZr", "MEANr"]
def lives(arm, dl):
    return [l for s in SEEDS for l in DATA[(arm, dl, s)]["lives"]]
def med(x):
    return float(np.median(x)) if len(x) else float("nan")
for dl in DELAYS:
    P(f"\n  delay {dl} (D={DELAYS[dl]}):")
    hdr = ("arm", "dead", "poisD", "starvD", "poisD<300", "poisD<1000", "D<300all", "deadBfMeal", "medDeathStep",
           "meanDeathStep")
    P("  " + " ".join(f"{h:>13s}" for h in hdr))
    for arm in SEC_ARMS:
        L = lives(arm, dl)
        dead = [l for l in L if l["dead"]]
        pd = [l for l in dead if l["death_poison"]]
        P("  " + " ".join(f"{x:>13}" for x in (
            arm, len(dead), len(pd), len(dead) - len(pd),
            sum(1 for l in pd if l["death_step"] < 300), sum(1 for l in pd if l["death_step"] < 1000),
            sum(1 for l in dead if l["death_step"] < 300),
            int(sum(l["dead_before_meal"] for l in L)),
            f"{med([l['death_step'] for l in dead]):.1f}",
            f"{np.mean([l['death_step'] for l in dead]) if dead else float('nan'):.1f}")))
    P("  Median death step: poison deaths / starvation deaths:")
    for arm in SEC_ARMS:
        L = lives(arm, dl)
        pd = [l["death_step"] for l in L if l["dead"] and l["death_poison"]]
        sd = [l["death_step"] for l in L if l["dead"] and not l["death_poison"]]
        P(f"    {arm:6s}: poison {med(pd):.1f} (n {len(pd)}), starvation {med(sd):.1f} (n {len(sd)})")
    hdr = ("arm", "firstMealMed", "firstMealMean", "eFirstMeal", "early_p", "early_s", "early_o", "p_bfSick",
           "rep_p|bit", "rep_s|bit", "fb_p med", "fb_s med", "never_p", "never_s", "ord tko")
    P("  " + " ".join(f"{h:>13s}" for h in hdr))
    for arm in SEC_ARMS:
        L = lives(arm, dl)
        fm = [l["first_meal"] for l in L if l["first_meal"] >= 0]
        bp = [l for l in L if l["first_bite_p"] >= 0]; bs = [l for l in L if l["first_bite_s"] >= 0]
        P("  " + " ".join(f"{x:>13}" for x in (
            arm, f"{med(fm):.1f}", f"{np.mean(fm):.2f}", f"{np.mean([l['e_first_meal'] for l in L]):.2f}",
            f"{np.mean([l['early_p'] for l in L]):.3f}", f"{np.mean([l['early_s'] for l in L]):.3f}",
            f"{np.mean([l['early_o'] for l in L]):.3f}", f"{np.mean([l['poison_before_sick'] for l in L]):.3f}",
            f"{np.mean([l['repeat_p'] for l in bp]):.3f}", f"{np.mean([l['repeat_s'] for l in bs]):.3f}",
            f"{med([l['first_bite_p'] for l in bp]):.1f}", f"{med([l['first_bite_s'] for l in bs]):.1f}",
            len(L) - len(bp), len(L) - len(bs),
            f"{sum(l['took_o'] for l in L) / sum(l['opp_o'] for l in L):.4f}")))
    P("  Mean per life (all lives): repeat_p, repeat_s; poison_before_sick among lives with a poison bite:")
    for arm in SEC_ARMS:
        L = lives(arm, dl)
        bp = [l for l in L if l["bites_p"] > 0]
        P(f"    {arm:6s}: repeat_p {np.mean([l['repeat_p'] for l in L]):.3f} repeat_s {np.mean([l['repeat_s'] for l in L]):.3f}"
          f"  p_before_sick|bitten {np.mean([l['poison_before_sick'] for l in bp]):.3f}"
          f"  ord taken/offered per-brain mean "
          f"{np.mean([sum(l['took_o'] for l in DATA[(arm, dl, s)]['lives']) / sum(l['opp_o'] for l in DATA[(arm, dl, s)]['lives']) for s in SEEDS]):.4f}")
    P("  Poison per 1,000 (per-life mean) in survived vs died lives; early poison bites by outcome:")
    for arm in SEC_ARMS:
        L = lives(arm, dl)
        sv = [1000 * l["bites_p"] / l["t"] for l in L if l["survived"]]
        dd = [1000 * l["bites_p"] / l["t"] for l in L if not l["survived"]]
        P(f"    {arm:6s}: survived {np.mean(sv):.3f} (n {len(sv)}), died {np.mean(dd) if dd else float('nan'):.3f} "
          f"(n {len(dd)}); early poison bites (<300) per life survived {np.mean([l['early_p'] for l in L if l['survived']]):.3f} "
          f"died {np.mean([l['early_p'] for l in L if not l['survived']]) if dd else float('nan'):.3f}")

# paired by seed, WARY vs MEAN (re-test) on death counts
P("\n  Paired by seed (per-brain counts over 50 lives), WARY - MEANr and WARY - HAZr:")
for dl in DELAYS:
    for b in ("MEANr", "HAZr", "FLAT"):
        for name, fn in (("poison deaths", lambda L: sum(l["death_poison"] for l in L)),
                         ("starvation deaths", lambda L: sum(l["dead"] - l["death_poison"] for l in L)),
                         ("poison deaths <300", lambda L: sum(1 for l in L if l["death_poison"] and l["death_step"] < 300)),
                         ("poison deaths <1000", lambda L: sum(1 for l in L if l["death_poison"] and l["death_step"] < 1000)),
                         ("early_p per life", lambda L: np.mean([l["early_p"] for l in L])),
                         ("early_s per life", lambda L: np.mean([l["early_s"] for l in L])),
                         ("early_o per life", lambda L: np.mean([l["early_o"] for l in L])),
                         ("poison_before_sick", lambda L: np.mean([l["poison_before_sick"] for l in L])),
                         ("ord taken/offered", lambda L: sum(l["took_o"] for l in L) / sum(l["opp_o"] for l in L))):
            a = np.array([fn(DATA[("WARY", dl, s)]["lives"]) for s in SEEDS], float)
            c = np.array([fn(DATA[(b, dl, s)]["lives"]) for s in SEEDS], float)
            d = a - c; lb, ub = boot(d)
            P(f"    {dl} WARY-{b:5s} {name:20s}: WARY {a.mean():8.4f} {b} {c.mean():8.4f} diff {d.mean():+8.4f} "
              f"[{lb:+.4f}, {ub:+.4f}] p_down {signflip_p(d, False):.4f} p_up {signflip_p(d, True):.4f}")

# pi over training
P("\n  pi over training (mean over 16 seeds of pi_life at life index; WARY; FLAT yoked; FIXED = 1/3):")
for dl in DELAYS:
    for arm in ("WARY", "FLAT", "FIXED"):
        rows = []
        for i in (0, 10, 25, 50, 100, 150, 200, 250, 300, 340):
            vals = [TL[(arm, dl, s)]["pi_life"][i] for s in SEEDS if len(TL[(arm, dl, s)]["pi_life"]) > i]
            rows.append(f"{i}:{np.mean(vals):.3f}({len(vals)})")
        fin = [TL[(arm, dl, s)]["pi_final"] for s in SEEDS]
        P(f"    {arm:5s} {dl}: " + " ".join(rows) + f"  final {np.mean(fin):.4f}")
    # from log points by step
    for arm in ("WARY",):
        steps = sorted(set(round(e["step"], -5) for s in SEEDS for e in TL[(arm, dl, s)]["log"]))
        byk = {}
        for s in SEEDS:
            for k, e in enumerate(TL[(arm, dl, s)]["log"]):
                byk.setdefault(k, []).append((e["step"], e["pi"]))
        P(f"    {arm} {dl} log points (k: mean step, mean pi): " +
          " ".join(f"{k}:{np.mean([x[0] for x in v]):.0f},{np.mean([x[1] for x in v]):.3f}" for k, v in sorted(byk.items())))
    # last 100 lives average share movement: is pi still rising?
    late = [TL[("WARY", dl, s)]["pi_life"][-1] - TL[("WARY", dl, s)]["pi_life"][max(0, len(TL[("WARY", dl, s)]["pi_life"]) - 101)] for s in SEEDS]
    P(f"    WARY {dl}: pi change over the last 100 lives, mean {np.mean(late):+.4f} (min {min(late):+.4f}, max {max(late):+.4f})")

# per-seed table for the primary
P("\n  Per-seed survival (reading A) WARY / MEAN / HAZ / FLAT / FIXED / SURE, and WARY pi_final:")
for dl in DELAYS:
    P(f"   delay {dl}:")
    cols = {a: M(a, dl, "surv") for a in ("WARY", "MEAN", "HAZ", "FLAT", "FIXED", "SURE")}
    for i, s in enumerate(SEEDS):
        P(f"    seed {s:2d}: " + " ".join(f"{a} {cols[a][i]:.2f}" for a in cols) + f"  pi {PI[dl][i]:.3f}")
