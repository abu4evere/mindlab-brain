"""Second count of inside_v1.md, written before any result.   python inside_second.py <folder> 900 948"""
import json
import random
import sys

L = [[x["asked"]["2000"] for x in json.load(open(f"{sys.argv[1]}/{s}.json"))["lives"] if "2000" in x["asked"]] for s in range(int(sys.argv[2]), int(sys.argv[3]))]
rng = random.Random(17)
W = [range(len(L))] + [rng.choices(range(len(L)), k=len(L)) for _ in range(6_000)]
print("lands", len(L), "grown", sum(map(len, L)))
sums = {way: [[sum(g[way][i] for g in land) for i in range(6)] + [5 * len(land)] for land in L] for way in ("own", "true1", "true3")}


def part(way, thing, far):
    """(with - without) / (all - without), for every throw. The six numbers: fruit 3, 5, animal 3, 5, nothing 3, 5."""
    out = []
    for w in W:
        with_, none, all_ = (sum(sums[way][k][i] for k in w) for i in (2 * thing + far, 4 + far, 6))
        out.append((with_ - none) / (all_ - none))
    return out


cut = lambda v: (sorted(v[1:])[30], sorted(v[1:])[-31])
for t, thing in enumerate(("fruit", "animal")):
    for f, D in enumerate((3, 5)):
        print(f"{thing} from {D}: " + "; ".join(f"{way} {part(way, t, f)[0]:.2f}" for way in sums))
own, true = part("own", 0, 1), part("true3", 0, 1)
d = [a - b for a, b in zip(true, own)]
print(f"fruit from 5: true3 minus own {d[0]:+.2f} [{cut(d)[0]:+.2f}, {cut(d)[1]:+.2f}]")
print("he expects it out there, his picture is too coarse:", true[0] >= .5 and cut(d)[0] > 0, "| he expects nothing out there:", true[0] < .25)
