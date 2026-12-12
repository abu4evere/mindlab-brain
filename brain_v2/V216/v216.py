"""V2-16: hunger that remembers (questions.md, V216-frozen).

V2-15's FREE (BEST + the season sense, adult learning 1M steps at discount 0.97 in W or U) plus a slow memory of hunger:
a linear predictor V(x) = w . x on x = (1, s, f, c, a, e), e = max(0, E - 150) / 50, learned by TD(0) on the hunger
deficit s (gamma 0.995, step 0.01), a running baseline Vbar (time constant 5,000 steps), and h = 0.005 max(0, V - Vbar)
felt as hunger: the brain reads s_eff = min(1, max(s, h)) in place of s. The learning reward is unchanged.
  python v216.py train ARM SEED [STEPS]        -> output/net_{ARM}_{SEED}.npz (brain + pred_w, pred_vbar), snapshots, log
  python v216.py test ARM SEED WORLD [TAG]     -> output/test/{WORLD}_{ARM}_{SEED}{TAG}.jsonl   (WORLD W, U, AO, WO)
  python v216.py battery ARM SEED              -> output/tests/RMW_{ARM}_{SEED}.json
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
MIND = HERE.parents[1]
sys.path.insert(0, str(MIND / "brain_v2" / "V215"))
import v215  # noqa: E402  (V2-15's worlds, MoveVINA, tests; V2-8's chain underneath)
import numpy as np  # noqa: E402
from v215 import W, R3, w3m, w3p, B, machine, brain_mv  # noqa: E402

OUT = HERE / "output"
V216_SEED = 20261211
ARMS = {"ANTIC": "W", "ANTIC-U": "U"}
G_SLOW, ETA, TAU_BAR, H_SCALE = 0.995, 0.01, 5000.0, 0.005
SNAPS = (250_000, 500_000, 750_000)
LOG_EVERY = 100_000
v215.SEASON["L"] = int(json.loads((MIND / "brain_v2" / "V215" / "L.json").read_text())["L"])


# ---------------------------------------------------------------- the slow memory of hunger
class Pred:
    def __init__(self, w=None, vbar=0.0, learn=False):
        self.w = np.zeros(6) if w is None else np.asarray(w, float).copy()
        self.vbar, self.learn = float(vbar), learn
        self.prev = None                        # (x_t, s_t) waiting for x_t+1

    @staticmethod
    def features(w):
        s, f = w.deficits()
        a = w.season() if hasattr(w, "season") else 0.0
        e = max(0.0, w.E - W.E_SET) / (W.EMAX - W.E_SET)
        return np.array([1.0, s, f, w.curiosity_level(), a, e]), s

    def h(self, x):
        return H_SCALE * max(0.0, float(self.w @ x) - self.vbar)

    def observe(self, w):
        """Called once per step before acting: learns from the last step (TD(0)), returns s_eff for now."""
        x, s = self.features(w)
        v = float(self.w @ x)
        if self.learn and self.prev is not None:
            x0, s0 = self.prev
            self.w += ETA * (s0 + G_SLOW * v - float(self.w @ x0)) * x0
        if self.learn:
            self.vbar += (v - self.vbar) / TAU_BAR
        self.prev = (x, s)
        return min(1.0, max(s, self.h(x)))

    def end_life(self, died):
        """A death ends the stream (next value 0); a life that reaches its end is cut without a target."""
        if self.learn and self.prev is not None and died:
            x0, s0 = self.prev
            self.w += ETA * (s0 - float(self.w @ x0)) * x0
        self.prev = None


def levels(w, pred):
    s_eff = pred.observe(w)
    return (s_eff,) + tuple(R3.levels(w, "D3"))[1:] + (w.season(),)


# ---------------------------------------------------------------- loading
def load(arm, seed, tag=""):
    net = v215.load_best(seed)
    f = OUT / (f"snap{tag[5:]}_{arm}_{seed}.npz" if tag.startswith("_snap") else f"net_{arm}_{seed}.npz")
    with np.load(f) as z:
        for k in net.p:
            net.p[k] = z[k].copy()
        pred = Pred(z["pred_w"], float(z["pred_vbar"]))
    return net, pred


def save(path, net, pred):
    np.savez(path, **net.p, pred_w=pred.w, pred_vbar=np.array(pred.vbar))


# ---------------------------------------------------------------- learning (V2-15's FREE loop + the predictor)
def life_train(net, pred, ls, learn, rng):
    land, R = W.make_land(ls), R3.regrowth()
    rfx = w3m.Reflex()
    w = W.World(land, R)
    seg = {"maps": [], "levels": [], "cells": [], "acts": [], "rews": []}
    while not w.done() and learn["total"] < learn["steps"]:
        if w.t + 1 in w.wins:
            learn["onsetE"].append(w.E)
        m, lev, cell = w.obs_map(), levels(w, pred), w.pos
        a_net, _, _ = net.act(m, lev, cell, rng)
        a = rfx.act(w, a_net)
        d0 = w.drive()
        cur, _ = w.step(a)
        r = R3.reward("D3", d0, w.drive(), cur, w.dead)
        for k, x in (("maps", m), ("levels", lev), ("cells", cell), ("acts", a), ("rews", r)):
            seg[k].append(x)
        learn["total"] += 1
        snap = learn["total"] in SNAPS
        if len(seg["acts"]) == B.SEG or w.done() or learn["total"] >= learn["steps"] or snap:
            if w.dead or w.t >= W.LIFE:
                G = 0.0
            else:
                lv = (min(1.0, max(w.deficits()[0], pred.h(Pred.features(w)[0]))),) + tuple(R3.levels(w, "D3"))[1:] + (w.season(),)
                _, _, G = net.act(w.obs_map(), lv, w.pos, rng)
            rets = []
            for rr in reversed(seg["rews"]):
                G = rr + 0.97 * G
                rets.append(G)
            net.update(seg["maps"], seg["levels"], seg["cells"], seg["acts"], rets[::-1])
            learn["updates"] += 1
            seg = {k: [] for k in seg}
        if snap and learn["total"] < learn["steps"]:
            save(OUT / f"snap{learn['total'] // 1000}k_{learn['name']}_{learn['seed']}.npz", net, pred)
    pred.end_life(w.dead)
    return w


def train(arm, seed, steps=1_000_000):
    world = ARMS[arm]
    OUT.mkdir(exist_ok=True)
    net, pred = v215.load_best(seed), Pred(learn=True)
    p0 = {k: x.copy() for k, x in net.p.items()}
    v215.configure(seed, world, bumps=True)
    w3p.LEARN.update(on=True, net=net, rows=[], ys=[], balanced=True, steps=0)
    learn = {"name": arm, "seed": seed, "total": 0, "steps": steps, "updates": 0, "onsetE": []}
    rng = np.random.default_rng([V216_SEED, seed, 7])
    log, t0, next_log, life = [], time.time(), LOG_EVERY, 0
    try:
        while learn["total"] < steps:
            life += 1
            life_train(net, pred, v215.TRAIN_LIVES + 1000 * seed + life, learn, rng)
            if learn["total"] >= next_log or learn["total"] >= steps:
                row = {"step": learn["total"], "life": life, "updates": learn["updates"],
                       "winters_reached": len(learn["onsetE"]),
                       "onsetE_recent": float(np.mean(learn["onsetE"][-50:])) if learn["onsetE"] else None,
                       "pred_w": [float(x) for x in pred.w], "pred_vbar": pred.vbar,
                       "Wa_norm": float(np.sqrt((net.p["Wa"] ** 2).sum())),
                       "planner_gamma": float(brain_mv.sig(net.p["g"][0])),
                       "drift": float(np.sqrt(sum(((net.p[k] - p0[k]) ** 2).sum() for k in net.p))),
                       "seconds": round(time.time() - t0, 1)}
                log.append(row)
                print(json.dumps(row), flush=True)
                next_log += LOG_EVERY
    finally:
        w3p.LEARN.update(on=False, net=None, rows=[], ys=[])
    save(OUT / f"net_{arm}_{seed}.npz", net, pred)
    (OUT / f"trainlog_{arm}_{seed}.json").write_text(json.dumps({"log": log, "machine": machine(), "lives": life,
                                                                "world": world, "L": v215.SEASON["L"]}))
    print("trained", arm, seed, flush=True)


# ---------------------------------------------------------------- tests
def test(arm, seed, world, tag=""):
    v215.configure(seed, "U" if world == "U" else "W", probe=world if world in ("AO", "WO") else None)
    net, pred = load(arm, seed, tag)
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
            hs = {"pre": [], "other": []}            # h in the last 50 autumn steps before a winter vs other steps

            def pol(w):
                lev = levels(w, pred)
                x, _ = Pred.features(w)
                pre = any(w0 - 50 <= w.t < w0 for w0 in w.wins) and w.season() > 0
                hs["pre" if pre else "other"].append(pred.h(x))
                return rfx.act(w, net.act(w.obs_map(), lev, w.pos, rng)[0])
            m = v215.life_measures(w, pol)
            pred.prev = None
            m.update({"land": ls, "arm": arm, "seed": seed, "world": world, "tag": tag, "machine": machine(),
                      "h_pre": float(np.mean(hs["pre"])) if hs["pre"] else None,
                      "h_other": float(np.mean(hs["other"])) if hs["other"] else None})
            f.write(json.dumps(m) + "\n")
            f.flush()
    print("test", world, arm, seed, tag, flush=True)


def battery(arm, seed):
    """V2-9's battery (R2, BARE) with the predictor on: every R3.levels call the battery makes returns s_eff (a = 0)."""
    sys.path.insert(0, str(MIND / "brain_v2" / "V27"))
    import v27
    net, pred = load(arm, seed)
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
        x, _ = Pred.features(w)
        return (min(1.0, max(s, pred.h(x))), f, c)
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


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "train":
        train(a[2], int(a[3]), int(a[4]) if len(a) > 4 else 1_000_000)
    elif a[1] == "test":
        test(a[2], int(a[3]), a[4], a[5] if len(a) > 5 else "")
    elif a[1] == "battery":
        battery(a[2], int(a[3]))
