"""V2-23: a faster sense of tomorrow (questions.md, V223-frozen).

V2-17's hunger memory (ANTIC2R: felt and hurts; TD(0), discount 0.995, felt above a running baseline) with the slow
traces of the body read at several speeds:
  ONE    one trace of each body level at time constant 100 (V2-17's memory exactly), retrained here
  MULTI  traces at 25, 100 and 400 (each trace scaled by 1/sqrt(3))
  SLOW   traces at 100, 400 and 1600 (each trace scaled by 1/sqrt(3))
Training: V2-17's life_train in world W (200-step warning), 1M steps. Tests: V2-20's code (W, SHORT, SHORT-AO, SHORT-WO).
  python v223.py train ARM SEED [STEPS]       -> output/net_{ARM}_{SEED}.npz (brain, mem_w, mem_vbar), trainlog
  python v223.py test ARM SEED COND [CLAMP]   -> output/test/{COND}_{ARM}{-CLAMP}_{SEED}.jsonl
  python v223.py job ARM SEED                 -> train, then every test (and MULTI's clamps)
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
MIND = HERE.parents[1]
sys.path.insert(0, str(MIND / "brain_v2" / "V220"))
import v220  # noqa: E402  (V2-20's conditions and test life; it imports V2-17 and V2-15)
import numpy as np  # noqa: E402
from v220 import v217, v215, W, R3, machine  # noqa: E402
from v217 import w3p, brain_mv  # noqa: E402

OUT = HERE / "output"
TAUS = {"ONE": (100.0,), "MULTI": (25.0, 100.0, 400.0), "SLOW": (100.0, 400.0, 1600.0)}
CFG = {"taus": (100.0,), "scale": 1.0, "swap": False}
LANDS = {"W": v215.TEST_W, "SHORT": v220.LANDS["SHORT"], "SHORT-AO": v220.LANDS["SHORT-AO"],
         "SHORT-WO": v220.LANDS["SHORT-WO"]}
CONDS = ("W", "SHORT", "SHORT-AO", "SHORT-WO")
CLAMPS = {"MULTI": ("25", "100", "400", "swap"), "SLOW": ("1600",)}   # zero a speed's weights; swap: the 25 trace := the 100
CLAMP_CONDS = ("SHORT", "SHORT-AO")
_orig_features = v217.features


def set_arm(arm):
    taus = TAUS[arm]
    CFG["taus"] = taus
    CFG["scale"] = 1.0 if len(taus) == 1 else 1.0 / np.sqrt(len(taus))
    CFG["swap"] = False
    v217.features = features


def n_inputs():
    return 1 + 5 + 5 * len(CFG["taus"])


def features(w, peek=False):
    """x = (1, body now, traces of the body at each time constant, each scaled). ONE = V2-17's features exactly."""
    b = v217.body(w)
    taus = np.asarray(CFG["taus"], float)[:, None]
    tr, t_tr = getattr(w, "_trm", None), getattr(w, "_trm_t", None)
    if tr is None:
        tr = np.tile(b, (len(taus), 1))
    elif t_tr != w.t:
        tr = tr + (b - tr) / taus
    if not peek:
        w._trm, w._trm_t = tr, w.t
    use = tr
    if CFG["swap"]:                                          # the frozen swap clamp: the fastest trace reads the 100 one
        use = tr.copy()
        use[0] = tr[list(CFG["taus"]).index(100.0)]
    return np.concatenate([[1.0], b, (CFG["scale"] * use).ravel()])


def train(arm, seed, steps=1_000_000, out=None):
    """V2-17's train() for ANTIC2R (world W, hurts), with this arm's memory inputs."""
    out = out or OUT
    out.mkdir(parents=True, exist_ok=True)
    set_arm(arm)
    net, mem = v215.load_best(seed), v217.Mem(np.zeros(n_inputs()), learn=True)
    p0 = {k: x.copy() for k, x in net.p.items()}
    v215.configure(seed, "W", bumps=True)
    w3p.LEARN.update(on=True, net=net, rows=[], ys=[], balanced=True, steps=0)
    learn = {"name": arm, "seed": seed, "total": 0, "steps": steps, "updates": 0, "onsetE": [], "hurts": True,
             "deaths": 0, "deaths_out": 0}
    rng = np.random.default_rng([v217.V217_SEED, seed, 7])
    log, t0, next_log, life = [], time.time(), 100_000, 0
    try:
        while learn["total"] < steps:
            life += 1
            v217.life_train(net, mem, v215.TRAIN_LIVES + 1000 * seed + life, learn, rng)
            if learn["total"] >= next_log or learn["total"] >= steps:
                row = {"step": learn["total"], "life": life, "updates": learn["updates"],
                       "onsetE_recent": float(np.mean(learn["onsetE"][-50:])) if learn["onsetE"] else None,
                       "deaths": learn["deaths"], "mem_w": [float(x) for x in mem.w], "mem_vbar": mem.vbar,
                       "drift": float(np.sqrt(sum(((net.p[k] - p0[k]) ** 2).sum() for k in net.p))),
                       "seconds": round(time.time() - t0, 1)}
                log.append(row)
                print(json.dumps(row), flush=True)
                next_log += 100_000
    finally:
        w3p.LEARN.update(on=False, net=None, rows=[], ys=[])
    np.savez(out / f"net_{arm}_{seed}.npz", **net.p, mem_w=mem.w, mem_vbar=np.array(mem.vbar),
             taus=np.asarray(CFG["taus"]), scale=np.array(CFG["scale"]))
    (out / f"trainlog_{arm}_{seed}.json").write_text(json.dumps({"log": log, "lives": life, "taus": list(CFG["taus"]),
                                                                 "machine": machine()}))
    print("trained", arm, seed, flush=True)


def load(arm, seed, out=None, clamp=None):
    out = out or OUT
    set_arm(arm)
    net = v215.load_best(seed)
    with np.load(out / f"net_{arm}_{seed}.npz") as z:
        for k in net.p:
            net.p[k] = z[k].copy()
        w = z["mem_w"].copy()
        vbar = float(z["mem_vbar"])
    if clamp == "swap":
        CFG["swap"] = True
    elif clamp is not None:                                 # remove one trace speed's contribution (frozen clamp)
        i = CFG["taus"].index(float(clamp))
        w[6 + 5 * i: 6 + 5 * (i + 1)] = 0.0
    return net, v217.Mem(w, vbar)


def test(arm, seed, cond, clamp=None, out=None, lands=None):
    out = out or OUT
    v220.set_condition("W" if cond == "W" else cond)
    probe = cond.split("-")[1] if "-" in cond else None
    v215.configure(seed, "W", probe=probe)
    net, mem = load(arm, seed, out, clamp)
    d = out / "test"
    d.mkdir(parents=True, exist_ok=True)
    tag = arm if clamp is None else (f"{arm}-swap" if clamp == "swap" else f"{arm}-no{clamp}")
    path = d / f"{cond}_{tag}_{seed}.jsonl"
    done = set()
    if path.exists():
        done = {json.loads(x)["land"] for x in path.read_text().splitlines() if x.strip()}
    with open(path, "a") as f:
        for ls in (lands or LANDS[cond]):
            if ls in done:
                continue
            m = v220.life(net, mem, False, ls)
            m.update({"land": ls, "arm": tag, "seed": seed, "cond": cond, "machine": machine()["node"]})
            f.write(json.dumps(m) + "\n")
            f.flush()
    v220.set_condition("W")
    print("test", cond, tag, seed, flush=True)


def job(arm, seed):
    if not (OUT / f"net_{arm}_{seed}.npz").exists():
        train(arm, seed)
    for cond in CONDS:
        test(arm, seed, cond)
    for c in CLAMPS.get(arm, ()):
        for cond in CLAMP_CONDS:
            test(arm, seed, cond, clamp=c)


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "train":
        train(a[2], int(a[3]), int(a[4]) if len(a) > 4 else 1_000_000)
    elif a[1] == "test":
        test(a[2], int(a[3]), a[4], a[5] if len(a) > 5 else None)
    elif a[1] == "job":
        job(a[2], int(a[3]))
