"""A look, no line, after the count of the worlds nobody chose: in which worlds does keeping help him live?  python look_unseen.py"""
import json

import numpy as np
from count_mend import measures

OUT, W = "D:/mindlab/portable/output/unseen_worlds", range(48)
R = {a: [json.load(open(f"{OUT}/{a}/{k}.json")) for k in W] for a in ("today", "big", "forgets", "bank", "mended")}
S = {a: np.array([measures(r)["survive"] for r in R[a]]) for a in R}
B = {a: np.array([measures(r)["back"] for r in R[a]]) for a in R}


def unlike(r):
    """Share of kinds whose good or bad turns over from one part to the next."""
    return np.mean([len(set(r["rules"][a]) ^ set(r["rules"][b])) / r["kinds"] for a, b in zip(r["plan"], r["plan"][1:])])


def rate(r, late):
    """Good minus bad share of all bites in parts that came back (late) or came for the first time after the first part."""
    g = [x[2] for x in r["bites"] if x[1] and (r["plan"][x[1]] in r["plan"][:x[1]]) == late]
    return 200 * np.mean(g) - 100 if g else np.nan


F = {"side of the room": [r["size"] for r in R["bank"]], "kinds": [r["kinds"] for r in R["bank"]], "things lying about": [r["kinds"] * r["each"] for r in R["bank"]], "share good": [np.mean([len(x) for x in r["rules"]]) / r["kinds"] for r in R["bank"]],
     "rules": [len(r["rules"]) for r in R["bank"]], "steps a part": [r["ends"][-1] / len(r["ends"]) for r in R["bank"]], "how unlike the rules": [unlike(r) for r in R["bank"]], "how well today lives": S["today"]}
rank = lambda x: np.argsort(np.argsort(np.asarray(x, float) + 1e-9 * np.arange(48)))  # noqa: E731
print("rank correlation with", "survive bank-today, mended-today, mended-big, back bank-today")
for n, f in F.items():
    print(f"  {n:22}", *(f"{np.corrcoef(rank(f), rank(d))[0, 1]:+.2f}" for d in (S["bank"] - S["today"], S["mended"] - S["today"], S["mended"] - S["big"], B["bank"] - B["today"])))
u = np.array(F["how unlike the rules"])
for lo, hi in ((0, .5), (.5, .8), (.8, 1.01)):
    i = (u >= lo) & (u < hi)
    print(f"  turned over {lo}-{hi}: {i.sum()} worlds", *(f"{a} {S[a][i].mean():.0f}/{B[a][i].mean():.0f}" for a in S))
for a in R:
    print(f"  {a:8} good minus bad, all bites: first time a rule comes {np.nanmean([rate(r, False) for r in R[a]]):5.1f}, when it comes back {np.nanmean([rate(r, True) for r in R[a]]):5.1f} | bites a life {np.mean([len([b for b in r['bites'] if b[1]]) / max(1, len([d for d in r['deaths'] if d[1]])) for r in R[a]]):.1f}")
n = np.array([r["brains"] for r in R["bank"]])
m = np.array(F["rules"])
print("  brains kept by rules in the world:", {int(x): np.bincount(n[m == x])[1:].tolist() for x in np.unique(m)}, "(worlds with 1, 2, 3 ... brains)")
print("  worlds where it never kept a second brain:", int((n == 1).sum()), f"survive bank-today {(S['bank'] - S['today'])[n == 1].mean():+.1f}, else {(S['bank'] - S['today'])[n > 1].mean():+.1f}")
d = S["bank"] - S["today"]
print("  ten worst:", [(int(k), round(d[k]), R["bank"][k]["kinds"], len(R["bank"][k]["rules"]), int(n[k]), round(float(u[k]), 1)) for k in np.argsort(d)[:10]], "(world, points, kinds, rules, brains, unlike)")
print("  ten best :", [(int(k), round(d[k]), R["bank"][k]["kinds"], len(R["bank"][k]["rules"]), int(n[k]), round(float(u[k]), 1)) for k in np.argsort(-d)[:10]])
