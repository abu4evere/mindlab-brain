# Blind recompute of V2-22 from raw output files (written without reading analyse_v222.py)
import json, os
import numpy as np
D = "D:/mindlab/brain_v2/V222/output"
ARMS = ["EDGE", "RANDOM-FOOD", "HOME"]; SEEDS = range(1, 17); CKS = ["A500", "B50", "B150", "B250"]
NB = 10_000
T, L, missing = {}, {}, []
for a in ARMS:
    for s in SEEDS:
        p = f"{D}/trainlog_{a}_{s}.json"
        if os.path.exists(p): L[(a, s)] = json.load(open(p))
        else: missing.append(p)
        for c in CKS:
            p = f"{D}/test/{a}_{s}_{c}.json"
            if os.path.exists(p): T[(a, s, c)] = json.load(open(p))
            else: missing.append(p)
print(f"test files {len(T)}/192, train logs {len(L)}/48, missing {missing}")

def get(d, path):
    for k in path: 
        d = d.get(k) if isinstance(d, dict) else None
        if d is None: return None
    return d

def boot(x, rs=20261213):
    x = np.asarray(x, float); rng = np.random.default_rng(rs)
    idx = rng.integers(0, len(x), (NB, len(x)))
    m = x[idx].mean(1)
    lo, hi = np.percentile(m, [2.5, 97.5])
    return x.mean(), lo, hi

def contrast(a1, a2, ck, path, label=None):
    d = []
    for s in SEEDS:
        u, v = get(T[(a1, s, ck)], path), get(T[(a2, s, ck)], path)
        if u is not None and v is not None: d.append(u - v)
    m, lo, hi = boot(d)
    d = np.array(d)
    print(f"{label or '.'.join(path):34s} {ck:5s} {(a1+'-'+a2):24s} n={len(d):2d} mean={m:+.4f} [{lo:+.4f}, {hi:+.4f}] "
          f"+{(d>0).sum()}/-{(d<0).sum()} {'PASS' if lo > 0 else 'no'}")
    return d

print("\n1. PRIMARY")
prim = contrast("EDGE", "RANDOM-FOOD", "B250", ["home", "frontier_ward"])
print("\n2. frontier_ward other contrasts")
for c in ["A500", "B50", "B150"]: contrast("EDGE", "RANDOM-FOOD", c, ["home", "frontier_ward"])
for c in ["A500", "B250"]:
    contrast("EDGE", "HOME", c, ["home", "frontier_ward"]); contrast("RANDOM-FOOD", "HOME", c, ["home", "frontier_ward"])
print("   arm means of frontier_ward:")
for c in CKS:
    print("   ", c, {a: round(float(np.mean([T[(a, s, c)]["home"]["frontier_ward"] for s in SEEDS])), 4) for a in ARMS})
print("\n3. blocked and cost, EDGE-RANDOM-FOOD")
for c in ["A500", "B250"]:
    contrast("EDGE", "RANDOM-FOOD", c, ["home", "blocked"])
    for dose in ["0.25", "0.5", "1.0"]:
        contrast("EDGE", "RANDOM-FOOD", c, ["cost", dose, "entries_per_1000_sated"], f"cost {dose} entries/1000")
print("\n4. norms and c2, EDGE-RANDOM-FOOD")
for c in ["A500", "B250"]:
    for k in ["W0+ring", "Wc", "Ws"]: contrast("EDGE", "RANDOM-FOOD", c, ["norms", k])
    contrast("EDGE", "RANDOM-FOOD", c, ["home", "c2"])
print("\n5. training per arm (means over 16 seeds)")
for a in ARMS:
    A = [L[(a, s)]["A"] for s in SEEDS]; B = [L[(a, s)]["B"] for s in SEEDS]
    meals = np.mean([x["meals"] for x in A])
    sp = [x["spawned"] for x in A]; ea = [x["eaten"] for x in A]
    ratio = np.mean([e / p if p else np.nan for e, p in zip(ea, sp)])
    pooled = sum(ea) / sum(sp) if sum(sp) else float("nan")
    expo = np.mean([x["exposure"] for x in B])
    td = [x["exp_td"] for x in B if x["exp_td"] is not None]
    print(f"  {a:12s} A meals={meals:.1f}  A eaten/spawned mean-of-ratios={ratio:.4f} pooled={pooled:.4f} "
          f"(spawned mean {np.mean(sp):.1f}, eaten mean {np.mean(ea):.1f}, expired mean {np.mean([x['expired'] for x in A]):.1f})  "
          f"B exposure={expo:.2f} (min {min(x['exposure'] for x in B)}, max {max(x['exposure'] for x in B)})  "
          f"B exp_td={np.mean(td):+.4f} (n seeds {len(td)})  B meals={np.mean([x['meals'] for x in B]):.1f}")
print("\n6. sensitivity: primary diff vs B exposure diff (EDGE-RANDOM-FOOD)")
ed = np.array([L[("EDGE", s)]["B"]["exposure"] - L[("RANDOM-FOOD", s)]["B"]["exposure"] for s in SEEDS], float)
pd = np.array([T[("EDGE", s, "B250")]["home"]["frontier_ward"] - T[("RANDOM-FOOD", s, "B250")]["home"]["frontier_ward"] for s in SEEDS])
xc = ed - ed.mean()
slope = (xc * (pd - pd.mean())).sum() / (xc ** 2).sum()
adj = pd - slope * xc
m, lo, hi = boot(adj)
print(f"  exposure diff mean={ed.mean():.2f}; OLS slope={slope:+.6f}; adjusted mean={m:+.4f} [{lo:+.4f}, {hi:+.4f}] "
      f"{'PASS' if lo > 0 else 'no'}  (+{(adj>0).sum()}/-{(adj<0).sum()})")
print("\n7. data checks: n_sated per file")
ns = {k: v["home"]["n_sated"] for k, v in T.items()}
for a in ARMS:
    for c in CKS:
        x = [ns[(a, s, c)] for s in SEEDS]
        print(f"  {a:12s} {c:5s} n_sated min={min(x)} median={np.median(x):.0f} max={max(x)} total={sum(x)}")
nones = [(k, f) for k, v in T.items() for f in ["frontier_ward", "blocked", "c2"] if v["home"].get(f) is None]
print("  None values in frontier_ward/blocked/c2:", nones)
print("  natural detour n_natural total:", sum(v["home"]["n_natural"] for v in T.values()))
mach = {}
for k, v in T.items(): mach.setdefault(v.get("machine"), set()).add(k[1])
print("  machines (test):", {m: sorted(s) for m, s in mach.items()})
lm = {}
for k, v in L.items(): lm.setdefault(json.dumps(v.get("machine"), sort_keys=True)[:120], set()).add(k[1])
print("  machines (train):", {m: sorted(s) for m, s in lm.items()}, "intervals:", {v.get("interval") for v in L.values()})
print("  ids match file names:", all(v["arm"] == k[0] and v["seed"] == k[1] and v["ck"] == k[2] for k, v in T.items()))

print("  per-seed primary diffs (EDGE-RF, B250):", [round(float(x),4) for x in prim])
print("  per-seed B exposure diffs:", ed.astype(int).tolist())
print("  ties in primary:", int((prim==0).sum()))
