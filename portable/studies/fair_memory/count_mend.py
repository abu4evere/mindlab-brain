"""The count of the mended memory (design/mended_memory_v1.md), written before the first counted Bob. From the raw bites and deaths.  python count_mend.py"""
import json
import sys

import numpy as np

OUT, BOBS = "D:/mindlab/portable/output/mended_memory", range(71_000_024, 71_000_048)
FOOD, ALL = ("hidden_two", "hidden_four", "visual_two"), ("buttons", "hidden_two", "hidden_four", "visual_two", "snake")
ARMS = ("today", "today_more", "forgets", "bank", "mended")
rng = np.random.default_rng(71)


def measures(r):
    d = [x for x in r["deaths"] if x[1] >= 1]
    starved = sum(x[3] for x in d)
    back = []
    for p in range(1, len(r["plan"])):
        if r["plan"][p] in r["plan"][:p]:
            g = [x[2] for x in r["bites"] if x[1] == p][:20]
            back.append(100 * (2 * sum(g) - len(g)) / 20)
    return dict(starved=starved, survive=100 * (1 - starved / len(d)) if d else 100.0, back=float(np.mean(back)),
                food=1000 * sum(x[2] for x in r["bites"] if x[1] >= 1) / (r["ends"][-1] - r["ends"][0]), lives=len(d), brains=r["brains"])


def iv(x, q):
    m = np.asarray(x, float)[rng.integers(len(x), size=(20000, len(x)))].mean(1)
    return np.percentile(m, (100 - q) / 2), np.percentile(m, 50 + q / 2)


if __name__ == "__main__":
    M = {(w, a): [measures(json.load(open(f"{OUT}/{w}/{a}/{b}.json"))) for b in BOBS] for w in ALL for a in ARMS}
    v = lambda w, a, k: np.array([m[k] for m in M[w, a]], float)  # noqa: E731
    for w in ALL:
        print(w)
        for a in ARMS:
            print(f"  {a:10}", *(f"{k} {v(w, a, k).mean():7.2f}" for k in ("survive", "starved", "lives", "back", "food", "brains")))

    def above(k, w, a, b, q=99, limit=0.0, sign=1):
        d = sign * (v(w, a, k) - v(w, b, k))
        lo, hi = iv(d, q)
        ok = lo > limit
        print(f"   {w:11} {k:7} {a} - {b}{' (turned round)' if sign < 0 else ''}: {d.mean():+.2f} [{lo:+.2f}, {hi:+.2f}] {'yes' if ok else 'no'}")
        return ok
    say = lambda name, l: print(f"{name}: {'YES' if all(l) else 'NO'} ({sum(l)} of {len(l)})")  # noqa: E731
    say("M1", [above("starved", "buttons", "mended", "bank", sign=-1)])
    say("M2", [above("survive", "buttons", "mended", "today", q=90, limit=-5)])
    say("M3", [above("back", w, "mended", "bank", q=90, limit=-5) for w in FOOD])
    say("M4", [above(k, w, "mended", a) for w in FOOD for a in ("today", "today_more", "forgets") for k in ("survive", "back")])
    say("M5", [above("food", "snake", "mended", "today", q=90, limit=-.1 * v("snake", "today", "food").mean())])
    print("beside, no line")
    for w in FOOD:
        above("survive", w, "mended", "bank")
    above("food", "buttons", "mended", "today", q=90)
    for w in FOOD:
        for k in ("survive", "back"):
            above(k, w, "bank", "today")
