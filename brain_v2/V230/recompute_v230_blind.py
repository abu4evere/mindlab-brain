# V2-30 blind recompute (17 Dec 2026). Reads only raw data; writes nothing.
import json, os, itertools, math
import numpy as np

R30 = r"D:\mindlab\brain_v2\V230\output"
R29 = r"D:\mindlab\brain_v2\V229b\output"
SEEDS = list(range(1, 17))
DEL = {"S": 14, "L": 42}
ARMS = ["HAZ", "BLAME", "RAND", "OLD"]
B = 10000

def jl(p):
    with open(p) as f:
        return json.load(f)

def P(*a):
    print(*a)

# ---------------------------------------------------------------- data checks
P("=== DATA CHECKS")
for sub in ["adult", "test", "repro", "logs"]:
    P(sub, len(os.listdir(os.path.join(R30, sub))), "files")
T = {}
nan_count = 0
lands_ref = None
for a in ARMS:
    for d in DEL:
        for s in SEEDS:
            t = jl(os.path.join(R30, "test", f"{a}-{d}_{s}.json"))
            assert t["arm"] == f"{a}-{d}" and t["seed"] == s and t["D"] == DEL[d], (a, d, s)
            assert len(t["lives"]) == 50, (a, d, s)
            lands = [L["land"] for L in t["lives"]]
            if lands_ref is None:
                lands_ref = lands
            assert lands == lands_ref, (a, d, s)
            for L in t["lives"]:
                for k, v in L.items():
                    if isinstance(v, float) and not math.isfinite(v):
                        nan_count += 1
            T[(a, d, s)] = t
P("tests loaded:", len(T), "| all 50 lives, all lands", lands_ref[0], "..", lands_ref[-1],
  "same order:", lands_ref == list(range(910001, 910051)), "| NaN/inf values:", nan_count)
# adult brains/trainlogs
TL = {}
for a in ["BLAME", "RAND", "OLD"]:
    for d in DEL:
        for s in SEEDS:
            z = np.load(os.path.join(R30, "adult", f"{a}-{d}_{s}.npz"))
            for k in z.files:
                assert np.all(np.isfinite(z[k])), (a, d, s, k)
            tl = jl(os.path.join(R30, "adult", f"trainlog_{a}-{d}_{s}.json"))
            assert tl["log"][-1]["step"] == 1000000
            TL[(a, d, s)] = tl
for d in DEL:
    for s in SEEDS:
        TL[("HAZ", d, s)] = jl(os.path.join(R29, "adult", f"trainlog_HAZ-{d}_{s}.json"))
P("adult npz all finite; all trainlogs reach step 1,000,000")
# internal consistency of fields
bad = 0
for key, t in T.items():
    for L in t["lives"]:
        if L["meals"] != L["bites_p"] + L["bites_s"] + L["n_ord"]: bad += 1
        if abs(L["poison_per_1000"] - 1000 * L["bites_p"] / L["t"]) > 1e-9: bad += 1
        if L["took_p"] != sum(L[f"took_p_{w}_{b}"] for w in ["own", "rfx"] for b in ["ge150", "125_150", "100_125", "80_100", "lt80"]): bad += 1
        if L["opp_p"] != sum(L[f"opp_p_{w}_{b}"] for w in ["own", "rfx"] for b in ["ge150", "125_150", "100_125", "80_100", "lt80"]): bad += 1
P("field consistency problems (meals = p+s+ord, rate = 1000 p/t, band sums = totals):", bad)

# ---------------------------------------------------------------- reuse check
P("\n=== REUSE CHECK")
for d in DEL:
    for s in [1, 2]:
        a = np.load(os.path.join(R30, "repro", f"HAZ-{d}_{s}.npz"))
        b = np.load(os.path.join(R29, "adult", f"HAZ-{d}_{s}.npz"))
        same = set(a.files) == set(b.files) and all(a[k].dtype == b[k].dtype and a[k].shape == b[k].shape and a[k].tobytes() == b[k].tobytes() for k in a.files)
        la = jl(os.path.join(R30, "repro", f"trainlog_HAZ-{d}_{s}.json"))
        lb = jl(os.path.join(R29, "adult", f"trainlog_HAZ-{d}_{s}.json"))
        strip = lambda L: [{k: v for k, v in e.items() if k != "seconds"} for e in L["log"]]
        P(f"HAZ-{d}_{s}: arrays bit-identical={same}; trainlog (minus seconds) identical={strip(la) == strip(lb)}, lives {la['lives']} vs {lb['lives']}")
nfiles = 0; nfields = 0; ndiff = 0; diffs = []
for d in DEL:
    for s in SEEDS:
        new = T[("HAZ", d, s)]; old = jl(os.path.join(R29, "test", f"HAZ-{d}_{s}.json"))
        nfiles += 1
        for k, v in old.items():
            if k == "lives": continue
            nfields += 1
            if k not in new or new[k] != v:
                ndiff += 1; diffs.append((d, s, k, v, new.get(k)))
        assert len(old["lives"]) == 50
        for Lo, Ln in zip(old["lives"], new["lives"]):
            for k, v in Lo.items():
                nfields += 1
                if k not in Ln or Ln[k] != v:
                    ndiff += 1; diffs.append((d, s, "life:" + k, v, Ln.get(k)))
P(f"HAZ re-tests vs V2-29b tests: {nfiles} files, {nfields} shared values compared, {ndiff} differ")
for x in diffs[:10]: P("  diff", x)

# ---------------------------------------------------------------- per-brain measures
def brain(t):
    Ls = t["lives"]
    m = lambda k: float(np.mean([L[k] for L in Ls]))
    S = lambda k: float(sum(L[k] for L in Ls))
    steps = S("t")
    out = {
        "poison": m("poison_per_1000"),
        "safe": m("safe_per_1000"),
        "ord": float(np.mean([1000 * L["n_ord"] / L["t"] for L in Ls])),
        "meals": m("meals_per_1000"),
        "surv": m("survived"),
        "sick": m("sick_per_1000"),
        "tko": S("took_p") / S("opp_p") if S("opp_p") > 0 else np.nan,
        # pooled-rate sensitivity
        "poison_pool": 1000 * S("bites_p") / steps,
        "safe_pool": 1000 * S("bites_s") / steps,
        "ord_pool": 1000 * S("n_ord") / steps,
        "meals_pool": 1000 * S("meals") / steps,
        "share": S("bites_p") / (S("bites_p") + S("bites_s")),
        "reflex_share": 1 - S("bites_own") / S("bites_all_v230"),
        "home": t["home_survival"],
    }
    return out

M = {k: brain(t) for k, t in T.items()}
def vec(a, d, k): return np.array([M[(a, d, s)][k] for s in SEEDS])

SIGNS = np.array(list(itertools.product([1, -1], repeat=16)), dtype=float)  # 65536 x 16
def signflip_lower(x):
    obs = x.mean()
    null = (SIGNS * x).mean(1)  # all 2^16 sign flips of the observed differences
    return float(np.mean(null <= obs + 1e-12))

def boot(x):
    rng = np.random.default_rng(0)
    idx = rng.integers(0, len(x), size=(B, len(x)))
    return x[idx].mean(1)

def ci2(x):
    bm = boot(x); return float(np.percentile(bm, 2.5)), float(np.percentile(bm, 97.5))
def lo1(x): return float(np.percentile(boot(x), 5))
def hi1(x): return float(np.percentile(boot(x), 95))

# ---------------------------------------------------------------- blame steps per life (NOT TESTABLE rule)
P("\n=== BLAME STEPS PER LIFE IN TRAINING (final log)")
bsl = {}
for a in ["BLAME", "RAND", "OLD"]:
    for d in DEL:
        per = []; extra = []
        for s in SEEDS:
            tl = TL[(a, d, s)]; f = tl["log"][-1]["blame"]
            per.append(f["blame_steps"] / tl["lives"])
            extra.append((f["sick_seen"] / tl["lives"], f["candidates"] / max(f["blame_steps"], 1),
                          f["weight_sum"] / max(f["blame_steps"], 1), f["clip_hits"] / max(f["blame_steps"], 1),
                          f["grad_norm_sum"] / max(f["blame_steps"], 1), f["reward_not_negative"] / max(f["sick_seen"], 1),
                          f["no_candidate"] / max(f["sick_seen"], 1)))
        per = np.array(per); ex = np.array(extra).mean(0)
        bsl[(a, d)] = per
        P(f"{a}-{d} (D{DEL[d]}): blame steps/life mean {per.mean():.2f} (min {per.min():.2f}, max {per.max():.2f}); "
          f"sick/life {ex[0]:.2f}; candidates/step {ex[1]:.2f}; weight sum/step {ex[2]:.3f}; clip share {ex[3]:.3f}; "
          f"grad norm/step {ex[4]:.2f}; reward-not-negative share {ex[5]:.3f}; no-candidate share {ex[6]:.3f}")
for d in DEL:
    b = np.array([TL[("BLAME", d, s)]["log"][-1]["blame"]["blame_steps"] for s in SEEDS])
    r = np.array([TL[("RAND", d, s)]["log"][-1]["blame"]["blame_steps"] for s in SEEDS])
    P(f"D{DEL[d]}: BLAME vs RAND total blame steps equal per seed? {np.array_equal(b, r)} (they live different lives, so not expected)")

# ---------------------------------------------------------------- primary + guards
P("\n=== PRIMARY AND GUARDS (rates = mean of per-life rates, V2-29's way)")
res = {}
pvals = {}
for d in DEL:
    x = vec("BLAME", d, "poison") - vec("HAZ", d, "poison")
    pvals[d] = signflip_lower(x)
    res[d] = {"x": x}
order = sorted(DEL, key=lambda d: pvals[d])
holm = {}
alive = True
for i, d in enumerate(order):
    thr = 0.05 / (2 - i)
    holm[d] = alive and pvals[d] <= thr
    alive = holm[d]
    P(f"Holm step {i+1}: D{DEL[d]} p={pvals[d]:.6f} threshold {thr:.3f} -> {'pass' if holm[d] else 'fail'}")

for d in DEL:
    D = DEL[d]
    P(f"\n--- delay {D}")
    hp = vec("HAZ", d, "poison"); bp = vec("BLAME", d, "poison"); x = bp - hp
    c = ci2(x)
    P(f"poison/1000: HAZ {hp.mean():.3f}, BLAME {bp.mean():.3f}, diff {x.mean():.3f} [95% CI {c[0]:.3f}, {c[1]:.3f}], "
      f"one-sided upper {hi1(x):.3f}; seeds lower {int((x<0).sum())}/16; sign-flip p {pvals[d]:.6f}; Holm {'pass' if holm[d] else 'fail'}")
    red = -x.mean() / hp.mean()
    se = red >= 0.10
    P(f"smallest effect: reduction {100*red:.1f}% of HAZ mean (need >= 10%) -> {'pass' if se else 'fail'}")
    g = {}
    for i, k in enumerate(["safe", "ord", "meals"], 1):
        h = vec("HAZ", d, k); bb = vec("BLAME", d, k); xx = bb - h
        lb = lo1(xx); thr = -0.2 * h.mean()
        g[i] = lb > thr
        P(f"guard {i} {k}/1000: HAZ {h.mean():.3f} BLAME {bb.mean():.3f} diff {xx.mean():.3f}, lower {lb:.3f} vs {thr:.3f} -> {'pass' if g[i] else 'fail'}")
    h = vec("HAZ", d, "tko"); bb = vec("BLAME", d, "tko"); xx = bb - h; ub = hi1(xx)
    g[4] = ub < 0
    P(f"guard 4 taken/offered: HAZ {h.mean():.4f} BLAME {bb.mean():.4f} diff {xx.mean():.4f}, upper {ub:.4f} -> {'pass' if g[4] else 'fail'}")
    rr = vec("RAND", d, "poison"); xx = bp - rr; ub = hi1(xx)
    g[5] = ub < 0
    P(f"guard 5 BLAME-RAND poison/1000: RAND {rr.mean():.3f} diff {xx.mean():.3f}, upper {ub:.3f} -> {'pass' if g[5] else 'fail'}")
    h = vec("HAZ", d, "surv"); bb = vec("BLAME", d, "surv"); xx = bb - h; lb = lo1(xx)
    g[6] = lb > -0.03
    P(f"guard 6 survival: HAZ {h.mean():.4f} BLAME {bb.mean():.4f} diff {xx.mean():.4f}, lower {lb:.4f} vs -0.03 -> {'pass' if g[6] else 'fail'}")
    surv_pt = xx.mean()
    nt = bsl[("BLAME", d)].mean() < 20
    P(f"NOT TESTABLE rule: BLAME blame steps per life {bsl[('BLAME', d)].mean():.2f} < 20 -> {nt}")
    others = holm[d] and se and all(g[i] for i in range(1, 6))
    if nt:
        v = "NOT TESTABLE"
    elif others and g[6]:
        v = "YES"
    elif others and not g[6] and surv_pt >= 0:
        v = "INCONCLUSIVE"
    else:
        v = "NO"
    P(f"rules if NOT TESTABLE were ignored: primary&effect&guards1-5 {others}, guard 6 {g[6]}, survival point {surv_pt:+.4f}")
    P(f"VERDICT D{D}: {v}")
    # pooled sensitivity
    hpp = vec("HAZ", d, "poison_pool"); bpp = vec("BLAME", d, "poison_pool"); xp = bpp - hpp
    P(f"sensitivity (pooled rate 1000*sum bites/sum steps): diff {xp.mean():.3f} [{ci2(xp)[0]:.3f}, {ci2(xp)[1]:.3f}], p {signflip_lower(xp):.6f}, reduction {-100*xp.mean()/hpp.mean():.1f}%")
    for i, k in enumerate(["safe_pool", "ord_pool", "meals_pool"], 1):
        h = vec("HAZ", d, k); xx = vec("BLAME", d, k) - h
        P(f"  pooled guard {i}: lower {lo1(xx):.3f} vs {-0.2*h.mean():.3f}")
    xx = vec("BLAME", d, "poison_pool") - vec("RAND", d, "poison_pool")
    P(f"  pooled guard 5: upper {hi1(xx):.3f}")

# ---------------------------------------------------------------- secondaries
P("\n=== SECONDARIES (diff mean [95% two-sided bootstrap])")
meas = ["poison", "safe", "ord", "meals", "tko", "surv", "sick", "share", "reflex_share", "home"]
for d in DEL:
    P(f"\n--- delay {DEL[d]}")
    P("arm means: " + "; ".join(f"{a}: " + ", ".join(f"{k} {vec(a, d, k).mean():.4f}" for k in meas) for a in ARMS))
    for a, b in [("BLAME", "OLD"), ("RAND", "HAZ"), ("OLD", "HAZ"), ("BLAME", "HAZ")]:
        for k in meas:
            xx = vec(a, d, k) - vec(b, d, k); c = ci2(xx)
            P(f"{a}-{b} {k}: {xx.mean():+.4f} [{c[0]:+.4f}, {c[1]:+.4f}]")

P("\n=== SMART OR RIGID: poison taken/offered by energy band (pooled counts over 16 seeds x 50 lives)")
bands = ["ge150", "125_150", "100_125", "80_100", "lt80"]
for d in DEL:
    P(f"\n--- delay {DEL[d]}")
    for w in ["own", "rfx"]:
        for bnd in bands:
            row = []
            for a in ARMS:
                tk = sum(L[f"took_p_{w}_{bnd}"] for s in SEEDS for L in T[(a, d, s)]["lives"])
                op = sum(L[f"opp_p_{w}_{bnd}"] for s in SEEDS for L in T[(a, d, s)]["lives"])
                row.append(f"{a} {int(tk)}/{int(op)}={tk/op:.3f}" if op else f"{a} {int(tk)}/0")
            # paired per-seed difference BLAME-HAZ on per-brain rates (seeds with offers in both)
            xs = []
            for s in SEEDS:
                def r(a):
                    tk = sum(L[f"took_p_{w}_{bnd}"] for L in T[(a, d, s)]["lives"]); op = sum(L[f"opp_p_{w}_{bnd}"] for L in T[(a, d, s)]["lives"])
                    return tk / op if op else np.nan
                xs.append(r("BLAME") - r("HAZ"))
            xs = np.array(xs); ok = np.isfinite(xs)
            tail = ""
            if ok.sum() >= 3:
                c = ci2(xs[ok]); tail = f" | BLAME-HAZ per-brain {xs[ok].mean():+.3f} [{c[0]:+.3f}, {c[1]:+.3f}] (n={ok.sum()})"
            P(f"{w} {bnd}: " + "; ".join(row) + tail)

P("\n=== LEARNING CURVE (poison share of training bites between log points; V2-29's rule)")
for a in ARMS:
    for d in DEL:
        lastw = []; conv = []
        for s in SEEDS:
            lg = TL[(a, d, s)]["log"]
            p = np.diff([0] + [e["bites_p"] for e in lg]); sf = np.diff([0] + [e["bites_s"] for e in lg])
            sh = p / (p + sf)
            lastw.append(sh[-1]); conv.append((sh[-1] - sh[-3]) / 2)
        conv = np.array(conv)
        P(f"{a}-{d}: last-window share {np.mean(lastw):.4f}; slope {conv.mean():+.5f}, one-sided upper {hi1(conv):+.5f} -> {'unconverged' if hi1(conv) < 0 else 'converged'}; training poison bites total {np.mean([TL[(a,d,s)]['log'][-1]['bites_p'] for s in SEEDS]):.0f}")

P("\n=== HURT-CHANNEL WEIGHTS (trainlog hurt_w, first vs last log; mean |w| over the 9 values, mean over seeds)")
for a in ["BLAME", "RAND", "OLD"]:
    for d in DEL:
        line = []
        for mat in ["W0", "Ws", "Wf", "Wc"]:
            f0 = np.mean([np.mean(np.abs(TL[(a, d, s)]["log"][0]["hurt_w"][mat])) for s in SEEDS])
            f1 = np.mean([np.mean(np.abs(TL[(a, d, s)]["log"][-1]["hurt_w"][mat])) for s in SEEDS])
            line.append(f"{mat} {f0:.4f}->{f1:.4f}")
        P(f"{a}-{d}: " + ", ".join(line))
P("HAZ trainlogs carry no hurt_w (V2-29b format); hurt-channel weight of HAZ brains from npz Wp/Wc is not compared here.")
