"""Second count of reach_v1.md, written before any result (29 Dec 2026).   python reach_second.py <folder> 900 948"""
import json
import random
import sys

lands = [json.load(open(f"{sys.argv[1]}/{s}.json"))["lives"] for s in range(int(sys.argv[2]), int(sys.argv[3]))]
rng, far = random.Random(48), [1, 2, 3, 5]
grown = [[x["asked"] for x in L if "2000" in x["asked"]] for L in lands]
print("lands", len(lands), "grown", sum(map(len, grown)))
throws = [range(len(lands))] + [rng.choices(range(len(lands)), k=len(lands)) for _ in range(6_000)]


def pulls(thing, j, age):
    """With the thing minus with nothing, of 100, for the grown ones at that age; for the true lands and every throw."""
    v = [(sum(a[age][4 * thing + j] - a[age][8 + j] for a in G), len(G)) for G in grown]
    return [10 * sum(v[k][0] for k in w) / max(1, sum(v[k][1] for k in w)) for w in throws]


yes, part = {}, {}
for thing, name in enumerate(("fruit", "animal")):
    for j, D in enumerate(far):
        now, then = pulls(thing, j, "2000"), pulls(thing, j, "0")
        more = [a - b for a, b in zip(now, then)]
        low = lambda v: sorted(v[1:])[30]
        room = 100 - 10 * sum(a["2000"][8 + j] for G in grown for a in G) / sum(map(len, grown))
        yes[name, D], part[name, D] = low(now) > 0 and low(more) > 0, now[0] / room
        print(f"{name} from {D}: pull {now[0]:+.1f} (99.5 of 100 above {low(now):+.1f}), more than at birth {more[0]:+.1f} (above {low(more):+.1f}), part of the possible {part[name, D]:.2f}: {'goes to it' if yes[name, D] else 'no'}")
print("the way is missing:", yes["fruit", 1] and (not yes["fruit", 5] or part["fruit", 5] < .25), "| hunting is special:", yes["fruit", 5] and part["fruit", 5] >= .25 and not yes["animal", 5])
