"""Curiosity v1.2, step A: a record-only rerun of Part A's REAL arm (seeds 100..115, 5 lives) that logs, for every
learning step, the situation (LearningProgress region) Bob put it in, the button and its role, the lamp state before
the press, both predictors' errors and the progress signal. Nothing in Bob or the world changes; the rerun must match
the frozen Part A REAL lp_sum and total steps for every seed (checked and printed).

Questions it answers (see design/portable_brain/curiosity_v1_2_step_a.md):
  A4: on switches Part A called "mastered", was the error still falling (so progress rightly kept paying)?
  A4: how much progress does a key carry into a new life after the reshuffle?
  A5: do the lamp-on and lamp-off states of an enabling switch fall in separate situations (regions), or one?

  python portable/studies/curiosity_v12/log_regions.py --seeds 100 101 ...
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

# Part A ran with the code tagged curiosity-v1-1-partA-done, before Candidate B was merged; the rerun
# must use that code to reproduce it.
ROOT = Path(r"D:/mindlab-partA")              # a detached worktree at the tag curiosity-v1-1-partA-done
sys.path.insert(0, str(ROOT))

from portable import checks  # noqa: E402
from portable.core import progress  # noqa: E402
from portable.worlds import buttons  # noqa: E402

OUT = Path(r"D:\mindlab\portable\output\curiosity_v12_regions")
FROZEN = Path(r"D:\mindlab\portable\output\curiosity_v1_1_partA")
REC = {"rows": [], "pending": None, "life": -1, "body": None}

_step, _reset, _observe = buttons.ButtonWorld.step, buttons.ButtonWorld.reset, progress.LearningProgress.observe
_region = progress.LearningProgress.region
Z = {"on": False, "last": None}


def region(self, z_slow):
    Z["last"] = [round(float(x), 5) for x in z_slow]
    return _region(self, z_slow)


def step(self, a):
    if self is not REC["body"]:                  # the probes' copies of the world: not recorded
        return _step(self, a)
    lamps = tuple(int(x) for x in self._lamps)
    role = self.roles[a]
    lamp = int(self.lamp_of[a])
    REC["pending"] = {"life": REC["life"], "t": self._step_count + 1, "a": int(a), "role": role, "lamp": lamp,
                      "lamp_on": int(lamps[lamp]) if lamp >= 0 else -1,
                      "enabling": int(role == "switch" and lamp == self.enabling_lamp), "lamps": "".join(map(str, lamps))}
    return _step(self, a)


def reset(self, seed):
    if self is REC["body"]:
        REC["life"] += 1
    return _reset(self, seed)


def observe(self, region, a, e_action, e_blind):
    sig = _observe(self, region, a, e_action, e_blind)
    p = REC["pending"] or {}
    REC["rows"].append([p.get("life"), p.get("t"), int(region), int(a), p.get("role"), p.get("lamp_on"),
                        p.get("enabling"), p.get("lamps"), float(e_action), float(e_blind), float(sig)]
                       + ([Z["last"]] if Z["on"] else []))
    return sig


def run(seed):
    OUT.mkdir(parents=True, exist_ok=True)
    REC.update(rows=[], pending=None, life=-1)
    buttons.ButtonWorld.step, buttons.ButtonWorld.reset, progress.LearningProgress.observe = step, reset, observe
    progress.LearningProgress.region = region
    try:
        agent = checks.Agent(checks.Config(), np.random.default_rng(seed))
        body = buttons.ButtonWorld()
        REC["body"] = body
        t0 = time.time()
        res = checks._run_curiosity_arm(agent, body, seed, 5, None, record_probes=True)       # as the frozen run (probes are read-only)
    finally:
        buttons.ButtonWorld.step, buttons.ButtonWorld.reset, progress.LearningProgress.observe = _step, _reset, _observe
        progress.LearningProgress.region = _region
    frozen = json.loads((FROZEN / f"seed_{seed}.json").read_text(encoding="utf-8"))["real"]["per_seed"][str(seed)]
    same = (res["total_steps"] == frozen["total_steps"] and abs(res["lp_sum"] - frozen["lp_sum"]) < 1e-9)
    cols = ["life", "t", "region", "a", "role", "lamp_on", "enabling", "lamps", "e_action", "e_blind", "lp_sig"] + (["z_slow"] if Z["on"] else [])
    (OUT / f"regions{'_z' if Z['on'] else ''}_{seed}.json").write_text(json.dumps({"seed": seed, "matches_frozen": same, "cols": cols,
                                                         "rows": REC["rows"]}), encoding="utf-8")
    print(f"seed {seed}: {len(REC['rows'])} rows, total_steps {res['total_steps']} vs {frozen['total_steps']}, "
          f"lp_sum {res['lp_sum']:.6f} vs {frozen['lp_sum']:.6f}, matches_frozen={same}, {time.time() - t0:.0f} s",
          flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, nargs="+", required=True)
    ap.add_argument("--zslow", action="store_true", help="also record the slow code given to region()")
    args = ap.parse_args()
    Z["on"] = args.zslow
    for s in args.seeds:
        run(s)
