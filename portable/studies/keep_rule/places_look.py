"""Only to set the scales, no exam (Bobs 4000-4005): if he sorts his averaged view into places by himself (near a place he knows = that place, else a new one), does he find the two houses?   python places_look.py
Home 3,000 steps, other walls 1,000, home again 300, his walls with the rule turned 300 (looks the same as home)."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "context"))
import context as X  # noqa: E402

SETS = [(r, q) for r in (0.3, 0.2, 0.1) for q in (0.8, 1.0, 1.2)]
PART = ((0, 3_000), (3_000, 4_000), (4_000, 4_300), (4_300, 4_600))


def one(seed):
    L = X.bob(seed)
    ag, S = L.ag, []
    act = ag.act
    ag.act = lambda o: (S.append(o.senses.copy()), act(o))[1]
    for h, w, n in ((0, 0, 3_000), (1, 1, 1_000), (0, 2, 300), (3, 3, 300)):
        L.go((h,), w, n)
    out = []
    for rate, q in SETS:
        m, mu, cnt, at = S[0].copy(), [], [], []
        for s in S:
            m = m + rate * (s - m)
            d = [np.sqrt(((m - u) ** 2).sum()) for u in mu]
            p = int(np.argmin(d)) if d else -1
            if p < 0 or d[p] > q:
                mu.append(m.copy()), cnt.append(1), at.append(len(mu) - 1)
                continue
            cnt[p] += 1
            mu[p] = mu[p] + (m - mu[p]) / min(cnt[p], 1_000)
            at.append(p)
        at = np.array(at)
        n = len(mu)
        c = np.array([np.bincount(at[a:b], minlength=n) for a, b in PART])
        home, away = int(c[0].argmax()), int(c[1].argmax())
        first = lambda a, p: int(np.argmax(at[a:] == p))
        out.append((n, 100 * c[0, home] / 3_000, 100 * c[1, away] / 1_000, home != away, 100 * c[1, home] / 1_000, 100 * c[2, home] / 300, 100 * c[2, away] / 300, 100 * c[3, home] / 300, first(3_000, away), first(4_000, home)))
    return out


if __name__ == "__main__":
    with ProcessPoolExecutor(6) as ex:
        E = np.array(list(ex.map(one, range(4000, 4006))), float)
    print("rate, near | places, % of home in the home place, % of away in the away place, two different places, % of away called home, home again: % home, % away, rule turned: % home, steps until away / home is seen")
    for i, k in enumerate(SETS):
        print(k, " mean", E[:, i].mean(0).round(1), " worst", np.r_[E[:, i, 0].max(), E[:, i, 1:4].min(0), E[:, i, 4].max(), E[:, i, 5].min(), E[:, i, 6].max(), E[:, i, 7].min(), E[:, i, 8:].max(0)].round(0))
