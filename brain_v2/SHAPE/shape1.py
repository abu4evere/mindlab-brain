"""SHAPE-1 (questions.md, SHAPE1-frozen): childhoods, tests and the pilot on the C++ graph engine (fast/graph.cpp).

  python shape1.py pilot KIND          ORACLE, RANDOM and the parent script on the 50 pilot lands -> output/pilot/KIND.json
  python shape1.py choose              the pilot's rules -> output/pilot/choice.json
  python shape1.py scripts KIND        ORACLE and RANDOM on the 50 test lands -> output/test/scripts_KIND.json
  python shape1.py job ARM KIND SEED   the childhood (4M steps, BEST's recipe) and the tests in all six worlds
Arms: G (graph-Bob, 30 rounds), NP (NO-PLAN, 0 rounds). The kept copy CS is w3k.life_hook's (BEST's): from the
fade + 200k on, the copy whose lives ended in the last 200k steps lived longest on average.
"""
from __future__ import annotations

import json
import socket
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
MIND = HERE.parents[1]
sys.path.insert(0, str(MIND / "fast"))
sys.path.insert(0, str(MIND / "brain_v2" / "V28"))
sys.path.insert(0, str(HERE))
import numpy as np  # noqa: E402
import lands  # noqa: E402
import graphcore as gc  # noqa: E402
import v28  # noqa: E402
from v28 import w3k  # noqa: E402
from w3r import w3o, code_of  # noqa: E402

OUT = HERE / "output"
R = w3k.R3.regrowth()
STEPS, FADE = 4_000_000, 2_400_000
ARMS = {"G": 30, "NP": 0}
MODES = ("oracle", "random", "parent")


def host():
    try:
        return socket.gethostname()
    except OSError:
        import os
        return os.environ.get("COMPUTERNAME", "?")


def codes(seed):
    return [code_of(r) for r in w3o.codes_for(seed)]


def lives(tr, kind, land_seeds, mode):
    out = []
    for ls in land_seeds:
        land = lands.make_land(kind, ls)
        tr.start(land, codes(ls), R)
        tr.set_rng(np.random.default_rng(ls))
        out.append({"land": ls, **tr.test_life(mode)})
    return out


def pilot(kind):
    d = OUT / "pilot"
    d.mkdir(parents=True, exist_ok=True)
    tr = gc.Trainer(gc.init_params(1), K=30)
    res = {m: lives(tr, kind, lands.PILOT_LANDS, m) for m in MODES}
    t0, n = time.time(), 0                         # throughput: a 20,000-step childhood piece
    tb = gc.Trainer(gc.init_params(1), K=30, steps=20_000, fade=FADE, bumps=True, rng=np.random.default_rng(1),
                    rrng=np.random.default_rng(2))
    total, life = 0, 0
    while total < 20_000:
        life += 1
        land = lands.make_land(kind, lands.train_land(999, life))
        tb.start(land, codes(land["seed"]), R)
        tb.run_child()
        total = int(tb.get()[1][0])
    sps = 20_000 / (time.time() - t0)
    summary = {m: float(np.mean([x["survived"] for x in res[m]])) for m in MODES}
    (d / f"{kind}.json").write_text(json.dumps({"kind": kind, "survival": summary, "steps_per_second": sps,
                                                "lives": res, "machine": host()}))
    print(kind, summary, f"{sps:.0f} steps/s", flush=True)


def choose():
    rows = {k: json.loads((OUT / "pilot" / f"{k}.json").read_text()) for k in lands.KINDS}
    out = {}
    for k, r in rows.items():
        s = r["survival"]
        out[k] = {"oracle": s["oracle"], "random": s["random"], "parent": s["parent"],
                  "meaningful": s["oracle"] - s["random"] >= 0.15, "parent_ok": s["parent"] >= 0.5,
                  "steps_per_second": r["steps_per_second"]}
    jobs = 16 * 4 + 8 * 2 + 8 * 2
    sps = min(v["steps_per_second"] for v in out.values())
    out["_throughput"] = {"childhoods": jobs, "core_hours_at_slowest": jobs * STEPS / sps / 3600}
    (OUT / "pilot" / "choice.json").write_text(json.dumps(out, indent=1))
    for k, v in out.items():
        print(k, v)


def scripts(kind):
    d = OUT / "test"
    d.mkdir(parents=True, exist_ok=True)
    tr = gc.Trainer(gc.init_params(1), K=30)
    res = {m: lives(tr, kind, lands.TEST_LANDS, m) for m in ("oracle", "random")}
    (d / f"scripts_{kind}.json").write_text(json.dumps({"kind": kind, "lives": res, "machine": host()}))


def childhood(arm, kind, seed):
    d = OUT / "brains"
    d.mkdir(parents=True, exist_ok=True)
    path = d / f"{arm}_{kind}_{seed}.npz"
    if path.exists():
        return
    ki = lands.KINDS.index(kind)
    rng = np.random.default_rng([lands.SHAPE_SEED, ki, seed, 7])
    rrng = np.random.default_rng([lands.SHAPE_SEED, ki, seed, 21])
    tr = gc.Trainer(gc.init_params(10_000 + seed), K=ARMS[arm], steps=STEPS, fade=FADE, bumps=True, rng=rng, rrng=rrng)
    w3k.CFG.update(fade=FADE, steps=STEPS, cy_step=None)
    state, life, total, t0, log = {}, 0, 0, time.time(), []
    while total < STEPS:
        life += 1
        land = lands.make_land(kind, lands.train_land(seed, life))
        tr.start(land, codes(land["seed"]), R)
        tr.run_child()
        p, info = tr.get()
        total, t = int(info[0]), int(info[2])
        w3k.life_hook(type("N", (), {"p": {"x": p}})(), state, total, t)
        if life % 100 == 0 or total >= STEPS:
            log.append({"step": total, "life": life, "t": t, "updates": int(info[1]), "copy": int(info[7]),
                        "y": int(info[8]), "replay": int(info[9]), "seconds": round(time.time() - t0)})
            print(json.dumps(log[-1]), flush=True)
    cs = state.get("cs_p", {"x": p})["x"]
    np.savez(path, final=p, cs=cs)
    (d / f"{arm}_{kind}_{seed}.json").write_text(json.dumps({"log": log, "lives": life, "cs_step": state.get("cs_step"),
                                                            "cs_best": state.get("cs_best"), "machine": host(),
                                                            "engine": "C++ (fast/graph.cpp)"}))


def test(arm, kind, seed):
    d = OUT / "test"
    d.mkdir(parents=True, exist_ok=True)
    path = d / f"{arm}_{kind}_{seed}.json"
    if path.exists():
        return
    with np.load(OUT / "brains" / f"{arm}_{kind}_{seed}.npz") as z:
        p = z["cs"].copy()
    tr = gc.Trainer(p, K=ARMS[arm])
    res = {t: lives(tr, t, lands.TEST_LANDS, "brain") for t in lands.KINDS}
    path.write_text(json.dumps({"arm": arm, "kind": kind, "seed": seed, "lives": res, "machine": host()}))


def job(arm, kind, seed):
    childhood(arm, kind, seed)
    test(arm, kind, seed)
    print("job done", arm, kind, seed, flush=True)


if __name__ == "__main__":
    a = sys.argv
    {"pilot": lambda: pilot(a[2]), "choose": choose, "scripts": lambda: scripts(a[2]),
     "job": lambda: job(a[2], a[3], int(a[4]))}[a[1]]()
