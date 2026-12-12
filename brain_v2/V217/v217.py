"""V2-17: hunger that remembers, fixed (questions.md, V217-frozen).

V2-16's memory with three fixes: death is the worst hunger (target s + 0.995 Vmax, Vmax = 200), the felt hunger on a
natural scale (h = clip((V - Vbar) / (Vmax - Vbar), 0, 1)), and a slow trace (time constant 100 steps) of every body level
in the memory's input (11 weights). Arms: ANTIC2 / ANTIC2-U (the brain reads s_eff = max(s, h); the drive is real) and
ANTIC2R / ANTIC2R-U (the drive is s_eff^2 + f^2 too). A gate first (memory alone, FROZEN BEST, seeds 1-4).
  python v217.py gate-train SEED WORLD          -> output/gate/mem_{WORLD}_{SEED}.npz (200k steps, read only)
  python v217.py gate-eval SEED                 -> output/gate/eval_{SEED}.json (G1, G3 on held-out pilot lives)
  python v217.py gate-behave SEED               -> output/gate/behave_{SEED}.json (G2: clamped h vs none, world AO)
  python v217.py train ARM SEED [STEPS]         -> output/net_{ARM}_{SEED}.npz (brain + mem_w, mem_vbar), snapshots, log
  python v217.py test ARM SEED WORLD [TAG]      -> output/test/{WORLD}_{ARM}_{SEED}{TAG}.jsonl
  python v217.py battery ARM SEED               -> output/tests/RMW_{ARM}_{SEED}.json
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
MIND = HERE.parents[1]
sys.path.insert(0, str(MIND / "brain_v2" / "V215"))
import v215  # noqa: E402  (V2-15's worlds, MoveVINA, life measures; V2-8's chain underneath)
import numpy as np  # noqa: E402
from v215 import W, R3, w3m, w3p, B, machine, brain_mv  # noqa: E402

OUT = HERE / "output"
V217_SEED = 20261212
ARMS = {"ANTIC2": ("W", False), "ANTIC2-U": ("U", False), "ANTIC2R": ("W", True), "ANTIC2R-U": ("U", True)}
G_SLOW, ETA, TAU_BAR, TAU_TR = 0.995, 0.01, 5000.0, 100.0
VMAX = 1.0 / (1.0 - G_SLOW)
SNAPS = (250_000, 500_000, 750_000)
LOG_EVERY = 100_000
GATE_STEPS, GATE_LIVES, CLAMP = 200_000, 82_000_000, 0.6
v215.SEASON["L"] = int(json.loads((MIND / "brain_v2" / "V215" / "L.json").read_text())["L"])


# ---------------------------------------------------------------- the memory
def body(w):
    s, f = w.deficits()
    a = w.season() if hasattr(w, "season") else 0.0
    e = max(0.0, w.E - W.E_SET) / (W.EMAX - W.E_SET)
    return np.array([s, f, w.curiosity_level(), a, e])


def features(w, peek=False):
    """x = (1, body now, slow traces). The traces live on the world (one life) and move once per step; peek=True gives
    this step's x without storing it (the same values the next stored call will produce)."""
    b = body(w)
    tr, t_tr = getattr(w, "_tr", None), getattr(w, "_tr_t", None)
    if tr is None:
        tr = b.copy()
    elif t_tr != w.t:
        tr = tr + (b - tr) / TAU_TR
    if not peek:
        w._tr, w._tr_t = tr, w.t
    return np.concatenate([[1.0], b, tr])


class Mem:
    def __init__(self, w=None, vbar=0.0, learn=False):
        self.w = np.zeros(11) if w is None else np.asarray(w, float).copy()
        self.vbar, self.learn, self.prev = float(vbar), learn, None

    def h(self, x):
        den = VMAX - self.vbar
        return float(min(1.0, max(0.0, (float(self.w @ x) - self.vbar) / den))) if den > 1e-9 else 0.0

    def observe(self, w):
        """Once per step before acting: stores this step's x, learns from the last step, returns (s, s_eff)."""
        x = features(w)
        v = float(self.w @ x)
        if self.learn and self.prev is not None:
            x0, s0 = self.prev
            self.w += ETA * (s0 + G_SLOW * v - float(self.w @ x0)) * x0
        if self.learn:
            self.vbar += (v - self.vbar) / TAU_BAR
        s = float(x[1])
        self.prev = (x, s)
        return s, min(1.0, max(s, self.h(x)))

    def end_life(self, died):
        """Death is the worst hunger: target s + 0.995 Vmax. A life that reaches its end is cut without a target."""
        if self.learn and self.prev is not None and died:
            x0, s0 = self.prev
            self.w += ETA * (s0 + G_SLOW * VMAX - float(self.w @ x0)) * x0
        self.prev = None


def lev(w, s_brain):
    return (s_brain,) + tuple(R3.levels(w, "D3"))[1:] + (w.season(),)


def drive(w, s_val):
    f = w.deficits()[1]
    return s_val * s_val + f * f


# ---------------------------------------------------------------- loading
def load(arm, seed, tag=""):
    net = v215.load_best(seed)
    f = OUT / (f"snap{tag[5:]}_{arm}_{seed}.npz" if tag.startswith("_snap") else f"net_{arm}_{seed}.npz")
    with np.load(f) as z:
        for k in net.p:
            net.p[k] = z[k].copy()
        mem = Mem(z["mem_w"], float(z["mem_vbar"]))
    return net, mem


def save(path, net, mem):
    np.savez(path, **net.p, mem_w=mem.w, mem_vbar=np.array(mem.vbar))


# ---------------------------------------------------------------- learning
def life_train(net, mem, ls, learn, rng):
    land, R = W.make_land(ls), R3.regrowth()
    rfx = w3m.Reflex()
    w = W.World(land, R)
    hurts = learn["hurts"]
    seg = {"maps": [], "levels": [], "cells": [], "acts": [], "rews": []}
    while not w.done() and learn["total"] < learn["steps"]:
        if w.t + 1 in w.wins:
            learn["onsetE"].append(w.E)
        s, s_eff = mem.observe(w)
        m, lv, cell = w.obs_map(), lev(w, s_eff), w.pos
        a_net, _, _ = net.act(m, lv, cell, rng)
        a = rfx.act(w, a_net)
        d0 = drive(w, s_eff) if hurts else w.drive()
        cur, _ = w.step(a)
        if hurts:
            xn = features(w, peek=True)
            d1 = drive(w, min(1.0, max(float(xn[1]), mem.h(xn))))
        else:
            d1 = w.drive()
        r = R3.reward("D3", d0, d1, cur, w.dead)
        for k, x in (("maps", m), ("levels", lv), ("cells", cell), ("acts", a), ("rews", r)):
            seg[k].append(x)
        learn["total"] += 1
        snap = learn["total"] in SNAPS
        if len(seg["acts"]) == B.SEG or w.done() or learn["total"] >= learn["steps"] or snap:
            if w.dead or w.t >= W.LIFE:
                G = 0.0
            else:
                xn = features(w, peek=True)
                _, _, G = net.act(w.obs_map(), lev(w, min(1.0, max(float(xn[1]), mem.h(xn)))), w.pos, rng)
            rets = []
            for rr in reversed(seg["rews"]):
                G = rr + 0.97 * G
                rets.append(G)
            net.update(seg["maps"], seg["levels"], seg["cells"], seg["acts"], rets[::-1])
            learn["updates"] += 1
            seg = {k: [] for k in seg}
        if snap and learn["total"] < learn["steps"]:
            save(OUT / f"snap{learn['total'] // 1000}k_{learn['name']}_{learn['seed']}.npz", net, mem)
    mem.end_life(w.dead)
    learn["deaths"] += int(w.dead)
    learn["deaths_out"] += int(w.dead and not w.in_winter())
    return w


def train(arm, seed, steps=1_000_000):
    world, hurts = ARMS[arm]
    OUT.mkdir(exist_ok=True)
    net, mem = v215.load_best(seed), Mem(learn=True)
    p0 = {k: x.copy() for k, x in net.p.items()}
    v215.configure(seed, world, bumps=True)
    w3p.LEARN.update(on=True, net=net, rows=[], ys=[], balanced=True, steps=0)
    learn = {"name": arm, "seed": seed, "total": 0, "steps": steps, "updates": 0, "onsetE": [], "hurts": hurts,
             "deaths": 0, "deaths_out": 0}
    rng = np.random.default_rng([V217_SEED, seed, 7])
    log, t0, next_log, life = [], time.time(), LOG_EVERY, 0
    try:
        while learn["total"] < steps:
            life += 1
            life_train(net, mem, v215.TRAIN_LIVES + 1000 * seed + life, learn, rng)
            if learn["total"] >= next_log or learn["total"] >= steps:
                row = {"step": learn["total"], "life": life, "updates": learn["updates"],
                       "winters_reached": len(learn["onsetE"]),
                       "onsetE_recent": float(np.mean(learn["onsetE"][-50:])) if learn["onsetE"] else None,
                       "deaths": learn["deaths"], "deaths_outside_winter": learn["deaths_out"],
                       "mem_w": [float(x) for x in mem.w], "mem_vbar": mem.vbar,
                       "Wa_norm": float(np.sqrt((net.p["Wa"] ** 2).sum())),
                       "planner_gamma": float(brain_mv.sig(net.p["g"][0])),
                       "drift": float(np.sqrt(sum(((net.p[k] - p0[k]) ** 2).sum() for k in net.p))),
                       "seconds": round(time.time() - t0, 1)}
                log.append(row)
                print(json.dumps(row), flush=True)
                next_log += LOG_EVERY
    finally:
        w3p.LEARN.update(on=False, net=None, rows=[], ys=[])
    save(OUT / f"net_{arm}_{seed}.npz", net, mem)
    (OUT / f"trainlog_{arm}_{seed}.json").write_text(json.dumps({"log": log, "machine": machine(), "lives": life,
                                                                "world": world, "hurts": hurts,
                                                                "L": v215.SEASON["L"]}))
    print("trained", arm, seed, flush=True)


# ---------------------------------------------------------------- phases of a life (for h diagnostics)
def phase(w):
    """late / early autumn (last / first 50 steps before or after an autumn's start), winter, calm, other."""
    t = w.t
    for a0 in w.auts:
        if a0 <= t < a0 + v215.AUT:
            if t >= a0 + v215.AUT - 50:
                return "late"
            if t < a0 + 50:
                return "early"
            return "other"
    if w.in_winter():
        return "winter"
    if w.season() == 0 and not any(t < w0 <= t + 300 for w0 in w.wins):
        return "calm"
    return "other"


# ---------------------------------------------------------------- tests
def test(arm, seed, world, tag=""):
    v215.configure(seed, "U" if world == "U" else "W", probe=world if world in ("AO", "WO") else None)
    net, mem = load(arm, seed, tag)
    lands = v215.TEST_U if world == "U" else v215.TEST_W
    d = OUT / "test"
    d.mkdir(parents=True, exist_ok=True)
    path = d / f"{world}_{arm}_{seed}{tag}.jsonl"
    done = set()
    if path.exists():
        done = {json.loads(x)["land"] for x in path.read_text().splitlines() if x.strip()}
    with open(path, "a") as f:
        for ls in lands:
            if ls in done:
                continue
            land, R = W.make_land(ls), R3.regrowth()
            w = W.World(land, R)
            rng, rfx = np.random.default_rng(ls), w3m.Reflex()
            hs = {}

            def pol(w):
                s, s_eff = mem.observe(w)
                hs.setdefault(phase(w), []).append(mem.h(features(w, peek=True)))
                return rfx.act(w, net.act(w.obs_map(), lev(w, s_eff), w.pos, rng)[0])
            m = v215.life_measures(w, pol)
            mem.prev = None
            m.update({"land": ls, "arm": arm, "seed": seed, "world": world, "tag": tag, "machine": machine(),
                      "h_by_phase": {k: float(np.mean(v)) for k, v in hs.items()},
                      "died_outside_winter": bool(w.dead and not w.in_winter())})
            f.write(json.dumps(m) + "\n")
            f.flush()
    print("test", world, arm, seed, tag, flush=True)


def battery(arm, seed):
    """V2-9's battery with the memory on (frozen): every R3.levels call returns s_eff (a = 0 at home)."""
    sys.path.insert(0, str(MIND / "brain_v2" / "V27"))
    import v27
    net, mem = load(arm, seed)
    v27.OUT = OUT / "tests"
    v27.OUT.mkdir(parents=True, exist_ok=True)
    path = v27.OUT / f"RMW_{arm}_{seed}.json"
    res = json.loads(path.read_text()) if path.exists() else {"family": "RMW", "agent": arm, "seed": seed,
                                                              "tests": {}, "machine": machine()}
    v27.setup("RMW", "RM", seed)
    v27.G["agent"], v27.G["net"] = arm, v215.home_net(net)
    plain = R3.levels

    def with_memory(w, kind):
        s, f, c = plain(w, kind)
        return (min(1.0, max(s, mem.h(features(w)))), f, c)
    R3.levels = with_memory
    try:
        for name in ("R2", "BARE"):
            if name in res["tests"]:
                continue
            t0 = time.time()
            res["tests"][name] = {col: v27.run_test(name, col == "body") for col in ("body", "planner")}
            res["tests"][name]["seconds"] = round(time.time() - t0, 1)
            v27.configure_world()
            path.write_text(json.dumps(res, default=lambda o: o.item() if hasattr(o, "item") else list(o)))
    finally:
        R3.levels = plain
    print("battery", arm, seed, flush=True)


# ---------------------------------------------------------------- the gate
def gate_train(seed, world):
    """The memory alone learns while FROZEN BEST lives (the brain reads s, never s_eff)."""
    v215.configure(seed, world)
    net, mem = v215.load_best(seed), Mem(learn=True)
    rng = np.random.default_rng([V217_SEED, seed, 11])
    total, life = 0, 0
    while total < GATE_STEPS:
        life += 1
        land, R = W.make_land(GATE_LIVES + 1000 * seed + life), R3.regrowth()
        w, rfx = W.World(land, R), w3m.Reflex()
        while not w.done() and total < GATE_STEPS:
            s, _ = mem.observe(w)
            w.step(rfx.act(w, net.act(w.obs_map(), lev(w, s), w.pos, rng)[0]))
            total += 1
        mem.end_life(w.dead)
    d = OUT / "gate"
    d.mkdir(parents=True, exist_ok=True)
    np.savez(d / f"mem_{world}_{seed}.npz", w=mem.w, vbar=np.array(mem.vbar))
    print("gate-train", world, seed, [round(float(x), 3) for x in mem.w], round(mem.vbar, 3), flush=True)


def gate_eval(seed):
    """G1 and G3 on held-out pilot lives, memory frozen, FROZEN BEST acting (reads s)."""
    res = {"seed": seed, "machine": machine()}
    for world in ("W", "U"):
        with np.load(OUT / "gate" / f"mem_{world}_{seed}.npz") as z:
            mem = Mem(z["w"], float(z["vbar"]))
        v215.configure(seed, world)
        net = v215.load_best(seed)
        hs = {}
        for ls in v215.PILOT_LANDS:
            land, R = W.make_land(ls), R3.regrowth()
            w, rng, rfx = W.World(land, R), np.random.default_rng(ls), w3m.Reflex()
            while not w.done():
                s, _ = mem.observe(w)
                hs.setdefault(phase(w), []).append(mem.h(features(w, peek=True)))
                w.step(rfx.act(w, net.act(w.obs_map(), lev(w, s), w.pos, rng)[0]))
            mem.prev = None
        res[world] = {k: float(np.mean(v)) for k, v in hs.items()}
        res[world]["n"] = {k: len(v) for k, v in hs.items()}
        res[world]["w"] = [float(x) for x in mem.w]
        res[world]["vbar"] = mem.vbar
    (OUT / "gate" / f"eval_{seed}.json").write_text(json.dumps(res, indent=1))
    print("gate-eval", seed, json.dumps({k: res[k] for k in ("W", "U")})[:400], flush=True)


def gate_behave(seed):
    """G2: FROZEN BEST in world AO, s_eff = max(s, 0.6) at all times vs s_eff = s; meals at or above the setpoint."""
    v215.configure(seed, "W", probe="AO")
    net = v215.load_best(seed)
    res = {"seed": seed, "machine": machine()}
    for cond, clamp in (("plain", 0.0), ("clamped", CLAMP)):
        above, steps = 0, 0
        for ls in v215.PILOT_LANDS:
            land, R = W.make_land(ls), R3.regrowth()
            w, rng, rfx = W.World(land, R), np.random.default_rng(ls), w3m.Reflex()
            while not w.done():
                s = w.deficits()[0]
                E0 = w.E
                _, ate = w.step(rfx.act(w, net.act(w.obs_map(), lev(w, max(s, clamp)), w.pos, rng)[0]))
                above += int(ate and E0 >= W.E_SET)
                steps += 1
        res[cond] = 1000.0 * above / steps
    (OUT / "gate" / f"behave_{seed}.json").write_text(json.dumps(res, indent=1))
    print("gate-behave", seed, res, flush=True)


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "gate-train":
        gate_train(int(a[2]), a[3])
    elif a[1] == "gate-eval":
        gate_eval(int(a[2]))
    elif a[1] == "gate-behave":
        gate_behave(int(a[2]))
    elif a[1] == "train":
        train(a[2], int(a[3]), int(a[4]) if len(a) > 4 else 1_000_000)
    elif a[1] == "test":
        test(a[2], int(a[3]), a[4], a[5] if len(a) > 5 else "")
    elif a[1] == "battery":
        battery(a[2], int(a[3]))
