"""The first count of the look at the land where fat is heavy: exactly the lines of design/portable_brain/heavy_fat_v1.md. Written before the first life."""
import json

import numpy as np

from bob_heavy import COUNTS, LANDS, LAWS, file
from look_winter import span

OLD, YOUNG = 2_000, (200, 600)
say = lambda v: "{:+.1f} [{:+.1f}, {:+.1f}]".format(*span(v))
FULL, HUNGRY = 4, 6                                                         # columns of an exam: step, name, age, fat, walks of 12 at hunger 0, .3, .6


def land(r):
    """One land, of 100 first moves how many are walks, mean over its Bobs of OLD steps or more: at hunger 0; at .6; how the same Bobs changed at 0 since they were young; at .6."""
    e, out = np.array(r["exams"], float), []
    for n in np.unique(e[:, 1]):
        x = e[e[:, 1] == n]
        o, y = x[x[:, 2] >= OLD], x[(x[:, 2] >= YOUNG[0]) & (x[:, 2] <= YOUNG[1])]
        if len(o):
            a = 100 / 12 * o[:, [FULL, HUNGRY]].mean(0)
            out.append([*a, *(a - 100 / 12 * y[:, [FULL, HUNGRY]].mean(0) if len(y) else (np.nan, np.nan))])
    return [*(np.nanmean(out, 0) if out else [np.nan] * 4), len(out)]


def life(r):
    """In his life, 2,000 steps old or more: of 100 moments full with nothing near he walks; full with a fruit near; else. And hunger felt x 1000 over all moments, good fruits in 100 steps, his fat, moments."""
    q = np.sum([p for v in r["lives"] for p in v["pieces"][5:]] or [[0] * 10], 0)
    n = max(1, q[0] + q[2] + q[4])
    return [100 * q[1] / max(1, q[0]), 100 * q[3] / max(1, q[2]), 100 * q[5] / max(1, q[4]), 1000 * q[7] / n, 100 * q[9] / n, q[8] / n, n]


def show(kinds=COUNTS, lands=LANDS):
    with np.errstate(all="ignore"):
        for who in kinds:
            R = {l: {s: json.loads(file(who, l, s).read_text()) for s in lands if file(who, l, s).exists()} for l in LAWS}
            both = sorted(set(R["light"]) & set(R["heavy"]))
            if len(both) < 2:
                continue
            E = {l: np.array([land(R[l][s]) for s in both]) for l in LAWS}
            d = E["heavy"] - E["light"]
            print(f"\n{who}: {len(both)} lands. Of 100 first moves in the empty land he walks (a newborn {100 / 12 * np.mean([e[4] for s in both for e in R['light'][s]['exams'] if e[0] == 2]):.0f} at hunger 0, dice 75)")
            for l in LAWS:
                print(f"  {l:5s} full {np.nanmean(E[l][:, 0]):3.0f} (since young {np.nanmean(E[l][:, 2]):+.0f}), very hungry {np.nanmean(E[l][:, 1]):3.0f} (since young {np.nanmean(E[l][:, 3]):+.0f}); Bobs of {OLD} steps or more: {E[l][:, 4].astype(int).tolist()}")
            a, b, c = d[:, 0], d[:, 2], d[:, 0] - d[:, 1]
            A, B, C = (span(v)[2] < 0 for v in (a, b, c))
            print(f"  1. heavy minus light, full: {say(a)}  {'YES' if A else 'no'}\n  2. the same Bobs since they were young, heavy minus light: {say(b)}  {'YES' if B else 'no'}\n  3. full more than very hungry: {say(c)}  {'YES' if C else 'no'}")
            print("  =>", "HE LEARNED TO REST WHEN HE IS FULL" if A and B and C else "he learned to walk less, not shown: when full" if A and B else "they walk less, but learning is not shown (who walks may die)" if A else "not shown that he learned anything about walking")
            for l in LAWS:
                L = np.array([life(R[l][s]) for s in both])
                v = [x for s in both for x in R[l][s]["lives"]]
                print("  in his life, {:5s}: walks, full and nothing near {:.0f}, full and a fruit near {:.0f}, else {:.0f} of 100; hunger felt {:.0f}, good fruits {:.1f} in 100 steps, fat {:.2f}; Bobs {}, starved {}, children {}, lived {:.0f}".format(
                    l, *np.mean(L[L[:, 6] > 1], 0)[:6], len(v), sum(x["why"] == "hunger" for x in v), sum(x["children"] for x in v), np.mean([x["lived"] for x in v])))
