"""V2-14 (questions.md, V214-frozen): continue V2-9's FREE nets for 2M more steps in H, V2-9's loop unchanged.
  python v214.py job SEED   -> output/net_C2M_{seed}.npz (2M total), net_C3M_{seed}.npz (3M total), H tests, home battery
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "V29"))
import v29  # noqa: E402
import numpy as np  # noqa: E402
from v29 import W, w3p, B, R3  # noqa: E402

OUT = HERE / "output"
V29_OUT = v29.OUT
BASE = 81_000_000
STEP = 1_000_000


def load_free(seed):
    net = v29.load_best(seed)
    with np.load(V29_OUT / f"net_FREE_{seed}.npz") as z:
        for k in net.p:
            net.p[k] = z[k].copy()
    return net


def train(seed):
    OUT.mkdir(exist_ok=True)
    net = load_free(seed)
    v29.configure(seed, "H", bumps=True)
    w3p.LEARN.update(on=True, net=net, rows=[], ys=[], balanced=True, steps=0)
    v29.OUT = OUT
    rng = np.random.default_rng([20261210, seed, 7])
    life, t0, log = 0, time.time(), []
    try:
        for stage, name in ((1, "C2M"), (2, "C3M")):
            learn = {"name": f"{name}_{seed}", "total": 0, "steps": STEP, "updates": 0, "lr0": B.LR,
                     "gate": v29.Gate("FREE", seed)}
            while learn["total"] < STEP:
                life += 1
                v29.life_train(net, seed, BASE + 1000 * seed + life, learn, rng)
            np.savez(OUT / f"net_{name}_{seed}.npz", **net.p)
            log.append({"stage": name, "lives": life, "updates": learn["updates"], "seconds": round(time.time() - t0)})
            print(json.dumps(log[-1]), flush=True)
    finally:
        w3p.LEARN.update(on=False, net=None, rows=[], ys=[])
    (OUT / f"trainlog_{seed}.json").write_text(json.dumps({"log": log, "machine": v29.machine()}))


def job(seed):
    v29.OUT = OUT
    if not (OUT / f"net_C3M_{seed}.npz").exists():
        train(seed)
    v29.OUT = OUT
    for name in ("C2M", "C3M"):
        v29.test_h(name, seed)
    v29.battery("C3M", seed)
    print("job done", seed, flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "job":
        job(int(sys.argv[2]))
