"""Second count of v15, written before the race (29 Dec 2026, 16:23). Own reading, own reckoning of the weights, own dice.   python both_second.py <output folder> <'' self blind> <H> [twice]      twice: instead of "even", two nets that both live by the recipe"""
import math
import random
import sys

import numpy as np

out, eyes, H = sys.argv[1], sys.argv[2], float(sys.argv[3])
base = f"{out}/outside_cifar" + (f"_{eyes}" if eyes else "") + "_told"
PLAN, rng = dict(turned="HAHAHA", many="HABHCABCHA"), random.Random(15)


def life(w, s):
    a, b = np.load(f"{base}/{w}/long_{s}.npz"), np.load(f"{base}/{w}/recent20_{s}.npz")
    c = np.load(f"{base}/{w}/longtwin_{s}.npz")["asked"].astype(float) if sys.argv[4:] == ["twice"] else b["asked"].astype(float)
    ha, hb, A, B, T, ends = a["heard"], b["heard"], a["asked"].astype(float), b["asked"].astype(float), a["truth"], [0, *a["ends"]]
    keep, la, lb, score = 2 ** (-2 / H), 0.0, 0.0, {k: [] for k in ("long", "last", "even", "mix")}     # a step brings two moments
    for t in range(len(ha)):
        if t % 10 == 0:
            m = max(la, lb)
            wa, wb = math.exp(la - m), math.exp(lb - m)
            for k, P in (("long", A[t // 10]), ("last", B[t // 10]), ("even", A[t // 10] + c[t // 10]), ("mix", wa * A[t // 10] + wb * B[t // 10])):
                score[k].append(100 * np.mean(np.argmax(P, 1) == T[t // 10]))
        la = keep * la + sum(math.log(max(.01, v)) for v in ha[t])
        lb = keep * lb + sum(math.log(max(.01, v)) for v in hb[t])
    plan, res = PLAN[w], {}
    for k, r in score.items():
        r = np.array(r)
        stay = lambda p: np.mean([r[t // 10] for t in range(ends[p] + 10, ends[p] + 101, 10)])
        res[k] = np.mean([v for i, v in enumerate(r) if 10 * i >= ends[1]]), np.mean([stay(p) for p in range(1, len(plan)) if plan[p] in plan[:p]]), np.mean([stay(p) for p in range(1, len(plan)) if plan[p] not in plan[:p]])
    return res


ok = {}
for w in PLAN:
    L = [life(w, s) for s in range(400, 408)]
    for i, name in enumerate(("whole", "back", "new")):
        for k in ("long", "last", "even"):
            d = [x["mix"][i] - x[k][i] for x in L]
            t = sorted(sum(rng.choices(d, k=8)) / 8 for _ in range(8_000))
            ok[w, name, k] = 1 if t[40] > 0 else -1 if t[7959] < 0 else 0
            print(f"{eyes or 'named'} {w} {name}: together {np.mean([x['mix'][i] for x in L]):.2f}, {k} {np.mean([x[k][i] for x in L]):.2f}, {sum(d) / 8:+.2f} [{t[40]:+.2f}, {t[7959]:+.2f}]{['', ' clear', ' clearly worse'][ok[w, name, k]]}")
print("both strengths:", all(ok[w, "new", "long"] == 1 and ok[w, "back", "last"] == 1 and ok[w, "whole", "long"] == 1 and ok[w, "whole", "last"] == 1 for w in PLAN), "| the choosing helps:", all(ok[w, "whole", "even"] == 1 for w in PLAN), "| costs nothing where the old comes back:", all(ok[w, "back", "long"] >= 0 for w in PLAN))
