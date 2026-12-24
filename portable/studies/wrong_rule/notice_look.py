"""Look 13 (24 Dec 2026): could a Bob with the fly's cells notice by himself that the rule has changed? No labels: only his own body and his own surprise.
A moment counts when his need moves far more than it usually does (10 x its middle move). He looks at his last 5 such moments: were they more than 2 x as surprising as the 60 before them? Then he has noticed.
(5 and 2 were chosen by me on the surprises of today's Bob in surprise.npz, 4000-4047. Here: FLY, old numbers 4024-4047.) Not a test, no rule.   python notice_look.py 6
Roads after 3,000 steps at home: stays; other walls, his rule; other walls, the other rule for 3,000 steps and then home again for 1,000."""
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import mixing as M

X = M.X
SEEDS, K, LIMIT, USUAL, BIG = range(4024, 4048), 5, 2.0, 60, 10
ROADS = {"stays at home": ((0, 1_000),), "other walls, his rule": ((X.T.SAME, 1_000),), "other rule, then home again": ((X.T.TURNED, 3_000), (0, 1_000))}


def watch(L, kind):
    ag, w, rows, learn = L.ag, L.world, [], L.ag.learn
    W, b, k = M.cells("fly", 200, L.seed) if kind == "fly" else (np.zeros((24, 0)), np.zeros(0), 0)

    def l(o, a, x):
        m, hd = ag.model.params, ag._bundles[0].head.params
        z, e = ag._pending["z"], ag._bundles[0].adapter.act_emb[a]
        if k:
            g = z @ W + b
            z = np.r_[z, np.maximum(g - np.sort(g)[len(g) - k], 0)]
        f = (z @ m["lin_z.W"] + m["lin_z.b"]) * (e @ m["lin_a.W"] + m["lin_a.b"])
        want = f @ hd["lin_on.W"] + hd["lin_on.b"] + np.r_[z, e] @ hd["lin_sn.W"] + hd["lin_sn.b"]
        did = np.asarray(x.needs) - np.asarray(o.needs)
        rows.append((abs(float((did - want)[0])), float(did[0]), -1 if w.ate < 0 else int(w.ate == w.good)))
        return learn(o, a, x)
    ag.learn = l
    return rows


def notices(u, did):
    """The steps at which he notices, only from what he has lived so far."""
    out, late, usual = [], [], np.median(np.abs(did[:1_000]))
    for t in np.where(np.abs(did) > BIG * usual)[0]:
        late.append(u[t])
        if len(late) >= K + 30 and np.mean(late[-K:]) > LIMIT * np.mean(late[-K - USUAL:-K]):
            out.append(int(t))
    return np.array(out)


def one(a):
    seed, road = a
    L = M.life(seed, "fly")
    rows = watch(L, "fly")
    L.go((0,), 0, X.T.GROW)
    for i, (h, n) in enumerate(ROADS[road]):
        L.go((h,), 1 + i if h else 0, n)
    r = np.array(rows)
    return r, notices(r[:, 0], r[:, 1])


if __name__ == "__main__":
    with ProcessPoolExecutor(int(sys.argv[1])) as ex:
        got = list(ex.map(one, [(s, r) for r in ROADS for s in SEEDS]))
    n = len(SEEDS)
    for i, road in enumerate(ROADS):
        G = got[i * n:(i + 1) * n]
        first = lambda a, b: [(h[(h >= a) & (h < b)] - a) for _, h in G]
        say = lambda a, b: f"{np.mean([len(h) > 0 for h in first(a, b)]) * 100:3.0f}% of Bobs, middle step {np.median([h[0] if len(h) else b - a for h in first(a, b)]):.0f}"
        print(f"{road}\n   notices at home, steps 1,500 to 3,000 (false): {say(1_500, 3_000)}\n   notices in the 1,000 steps after moving: {say(3_000, 4_000)}")
        for bite, name in ((1, "good bite"), (0, "bad bite"), (-1, "no bite")):
            q = np.concatenate([r[3_000:3_300][r[3_000:3_300, 2] == bite, 0] for r, _ in G])
            print(f"      {name}: surprise {100 * q.mean():.1f} ({len(q) / n:.1f} per Bob in 300 steps)")
        if len(ROADS[road]) > 1:
            print(f"   notices there, steps 1,000 to 3,000: {say(4_000, 6_000)}\n   notices in the 1,000 steps after coming home: {say(6_000, 7_000)}")
