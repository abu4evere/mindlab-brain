"""How many Bobs does the real test need? Resampled from the 144 spare Bobs that lived through TODAY, OWN and O_FRESH (48 old ones, 96 new ones): how often would each rule of draft v3 hold,
if the truth is what these Bobs show? 400 pretend tests per size, 1,000 bootstrap draws in each. The 48 old Bobs helped to choose O_FRESH, so the same is shown for the 96 new ones alone."""
import json

import numpy as np

A = json.load(open("D:/mindlab/portable/output/try_again.json"))
o, r, w = (json.load(open(f"D:/mindlab/portable/output/{f}.json")) for f in ("try_own", "try_relive", "which_part"))
old = {"today": {s: dict(twin=x["twin"], away=x["away"], life=x["away_life"]) for s, x in w.items()}, "own": o["own"], "o_fresh": r["o_fresh"]}
g, EX = np.random.default_rng(0), 20


def rates(X, i):  # X: Bob x numbers; i: draws x Bobs, how often each Bob is in the draw
    Y = i @ X
    return dict(ap_s=Y[:, 0] / i.shape[1] / EX, ap_b=Y[:, 1] / i.shape[1] / EX, wall_b=1000 * Y[:, 3] / Y[:, 2], bw=100 * Y[:, 5] / Y[:, 4])


def table(src):
    S = sorted(set.intersection(*(set(src[a]) for a in ("today", "own", "o_fresh"))))
    return {a: np.array([[src[a][s]["twin"][4], src[a][s]["away"][4], src[a][s]["away"][0], src[a][s]["away"][1], *src[a][s]["life"][:2]] for s in S], float) for a in ("today", "own", "o_fresh")}


new = table(A)
both = {a: np.concatenate([table(old)[a], new[a]]) for a in new}
for name, T in (("96 new Bobs", new), ("all 144", both)):
    n0 = len(T["today"])
    for n in (144, 288, 432, 576):
        ok = np.zeros(6)
        for _ in range(400):
            pick = g.integers(0, n0, n)
            i = g.multinomial(n, np.full(n, 1 / n), 1000).astype(float)
            t, f, q = (rates(T[a][pick], i) for a in ("today", "o_fresh", "own"))
            m = {a: rates(T[a][pick], np.ones((1, n))) for a in ("today", "o_fresh")}
            lo = lambda v, p=2.5: np.percentile(v, p)  # noqa: E731
            wall = f["wall_b"] - t["wall_b"]
            R = [lo(f["ap_b"] - t["ap_b"]) > 0, np.percentile(wall, 97.5) < 14 and m["o_fresh"]["wall_b"][0] <= m["today"]["wall_b"][0], lo(f["ap_s"] - t["ap_s"]) > -.25 * m["today"]["ap_s"][0], lo(f["bw"] - t["bw"]) > -5]
            ok += [*R, all(R), lo(f["ap_b"] - q["ap_b"]) > 0]
        print(f"{name}, {n} Bobs: helps {ok[0] / 4:.0f}% | walls {ok[1] / 4:.0f}% | school {ok[2] / 4:.0f}% | Button World {ok[3] / 4:.0f}% | all four {ok[4] / 4:.0f}% | beats OWN {ok[5] / 4:.0f}%")
