import json, os
import numpy as np

B16 = r"D:\mindlab\brain_v2\V216\output"
B15 = r"D:\mindlab\brain_v2\V215\output"
SEEDS = range(1, 17)
RNG = np.random.default_rng(20261212)


def lives(world, arm, seed, tag=""):
    base = B15 if arm in ("FROZEN", "FREE") else B16
    p = os.path.join(base, "test", f"{world}_{arm}_{seed}{tag}.jsonl")
    d = {}
    with open(p) as f:
        for line in f:
            line = line.strip()
            if line:
                r = json.loads(line)
                d[r["land"]] = r  # keep the last
    assert len(d) == 50, (p, len(d))
    return list(d.values())


def onset(L):
    v = [e for r in L for e in r["onsetE"]]
    return np.mean(v) if v else np.nan


def autend(L):
    v = [e for r in L for e in r["aut_endE"]]
    return np.mean(v) if v else np.nan


def past(L):
    return np.mean([r["past_last_winter"] for r in L])


def sig(L):
    ia = sum(r["meals_in"][0] for r in L); ib = sum(r["meals_in"][1] for r in L)
    oa = sum(r["meals_out"][0] for r in L); ob = sum(r["meals_out"][1] for r in L)
    return ia / ib - oa / ob


def boot(diff):
    diff = np.asarray(diff, float)
    idx = RNG.integers(0, len(diff), size=(10000, len(diff)))
    m = diff[idx].mean(1)
    return diff.mean(), np.percentile(m, 2.5), np.percentile(m, 97.5), int((diff > 0).sum()), int((diff < 0).sum())


def per_seed(fn, world, arm, tag=""):
    return np.array([fn(lives(world, arm, s, tag)) for s in SEEDS])


def rmw(arm, seed):
    base = B15 if arm in ("FROZEN", "FREE") else B16
    t = json.load(open(os.path.join(base, "tests", f"RMW_{arm}_{seed}.json")))["tests"]
    home = np.mean([x["survived"] for x in t["BARE"]["body"]])
    a5s = np.mean([x["survived"] for x in t["BARE"]["planner"]])
    r2 = np.mean([bool(x) for x in t["R2"]["planner"]["disturbed"]])
    return home, a5s, r2


out = []
def rep(name, d):
    m, lo, hi, p, n = boot(d)
    out.append(f"{name:45s} {m:+9.4f} [{lo:+9.4f}, {hi:+9.4f}]  +{p}/-{n}")
    return m, lo, hi

oA = per_seed(onset, "W", "ANTIC"); oF = per_seed(onset, "W", "FROZEN"); oR = per_seed(onset, "W", "FREE")
P1 = rep("P1 onsetE W: ANTIC-FROZEN", oA - oF)
sA = per_seed(sig, "W", "ANTIC"); sU = per_seed(sig, "U", "ANTIC-U")
P2 = rep("P2 signature: ANTIC(W)-ANTIC-U(U)", sA - sU)
pA = per_seed(past, "W", "ANTIC"); pF = per_seed(past, "W", "FROZEN"); pR = per_seed(past, "W", "FREE")
P3 = rep("P3 past last winter W: ANTIC-FROZEN", pA - pF)
P4 = rep("P4 onsetE W: ANTIC-FREE", oA - oR)
rep("sec: past last winter W: ANTIC-FREE", pA - pR)
lA = per_seed(lambda L: np.mean([r["lifespan"] for r in L]), "W", "ANTIC")
lF = per_seed(lambda L: np.mean([r["lifespan"] for r in L]), "W", "FROZEN")
lR = per_seed(lambda L: np.mean([r["lifespan"] for r in L]), "W", "FREE")
rep("sec: lifespan W: ANTIC-FROZEN", lA - lF)
rep("sec: lifespan W: ANTIC-FREE", lA - lR)
ao = per_seed(autend, "AO", "ANTIC") - per_seed(autend, "AO", "FROZEN")
wo = per_seed(onset, "WO", "ANTIC") - per_seed(onset, "WO", "FROZEN")
rep("probe AO autumn-end E: ANTIC-FROZEN", ao)
rep("probe WO onsetE: ANTIC-FROZEN", wo)
rep("probe AO gain - WO gain", ao - wo)
o750 = per_seed(onset, "W", "ANTIC", "_snap750k")
rep("curve: onsetE ANTIC 1M - 750k", oA - o750)
for tg in ("_snap250k", "_snap500k", "_snap750k"):
    out.append(f"   mean onsetE ANTIC{tg}: {per_seed(onset, 'W', 'ANTIC', tg).mean():.3f}")
out.append(f"   mean onsetE ANTIC 1M: {oA.mean():.3f}")

R = {a: np.array([rmw(a, s) for s in SEEDS]) for a in ("ANTIC", "FROZEN", "FREE", "ANTIC-U")}
for i, nm in enumerate(("home", "A5s", "R2")):
    rep(f"no-loss {nm}: ANTIC-FROZEN", R["ANTIC"][:, i] - R["FROZEN"][:, i])
    rep(f"no-loss {nm}: ANTIC-FREE", R["ANTIC"][:, i] - R["FREE"][:, i])
    out.append(f"   means {nm}: " + ", ".join(f"{a} {R[a][:, i].mean():.4f}" for a in R))

for arm in ("ANTIC", "ANTIC-U"):
    wa, dh = [], []
    for s in SEEDS:
        z = np.load(os.path.join(B16, f"net_{arm}_{s}.npz"))
        w = np.asarray(z["pred_w"], float).ravel(); vb = float(np.asarray(z["pred_vbar"]).ravel()[0])
        x1 = np.array([1, 0, 0, 0, 1, 0.]); x0 = np.array([1, 0, 0, 0, 0, 0.])
        h = lambda x: 0.005 * max(0.0, w @ x - vb)
        wa.append(w[4]); dh.append(h(x1) - h(x0))
    wa = np.array(wa); dh = np.array(dh)
    m, lo, hi, p, n = boot(wa)
    out.append(f"pred w_a {arm:8s} mean {m:+.4f} [{lo:+.4f}, {hi:+.4f}] +{p}/-{n}")
    m, lo, hi, p, n = boot(dh)
    out.append(f"pred h(a=1)-h(a=0) {arm:8s} mean {m:+.6f} [{lo:+.6f}, {hi:+.6f}] +{p}/-{n}")
    out.append(f"   per-seed w_a {arm}: " + " ".join(f"{v:+.3f}" for v in wa))

# h_pre vs h_other (ANTIC, W)
hp = per_seed(lambda L: np.mean([r["h_pre"] for r in L if r["h_pre"] is not None]), "W", "ANTIC")
ho = per_seed(lambda L: np.mean([r["h_other"] for r in L if r["h_other"] is not None]), "W", "ANTIC")
rep("sec: h_pre - h_other (ANTIC W, per-life mean)", hp - ho)

for arm in ("FROZEN", "FREE", "ANTIC"):
    L = [r for s in SEEDS for r in lives("W", arm, s)]
    v = [e for r in L for e in r["onsetE"]]
    out.append(f"plain W {arm:7s}: onsetE {np.mean(v):.3f} (n winters {len(v)}), past_last_winter {np.mean([r['past_last_winter'] for r in L]):.4f} (n lives {len(L)})")

yes = P1[1] > 10 and P2[1] > 0 and P3[1] > 0 and P4[1] > 0
out.append(f"YES = {yes}")
print("\n".join(out))
