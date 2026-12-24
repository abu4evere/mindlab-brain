"""Look 3 (24 Dec 2026): could he notice it himself? His own surprise about his own need, step by step. Old numbers only (4000-4047). Not a test, no rule.   python surprise_look.py 6
Before he learns from a step: what he expected his need to do (his predictor and need head), and what it did. The difference is his surprise. 3,000 steps at home, then 1,000 more: at home, behind other walls with his rule, behind other walls with the other rule.
Saves the surprises (portable/output/wrong_rule/surprise.npz) and prints them."""
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import wrong as X

ROADS = {"stays at home": 0, "other walls, his rule": X.T.SAME, "other walls, other rule": X.T.TURNED}
OUT = X.HERE.parents[1] / "output" / "wrong_rule"


def watch(L):
    """From now on the list holds, per step: surprise (what the need did minus what he expected), what the need did, bite (1 good, 0 bad, -1 none)."""
    ag, w, rows, learn = L.ag, L.world, [], L.ag.learn
    m, hd, emb = ag.model.params, ag._bundles[0].head.params, ag._bundles[0].adapter

    def l(o, a, x):
        z, e = ag._pending["z"], emb.act_emb[a]
        f = (z @ m["lin_z.W"] + m["lin_z.b"]) * (e @ m["lin_a.W"] + m["lin_a.b"])
        za = np.concatenate([z, e])
        want = f @ hd["lin_on.W"] + hd["lin_on.b"] + za @ hd["lin_sn.W"] + hd["lin_sn.b"]
        did = np.asarray(x.needs) - np.asarray(o.needs)
        rows.append((float((did - want)[0]), float(did[0]), -1 if w.ate < 0 else int(w.ate == w.good)))
        return learn(o, a, x)
    ag.learn = l
    return rows


def one(a):
    seed, house = a
    L = X.Life(seed)
    rows = watch(L)
    L.go((0,), 0, X.T.GROW)
    L.go((house,), 0 if house == 0 else 1, 1_000)
    return np.array(rows)


if __name__ == "__main__":
    seeds = range(4000, 4048)
    with ProcessPoolExecutor(int(sys.argv[1])) as ex:
        S = np.array(list(ex.map(one, [(s, h) for h in ROADS.values() for s in seeds]))).reshape(3, len(seeds), 4_000, 3)
    OUT.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(OUT / "surprise.npz", S=S)
    u = np.abs(S[..., 0])
    print("mean surprise about the need, in hundredths, per 100 steps")
    print(f"{'at home, while growing up':28s}" + " ".join(f"{100 * u[0, :, i:i + 300].mean():5.2f}" for i in range(0, 3_000, 300)))
    for r, name in enumerate(ROADS):
        print(f"{name:28s}" + " ".join(f"{100 * u[r, :, i:i + 100].mean():5.2f}" for i in range(3_000, 4_000, 100)))
        for b, t in ((1, "good bite"), (0, "bad bite"), (-1, "no bite")):
            k = S[r, :, 3_000:3_300, 2] == b
            print(f"   {t:12s} first 300 steps: {k.sum() / len(seeds):6.1f} per Bob, mean surprise {100 * u[r, :, 3_000:3_300][k].mean():5.1f}")
