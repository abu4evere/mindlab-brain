"""The second count for worlds_v1.md, written before the first counted life, from the raw files alone, sharing nothing with worlds.py and both.py.
  python worlds_second.py first last firstland lastland"""
import json
import random
import statistics as st
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "output"
a, b, c, d = map(int, sys.argv[1:5])
dice = random.Random(30122026)


def verdict(gaps_of, units, n=10_000):
    g = sorted(gaps_of([dice.choice(units) for _ in units]) for _ in range(n))
    return f"{gaps_of(units):+.2f}, 99 of 100 draws {g[n // 200]:+.2f} to {g[n - n // 200 - 1]:+.2f}"


def bob(arm, i):
    r = json.loads((OUT / "picture_worlds" / arm / f"{i}.json").read_text())
    return st.fmean(one[1] for one in r["exam"]), st.fmean(r["buttons"])


for other in ("both", "alone"):
    who = [i for i in range(a, b) if all((OUT / "picture_worlds" / k / f"{i}.json").exists() for k in ("own", other))]
    if not who:
        continue
    X, Y = {i: bob("own", i) for i in who}, {i: bob(other, i) for i in who}
    for n, name in enumerate(("Snake, apples a life", "Button World, hunger")):
        print(f"{name}: {len(who)} Bobs, own {st.fmean(X[i][n] for i in who):.2f}, {other} {st.fmean(Y[i][n] for i in who):.2f}, {other} - own {verdict(lambda u, n=n: st.fmean(Y[i][n] - X[i][n] for i in u), who)}; more in {sum(Y[i][n] > X[i][n] for i in who)}, fewer in {sum(Y[i][n] < X[i][n] for i in who)}")


def land(arm, s):
    """found among the living, asked; found, all; meals, all"""
    f = [x for x in json.loads((OUT / "picture_both" / arm / f"{s}.json").read_text())["lives"] if x["parent"] == -1]
    q = [x["asked"]["1000"]["reach"][1] for x in f if "1000" in x["asked"]]
    return sum(q), 5 * len(q), 5 * len(f), sum(t <= 2000 for x in f for k in ("meals", "caught") for t in x[k]), len(f)


for other in ("both", "alone"):
    where = [s for s in range(c, d) if all((OUT / "picture_both" / k / f"{s}.json").exists() for k in ("own", other))]
    if not where:
        continue
    X, Y = {s: land("own", s) for s in where}, {s: land(other, s) for s in where}
    for name, up, down in (("fruit from 5, those alive at 1,000", 0, 1), ("fruit from 5, the dead as not found", 0, 2), ("meals in the first 2,000 steps, hundredths", 3, 4)):
        rate = lambda T, u: 100 * sum(T[s][up] for s in u) / max(1, sum(T[s][down] for s in u))
        print(f"{name}: {len(where)} lands, own {rate(X, where):.1f}, {other} {rate(Y, where):.1f}, {other} - own {verdict(lambda u: rate(Y, u) - rate(X, u), where)}")
