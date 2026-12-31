"""The second count of which_reach_v1.md, from the raw files, with nothing taken from knows.py. Plain sums."""
import json
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "output" / "knows"
for part, rooms in (("try", ("0", "4", "8", "dice")), ("ask", ("0", "4"))):
    print(part)
    for room in rooms:
        lives = []
        for p in sorted((OUT / part / room).glob("*.json")):
            last = json.loads(p.read_text())["exams"][-2:]                  # after 6,000 and after 8,000 steps
            assert [e[0] for e in last] == [6000, 8000]
            points, sign = {}, {}
            for _, _, more in last:
                for name, three in more["lessons"].items():
                    for good, bad in three:                                 # of 12 tries, three times over
                        points[name] = points.get(name, 0) + (good - bad)
                for other in ("cut", ".9"):
                    for q in ("a", "b", "b2"):
                        sign[q, other] = sign.get((q, other), 0) + more["signals"][other][q] - more["signals"]["0"][q]
            lives.append((points, sign))
        n = len(lives)
        print(f"  room {room}, {n} lives: " + ", ".join(f"{name} {sum(p[name] for p, _ in lives) / n / 72 * 100:+.0f}" for name in lives[0][0]))
        for other in ("cut", ".9"):
            split = [(p[other] > p["0"], s) for p, s in lives if p[other] != p["0"]]
            print(f"    0 or {other} ({len(split)} lives without ties): " + ", ".join(f"{q} right in {100 * sum((s[q, other] > 0) == longer for longer, s in split) / len(split):.0f} of 100" for q in ("a", "b", "b2")))
