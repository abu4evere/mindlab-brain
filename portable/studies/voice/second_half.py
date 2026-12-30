"""The second count for voice_v1.md, from the raw files and the plan's words, none of look_half.py's code. In the place of Student's t: turning the signs of the Bobs by dice, 20,000 throws; one-sided, the line is .025.
  python second_half.py [folder]"""
import json
import random
import sys
from pathlib import Path

ROOT, TOSS = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[2] / "output" / "voice", random.Random(7)


def luck(v):
    m = sum(v)
    return sum(sum(x if TOSS.random() < .5 else -x for x in v) >= m - 1e-9 for _ in range(20_000)) / 20_000


def read(who, half, way):
    return {p.stem: dict(json.loads(p.read_text())["exams"]) for p in (ROOT / who / half / way).glob("*.json")}


def tell(name, v):
    c = luck(v)
    print(f"   {name}: {sum(v) / len(v):+.0f} (chance {c:.4f}{', YES' if c < .025 else ', no'})")


for who in sorted(p.name for p in ROOT.iterdir() if p.is_dir()):
    come, call = ({w: read(who, h, w) for w in ("now", "other", "never")} for h in ("come", "call"))
    names = sorted(set.intersection(*(set(x) for x in (*come.values(), *call.values()))))
    if len(names) < 3:
        continue
    print(who, len(names), "Bobs")

    def side(way, n):                                                       # of 36 tries (two exams)
        rows = [r for t in (8000, 10000) for r in come[way][n][t]["empty"]]
        return 100 * (sum(r[0] for r in rows) - sum(r[1] for r in rows)) / 36

    def calls(way, pose, n):                                                # of 144 steps (two exams, three hungers, 6 tries of 4 steps)
        return 100 * sum(sum(call[way][n][t][pose]) for t in (8000, 10000)) / 144
    tell("A1 towards the sound", [side("now", n) for n in names])
    tell("A2 more than with sounds that told nothing", [side("now", n) - side("other", n) for n in names])
    tell("B1 calls at a closed fruit, more than who got as many visits anyway", [calls("now", "closed", n) - calls("other", "closed", n) for n in names])
    tell("B2 calls at a closed fruit more than when the other is there already", [calls("now", "closed", n) - calls("now", "beside", n) for n in names])
