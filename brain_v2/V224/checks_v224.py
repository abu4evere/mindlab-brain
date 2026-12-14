"""V2-24 checks before data (python checks_v224.py).
1 the agent's world (C++, through Env) = the Python world, step by step, in home, W, U and AO: the map, the body
  levels, the reflex's choice, the step's curiosity and meal, energy, tiredness, place and death
2 the agent's memory (Mem, for GRU-MEM-HURTS) = V2-17's (v217.Mem with v217.features), step by step, learning on
3 the hidden state is carried across segments: each update starts from the state the agent acted with
4 a tiny job end to end: pilot-sized home, a season run from it, and every test condition write their files
5 PPO-LSTM (secondary): learns and is tested
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
import v224  # noqa: E402
from v224 import v215, v217, W  # noqa: E402,F401
from v217 import w3m as w3m_ref  # noqa: E402  (W3m's reflex as W3n's Body: sleep and hunger)
import torch  # noqa: E402

RES = []


def check(name, ok, info=""):
    RES.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f"  ({info})" if info else ""), flush=True)


def lockstep(world, lands, seed=1):
    env = v224.Env()
    rng = np.random.default_rng(5)
    steps = bad = 0
    worst = 0.0
    for ls in lands:
        pw = env.start(ls, world, seed)          # the Python world built for the same land and calendar
        rfx = w3m_ref.Reflex()
        while not env.done():
            worst = max(worst, float(np.abs(env.tr.obs() - pw.obs_map()).max()))   # the world's own map (float64)
            py_b = np.array([*pw.deficits(), pw.curiosity_level(), pw.season(),
                             max(0.0, pw.E - 150.0) / 50.0])
            worst = max(worst, float(np.abs(env.body()[[0, 1, 2, 3, 4]] - py_b).max()))
            a_net = int(rng.integers(5)) if rng.random() < 0.3 else 4 if rng.random() < 0.2 else int(rng.integers(4))
            a_py = rfx.act(pw, a_net)
            cur_py, ate_py = pw.step(a_py)
            a_c, cur_c, ate_c = env.step(a_net)
            same = (a_py == a_c and abs(cur_py - cur_c) < 1e-12 and ate_py == ate_c and pw.t == env.t()
                    and abs(pw.E - env.E()) < 1e-12 and pw.pos[1] * 15 + pw.pos[0] == int(env.state[3])
                    and pw.dead == env.dead())
            bad += not same
            steps += 1
    return steps, bad, worst


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    # 1
    tot = [0, 0, 0.0]
    for world, start in (("home", 990101), ("W", 990201), ("U", 990301), ("AO", 990401)):
        s, b, wv = lockstep(world, range(start, start + 3))
        tot[0] += s
        tot[1] += b
        tot[2] = max(tot[2], wv)
    check("1 the agent's world = the Python world step by step (home, W, U, AO; 12 lives; random actions; the network then reads the map as float32)",
          tot[1] == 0 and tot[2] < 1e-12, f"{tot[0]} steps, {tot[1]} differ, largest map/level difference {tot[2]:.1e}")
    # 2 the memory, on the Python world and on the Env in lockstep
    env = v224.Env()
    v217.features = v217.features                         # V2-17's own features (one trace, time constant 100)
    ref, mine = v217.Mem(learn=True), v224.Mem(learn=True)
    rng = np.random.default_rng(9)
    worst, steps = 0.0, 0
    for ls in range(990501, 990504):
        pw = env.start(ls, "W", 1)
        mine.start_life()
        rfx = w3m_ref.Reflex()
        while not env.done():
            s1, e1 = ref.observe(pw)
            s2, e2 = mine.observe(env)
            worst = max(worst, abs(s1 - s2), abs(e1 - e2), float(np.abs(ref.w - mine.w).max()))
            a_net = int(rng.integers(5))
            pw.step(rfx.act(pw, a_net))
            env.step(a_net)
            steps += 1
        ref.end_life(pw.dead)
        mine.end_life(env.dead())
    check("2 GRU-MEM's memory = V2-17's memory step by step (felt hunger and weights, learning on, 3 lives)",
          worst < 1e-9, f"{steps} steps, largest difference {worst:.1e}")
    # 3 the hidden state carried across segments
    torch.manual_seed(0)
    net = v224.Agent()
    tr = v224.A2C(net, 0.97, 1e-3, 0.01, seed=0)
    events = []
    orig_update, orig_act = tr.update, tr.act

    def act(m, lv, h):
        events.append(("act", h.clone()))
        return orig_act(m, lv, h)

    def update(seg, h0, G):
        events.append(("upd", h0.clone()))
        return orig_update(seg, h0, G)
    tr.act, tr.update = act, update
    life = 0
    while tr.total < 1500:
        life += 1
        tr.life(env, v224.HOME_LANDS + 7 + life, "home", 1, 1500)
    # each update starts from the state the agent acted from at the first step of its segment (zeros at birth)
    ok, n_upd, first_act = True, 0, None
    for kind, h in events:
        if kind == "act" and first_act is None:
            first_act = h
        elif kind == "upd":
            ok = ok and first_act is not None and torch.equal(h, first_act)
            n_upd += 1
            first_act = None
    births_zero = all(torch.equal(h, torch.zeros(1, 64)) for k, h in events[:1])
    check("3 the hidden state is carried across segments (each update starts where the agent's acting state was)",
          ok and births_zero and n_upd >= 10, f"{n_upd} segments over {life} lives")
    # 4 a tiny job end to end
    tmp = HERE / "output_checks"
    shutil.rmtree(tmp, ignore_errors=True)
    keep = v224.OUT
    v224.OUT = tmp
    (tmp / "pilot").mkdir(parents=True)
    (tmp / "pilot" / "choice.json").write_text(json.dumps({"lr": 1e-3, "ent": 0.01}))
    v224.FRESH = range(910001, 910003)
    torch.manual_seed(1)
    net = v224.Agent()
    a2c = v224.A2C(net, 0.97, 1e-3, 0.01, seed=1)
    a2c.life(env, v224.HOME_LANDS + 3, "home", 1, 2000)
    v224.save(tmp / "home_0.97_1.pt", net, {"log": [], "gamma": 0.97, "opt": a2c.opt.state_dict()})
    orig_lands = v215.TEST_W, v215.TEST_U
    v215.TEST_W, v215.TEST_U = range(996001, 996002), range(995001, 995002)
    try:
        import types
        # season 1M is too long for a check: run the season loop's pieces at 3,000 steps
        gamma, world, with_mem = v224.ARMS["GRU-MEM-HURTS"]
        mem = v224.Mem(learn=True)
        t2 = v224.A2C(net, gamma, 1e-3, 0.01, mem=mem, hurts=True, seed=5)
        t2.life(env, v215.TRAIN_LIVES + 1001, world, 1, 3000)
        v224.save(tmp / "GRU-MEM-HURTS_1_1M.pt", net, {"log": [], "mem_w": mem.w, "mem_vbar": mem.vbar})
        for brain, conds in (("GRU-HOME-0.97", ("W", "U", "AO", "WO")), ("GRU-MEM-HURTS@1M", ("W", "AO", "WO"))):
            for c in conds:
                v224.test(brain, 1, c)
        files = sorted(p.name for p in (tmp / "test").glob("*.jsonl"))
        rows = [json.loads(x) for p in (tmp / "test").glob("*.jsonl") for x in p.read_text().splitlines()]
        ok = len(files) == 7 and all("onsetE" in r and "meals_in" in r for r in rows) and mem.w.any()
        check("4 a tiny job end to end: home, a GRU-MEM season, all 7 test files written; the memory learned",
              ok, f"{len(files)} files, {len(rows)} rows, memory weights moved {bool(mem.w.any())}")
        # 5 PPO-LSTM: a short home phase and a test life, from its own home checkpoint
        torch.manual_seed(3)
        pnet = v224.Agent("lstm")
        pp = v224.PPO(pnet, 0.995, 0.01, seed=3)
        pp.life(env, v224.HOME_LANDS + 11, "home", 1, 600)
        v224.save(tmp / "ppo_home_0.995_1.pt", pnet, {"log": [], "opt": pp.opt.state_dict()})
        v224.test("PPO-HOME", 1, "W")
        r = [json.loads(x) for x in (tmp / "test" / "W_PPO-HOME_1.jsonl").read_text().splitlines()]
        check("5 PPO-LSTM: learns (rollouts of 256, 4 chunks) and its brain is tested", pp.updates >= 2 and len(r) == 1,
              f"{pp.updates} updates, {pp.total} steps, {len(r)} test row")
    finally:
        v215.TEST_W, v215.TEST_U = orig_lands
        v224.OUT = keep
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"All: {'PASS' if all(RES) else 'FAIL'} ({sum(RES)}/{len(RES)})")


if __name__ == "__main__":
    main()
