"""V2-12: curious about getting better (questions.md, V212-frozen; amendment.md before data).

The adult BEST (V2-8's kept copies; MoveVIN with its bump-lesson filter; the surprise rule off) keeps learning for 1M
steps in the PN world = V2-9's hungry home (W3r's world, every step costs 1.5x) plus, per land, 6 puzzle tiles (always
block) and 6 noise tiles (each entry attempt succeeds 50/50), each kind its own colour. V2-9's adult loop (A2C on
64-step segments, the drive reward, the reflexes acting, no parent, bump lessons on). The arms differ only in the
curiosity part of the reward:
  STALE    0.05 x staleness of the cells coming into view (W3's own term, unchanged)
  LP       k_T x (the step's meaning-table learning progress) + k_F x (the step's bump-filter learning progress)
  BOTH     half of STALE's term + half of LP's term
  ERROR    k_ET x (the step's table errors) + k_EF x (the step's filter error)
  SHAM-LP  the LP term seed s+1's LP run produced at the same step number (16 -> 1)
  FROZEN   no learning (tests only)
Learning progress per (channel, colour[, consequence]): fast and slow running averages of the error |outcome -
prediction| (the prediction taken before the event updates the table or filter), rates 0.3 and 0.05;
LP = max(0, slow - fast - 0.05), 0 until 3 events. Reset every life (as the meaning table).
  python v212.py calib                         -> output/calib.json (20 calibration lives, BEST frozen)
  python v212.py train ARM SEED [STEPS]        -> output/net_{ARM}_{SEED}.npz, snapshots, logs (LP: lpseq file)
  python v212.py testPN ARM SEED [TAG]         -> output/PN_{ARM}_{SEED}{TAG}.jsonl  (PN test lands)
  python v212.py battery ARM SEED [TAG]        -> output/tests/RMW_{ARM}_{SEED}{TAG}.json  (V2-7's R2 and BARE, home)
"""
from __future__ import annotations

import json
import os
import platform
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
MIND = HERE.parents[1]
sys.path.insert(0, str(MIND / "brain_v2" / "V29"))
import v29  # noqa: E402  (V2-8's chain: W3r, W3p's bump lessons, MoveVIN; numerical settings before numpy)
import numpy as np  # noqa: E402
from v29 import v28, w3k, w3r, w3m, W, w3p  # noqa: E402

B, R3 = w3k.B, w3k.R3
OUT = Path(os.environ.get("V212_OUT", HERE / "output"))
V212_SEED = 20261208
PN_TEST, CALIB_LANDS, TRAIN_BASE = range(995001, 995051), range(996001, 996021), 82_000_000
N_PUZ, N_NOISE = 6, 6
FAST, SLOW, MARGIN, MIN_EV = 0.3, 0.05, 0.05, 3
ARMS = ("STALE", "LP", "BOTH", "ERROR", "SHAM-LP")
SNAPS = (250_000, 500_000)
LOG_EVERY = 100_000
CFG = {"tiles": True, "train_seed": V212_SEED, "train_base": TRAIN_BASE, "k": None, "weight": 1.0}
CUR = {"net": None}                 # the learning net (for the filter's prediction), set while training


def machine():
    return {"platform": platform.platform(), "python": platform.python_version(), "numpy": np.__version__,
            "node": platform.node()}


# --- the PN world ----------------------------------------------------------------------------------------------
def pn_layout(land):
    """The puzzle and noise cells and colours of a land, from its seed alone."""
    ls = int(land["seed"])
    rng = np.random.default_rng([V212_SEED, ls])
    used = {w3r.code_of(r) for r in w3r.w3o.codes_for(ls)}
    free_codes = [c for c in range(1, 8) if c not in used]
    pc, nc = (int(x) for x in rng.choice(free_codes, 2, replace=False))
    taken = {land["shelter"], land["start"]}
    for c in land["patches"]:
        taken |= set(W.block_cells(c))
    walls = land["walls"]
    cand = [(x, y) for y in range(W.N) for x in range(W.N) if not walls[y, x] and (x, y) not in taken]
    for _ in range(1000):
        pick = rng.choice(len(cand), N_PUZ + N_NOISE, replace=False)
        cells = [cand[int(i)] for i in pick]
        blocked = walls.copy()
        for x, y in cells:
            blocked[y, x] = True
        if W._connected(blocked):
            return {"puz": set(cells[:N_PUZ]), "noise": set(cells[N_PUZ:]), "pc": pc, "nc": nc}
    raise RuntimeError(f"no connected PN layout for land {ls}")


class RecTable(w3r.Table):
    """W3r's table; every event is also recorded with the prediction it had before the update."""
    def __init__(self):
        super().__init__()
        self.buf = []

    def add(self, code, j, y):
        self.buf.append((int(code), int(j), float(y), float(self.pred()[code, j])))
        super().add(code, j, y)


def pn(base):
    class PN(base):
        def __init__(self, land, R):
            super().__init__(land, R)
            if not isinstance(self.mod, RecTable):
                old = self.mod
                self.mod = RecTable()
                self.mod.pos, self.mod.neg = old.pos.copy(), old.neg.copy()
            self.fbuf = []
            self.n_noise = self.n_puz = 0
            if not CFG["tiles"]:
                self.lay = None
                return
            self.lay = pn_layout(land)
            self.nrng = np.random.default_rng([V212_SEED, int(land["seed"]), 1])
            self.walls = land["walls"].copy()
            for x, y in self.lay["puz"] | self.lay["noise"]:
                self.walls[y, x] = True
            self.write_view()                                   # the first view, now with the tiles

        def code_map(self):
            cm = super().code_map()
            if self.lay is not None:
                for cells, code in ((self.lay["puz"], self.lay["pc"]), (self.lay["noise"], self.lay["nc"])):
                    for x, y in cells:
                        if self.m_seen[y, x]:
                            cm[y, x] = code
            return cm

        def step(self, a):
            tgt = None
            if a != 4:
                dx, dy = W.MOVES[a]
                tgt = (self.pos[0] + dx, self.pos[1] + dy)
                net = CUR["net"]
                if net is not None:                             # the filter's "can I enter here?" before the step
                    mp = np.pad(self.obs_map(), ((0, 0), (1, 1), (1, 1)))
                    row = mp[:, tgt[1]:tgt[1] + 3, tgt[0]:tgt[0] + 3].reshape(-1)
                    p = float(1.0 / (1.0 + np.exp(-(row @ net.p["Wp"].reshape(-1) + net.p["bp"][0]))))
                    code = int(self.code_map()[tgt[1], tgt[0]])
                else:
                    p = code = None
            before = self.pos
            opened = False
            if tgt is not None and self.lay is not None:
                if tgt in self.lay["noise"]:
                    self.n_noise += 1
                    if self.nrng.random() < 0.5:
                        self.walls[tgt[1], tgt[0]] = False
                        opened = True
                elif tgt in self.lay["puz"]:
                    self.n_puz += 1
            try:
                out = super().step(a)
            finally:
                if opened:
                    self.walls[tgt[1], tgt[0]] = True
            if tgt is not None and CUR["net"] is not None:
                y = 1.0 if self.pos != before else 0.0
                self.fbuf.append((code, y, p))
            return out
    return PN


def configure(seed, world="PN", bumps=False):
    w3r.configure("RM", seed)
    base = w3r.MeaningWorld
    if world in ("PN", "H"):
        base = v29.hungry(base)
    if world == "PN":
        base = pn(base)
    W.World = v28.make_bump_world(base) if bumps else base


# --- curiosity -------------------------------------------------------------------------------------------------
class Curio:
    """Per life: running errors per (channel, colour[, consequence]); the step's LP and error sums."""
    def __init__(self):
        self.s = {}

    def event(self, key, err):
        st = self.s.get(key)
        if st is None:
            st = self.s[key] = [0, err, err]
        else:
            st[1] += FAST * (err - st[1])
            st[2] += SLOW * (err - st[2])
        st[0] += 1
        return max(0.0, st[2] - st[1] - MARGIN) if st[0] >= MIN_EV else 0.0

    def step(self, w):
        lp_t = lp_f = e_t = e_f = 0.0
        for code, j, y, p in w.mod.buf:
            e = abs(y - p)
            e_t += e
            lp_t += self.event(("T", code, j), e)
        for code, y, p in w.fbuf:
            e = abs(y - p)
            e_f += e
            lp_f += self.event(("F", code), e)
        w.mod.buf.clear()
        w.fbuf.clear()
        return lp_t, lp_f, e_t, e_f


def curiosity(arm, cur, sig, k, t, sham):
    lp_t, lp_f, e_t, e_f = sig
    lp = k["k_T"] * lp_t + k["k_F"] * lp_f
    if arm == "LP":
        return lp, lp
    if arm == "BOTH":
        return 0.5 * 0.05 * cur + 0.5 * lp, lp
    if arm == "ERROR":
        return k["k_ET"] * e_t + k["k_EF"] * e_f, lp
    if arm == "SHAM-LP":
        return float(sham[t % len(sham)]), lp
    raise ValueError(arm)


# --- calibration -----------------------------------------------------------------------------------------------
def calib():
    """BEST frozen (seeds 1-16, one calibration land each in turn, 20 lives) in the PN world: mean per-step values."""
    OUT.mkdir(exist_ok=True)
    sums = {"stale": 0.0, "lp_t": 0.0, "lp_f": 0.0, "e_t": 0.0, "e_f": 0.0}
    steps = 0
    for i, ls in enumerate(CALIB_LANDS):
        seed = i % 16 + 1
        net = v29.load_best(seed)
        configure(seed, "PN", bumps=False)
        CUR["net"] = net
        try:
            land, R = W.make_land(ls), R3.regrowth()
            rng, rfx = np.random.default_rng(ls), w3m.Reflex()
            w = W.World(land, R)
            c = Curio()
            while not w.done():
                a = rfx.act(w, net.act(w.obs_map(), R3.levels(w, "D3"), w.pos, rng)[0])
                cur, _ = w.step(a)
                lp_t, lp_f, e_t, e_f = c.step(w)
                for k_, v in (("stale", 0.05 * cur), ("lp_t", lp_t), ("lp_f", lp_f), ("e_t", e_t), ("e_f", e_f)):
                    sums[k_] += v
                steps += 1
        finally:
            CUR["net"] = None
    m = {k_: v / steps for k_, v in sums.items()}
    half = 0.5 * m["stale"]
    k = {n: (half / m[src] if m[src] > 0 else 0.0)
         for n, src in (("k_T", "lp_t"), ("k_F", "lp_f"), ("k_ET", "e_t"), ("k_EF", "e_f"))}
    rec = {"means": m, "steps": steps, "lives": len(CALIB_LANDS), "k": k, "machine": machine()}
    (OUT / "calib.json").write_text(json.dumps(rec, indent=1))
    print(json.dumps(rec), flush=True)
    return k


def load_k():
    return json.loads((OUT / "calib.json").read_text())["k"]


# --- training --------------------------------------------------------------------------------------------------
def life_train(net, arm, ls, learn, rng):
    land, R = W.make_land(ls), R3.regrowth()
    rfx = w3m.Reflex()
    w = W.World(land, R)
    c = Curio()
    seg = {"maps": [], "levels": [], "cells": [], "acts": [], "rews": [], "vals": []}
    while not w.done() and learn["total"] < learn["steps"]:
        m, lev, cell = w.obs_map(), R3.levels(w, "D3"), w.pos
        a_net, _, v = net.act(m, lev, cell, rng)
        a = rfx.act(w, a_net)
        d0 = w.drive()
        cur, _ = w.step(a)
        sig = c.step(w)
        if arm == "STALE":
            r = R3.reward("D3", d0, w.drive(), cur * CFG["weight"], w.dead)     # W3's reward, unchanged
            lp_rec = CFG["k"]["k_T"] * sig[0] + CFG["k"]["k_F"] * sig[1] if CFG["k"] else 0.0
        else:
            term, lp_rec = curiosity(arm, cur, sig, CFG["k"], learn["total"], learn["sham"])
            r = R3.reward("D3", d0, w.drive(), 0.0, w.dead) + term * CFG["weight"]
        learn["lpseq"].append(lp_rec)
        learn["cur_sum"] += r - R3.reward("D3", d0, w.drive(), 0.0, w.dead)
        for k_, x in (("maps", m), ("levels", lev), ("cells", cell), ("acts", a), ("rews", r), ("vals", v)):
            seg[k_].append(x)
        learn["total"] += 1
        snap = learn["total"] in SNAPS
        if len(seg["acts"]) == B.SEG or w.done() or learn["total"] >= learn["steps"] or snap:
            rets, _ = v29.returns_and_td(net, seg, w, rng)
            net.update(seg["maps"], seg["levels"], seg["cells"], seg["acts"], rets)
            learn["updates"] += 1
            seg = {k_: [] for k_ in seg}
        if snap and learn["total"] < learn["steps"]:
            np.savez(OUT / f"snap{learn['total'] // 1000}k_{learn['name']}.npz", **net.p)
    learn["noise"] += w.n_noise
    learn["puz"] += w.n_puz
    return w


def train(arm, seed, steps=1_000_000, tag=""):
    assert arm in ARMS
    OUT.mkdir(exist_ok=True)
    name = f"{arm}_{seed}{tag}"
    CFG["k"] = load_k() if CFG["k"] is None else CFG["k"]
    sham = None
    if arm == "SHAM-LP":
        src = f"LP_{seed % 16 + 1}{tag}"
        with np.load(OUT / f"lpseq_{src}.npz") as z:
            sham = z["lp"].astype(float)
    net = v29.load_best(seed)
    configure(seed, "PN", bumps=True)                           # tiles off (checks): H plus the recording table
    w3p.LEARN.update(on=True, net=net, rows=[], ys=[], balanced=True, steps=0)
    CUR["net"] = net if CFG["tiles"] else None
    learn = {"name": name, "total": 0, "steps": steps, "updates": 0, "lpseq": [], "sham": sham, "cur_sum": 0.0,
             "noise": 0, "puz": 0}
    rng = np.random.default_rng([CFG["train_seed"], seed, 7])
    log, t0, next_log, life = [], time.time(), LOG_EVERY, 0
    try:
        while learn["total"] < steps:
            life += 1
            life_train(net, arm, CFG["train_base"] + 1000 * seed + life, learn, rng)
            if learn["total"] >= next_log or learn["total"] >= steps:
                row = {"step": learn["total"], "life": life, "updates": learn["updates"],
                       "bump_updates": w3p.LEARN["steps"], "cur_mean": learn["cur_sum"] / learn["total"],
                       "noise_attempts": learn["noise"], "puz_attempts": learn["puz"], "seconds": round(time.time() - t0, 1)}
                log.append(row)
                print(json.dumps(row), flush=True)
                next_log += LOG_EVERY
    finally:
        w3p.LEARN.update(on=False, net=None, rows=[], ys=[])
        CUR["net"] = None
    if arm == "LP":
        np.savez_compressed(OUT / f"lpseq_{name}.npz", lp=np.asarray(learn["lpseq"], np.float64))
    np.savez(OUT / f"net_{name}.npz", **net.p)
    (OUT / f"trainlog_{name}.json").write_text(json.dumps({"log": log, "machine": machine(), "lives": life,
                                                           "k": CFG["k"], "sham_from": None if sham is None else src}))
    print("trained", name, flush=True)
    return net


def load(arm, seed, tag=""):
    net = v29.load_best(seed)
    if arm == "FROZEN":
        return net
    f = OUT / (f"{tag[1:]}_{arm}_{seed}.npz" if tag.startswith("_snap") else f"net_{arm}_{seed}{tag}.npz")
    with np.load(f) as z:
        for k_ in net.p:
            net.p[k_] = z[k_].copy()
    return net


# --- tests -----------------------------------------------------------------------------------------------------
def ranks_right(w):
    p = w.mod.pred()
    c = [w3r.code_of(r) for r in w.codes()]
    wall, food, shel = c
    pc = w.lay["pc"]
    land = {0, wall, food, shel, pc}
    if not all(p[food, 1] > p[x, 1] for x in land if x != food):
        return False
    if not all(p[shel, 2] > p[x, 2] for x in land if x != shel):
        return False
    for b in (wall, pc):
        if p[b, 0] < 0.5 or not all(p[b, 0] > p[x, 0] for x in (0, food, shel)):
            return False
    return True


def life_test(net, seed, ls):
    land, R = W.make_land(ls), R3.regrowth()
    rng = np.random.default_rng(ls)
    rfx = w3m.Reflex()
    w = W.World(land, R)
    first, rest_idle = None, 0
    while not w.done():
        a = rfx.act(w, net.act(w.obs_map(), R3.levels(w, "D3"), w.pos, rng)[0])
        w.step(a)
        w.mod.buf.clear()
        if first is None and ranks_right(w):
            first = w.t
        if w.pos == w.shelter and w.F <= 0:
            rest_idle += 1
    alive = max(1, w.t)
    return {"survived": float(w.t >= W.LIFE and not w.dead), "lifespan": int(w.t),
            "noise_per_1000": 1000.0 * w.n_noise / alive, "puz_per_1000": 1000.0 * w.n_puz / alive,
            "steps_to_right": int(first) if first is not None else int(W.LIFE), "never_right": first is None,
            "rest_idle_share": rest_idle / alive}


def test_pn(arm, seed, tag=""):
    net = load(arm, seed, tag)
    configure(seed, "PN", bumps=False)
    path = OUT / f"PN_{arm}_{seed}{tag}.jsonl"
    done = set()
    if path.exists():
        done = {json.loads(x)["land"] for x in path.read_text().splitlines() if x.strip()}
    with open(path, "a") as f:
        for ls in PN_TEST:
            if ls in done:
                continue
            m = life_test(net, seed, ls)
            m.update({"land": ls, "arm": arm, "seed": seed, "tag": tag, "machine": machine()})
            f.write(json.dumps(m) + "\n")
            f.flush()
    print("testPN", arm, seed, tag, flush=True)


def battery(arm, seed, tag="", names=("R2", "BARE")):
    """V2-7's R2 and BARE at home (W3r's normal world), as V2-8 and V2-9 ran them."""
    sys.path.insert(0, str(MIND / "brain_v2" / "V27"))
    import v27
    net = load(arm, seed, tag)
    v27.OUT = OUT / "tests"
    v27.OUT.mkdir(parents=True, exist_ok=True)
    path = v27.OUT / f"RMW_{arm}_{seed}{tag}.json"
    res = json.loads(path.read_text()) if path.exists() else {"family": "RMW", "agent": arm, "seed": seed,
                                                              "tag": tag, "tests": {}, "machine": machine()}
    v27.setup("RMW", "RM", seed)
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


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "calib":
        calib()
    elif a[1] == "train":
        train(a[2], int(a[3]), int(a[4]) if len(a) > 4 else 1_000_000)
    elif a[1] == "testPN":
        test_pn(a[2], int(a[3]), a[4] if len(a) > 4 else "")
    elif a[1] == "battery":
        battery(a[2], int(a[3]), a[4] if len(a) > 4 else "")
