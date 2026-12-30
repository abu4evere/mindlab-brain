"""A second count of the look with the holes, written 30 December 2026 before any result was seen, from the plan's words (hungry_ground_v1.md) and the raw files, not from `ahead.py show`.
  python second.py
The exam at 6,000, 7,000 and 8,000 steps: of 54 moments (6 holes x 3 sides x 3 hungers) how many first moves lead in. One number a Bob and land; the interval over Bobs by Student's t, not by drawing lots (ahead.py draws lots)."""
import json
from pathlib import Path
from statistics import mean, stdev

ROOT = Path(__file__).resolve().parents[2] / "output" / "ahead"
T95 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262, 10: 2.228, 11: 2.201}


def bob(p):
    r = json.loads(p.read_text())
    asked = went = 0
    for when, table in r["exams"]:
        if when >= 6000:
            asked += 54
            went += sum(sum(row) for row in table)
    late = [m for m in r["book"] if m[0] > 6000 and .1 <= m[1] <= .6]
    return dict(exam=100 * went / asked, life=(len(late), sum(m[3] for m in late)), worth=mean(w for _, w in r["worth"]))


def line(xs):
    half = T95[len(xs) - 1] * stdev(xs) / len(xs) ** .5
    return mean(xs), mean(xs) - half, mean(xs) + half


for who in ("own", "far", "copy", "newborn"):
    ways = sorted({int(d.name.split("_")[1]) for d in (ROOT / who).glob("meal_*")}) if (ROOT / who).exists() else []
    for way in ways:
        lands = {k: {p.stem: bob(p) for p in (ROOT / who / f"{k}_{way}").glob("*.json")} for k in ("meal", "empty", "warm", "plain")}
        both = sorted(set.intersection(*(set(v) for v in lands.values())))
        if len(both) < 3:
            continue
        e = {k: [lands[k][i]["exam"] for i in both] for k in lands}
        a, b, c = (line([x - y for x, y in zip(e[p], e[q])]) for p, q in (("meal", "empty"), ("meal", "plain"), ("warm", "plain")))
        w = line([lands["meal"][i]["worth"] for i in both])
        life = [100 * sum(lands[k][i]["life"][1] for i in both) / max(1, sum(lands[k][i]["life"][0] for i in both)) for k in lands]
        print(f"{who:8s} after {way:2d}  {len(both):2d} Bobs   exam " + " ".join(f"{k} {mean(v):.1f}" for k, v in e.items()) + "   meal-empty {:+.1f} [{:+.1f}, {:+.1f}]".format(*a) + "   meal-plain {:+.1f} [{:+.1f}, {:+.1f}]".format(*b)
              + "   warm-plain {:+.1f} [{:+.1f}, {:+.1f}]".format(*c) + "   worth {:+.2f} [{:+.2f}, {:+.2f}]".format(*w) + "   life (all moments together) " + "/".join(f"{x:.0f}" for x in life) + ("   ACCEPTS" if a[1] > 0 and b[1] > 0 else ""))
