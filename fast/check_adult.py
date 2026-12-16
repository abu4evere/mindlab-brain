"""Step 6 checks: the C++ adult phase (adult.cpp) against V2-28's Python (python check_adult.py [STEPS]).
Settings: V2-28b's (H = 50, D = 14 / 42, adult lands 87,000,000); each rule NOW, MEM, SHUF.
1 world + reflexes, step by step: a V2-28b childhood brain (seed 1) lives whole lives in V2-28's Python world (no
  lessons); on most steps next to a full poison cell it steps on (to get bites and sicknesses). The C++ world takes the
  same actions. Every step compares the reflex's choice, curiosity and meal, the body (t, E, F, place, death), bites,
  sicknesses, the whole meaning table and the 6-channel map. The SHUF streams run side by side.
2 test lives: v228.test_life (Python) against the C++ test life, normal, both-safe copy and home world, every field.
3 whole training: v228.adult (Python, the C++ planner) against c228.adult_c (the C++ life) for STEPS steps (default
  10,000): the same lives and bites, the brain's numbers.
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
MIND = HERE.parent
sys.path.insert(0, str(MIND / "brain_v2" / "V228b"))
sys.path.insert(0, str(HERE / "S6"))
import v228b  # noqa: E402,F401  (V2-28b's settings on v228)
import v228  # noqa: E402
from v228 import W, R3, w3m, w3p, home_brain, host  # noqa: E402
import adultcore  # noqa: E402
import c228  # noqa: E402

RES, LOG = [], []
FIELDS = ("survived", "t", "bites_p", "bites_s", "meals", "sick", "poison_per_1000", "safe_per_1000",
          "meals_per_1000", "sick_per_1000", "hurt_poison", "hurt_safe", "passup_opp", "passup")


def check(name, ok, info=""):
    RES.append(bool(ok))
    LOG.append(("PASS " if ok else "FAIL ") + name + (f"  ({info})" if info else ""))
    print(LOG[-1], flush=True)


def world_lockstep(arm, lands):
    net = home_brain(1)
    v228.configure(arm, 1, bumps=False)
    py_shuf = v228.SHUF_RNG["r"]
    c_shuf = np.random.default_rng([v228.SEED0, 1, 11])
    rng, wr = np.random.default_rng([1, 99]), np.random.default_rng([1, 98])
    A = adultcore.Adult(net, v228.RULE["kind"], v228.SICK["D"], v228.SICK["H"], np.random.default_rng(0), c_shuf, 0,
                        False)
    steps = refl_bad = body_bad = cur_bad = tab_bad = 0
    obs_worst, bites, sick = 0.0, 0, 0
    for ls in lands:
        pw = W.World(W.make_land(ls), R3.regrowth())
        A.start(pw, sick_on=True)
        rfx = w3m.Reflex()
        while not pw.done():
            m = pw.obs_map()
            obs_worst = max(obs_worst, float(np.abs(m - A.obs()).max()))
            a_net = net.act(m, R3.levels(pw, "D3"), pw.pos, rng)[0]
            x, y = pw.pos
            to_p = [d for d, (dx, dy) in enumerate(W.MOVES[:4])
                    if (x + dx, y + dy) in pw.poison_cells and pw.food_full((x + dx, y + dy))]
            if to_p and pw.E < W.EMAX and wr.random() < 0.8:
                a_net = to_p[0]
            a_c = A.reflex(a_net)
            a = rfx.act(pw, a_net)
            refl_bad += a != a_c
            cur, ate = pw.step(a)
            cur_c, ate_c = A.step(a)
            cur_bad += abs(cur - cur_c) > 1e-12 or ate != ate_c
            info = A.get()
            py = (pw.t, pw.E, pw.F, pw.pos[1] * 15 + pw.pos[0], float(pw.dead), pw.bites_p, pw.bites_s, pw.sick_n)
            body_bad += any(abs(float(u) - float(v)) > 0 for u, v in zip(py, info[[2, 3, 4, 5, 6, 7, 8, 9]]))
            pos, neg = A.table()
            tab_bad += not (np.array_equal(pos, pw.mod.pos) and np.array_equal(neg, pw.mod.neg))
            steps += 1
        bites += pw.bites_p
        sick += pw.sick_n
    m = pw.obs_map()
    obs_worst = max(obs_worst, float(np.abs(m - A.obs()).max()))
    shuf_same = py_shuf.bit_generator.state == c_shuf.bit_generator.state
    check(f"1 {arm}: world, reflexes, table and map step by step", refl_bad == 0 and body_bad == 0 and cur_bad == 0
          and tab_bad == 0 and obs_worst <= 1e-12 and shuf_same and bites > 0 and sick > 0,
          f"{steps} steps, {len(lands)} lives, {bites} poison bites, {sick} sicknesses; reflex {refl_bad}, body "
          f"{body_bad}, curiosity/meal {cur_bad}, table {tab_bad}, map max diff {obs_worst:.1e}, SHUF stream "
          f"{'same' if shuf_same else 'DIFFERENT'}")


def tests_same(arm, lands):
    net = home_brain(2)
    worst, bad, n = 0.0, 0, 0
    for mode in ("normal", "safe", "home"):
        v228.configure(arm, 2, bumps=False)
        v228.SICK.update(on=mode != "safe", new=mode != "home")
        py = [v228.test_life(net, ls, safe_mode=mode == "safe") for ls in lands]
        v228.SICK.update(on=True, new=True)
        v228.configure(arm, 2, bumps=False)
        A = adultcore.Adult(net, v228.RULE["kind"], v228.SICK["D"], v228.SICK["H"], np.random.default_rng(0),
                            v228.SHUF_RNG["r"], 0, False)
        v228.SICK.update(on=mode != "safe", new=mode != "home")
        cc = c228.test_lives(A, lands, safe_mode=mode == "safe", sick_on=mode != "safe")
        v228.SICK.update(on=True, new=True)
        for p, c in zip(py, cc):
            for k in FIELDS:
                d = abs(float(p[k]) - float(c[k]))
                worst = max(worst, d)
                bad += d > 0
                n += 1
    check(f"2 {arm}: test lives (normal, both-safe, home), every field", bad == 0,
          f"{len(lands)} lands x 3, {n} values, worst difference {worst:.1e}")


def training_same(arm, steps):
    tmp = Path(tempfile.mkdtemp(prefix="chk_adult_"))
    py = v228.adult(arm, 3, steps=steps, out=tmp / "py")
    w3p.LEARN.update(on=False, net=None, rows=[], ys=[])
    cc = c228.adult_c(arm, 3, steps=steps, out=tmp / "c")
    lp = json.loads((tmp / "py" / f"trainlog_{arm}_3.json").read_text())
    lc = json.loads((tmp / "c" / f"trainlog_{arm}_3.json").read_text())
    worst = max(float(np.abs(py.p[k] - cc.p[k]).max()) for k in py.p)
    same_lives = lp["lives"] == lc["lives"] and lp["log"][-1]["bites_p"] == lc["log"][-1]["bites_p"] and \
        lp["log"][-1]["bites_s"] == lc["log"][-1]["bites_s"]
    check(f"3 {arm}: {steps:,} adult steps, Python vs C++", same_lives and worst < 1e-9,
          f"lives {lp['lives']} / {lc['lives']}, poison bites {lp['log'][-1]['bites_p']} / {lc['log'][-1]['bites_p']}, "
          f"safe bites {lp['log'][-1]['bites_s']} / {lc['log'][-1]['bites_s']}, brain max diff {worst:.1e}, "
          f"seconds {lp['log'][-1]['seconds']} / {lc['log'][-1]['seconds']}")


if __name__ == "__main__":
    steps = int(sys.argv[1]) if len(sys.argv) > 1 else 10_000
    for arm in ("NOW-L", "MEM-L", "SHUF-L"):
        world_lockstep(arm, range(910001, 910004))
        tests_same(arm, range(910011, 910013))
        training_same(arm, steps)
    LOG.append(f"All: {'PASS' if all(RES) else 'FAIL'} ({sum(RES)}/{len(RES)}) on {host()}")
    print(LOG[-1])
    (HERE / f"check_adult_{host()}.log").write_text("\n".join(LOG) + "\n")
