"""The second count for life_lines_v1.md, written before any counted life. It shares no code with life_lines.py: plain Python over the saved lives, other dice.
  python life_lines_second.py [practice]"""
import json
import random
import sys
from pathlib import Path

HOME = Path(__file__).resolve().parents[2] / "output" / "life_lines"
PRACTICE = "practice" in sys.argv
BOBS = [str(990_000 + k) for k in range(24)] if PRACTICE else [str(10_000_000 + k) for k in range(120)]
LANDS = [str(k) for k in (range(77, 82) if PRACTICE else range(1200, 1224))]


def mean(x):
    x = list(x)
    return sum(x) / len(x)


def number(life, line):
    if line == 1:
        return mean(apples for steps, apples in life["exam"])
    if line == 2:
        return mean(apples for steps, apples in life["exam again"])
    if line == 3:
        return mean(life["buttons"])
    return mean(x for x in life["late"] if x is not None)


def read(kind, names, line):
    got = {}
    for n in names:
        p = HOME / kind / (n + ".json")
        if p.is_file():
            got[n] = number(json.loads(p.read_text()), line)
    return got


def whole(d, throws=10_000):
    dice, n = random.Random(len(d) * 7 + 1), len(d)
    m = sorted(sum(d[dice.randrange(n)] for _ in range(n)) / n for _ in range(throws))
    return m[int(throws * .005)], m[int(throws * .995) - 1]


if __name__ == "__main__":
    verdict = {}
    for line, title in ((1, "Snake"), (2, "Snake again"), (3, "Button World"), (4, "the land")):
        for one, other in (("copy", "own"), ("copy", "mixed"), ("copy", "steps"), ("steps", "own"), ("copy", "random")):
            x, y = (read(k, BOBS if line < 4 else LANDS, line) for k in (one, other))
            both = sorted(set(x) & set(y))
            if not both:
                continue
            d = [(x[n] - y[n]) * (-1 if line == 3 else 1) for n in both]     # above zero = better, also for hunger
            lo, hi = whole(d)
            verdict[line, one, other] = 1 if lo > 0 else -1 if hi < 0 else 0
            print(f"{title:13s}{one:>6s} {mean(x[n] for n in both):7.2f}  {other:>7s} {mean(y[n] for n in both):7.2f}  better by {mean(d):+7.2f} [{lo:+.2f}, {hi:+.2f}]  n {len(both):3d}  " + {1: "BETTER", -1: "WORSE", 0: "cannot tell"}[verdict[line, one, other]])
    four = lambda a, b: [verdict.get((n, a, b)) for n in (1, 2, 3, 4)]
    print("one Bob for three worlds, better than Bob himself in each:", four("copy", "own") == [1] * 4)
    print("it is what he felt:", four("copy", "mixed") == [1] * 4)
    print("solved at once against small steps (1 better, -1 worse, 0 cannot tell):", four("copy", "steps"))
