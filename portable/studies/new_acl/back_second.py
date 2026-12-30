"""Second count of back_v1.md; written before any counted answer was there, and it shares no code with back.py.   python back_second.py 900 948"""
import json
import random
import sys

lo, hi = int(sys.argv[1]), int(sys.argv[2])
base = __file__.replace("\\", "/").rsplit("/studies/", 1)[0] + "/output/bob_back/"
lands = []
for s in range(lo, hi):
    try:
        lives = json.load(open(f"{base}{s}.json"))["lives"]
    except FileNotFoundError:
        continue
    rows = []
    for x in lives:
        for age in x["asked"]:
            for ago, one in zip((1, 2, 3, 5, 10), x["asked"][age]):
                if one is not None:
                    rows.append((ago, {w: int(v >= 1) for w, v in one["got"].items()}))
    lands.append(rows)
print(len(lands), "lands,", sum(len(r) for r in lands), "tries")
names = list(lands[0][0][1])


def share(rows, w):
    return 100 * sum(q[1][w] for q in rows) / len(rows)


for ago in (1, 2, 3, 5, 10):
    q = [r for L in lands for r in L if r[0] == ago]
    print(f"{ago:3d} steps ago, {len(q)} tries: " + ", ".join(f"{w} {share(q, w):.1f}" for w in names))
dice = random.Random(7)
for a, b in (("own then", "own wrong"), ("own then", "dice"), ("own now", "own wrong"), ("true then", "dice"), ("true now", "true then"), ("true now", "own now"), ("line now", "own now"), ("steps now", "own now"), ("line now", "line wrong"), ("steps now", "steps wrong")):
    out = []
    for ago in (1, 2, 3, 5, 10, None):
        T = [(sum(r[1][a] - r[1][b] for r in L if ago in (None, r[0])), sum(1 for r in L if ago in (None, r[0]))) for L in lands]
        true = 100 * sum(t[0] for t in T) / sum(t[1] for t in T)
        thrown = sorted(100 * sum(t[0] for t in k) / sum(t[1] for t in k) for k in (dice.choices(T, k=len(T)) for _ in range(4_000)))
        out.append(f"{true:+.1f} [{thrown[19]:+.1f}, {thrown[3979]:+.1f}]" + ("*" if thrown[19] > 0 else ""))
    print(f"{a} minus {b}: " + " | ".join(out))
