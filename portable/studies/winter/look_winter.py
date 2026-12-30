"""The first count of the look at the winter copy: exactly the lines of design/portable_brain/winter_copy_v1.md. Written before the first life."""
import numpy as np

from bob_winter import BOBS, HUNGER, LAWS, STEPS, YEAR, file

T7 = 2.365                                                                  # 95 %, 8 lands; other numbers of lands below
T = {2: 12.706, 3: 4.303, 4: 3.182, 5: 2.776, 6: 2.571, 7: 2.447, 8: T7}
OLD, YOUNG = 2_000, (200, 600)


def span(v):
    v = np.asarray(v, float)
    v = v[~np.isnan(v)]
    if len(v) < 2:
        return np.nan, np.nan, np.nan
    e = T.get(len(v), 2.0) * v.std(ddof=1) / len(v) ** .5
    return v.mean(), v.mean() - e, v.mean() + e


say = lambda v: "{:+.0f} [{:+.0f}, {:+.0f}]".format(*span(v))


def takes(x):
    """Good taken minus bad taken, of 100, at hunger 0, for each exam."""
    return 100 / 12 * (x[:, 5] - x[:, 8])


def full(r):
    """One land. Every Bob who was examined at 2,000 steps of age or more: his mean from then on, and what it was when he was young (200 to 600 steps old)."""
    e, late, rise = r["exams"], [], []
    for n in np.unique(e[:, 1]):
        x = e[e[:, 1] == n]
        o, y = x[x[:, 2] >= OLD], x[(x[:, 2] >= YOUNG[0]) & (x[:, 2] <= YOUNG[1])]
        if len(o):
            late.append(takes(o).mean())
            rise.append(takes(o).mean() - takes(y).mean() if len(y) else np.nan)
    return np.mean(late) if late else np.nan, np.nanmean(rise) if len(rise) and not np.isnan(rise).all() else np.nan


def season(r, matched=False):
    """One land. For every spring exam of a Bob of 1,000 steps or more that has an autumn exam of his half a year before or after: autumn minus spring. Matched: what of it is left when his fat and his hunger of the last 50 steps are the same (one straight line over all exams of the land)."""
    e = r["exams"][r["exams"][:, 2] >= 1_000]
    if len(e) < 10:
        return np.nan
    y, half = takes(e), YEAR // 2
    if matched:
        X = np.c_[np.ones(len(e)), e[:, 3], e[:, 4], e[:, 0] % YEAR < half]
        X = np.hstack([X[:, 1:]] + [(e[:, 1] == n)[:, None].astype(float) for n in np.unique(e[:, 1])])
        return float(np.linalg.lstsq(X, y, rcond=None)[0][2])
    at, d = {(n, t): v for n, t, v in zip(e[:, 1], e[:, 0], y)}, []
    for (n, t), v in at.items():
        if t % YEAR == YEAR * 3 // 4:
            q = [at[n, u] for u in (t - half, t + half) if (n, u) in at]
            if q:
                d.append(np.mean(q) - v)
    return np.mean(d) if d else np.nan


def meadow(r):
    """In his life, 1,000 steps old or more, not hungry (under .05), a good ripe fruit one step away: of 100 such moments he takes it; in the falling and in the rising half of the year."""
    b = r["book"]
    b = b[(b[:, 2] >= 1_000) & (b[:, 3] < .05)]
    f = b[:, 0] % YEAR < YEAR // 2
    m = lambda x: 100 * x[:, 7].mean() if len(x) >= 20 else np.nan
    return m(b), m(b[f]), m(b[~f]), len(b)


def show(out, lands):
    R = {(w, l): {s: dict(np.load(file(w, l, s))) for s in lands if file(w, l, s).exists()} for w in BOBS for l in LAWS}
    for w in BOBS:
        if not all(R[w, l] for l in LAWS):
            continue
        print(f"\n{w} (counts {BOBS[w]:g} a step)")
        F, S, M = {}, {}, {}
        for l in LAWS:
            r = R[w, l]
            F[l], S[l], M[l] = {s: full(x) for s, x in r.items()}, {s: (season(x), season(x, True)) for s, x in r.items()}, {s: meadow(x) for s, x in r.items()}
            L = [x["lives"] for x in r.values()]
            a = np.vstack(L)
            one = a[a[:, 0] < 12]
            born = np.mean([np.mean([takes(x["exams"][x["exams"][:, 0] == 2]).mean()]) for x in r.values()])
            e = np.vstack([x["exams"] for x in r.values()])
            e = e[e[:, 2] >= OLD]
            print(f"  {l:5s} {len(r)} lands | first ones: starved {100 * (one[:, 4] == 1).mean():.0f} of 100, lived {one[:, 3].mean():.0f} steps, children of 100: {100 * one[:, 5].mean():.0f} | good fruits in 1,000 steps {1000 * a[:, 6].sum() / a[:, 3].sum():.1f}, when full {1000 * a[:, 7].sum() / a[:, 3].sum():.1f}"
                  f" | mean hunger {100 * np.nanmean([np.nanmean(x['year'][:, 2]) for x in r.values()]):.0f}, fat {np.nanmean([np.nanmean(x['year'][:, 3]) for x in r.values()]):.2f} | alive at the end {np.mean([(x['lives'][:, 2] + x['lives'][:, 3] >= STEPS).sum() for x in r.values()]):.1f}")
            if len(e):
                print(f"        exam, {len(np.unique(e[:, 1]))}+ Bobs of {OLD} steps or more, of 100: good fruit taken at hunger {HUNGER}: {(100 / 12 * e[:, 5:8].mean(0)).round().astype(int).tolist()}, bad {(100 / 12 * e[:, 8:11].mean(0)).round().astype(int).tolist()}; good minus bad when full {say([v[0] for v in F[l].values()])}, at birth {born:+.0f}, risen since he was young {say([v[1] for v in F[l].values()])}")
            print(f"        in his life, full and a good fruit one step away ({sum(v[3] for v in M[l].values())} times): takes it {np.nanmean([v[0] for v in M[l].values()]):.0f} of 100; falling half {np.nanmean([v[1] for v in M[l].values()]):.0f}, rising half {np.nanmean([v[2] for v in M[l].values()]):.0f}")
        both = lambda p, q, X, i: [X[p][s][i] - X[q][s][i] for s in lands if s in X[p] and s in X[q]]
        d, r = both("new", "old", F, 0), both("new", "old", F, 1)
        q1 = span(d)[1] > 0 and span(r)[0] > 0
        print(f"  FIRST, new law minus old, good minus bad when full: {say(d)}; the same for how much it rose in the same Bobs: {say(r)}  ->  {'SEEN' if q1 else 'not seen' if span(d)[2] > 0 or np.isnan(span(d)[2]) else 'THE OTHER WAY'}")
        a, m, c = [v[0] for v in S["new"].values()], [v[1] for v in S["new"].values()], both("new", "still", S, 0)
        q2 = span(a)[1] > 0 and span(m)[1] > 0 and span(c)[1] > 0
        print(f"  SECOND, autumn minus spring: {say(a)}; with the same fat and the same hunger behind him: {say(m)}; without seasons the same count gives {say([v[0] for v in S['still'].values()])}; the difference {say(c)}  ->  {'SEEN' if q2 else 'not seen'}")
        print(f"  beside: in his life, new minus old {say(both('new', 'old', M, 0))}; falling minus rising half: {say([v[1] - v[2] for v in M['new'].values()])}, without seasons {say([v[1] - v[2] for v in M['still'].values()])}")
