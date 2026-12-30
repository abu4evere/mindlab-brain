"""The second count for heavy_fat_v1.md, written before the first life of it: from the raw files and the plan's words, none of look_heavy.py's code. In the place of Student's t: turning the signs of the lands in every possible way (two-sided line .05; with 8 lands the smallest chance is 2 of 256).
  python second_heavy.py"""
import itertools
import json
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[2] / "output" / "heavy"
mean = lambda v: sum(v) / len(v) if v else None


def one_land(p):
    """{hunger: (walks of 100 when old, change since young)}"""
    who = {}
    for step, name, age, fat, *walks in json.loads(p.read_text())["exams"]:
        who.setdefault(name, []).append((age, walks))
    got = {0: ([], []), 2: ([], [])}
    for rows in who.values():
        for j in got:
            old, young = mean([w[j] for a, w in rows if a >= 2000]), mean([w[j] for a, w in rows if 200 <= a <= 600])
            if old is not None:
                got[j][0].append(old / .12)
                if young is not None:
                    got[j][1].append((old - young) / .12)
    return {j: (mean(a), mean(b)) for j, (a, b) in got.items()}


def chance(v):
    m = abs(sum(v))
    turns = [abs(sum(s * x for s, x in zip(signs, v))) >= m - 1e-9 for signs in itertools.product((1, -1), repeat=len(v))]
    return sum(turns) / len(turns)


for who in ("own", "far", "far5", "copy"):
    if not (ROOT / who).exists():
        continue
    T = {law: {p.stem: one_land(p) for p in (ROOT / who / law).glob("*.json")} for law in ("light", "heavy")}
    lands, word = sorted(set(T["light"]) & set(T["heavy"])), []
    for say, f in (("full, heavy minus light", lambda t: t[0][0]), ("change since young", lambda t: t[0][1]), ("full minus very hungry", lambda t: None if t[0][0] is None else t[0][0] - t[2][0])):
        v = [f(T["heavy"][s]) - f(T["light"][s]) for s in lands if None not in (f(T["heavy"][s]), f(T["light"][s]))]
        if len(v) > 1:
            word.append(f"{say} {mean(v):+.1f} (chance {chance(v):.3f}{', YES' if mean(v) < 0 and chance(v) < .05 else ''})")
    print(f"{who:5s} {len(lands)} lands: " + "; ".join(word))
