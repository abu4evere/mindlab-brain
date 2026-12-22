"""Run the frozen curiosity v1.2 check (study_curiosity_v12_check_frozen.md): one arm and one seed per call.

Arms: v12-real, v12-sham, v11-real, v11-sham (lp_split on/off; k = 2.5, n 40, min 15, ceiling 16). A record-only
logger stores per learning step: life, step, situation, button, role, lamp state before the press, enabling switch,
action error, progress paid; per life: the curiosity runner's record plus splits and situations.

  python portable/studies/curiosity_v12/run_check.py --arm v12-real --seeds 400 401 ...
"""
from __future__ import annotations

import argparse
import dataclasses
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from portable import checks  # noqa: E402
from portable.config import Config  # noqa: E402
from portable.core import progress  # noqa: E402
from portable.worlds import buttons  # noqa: E402

OUT = Path(r"D:\mindlab\portable\output\curiosity_v12_check")
REC = {"rows": [], "pending": None, "life": -1, "body": None, "agent": None, "life_end": []}
_step, _reset, _observe = buttons.ButtonWorld.step, buttons.ButtonWorld.reset, progress.LearningProgress.observe


def step(self, a):
    if self is REC["body"]:
        lamp = int(self.lamp_of[a])
        role = self.roles[a]
        REC["pending"] = (REC["life"], self._step_count + 1, int(a), role,
                          int(self._lamps[lamp]) if lamp >= 0 else -1,
                          int(role == "switch" and lamp == self.enabling_lamp))
    return _step(self, a)


def reset(self, seed):
    if self is REC["body"]:
        lp = _lp()
        if lp is not None and REC["life"] >= 0:
            REC["life_end"].append(_lp_state(lp))
        REC["life"] += 1
    return _reset(self, seed)


def _lp():
    ag = REC["agent"]
    if ag is None or ag._attached_id is None:
        return None
    return ag._bundles[ag._attached_id].lp


def _lp_state(lp):
    if getattr(lp, "_split", False):
        return {"splits": lp.n_splits, "failed": lp.n_failed, "situations": len(lp._leaves)}
    return {"splits": 0, "failed": 0, "situations": sum(p is not None for p in lp._protos)}


def observe(self, region, a, e_action, e_blind):
    sig = _observe(self, region, a, e_action, e_blind)
    p = REC["pending"]
    if p is not None:
        REC["rows"].append([p[0], p[1], int(region), p[2], p[3], p[4], p[5], round(float(e_action), 6),
                            round(float(sig), 6)])
    return sig


def run(arm: str, seed: int):
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{arm}_{seed}.json"
    if path.exists():
        return
    version, world = arm.split("-")
    cfg = dataclasses.replace(Config(), lp_split=(version == "v12"), lp_split_k=2.5, lp_split_n=40, lp_split_min=15,
                              lp_max_situations=16)
    REC.update(rows=[], pending=None, life=-1, life_end=[])
    agent = checks.Agent(cfg, np.random.default_rng(seed))
    inner = buttons.ButtonWorld()
    body = inner if world == "real" else checks.sham_body(inner, np.random.default_rng([seed, checks._SHAM_TAG]))
    REC.update(body=inner, agent=agent)
    buttons.ButtonWorld.step, buttons.ButtonWorld.reset, progress.LearningProgress.observe = step, reset, observe
    t0 = time.time()
    try:
        res = checks._run_curiosity_arm(agent, body, seed, 5, None)
    finally:
        buttons.ButtonWorld.step, buttons.ButtonWorld.reset, progress.LearningProgress.observe = _step, _reset, _observe
    REC["life_end"].append(_lp_state(agent._bundles[agent._attached_id].lp))
    lives = [{k: v for k, v in L.items() if k in ("steps", "survived", "meals", "lp_sum", "lp_mean", "buttons_tried",
                                                  "felt_mean")} for L in res["lives"]]
    out = {"arm": arm, "seed": seed, "cols": ["life", "t", "situation", "a", "role", "lamp_on", "enabling", "e_action",
                                             "lp_sig"],
           "rows": REC["rows"], "lives": lives, "life_end": REC["life_end"], "total_steps": res["total_steps"],
           "lp_sum": res["lp_sum"], "seconds": round(time.time() - t0)}
    path.write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8")
    print(f"{arm} {seed}: {res['total_steps']} steps, lp_sum {res['lp_sum']:.1f}, situations {REC['life_end'][-1]}, "
          f"{out['seconds']} s", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", required=True, choices=("v12-real", "v12-sham", "v11-real", "v11-sham"))
    ap.add_argument("--seeds", type=int, nargs="+", required=True)
    a = ap.parse_args()
    for s in a.seeds:
        run(a.arm, s)
