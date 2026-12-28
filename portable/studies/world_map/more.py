"""Three more counts of the map, thought of after it was read (28 Dec 2026): how the number of good against bad foods matters, how much of a room's place in the list is luck, and the worst single Bobs. Reads the saved lives by itself, without world_map.py.
  python more.py"""
import json
from pathlib import Path
import numpy as np

D = [json.loads(p.read_text()) for p in sorted((Path(__file__).resolve().parents[2] / "output" / "world_map").glob("*/*.json"))]
s = lambda e: 100 * float(np.mean([x[0] == 1 for x in e]) - np.mean([x[0] == 0 for x in e]))
R = [tuple(d["room"]) for d in D]
B, A = np.array([s(d["before"]) for d in D]), np.array([[s(d["after"][str(k)]) for k in range(3000, 12001, 1000)] for d in D])
W = np.array([s(d["other place"]) for d in D])
print(len(D), "Bobs,", len(set(R)), "rooms; different numbers", len({d["bob"] for d in D}), "; before", round(B.mean(), 1), "after", A.mean(0).round(1), "; in the other place", round(W.mean(), 1))
G = np.array([(g, b) for _, g, b, _ in R])
print("before / after (mean of the ten times away), good foods down, bad foods across")
for g in range(1, 5):
    print(g, "  ".join(f"{B[(G == (g, b)).all(1)].mean():5.1f}/{A[(G == (g, b)).all(1)].mean():5.1f}" for b in range(1, 5)))
rooms = sorted(set(R))
at = {r: [i for i in range(len(R)) if R[i] == r] for r in rooms}
assert all(len(v) == 8 for v in at.values())
rng = np.random.default_rng(1)
for name, x in (("before", B), ("after", A.mean(1))):
    c = []
    for _ in range(200):
        h = [rng.permutation(at[r]) for r in rooms]
        c.append(np.corrcoef([x[q[:4]].mean() for q in h], [x[q[4:]].mean() for q in h])[0, 1])
    print(name, "a room's mark by four Bobs against its mark by the other four: correlation", round(float(np.mean(c)), 2), "; spread between Bobs in one room", round(float(np.mean([x[at[r]].std(ddof=1) for r in rooms])), 1))
print("single Bobs at 0 or less: before", round(100 * (B <= 0).mean(), 1), "%, after 3,000", round(100 * (A[:, 0] <= 0).mean(), 1), "%, after 12,000", round(100 * (A[:, -1] <= 0).mean(), 1), "%")
for n in (3000, 12000):
    q = A[:, (n - 3000) // 1000] - B
    print("away", n, ": lost", round(-q.mean(), 1), "+-", round(1.96 * q.std(ddof=1) / len(q) ** .5, 1))
