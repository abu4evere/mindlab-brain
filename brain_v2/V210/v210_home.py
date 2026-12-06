"""V2-10, the Mind Lab side (questions.md, measures 1, 2, 4): V2-7's battery (R2, BARE) and the 8-test Bob Profile for
each arm's 250k brain and for BEST, through CX3's own code (`exam_crafter/cx3_home.py`). Main Python.
  python v210_home.py battery WHO SEED   -> home/RMW_{WHO}_{SEED}.json
  python v210_home.py bp TEST WHO SEED   -> home/bp/{TEST}_{WHO}_{SEED}.json
WHO: BEST or an arm (FREE, REPLAY-IS, CRAFTER-REPLAY, CRITIC-REPLAY).
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).parent
MIND = HERE.parents[1]
sys.path.insert(0, str(MIND / "exam_crafter"))
import cx3_home  # noqa: E402

cx3_home.HOME = HERE / "home"
for arm in ("FREE", "REPLAY-IS", "CRAFTER-REPLAY", "CRITIC-REPLAY"):
    cx3_home.SRC[arm] = HERE / "output" / (arm + "_{s}_250k.npz")

if __name__ == "__main__":
    a = sys.argv
    if a[1] == "battery":
        cx3_home.battery(a[2], int(a[3]))
    elif a[1] == "bp":
        cx3_home.bob_profile(a[2], a[3], int(a[4]))
