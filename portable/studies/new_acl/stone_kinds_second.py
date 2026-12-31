"""The second count of stone_kinds_v1.md, from the raw files and the words of the plan; nothing of stone_kinds.py is used. Signs turned by dice over the Bobs, one side: easy .025, the kinds .005.
  python stone_kinds_second.py"""
import glob
import json
import os
import random

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "output", "stone_kinds")


def of100(table, move):
    n = sum(map(sum, table))
    return 100.0 * sum(row[move] for row in table) / n if n else 0.0


def by_dice(v, n=40000):
    d, m, hit = random.Random(2), sum(v), 0
    for _ in range(n):
        hit += sum(x if d.random() < .5 else -x for x in v) >= m - 1e-12
    return (hit + 1) / (n + 1)


for folder in sorted(glob.glob(os.path.join(ROOT, "*"))):
    lives = [json.load(open(f)) for f in glob.glob(os.path.join(folder, "*.json"))]
    name = os.path.basename(folder)
    who, room, steps = name.split("_")
    if len(lives) != 24:
        print(name, len(lives), "of 24")
        continue
    steps, line = int(steps), .025 if room == "easy" else .005
    ages = {"within a life like theirs": [10000, 11000, 12000]}
    if steps > 12000:
        ages["ever"] = [steps - 2000, steps - 1000, steps]
    for age, when in ages.items():
        for word, scene, beside, move in (("uses", 2, 3, 1), ("takes", 0, 1, 3)):
            v = []
            for r in lives:
                e = {t: of100(x["first"][scene], move) - of100(x["first"][beside], move) for t, x in r["exams"]}
                v.append(sum(e[t] for t in when) / 3 - e[2])
            p = by_dice(v)
            print(f"{name:22s} {age:26s} {word:6s} {sum(v) / 24:+.1f} p {p:.4f}", "YES" if p <= line else "no")
