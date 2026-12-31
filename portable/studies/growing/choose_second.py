"""The second count of choose.py (memory_reach_inherited_v1.md), written before the long lands lived. Reads the raw lives only, shares nothing with choose.py; luck is reckoned another way.
  python choose_second.py dose | long | moved
Luck: nobody's number did anything if it was only thrown. The lands kept a second pair of numbers on the same family tree, thrown by the same rule and never read ("luck"); here the lands' own pair stands against that pair, land by land (signs turned over at random),
beside a fresh throw of the whole tree written anew (400 times)."""
import json
import math
import random
import statistics as st
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "output" / "choose"
load = lambda p: json.loads(p.read_text()) if p.exists() else None
KIND = {"at once, price": "0_0.2", "late, price": "2_0.2", "at once, free": "0_0", "late, free": "2_0"}


def share(x, a, b):
    return max(0, min(b, x["born"] + x["lived"]) - max(a, x["born"]))


def end(r, get):
    a, b = .9 * r["steps"], r["steps"]
    w = [share(x, a, b) for x in r["lives"]]
    return sum(q * get(x) for q, x in zip(w, r["lives"])) / sum(w)


def fold(v, lo, hi):
    if v < lo:
        v = 2 * lo - v
    if v > hi:
        v = 2 * hi - v
    return max(lo, min(hi, v))


def thrown(r, dice):
    m, q = {}, {}
    for x in r["lives"]:
        p = x["parent"]
        m[x["name"]] = math.log(5_000) if p < 0 else fold(m[p] + dice.gauss(0, .15), math.log(250), math.log(10_000))
        q[x["name"]] = .5 if p < 0 else fold(q[p] + dice.gauss(0, .1), 0, .98)
    return end(r, lambda x: (m[x["name"]] - math.log(5_000)) / math.log(2)), end(r, lambda x: q[x["name"]])


def turned(d, n=20_000):
    dice, m = random.Random(1), abs(sum(d))
    return sum(abs(sum(x if dice.random() < .5 else -x for x in d)) >= m - 1e-12 for _ in range(n)) / n


def t_range(d):
    k = {16: 2.947, 15: 2.977, 14: 3.012, 13: 3.055, 12: 3.106, 11: 3.169, 10: 3.250, 9: 3.355, 8: 3.499, 24: 2.807}.get(len(d), 2.9)       # 99 of 100
    s = k * st.stdev(d) / len(d) ** .5
    return f"{st.mean(d):+.3f} [{st.mean(d) - s:+.3f}, {st.mean(d) + s:+.3f}], signs turned p {turned(d):.4f}, {sum(x > 0 for x in d)} of {len(d)} lands above 0"


what = sys.argv[1] if len(sys.argv) > 1 else "dose"
if what == "dose":
    for late in (0, 2, 4):
        for m in (1_000, 2_500, 5_000, 10_000):
            print(late, m, [round(st.mean([100 * sum(x["children"] for x in r["lives"] if x["generation"] == 0) / 12 for r in R]), 1) if (R := [q for s in range(1_136, 1_142) if (q := load(OUT / "dose" / f"{late}_{m}_{b}" / f"{s}.json"))]) else None for b in ("0.0", "0.5", "0.9")])
if what == "long":
    M, Q = {}, {}
    for name, d in KIND.items():
        R = {s: r for s in range(1_224, 1_240) if (r := load(OUT / d / f"{s}.json")) and r["alive"]}
        gone = [s for s in range(1_224, 1_240) if (r := load(OUT / d / f"{s}.json")) and not r["alive"]]
        if len(R) < 2:
            continue
        M[name], Q[name] = {s: end(r, lambda x: math.log2(x["M"] / 5_000)) for s, r in R.items()}, {s: end(r, lambda x: x["r"]) for s, r in R.items()}
        dice = random.Random(7)
        T = [[thrown(r, dice) for r in R.values()] for _ in range(400)]
        for i, (k, mine, luck) in enumerate((("memory", M[name], lambda x: math.log2(x["luck"][0] / 5_000)), ("reach", Q[name], lambda x: x["luck"][1]))):
            t = sorted(st.mean(x[i] for x in q) for q in T)
            print(f"{name}, {k}: {st.mean(mine.values()):+.3f} | tree thrown anew {st.mean(t):+.3f}, 99 of 100 {t[2]:+.3f} to {t[-3]:+.3f} | against the pair nobody read: {t_range([mine[s] - end(R[s], luck) for s in R])} | died out {gone}")
    if len(Q) >= 2:
        S = sorted(Q["at once, price"].keys() & Q["late, price"].keys())
        print("L2 reach, late minus at once:", t_range([Q["late, price"][s] - Q["at once, price"][s] for s in S]))
    if len(M) == 4:
        S = sorted(set.intersection(*(set(v) for v in M.values())))
        print("L3 memory, price minus free:", t_range([(M["at once, price"][s] - M["at once, free"][s] + M["late, price"][s] - M["late, free"][s]) / 2 for s in S]))
if what == "moved":
    kids = lambda late, w, s: 100 * sum(x["children"] for x in load(OUT / "moved" / f"{late}_{w}" / f"{s}.json")["lives"] if x["generation"] == 0) / 12
    S = [s for s in range(1_240, 1_264) if all((OUT / "moved" / f"{a}_{w}" / f"{s}.json").exists() for a in (0, 2) for w in ("first", "0", "2"))]
    print("L4 at home minus away:", t_range([kids(0, "0", s) - kids(0, "2", s) + kids(2, "2", s) - kids(2, "0", s) for s in S]))
    for late, w in ((0, "0"), (2, "2")):
        print("chosen minus first, land", late, t_range([kids(late, w, s) - kids(late, "first", s) for s in S]))
