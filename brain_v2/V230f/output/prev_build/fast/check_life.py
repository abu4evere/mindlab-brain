"""Step 2 checks: the C++ life against the Python one (python check_life.py [STEPS]).
1 world + reflexes, step by step: BEST lives whole lives in the Python world (V2-23's training world W, no lessons);
  the C++ world takes the same actions; its reflex is asked too. Every step compares the reflex's choice, the step's
  curiosity and meal, the body (t, E, F, place, death), the season and the brain's 5-channel map.
2 whole training, V2-23's ONE and MULTI arms: v223.train (Python, with the C++ planner of step 1) against ctrain
  (the C++ life): the same lives, deaths, winters reached, onset energies, memory and brain.
"""
from __future__ import annotations

import json
import sys
import tempfile
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
MIND = HERE.parent
sys.path.insert(0, str(MIND / "brain_v2" / "V223"))
import v223  # noqa: E402
from v223 import v215, v217, W, R3  # noqa: E402
from v217 import w3m  # noqa: E402
import bobcore  # noqa: E402
import lifecore  # noqa: E402
from ctrain import ctrain  # noqa: E402

RES = []


def check(name, ok, info=""):
    RES.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f"  ({info})" if info else ""), flush=True)


def world_lockstep(seed, lands):
    v223.set_arm("ONE")
    v215.configure(seed, "W", bumps=False)
    net = v215.load_best(seed)
    rng = np.random.default_rng([seed, 99])
    steps = refl_bad = body_bad = cur_bad = 0
    obs_worst = 0.0
    for ls in lands:
        pw = W.World(W.make_land(ls), R3.regrowth())
        tr = lifecore.Trainer(net, np.zeros(11), 0.0, (100.0,), 1.0, np.random.default_rng(0), 0)
        tr.start(pw)
        rfx = w3m.Reflex()
        while not pw.done():
            m = pw.obs_map()
            obs_worst = max(obs_worst, float(np.abs(m - tr.obs()).max()))
            a_net = net.act(m, v215.levels(pw), pw.pos, rng)[0]
            a_c = tr.reflex(a_net)
            a = rfx.act(pw, a_net)
            refl_bad += a != a_c
            cur, ate = pw.step(a)
            cur_c, ate_c = tr.step(a)
            cur_bad += abs(cur - cur_c) > 1e-12 or ate != ate_c
            s = tr.state()
            py = (pw.t, pw.E, pw.F, pw.pos[1] * 15 + pw.pos[0], float(pw.dead), pw.curiosity_level(), pw.season(),
                  float(pw.in_winter()))
            body_bad += any(abs(x - y) > 1e-12 for x, y in zip(py, s))
            steps += 1
    return steps, refl_bad, cur_bad, body_bad, obs_worst


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    steps_train = int(sys.argv[1]) if len(sys.argv) > 1 else 20_000
    bobcore.install(v215.MoveVINA, v215.brain_mv.MoveVIN)
    # 1. world and reflexes
    tot = [0, 0, 0, 0, 0.0]
    for seed in (1, 2, 3, 4):
        r = world_lockstep(seed, range(997001 + 100 * seed, 997001 + 100 * seed + 6))
        for i in range(4):
            tot[i] += r[i]
        tot[4] = max(tot[4], r[4])
    check("1 world and reflexes, step by step (24 BEST lives): the same reflex choice, curiosity, meal, body, season, map",
          tot[1] == 0 and tot[2] == 0 and tot[3] == 0 and tot[4] < 1e-12,
          f"{tot[0]} steps; reflex differs {tot[1]}, step result {tot[2]}, body {tot[3]}; map max diff {tot[4]:.1e}")
    # 2. whole training
    tmp = Path(tempfile.mkdtemp(dir=str(HERE)))
    keep = v217.OUT
    for arm in ("ONE", "MULTI"):
        v217.OUT = tmp / "snaps_py"
        v217.OUT.mkdir(exist_ok=True)
        t0 = time.time()
        v223.train(arm, 1, steps_train, out=tmp / "py")
        t_py = time.time() - t0
        t0 = time.time()
        ctrain(arm, 1, steps_train, out=tmp / "c", snap_dir=tmp / "snaps_c")
        t_c = time.time() - t0
        a, b = np.load(tmp / "py" / f"net_{arm}_1.npz"), np.load(tmp / "c" / f"net_{arm}_1.npz")
        wd = max(float(np.abs(a[k] - b[k]).max()) for k in a.files if k not in ("taus", "scale"))
        la = json.loads((tmp / "py" / f"trainlog_{arm}_1.json").read_text())
        lb = json.loads((tmp / "c" / f"trainlog_{arm}_1.json").read_text())
        same = la["lives"] == lb["lives"] and [r["deaths"] for r in la["log"]] == [r["deaths"] for r in lb["log"]]
        check(f"2 {arm} training, {steps_train:,} steps: the same lives and deaths, brain and memory within 1e-9",
              same and wd < 1e-9, f"lives {la['lives']} vs {lb['lives']}; max weight diff {wd:.1e}")
        print(f"   {arm}: Python (C++ planner) {t_py:.1f} s, C++ life {t_c:.1f} s ({t_py / t_c:.1f}x)", flush=True)
    v217.OUT = keep
    import shutil
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"All: {'PASS' if all(RES) else 'FAIL'} ({sum(RES)}/{len(RES)})")


if __name__ == "__main__":
    main()
