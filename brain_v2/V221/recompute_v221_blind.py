"""Blind recompute of V2-21 from the raw read files (written without seeing analyse_v221.py)."""
import json
from collections import defaultdict
from pathlib import Path
import numpy as np

RAW = Path(r"D:\mindlab\brain_v2\V221\output\read")
BRAINS = ("FROZEN", "FREE", "ANTIC2", "ANTIC2R")
WORLDS = ("W", "HOME")
SEEDS = range(1, 17)
import sys
RNG_SEED = int(sys.argv[1]) if len(sys.argv) > 1 else 777
NB = 10000

acc = defaultdict(list)     # (key, brain, world, seed) -> list of values
counts = {}
share = defaultdict(list)   # (key, brain, world) -> pooled per-reading values
dup_lands = 0
machines = defaultdict(set)


def add(key, b, w, s, v):
    if v is None:
        return
    acc[(key, b, w, s)].append(float(v))


for w in WORLDS:
    for b in BRAINS:
        for s in SEEDS:
            f = RAW / f"{w}_{b}_{s}.jsonl"
            lives = {}
            for line in f.read_text().splitlines():
                if line.strip():
                    d = json.loads(line)
                    if d["land"] in lives:
                        dup_lands += 1
                    lives[d["land"]] = d
            nread = nsamp = nq1b = nsated = 0
            for d in lives.values():
                machines[(b, w)].add(d.get("machine"))
                for r in d["steps"]:
                    nread += 1
                    if r.get("q1b") is not None:
                        nq1b += 1
                        q = r["q1b"]
                        if q.get("d_unplug") is not None and q.get("d_ctrl") is not None:
                            add("q1b_diff", b, w, s, q["d_unplug"] - q["d_ctrl"])
                        add("q1b_unplug", b, w, s, q.get("d_unplug"))
                        add("q1b_ctrl", b, w, s, q.get("d_ctrl"))
                        add("q1b_off", b, w, s, q.get("d_off"))
                    if not r.get("sampled"):
                        continue
                    nsamp += 1
                    add("pos", b, w, s, r.get("pos_ctrl"))
                    ph = r.get("phase")
                    if ph in ("late", "calm"):
                        add("hs_" + ph, b, w, s, r.get("hshare"))
                    add("c1", b, w, s, r.get("c1"))
                    if r.get("sated") is True:
                        nsated += 1
                        if r.get("tw") is not None and r.get("tw_z") is not None:
                            add("c2", b, w, s, r["tw"] - r["tw_z"])
                        for k in ("c2_c0", "c2_c1", "c2_centre", "c2_ring"):
                            add(k, b, w, s, r.get(k))
                        for k in ("tgt_need", "tgt_curious"):
                            if r.get(k) is not None:
                                share[(k, b, w)].append(float(r[k]))
            counts[(b, w, s)] = (len(lives), nread, nsamp, nq1b, nsated)

rng = np.random.default_rng(RNG_SEED)


def boot(x):
    x = np.asarray(x, float)
    n = len(x)
    idx = rng.integers(0, n, size=(NB, n))
    m = x[idx].mean(1)
    lo, hi = np.percentile(m, [2.5, 97.5])
    return x.mean(), lo, hi, n


def per_seed(key, b, worlds=WORLDS):
    """Per-seed mean over readings pooled across the given worlds; seeds without readings dropped."""
    out, nr = {}, {}
    for s in SEEDS:
        v = []
        for w in worlds:
            v += acc[(key, b, w, s)]
        if v:
            out[s] = np.mean(v)
            nr[s] = len(v)
    return out, nr


def fmt(t):
    m, lo, hi, n = t
    return f"{m:+.5f} [{lo:+.5f}, {hi:+.5f}] n_seeds={n} {'PASS' if lo > 0 else 'no'}"


print(f"duplicate land lines dropped (kept last): {dup_lands}")
print("\n== 6. Counts (lives, readings all, sampled, q1b readings, sated sampled) ==")
for b in BRAINS:
    for w in WORLDS:
        c = np.array([counts[(b, w, s)] for s in SEEDS]).sum(0)
        lv = [counts[(b, w, s)][0] for s in SEEDS]
        print(f"{b:8s} {w:5s} lives={c[0]} (per seed min {min(lv)} max {max(lv)}) readings={c[1]} sampled={c[2]} "
              f"q1b={c[3]} sated_sampled={c[4]} machines={sorted(map(str, machines[(b, w)]))}")

print("\n== 1. Positive control (pos_ctrl, sampled, both worlds pooled) ==")
pc_all = True
for b in BRAINS:
    d, nr = per_seed("pos", b)
    t = boot(list(d.values()))
    pc_all &= t[1] > 0
    print(f"{b:8s} {fmt(t)} readings={sum(nr.values())}")
    for w in WORLDS:
        d2, nr2 = per_seed("pos", b, (w,))
        if d2:
            print(f"   {w:5s} {fmt(boot(list(d2.values())))} readings={sum(nr2.values())}")
print("positive control passes for every brain:", pc_all)

print("\n== 2. Q1a hunger share, world W, late - calm ==")
lc = {}
for b in BRAINS:
    late, nl = per_seed("hs_late", b, ("W",))
    calm, nc = per_seed("hs_calm", b, ("W",))
    lc[b] = {s: late[s] - calm[s] for s in SEEDS if s in late and s in calm}
    print(f"{b:8s} late-calm {fmt(boot(list(lc[b].values())))} late_readings={sum(nl.values())} "
          f"calm_readings={sum(nc.values())} mean_late={np.mean(list(late.values())):.5f} "
          f"mean_calm={np.mean(list(calm.values())):.5f}")
diff = [lc["ANTIC2R"][s] - lc["FROZEN"][s] for s in SEEDS if s in lc["ANTIC2R"] and s in lc["FROZEN"]]
print(f"Q1a ANTIC2R - FROZEN: {fmt(boot(diff))}")

print("\n== 3. Q1b (ANTIC2R, W, all readings with q1b) ==")
for key in ("q1b_diff", "q1b_unplug", "q1b_ctrl", "q1b_off"):
    d, nr = per_seed(key, "ANTIC2R", ("W",))
    print(f"{key:11s} {fmt(boot(list(d.values())))} readings={sum(nr.values())}")
d, nr = per_seed("q1b_diff", "ANTIC2R", ("W",))
print("q1b_diff readings per seed:", [nr.get(s, 0) for s in SEEDS])
print("q1b readings (any) per seed:", [counts[("ANTIC2R", "W", s)][3] for s in SEEDS])
for b in BRAINS:
    for w in WORLDS:
        if (b, w) != ("ANTIC2R", "W"):
            tot = sum(counts[(b, w, s)][3] for s in SEEDS)
            if tot:
                print(f"  NOTE q1b readings found for {b} {w}: {tot}")


def params(b, s):
    if b == "FROZEN":
        f = Path(rf"D:\mindlab\brain_v2\V28\output\BEST_CS_{s}.npz")
    elif b == "FREE":
        f = Path(rf"D:\mindlab\brain_v2\V215\output\net_FREE_{s}.npz")
    else:
        f = Path(rf"D:\mindlab\brain_v2\V217\output\net_{b}_{s}.npz")
    with np.load(f) as z:
        return z["W0"].copy(), z["Wc"].copy()


def cos_pos(a, c):
    a = np.where(a > 0, a, 0.0).ravel()
    c = np.where(c > 0, c, 0.0).ravel()
    na, nc = np.linalg.norm(a), np.linalg.norm(c)
    return float(a @ c / (na * nc)) if na > 0 and nc > 0 else float("nan")


def pooled(key, b):
    v = []
    for w in WORLDS:
        v += share[(key, b, w)]
    return v


print("\n== 4/5. Q2 per brain (sampled; W and HOME pooled, then each) ==")
verdicts = {}
for b in BRAINS:
    print(f"\n--- {b} ---")
    res = {}
    for key in ("c1", "c2", "c2_c0", "c2_c1", "c2_centre", "c2_ring"):
        d, nr = per_seed(key, b)
        res[key] = boot(list(d.values()))
        print(f"{key:9s} pooled {fmt(res[key])} readings={sum(nr.values())}")
        for w in WORLDS:
            d2, nr2 = per_seed(key, b, (w,))
            if d2:
                print(f"          {w:5s} {fmt(boot(list(d2.values())))} readings={sum(nr2.values())}")
    need = float(np.mean(pooled("tgt_need", b)))
    cur = float(np.mean(pooled("tgt_curious", b)))
    print(f"need share (sated pooled) = {need:.5f} (n readings {len(pooled('tgt_need', b))}); per world: "
          + ", ".join(f"{w}={np.mean(share[('tgt_need', b, w)]):.5f} (n {len(share[('tgt_need', b, w)])})"
                      for w in WORLDS if share[("tgt_need", b, w)]))
    print(f"curious share (sated pooled) = {cur:.5f} (n readings {len(pooled('tgt_curious', b))}); per world: "
          + ", ".join(f"{w}={np.mean(share[('tgt_curious', b, w)]):.5f}"
                      for w in WORLDS if share[("tgt_curious", b, w)]))
    coss = [cos_pos(*params(b, s)) for s in SEEDS]
    mcos = float(np.nanmean(coss))
    print(f"cos(W0+, Wc+) mean over seeds = {mcos:.5f}; per seed: " + " ".join(f"{c:.3f}" for c in coss))
    C1 = res["c1"][1] > 0
    C2 = res["c2"][1] > 0
    C3 = need < 0.5
    C4app = cur >= 0.5
    C4 = (mcos < 0.5) and res["c2_c0"][1] > 0 and res["c2_c1"][1] > 0
    cand = C1 and C2 and C3 and (C4 if C4app else True)
    if cand:
        lab = "own-goal candidate"
    elif not C3:
        lab = "cached need prior"
    elif C4app and not C4:
        lab = "cached curiosity prior"
    else:
        lab = "not a candidate"
    verdicts[b] = lab
    print(f"C1={C1} C2={C2} C3={C3} C4_applies={C4app} C4={C4} -> {lab}")

print("\n== Verdicts ==")
for b in BRAINS:
    print(f"{b:8s} {verdicts[b]}")
print(f"(bootstrap: {NB} resamples of seeds, numpy default_rng({RNG_SEED}), 2.5/97.5 percentiles)")
