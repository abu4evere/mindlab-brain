"""Only to set the scales, no exam (Bobs 4000-4005, today's Bob with the fly's cells, engine of look 21): how alike are the moments of two bites, at home and between two houses?   python scale_look.py
What he sees is the raw view (32 numbers), averaged over the last few steps (rate 1 = only this step). Nothing about walls or foods is told."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "context"))
import context as X  # noqa: E402

RATES = (1.0, 0.5, 0.3, 0.1)


def one(seed):
    L = X.bob(seed)
    ag, S, out = L.ag, [], []
    act = ag.act
    ag.act = lambda o: (S.append(o.senses.copy()), act(o))[1]
    r = [L.go((0,), 0, 3_000), L.go((1,), 1, 1_000), L.go((3,), 2, 1_000)]
    S, r = np.array(S), np.concatenate(r)
    bite = np.flatnonzero(r[:, 2] + r[:, 3])
    for q in RATES:
        m, M = S[0].copy(), []
        for s in S:
            m = m + q * (s - m)
            M.append(m)
        M = np.array(M)
        h, a = bite[(bite > 500) & (bite < 3_000)], bite[(bite >= 3_010) & (bite < 4_000)]
        D = lambda x, y: np.sqrt(((M[x][:, None] - M[y][None]) ** 2).sum(2))
        hh, ah, aa = D(h, h), D(a, h), D(a, a)
        np.fill_diagonal(hh, np.inf), np.fill_diagonal(aa, np.inf)
        any_ = np.arange(2_000, 3_000, 7)
        nh = D(any_, h)
        out.append((np.percentile(hh.min(1), (50, 95)), np.percentile(np.sort(hh, 1)[:, 4], (50, 95)), np.median(hh[np.isfinite(hh)]), np.percentile(ah.min(1), (5, 50)), np.median(ah), np.percentile(np.sort(aa, 1)[:, 4], 50), np.percentile(nh.min(1), (50, 95))))
    return len(h), len(a), out


if __name__ == "__main__":
    with ProcessPoolExecutor(6) as ex:
        for seed, (nh, na, o) in zip(range(4000, 4006), ex.map(one, range(4000, 4006))):
            print(f"\nBob {seed}: {nh} bites at home after 500 steps, {na} in the new house")
            for q, x in zip(RATES, o):
                print(f"  rate {q}: home to home nearest {x[0].round(2)} (50, 95%), fifth nearest {x[1].round(2)}, typical {x[2]:.2f} | new house to home nearest {x[3].round(2)} (5, 50%), typical {x[4]:.2f} | new to new fifth nearest {x[5]:.2f} | any step at home to nearest bite {x[6].round(2)}")
