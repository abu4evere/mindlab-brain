"""Where do the Python and C++ trainings part? (python diag_divergence.py ARM STEPS)
Runs v217.life_train (Python, C++ planner) and the C++ life side by side, life by life, from the same start, and after
every life compares the brain, the memory, the step count and the action stream's position. At the first life where
they differ it replays that life in both, step by step, recording each step's action probabilities, the reflex's
choice and the random draw, and prints the first step that differs and why.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
MIND = HERE.parent
sys.path.insert(0, str(MIND / "brain_v2" / "V223"))
import v223  # noqa: E402
from v223 import v215, v217, W, R3, w3p  # noqa: E402
import bobcore  # noqa: E402
import lifecore  # noqa: E402


def flat(net):
    return np.concatenate([net.p[k].reshape(-1) for k in lifecore.P_KEYS])


def main():
    arm, steps = sys.argv[1], int(sys.argv[2])
    seed = 1
    bobcore.install(v215.MoveVINA, v215.brain_mv.MoveVIN)
    v223.set_arm(arm)
    net_py, mem = v215.load_best(seed), v217.Mem(np.zeros(v223.n_inputs()), learn=True)
    net_c = v215.load_best(seed)
    v215.configure(seed, "W", bumps=True)
    w3p.LEARN.update(on=True, net=net_py, rows=[], ys=[], balanced=True, steps=0)
    learn = {"name": arm, "seed": seed, "total": 0, "steps": steps, "updates": 0, "onsetE": [], "hurts": True,
             "deaths": 0, "deaths_out": 0}
    rng_py = np.random.default_rng([v217.V217_SEED, seed, 7])
    rng_c = np.random.default_rng([v217.V217_SEED, seed, 7])
    tr = lifecore.Trainer(net_c, np.zeros(v223.n_inputs()), 0.0, v223.CFG["taus"], v223.CFG["scale"], rng_c, steps,
                          snaps=())
    v217.SNAPS = ()
    life = 0
    worst_prev = 0.0
    while learn["total"] < steps:
        life += 1
        ls = v215.TRAIN_LIVES + 1000 * seed + life
        w = v217.life_train(net_py, mem, ls, learn, rng_py)
        tr.start(W.World(W.make_land(ls), R3.regrowth()))
        tr.run()
        mw, info, _ = tr.get(net_c)
        wd = float(np.abs(flat(net_py) - flat(net_c)).max())
        md = float(np.abs(mem.w - mw).max())
        same_rng = rng_py.bit_generator.state == rng_c.bit_generator.state
        line = (f"life {life:4d} steps {learn['total']:7d}/{int(info[1]):7d} t {w.t:4d}/{int(info[6]):4d} "
                f"brain diff {wd:.1e} memory diff {md:.1e} rng {'same' if same_rng else 'DIFFERENT'}")
        if wd > max(1e-9, 100 * worst_prev) or not same_rng or learn["total"] != int(info[1]):
            print(line, flush=True)
        worst_prev = max(worst_prev, wd)
        if not same_rng or learn["total"] != int(info[1]) or wd > 1e-6:
            print("first parting at life", life, "(land", ls, ")", flush=True)
            break
        if life % 20 == 0:
            print(line, flush=True)


if __name__ == "__main__":
    main()
