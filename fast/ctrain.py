"""ctrain: V2-23's training (v223.train, i.e. V2-17's ANTIC2R life_train with an arm's trace bank) with the whole life
in C++ (lifecore). The same lands, calendars, colours and random streams as the Python; the same files out.
  python ctrain.py ARM SEED [STEPS]      -> brain_v2/V223/output/net_{ARM}_{SEED}.npz, trainlog (engine "c++")
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
MIND = HERE.parent
sys.path.insert(0, str(MIND / "brain_v2" / "V223"))
import v223  # noqa: E402
from v223 import v215, v217, W, R3, machine  # noqa: E402
import lifecore  # noqa: E402


def ctrain(arm, seed, steps=1_000_000, out=None, snap_dir=None):
    out = out or v223.OUT
    out.mkdir(parents=True, exist_ok=True)
    snap_dir = snap_dir or v217.OUT
    v223.set_arm(arm)
    taus, scale = v223.CFG["taus"], v223.CFG["scale"]
    net = v215.load_best(seed)
    p0 = {k: x.copy() for k, x in net.p.items()}
    v215.configure(seed, "W", bumps=True)                # the Python world is built only for its land and calendar
    rng = np.random.default_rng([v217.V217_SEED, seed, 7])
    tr = lifecore.Trainer(net, np.zeros(v223.n_inputs()), 0.0, taus, scale, rng, steps, snaps=v217.SNAPS)
    log, t0, next_log, life, total = [], time.time(), 100_000, 0, 0
    while total < steps:
        life += 1
        pw = W.World(W.make_land(v215.TRAIN_LIVES + 1000 * seed + life), R3.regrowth())
        tr.start(pw)
        while tr.run() == 1:                             # paused at a snapshot step: save it, then go on
            mw, info, _ = tr.get(net)
            snap_dir.mkdir(parents=True, exist_ok=True)
            np.savez(snap_dir / f"snap{int(info[1]) // 1000}k_{arm}_{seed}.npz", **net.p, mem_w=mw,
                     mem_vbar=np.array(info[0]))
        mw, info, onset = tr.get(net)
        total = int(info[1])
        if total >= next_log or total >= steps:
            row = {"step": total, "life": life, "updates": int(info[2]),
                   "onsetE_recent": float(np.mean(onset[-50:])) if len(onset) else None,
                   "deaths": int(info[3]), "mem_w": [float(x) for x in mw], "mem_vbar": float(info[0]),
                   "drift": float(np.sqrt(sum(((net.p[k] - p0[k]) ** 2).sum() for k in net.p))),
                   "seconds": round(time.time() - t0, 1)}
            log.append(row)
            print(json.dumps(row), flush=True)
            next_log += 100_000
    mw, info, onset = tr.get(net)
    np.savez(out / f"net_{arm}_{seed}.npz", **net.p, mem_w=mw, mem_vbar=np.array(info[0]),
             taus=np.asarray(taus), scale=np.array(scale))
    (out / f"trainlog_{arm}_{seed}.json").write_text(json.dumps({"log": log, "lives": life, "taus": list(taus),
                                                                 "machine": machine(), "engine": "c++"}))
    print("trained", arm, seed, flush=True)


if __name__ == "__main__":
    a = sys.argv
    ctrain(a[1], int(a[2]), int(a[3]) if len(a) > 3 else 1_000_000)
