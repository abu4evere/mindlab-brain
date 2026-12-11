import json, os
import numpy as np
D = r"D:\mindlab\brain_v2\V215\output"
T = os.path.join(D, "test"); TS = os.path.join(D, "tests")
SEEDS = range(1, 17)
def lives(world, arm, seed, tag=""):
    p = os.path.join(T, f"{world}_{arm}_{seed}{tag}.jsonl")
    by = {}
    with open(p) as f:
        for line in f:
            line = line.strip()
            if not line: continue
            r = json.loads(line); by[r["land"]] = r
    assert len(by) == 50, (p, len(by))
    return list(by.values())
def pooled(L, key):
    v = [x for r in L for x in r[key]]
    return float(np.mean(v)) if v else float("nan")
def past(L): return float(np.mean([r["past_last_winter"] for r in L]))
def sig(L):
    ia = sum(r["meals_in"][0] for r in L); ib = sum(r["meals_in"][1] for r in L)
    oa = sum(r["meals_out"][0] for r in L); ob = sum(r["meals_out"][1] for r in L)
    return ia/ib - oa/ob
rng = np.random.default_rng(20261211)
IDX = rng.integers(0, 16, size=(10000, 16))
def summ(name, a, b):
    d = np.array(a) - np.array(b)
    bs = d[IDX].mean(axis=1)
    lo, hi = np.percentile(bs, [2.5, 97.5])
    print(f"{name:42s} mean {d.mean():+9.4f}  [{lo:+9.4f}, {hi:+9.4f}]  pos {int((d>0).sum()):2d} neg {int((d<0).sum()):2d}")
    return lo
per = lambda world, arm, f, tag="": [f(lives(world, arm, s, tag)) for s in SEEDS]
print("== P1 onsetE W"); res = {}
on = {a: per("W", a, lambda L: pooled(L, "onsetE")) for a in ["FROZEN","RULE","FREE","LONG"]}
for a in ["LONG","FREE","RULE"]: res[("P1",a)] = summ(f"P1 {a}-FROZEN", on[a], on["FROZEN"])
print("== P2 signature")
sg = {"LONG": per("W","LONG",sig), "FREE": per("W","FREE",sig), "LONG-U": per("U","LONG-U",sig), "FREE-U": per("U","FREE-U",sig)}
res[("P2","LONG")] = summ("P2 LONG(W)-LONG-U(U)", sg["LONG"], sg["LONG-U"])
res[("P2","FREE")] = summ("P2 FREE(W)-FREE-U(U)", sg["FREE"], sg["FREE-U"])
for k,v in sg.items(): print(f"   mean signature {k}: {np.mean(v):+.4f}")
print("== P3 past last winter W")
pl = {a: per("W", a, past) for a in ["FROZEN","RULE","FREE","LONG"]}
for a in ["LONG","FREE","RULE"]: res[("P3",a)] = summ(f"P3 {a}-FROZEN", pl[a], pl["FROZEN"])
print("== Probes")
ao = {a: per("AO", a, lambda L: pooled(L, "aut_endE")) for a in ["FROZEN","FREE","LONG"]}
wo = {a: per("WO", a, lambda L: pooled(L, "onsetE")) for a in ["FROZEN","FREE","LONG"]}
for a in ["FREE","LONG"]: summ(f"AO autEndE {a}-FROZEN", ao[a], ao["FROZEN"])
for a in ["FREE","LONG"]: summ(f"WO onsetE {a}-FROZEN", wo[a], wo["FROZEN"])
print("== Curves (W onsetE)")
for a in ["LONG","FREE"]:
    for tag in ["_snap250k","_snap500k","_snap750k"]:
        print(f"   {a}{tag} mean onsetE {np.mean(per('W',a,lambda L: pooled(L,'onsetE'),tag)):.3f}")
    print(f"   {a} 1M mean onsetE {np.mean(on[a]):.3f}")
    summ(f"{a}(1M)-{a}(750k)", on[a], per("W", a, lambda L: pooled(L, "onsetE"), "_snap750k"))
print("== No-loss gate")
def rmw(arm, s):
    t = json.load(open(os.path.join(TS, f"RMW_{arm}_{s}.json")))["tests"]
    home = np.mean([x["survived"] for x in t["BARE"]["body"]])
    a5s = np.mean([x["survived"] for x in t["BARE"]["planner"]])
    r2 = np.mean([1.0 if x else 0.0 for x in t["R2"]["planner"]["disturbed"]])
    return home, a5s, r2, len(t["BARE"]["body"]), len(t["BARE"]["planner"]), len(t["R2"]["planner"]["disturbed"])
R = {a: [rmw(a, s) for s in SEEDS] for a in ["FROZEN","FREE","LONG"]}
print("   n per seed (home, A5s, R2):", set(x[3:] for a in R for x in R[a]))
for i, nm in enumerate(["home","A5s","R2"]):
    for a in ["FREE","LONG"]:
        summ(f"{nm} {a}-FROZEN", [x[i] for x in R[a]], [x[i] for x in R["FROZEN"]])
    print("   means:", {a: round(float(np.mean([x[i] for x in R[a]])),4) for a in R})
print("== Plain means over all lives W")
for a in ["FROZEN","RULE","FREE","LONG"]:
    allL = [r for s in SEEDS for r in lives("W", a, s)]
    oe = [x for r in allL for x in r["onsetE"]]
    print(f"   {a:7s} onsetE {np.mean(oe):.3f} (n winters {len(oe)})  past_last_winter {np.mean([r['past_last_winter'] for r in allL]):.4f} (n lives {len(allL)})")
print("== Verdicts")
for a in ["LONG","FREE"]:
    p1 = res[("P1",a)] > 10; p2 = res[("P2",a)] > 0; p3 = res[("P3",a)] > 0
    print(f"   {a}: P1 {p1} P2 {p2} P3 {p3} -> all {p1 and p2 and p3}")
