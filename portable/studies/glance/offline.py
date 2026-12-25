"""How does he know where he is, at first glance? Several ways of sorting what he sees into places, tried on the saved streams of six old Bobs (stream.py). No exam.   python offline.py
slow look: averaged with `rate`; a new place is founded when it is further than `near` from every place. first glance: the place whose middle is nearest to what he sees now (averaged with `quick`; 1 = only this moment)."""
import numpy as np
import stream as S

X = np.load(S.OUT / "stream.npy").astype(float)


def places(x, rate, near, quick, real, stay=1):
    """place at every step: founded by the slow look, known by the quick one; a place counts only after `real` steps in it"""
    slow, fast, mu, n, at, sl = x[0].copy(), x[0].copy(), [], [], [], []
    for s in x:
        slow += rate * (s - slow)
        fast += quick * (s - fast)
        d = [((slow - m) ** 2).sum() for m in mu]
        p = int(np.argmin(d)) if d else -1
        if p < 0 or d[p] > near ** 2:
            mu.append(slow.copy()), n.append(0)
            p = len(mu) - 1
        n[p] += 1
        mu[p] += (slow - mu[p]) / min(n[p], 1_000)
        sl.append(p)
        ok = [k for k in range(len(mu)) if n[k] >= real]
        at.append(p if n[p] < real or not ok else ok[int(np.argmin([((fast - mu[k]) ** 2).sum() for k in ok]))])   # a place he does not know well yet is that new place
    return np.array(at), np.array(sl), len(mu), sum(k >= real for k in n)


if __name__ == "__main__":
    print("home seen as his main home place, the last 2,000 steps at home | away seen as the main away place, last 1,500 | away called home | first moment away | first moments home again: 1st, 2nd, 3rd, 5th, 10th step right | places (real)")
    for rate, near, real in ((.2, 1.2, 1), (.1, 1.2, 1), (.1, 1.2, 30), (.05, 1.2, 30), (.05, 1.0, 30), (.1, 1.0, 30), (.02, 1.0, 30)):
        for quick in (rate, .5, 1.0):
            r = []
            for x in X:
                at, sl, n, m = places(x, rate, near, quick, real)
                h, a = at[1_000:3_000], at[3_500:5_000]
                H, A = np.bincount(h[h >= 0]).argmax(), np.bincount(a[a >= 0]).argmax()
                homes = set(np.unique(h[h >= 0]))
                away = at[3_000:5_000]
                notice = np.flatnonzero(np.convolve(~np.isin(away, list(homes)), np.ones(10), "valid") >= 9)
                back = at[5_000:]
                r.append([100 * (h == H).mean(), 100 * (a == A).mean(), 100 * np.isin(a, list(homes)).mean(), notice[0] if len(notice) else 2_000, *(100 * (back[k] in homes) for k in (0, 1, 2, 4, 9)), 100 * np.isin(back, list(homes)).mean(), n, m])
            print(f"slow {rate:<5} near {near} real {real:<3} glance {quick:<5} " + "  ".join(f"{v:6.1f}" for v in np.mean(r, 0)))
