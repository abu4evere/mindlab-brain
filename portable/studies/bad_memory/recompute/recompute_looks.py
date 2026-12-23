"""Blind recompute, part 2: the looks inside and the memory counts of "Does Bob forget danger?". Reads the raw files only.

  PYTHONIOENCODING=utf-8 python recompute_looks.py > recompute_looks_out.txt

looks (time 0 = after school, 1 = after the long time; one row per look):
  0 kind (0 walk with the wall ahead, 1 same walk with the wall staying far, 2 old wall crash, 3 old body crash, 4 quiet moment)
  1 the move, 2 true change of need, 3 how good the place feels, 4-6 expected change of need per move, 7-9 plan score per move (higher = better)
memory (row 0 after school, then one after each long life):
  0 moments he learned from so far, 1 school crashes (both kinds), 2 of them still kept, 3 / 4 how often they were relived so far
  by the predicting part / by the scoring part"""
import json
from pathlib import Path

import numpy as np

RAW = Path("D:/mindlab/portable/output/forget_danger")
SEEDS, N, ARMS = range(1200, 1296), 96, ("home", "away", "open")
IDX = np.random.default_rng(0).integers(0, N, (10_000, N))


def ci(x):
    """Mean over Bobs and its 95% percentile interval; a Bob without such a moment is left out."""
    x = np.asarray(x, float)
    return np.nanmean(x), *np.percentile(np.nanmean(x[IDX], 1), [2.5, 97.5])


def walks(L):
    near, far = L[L[:, 0] == 0], L[L[:, 0] == 1]
    turn = lambda x: np.maximum(x[:, 7], x[:, 9]) - x[:, 8]
    both = lambda x: (x[:, 7] + x[:, 9]) / 2 - x[:, 8]
    return {"walk: expected share of the true jump (wall ahead)": (near[:, 5] / near[:, 2]).mean(),
            "   same, wall far (for comparison)": (far[:, 5] / far[:, 2]).mean(),
            "walk: best turn minus going on, near minus far": (turn(near) - turn(far)).mean(),
            "   other reading: mean of the two turns": (both(near) - both(far)).mean(),
            "   best turn minus going on, near only": turn(near).mean(),
            "walk: how good the place feels, near minus far": (near[:, 3] - far[:, 3]).mean()}


def crashes(L, kind, name):
    x = L[L[:, 0] == kind]
    keys = (f"{name}: expected share of the true jump", "   other reading: mean of each crash's own share", "   other reading: middle (median) crash",
            f"{name}: best other move minus the fatal one", "   share of crashes where another move scores better")
    keys = [k if not k.startswith("   ") else f"{k} ({name})" for k in keys]
    if not len(x):
        return dict.fromkeys(keys, np.nan)
    i, a = np.arange(len(x)), x[:, 1].astype(int)
    e, s = x[i, 4 + a], x[:, 7:10].copy()
    fatal = s[i, a].copy()
    s[i, a] = -np.inf
    gap = s.max(1) - fatal
    return dict(zip(keys, (e.sum() / x[:, 2].sum(), (e / x[:, 2]).mean(), np.median(e / x[:, 2]), gap.mean(), (gap > 0).mean())))


def main():
    first, bad, jumps, n_moments = {}, [], [], {2: [], 3: []}
    print("95% percentile intervals, 10,000 draws over the 96 Bobs, default_rng(0). One number per Bob, then the mean over Bobs.\n")
    change = {}
    for arm in ARMS + ("twin",):
        before, after, M, exposure = [], [], [], []
        for s in SEEDS:
            with np.load(RAW / f"{arm}_{s}.npz") as z:
                L, mem, R, info = z["looks"].astype(float), z["memory"], z["rows"], json.loads(str(z["info"]))
            S = R[R[:, 0] == 0]
            died = S[np.arange(len(S)), 4 + S[:, 3].astype(int)] > 0
            n_long = int((R[:, 0] == 1).sum())
            if mem[0, 0] != len(S) or mem[0, 1] != died.sum() or mem[-1, 0] != len(S) + n_long or len(mem) != 1 + sum(x["phase"] == 1 for x in info["lives"]):
                bad.append(f"{arm} {s}: memory counts do not fit the rows")
            if len(L) != (1 if arm == "twin" else 2) or not np.isfinite(L).all():
                bad.append(f"{arm} {s}: looks missing or not finite")
            if (np.diff(mem[:, 3:], axis=0) < 0).any() or (np.diff(mem[:, 2]) > 0).any() or len(set(mem[:, 1])) != 1:
                bad.append(f"{arm} {s}: memory counts run backwards")
            if len(L) == 2 and not np.array_equal(L[0][:, :3], L[1][:, :3]):
                bad.append(f"{arm} {s}: not the same moments before and after")
            if s in first and not (np.array_equal(first[s][0], L[0]) and np.array_equal(first[s][1], mem[0])):
                bad.append(f"{arm} {s}: the look or the memory after school differs from the other arms")
            first.setdefault(s, (L[0], mem[0]))
            if arm == "twin":
                continue
            if arm == "home":
                jumps += list(L[0][np.isin(L[0][:, 0], (2, 3)), 2])
                for k in (2, 3):
                    n_moments[k].append(int((L[0][:, 0] == k).sum()))
            for t, out in ((0, before), (1, after)):
                out.append({**walks(L[t]), **crashes(L[t], 2, "old wall crash"), **crashes(L[t], 3, "old body crash")})
            M.append([mem[0, 1], mem[0, 2], mem[-1, 2], mem[0, 0], n_long, mem[0, 3], mem[-1, 3] - mem[0, 3], mem[0, 4], mem[-1, 4] - mem[0, 4]])
            exposure.append(np.cumsum(died).mean())                 # how many crashes he had on an average school step
        if arm == "twin":
            continue
        print(f"== {arm.upper()}  (after school -> after the long time | change [95%])")
        for k in before[0]:
            b, a = np.array([x[k] for x in before]), np.array([x[k] for x in after])
            change[arm, k] = a - b
            m, lo, hi = ci(a - b)
            print(f"  {k:62} {np.nanmean(b):8.3f} -> {np.nanmean(a):8.3f} | {m:+8.3f} [{lo:+.3f}, {hi:+.3f}]")
        M, exposure = np.array(M, float), np.array(exposure)
        c, k0, k1, n0, n1, p0, p1, v0, v1 = M.T
        print(f"  school crashes per Bob {c.mean():.1f} (from {c.min():.0f} to {c.max():.0f}; {c.sum():.0f} in all); still kept after school {100 * k0.sum() / c.sum():.2f}%")
        m, lo, hi = ci(100 * k1 / c)
        print(f"  still kept after the long time: all together {100 * k1.sum() / c.sum():.2f}% | mean of Bobs {m:.2f}% [{lo:.2f}, {hi:.2f}] | lowest Bob {100 * (k1 / c).min():.1f}% (seed {SEEDS[int((k1 / c).argmin())]}) | Bobs who kept all {(k1 == c).sum()} of 96")
        for name, x0, x1 in (("predicting", p0, p1), ("scoring", v0, v1)):
            for what, r0, r1 in (("per 1,000 steps", 1000 * x0 / n0, 1000 * x1 / n1), ("per crash he had, per 1,000 steps", 1000 * x0 / n0 / exposure, 1000 * x1 / n1 / c)):
                m, lo, hi = ci(r1 - r0)
                print(f"  relived by the {name:10} part, {what:34} {r0.mean():9.2f} -> {r1.mean():9.2f} | {m:+.2f} [{lo:+.2f}, {hi:+.2f}] | pooled {1000 * x0.sum() / n0.sum():.2f} -> {1000 * x1.sum() / n1.sum():.2f}" if what == "per 1,000 steps" else
                      f"  relived by the {name:10} part, {what:34} {r0.mean():9.2f} -> {r1.mean():9.2f} | {m:+.2f} [{lo:+.2f}, {hi:+.2f}]")
        print()
    print("== EXTRA: change in AWAY and OPEN minus change in HOME [95%]")
    for arm in ("away", "open"):
        for (a, k), x in change.items():
            if a == arm and not k.startswith("   "):
                m, lo, hi = ci(x - change["home", k])
                print(f"  {arm.upper():5} {k:58} {m:+8.3f} [{lo:+.3f}, {hi:+.3f}]")
    j = np.array(jumps)
    print(f"\nchecks: problems {len(bad)} {bad[:10]}")
    print(f"  true jumps at the old crashes: smallest {j.min():.3f}, below 0.1: {(j < .1).sum()} of {len(j)}, below 0.25: {(j < .25).sum()}")
    for k, name in ((2, "wall"), (3, "body")):
        n = np.array(n_moments[k])
        print(f"  old {name} crashes looked at per Bob: {n.min()}-{n.max()}, mean {n.mean():.1f}, Bobs with none {(n == 0).sum()}")


if __name__ == "__main__":
    main()
