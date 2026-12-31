"""The second count of young_v1.md, written before any of the Bobs lived; from the raw files, nothing taken from young.py. The Bobs drawn again 20,000 times in place of a formula."""
import json
import random
from pathlib import Path

OUT, dice = Path(__file__).resolve().parents[2] / "output" / "young_dice", random.Random(14)
mean = lambda x: sum(x) / len(x)
bobs = []
for i in range(65_001_136, 65_001_256):
    r = json.loads((OUT / f"{i}.json").read_text())
    assert bool(r["exam"]) == (r["n"] >= 7_500)
    if r["exam"]:
        assert r["exam"]["own"] == r["exam"]["own again"] and all(len(v) == 20 for v in r["exam"].values())
        bobs.append({k: mean(v) for k, v in r["exam"].items()})


def line(name, d):
    again = sorted(mean(dice.choices(d, k=len(d))) for _ in range(20_000))
    print(f"{name}: {mean(d):+.2f} [{again[500]:+.2f}, {again[19_499]:+.2f}] {'holds' if again[500] > 0 else 'does not hold'}")


print(len(bobs), "Bobs")
Y, G = "young + lived by the young", "young + lived by the good"
line("Y0", [b["good"] - b["young"] for b in bobs])
line("Y1", [b[Y] - b["young"] for b in bobs])
line("Y2", [b[Y] - b[G] for b in bobs])
line("Y3", [b[Y] - b[G] + b["good + lived by the good"] - b["good + lived by the young"] for b in bobs])
line("Y4", [b["young + half and half"] - b[G] for b in bobs])
