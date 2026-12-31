"""The second count of more_moments_v1.md, written before the lives were finished, from the raw files, nothing taken from many.py. Plain sums."""
import json
from pathlib import Path
from statistics import mean, stdev

OUT = Path(__file__).resolve().parents[2] / "output" / "many"
FIRST, OTHERS = range(66_000_000, 66_000_024), range(66_000_100, 66_000_148)


def points(room, bob):
    last = [e for e in json.loads((OUT / room / f"{bob}.json").read_text())["exams"] if e[0] == 24_000][0]
    return {name: 100 * sum(good - bad for good, bad in three) / 36 for name, three in last[2].items()}


def span(v):
    h = 2.02 * stdev(v) / len(v) ** .5
    return mean(v) - h, mean(v), mean(v) + h


T = {(room, bob): points(room, bob) for room in ("0", "4") for ids in (FIRST, OTHERS) for bob in ids}
total = {L: sum(mean(T[room, b][f"{L} from 20000"] for b in FIRST) for room in ("0", "4")) for L in (".5", "cut", ".9")}
L = max(total, key=total.get)
print("chosen on the first 24:", L, {k: round(v) for k, v in total.items()})
now = [T["0", b][f"{L} from 20000"] - T["0", b]["0 from 20000"] for b in OTHERS]
late = [T["4", b][f"{L} from 20000"] - T["4", b]["0 from 20000"] for b in OTHERS]
gain = mean(T["0", b][f"{L} from 20000"] - T["0", b][f"{L} from 5000"] for b in OTHERS)
a, b_ = span(now), span(late)
print("48 others, L minus the old lesson, both from 20,000: at once %.1f [%.1f, %.1f]; 4 late %.1f [%.1f, %.1f]" % (a[1], a[0], a[2], b_[1], b_[0], b_[2]))
print("L at once, from 5,000 to 20,000 moments: %+.1f" % gain)
print("BY THE RULE:", "only too few moments" if a[0] > -10 and b_[0] > 0 else "the trade stays" if a[2] < 0 and gain < 10 else "between")
