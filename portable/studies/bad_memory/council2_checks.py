"""What the council asked for in round 2 (23 Dec 2026), from the spare Bobs that already lived; no new Bob is born here. Described only, no rule of the repeat is changed.
1. Self-bites: does NEW (O_FRESH) bite himself more than TODAY, or only more than OWN? Walls and bites together?  2. The share of his own school apples kept, NEW minus TODAY, directly.
3. How often would the real test pass with a bite guard, with the direct share, and with a stricter school limit (-20%, -15%)? Same pretend tests as again_power.py: 400 per size, 1,000 draws each."""
import json

import numpy as np

A = json.load(open("D:/mindlab/portable/output/try_again.json"))
o, r, w = (json.load(open(f"D:/mindlab/portable/output/{f}.json")) for f in ("try_own", "try_relive", "which_part"))
old = {"today": {s: dict(twin=x["twin"], away=x["away"], life=x["away_life"]) for s, x in w.items()}, "own": o["own"], "o_fresh": r["o_fresh"]}
ARMS, EX = ("today", "own", "o_fresh"), 20


def table(src):  # Bob x (twin 5, away 5, lives 2): wall chances, wall crashes, body chances, bites, apples
    S = sorted(set.intersection(*(set(src[a]) for a in ARMS)))
    return {a: np.array([[*src[a][s]["twin"][:5], *src[a][s]["away"][:5], *src[a][s]["life"][:2]] for s in S], float) for a in ARMS}


def rates(X, i):
    Y = i @ X
    n = i.shape[1]
    return dict(ap_s=Y[:, 4] / n / EX, ap_b=Y[:, 9] / n / EX, wall=1000 * Y[:, 6] / Y[:, 5], bite=1000 * Y[:, 8] / Y[:, 7], bite_s=1000 * Y[:, 3] / Y[:, 2], both=(Y[:, 6] + Y[:, 8]) / n / EX,
                kept=100 * Y[:, 9] / Y[:, 4], lost=(Y[:, 4] - Y[:, 9]) / n / EX, bw=100 * Y[:, 11] / Y[:, 10])


if __name__ == "__main__":
    new, before = table(A), table(old)
    sets = {"96 new": new, "48 old (O_FRESH was chosen on them)": before, "all 144": {a: np.concatenate([before[a], new[a]]) for a in ARMS}}
    words = dict(bite="bites per 1,000 chances", wall="walls per 1,000 chances", both="walls + bites per life", kept="% of own school apples kept", lost="apples lost per life", bite_s="bites after SCHOOL")
    for name, T in sets.items():
        n = len(T["today"])
        d = np.random.default_rng(0).integers(0, n, (10_000, n))
        i = np.stack([np.bincount(x, minlength=n) for x in d]).astype(float)
        m, b = ({a: rates(T[a], j) for a in ARMS} for j in (np.ones((1, n)), i))
        print(name)
        for k, t in words.items():
            print(f"  {t:28s}", " | ".join(f"{a} {m[a][k][0]:.2f}" for a in ARMS), "|", "; ".join(f"NEW minus {z} {m['o_fresh'][k][0] - m[z][k][0]:+.2f} [{np.percentile(b['o_fresh'][k] - b[z][k], 2.5):+.2f}, {np.percentile(b['o_fresh'][k] - b[z][k], 97.5):+.2f}]" for z in ("today", "own")))
    g = np.random.default_rng(0)
    for name in ("96 new", "all 144"):
        T, n0 = sets[name], len(sets[name]["today"])
        for n in (576, 960):
            ok, names = np.zeros(7), ("bite guard", "kept share above", "school -25%", "school -20%", "school -15%", "all four + both new", "same with -20%")
            for _ in range(400):
                pick, i = g.integers(0, n0, n), g.multinomial(n, np.full(n, 1 / n), 1000).astype(float)
                t, f = (rates(T[a][pick], i) for a in ("today", "o_fresh"))
                mt, mf = (rates(T[a][pick], np.ones((1, n))) for a in ("today", "o_fresh"))
                guard = lambda k: np.percentile(f[k] - t[k], 97.5) < 14 and mf[k][0] <= mt[k][0]  # noqa: E731
                sch = np.percentile(f["ap_s"] - t["ap_s"], 2.5) / mt["ap_s"][0]
                rest = np.percentile(f["ap_b"] - t["ap_b"], 2.5) > 0 and guard("wall") and np.percentile(f["bw"] - t["bw"], 2.5) > -5
                bite, kept = guard("bite"), np.percentile(f["kept"] - t["kept"], 2.5) > 0
                ok += [bite, kept, sch > -.25, sch > -.2, sch > -.15, rest and bite and kept and sch > -.25, rest and bite and kept and sch > -.2]
            print(f"{name}, {n} Bobs in the real test:", " | ".join(f"{k} {v / 4:.0f}%" for k, v in zip(names, ok)))
