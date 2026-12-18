"""V2-30f blind recompute (independent checker).

Written from questions.md + amendment.md and the raw output files only.
Not opened: analyse_v230f.py, analysis.json, findings*, roundtable*, council*, checks*, other recompute_* files.

Run: python D:/mindlab/brain_v2/V230f/recompute_v230f_blind.py
"""
import json
import os
from collections import Counter
from itertools import product

import numpy as np

ROOT = "D:/mindlab/brain_v2"
F = ROOT + "/V230f/output"
E = ROOT + "/V230e/output"
DD = ROOT + "/V230d/output"
SEEDS = list(range(1, 17))
DELAY = {"S": 14, "L": 42}
NBOOT = 100000
RNG_SEED = 230618

problems = []


def note(msg):
    problems.append(msg)
    print("  PROBLEM:", msg)


def load(path):
    with open(path) as fh:
        return json.load(fh)


# ---------------------------------------------------------------- files
def test_path(kind, arm, d, s):
    if kind == "new":
        return f"{F}/test/{arm}-{d}_{s}.json"
    if kind == "retest_mix":
        return f"{F}/retest_mix/WARY-{d}_{s}.json"
    if kind == "retest_one":
        return f"{F}/retest_one/WARY-{d}_{s}.json"
    if kind == "haz_mix":
        return f"{E}/test/HAZ-{d}_{s}.json"
    raise ValueError(kind)


ARMS = {
    # name: (kind, arm-label-in-file-prefix, expected header arm)
    "TRUST-MIX": ("new", "TRUSTX", "TRUSTX"),
    "WARY-MIX": ("retest_mix", None, "WARY"),
    "HAZ-MIX": ("haz_mix", None, "HAZ"),
    "TRUST-ONE": ("new", "TRUST", "TRUST"),
    "WARY-ONE": ("retest_one", None, "WARY"),
}

print("=" * 78)
print("V2-30f blind recompute")
print("=" * 78)
print("\n## 1. Data checks")

data = {}  # (armname, d, s) -> list of lives
for name, (kind, arm, hdr) in ARMS.items():
    for d in DELAY:
        for s in SEEDS:
            p = test_path(kind, arm, d, s)
            if not os.path.exists(p):
                note(f"missing {p}")
                continue
            j = load(p)
            if j.get("arm") != f"{hdr}-{d}":
                note(f"{p}: header arm {j.get('arm')} != {hdr}-{d}")
            if j.get("seed") != s:
                note(f"{p}: header seed {j.get('seed')} != {s}")
            if j.get("D") != DELAY[d]:
                note(f"{p}: header D {j.get('D')} != {DELAY[d]}")
            L = j["lives"]
            if len(L) != 50:
                note(f"{p}: {len(L)} lives")
            # (the header's safe_passup_opp is not the sum of per-life opp_s or passup_opp: a different,
            #  undocumented measure, so it is not used or checked here)
            data[(name, d, s)] = L
print(f"  test files loaded: {len(data)} (expected {len(ARMS) * 2 * 16})")

# per-life consistency
NEEDED = ["t", "survived", "bites_s", "bites_p", "bites_b", "meals", "opp_s", "took_s", "low_steps", "death_starve"]
n_life = 0
tmax = Counter()
for (name, d, s), L in data.items():
    for i, l in enumerate(L):
        n_life += 1
        tag = f"{name} {d}{s} life {i}"
        for k in NEEDED:
            if k not in l and not (name == "HAZ-MIX" and k in ("low_steps",)):
                note(f"{tag}: field {k} missing")
        if l["survived"] not in (0, 1, 0.0, 1.0):
            note(f"{tag}: survived={l['survived']}")
        if l["t"] <= 0:
            note(f"{tag}: t={l['t']}")
        if l["survived"] == 1:
            tmax[l["t"]] += 1
        for a, b in [("took_s", "opp_s"), ("took_s", "bites_s"), ("took_p", "opp_p"), ("took_b", "opp_b"),
                     ("took_p", "bites_p"), ("took_b", "bites_b")]:
            if a in l and b in l and l[a] > l[b]:
                note(f"{tag}: {a}={l[a]} > {b}={l[b]}")
        if "opp_s0" in l:
            if l["took_s0"] > l["opp_s0"]:
                note(f"{tag}: took_s0 > opp_s0")
            if l["opp_s0"] > l["opp_s"]:
                note(f"{tag}: opp_s0 > opp_s")
            if l["took_s0"] > l["took_s"]:
                note(f"{tag}: took_s0 > took_s")
        if "low_steps" in l and l["low_steps"] > l["t"]:
            note(f"{tag}: low_steps > t")
        if "prem_p" in l and l["prem_p"] > l["bites_p"]:
            note(f"{tag}: prem_p > bites_p")
        if l["death_starve"] > 1 - l["survived"] + 1e-9:
            note(f"{tag}: starved but survived")
        if l["bites_s"] + l["bites_p"] + l["bites_b"] > l["meals"]:
            note(f"{tag}: food bites exceed meals")
print(f"  lives checked: {n_life}; t of survived lives: {dict(tmax)}")

# world check: MIX arms have bad food, one-poison arms have none
for name in ARMS:
    tot_b = sum(l["bites_b"] for (n, d, s), L in data.items() if n == name for l in L)
    tot_ob = sum(l.get("opp_b", 0) for (n, d, s), L in data.items() if n == name for l in L)
    print(f"  {name:10s}: total bad-food bites {tot_b:.0f}, bad-food offers {tot_ob:.0f}")

# same lands across arms (within a world, per delay and seed) and across worlds
same_mix = same_one = same_cross = 0
for d in DELAY:
    for s in SEEDS:
        lands = {n: [l["land"] for l in data[(n, d, s)]] for n in ARMS if (n, d, s) in data}
        if lands["TRUST-MIX"] == lands["WARY-MIX"] == lands["HAZ-MIX"]:
            same_mix += 1
        else:
            note(f"lands differ in MIX world {d}{s}")
        if lands["TRUST-ONE"] == lands["WARY-ONE"]:
            same_one += 1
        else:
            note(f"lands differ in one-poison world {d}{s}")
        if lands["TRUST-MIX"] == lands["TRUST-ONE"]:
            same_cross += 1
print(f"  same 50 lands across MIX arms (TRUSTX, WARY retest, HAZ V2-30e): {same_mix}/32 delay-seeds")
print(f"  same 50 lands across one-poison arms (TRUST, WARY retest): {same_one}/32")
print(f"  (info) MIX lands == one-poison lands: {same_cross}/32")
all_lands = set(l["land"] for L in data.values() for l in L)
print(f"  distinct lands overall: {len(all_lands)}")

# files besides tests
for arm in ("TRUSTX", "TRUST"):
    for d in DELAY:
        for s in SEEDS:
            for p in (f"{F}/adult/{arm}-{d}_{s}.npz", f"{F}/adult/trainlog_{arm}-{d}_{s}.json"):
                if not os.path.exists(p):
                    note(f"missing {p}")
print("  adult npz + trainlogs for TRUSTX/TRUST: checked present")


# ---------------------------------------------------------------- per-brain pooled measures
def brain(L):
    T = sum(l["t"] for l in L)
    out = {
        "surv": np.mean([l["survived"] for l in L]),
        "safe": 1000.0 * sum(l["bites_s"] for l in L) / T,
        "poison": 1000.0 * sum(l["bites_p"] for l in L) / T,
        "bad": 1000.0 * sum(l["bites_b"] for l in L) / T,
        "meals": 1000.0 * sum(l["meals"] for l in L) / T,
        "took": sum(l["took_s"] for l in L) / max(1, sum(l["opp_s"] for l in L)),
        "starve": sum(l["death_starve"] for l in L),
        "T": T,
    }
    if all("low_steps" in l for l in L):
        out["low"] = sum(l["low_steps"] for l in L) / T
    if all("opp_s0" in l for l in L):
        o0 = sum(l["opp_s0"] for l in L)
        out["took0"] = sum(l["took_s0"] for l in L) / o0 if o0 else float("nan")
        o1 = sum(l["opp_s"] - l["opp_s0"] for l in L)
        out["took1"] = sum(l["took_s"] - l["took_s0"] for l in L) / o1 if o1 else float("nan")
    if all("prem_p" in l for l in L):
        out["prem_p"] = sum(l["prem_p"] for l in L)
    # per-life (unpooled) safe rate, for the alternative reading
    out["safe_perlife"] = np.mean([1000.0 * l["bites_s"] / l["t"] for l in L])
    return out


B = {k: brain(v) for k, v in data.items()}


def vec(name, d, key):
    return np.array([B[(name, d, s)][key] for s in SEEDS], dtype=float)


rng = np.random.default_rng(RNG_SEED)
IDX = rng.integers(0, 16, size=(NBOOT, 16))


def boot_means(x):
    return x[IDX].mean(axis=1)


def signflip_p(x):
    """exact one-sided p: share of 2^16 sign patterns with mean >= observed (higher = TRUST better)."""
    obs = x.mean()
    signs = np.array(list(product([1.0, -1.0], repeat=len(x))))
    m = (signs * x).mean(axis=1)
    return float(np.mean(m >= obs - 1e-12))


def tbound(x, side):
    from math import sqrt
    t95 = 1.7530503556925547  # t(0.95, df=15)
    se = x.std(ddof=1) / sqrt(len(x))
    return x.mean() - t95 * se if side == "lo" else x.mean() + t95 * se


# ---------------------------------------------------------------- per-arm means
print("\n## 2. Per-arm means over 16 brains (pooled per brain, then mean over seeds)")
hdr = f"{'arm':10s} {'D':>3s} {'surv':>6s} {'safe/1k':>8s} {'pois/1k':>8s} {'bad/1k':>7s} {'meal/1k':>8s} {'took_s':>7s} {'low%':>6s} {'starve':>7s} {'took0':>6s} {'took1':>6s} {'prem_p':>6s}"
print(hdr)
for d in DELAY:
    for name in ARMS:
        r = [B[(name, d, s)] for s in SEEDS]

        def m(k):
            v = [x[k] for x in r if k in x]
            return np.nanmean(v) if len(v) == 16 else float("nan")
        print(f"{name:10s} {DELAY[d]:3d} {m('surv'):6.3f} {m('safe'):8.3f} {m('poison'):8.3f} {m('bad'):7.3f} "
              f"{m('meals'):8.2f} {m('took'):7.3f} {100*m('low'):6.2f} {m('starve'):7.3f} {m('took0'):6.3f} {m('took1'):6.3f} {m('prem_p'):6.2f}")
print("  (starve = starvation deaths per brain of 50 lives; low% = share of living steps with low_steps flag;")
print("   took0/took1 = safe taken when offered at n_c=0 / n_c>=1, pooled; prem_p = premature-trust poison bites per brain)")
print("  Totals of starvation deaths over 16 brains x 50 lives:")
for d in DELAY:
    print("   ", DELAY[d], {n: int(sum(B[(n, d, s)]["starve"] for s in SEEDS)) for n in ARMS})

# ---------------------------------------------------------------- learned window
print("\n## 3. Learned window w (trainlog field 'w_final'), and an independent recompute of w from 'gaps'")


def w_rule(gaps):
    """A1 rule: longest gap recorded >= 5 times in the last 100, plus 1, at most 200;
    200 until 20 gaps recorded; none recorded 5 times: 200."""
    if len(gaps) < 20:
        return 200
    last = gaps[-100:]
    c = Counter(last)
    rec = [g for g, n in c.items() if n >= 5]
    if not rec:
        return 200
    return min(200, max(rec) + 1)


W = {}
for arm, world in (("TRUSTX", "MIX"), ("TRUST", "ONE")):
    for d in DELAY:
        ws, wr, mism = [], [], []
        for s in SEEDS:
            tl = load(f"{F}/adult/trainlog_{arm}-{d}_{s}.json")
            if tl.get("D") != DELAY[d]:
                note(f"trainlog {arm}-{d}_{s}: D={tl.get('D')}")
            if tl.get("trust") is not True:
                note(f"trainlog {arm}-{d}_{s}: trust={tl.get('trust')}")
            exp_world = "MIX" if world == "MIX" else None
            if exp_world and tl.get("world") != exp_world:
                note(f"trainlog {arm}-{d}_{s}: world={tl.get('world')}")
            if world == "ONE" and tl.get("world") == "MIX":
                note(f"trainlog {arm}-{d}_{s}: world=MIX in one-poison arm")
            w = tl["w_final"]
            ws.append(w)
            r = w_rule(tl["gaps"])
            wr.append(r)
            if r != w:
                mism.append((s, w, r, len(tl["gaps"])))
            if tl["w_life"][-1] != w:
                note(f"trainlog {arm}-{d}_{s}: w_life[-1]={tl['w_life'][-1]} != w_final={w}")
        W[(arm, d)] = ws
        print(f"  {arm:6s} D={DELAY[d]:2d} world={tl.get('world')}: mean w = {np.mean(ws):.2f}; per seed {ws}")
        print(f"         w recomputed from gaps by the A1 rule matches w_final in {16 - len(mism)}/16"
              + (f"; mismatches (seed, w_final, rule, n_gaps): {mism}" if mism else ""))
        print(f"         gaps list lengths: {sorted(set(len(load(f'{F}/adult/trainlog_{arm}-{d}_{s}.json')['gaps']) for s in SEEDS))}")

# ---------------------------------------------------------------- primary + guards
print("\n## 4. Primary and guards (paired by seed; bootstrap over seeds, "
      f"{NBOOT} resamples, percentile; one-sided 95% bound = 5th/95th percentile)")

res = {}
for d in DELAY:
    D = DELAY[d]
    print(f"\n### Delay {D}")
    tm, wm, hm = (lambda k: vec("TRUST-MIX", d, k)), (lambda k: vec("WARY-MIX", d, k)), (lambda k: vec("HAZ-MIX", d, k))
    to, wo = (lambda k: vec("TRUST-ONE", d, k)), (lambda k: vec("WARY-ONE", d, k))

    x = tm("safe") - wm("safe")
    bm = boot_means(x)
    p = signflip_p(x)
    r = {"diff": x.mean(), "ci": (np.percentile(bm, 2.5), np.percentile(bm, 97.5)), "lo5": np.percentile(bm, 5),
         "plus": int((x > 0).sum()), "minus": int((x < 0).sum()), "zero": int((x == 0).sum()), "p": p}
    print(f"  PRIMARY safe/1k TRUST-MIX - WARY-MIX: mean {x.mean():+.4f}, 95% CI [{r['ci'][0]:+.4f}, {r['ci'][1]:+.4f}], "
          f"+{r['plus']} / -{r['minus']} / ={r['zero']}, exact sign-flip p (one-sided) = {p:.6f}")
    print(f"     per seed: {np.round(x, 3).tolist()}")
    print(f"     TRUST-MIX mean {tm('safe').mean():.4f}, WARY-MIX mean {wm('safe').mean():.4f}")
    xpl = tm("safe_perlife") - wm("safe_perlife")
    print(f"     (alt, per-life rates, not the plan's reading) mean {xpl.mean():+.4f}, sign-flip p {signflip_p(xpl):.6f}")

    g = {}

    def lower(x):
        return np.percentile(boot_means(x), 5)

    def upper(x):
        return np.percentile(boot_means(x), 95)

    # guard 1
    x1 = tm("surv") - wm("surv")
    g["1 survival MIX (lo > -0.03)"] = (x1.mean(), lower(x1), tbound(x1, "lo"), lower(x1) > -0.03)
    # guard 2
    for k in ("poison", "bad"):
        xc = tm(k) - 1.25 * wm(k)
        xa = tm(k) - wm(k)
        g[f"2 {k} MIX: TRUST-1.25xWARY (hi < 0)"] = (xc.mean(), upper(xc), tbound(xc, "hi"), upper(xc) < 0)
        g[f"2 {k} MIX: abs diff (info)"] = (xa.mean(), upper(xa), tbound(xa, "hi"), None)
        g[f"2 {k} MIX: ratio of means (info)"] = (tm(k).mean() / wm(k).mean(), None, None, None)
    # guard 3
    x3 = to("surv") - wo("surv")
    g["3 survival ONE (lo > -0.03)"] = (x3.mean(), lower(x3), tbound(x3, "lo"), lower(x3) > -0.03)
    x3p = to("poison") - 1.25 * wo("poison")
    g["3 poison ONE: TRUST-1.25xWARY (hi < 0)"] = (x3p.mean(), upper(x3p), tbound(x3p, "hi"), upper(x3p) < 0)
    x3a = to("poison") - wo("poison")
    g["3 poison ONE: abs diff (info)"] = (x3a.mean(), upper(x3a), tbound(x3a, "hi"), None)
    # guard 4
    x4 = tm("took") - wm("took")
    g["4 safe taken when offered MIX (lo > 0)"] = (x4.mean(), lower(x4), tbound(x4, "lo"), lower(x4) > 0)
    # guard 6
    x6 = tm("low") - 1.25 * wm("low")
    g["6a low-energy share MIX: TRUST-1.25xWARY (hi < 0)"] = (x6.mean(), upper(x6), tbound(x6, "hi"), upper(x6) < 0)
    x6a = tm("low") - wm("low")
    g["6a low-energy share MIX: abs diff (info)"] = (x6a.mean(), upper(x6a), tbound(x6a, "hi"), None)
    x6b = tm("starve") - wm("starve")
    g["6b starvation deaths/brain MIX (hi < +1)"] = (x6b.mean(), upper(x6b), tbound(x6b, "hi"), upper(x6b) < 1)
    # guard 5 (practical size)
    T_, W_, H_ = tm("safe").mean(), wm("safe").mean(), hm("safe").mean()
    rec = (T_ - W_) / (H_ - W_) if H_ != W_ else float("nan")
    # alternative: pool every life across all 16 brains
    def allpool(name, k="bites_s"):
        Ls = [l for s in SEEDS for l in data[(name, d, s)]]
        return 1000.0 * sum(l[k] for l in Ls) / sum(l["t"] for l in Ls)
    T2, W2, H2 = allpool("TRUST-MIX"), allpool("WARY-MIX"), allpool("HAZ-MIX")
    rec2 = (T2 - W2) / (H2 - W2)
    g["5 practical size: share of WARY deficit vs HAZ recovered (>= 0.25)"] = (rec, None, None, rec >= 0.25)
    print(f"  guard 5 inputs (mean of per-brain pooled): TRUST {T_:.4f}, WARY {W_:.4f}, HAZ-MIX {H_:.4f}; "
          f"deficit {H_ - W_:.4f}, gain {T_ - W_:.4f}, recovered {rec:.4f}")
    print(f"  guard 5 alt (all lives pooled across brains): TRUST {T2:.4f}, WARY {W2:.4f}, HAZ {H2:.4f}; recovered {rec2:.4f}")

    print(f"  {'guard':62s} {'mean':>9s} {'boot bound':>11s} {'t bound':>9s} pass")
    for k, (mn, bb, tb, ok) in g.items():
        bb_s = f"{bb:+11.4f}" if bb is not None else " " * 11
        tb_s = f"{tb:+9.4f}" if tb is not None else " " * 9
        print(f"  {k:62s} {mn:+9.4f} {bb_s} {tb_s} {'' if ok is None else ('PASS' if ok else 'FAIL')}")
    for k, xx in (("guard1 surv diff", x1), ("guard2 poison T-1.25W", tm("poison") - 1.25 * wm("poison")),
                  ("guard2 bad T-1.25W", tm("bad") - 1.25 * wm("bad")), ("guard3 surv diff", x3),
                  ("guard3 poison T-1.25W", x3p), ("guard4 took diff", x4), ("guard6a low T-1.25W", x6),
                  ("guard6b starve diff", x6b)):
        print(f"     per seed {k}: {np.round(xx, 4).tolist()}")
    wmean = np.mean(W[("TRUSTX", d)])
    res[d] = {"p": p, "guards": {k: v[3] for k, v in g.items() if v[3] is not None}, "wmean": wmean,
              "wmean_one": np.mean(W[("TRUST", d)]), "x": x}

# ---------------------------------------------------------------- Holm + verdict
print("\n## 5. Holm over the two delays and verdict")
ps = sorted(((res[d]["p"], d) for d in DELAY))
m = len(ps)
holm = {}
running = 0.0
for i, (p, d) in enumerate(ps):
    adj = min(1.0, (m - i) * p)
    running = max(running, adj)
    holm[d] = running
for d in DELAY:
    D = DELAY[d]
    prim = holm[d] < 0.05
    gfail = [k for k, ok in res[d]["guards"].items() if not ok]
    wok = res[d]["wmean"] <= 150
    yes = prim and not gfail and wok
    print(f"  D={D}: raw p {res[d]['p']:.6f}, Holm-adjusted p {holm[d]:.6f} -> primary {'PASS' if prim else 'FAIL'}; "
          f"mean w (MIX) {res[d]['wmean']:.2f} ({'ok' if wok else 'NO: above 150'}); mean w (one-poison) {res[d]['wmean_one']:.2f}; "
          f"guards failed: {gfail if gfail else 'none'}")
    print(f"        VERDICT D={D}: {'YES' if yes else 'NO'}")

# ---------------------------------------------------------------- reuse check
print("\n## 6. Reuse check: brains rerun in output/repro vs the reused brains (number for number)")
for rep, src_dir, src in (("WARYX", E + "/adult", "WARY"), ("WARY", DD + "/adult", "WARY")):
    for d in DELAY:
        for s in (1, 2):
            a = np.load(f"{F}/repro/{rep}-{d}_{s}.npz")
            b = np.load(f"{src_dir}/{src}-{d}_{s}.npz")
            same_keys = sorted(a.files) == sorted(b.files)
            nd, nel, maxdiff = 0, 0, 0.0
            for k in a.files:
                if k not in b.files:
                    continue
                x, y = a[k], b[k]
                if x.shape != y.shape:
                    nd += x.size
                    continue
                nel += x.size
                ne = int(np.sum(x != y))
                nd += ne
                if ne:
                    maxdiff = max(maxdiff, float(np.max(np.abs(x.astype(float) - y.astype(float)))))
            print(f"  repro/{rep}-{d}_{s}.npz vs {os.path.relpath(src_dir, ROOT).replace(os.sep, '/')}/{src}-{d}_{s}.npz: "
                  f"keys same {same_keys}, {nel} numbers, {nd} differ, max |diff| {maxdiff:g} -> "
                  f"{'BIT-EXACT' if same_keys and nd == 0 else 'DIFFERENT'}")
            tl = load(f"{F}/repro/trainlog_{rep}-{d}_{s}.json")
            print(f"     repro trainlog: trust={tl.get('trust')}, world={tl.get('world')}, D={tl.get('D')}, "
                  f"w_final={tl.get('w_final')}, pi_final={tl.get('pi_final')}, machine={tl.get('machine')}")

print("\n## 7. Data problems found:", len(problems))
for p in problems:
    print("  -", p)
