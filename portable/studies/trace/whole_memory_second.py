"""The second count of whole_memory_v1.md, written before the lives were finished; from the raw files, nothing taken from whole_memory.py. The Bobs drawn again 20,000 times in place of a formula.
  python whole_memory_second.py L"""
import json
import random
import sys
from pathlib import Path

OUT, L = Path(__file__).resolve().parents[2] / "output" / "whole_memory", sys.argv[1]
FOOD, SNAKE = range(66_000_172, 66_000_220), range(65_000_920, 65_001_016)
raw = lambda what, arm, bob: json.loads((OUT / what / arm / f"{bob}.json").read_text())


def fruit(what, arm, bob):
    good = bad = tries = 0
    for step, three, *_ in raw(what, arm, bob)["exams"]:
        if step in (12_000, 16_000):
            for g, b in three:
                good, bad, tries = good + g, bad + b, tries + 12
    assert tries == 72
    return 100 * (good - bad) / tries


def apples(arm, bob):
    e = raw("snake", arm, bob)["exam"]
    return sum(x[1] for x in e) / len(e)


def hunger(arm, bob):
    b = raw("snake", arm, bob)["buttons"]
    return sum(b) / len(b)


dice = random.Random(7)


def line(name, d, least):
    n = len(d)
    again = sorted(sum(dice.choices(d, k=n)) / n for _ in range(20_000))
    lo, hi = again[500], again[19_499]
    print(f"{name}: {sum(d) / n:+.1f} [{lo:+.1f}, {hi:+.1f}] above {least}: {'YES' if lo > least else 'no'}")


line("W1 food at once", [fruit("0", L, i) - fruit("0", "now", i) for i in FOOD], -10)
line("W2 food 4 steps late", [fruit("4", L, i) - fruit("4", "now", i) for i in FOOD], 0)
line("W3 Snake", [apples(L, i) - apples("now", i) for i in SNAKE], -1.9)
line("W4 Button World, less hunger", [hunger("now", i) - hunger(L, i) for i in SNAKE], -3.1)
