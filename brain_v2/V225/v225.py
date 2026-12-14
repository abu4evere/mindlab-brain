"""V2-25: the fly's trick for learning without forgetting (questions.md, V225-frozen; amendment.md A1).

Arms (the brain's filters; everything else is BEST's MoveVIN with balanced bump lessons):
  DENSE  the 45-number patch plus a constant 1 (46 inputs), read directly (no separate biases br, bp)
  FLY    the 46 inputs through a fixed random sparse projection into 1,800 units (6 inputs each, positive weights
         summing to 1); the 45 largest units active (value 1), the rest 0
  RTOPK  the same 1,800 units, the 45 active ones picked by a hash of the patch (sparsity without similarity)
  FLYFS  FLY's home brain; in DARK the shared numbers (planner discount g, hand lb and bo, critic wv and bv) frozen
Phases: home childhood (BEST's recipe exactly: W3r's RM run, 4M steps, the kept copy), then DARK (V2-15's adult
learning loop, 1M steps, gamma 0.97, bump lessons on), then tests with learning off.

  python v225.py home ARM SEED [HOURS]      -> output/home/{ARM}_CS_{SEED}.npz (resumable)
  python v225.py dark ARM SEED COST         -> output/dark/{ARM}_c{COST}_{SEED}_{250k,500k,1000k}.npz
  python v225.py test ARM SEED COST         -> output/test/*.json (home and DARK fresh lands, before and after)
  python v225.py job ARM SEED COST          home (if needed), dark, tests
"""
from __future__ import annotations

import ctypes
import json
import platform
import socket
import sys
import time
from collections import OrderedDict
from pathlib import Path

HERE = Path(__file__).parent
MIND = HERE.parents[1]
sys.path.insert(0, str(MIND / "brain_v2" / "V28"))
sys.path.insert(0, str(MIND / "fast"))
import v28  # noqa: E402  (W3r's chain first: the numerical settings before numpy loads)
from v28 import w3r, w3p, brain_mv, w3k, w3m, W, B  # noqa: E402
import numpy as np  # noqa: E402
import bobcore  # noqa: E402

w3i = w3k.w3i
R3 = w3k.R3
OUT = HERE / "output"
N, C, K = brain_mv.N, brain_mv.C, brain_mv.K
NP, NX = C * 9, C * 9 + 1
M_UNITS, K_ACT, FAN = 1800, 45, 6
V225_SEED = 20261225
LEV = ("W0", "Ws", "Wf", "Wc")
SHARED = ("g", "lb", "bo", "wv", "bv")
CODE = {"DENSE": 0, "FLY": 1, "RTOPK": 2, "FLYFS": 1}
HOME_OF = {"DENSE": "DENSE", "FLY": "FLY", "RTOPK": "RTOPK", "FLYFS": "FLY"}
ARM = {"name": "DENSE"}
DARK = {"on": False, "cost": 0.0}
DARK_TRAIN = 83_000_000                       # DARK training lands: 83,000,000 + 1,000 seed + life (never used before)
DARK_TEST = range(930001, 930051)             # DARK fresh test lands (never used before)
HOME_TEST = range(910001, 910051)             # Bob's fresh lands (W3r's FRESH_SEEDS)
DARK_STEPS, DARK_SNAPS, GAMMA = 1_000_000, (250_000, 500_000), 0.97
LOG_EVERY = 100_000


def _host():
    try:
        return socket.gethostname()
    except OSError:
        import os
        return os.environ.get("COMPUTERNAME", "?")


HOST = _host()


def machine():
    return {"host": HOST, "platform": platform.platform(), "python": platform.python_version(), "numpy": np.__version__}


# ---------------------------------------------------------------- the C++ codes and coded planner
_lib = bobcore._lib
_P, _I, _D, _U = ctypes.c_void_p, ctypes.c_int, ctypes.c_double, ctypes.c_uint64
_lib.bob_code_rows.argtypes = [_I, _P, _I, _I, _I, _P, _P, _U, _P, _P]
_lib.bob_code_maps.argtypes = [_I, _P, _I, _I, _I, _P, _P, _U, _P, _P]
_lib.bob_plan_feat.argtypes = [_I, _I, _I, _P, _P, _P, _I, _P, _P, _D, _P, _P, _P, _P, _P, _P, _P]
_lib.bob_backprop_feat.argtypes = [_I, _I, _I, _P, _P, _P, _I, _D, _D, _D, _P, _P, _P, _P, _P, _P,
                                   _I, _P, _P, _P, _P, _P, _P, _P]
for _f in ("bob_code_rows", "bob_code_maps", "bob_plan_feat", "bob_backprop_feat"):
    getattr(_lib, _f).restype = None


def _ptr(a):
    return a.ctypes.data


def projection(seed):
    """The fixed random sparse projection of a seed (FLY and RTOPK share it; RTOPK uses only its hash seed)."""
    rng = np.random.default_rng([V225_SEED, seed, 3])
    pidx = np.array([rng.choice(NX, FAN, replace=False) for _ in range(M_UNITS)], np.int32)
    pw = rng.random((M_UNITS, FAN)) + 1e-3
    pw = pw / pw.sum(1, keepdims=True)
    o = np.argsort(pidx, axis=1, kind="stable")           # each unit's inputs in input order (the C++ sums in that order)
    pidx, pw = np.take_along_axis(pidx, o, 1), np.take_along_axis(pw, o, 1)
    hseed = int(rng.integers(2 ** 62))
    return np.ascontiguousarray(pidx), np.ascontiguousarray(pw), hseed


class CodedVIN(brain_mv.MoveVIN):
    """MoveVIN whose filters read coded patches: r(x) = sum_j lev_j W_j . code(x), p(x) = sigmoid(Wp . code(x))."""

    def __init__(self, seed, fixed_map=False):
        self.mode = CODE[ARM["name"]]
        self.M = NX if self.mode == 0 else M_UNITS
        self.nf = NX if self.mode == 0 else K_ACT
        self.pidx, self.pw, self.hseed = projection(seed)
        r = np.random.default_rng(seed)
        if self.mode == 0:                    # BEST's own start, in the 46-input form (br -> W0's constant, bp -> Wp's)
            w0, wp = r.normal(0, 0.3, (1, C, 3, 3)).reshape(-1), r.normal(0, 0.1, (1, C, 3, 3)).reshape(-1)
            W0, Wp = np.append(w0, 0.0), np.append(wp, 2.0)
        else:                                 # the same starting spread of r and p on a fresh map (amendment A1)
            s = np.sqrt(18.0 / K_ACT)
            W0 = r.normal(0, 0.3 * s, self.M)
            Wp = 2.0 / K_ACT + r.normal(0, 0.1 * s, self.M)
        z = np.zeros(self.M)
        self.p = {"W0": W0, "Ws": z.copy(), "Wf": z.copy(), "Wc": z.copy(), "Wp": Wp, "g": np.full(1, 2.2),
                  "lb": np.zeros(1), "bo": np.zeros(5), "wv": np.ones(1), "bv": np.zeros(1)}
        self.fixed_map, self.frozen = False, set()
        self.cache = OrderedDict()
        w3p.LEARN["net"] = self               # as BumpVIN: the world hands it the lessons of its bumps

    # the codes (cached per map: the segment's update reads the same maps the steps acted on)
    def codes(self, maps):
        T = maps.shape[0]
        idx = np.empty((T, N * N, self.nf), np.int32)
        val = np.empty((T, N * N, self.nf))
        keys = [maps[t].tobytes() for t in range(T)]
        miss = []
        for t in range(T):
            hit = self.cache.get(keys[t])
            if hit is None:
                miss.append(t)
            else:
                idx[t], val[t] = hit
        if miss:
            mm = np.ascontiguousarray(maps[miss])
            ix = np.empty((len(miss), N * N, self.nf), np.int32)
            vx = np.empty((len(miss), N * N, self.nf))
            _lib.bob_code_maps(len(miss), _ptr(mm), self.mode, M_UNITS, K_ACT, _ptr(self.pidx), _ptr(self.pw),
                               self.hseed, _ptr(ix), _ptr(vx))
            for j, t in enumerate(miss):
                idx[t], val[t] = ix[j], vx[j]
                self.cache[keys[t]] = (ix[j], vx[j])
            while len(self.cache) > 512:
                self.cache.popitem(last=False)
        return idx, val

    def code_rows(self, X):
        n = X.shape[0]
        xs = np.ascontiguousarray(np.hstack([X, np.ones((n, 1))]), dtype=np.float64)
        idx, val = np.empty((n, self.nf), np.int32), np.empty((n, self.nf))
        _lib.bob_code_rows(n, _ptr(xs), self.mode, M_UNITS, K_ACT, _ptr(self.pidx), _ptr(self.pw), self.hseed,
                           _ptr(idx), _ptr(val))
        return idx, val

    def plan(self, maps, levels):
        p = self.p
        maps = np.ascontiguousarray(maps, dtype=np.float64)
        T = maps.shape[0]
        idx, val = self.codes(maps)
        nlev = len(LEV)
        levels = np.ascontiguousarray(np.asarray(levels, float).reshape(T, -1)[:, :nlev - 1])
        Wst = np.ascontiguousarray(np.stack([p[k] for k in LEV]))
        Wp = np.ascontiguousarray(p["Wp"], dtype=np.float64)
        gam = float(1.0 / (1.0 + np.exp(-p["g"][0])))
        r, pas, v = np.empty((T, N, N)), np.empty((T, N, N)), np.empty((T, N, N))
        pn, q = np.empty((4, T, N, N)), np.empty((5, T, N, N))
        vtr, amtr = np.empty((K, T, N, N)), np.empty((K, T, N, N), np.uint8)
        _lib.bob_plan_feat(T, nlev, self.nf, _ptr(idx), _ptr(val), _ptr(levels), self.M, _ptr(Wst), _ptr(Wp), gam,
                           _ptr(r), _ptr(pas), _ptr(pn), _ptr(vtr), _ptr(amtr), _ptr(q), _ptr(v))
        return (T, None, None, r, pas, list(pn), gam, (idx, val, levels, nlev, pn, vtr, amtr), q, v)

    def backprop(self, fw, rows, dl, dv):
        p = self.p
        T, _, _, r, pas, _, gam, (idx, val, levels, nlev, pn, vtr, amtr), q, v = fw
        rows = np.ascontiguousarray(rows, dtype=np.int32)
        dl = np.ascontiguousarray(dl, dtype=np.float64)
        dv = np.ascontiguousarray(dv, dtype=np.float64)
        gW, gWp, scal, gbo = np.empty((nlev, self.M)), np.empty(self.M), np.empty(6), np.empty(5)
        _lib.bob_backprop_feat(T, nlev, self.nf, _ptr(idx), _ptr(val), _ptr(levels), self.M,
                               float(np.exp(p["lb"][0])), float(p["wv"][0]), gam, _ptr(pas), _ptr(pn), _ptr(vtr),
                               _ptr(amtr), _ptr(q), _ptr(v), len(rows), _ptr(rows), _ptr(dl), _ptr(dv),
                               _ptr(gW), _ptr(gWp), _ptr(scal), _ptr(gbo))
        g = {k: np.zeros_like(x) for k, x in p.items()}
        for j, k in enumerate(LEV):
            g[k] += gW[j]
        g["Wp"] += gWp
        for i, k in ((2, "g"), (3, "lb"), (4, "wv"), (5, "bv")):
            g[k] += scal[i]
        g["bo"] += gbo
        for k in self.frozen:                 # frozen numbers neither move nor count in the clip's norm
            g[k][:] = 0.0
        return g

    def bump_update(self, X, y, balanced):
        """w3p.bump_update through the code (DENSE: exactly the old rule, the constant carrying bp's lesson)."""
        idx, val = self.code_rows(np.asarray(X, float))
        u = (val * self.p["Wp"][idx]).sum(1)
        pr = brain_mv.sig(u)
        wt = np.full(len(y), 1.0 / len(y))
        n1 = y.sum()
        if balanced and 0 < n1 < len(y):
            wt = np.where(y > 0.5, 0.5 / n1, 0.5 / (len(y) - n1))
        g = (pr - y) * wt
        delta = np.zeros(self.M)
        np.add.at(delta, idx.ravel(), (g[:, None] * val).ravel())
        if "Wp" not in self.frozen:
            self.p["Wp"] -= w3p.BUMP_LR * delta
        return wt


_bump0 = w3p.bump_update


def _bump(net, X, y, balanced):
    return net.bump_update(X, y, balanced) if isinstance(net, CodedVIN) else _bump0(net, X, y, balanced)


w3p.bump_update = _bump


# ---------------------------------------------------------------- the DARK world
def dark_world(base):
    class Dark(base):
        """A step that brings never-seen ground into view costs DARK['cost'] energy (amendment A1), and the body
        senses nothing there: never-seen cells' staleness channel reads 0 in the perceived map (the unseen channel
        still 1). The world's curiosity, its reward and the reflexes use the true memory."""
        def step(self, a):
            unseen = ~self.m_seen
            out = super().step(a)
            if DARK["on"] and not self.dead:
                x, y = self.pos
                win = unseen[max(0, y - 1):y + 2, max(0, x - 1):x + 2]
                if win.any():
                    self.E -= DARK["cost"]
                    self.dark_paid = getattr(self, "dark_paid", 0) + 1
                    if self.E <= 0:
                        self.dead = True
            return out

        def obs_map(self):
            m = super().obs_map()
            if DARK["on"]:
                m = m.copy()
                m[W.CH_UNC][~self.m_seen] = 0.0
            return m
    return Dark


def configure(arm, seed, dark=False, cost=0.0, bumps=True):
    """W3r's RM (BEST's recipe, as v28.configure('BEST')), the coded brain, and the world (home or DARK)."""
    ARM["name"] = arm
    w3r.configure("RM", seed)
    w3p.LEARN.update(net=None, rows=[], ys=[], balanced=True)
    B.DriveVIN = CodedVIN
    base = dark_world(w3r.MeaningWorld)
    W.World = v28.make_bump_world(base) if bumps else base
    DARK.update(on=bool(dark), cost=float(cost))


def set_out(out):
    out.mkdir(parents=True, exist_ok=True)
    v28.set_out(out)
    w3i.OUT = out


def load(path, arm, seed):
    ARM["name"] = arm
    net = CodedVIN(seed)
    with np.load(path) as z:
        for k in net.p:
            net.p[k] = z[k].copy()
    return net


# ---------------------------------------------------------------- the home childhood (BEST's recipe)
def home(arm, seed, hours=999.0):
    assert arm in ("DENSE", "FLY", "RTOPK")
    out = OUT / "home"
    set_out(out)
    if (out / f"{arm}_CS_{seed}.npz").exists():
        return True
    configure(arm, seed)
    w3k.machine(arm, seed)
    done = w3m.train_staged("RM", seed, hours, name=arm)
    print("home trained" if done else "home paused", arm, seed, flush=True)
    return done


def home_brain(arm, seed):
    h = HOME_OF[arm]
    return load(OUT / "home" / f"{h}_CS_{seed}.npz", h, seed)


# ---------------------------------------------------------------- DARK (V2-15's adult loop, three levels)
def returns(net, seg, w, rng):
    if w.dead or w.t >= W.LIFE:
        G = 0.0
    else:
        _, _, G = net.act(w.obs_map(), R3.levels(w, "D3"), w.pos, rng)
    rets = []
    for rr in reversed(seg["rews"]):
        G = rr + GAMMA * G
        rets.append(G)
    return rets[::-1]


def life_train(net, ls, learn, rng, save):
    land, R = W.make_land(ls), R3.regrowth()
    rfx = w3m.Reflex()
    w = W.World(land, R)
    seg = {"maps": [], "levels": [], "cells": [], "acts": [], "rews": []}
    while not w.done() and learn["total"] < learn["steps"]:
        m, lev, cell = w.obs_map(), R3.levels(w, "D3"), w.pos
        a_net, _, _ = net.act(m, lev, cell, rng)
        a = rfx.act(w, a_net)
        d0 = w.drive()
        cur, _ = w.step(a)
        r = R3.reward("D3", d0, w.drive(), cur, w.dead)
        for k, x in (("maps", m), ("levels", lev), ("cells", cell), ("acts", a), ("rews", r)):
            seg[k].append(x)
        learn["total"] += 1
        snap = learn["total"] in DARK_SNAPS
        if len(seg["acts"]) == B.SEG or w.done() or learn["total"] >= learn["steps"] or snap:
            net.update(seg["maps"], seg["levels"], seg["cells"], seg["acts"], returns(net, seg, w, rng))
            learn["updates"] += 1
            seg = {k: [] for k in seg}
        if snap:
            save(learn["total"])
    learn["paid"] += getattr(w, "dark_paid", 0)
    learn["deaths"] += int(w.dead)
    return w


def dark(arm, seed, cost, steps=DARK_STEPS):
    out = OUT / "dark"
    set_out(out)
    tag = f"{arm}_c{cost:g}_{seed}"
    if (out / f"{tag}_{steps // 1000}k.npz").exists():
        return
    net = home_brain(arm, seed)
    ARM["name"] = arm
    p0 = {k: x.copy() for k, x in net.p.items()}
    configure(arm, seed, dark=True, cost=cost, bumps=True)
    if arm == "FLYFS":
        net.frozen = set(SHARED)
    w3p.LEARN.update(on=True, net=net, rows=[], ys=[], balanced=True, steps=0)
    learn = {"total": 0, "steps": steps, "updates": 0, "paid": 0, "deaths": 0}
    rng = np.random.default_rng([V225_SEED, seed, 7])

    def save(total):
        np.savez(out / f"{tag}_{total // 1000}k.npz", **net.p)

    log, t0, next_log, life = [], time.time(), LOG_EVERY, 0
    try:
        while learn["total"] < steps:
            life += 1
            life_train(net, DARK_TRAIN + 1000 * seed + life, learn, rng, save)
            if learn["total"] >= next_log or learn["total"] >= steps:
                row = {"step": learn["total"], "life": life, "deaths": learn["deaths"], "dark_paid": learn["paid"],
                       "updates": learn["updates"], "bump_updates": w3p.LEARN["steps"],
                       "shared_drift": float(np.sqrt(sum(((net.p[k] - p0[k]) ** 2).sum() for k in SHARED))),
                       "filter_drift": float(np.sqrt(sum(((net.p[k] - p0[k]) ** 2).sum() for k in LEV + ("Wp",)))),
                       "seconds": round(time.time() - t0, 1)}
                log.append(row)
                print(json.dumps(row), flush=True)
                next_log += LOG_EVERY
    finally:
        w3p.LEARN.update(on=False, net=None, rows=[], ys=[])
    save(steps)
    (out / f"trainlog_{tag}.json").write_text(json.dumps({"log": log, "machine": machine(), "lives": life}))
    print("dark trained", tag, flush=True)


# ---------------------------------------------------------------- tests (learning off)
def test_brain(net, arm, world, cost, label):
    """W3r's own test lives (w3i.test_all: the test's generator, the reflexes on) on home or DARK fresh lands."""
    d = OUT / "test"
    path = d / f"{world}_{label}.json"
    if path.exists():
        return json.loads(path.read_text())
    set_out(d)
    configure(arm, 0, dark=(world == "DARK"), cost=cost, bumps=False)
    lives = w3i.test_all(net, f"raw_{world}_{label}", HOME_TEST if world == "HOME" else DARK_TEST)
    surv = [float(x["survived"]) for x in lives]
    res = {"label": label, "world": world, "cost": cost, "n": len(lives), "survival": float(np.mean(surv)),
           "survived": surv, "machine": machine()}
    path.write_text(json.dumps(res))
    print("test", world, label, res["survival"], flush=True)
    return res


def tests(arm, seed, cost):
    base = home_brain(arm, seed)
    for world in ("HOME", "DARK"):
        test_brain(base, HOME_OF[arm], world, cost, f"{HOME_OF[arm]}_home_c{cost:g}_{seed}")
    for k in DARK_SNAPS + (DARK_STEPS,):
        tag = f"{arm}_c{cost:g}_{seed}"
        net = load(OUT / "dark" / f"{tag}_{k // 1000}k.npz", arm, seed)
        for world in ("HOME", "DARK"):
            test_brain(net, arm, world, cost, f"{tag}_{k // 1000}k")


def job(arm, seed, cost):
    if arm != "FLYFS" and not home(arm, seed):
        return
    dark(arm, seed, cost)
    tests(arm, seed, cost)
    print("job done", arm, seed, cost, flush=True)


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "home":
        home(a[2], int(a[3]), float(a[4]) if len(a) > 4 else 999.0)
    elif a[1] == "dark":
        dark(a[2], int(a[3]), float(a[4]))
    elif a[1] == "test":
        tests(a[2], int(a[3]), float(a[4]))
    elif a[1] == "job":
        job(a[2], int(a[3]), float(a[4]))
