"""CX3 checks before data.  .venv python checks_cx3.py  (scratch output, not study data)"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import crafter

HERE = Path(__file__).parent
import cx3  # noqa: E402
import cx2  # noqa: E402
import bridge as BR  # noqa: E402
import play as P  # noqa: E402
import brains3 as B3  # noqa: E402

RES = []


def check(name, ok, info=""):
    RES.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f"  ({info})" if info else ""), flush=True)


def one_life(code):
    out = subprocess.run([sys.executable, "-c", code], cwd=str(HERE), capture_output=True, text=True)
    return out.stdout.strip().splitlines()[-1]


def main():
    scr = HERE / "CX3" / "output_checks"
    shutil.rmtree(scr, ignore_errors=True)
    cx3.OUT = scr
    # 1. CX3's frozen path = CX2's code path (fresh processes; MBb copy 1 = CX2's mbb_seed1)
    a = one_life("import numpy as np, crafter, cx2, bridge as BR, play as P; net=BR.load('mbb_seed1.npz'); "
                 "r=P.life(crafter.Env(seed=1), cx2.LearnPlayer(net, np.random.default_rng(1), 'learn')); print(r['steps'], r['achievements'])")
    b = one_life("import numpy as np, crafter, cx2, cx3, play as P; net=cx3.brain('MBB',1); "
                 "r=P.life(crafter.Env(seed=1), cx2.LearnPlayer(net, np.random.default_rng(1), 'learn')); print(r['steps'], r['achievements'])")
    check("1 MBB copy 1 through CX3 = CX2's own code, life for life (fresh processes)", a == b, a)
    # 2. the learner: reward and segments
    net = cx3.brain("BEST", 1)
    L = cx3.Learner(net)
    m = np.zeros((5, BR.N, BR.N))
    L.decide(m, np.array([0.5, 0.0, 0.2]), 1, 0.0)
    L.decide(m, np.array([0.2, 0.0, 0.1]), 2, 0.0)
    r = L.seg["rews"][0]
    check("2a reward = 10 x (drive drop) + 0.05 x curiosity", abs(r - (10 * (0.25 - 0.04) + 0.05 * 0.2)) < 1e-12, r)
    p0 = {k: v.copy() for k, v in net.p.items()}
    L.end_life({"inventory": {"food": 9, "drink": 9, "energy": 9}}, dead=True)
    check("2b a death closes the segment with the drive at its maximum and updates the brain",
          L.updates == 1 and not all(np.array_equal(p0[k], net.p[k]) for k in p0))
    # 3. learning rate 0 -> the brain does not change; a short adapt run moves it; checkpoints written
    keep = B3.LR
    B3.LR = 0.0
    cx3.adapt(1, 3000)
    B3.LR = keep
    a0 = np.load(scr / "adapt_1_final.npz")
    best = cx3.brain("BEST", 1).p
    check("3a learning rate 0: the adapted brain equals BEST", all(np.array_equal(a0[k], best[k]) for k in best))
    cx3.adapt(1, 3000)
    with open(scr / "adapt_1.jsonl") as f:
        lives = [json.loads(x) for x in f]
    lg = json.loads((scr / "adapt_1_log.json").read_text())
    moved = not all(np.array_equal(np.load(scr / "adapt_1_final.npz")[k], best[k]) for k in best)
    check("3b a short adapt run learns (updates > 0, weights moved) and logs lives", lg["updates"] > 0 and moved and len(lives) > 0,
          f"{lg['updates']} updates, {len(lives)} lives")
    # 4. determinism of adapt
    cx3.adapt(1, 3000)
    lg2 = json.loads((scr / "adapt_1_log.json").read_text())
    with open(scr / "adapt_1.jsonl") as f:
        lives2 = [json.loads(x) for x in f]
    check("4 determinism: the same adapt run twice, identical lives", lives == lives2 and lg == lg2)
    # 5. eval runs on a checkpoint (2 lives)
    cx3.EVAL_SEEDS = range(300001, 300003)
    cx3.evaluate(1, 0)
    with open(scr / "eval_1_0.jsonl") as f:
        ev = [json.loads(x) for x in f]
    check("5 eval of checkpoint 0 writes lives", len(ev) == 2)
    shutil.rmtree(scr, ignore_errors=True)
    print(f"All: {'PASS' if all(RES) else 'FAIL'} ({sum(RES)}/{len(RES)})")


if __name__ == "__main__":
    main()
