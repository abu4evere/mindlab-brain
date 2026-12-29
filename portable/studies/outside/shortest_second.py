"""Second count of v14, written before the race (29 Dec 2026, 13:22). Own reading of the lives, own dice.   python shortest_second.py <output folder> <eyes: '' self blind> <length>"""
import json
import random
import sys

out, eyes, length = sys.argv[1], sys.argv[2], sys.argv[3]
base = f"{out}/outside_cifar" + (f"_{eyes}" if eyes else "")
PLAN = json.loads(sys.argv[4])                                              # which world each stay is, as {"turned": "HAHA..", ...}
rng = random.Random(5)


def four(path, plan):
    r = json.load(open(path))
    right, ends = r["right"], [0] + r["ends"]                               # right[k] was asked at step 10 k
    at = lambda a, b: [right[k] for k in range(len(right)) if a <= 10 * k < b]
    mean = lambda v: sum(v) / len(v)
    back = [mean([v for k, v in enumerate(right) if ends[p] + 10 <= 10 * k <= ends[p] + 100]) for p in range(1, len(plan)) if plan[p] in plan[:p]]
    new = [mean([v for k, v in enumerate(right) if ends[p] + 10 <= 10 * k <= ends[p] + 100]) for p in range(1, len(plan)) if plan[p] not in plan[:p]]
    return mean(at(ends[1], ends[-1])), mean(back), mean(new)


for w, plan in PLAN.items():
    A = [four(f"{base}_long/{w}/catch/{s}.json", plan) for s in range(100, 108)]
    B = [four(f"{base}_known/{w}/recent{length}/{s}.json", plan) for s in range(100, 108)]
    for i, name in enumerate(("whole time", "back", "new")):
        d = [a[i] - b[i] for a, b in zip(A, B)]
        t = sorted(sum(rng.choices(d, k=8)) / 8 for _ in range(8_000))
        print(f"{eyes or 'named'} {w} {name}: long {sum(a[i] for a in A) / 8:.2f}, last {length} {sum(b[i] for b in B) / 8:.2f}, {sum(d) / 8:+.2f} [{t[40]:+.2f}, {t[7959]:+.2f}]" + (" clear" if t[40] > 0 else " clearly worse" if t[7959] < 0 else ""))
