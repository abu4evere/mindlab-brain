"""CX3, the Mind Lab side: retention of ADAPT's brains and the Bob Profile (CX3/questions.md, final plan 5-6).
  python cx3_home.py battery WHO SEED      -> CX3/home/RMW_{WHO}_{SEED}.json  (V2-7's R2 and BARE, as V2-8/V2-9 ran them)
  python cx3_home.py bp TEST WHO SEED      -> CX3/home/bp/{TEST}_{WHO}_{SEED}.json  (W3r's Bob Profile battery)
WHO: BEST, MBB, NOBUMP (kept copies), ADAPT (CX3's ADAPT brain after 250k Crafter steps).
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
MIND = HERE.parent
sys.path.insert(0, str(MIND / "brain_v2" / "V28"))
import v28  # noqa: E402  (W3r's chain, MoveVIN)
import numpy as np  # noqa: E402
import brain_mv  # noqa: E402
from v28 import w3k, w3r, B  # noqa: E402

HOME = HERE / "CX3" / "home"
SRC = {"MBB": MIND / "workbench" / "W3p" / "output" / "MBb_CS_{s}.npz",
       "NOBUMP": MIND / "brain_v2" / "V28" / "output" / "NOBUMP_CS_{s}.npz",
       "BEST": MIND / "brain_v2" / "V28" / "output" / "BEST_CS_{s}.npz",
       "ADAPT": HERE / "CX3" / "output" / "adapt_{s}_250k.npz"}


def load(who, s):
    keep = B.DriveVIN
    B.DriveVIN = brain_mv.MoveVIN
    try:
        return w3k.load_npz(str(SRC[who]).format(s=s), s)
    finally:
        B.DriveVIN = keep


def battery(who, s):
    sys.path.insert(0, str(MIND / "brain_v2" / "V27"))
    import v27
    HOME.mkdir(parents=True, exist_ok=True)
    path = HOME / f"RMW_{who}_{s}.json"
    res = json.loads(path.read_text()) if path.exists() else {"who": who, "seed": s, "tests": {}}
    v27.OUT = HOME
    v27.setup("RMW", "RM", s)
    v27.G["agent"], v27.G["net"] = who, load(who, s)
    for name in ("R2", "BARE"):
        if name in res["tests"]:
            continue
        t0 = time.time()
        res["tests"][name] = {col: v27.run_test(name, col == "body") for col in ("body", "planner")}
        res["tests"][name]["seconds"] = round(time.time() - t0, 1)
        v27.configure_world()
        path.write_text(json.dumps(res, default=lambda o: o.item() if hasattr(o, "item") else list(o)))
    print("battery", who, s, flush=True)


def bob_profile(test, who, s):
    sys.path.insert(0, str(MIND / "workbench" / "W3r"))
    sys.argv = ["bp_w3r.py", test, "RM", str(s)]
    import bp_w3r
    T = bp_w3r.T
    out = HOME / "bp"
    out.mkdir(parents=True, exist_ok=True)

    def load_brain(_arm, seed):
        w3r.configure("RM", seed)
        return load(who, seed)
    T.load_brain = bp_w3r.load_brain = load_brain
    T.OUT = out
    agent = load_brain("RM", s)
    prev = T.body(test not in T.BARE)
    res = T.TESTS[test](agent, T.R3.regrowth())
    T.body(prev[0] == "walk")
    res.update(test=test, agent=f"{who}_{s}")
    (out / f"{test}_{who}_{s}.json").write_text(json.dumps(res, indent=1, default=float))
    print("bp", test, who, s, flush=True)


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "battery":
        battery(a[2], int(a[3]))
    elif a[1] == "bp":
        bob_profile(a[2], a[3], int(a[4]))
