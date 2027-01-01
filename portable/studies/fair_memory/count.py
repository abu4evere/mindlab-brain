"""Counts the fair test as design/fair_memory_v1.md says, from the bites and the deaths. python count.py"""
import json
from pathlib import Path
import numpy as np

OUT = Path(__file__).resolve().parents[2] / "output/fair_memory"
BOBS = range(71_000_000, 71_000_024)
FOOD, STILL = ("hidden_two", "hidden_four", "visual_two"), ("snake", "buttons")
ARMS = ("today", "today_more", "forgets", "no_keep", "copies", "bank", "shared", "told")


def one(r):
    plan, ends, bites, deaths = r["plan"], r["ends"], r["bites"], [d for d in r["deaths"] if d[1] >= 1]
    parts = {"back": [p for p in range(1, len(plan)) if plan[p] in plan[:p]], "new": [p for p in range(1, len(plan)) if plan[p] not in plan[:p]]}
    x = {"survive": 100 * (1 - sum(d[3] for d in deaths) / len(deaths)) if deaths else 100.0, "brains": r["brains"], "sec": r["sec"]}
    for k, ps in parts.items():
        x[k] = float(np.mean([100 * sum(2 * b[2] - 1 for b in [b for b in bites if b[1] == p][:20]) / 20 for p in ps])) if ps else 0.0
    x["food"] = 1000 * sum(b[1] >= 1 for b in bites) / (ends[-1] - ends[0])
    x["food500"] = float(np.mean([sum(b[1] == p and b[0] < ends[p - 1] + 500 for b in bites) * 2 for p in range(2, 6)]))
    x["deaths"] = 1000 * len(deaths) / (ends[-1] - ends[0])
    return x


def ci(d, lo=.5, hi=99.5):
    d = np.asarray(d, float)
    m = d[np.random.default_rng(7).integers(len(d), size=(20000, len(d)))].mean(1)
    return d.mean(), *np.percentile(m, [lo, hi])


if __name__ == "__main__":
    bobs = [b for b in BOBS if all((OUT / w / a / f"{b}.json").exists() for w in FOOD + STILL + ("snake_hands",) for a in ARMS if not (a == "told" and w in STILL))]
    print(len(bobs), "Bobs")
    D = {(w, a): [one(json.loads((OUT / w / a / f"{b}.json").read_text())) for b in bobs] for w in FOOD + STILL + ("snake_hands",) for a in ARMS if not (a == "told" and w in STILL)}
    for w in FOOD + STILL + ("snake_hands",):
        print("\n" + w)
        for a in ARMS:
            if (w, a) in D:
                print(f"  {a:11s}" + " ".join(f"{k} {np.mean([x[k] for x in D[w, a]]):7.2f}" for k in D[w, a][0]))
    df = lambda w, a, b, k: [x[k] - y[k] for x, y in zip(D[w, a], D[w, b])]  # noqa: E731

    def line(name, tests):
        ok = []
        for w, a, b, k in tests:
            m, lo, hi = ci(df(w, a, b, k)); ok.append(lo > 0)
            print(f"   {name} {w:12s}{k:8s}{a} - {b}: {m:+.2f} [{lo:+.2f}, {hi:+.2f}] {'yes' if lo > 0 else 'no'}")
        print(f"{name}: {'YES' if all(ok) else 'NO'} ({sum(ok)} of {len(ok)})")
        return all(ok)
    print()
    line("A", [(w, "bank", b, k) for w in FOOD for b in ("today", "today_more", "forgets") for k in ("survive", "back")])
    line("B", [(w, "bank", "no_keep", "back") for w in FOOD])
    c = line("C1", [(w, "shared", "today_more", k) for w in FOOD for k in ("survive", "back")])
    c2 = [ci(df(w, "shared", "bank", "survive"), 5, 95) for w in FOOD]
    print("C2 shared - bank in survive, lower end above -5:", [f"{m:+.2f} ({lo:+.2f})" for m, lo, hi in c2], "| C:", "YES" if c and all(lo > -5 for m, lo, hi in c2) else "NO")
    for a in ("bank", "shared"):
        z = []
        for w in STILL:
            t = np.mean([x["food"] for x in D[w, "today"]]); m, lo, hi = ci(df(w, a, "today", "food"), 5, 95); z.append(lo / t > -.1)
            print(f"   D {a} {w}: {100 * m / t:+.1f} of 100 (lower end {100 * lo / t:+.1f})")
        print(f"D {a}: {'YES' if all(z) else 'NO'}")
    line("E", [("snake_hands", "bank", "today_more", "food500")])
    line("F", [(w, "bank", "copies", "back") for w in FOOD])
