"""Looked at afterwards (no line, no guess): does the life before the first felt meal help? "late" has walked, smelled and eaten 480 steps without feeling a meal. Set beside "law" at the same number of steps SINCE meals are felt, and at the same number of good meals felt.  python nose_latent.py 900 948"""
import sys
import numpy as np
D, L = "../../output/bob_nose/", range(int(sys.argv[1]), int(sys.argv[2]))
rng = np.random.default_rng(0)
def say(v):
    v = np.array([x for x in v if x == x]); b = v[rng.integers(0, len(v), (10_000, len(v)))].mean(1)
    return f"{v.mean():+5.1f} [{np.quantile(b, .005):+.1f}, {np.quantile(b, .995):+.1f}]"
def rows(arm, s, off, alive):
    z = np.load(D + f"{arm}/{s}.npz"); e, m = z["exams"], z["book"]; out = []
    for n in np.unique(e[:, 0]):
        r = e[e[:, 0] == n]
        if r[:, 1].max() < alive: continue
        good = m[(m[:, 0] == n) & (m[:, 8] == 1)][:, 1]
        out += [(a - off, (g - b) / 16 * 100, ((good > off) & (good <= a)).sum()) for _, a, g, b, *_ in r if a >= off]
    return np.array(out, float).reshape(-1, 3)
for alive, word in ((0, "all"), (2016, "only those alive at 2,016")):
    A, B = {s: rows("law", s, 0, alive) for s in L}, {s: rows("late", s, 480, alive) for s in L}
    pick = lambda R, c, lo, hi: R[(R[:, c] >= lo) & (R[:, c] <= hi)][:, 1].mean() if ((R[:, c] >= lo) & (R[:, c] <= hi)).any() else np.nan
    print(word, "| steps since meals are felt: law | late | late minus law | good meals felt, law, late")
    for lo, hi in ((0, 0), (48, 192), (240, 432), (480, 672), (720, 912), (960, 1152), (1200, 1392)):
        a, b = [pick(A[s], 0, lo, hi) for s in L], [pick(B[s], 0, lo, hi) for s in L]
        me = lambda R: np.nanmean([R[s][(R[s][:, 0] >= lo) & (R[s][:, 0] <= hi)][:, 2].mean() for s in L])
        print(f"  {lo:4d} to {hi:4d}  {say(a)} | {say(b)} | {say(np.array(b) - np.array(a))} | {me(A):.1f} {me(B):.1f}")
    print(word, "| good meals felt")
    for lo, hi in ((0, 0), (1, 1), (2, 2), (3, 4), (5, 7), (8, 11), (12, 16)):
        a, b = [pick(A[s], 2, lo, hi) for s in L], [pick(B[s], 2, lo, hi) for s in L]
        print(f"  {lo:2d} to {hi:2d}  {say(a)} | {say(b)} | {say(np.array(b) - np.array(a))}")
