"""V2-30c: blame the meaning, not the move (questions.md, V230c-frozen).

V2-30b's runner with one new blame mode (fast/adult.cpp mode 6):
  MEAN-S / MEAN-L   SURE's blame, the step only on the hurt channel's reward weights (36 of 281)
Reused from V2-30b: HAZ (its re-tested tests) and SURE (seeds 1-2 rerun here bit-exact; tests reused).
  python v230c.py job MEAN-S 1     adult phase (1M) and tests -> output/adult, output/test
  python v230c.py repro SURE-S 1   SURE's adult phase again on this build -> output/repro (compare with V2-30b)
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "V230b"))
import v230b  # noqa: E402  (patches v229 with HAZ, the V2-30 and V2-30b blame arms)
from v230b import v230, v229, v228  # noqa: E402

v228.OUT = HERE / "output"                      # output/pilot/choice.json: V2-28b's (D 14 / 42, H 50), copied
_v230b_configure = v229.configure


def configure(arm, seed, bumps):
    kind, dl = arm.split("-")
    if kind == "MEAN":
        _v230b_configure(f"SURE-{dl}", seed, bumps)
        v230.BLAME["mode"] = "MEAN"
    else:
        _v230b_configure(arm, seed, bumps)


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
    elif a[1] == "repro":
        repro(a[2], int(a[3]))
