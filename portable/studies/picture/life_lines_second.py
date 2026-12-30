"""The second count for life_lines_v2.md, written before any counted life. It shares no code with life_lines.py: plain Python over the saved lives, other dice.
  python life_lines_second.py [practice]"""
import json
import random
import sys
from pathlib import Path

HOME = Path(__file__).resolve().parents[2] / "output" / "life_lines2"
PRACTICE = "practice" in sys.argv
BOBS = [990_000 + k for k in range(24)] if PRACTICE else [30_000_000 + k for k in range(120)]
LANDS = list(range(77, 82)) if PRACTICE else list(range(1200, 1224))


def mean(x):
    x = list(x)
    return sum(x) / len(x)


def founders(life):
    """The first twelve: those without a parent."""
    f = [x for x in life["lives"] if x["parent"] == -1]
    assert len(f) == 12
    return f


def snake(life):
    return mean(apples for steps, apples in life["exam"])


def again(life):
    return mean(apples for steps, apples in life["exam again"])


def buttons(life):
    return -mean(life["buttons"])                                           # less hunger is better


def children(life):
    return 100 * sum(1 for x in life["lives"] if 0 <= x["parent"] < 12) / 12        # counted from the children's side


def full_bites(life):
    f = founders(life)
    return 100 * sum(x["by_hunger"][3] for x in f) / sum(x["by_hunger"][0] for x in f)


def leaves(life):
    times, went, at0, at3, at6 = life["same"].get("0", [0] * 5)
    return 100 * (at6 - at0) / times if times else 0.0


def read(part, form, f):
    got = {}
    for n in BOBS if part == "A" else LANDS:
        p = HOME / part / form / f"{n}.json"
        if p.is_file():
            got[n] = f(json.loads(p.read_text()))
    return got


def whole(d, throws=20_000):
    dice, n = random.Random(len(d) * 7 + 1), len(d)
    m = sorted(sum(dice.choices(d, k=n)) / n for _ in range(throws))
    return m[int(throws * .0025)], m[int(throws * .9975) - 1]


def say(title, d):
    lo, hi = whole(d)
    v = 1 if lo > 0 else -1 if hi < 0 else 0
    print(f"{title:52s}{mean(d):+8.2f} [{lo:+.2f}, {hi:+.2f}]  n {len(d):3d}  " + {1: "ABOVE", -1: "BELOW", 0: "cannot tell"}[v])
    return v


if __name__ == "__main__":
    LINES, verdict = (("1 Snake", "A", snake), ("2 Snake again", "A", again), ("3 Button World (less hunger)", "A", buttons), ("4 children of 100", "C", children)), {}
    for title, part, f in LINES:
        for one, other in (("copy", "own"), ("hunger", "own"), ("copy", "mixed"), ("copy", "slow"), ("copy", "random"), ("hunger", "random"), ("copy", "late"), ("hunger", "false")):
            x, y = read(part, one, f), read(part, other, f)
            both = sorted(set(x) & set(y))
            if both:
                verdict[title[0], one, other] = say(f"{title}: {one} - {other}", [x[n] - y[n] for n in both])
    four = lambda a, b: [verdict.get((n, a, b)) for n in "1234"]
    x, y = read("C", "hunger", full_bites), read("C", "false", full_bites)
    b = say("8b bites in 100 full steps: hunger - false", [x[n] - y[n] for n in sorted(set(x) & set(y))])
    c = say("8c the same moment, .6 minus 0: hunger", list(read("C", "hunger", leaves).values()))
    for a in ("copy", "hunger"):
        print(f"{a}: one Bob for three worlds, better than Bob himself in each: {four(a, 'own') == [1] * 4}  {four(a, 'own')}; against dice in Button World {verdict.get(('3', a, 'random'))}")
    print("it is what he felt:", four("copy", "mixed") == [1] * 4, "| solved at once against small steps:", four("copy", "slow"))
    print("his true hunger costs him children, and he leaves the fruit when full:", verdict.get(("4", "hunger", "false")) == -1 and b == -1 and c == 1)
