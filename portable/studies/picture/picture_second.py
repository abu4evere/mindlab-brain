"""The second count for picture_v1.md, written before the first life, from the raw files alone, sharing nothing with picture.py.   python picture_second.py 950 998"""
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "output" / "picture"


def firsts(arm, land):
    return [b for b in json.loads((ROOT / arm / f"{land}.json").read_text())["lives"] if b["parent"] == -1]


def found(b, dead_too):
    q = b["asked"].get("1000")
    if q is None:
        return (0, 5) if dead_too else None
    return q["reach"][1], 5


def eaten(b, dead_too):
    return sum(1 for t in b["meals"] if t <= 2000) + sum(1 for t in b["caught"] if t <= 2000), 1


def rate(cells, lands):
    up = sum(cells[l][0] for l in lands)
    down = sum(cells[l][1] for l in lands)
    return 100 * up / down if down else 0.0


lands = [l for l in range(int(sys.argv[1]), int(sys.argv[2])) if all((ROOT / a / f"{l}.json").exists() for a in ("own", "adds"))]
dice = random.Random(29122026)
print(len(lands), "lands")
for title, what, dead_too in (("fruit from 5 steps at 1,000, those alive", found, False), ("fruit from 5 steps at 1,000, the dead as not found", found, True), ("meals in the first 2,000 steps, hundredths", eaten, True)):
    table = {}
    for arm in ("own", "adds"):
        table[arm] = {}
        for l in lands:
            got = [g for g in (what(b, dead_too) for b in firsts(arm, l)) if g is not None]
            table[arm][l] = (sum(g[0] for g in got), sum(g[1] for g in got))
    gaps = []
    for _ in range(10_000):
        again = [dice.choice(lands) for _ in lands]
        gaps.append(rate(table["adds"], again) - rate(table["own"], again))
    gaps.sort()
    o, a = rate(table["own"], lands), rate(table["adds"], lands)
    up = sum(table["adds"][l][0] * max(1, table["own"][l][1]) > table["own"][l][0] * max(1, table["adds"][l][1]) for l in lands)
    print(f"{title}: own {o:.1f}, adds {a:.1f}, difference {a - o:+.1f}, 99 of 100 draws {gaps[50]:+.1f} to {gaps[9949]:+.1f}; better in {up} lands")
