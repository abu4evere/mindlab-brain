import json, os
import numpy as np

D = r"C:\mindlab\brain_v2\V23"
ARMS = ["FROZEN", "FREE", "SLOW", "ANCHOR", "REHEARSE", "REPLAY"]
SEEDS = list(range(1, 17))
TESTS = ["L2", "R2", "R5d", "M2", "M2e", "G2", "A2", "A5s"]


def lives(kind, arm, s):
    p = os.path.join(D, "output", f"{kind}_{arm}_{s}.jsonl")
    with open(p) as f:
        L = [json.loads(x) for x in f if x.strip()]
    assert len(L) == 50, (p, len(L))
    lands = sorted(r["land"] for r in L)
    exp = list(range(997001, 997051)) if kind == "B" else list(range(910001, 910051))
    assert lands == exp, p
    return L


def bp_score(test, who, s):
    with open(os.path.join(D, "bp_output", f"{test}_{who}_{s}.json")) as f:
        d = json.load(f)
    for k in ("success", "survived", "ratio", "tracks"):
        if k in d:
            return float(d[k])
    return float(d["lifespan"]) / 3000.0


Bsurv, Blife, Hsurv, BP = {}, {}, {}, {}
for a in ARMS:
    Bsurv[a] = np.array([np.mean([r["survived"] for r in lives("B", a, s)]) for s in SEEDS])
    Blife[a] = np.array([np.mean([r["lifespan"] for r in lives("B", a, s)]) for s in SEEDS])
    Hsurv[a] = np.array([np.mean([r["survived"] for r in lives("H", a, s)]) for s in SEEDS])
    who = "RMS" if a == "FROZEN" else a
    BP[a] = np.array([[bp_score(t, who, s) for t in TESTS] for s in SEEDS])  # 16x8


def boot(diff):
    rng = np.random.default_rng(20261201)
    idx = rng.integers(0, 16, (10000, 16))
    m = diff[idx].mean(axis=1)
    return diff.mean(), np.percentile(m, 2.5), np.percentile(m, 97.5)


f3 = lambda x: f"{x:+.3f}"
print("PLAIN MEANS  arm: Bsurv Blife Hsurv BPmean")
for a in ARMS:
    print(f"  {a:9s} {Bsurv[a].mean():.3f} {Blife[a].mean():8.1f} {Hsurv[a].mean():.3f} {BP[a].mean():.3f}")

print("\nPRIMARY (a) Bsurv arm-FROZEN [mean lo hi] | (b) BP arm-RMS lower per test; Hsurv arm-FROZEN lower")
print("  tests: " + " ".join(TESTS))
for a in ARMS[1:]:
    m, lo, hi = boot(Bsurv[a] - Bsurv["FROZEN"])
    pa = lo > 0
    lows = []
    for j, t in enumerate(TESTS):
        lows.append(boot(BP[a][:, j] - BP["FROZEN"][:, j])[1])
    bad = [t for t, l in zip(TESTS, lows) if l < -0.05]
    hm, hlo, hhi = boot(Hsurv[a] - Hsurv["FROZEN"])
    pb = (not bad) and hlo > -0.03
    print(f"  {a:9s} (a) {f3(m)} [{f3(lo)},{f3(hi)}] {'PASS' if pa else 'FAIL'}")
    print(f"            (b) BP lows: " + " ".join(f3(l) for l in lows))
    print(f"                below -0.05: {bad or 'none'}; Hsurv diff {f3(hm)} [{f3(hlo)},{f3(hhi)}] -> {'PASS' if pb else 'FAIL'}")

print("\nVS SLOW (paired): Bsurv | Hsurv | BPmean  each mean [lo,hi]")
for a in ["ANCHOR", "REHEARSE", "REPLAY"]:
    out = []
    for X in (Bsurv, Hsurv):
        out.append(boot(X[a] - X["SLOW"]))
    out.append(boot(BP[a].mean(axis=1) - BP["SLOW"].mean(axis=1)))
    print(f"  {a:9s} " + " | ".join(f"{f3(m)} [{f3(l)},{f3(h)}]" for m, l, h in out))
