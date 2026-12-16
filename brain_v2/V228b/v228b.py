"""V2-28b: delayed poison that truly costs (questions.md, V228b-frozen).

V2-28's code (../V228/v228.py, unchanged) with three settings changed: the output folder (V228b/output), the adult lands
(87,000,000 + 1,000 seed + life) and the pilot's sickness sizes (H in {40, 45, 50}). Delays reused from V2-28's pilot.
  python v228b.py harm H SEED        pilot at D_long -> output/pilot/harm_H_SEED.json
  python v228b.py choose2            -> output/pilot/choice.json (Ds, Dl, H)
  python v228b.py job ARM SEED       adult phase (1M) and tests -> output/adult, output/test
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "V228"))
import v228  # noqa: E402
from v228 import np  # noqa: E402

v228.OUT = HERE / "output"
v228.ADULT_LANDS = 87_000_000
H_SET = (40, 45, 50)
PILOT_SEEDS = (101, 102, 103, 104)


def choose2():
    out_dir = v228.OUT / "pilot"
    dl = json.loads((out_dir / "delays.json").read_text())
    rows, ok = {}, []
    for H in H_SET:
        r = [json.loads((out_dir / f"harm_{H}_{s}.json").read_text()) for s in PILOT_SEEDS]
        surv, met = float(np.mean([x["survival"] for x in r])), float(np.mean([x["met"] for x in r]))
        rows[H] = {"survival": surv, "met": met}
        print(f"H={H}: survival {surv:.3f}, poison eaten in {met:.3f} of lives")
        if surv >= 0.70 and met >= 0.50:
            ok.append(H)
    out = {**dl, "H": max(ok) if ok else None, "rows": rows, "pass": bool(ok)}
    (out_dir / "choice.json").write_text(json.dumps(out, indent=1))
    print("choice:", out["H"], "PASS" if ok else "FAIL: back to the creator")


if __name__ == "__main__":
    a = sys.argv
    {"harm": lambda: v228.pilot_harm(float(a[2]), int(a[3])), "choose2": choose2,
     "job": lambda: v228.job(a[2], int(a[3]))}[a[1]]()
