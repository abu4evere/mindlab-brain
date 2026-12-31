"""The second count of stone_room_v1.md, from the raw files and the words of the plan, written before the first Bob; nothing of stone_room_show.py is used. Signs turned by dice over the Bobs, one side, .025.
  python stone_room_second.py"""
import glob
import json
import os
import random

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "output", "stone_room")


def load(who, room):
    out = {}
    for f in glob.glob(os.path.join(ROOT, who, room, "*.json")):
        r = json.load(open(f))
        out[r["bob"]] = r
    return out


def of100(table, move):
    n = sum(sum(row) for row in table)
    return 100.0 * sum(row[move] for row in table) / n if n else 0.0


def late(r, first, beside, move, steps):
    v = [of100(e[first], move) - of100(e[beside], move) for t, e in r["exams"] if t in steps]
    return sum(v) / len(v)


def by_dice(v, n=20000):
    d, m, hit = random.Random(1), sum(v), 0
    for _ in range(n):
        hit += sum(x if d.random() < .5 else -x for x in v) >= m - 1e-12
    return (hit + 1) / (n + 1)


for who in ("bob", "reach5"):
    R = {room: load(who, room) for room in ("helps", "given", "useless")}
    N = sorted(set(R["helps"]) & set(R["given"]) & set(R["useless"]))
    if len(N) < 3:
        print(who, len(N), "whole")
        continue
    many = sum(sum(q["opened"] for q in R["helps"][i]["life"]) >= 3 for i in N)
    print(who, len(N), "Bobs; three or more opened:", many, "| the lesson came:", 2 * many >= len(N))
    words = []
    for name, first, beside, move in (("takes it up on purpose", 0, 1, 3), ("knows what to do with it", 2, 3, 1)):
        h = {i: late(R["helps"][i], first, beside, move, (10000, 11000, 12000)) for i in N}
        rows = [("useless", [h[i] - late(R["useless"][i], first, beside, move, (10000, 11000, 12000)) for i in N]), ("given", [h[i] - late(R["given"][i], first, beside, move, (10000, 11000, 12000)) for i in N]), ("birth", [h[i] - late(R["helps"][i], first, beside, move, (2,)) for i in N])]
        P = [by_dice(v) for _, v in rows]
        words.append(all(p <= .025 for p in P))
        print("  ", name, "YES" if words[-1] else "no", [(k, round(sum(v) / len(v), 1), round(p, 4)) for (k, v), p in zip(rows, P)])
    v = [100 * (sum(q["hunger"] for q in R["useless"][i]["life"][-3:]) - sum(q["hunger"] for q in R["helps"][i]["life"][-3:])) / 3000 for i in N]
    p = by_dice(v)
    print("   found out by himself what a stone is for:", "YES" if all(words) else "no", "| it pays him:", "YES" if p <= .025 else "no", round(sum(v) / len(v), 1), round(p, 4))
