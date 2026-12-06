"""V2-11, the Mind Lab side (questions.md, V211-frozen): V2-7's battery (R2, BARE) and the 8-test Bob Profile for
BEST, FREE, CAPACITY-CTRL, SEP-HEAD (original home head), and FROZEN-SHARED (SEP-HEAD's 250k checkpoint with the
adapted Crafter head). Main Python.
  python v211_home.py battery WHO SEED   -> home/RMW_{WHO}_{SEED}.json
  python v211_home.py bp TEST WHO SEED   -> home/bp/{TEST}_{WHO}_{SEED}.json
WHO: BEST, FREE, CAPACITY-CTRL, SEP-HEAD, FROZEN-SHARED.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).parent
MIND = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(MIND / "exam_crafter"))
import cx3_home  # noqa: E402
import v211  # noqa: E402

cx3_home.HOME = HERE / "home"
for arm in ("FREE", "CAPACITY-CTRL", "SEP-HEAD"):
    cx3_home.SRC[arm] = HERE / "output" / (arm + "_{s}_250k.npz")
cx3_home.SRC["FROZEN-SHARED"] = HERE / "output" / "SEP-HEAD_{s}_250k.npz"


def load_v211(who, s):
    path = str(cx3_home.SRC[who]).format(s=s)
    if who in ("BEST", "FREE"):
        return cx3_home.w3k.load_npz(path, s) if who == "FREE" else v211.load_ckpt(path, "BEST", s)
    home_mode = "sep_home" if who == "SEP-HEAD" else ("frozen_shared" if who == "FROZEN-SHARED" else "capacity_ctrl")
    return v211.load_ckpt(path, who, s, home_mode=home_mode)


cx3_home.load = load_v211

if __name__ == "__main__":
    a = sys.argv
    if a[1] == "battery":
        cx3_home.battery(a[2], int(a[3]))
    elif a[1] == "bp":
        cx3_home.bob_profile(a[2], a[3], int(a[4]))
