"""Read-only diagnosis after the curiosity v1.2 check (findings_check.md): where did v1.2's cuts land, and why did none
separate the food switch's "lamp on" from "lamp off"? Post-hoc, not a test; nothing about Bob changes.

A record-only rerun of V12-REAL for a few of the check's seeds, exactly as run_check.py runs it, with a recorder that
stores per learning step: life, step, button, role, the pressed button's lamp before the press, whether it is an
enabling switch, the enabling lamp's state before the step, the situation, the action error and Bob's slow code (the
code situations are cut on); and every cut chosen (dimension, value, situation) and whether it was confirmed. Each
rerun is checked against the frozen run's file (steps, progress sum, meals per life must be equal).

  python portable/studies/curiosity_v12/diagnose_splits.py --seeds 400 401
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

FROZEN = Path(r"D:\mindlab\portable\output\curiosity_v12_check")
OUT = Path(r"D:\mindlab\portable\output\curiosity_v12_diag")
REC = {"rows": [], "pending": None, "life": -1, "body": None, "cuts": []}
_step, _reset = buttons.ButtonWorld.step, buttons.ButtonWorld.reset
_observe, _split_step = progress.LearningProgress.observe, progress.LearningProgress._split_step


def step(self, a):
    if self is REC["body"]:
        lamp = int(self.lamp_of[a])
        role = self.roles[a]
        REC["pending"] = (REC["life"], self._step_count + 1, int(a), role,
                          int(self._lamps[lamp]) if lamp >= 0 else -1,
                          int(role == "switch" and lamp == self.enabling_lamp),
                          int(self._lamps[self.enabling_lamp]))
    return _step(self, a)


def reset(self, seed):
    if self is REC["body"]:
        REC["life"] += 1
    return _reset(self, seed)


def observe(self, region, a, e_action, e_blind):
    z = None if self._last_z is None else [round(float(x), 5) for x in self._last_z]
    sig = _observe(self, region, a, e_action, e_blind)
    p = REC["pending"]
    if p is not None:
        REC["rows"].append([*p, int(region), round(float(e_action), 6), round(float(sig), 6), z])
    return sig


def split_step(self, leaf, a, e_action):
    had_cand = leaf in self._cand
    n_tree = len(self._tree)
    _split_step(self, leaf, a, e_action)
    p = REC["pending"]
    when = (p[0], p[1]) if p else (None, None)
    if not had_cand and leaf in self._cand:
        d, cut, diff = self._cand[leaf]
        REC["cuts"].append({"event": "chosen", "life": when[0], "t": when[1], "leaf": int(leaf), "dim": int(d),
                            "cut": float(cut), "diff": float(diff)})
    elif had_cand and len(self._tree) > n_tree:
        d, cut, lo, hi = self._tree[leaf]
        REC["cuts"].append({"event": "confirmed", "life": when[0], "t": when[1], "leaf": int(leaf), "dim": int(d),
                            "cut": float(cut), "left": int(lo), "right": int(hi)})
    elif had_cand and leaf not in self._cand:
        REC["cuts"].append({"event": "failed", "life": when[0], "t": when[1], "leaf": int(leaf)})


def run(seed: int):
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"diag_{seed}.json"
    if path.exists():
        return
    cfg = dataclasses.replace(Config(), lp_split=True, lp_split_k=2.5, lp_split_n=40, lp_split_min=15,
                              lp_max_situations=16)
    REC.update(rows=[], pending=None, life=-1, cuts=[])
    agent = checks.Agent(cfg, np.random.default_rng(seed))
    body = buttons.ButtonWorld()
    REC["body"] = body
    buttons.ButtonWorld.step, buttons.ButtonWorld.reset = step, reset
    progress.LearningProgress.observe, progress.LearningProgress._split_step = observe, split_step
    t0 = time.time()
    try:
        res = checks._run_curiosity_arm(agent, body, seed, 5, None)
    finally:
        buttons.ButtonWorld.step, buttons.ButtonWorld.reset = _step, _reset
        progress.LearningProgress.observe, progress.LearningProgress._split_step = _observe, _split_step
    frozen = json.loads((FROZEN / f"v12-real_{seed}.json").read_text(encoding="utf-8"))
    match = {"total_steps": res["total_steps"] == frozen["total_steps"],
             "lp_sum": abs(res["lp_sum"] - frozen["lp_sum"]) < 1e-6,
             "meals": [L["meals"] for L in res["lives"]] == [L["meals"] for L in frozen["lives"]]}
    out = {"seed": seed, "match_frozen": match,
           "cols": ["life", "t", "a", "role", "lamp_pressed", "enabling", "en_lamp", "situation", "e_action", "lp_sig",
                    "z"],
           "rows": REC["rows"], "cuts": REC["cuts"], "total_steps": res["total_steps"], "lp_sum": res["lp_sum"],
           "seconds": round(time.time() - t0)}
    path.write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8")
    print(f"diag {seed}: match {match}, cuts chosen {sum(c['event'] == 'chosen' for c in REC['cuts'])}, confirmed "
          f"{sum(c['event'] == 'confirmed' for c in REC['cuts'])}, {out['seconds']} s", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, nargs="+", required=True)
    for s in ap.parse_args().seeds:
        run(s)
