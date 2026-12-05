"""V2-9: Learn where it hurts, stress-gated plasticity (questions.md, V29-frozen; amendment.md before data).

The adult BEST (V2-8's kept copies, MoveVIN with its bump-lesson filter; the surprise rule off) keeps learning for 1M
steps in H, "the hungry world" = W3r's world (MeaningWorld) where every step costs 1.5x energy for the whole life
(V2-7's METAB perturbation, PERT 0.5, from the first step). The learning loop is V2-3's (A2C on 64-step segments, the
drive reward, the body's reflexes acting, no parent), with BEST's bump lessons on and ungated in every learning arm.
Arms (the learning rate of each segment's update = BEST's rate x a multiplier):
  FREE      x 1
  STRESS-D  x g, g = this segment's mean drive / the mean of the last 100 segments' (past only), clipped to [0, 4]
  STRESS-S  x g, the same with the segment's mean |TD error| (one-step, from the critic's values as acted)
  SHAM-D/-S x the multiplier sequence that seed s+1's STRESS-D/-S run applied (16 -> 1), update by update (yoked)
  FROZEN    no learning (tests only)
  python v29.py train ARM SEED [STEPS] [pilot]  -> output/net_{ARM}_{SEED}[_pilot].npz, snapshots, gate log, train log
  python v29.py testH ARM SEED [TAG] [pilot]    -> output/H_{ARM}_{SEED}{TAG}.jsonl  (H test lands; pilot: pilot lands)
  python v29.py battery ARM SEED [TAG]          -> output/tests/RMW_{ARM}_{SEED}{TAG}.json  (V2-7's R2 and BARE)
  python v29.py kl ARM SEED                     -> output/kl_{ARM}_{SEED}.json  (KL(BEST || arm) on 2,000 home states)
"""
from __future__ import annotations

import json
import platform
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
MIND = HERE.parents[1]
sys.path.insert(0, str(MIND / "brain_v2" / "V28"))
import v28  # noqa: E402  (W3r's chain, W3p's bump lessons, MoveVIN; the numerical settings before numpy loads)
import numpy as np  # noqa: E402
from v28 import w3k, w3r, w3m, W, w3p  # noqa: E402

B, R3 = w3k.B, w3k.R3
OUT = HERE / "output"
V29_SEED = 20261204
H_TEST, PILOT_LANDS, HOME_STATES = range(997001, 997051), range(999001, 999021), 85_500_000
METAB = {"on": True, "extra": 0.5}             # H: every step costs 1.5x (V2-7's METAB rule, from the first step)
ARMS = ("FREE", "STRESS-D", "STRESS-S", "SHAM-D", "SHAM-S")
GATE = {"STRESS-D": "D", "STRESS-S": "S"}
YOKE = {"SHAM-D": "STRESS-D", "SHAM-S": "STRESS-S"}
WIN, CLIP = 100, 4.0
SNAPS = (250_000, 500_000)
LOG_EVERY = 100_000


def machine():
    return {"platform": platform.platform(), "python": platform.python_version(), "numpy": np.__version__,
            "node": platform.node()}


def hungry(base):
    """V2-7's METAB rule (v27.pert_world, 'metab') from the first step of the life instead of the second half."""
    class Hungry(base):
        def step(self, a):
            F0, pos0 = self.F, self.pos
            out = super().step(a)
            if METAB["on"] and not self.dead:
                self.E -= METAB["extra"] * (2.0 if (self.pos != pos0 and F0 > W.F_TIRED) else 1.0)
                if self.E <= 0:
                    self.dead = True
            return out
    return Hungry


def configure(seed, world="H", bumps=False):
    w3r.configure("RM", seed)                  # W3r's RM: the HR body (both reflexes), the meaning table, regrowth
    base = w3r.MeaningWorld
    if world == "H":
        base = hungry(base)
    W.World = v28.make_bump_world(base) if bumps else base


def load_best(seed):
    return v28.load_moving("BEST", seed)


def returns_and_td(net, seg, w, rng):
    """V2-3's returns (the bootstrap value from net.act, as V2-3), and the segment's one-step TD errors."""
    if w.dead or w.t >= W.LIFE:
        G = 0.0
    else:
        _, _, G = net.act(w.obs_map(), R3.levels(w, "D3"), w.pos, rng)
    boot = G
    rets = []
    for rr in reversed(seg["rews"]):
        G = rr + B.GAMMA * G
        rets.append(G)
    v = seg["vals"] + [boot]
    td = [abs(seg["rews"][t] + B.GAMMA * v[t + 1] - v[t]) for t in range(len(seg["rews"]))]
    return rets[::-1], td


class Gate:
    def __init__(self, arm, seed, yoked=None, scale=1.0):
        self.arm, self.seed, self.scale = arm, seed, scale
        self.past = {"D": [], "S": []}
        self.yoked = yoked
        self.log = {"mult": [], "D": [], "S": [], "gD": [], "gS": []}

    def g(self, kind, x):
        past = self.past[kind][-WIN:]
        m = float(np.mean(past)) if past else 0.0
        return 1.0 if m <= 0 else float(min(CLIP, max(0.0, x / m)))

    def multiplier(self, sD, sS):
        gD, gS = self.g("D", sD), self.g("S", sS)
        n = len(self.log["mult"])
        if self.arm == "FREE":
            mult = 1.0
        elif self.arm in GATE:
            mult = (gD if GATE[self.arm] == "D" else gS) * self.scale   # scale != 1 only for the dose rule (A1)
        else:
            mult = float(self.yoked[n % len(self.yoked)])
        self.past["D"].append(sD)
        self.past["S"].append(sS)
        for k, v in (("mult", mult), ("D", sD), ("S", sS), ("gD", gD), ("gS", gS)):
            self.log[k].append(v)
        return mult


def life_train(net, seed, ls, learn, rng):
    land, R = W.make_land(ls), R3.regrowth()
    rfx = w3m.Reflex()
    w = W.World(land, R)
    seg = {"maps": [], "levels": [], "cells": [], "acts": [], "rews": [], "vals": [], "drive": []}
    while not w.done() and learn["total"] < learn["steps"]:
        m, lev, cell = w.obs_map(), R3.levels(w, "D3"), w.pos
        a_net, _, v = net.act(m, lev, cell, rng)
        a = rfx.act(w, a_net)
        d0 = w.drive()
        cur, _ = w.step(a)
        r = R3.reward("D3", d0, w.drive(), cur, w.dead)
        for k, x in (("maps", m), ("levels", lev), ("cells", cell), ("acts", a), ("rews", r), ("vals", v),
                     ("drive", d0)):
            seg[k].append(x)
        learn["total"] += 1
        snap = learn["total"] in SNAPS
        if len(seg["acts"]) == B.SEG or w.done() or learn["total"] >= learn["steps"] or snap:
            rets, td = returns_and_td(net, seg, w, rng)
            mult = learn["gate"].multiplier(float(np.mean(seg["drive"])), float(np.mean(td)))
            B.LR = learn["lr0"] * mult
            try:
                net.update(seg["maps"], seg["levels"], seg["cells"], seg["acts"], rets)
            finally:
                B.LR = learn["lr0"]
            learn["updates"] += 1
            seg = {k: [] for k in seg}
        if snap and learn["total"] < learn["steps"]:
            np.savez(OUT / f"snap{learn['total'] // 1000}k_{learn['name']}.npz", **net.p)
    return w


def train(arm, seed, steps=1_000_000, tag=""):
    assert arm in ARMS
    OUT.mkdir(exist_ok=True)
    name = f"{arm}_{seed}{tag}"
    yoked = None
    if arm in YOKE:
        src = f"{YOKE[arm]}_{seed % 16 + 1}{tag}"
        with np.load(OUT / f"gate_{src}.npz") as z:
            yoked = z["mult"].copy()
    net = load_best(seed)
    p0 = {k: x.copy() for k, x in net.p.items()}
    configure(seed, "H", bumps=True)
    w3p.LEARN.update(on=True, net=net, rows=[], ys=[], balanced=True, steps=0)
    import os
    scale = float(os.environ.get("V29_SCALE", "1.0"))          # the dose rule's repeat (amendment A1); 1 otherwise
    learn = {"name": name, "total": 0, "steps": steps, "updates": 0, "lr0": B.LR, "gate": Gate(arm, seed, yoked, scale)}
    rng = np.random.default_rng([V29_SEED, seed, 7])
    log, t0, next_log, life = [], time.time(), LOG_EVERY, 0
    try:
        while learn["total"] < steps:
            life += 1
            life_train(net, seed, 80_000_000 + 1000 * seed + life, learn, rng)
            if learn["total"] >= next_log or learn["total"] >= steps:
                gl = learn["gate"].log
                row = {"step": learn["total"], "life": life, "updates": learn["updates"],
                       "bump_updates": w3p.LEARN["steps"], "dose_so_far": float(np.mean(gl["mult"])),
                       "drift": float(np.sqrt(sum(((net.p[k] - p0[k]) ** 2).sum() for k in net.p))),
                       "seconds": round(time.time() - t0, 1)}
                log.append(row)
                print(json.dumps(row), flush=True)
                next_log += LOG_EVERY
    finally:
        B.LR = learn["lr0"]
        w3p.LEARN.update(on=False, net=None, rows=[], ys=[])
    gl = learn["gate"].log
    np.savez(OUT / f"gate_{name}.npz", **{k: np.asarray(v, float) for k, v in gl.items()})
    np.savez(OUT / f"net_{name}.npz", **net.p)
    (OUT / f"trainlog_{name}.json").write_text(json.dumps({"log": log, "machine": machine(), "lives": life,
                                                           "dose": float(np.mean(gl["mult"])), "scale": scale,
                                                           "yoked_from": None if yoked is None else src}))
    print("trained", name, flush=True)


def load(arm, seed, tag=""):
    net = load_best(seed)
    if arm == "FROZEN":
        return net
    f = OUT / (f"{tag[1:]}_{arm}_{seed}.npz" if tag.startswith("_snap") else f"net_{arm}_{seed}{tag}.npz")
    with np.load(f) as z:
        for k in net.p:
            net.p[k] = z[k].copy()
    return net


def life_test(net, seed, ls):
    land, R = W.make_land(ls), R3.regrowth()
    rng = np.random.default_rng(ls)
    rfx = w3m.Reflex()

    def pol(w):
        return rfx.act(w, net.act(w.obs_map(), R3.levels(w, "D3"), w.pos, rng)[0])
    w, m = R3.run_life(pol, land, R, rng)
    return {"survived": float(m["survived"]), "lifespan": int(m["lifespan"])}


def test_h(arm, seed, tag="", pilot=False):
    """Survival in H (reflexes on), on H's test lands (or the pilot lands)."""
    net = load(arm, seed, tag)
    configure(seed, "H", bumps=False)
    lands = PILOT_LANDS if pilot else H_TEST
    path = OUT / f"{'P' if pilot else 'H'}_{arm}_{seed}{tag}.jsonl"
    done = set()
    if path.exists():
        done = {json.loads(x)["land"] for x in path.read_text().splitlines() if x.strip()}
    with open(path, "a") as f:
        for ls in lands:
            if ls in done:
                continue
            m = life_test(net, seed, ls)
            m.update({"land": ls, "arm": arm, "seed": seed, "tag": tag, "machine": machine()})
            f.write(json.dumps(m) + "\n")
            f.flush()
    print("testH", arm, seed, tag, flush=True)


def battery(arm, seed, tag="", names=("R2", "BARE")):
    """V2-7's R2 (detours) and BARE (fresh lands; body = reflexes on, planner = reflexes off), as V2-8 ran them."""
    sys.path.insert(0, str(MIND / "brain_v2" / "V27"))
    import v27
    net = load(arm, seed, tag)
    v27.OUT = OUT / "tests"
    v27.OUT.mkdir(parents=True, exist_ok=True)
    path = v27.OUT / f"RMW_{arm}_{seed}{tag}.json"
    res = json.loads(path.read_text()) if path.exists() else {"family": "RMW", "agent": arm, "seed": seed,
                                                              "tag": tag, "tests": {}, "machine": machine()}
    v27.setup("RMW", "RM", seed)               # W3r's world via V2-1 (PLAIN: the surprise rule off), the reflexes
    v27.G["agent"], v27.G["net"] = arm, net
    for name in names:
        if name in res["tests"]:
            continue
        t0 = time.time()
        res["tests"][name] = {col: v27.run_test(name, col == "body") for col in ("body", "planner")}
        res["tests"][name]["seconds"] = round(time.time() - t0, 1)
        v27.configure_world()
        path.write_text(json.dumps(res, default=lambda o: o.item() if hasattr(o, "item") else list(o)))
    print("battery", arm, seed, tag, flush=True)


def home_states(seed, n=2000, every=5):
    """2,000 home states (BEST acting in W3r's world, reflexes on), every 5th step, on lands never used elsewhere."""
    path = OUT / f"homestates_{seed}.npz"
    if path.exists():
        with np.load(path) as z:
            return {k: z[k] for k in z.files}
    net = load_best(seed)
    configure(seed, "A")
    maps, levs, cells, i = [], [], [], 0
    while len(cells) < n:
        i += 1
        ls = HOME_STATES + 1000 * seed + i
        land, R = W.make_land(ls), R3.regrowth()
        rng, rfx = np.random.default_rng(ls), w3m.Reflex()
        w = W.World(land, R)
        while not w.done() and len(cells) < n:
            m, lev = w.obs_map(), R3.levels(w, "D3")
            if w.t % every == 0:
                maps.append(m)
                levs.append(lev)
                cells.append(w.pos)
            w.step(rfx.act(w, net.act(m, lev, w.pos, rng)[0]))
    st = {"maps": np.asarray(maps), "levels": np.asarray(levs, float), "cells": np.asarray(cells, int)}
    OUT.mkdir(exist_ok=True)
    np.savez_compressed(path, **st)
    return st


def policy_rows(net, st):
    out = []
    for i in range(0, len(st["cells"]), 250):
        sl = slice(i, i + 250)
        fw = net.plan(st["maps"][sl], st["levels"][sl])
        c = st["cells"][sl]
        rows = np.arange(len(c)) * W.N * W.N + c[:, 1] * W.N + c[:, 0]
        z, _ = net.head(fw, rows)
        z = z - z.max(1, keepdims=True)
        p = np.exp(z)
        out.append(p / p.sum(1, keepdims=True))
    return np.concatenate(out)


def kl(arm, seed, tag=""):
    st = home_states(seed)
    p = policy_rows(load_best(seed), st)
    q = policy_rows(load(arm, seed, tag), st)
    val = float(np.mean(np.sum(p * (np.log(p + 1e-12) - np.log(q + 1e-12)), 1)))
    (OUT / f"kl_{arm}_{seed}{tag}.json").write_text(json.dumps({"arm": arm, "seed": seed, "tag": tag, "kl": val,
                                                                "n": int(len(st["cells"]))}))
    print("kl", arm, seed, tag, val, flush=True)


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "train":
        pilot = len(a) > 5 and a[5] == "pilot"
        train(a[2], int(a[3]), int(a[4]) if len(a) > 4 else 1_000_000, "_pilot" if pilot else "")
    elif a[1] == "testH":
        pilot = len(a) > 5 and a[5] == "pilot"
        test_h(a[2], int(a[3]), a[4] if len(a) > 4 and a[4] != "-" else "", pilot)
    elif a[1] == "battery":
        battery(a[2], int(a[3]), a[4] if len(a) > 4 else "")
    elif a[1] == "kl":
        kl(a[2], int(a[3]), a[4] if len(a) > 4 else "")
