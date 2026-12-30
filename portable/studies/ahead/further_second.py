"""The second count for look_further_v1.md, written before the first life of it: from the raw files and the plan's words, none of further.py's code. In the place of Student's t: how often turning the signs of the Bobs by dice gives a mean as large (20,000 throws; one-sided, the line is .025).
  python further_second.py"""
import json
import random
from pathlib import Path

ROOT, TOSS = Path(__file__).resolve().parents[2] / "output" / "further", random.Random(4)


def went(p):
    e = [row for t, row in json.loads(p.read_text())["exams"] if t >= 6000]
    return 100 * sum(map(sum, (r for table in e for r in table))) / (54 * len(e))


def luck(v):
    m, n = sum(v), 20_000
    return sum(v) / len(v), sum(sum(x if TOSS.random() < .5 else -x for x in v) >= m - 1e-9 for _ in range(n)) / n


T = {}
for who in ("own", "far", "far5", "far9"):
    for way in (1, 5, 20, 60):
        g = {k: {p.stem: went(p) for p in (ROOT / who / f"{k}_{way}").glob("*.json")} for k in ("meal", "empty", "plain")}
        both = sorted(set(g["meal"]) & set(g["empty"]) & set(g["plain"]))
        if len(both) < 3:
            continue
        T[who, way] = {i: g["meal"][i] - g["plain"][i] for i in both}
        a, b = luck([g["meal"][i] - g["empty"][i] for i in both]), luck(list(T[who, way].values()))
        print(f"{who:5s} after {way:2d}, {len(both)} Bobs: meal - empty {a[0]:+.1f} (chance {a[1]:.4f}), meal - plain {b[0]:+.1f} (chance {b[1]:.4f})  {'ACCEPTS' if max(a[1], b[1]) < .025 else ''}")
for who in ("far", "far5", "far9"):
    if (who, 20) in T and (who, 60) in T:
        both = sorted(set(T[who, 20]) & set(T[who, 60]) & set(T["own", 20]) & set(T["own", 60]))
        m = luck([(T[who, 20][i] - T["own", 20][i] + T[who, 60][i] - T["own", 60][i]) / 2 for i in both])
        print(f"{who:5s} minus Bob himself, mean of 20 and 60: {m[0]:+.1f} (chance {m[1]:.4f})  {'FURTHER' if m[1] < .025 else 'not shown'}")
