"""The second count for who_is_who_v1.md, from the raw files and the plan's words, none of look_who.py's code. In the place of Student's t: turning the signs of the Bobs by dice, 20,000 throws; one-sided, the line is .025.
  python second_who.py [folder]"""
import json
import random
import sys
from pathlib import Path

ROOT, TOSS = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[2] / "output" / "who", random.Random(5)


def luck(v):
    m = sum(v)
    return sum(sum(x if TOSS.random() < .5 else -x for x in v) >= m - 1e-9 for _ in range(20_000)) / 20_000


for who in ("own", "far", "copy"):
    lives = {k: {p.stem: dict(json.loads(p.read_text())["exams"]) for p in (ROOT / who / str(k)).glob("*.json")} for k in (0, 1)}
    names = sorted(set(lives[0]) & set(lives[1]))
    if len(names) < 3:
        continue

    def points(pose, steps):
        out = []
        for n in names:
            rows = [row for k in (0, 1) for t in steps for row in lives[k][n][t][pose]]
            out.append(100 * sum(to - fro for to, fro in rows) / (6 * len(rows)))
        return out
    early, late, words = (6000, 8000), (14000, 16000), []
    t, l, x = (points(p, early) for p in ("taker", "leaver", "stranger"))
    for name, v in (("1 fruit", points("fruit", early)), ("2 fruit after the change", points("fruit", late)), ("3 empty", points("empty", early)), ("3 empty after the change", points("empty", late)), ("away from the taker", [-a for a in t]), ("... more than from a stranger", [b - a for a, b in zip(t, x)]), ("to the leaver", l), ("... more than to a stranger", [a - b for a, b in zip(l, x)])):
        words.append(f"{name} {sum(v) / len(v):+.0f} (chance {(c := luck(v)):.4f}{', YES' if c < .025 else ''})")
    print(f"{who:5s} {len(names)} Bobs: " + "; ".join(words))
