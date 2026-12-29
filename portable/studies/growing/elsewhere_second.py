"""Second count of the late Bobs in Snake and Button World (long_look_v1.md, "Worlds they never lived in"), written before any of it was read (29 Dec 2026, 13:21). Own dice, own way of reading.
  python elsewhere_second.py [folder] [threes]"""
import json
import random
import statistics as st
import sys

out, n = sys.argv[1] if len(sys.argv) > 1 else "D:/mindlab/portable/output/growing_long/elsewhere", int(sys.argv[2]) if len(sys.argv) > 2 else 96
rng = random.Random(77)
draws = [rng.choices(range(n), k=n) for _ in range(6_000)]
get = lambda who: [json.load(open(f"{out}/{who}/{i}.json")) for i in range(n)]
first = get("first")
for name, f, good in (("Snake after school, apples a life", lambda r: r["after school"][1], 1), ("Snake after school, steps a life", lambda r: r["after school"][0], 1), ("Button World, hunger", lambda r: r["buttons"][0], -1), ("Snake again, apples a life", lambda r: r["after Button World"][1], 1)):
    print(f"{name}: first parent {st.mean(map(f, first)):.2f}")
    for p in ("0", "0.05", "0.2"):
        late, dice = [f(r) for r in get("late_" + p)], [f(r) for r in get("dice_" + p)]
        text = f"  price {p}: late {st.mean(late):.2f}, dice {st.mean(dice):.2f}"
        for who, other in (("dice", dice), ("first", [f(r) for r in first])):
            d = [a - b for a, b in zip(late, other)]
            m = sorted(sum(d[i] for i in w) / n for w in draws)
            lo, hi = m[30], m[5969]
            text += f" | against {who} {st.mean(d):+.2f} [{lo:+.2f}, {hi:+.2f}]" + ("" if lo <= 0 <= hi else " clearly better" if lo * good > 0 else " clearly worse")
        print(text)
