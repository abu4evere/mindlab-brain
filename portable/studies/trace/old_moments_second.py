"""The second count of old_moments_v1.md, written while the exams were running and before any was read; from the raw files, nothing taken from old_moments.py. The Bobs drawn again 20,000 times in place of a formula."""
import json
import random
from pathlib import Path

OUT, dice = Path(__file__).resolve().parents[2] / "output" / "old_moments", random.Random(11)
mean = lambda x: sum(x) / len(x)


def line(name, d):
    again = sorted(mean(dice.choices(d, k=len(d))) for _ in range(20_000))
    lo, hi = again[500], again[19_499]
    print(f"  {name}: {mean(d):+.2f} [{lo:+.2f}, {hi:+.2f}] {'holds' if hi < 0 else 'does not hold'}")


for arm in ("now", "long"):
    files = sorted((OUT / arm).glob("*.json"))
    if not files:
        continue
    bobs = []
    for f in files:
        r = json.loads(f.read_text())
        assert r["n"] >= 7_500 and r["exam"]["own"] == r["exam"]["own again"] and all(len(v) == 20 for v in r["exam"].values())
        a = {k: mean(v) for k, v in r["exam"].items()}
        a["mixed"] = mean([a["mixed0"], a["mixed1"], a["mixed2"]])
        a["slope"] = (-2 * a["last"] - a["1"] + a["3"] + 2 * a["first"]) / 10
        bobs.append(a)
    print(arm, len(bobs), "Bobs")
    line("S1 all minus last", [b["all"] - b["last"] for b in bobs])
    line("S2 first minus last", [b["first"] - b["last"] for b in bobs])
    line("S3 mixed minus all", [b["mixed"] - b["all"] for b in bobs])
    line("S4 for each quarter", [b["slope"] for b in bobs])
