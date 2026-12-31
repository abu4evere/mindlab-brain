"""The second count of mend_v1.md, written while the Bobs lived and before any was read; from the raw files, nothing taken from mend.py. The Bobs drawn again 20,000 times in place of a formula."""
import json
import random
from pathlib import Path

OUT, dice = Path(__file__).resolve().parents[2] / "output" / "mend", random.Random(13)
mean = lambda x: sum(x) / len(x)
bobs = []
for i in range(65_001_016, 65_001_136):
    r = json.loads((OUT / f"{i}.json").read_text())
    assert bool(r["exam"]) == (r["n"] >= 7_500)
    if r["exam"]:
        assert r["exam"]["own"] == r["exam"]["own again"] and all(len(v) == 20 for v in r["exam"].values())
        bobs.append({k: mean(v) for k, v in r["exam"].items()})


def line(name, d):
    again = sorted(mean(dice.choices(d, k=len(d))) for _ in range(20_000))
    print(f"{name}: {mean(d):+.2f} [{again[500]:+.2f}, {again[19_499]:+.2f}] {'holds' if again[500] > 0 else 'does not hold'}")


print(len(bobs), "Bobs")
line("M1", [b["bad + lived by the bad"] - b["bad"] for b in bobs])
line("M2", [b["bad + lived by the bad"] - b["bad + lived by the good"] for b in bobs])
line("M3", [b["bad + lived by the bad"] - b["bad + lived by the good"] + b["good + lived by the good"] - b["good + lived by the bad"] for b in bobs])
