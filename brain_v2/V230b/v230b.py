"""V2-30b: a surer blame (questions.md, V230b-frozen).

V2-30's runner (v230.py: HAZ world, memory, loop, tests, blame step), with two new blame modes (fast/adult.cpp):
  SURE-S / SURE-L     blame only candidates whose HAZ weight is >= 0.5
  SRAND-S / SRAND-L   SURE's kept weights given to as many candidates drawn at random (SURE-RAND in the plan)
Reused from V2-30: HAZ (re-tested here) and BLAME (seeds 1-2 rerun here bit-exact; tests reused).
  python v230b.py job ARM SEED      adult phase (1M) and tests -> output/adult, output/test
  python v230b.py repro BLAME-S 1   BLAME's adult phase again on this build -> output/repro (compare with V2-30)
  python v230b.py test HAZ-S 1      re-test V2-29b's HAZ brain on this build -> output/test
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "V230"))
import v230  # noqa: E402  (patches v229 with HAZ and the blame arms)
from v230 import v229, v228  # noqa: E402

v228.OUT = HERE / "output"                      # output/pilot/choice.json: V2-28b's (D 14 / 42, H 50), copied
_v230_configure = v229.configure


def configure(arm, seed, bumps):
    kind, dl = arm.split("-")
    if kind in ("SURE", "SRAND"):
        _v230_configure(f"BLAME-{dl}", seed, bumps)
        v230.BLAME["mode"] = kind
    else:
        _v230_configure(arm, seed, bumps)


v229.configure = configure


def repro(arm, seed):
    v230.adult_c(arm, seed, out=HERE / "output" / "repro")
    print("repro done", arm, seed, flush=True)


def job(arm, seed):
    v230.adult_c(arm, seed)
    v229.test_c(arm, seed)
    print("job done", arm, seed, flush=True)


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "job":
        job(a[2], int(a[3]))
    elif a[1] == "test":                         # HAZ: V2-29b's brain, re-tested here
        v229.test_c(a[2], int(a[3]), adult_dir=HERE.parent / "V229b" / "output" / "adult")
    elif a[1] == "repro":
        repro(a[2], int(a[3]))
