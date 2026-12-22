"""Curiosity v1.2 pilot (round 1: calibrate the split threshold on separate SHAM seeds before freezing).

Seeds 300..303 (used by no check). For k in {2.0, 2.5, 3.0}: the merged brain with v1.2 situations (lp_split=True,
lp_split_k=k) lives 5 lives in REAL and in SHAM ButtonWorld (as the curiosity check builds them). Recorded per run:
splits, failed confirmations, situations at the end, total steps, curiosity summed. Rule written before running: the
frozen k is the smallest of the three for which SHAM averages at most 1 split per seed over 5 lives.

  python portable/studies/curiosity_v12/pilot_split_k.py --k 2.0 --arm real
"""
from __future__ import annotations

import argparse
import dataclasses
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from portable import checks  # noqa: E402
from portable.config import Config  # noqa: E402
from portable.worlds.buttons import ButtonWorld  # noqa: E402

OUT = Path(r"D:\mindlab\portable\output\curiosity_v12_pilot")
SEEDS = [300, 301, 302, 303]


def run(k: float, arm: str):
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for s in SEEDS:
        cfg = dataclasses.replace(Config(), lp_split=True, lp_split_k=k)
        agent = checks.Agent(cfg, np.random.default_rng(s))
        body = ButtonWorld()
        if arm == "sham":
            body = checks.sham_body(body, np.random.default_rng([s, checks._SHAM_TAG]))
        res = checks._run_curiosity_arm(agent, body, s, 5, None)
        lp = agent._bundles[agent._attached_id].lp
        rows.append({"seed": s, "splits": lp.n_splits, "failed": lp.n_failed, "situations": len(lp._leaves),
                     "steps": res["total_steps"], "lp_sum": res["lp_sum"], "buttons_tried": res["buttons_tried"]})
        print(json.dumps(rows[-1]), flush=True)
    (OUT / f"pilot_k{k}_{arm}.json").write_text(json.dumps({"k": k, "arm": arm, "rows": rows}), encoding="utf-8")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--k", type=float, required=True)
    ap.add_argument("--arm", choices=("real", "sham"), required=True)
    a = ap.parse_args()
    run(a.k, a.arm)
