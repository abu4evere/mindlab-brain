"""Counted afterwards from the lives of knows.py (which_reach_v1.md): how does each lesson, drawn from the same moments, get better with the number of moments it is drawn from? At most the last 5,000 are kept.
And: would his own hunger tell him within one life? Dice only over windows of 1,000 steps really lived by the old copy and by the cut one (Bob of the same number, same room); what one stretch carries over into the next is not in it."""
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[2] / "output"
for part, rooms in (("try", ("0", "4", "8", "dice")), ("ask", ("0", "4"))):
    for room in rooms:
        D = {}
        for p in (HERE / "knows" / part / room).glob("*.json"):
            for e in json.loads(p.read_text())["exams"]:
                if len(e) > 2 and e[2]:
                    for n in ("0", ".5", "cut", ".9"):
                        D.setdefault(n, {}).setdefault(e[0], []).append(100 / 12 * np.mean([g - b for g, b in e[2]["lessons"][n]]))
        print(part, "food", room, "| " + " | ".join(f"{n}: " + ", ".join(f"{t} {np.mean(v):+.0f}" for t, v in sorted(d.items())) for n, d in D.items()))

read = lambda d: {int(p.stem): [100 * t[3] for t in json.loads(p.read_text())["life"]] for p in d.glob("*.json")}
dice = np.random.default_rng(1)
for name, base, room in (("48 Bobs", HERE / "cut_all" / "late", "0"), ("48 Bobs", HERE / "cut_all" / "late", "4"), ("24 Bobs", HERE / "late", "4"), ("24 Bobs", HERE / "late", "dice")):
    a, b = read(base / "copy" / f"own_{room}"), read(base / "cut9" / f"own_{room}")
    ids = sorted(set(a) & set(b))
    for steps in (8, 16, 32):
        out = []
        for _ in range(400):
            for i in ids:
                w, mean, seq = (a[i][2:], b[i][2:]), [None, None], []
                for t in range(steps):
                    if None in mean:
                        by = mean.index(None)
                    else:
                        by = int(mean[1] < mean[0])
                        by = 1 - by if dice.random() < .2 else by
                    h = w[by][dice.integers(len(w[by]))]
                    mean[by] = h if mean[by] is None else .7 * mean[by] + .3 * h
                    seq.append((by, h))
                out.append((np.mean([q[0] for q in seq[-4:]]), mean[1] < mean[0], np.mean([q[1] for q in seq])))
        out = np.array(out, float)
        print(f"{name}, food {room}, a life of {steps},000 steps: at its end he holds the longer lesson for the better one in {100 * out[:, 1].mean():.0f} of 100, lives by it {100 * out[:, 0].mean():.0f} of 100; hunger {out[:, 2].mean():.1f} (always old {np.mean([a[i][2:] for i in ids]):.1f}, always cut {np.mean([b[i][2:] for i in ids]):.1f})")
