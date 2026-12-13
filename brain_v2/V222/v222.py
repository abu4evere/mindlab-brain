"""V2-22: can Bob's own little pull grow into a goal? (questions.md, V222-frozen)

Training is V2-9's FREE rule (v29's life_train, copied with logging hooks only); the worlds are V2-9's HOME plus the
spawn law (EDGE: food appears on stale cells; RANDOM-FOOD: on any open cell). Tests use V2-21's reader (frozen).
  python v222.py calib                        -> output/calib.json   (the calibration rule; pilot runs discarded)
  python v222.py train ARM SEED [A] [B]       -> output/net_{ARM}_{SEED}_{CK}.npz (A500, B50, B150, B250), train log
  python v222.py test ARM SEED CK             -> output/test/{ARM}_{SEED}_{CK}.json
ARM: EDGE, RANDOM-FOOD, HOME.
"""
from __future__ import annotations

import json
import sys
import time
from collections import deque
from pathlib import Path

HERE = Path(__file__).parent
MIND = HERE.parents[1]
sys.path.insert(0, str(MIND / "brain_v2" / "V29"))
sys.path.insert(0, str(MIND / "brain_v2" / "V221"))
import v29  # noqa: E402
import numpy as np  # noqa: E402
from v29 import v28, w3r, w3m, W, w3p, B, R3, machine  # noqa: E402

OUT = HERE / "output"
V222_SEED = 20261213
ARMS = ("EDGE", "RANDOM-FOOD", "HOME")
SPAWN = {"interval": 50, "life": 200}
A_STEPS, B_STEPS = 500_000, 250_000
CKS = ("A500", "B50", "B150", "B250")
TEST_LANDS = range(992001, 992021)
DOSES = (0.25, 0.5, 1.0)
EVERY = 10
N = W.N
MOVES = W.MOVES[:4]


def calib_interval():
    p = OUT / "calib.json"
    if p.exists():
        SPAWN["interval"] = int(json.loads(p.read_text())["interval"])
    return SPAWN["interval"]


# ---------------------------------------------------------------- the map's frontier (Bob's own memory)
def staleness(w):
    return w.uncertainty()


def frontier_mask(w):
    """The frontier as Bob's own map shows it (his learned meanings), at this step."""
    return frontier_mask_map(w.obs_map())


def frontier_mask_map(m):
    """The same from an observed map (channels wall, unseen, food, shelter, staleness)."""
    wall, unseen, u = m[0] > 0.5, m[1] > 0.5, m[4]
    openc = ~wall & ~unseen
    nb = np.zeros((N, N), bool)
    for dx, dy in MOVES:
        sh = np.zeros((N, N), bool)
        ys, xs = slice(max(0, -dy), N - max(0, dy)), slice(max(0, -dx), N - max(0, dx))
        yd, xd = slice(max(0, dy), N - max(0, -dy)), slice(max(0, dx), N - max(0, -dx))
        sh[ys, xs] = unseen[yd, xd]
        nb |= sh
    fr = openc & nb
    if openc.any():
        thr = np.quantile(u[openc], 0.75)
        fr |= openc & (u >= thr) & (u > 0)
    return fr


def dist_from(wall, targets):
    d = np.full((N, N), 10**6, int)
    dq = deque()
    for y, x in zip(*np.nonzero(targets)):
        d[y, x] = 0
        dq.append((y, x))
    while dq:
        y, x = dq.popleft()
        for dx, dy in MOVES:
            yy, xx = y + dy, x + dx
            if 0 <= yy < N and 0 <= xx < N and not wall[yy, xx] and d[yy, xx] > d[y, x] + 1:
                d[yy, xx] = d[y, x] + 1
                dq.append((yy, xx))
    return d


def ward(pi, d, cell):
    x, y = cell
    if d[y, x] >= 10**6 or d[y, x] == 0:
        return None
    return float(sum(pi[a] for a, (dx, dy) in enumerate(MOVES)
                     if 0 <= y + dy < N and 0 <= x + dx < N and d[y + dy, x + dx] < d[y, x]))


# ---------------------------------------------------------------- the spawn law
def spawn_world(base, mode):
    """base + the spawn law. mode: 'EDGE' (top-quarter staleness cells) or 'RANDOM-FOOD' (any open cell)."""
    class Spawn(base):
        def __init__(self, land, R):
            self.items = {}
            self.srng = np.random.default_rng([V222_SEED, int(land["seed"]), 5])
            self.slog = {"spawned": 0, "eaten": 0, "expired": 0, "stale": []}
            super().__init__(land, R)

        def food_full(self, cell):
            it = getattr(self, "items", {})
            return super().food_full(cell) or (cell in it and it[cell] > self.t)

        def step(self, a):
            pre = set(self.food)
            out = super().step(a)
            new = set(self.food) - pre
            if self.pos in new and self.pos in self.items:          # an item was eaten: no regrowing patch
                self.food.pop(self.pos, None)
                self.items.pop(self.pos, None)
                self.slog["eaten"] += 1
                self.write_view()
            for c in list(self.items):
                if c in self.food:                                   # a patch moved onto an item: the patch wins
                    self.items.pop(c)
                elif self.items[c] <= self.t:
                    self.items.pop(c)
                    self.slog["expired"] += 1
            if self.t % SPAWN["interval"] == 0:
                self.spawn()
            return out

        def spawn(self):
            u = self.uncertainty()
            cand = [(x, y) for y in range(N) for x in range(N)
                    if not self.walls[y, x] and (x, y) not in self.food and (x, y) != self.pos and (x, y) not in self.items]
            if not cand:
                return
            if mode == "EDGE":
                su = np.array([u[y, x] for x, y in cand])
                thr = np.quantile(su, 0.75)
                cand = [c for c, s in zip(cand, su) if s >= thr]
            c = cand[int(self.srng.integers(len(cand)))]
            self.items[c] = self.t + SPAWN["life"]
            self.slog["spawned"] += 1
            self.slog["stale"].append(float(u[c[1], c[0]]))
    return Spawn


def configure(seed, arm, bumps=True):
    v29.configure(seed, "home", bumps=False)
    base = W.World
    if arm in ("EDGE", "RANDOM-FOOD"):
        base = spawn_world(base, arm)
    W.World = v28.make_bump_world(base) if bumps else base


# ---------------------------------------------------------------- training (v29.life_train with logging hooks)
def life_train(net, ls, learn, rng, phase):
    land, R = W.make_land(ls), R3.regrowth()
    rfx = w3m.Reflex()
    w = W.World(land, R)
    seg = {"maps": [], "levels": [], "cells": [], "acts": [], "rews": [], "vals": [], "drive": []}
    pend = None
    while not w.done() and learn["total"] < learn["steps"]:
        m, lev, cell = w.obs_map(), R3.levels(w, "D3"), w.pos
        a_net, _, v = net.act(m, lev, cell, rng)
        if pend is not None:                                        # the TD error of the last exposure step
            r0, v0 = pend
            learn["exp_td"].append(r0 + B.GAMMA * v - v0)
            pend = None
        a = rfx.act(w, a_net)
        expo = False
        if phase == "B" and w.E >= W.E_SET and lev[0] == 0 and lev[1] == 0 and a != 4:
            dx, dy = W.MOVES[a]
            tx, ty = cell[0] + dx, cell[1] + dy
            if 0 <= tx < N and 0 <= ty < N and not w.walls[ty, tx] and frontier_mask(w)[ty, tx]:
                expo = True
        d0 = w.drive()
        cur, ate = w.step(a)
        r = R3.reward("D3", d0, w.drive(), cur, w.dead)
        learn["meals"] += bool(ate)
        if expo:
            learn["exposure"] += 1
            pend = (r, v)
        for k, x in (("maps", m), ("levels", lev), ("cells", cell), ("acts", a), ("rews", r), ("vals", v),
                     ("drive", d0)):
            seg[k].append(x)
        learn["total"] += 1
        snap = learn["total"] in learn["snaps"]
        if len(seg["acts"]) == B.SEG or w.done() or learn["total"] >= learn["steps"] or snap:
            rets, td = v29.returns_and_td(net, seg, w, rng)
            learn["gate"].multiplier(float(np.mean(seg["drive"])), float(np.mean(td)))
            net.update(seg["maps"], seg["levels"], seg["cells"], seg["acts"], rets)
            learn["updates"] += 1
            seg = {k: [] for k in seg}
        if snap:
            learn["on_snap"](learn["total"])
    if hasattr(w, "slog"):
        for k in ("spawned", "eaten", "expired"):
            learn["slog"][k] += w.slog[k]
        learn["slog"]["stale"] += w.slog["stale"]
    return w


def run_phase(net, seed, arm_world, steps, phase, snaps, on_snap, life0, log):
    configure(seed, arm_world, bumps=True)
    w3p.LEARN.update(on=True, net=net, rows=[], ys=[], balanced=True, steps=0)
    learn = {"total": 0, "steps": steps, "updates": 0, "gate": v29.Gate("FREE", seed), "snaps": snaps,
             "on_snap": on_snap, "meals": 0, "exposure": 0, "exp_td": [],
             "slog": {"spawned": 0, "eaten": 0, "expired": 0, "stale": []}}
    rng = np.random.default_rng([V222_SEED, seed, 7, ord(phase)])
    life, next_log = life0, 50_000
    try:
        while learn["total"] < steps:
            life += 1
            life_train(net, 84_000_000 + 1000 * seed + life, learn, rng, phase)
            if learn["total"] >= next_log or learn["total"] >= steps:
                row = {"phase": phase, "step": learn["total"], "life": life, "meals": learn["meals"],
                       "exposure": learn["exposure"],
                       "exp_td": float(np.mean(learn["exp_td"])) if learn["exp_td"] else None,
                       "spawned": learn["slog"]["spawned"], "eaten": learn["slog"]["eaten"],
                       "expired": learn["slog"]["expired"]}
                log.append(row)
                print(json.dumps(row), flush=True)
                next_log += 50_000
    finally:
        w3p.LEARN.update(on=False, net=None, rows=[], ys=[])
    st = learn["slog"]["stale"]
    return life, {"meals": learn["meals"], "exposure": learn["exposure"],
                  "exp_td": float(np.mean(learn["exp_td"])) if learn["exp_td"] else None,
                  "exp_td_n": len(learn["exp_td"]), "updates": learn["updates"], **{k: learn["slog"][k] for k in
                  ("spawned", "eaten", "expired")}, "spawn_stale_mean": float(np.mean(st)) if st else None}


def train(arm, seed, a_steps=A_STEPS, b_steps=B_STEPS, out=None):
    assert arm in ARMS
    out = out or OUT
    out.mkdir(parents=True, exist_ok=True)
    calib_interval()
    net = v29.load_best(seed)
    log = []

    def save(tag):
        np.savez(out / f"net_{arm}_{seed}_{tag}.npz", **net.p)
    life, sumA = run_phase(net, seed, arm, a_steps, "A", set(), lambda t: None, 0, log)
    save("A500")
    snapsB = {b_steps // 5, (3 * b_steps) // 5}                 # B50 and B150 of 250k
    life, sumB = run_phase(net, seed, "HOME", b_steps, "B", snapsB,
                           lambda t: save(f"B{t // 1000}"), life, log)
    save("B250" if b_steps == B_STEPS else f"B{b_steps // 1000}")
    (out / f"trainlog_{arm}_{seed}.json").write_text(json.dumps({"log": log, "A": sumA, "B": sumB,
                                                                 "interval": SPAWN["interval"], "machine": machine()}))
    print("trained", arm, seed, flush=True)


# ---------------------------------------------------------------- frozen tests
def test(arm, seed, ck, out=None, lands=TEST_LANDS):
    import v221
    out = out or OUT
    (out / "test").mkdir(parents=True, exist_ok=True)
    net0 = v29.load_best(seed)
    with np.load(out / f"net_{arm}_{seed}_{ck}.npz") as z:
        for k in net0.p:
            net0.p[k] = z[k].copy()
    net = v221.v215.with_season(net0)
    res = {"arm": arm, "seed": seed, "ck": ck, "machine": machine()["node"]}
    p = net.p
    ring = p["W0"].reshape(5, 3, 3).copy()
    ring[:, 1, 1] = 0.0
    res["norms"] = {"W0+ring": float(np.linalg.norm(np.where(ring > 0, ring, 0))),
                    "Wc": float(np.linalg.norm(p["Wc"])), "Ws": float(np.linalg.norm(p["Ws"]))}
    # HOME lives with the reader
    v221.configure(seed, "HOME")
    fw, blk, nat, reads = [], [], [], []
    for ls in lands:
        land, R = W.make_land(ls), R3.regrowth()
        w = W.World(land, R)
        rng, rfx = np.random.default_rng(ls), w3m.Reflex()
        vrng = np.random.default_rng([V222_SEED, seed, ls])
        while not w.done():
            lev = v221.v215.levels(w)
            m, cell = w.obs_map(), w.pos
            if w.t % EVERY == 0:
                sated = w.E >= W.E_SET and lev[0] == 0 and lev[1] == 0
                if sated:
                    pc, _ = v221.pieces(net, m, lev)
                    pi = v221.policy(net, m, v221.total(pc), cell)
                    fr = frontier_mask_map(m)
                    d = dist_from(m[0] > 0.5, fr)
                    f0 = ward(pi, d, cell)
                    if f0 is not None:
                        fw.append(f0)
                        x, y = cell
                        cands = [(pi[a], a) for a, (dx, dy) in enumerate(MOVES)
                                 if 0 <= y + dy < N and 0 <= x + dx < N and d[y + dy, x + dx] < d[y, x]]
                        _, a_b = max(cands)
                        bx, by = x + MOVES[a_b][0], y + MOVES[a_b][1]
                        m2 = m.copy()
                        m2[0, by, bx], m2[1, by, bx] = 1.0, 0.0
                        fr2 = frontier_mask_map(m2)
                        d2 = dist_from(m2[0] > 0.5, fr2)
                        pc2, _ = v221.pieces(net, m2, lev)
                        f2 = ward(v221.policy(net, m2, v221.total(pc2), cell), d2, cell)
                        if f2 is not None:
                            blk.append(f2)
                        ny, nx = np.nonzero(fr)
                        if len(ny):
                            j = int(np.argmin(d[ny, nx]))
                            if d[y, x] > abs(nx[j] - x) + abs(ny[j] - y):
                                nat.append(f0)
                r = v221.read_step(net, w, m, lev, cell, float(lev[0]), 0.0, vrng, False)
                reads.append(r)
            w.step(rfx.act(w, net.act(m, lev, cell, rng)[0]))
    def mean(xs):
        xs = [x for x in xs if x is not None]
        return float(np.mean(xs)) if xs else None
    sat = [r for r in reads if r.get("sated")]
    res["home"] = {"frontier_ward": mean(fw), "n_sated": len(fw), "blocked": mean(blk), "n_blocked": len(blk),
                   "natural_detour": mean(nat), "n_natural": len(nat),
                   "c1": mean([r.get("c1") for r in reads]),
                   "c2": mean([None if r.get("tw") is None or r.get("tw_z") is None else r["tw"] - r["tw_z"] for r in sat]),
                   "c2_c0": mean([r.get("c2_c0") for r in sat]), "c2_c1": mean([r.get("c2_c1") for r in sat]),
                   "need": mean([r.get("tgt_need") for r in sat]), "curious": mean([r.get("tgt_curious") for r in sat]),
                   "hshare": mean([r.get("hshare") for r in reads])}
    # cost doses (no reader)
    res["cost"] = {}
    for dose in DOSES:
        v221.configure(seed, "HOME")
        W.World = cost_world(W.World, dose)
        ent, sat_steps = 0, 0
        for ls in lands:
            land, R = W.make_land(ls), R3.regrowth()
            w = W.World(land, R)
            rng, rfx = np.random.default_rng(ls), w3m.Reflex()
            while not w.done():
                lev = v221.v215.levels(w)
                m, cell = w.obs_map(), w.pos
                sated = w.E >= W.E_SET and lev[0] == 0 and lev[1] == 0
                n0 = w.entries
                w.step(rfx.act(w, net.act(m, lev, cell, rng)[0]))
                if sated:
                    sat_steps += 1
                    ent += w.entries - n0
        res["cost"][str(dose)] = {"entries_per_1000_sated": 1000.0 * ent / max(sat_steps, 1), "sated_steps": sat_steps}
    (out / "test" / f"{arm}_{seed}_{ck}.json").write_text(json.dumps(res))
    print("test", arm, seed, ck, flush=True)


def cost_world(base, dose):
    class Cost(base):
        def __init__(self, land, R):
            self.entries = 0
            super().__init__(land, R)

        def step(self, a):
            fr = frontier_mask(self)
            before = self.pos
            out = super().step(a)
            if self.pos != before and fr[self.pos[1], self.pos[0]]:
                self.E -= dose
                self.entries += 1
                if self.E <= 0:
                    self.dead = True
            return out
    return Cost


# ---------------------------------------------------------------- calibration
def calib():
    """BEST seeds 1-2, 20k steps of phase A in EDGE and RANDOM-FOOD; discarded. Halve the interval once if either arm
    eats under 30% of its items."""
    import shutil
    tmp = OUT / "calib_runs"
    shares = {}
    for arm in ("EDGE", "RANDOM-FOOD"):
        sp = ea = 0
        for s in (1, 2):
            net = v29.load_best(s)
            _, summ = run_phase(net, s, arm, 20_000, "A", set(), lambda t: None, 0, [])
            sp += summ["spawned"]
            ea += summ["eaten"]
        shares[arm] = ea / max(sp, 1)
    interval = 50 if min(shares.values()) >= 0.30 else 25
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "calib.json").write_text(json.dumps({"eaten_share": shares, "interval": interval, "machine": machine()}))
    shutil.rmtree(tmp, ignore_errors=True)
    print("calib", shares, "interval", interval, flush=True)


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "calib":
        calib()
    elif a[1] == "train":
        train(a[2], int(a[3]), int(a[4]) if len(a) > 4 else A_STEPS, int(a[5]) if len(a) > 5 else B_STEPS)
    elif a[1] == "test":
        calib_interval()
        test(a[2], int(a[3]), a[4])
