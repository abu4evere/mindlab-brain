"""Asked after the count (29 Dec 2026, 17:08), no line of ours: does a grown Bob go for the animal at all, and are there single good hunters?   python bob_hunts_near.py"""
import json
from pathlib import Path

import numpy as np

OUT, AGES = Path(__file__).resolve().parents[2] / "output" / "bob_hunts", ("0", "500", "1000", "2000", "4000")
R = {a.name: [json.loads(f.read_text())["lives"] for f in sorted(a.glob("*.json"))] for a in OUT.iterdir() if a.is_dir()}
pick = np.random.default_rng(0).integers(48, size=(10_000, 48))


def over(f, arm, age):
    """Sum over sum, land by land."""
    v = [[f(c) for x in land if age in x["asked"] for c in x["asked"][age]] for land in R[arm]]
    return np.array([sum(x) for x in v], float), np.array([len(x) for x in v], float)


for name, f in (("caught, of 100", lambda c: 100 * c[0]), ("came within one step or caught, of 100", lambda c: 100 * (c[1] <= 1)), ("nearest he came, steps (it began at 4 to 6)", lambda c: c[1])):
    print("\n" + name + "\n" + f"{'age':8s}" + "".join(f"{a:>9s}" for a in R))
    for age in AGES:
        print(f"{age:8s}" + "".join(f"{over(f, a, age)[0].sum() / max(1, over(f, a, age)[1].sum()):9.2f}" for a in R))
    (u, d), (v, e) = over(f, "law", "2000"), over(f, "random", "0")
    x = u[pick].sum(1) / d[pick].sum(1) - v[pick].sum(1) / e[pick].sum(1)
    print(f"  law at 2,000 minus moves by dice {u.sum() / d.sum() - v.sum() / e.sum():+.2f} [{np.percentile(x, .5):+.2f}, {np.percentile(x, 99.5):+.2f}]")
w = json.loads((OUT / "walkers.json").read_text())
for k in w:
    A = [c for s in w[k] for c in w[k][s]]
    print(f"{k:12s} caught {100 * np.mean([c[0] for c in A]):.1f}, within one step {100 * np.mean([c[1] <= 1 for c in A]):.1f}, nearest {np.mean([c[1] for c in A]):.2f}")
print("\nhow many of 20 chases one Bob won (law), of 100 Bobs; beside it what luck alone would give if all were equally good")
for age in ("0", "2000", "4000"):
    n = np.array([sum(c[0] for c in x["asked"][age]) for land in R["law"] for x in land if age in x["asked"]])
    luck = np.random.default_rng(1).binomial(20, n.mean() / 20, 200_000)
    print(f"  age {age:5s} {len(n)} Bobs: " + ", ".join(f"{k}{'+' if k == 4 else ''}: {100 * np.mean(n >= 4 if k == 4 else n == k):.1f} ({100 * np.mean(luck >= 4 if k == 4 else luck == k):.1f})" for k in range(5)) + f"; best {n.max()}")
print("animals one first Bob of 'law' caught in his whole life, of 100: " + ", ".join(f"{k}{'+' if k == 10 else ''}: {100 * np.mean([(x['prey'] >= 10 if k == 10 else x['prey'] == k) for land in R['law'] for x in land if x['lived'] >= 2000]):.0f}" for k in range(11)) + " (only those who lived 2,000 steps)")
