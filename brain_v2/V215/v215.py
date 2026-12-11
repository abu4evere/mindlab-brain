"""V2-15: the tomorrow test (questions.md, V215-frozen).

BEST (V2-8's kept copies) in W3r's home with winters (no full food for L steps) and a season sense a (a fourth body
level, rising 0 -> 1 over the 200 steps before each winter in W; at random, uninformative times in U). The planner reads
a through new weights Wa (start at 0). Adult learning is V2-9's FREE rule (A2C on 64-step segments, bootstrapped from
the critic; bump lessons on), with the learner's discount 0.97 (FREE) or 0.995 (LONG).
  python v215.py pilot ORACLE|FROZEN-<seed> L          -> output/pilot/{who}_L{L}.jsonl  (pilot lands, world W)
  python v215.py train ARM SEED [STEPS]                 -> output/net_{ARM}_{SEED}.npz, snapshots, train log
  python v215.py test ARM SEED WORLD [TAG]              -> output/test/{WORLD}_{ARM}_{SEED}{TAG}.jsonl
         WORLD in W, U, AO, WO; ARM in FROZEN, RULE, FREE, LONG, FREE-U, LONG-U
  python v215.py battery ARM SEED                       -> output/tests/RMW_{ARM}_{SEED}.json  (V2-9's R2, BARE)
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
MIND = HERE.parents[1]
sys.path.insert(0, str(MIND / "brain_v2" / "V29"))
import v29  # noqa: E402  (V2-8's chain: W3r's world, W3p's bump lessons, MoveVIN; the numerical settings first)
import numpy as np  # noqa: E402
from v29 import v28, w3r, w3m, W, w3p, B, R3, machine  # noqa: E402
import brain_mv  # noqa: E402

OUT = HERE / "output"
V215_SEED = 20261210
AUT = 200                                   # autumn length (steps before each winter)
L_LIST = (150, 165, 180, 195, 210)
SEASON = {"L": 180, "world": "W", "probe": None}
PILOT_LANDS, TEST_W, TEST_U = range(999101, 999151), range(996001, 996051), range(995001, 995051)
TRAIN_LIVES = 81_000_000
SNAPS = (250_000, 500_000, 750_000)
LOG_EVERY = 100_000
ARMS = {"FREE": ("W", 0.97), "LONG": ("W", 0.995), "FREE-U": ("U", 0.97), "LONG-U": ("U", 0.995)}
LEV_KEYS = ("W0", "Ws", "Wf", "Wc", "Wa")
FILL_E = 175.0                              # RULE and O-FILL: walk to food in autumn while energy < 175 (CC2's 200 - 25)
N, C, K = brain_mv.N, brain_mv.C, brain_mv.K


# ---------------------------------------------------------------- the seasons
def schedule(ls, world, L, probe=None):
    """(autumn starts, winter starts) for one life, drawn from the land's seed."""
    rng = np.random.default_rng([V215_SEED, int(ls), 1])
    w1 = int(rng.integers(300, 1301))
    w2 = int(rng.integers(w1 + L + 400, W.LIFE - L - 50 + 1))
    wins = [w1, w2]
    if world == "W":
        auts = [w1 - AUT, w2 - AUT]
    else:                                   # U: autumns independent of the winters
        auts = []
        while len(auts) < 2:
            a0 = int(rng.integers(0, W.LIFE - AUT + 1))
            span = (a0, a0 + AUT)
            if any(span[0] < w + L and w < span[1] for w in wins):          # overlaps a winter
                continue
            if any(span[0] < b + AUT and b < span[1] for b in auts):        # overlaps another autumn
                continue
            if any(span[1] <= w < span[1] + 300 for w in wins):             # a winter within 300 steps after it
                continue
            auts.append(a0)
        auts.sort()
    if probe == "AO":
        wins = []
    elif probe == "WO":
        auts = []
    return auts, wins


def season_world(base):
    class Seasons(base):
        def __init__(self, land, R):
            self.L = SEASON["L"]                       # set first: the world's first view already asks for food
            self.auts, self.wins = schedule(land["seed"], SEASON["world"], self.L, SEASON["probe"])
            super().__init__(land, R)

        def in_winter(self, t=None):
            t = getattr(self, "t", 0) if t is None else t
            return any(w0 <= t < w0 + self.L for w0 in self.wins)

        def season(self, t=None):
            t = self.t if t is None else t
            for a0 in self.auts:
                if a0 <= t < a0 + AUT:
                    return (t - a0 + 1) / AUT
            return 0.0

        def food_full(self, cell):
            return (not self.in_winter()) and super().food_full(cell)
    return Seasons


def configure(seed, world="W", probe=None, bumps=False):
    """W3r's RM home (as v29.configure's 'A' world) with the seasons on top."""
    w3r.configure("RM", seed)
    base = season_world(w3r.MeaningWorld)
    W.World = v28.make_bump_world(base) if bumps else base
    SEASON.update(world=world, probe=probe)


def levels(w):
    return tuple(R3.levels(w, "D3")) + (w.season(),)


# ---------------------------------------------------------------- the brain: MoveVIN with a fourth level
class MoveVINA(brain_mv.MoveVIN):
    """MoveVIN whose reward map also reads the season sense: r = sum_j lev_j (W_j x) + br, j over LEV_KEYS."""

    def plan(self, maps, levels):
        p, T = self.p, maps.shape[0]
        c_x = brain_mv.B.cols(maps)
        Wstack = np.stack([p[k].reshape(-1) for k in LEV_KEYS], 1)
        parts = c_x @ Wstack
        lev_cells = np.repeat(np.concatenate([np.ones((T, 1)), levels], 1), N * N, axis=0)
        r = ((parts * lev_cells).sum(1) + p["br"][0]).reshape(T, N, N)
        pas = brain_mv.sig(c_x @ p["Wp"].reshape(-1) + p["bp"][0]).reshape(T, N, N)
        gam = float(brain_mv.sig(p["g"][0]))
        pn = [brain_mv.shift_in(pas, dx, dy) for dx, dy in brain_mv.MOVES]
        qn = [1 - x for x in pn]
        v, trace = r, []
        vp = np.zeros((T, N + 2, N + 2))
        for _ in range(K):
            vp[:, 1:-1, 1:-1] = v
            m = [pn[a] * vp[:, 1 + dy:1 + dy + N, 1 + dx:1 + dx + N] + qn[a] * v
                 for a, (dx, dy) in enumerate(brain_mv.MOVES)] + [v]
            q = np.empty((5, T, N, N))
            for a in range(5):
                np.multiply(gam, m[a], out=q[a])
                q[a] += r
            am = q.argmax(0)
            trace.append((v, m, am))
            v = np.take_along_axis(q, am[None], 0)[0]
        return (T, c_x, lev_cells, r, pas, pn, gam, trace, q, v)

    def backprop(self, fw, rows, dl, dv):
        # MoveVIN's backprop with its level weights generalised: run it with the first four, then add Wa's gradient,
        # which needs dr; so the body is MoveVIN's, with the last loop over LEV_KEYS.
        p = self.p
        T, c_x, lev_cells, r, pas, pn, gam, trace, q, v = fw
        g = {k: np.zeros_like(x) for k, x in p.items()}
        beta = np.exp(p["lb"][0])
        qr = q.reshape(5, -1)[:, rows].T
        g["bo"] += dl.sum(0)
        g["lb"] += float((dl * qr).sum()) * beta
        g["wv"] += float(dv @ v.reshape(-1)[rows])
        g["bv"] += float(dv.sum())
        dq = np.zeros((5, T * N * N))
        np.add.at(dq.T, rows, beta * dl)
        dvn = np.zeros(T * N * N)
        np.add.at(dvn, rows, p["wv"][0] * dv)
        dq, dvn = dq.reshape(5, T, N, N), dvn.reshape(T, N, N)
        dr, dpas, dgam = np.zeros((T, N, N)), np.zeros((T, N, N)), 0.0
        for k in range(K - 1, -1, -1):
            v_prev, m, am = trace[k]
            dq_k = dq if k == K - 1 else np.zeros((5, T, N, N))
            np.put_along_axis(dq_k, am[None], np.take_along_axis(dq_k, am[None], 0) + dvn[None], 0)
            dr += dq_k.sum(0)
            dgam += float(sum((dq_k[a] * m[a]).sum() for a in range(5)))
            dm = gam * dq_k
            dvp = dm[4].copy()
            vpp = np.pad(v_prev, ((0, 0), (1, 1), (1, 1)))
            for a, (dx, dy) in enumerate(brain_mv.MOVES):
                dvp += dm[a] * (1 - pn[a])
                brain_mv.add_shifted(dvp, dm[a] * pn[a], dx, dy)
                brain_mv.add_shifted(dpas, dm[a] * (vpp[:, 1 + dy:1 + dy + N, 1 + dx:1 + dx + N] - v_prev), dx, dy)
            dvn = dvp
        dr += dvn
        g["g"] += dgam * gam * (1 - gam)
        du = (dpas * pas * (1 - pas)).reshape(-1)
        g["Wp"] += (c_x.T @ du).reshape(1, C, 3, 3)
        g["bp"] += du.sum()
        drf = dr.reshape(-1)
        g["br"] += drf.sum()
        gW = c_x.T @ (drf[:, None] * lev_cells)
        for j, kk in enumerate(LEV_KEYS):
            g[kk] += gW[:, j].reshape(1, C, 3, 3)
        return g


def with_season(net):
    """BEST as a MoveVINA: the same numbers, plus Wa = 0."""
    na = MoveVINA.__new__(MoveVINA)
    na.p = {k: x.copy() for k, x in net.p.items()}
    na.p["Wa"] = np.zeros((1, C, 3, 3))
    na.fixed_map, na.frozen = False, set()
    return na


def load_best(seed):
    return with_season(v29.load_best(seed))


def load(arm, seed, tag=""):
    net = load_best(seed)
    if arm in ("FROZEN", "RULE"):
        return net
    f = OUT / (f"snap{tag[5:]}_{arm}_{seed}.npz" if tag.startswith("_snap") else f"net_{arm}_{seed}.npz")
    with np.load(f) as z:
        for k in net.p:
            net.p[k] = z[k].copy()
    return net


# ---------------------------------------------------------------- learning (V2-9's FREE loop with four levels)
def returns(net, seg, w, rng, gamma):
    if w.dead or w.t >= W.LIFE:
        G = 0.0
    else:
        _, _, G = net.act(w.obs_map(), levels(w), w.pos, rng)
    rets = []
    for rr in reversed(seg["rews"]):
        G = rr + gamma * G
        rets.append(G)
    return rets[::-1]


def life_train(net, ls, learn, rng):
    land, R = W.make_land(ls), R3.regrowth()
    rfx = w3m.Reflex()
    w = W.World(land, R)
    seg = {"maps": [], "levels": [], "cells": [], "acts": [], "rews": []}
    while not w.done() and learn["total"] < learn["steps"]:
        if w.t + 1 in w.wins:                                  # energy entering a winter (training record)
            learn["onsetE"].append(w.E)
        m, lev, cell = w.obs_map(), levels(w), w.pos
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
            net.update(seg["maps"], seg["levels"], seg["cells"], seg["acts"], returns(net, seg, w, rng, learn["gamma"]))
            learn["updates"] += 1
            seg = {k: [] for k in seg}
        if snap and learn["total"] < learn["steps"]:
            np.savez(OUT / f"snap{learn['total'] // 1000}k_{learn['name']}_{learn['seed']}.npz", **net.p)
    return w


def train(arm, seed, steps=1_000_000):
    world, gamma = ARMS[arm]
    OUT.mkdir(exist_ok=True)
    net = load_best(seed)
    p0 = {k: x.copy() for k, x in net.p.items()}
    configure(seed, world, bumps=True)
    w3p.LEARN.update(on=True, net=net, rows=[], ys=[], balanced=True, steps=0)
    learn = {"name": arm, "seed": seed, "total": 0, "steps": steps, "updates": 0, "gamma": gamma, "onsetE": []}
    rng = np.random.default_rng([V215_SEED, seed, 7])
    log, t0, next_log, life = [], time.time(), LOG_EVERY, 0
    try:
        while learn["total"] < steps:
            life += 1
            life_train(net, TRAIN_LIVES + 1000 * seed + life, learn, rng)
            if learn["total"] >= next_log or learn["total"] >= steps:
                row = {"step": learn["total"], "life": life, "updates": learn["updates"],
                       "bump_updates": w3p.LEARN["steps"], "winters_reached": len(learn["onsetE"]),
                       "onsetE_recent": float(np.mean(learn["onsetE"][-50:])) if learn["onsetE"] else None,
                       "Wa_norm": float(np.sqrt((net.p["Wa"] ** 2).sum())),
                       "planner_gamma": float(brain_mv.sig(net.p["g"][0])),
                       "drift": float(np.sqrt(sum(((net.p[k] - p0[k]) ** 2).sum() for k in net.p))),
                       "seconds": round(time.time() - t0, 1)}
                log.append(row)
                print(json.dumps(row), flush=True)
                next_log += LOG_EVERY
    finally:
        w3p.LEARN.update(on=False, net=None, rows=[], ys=[])
    np.savez(OUT / f"net_{arm}_{seed}.npz", **net.p)
    (OUT / f"trainlog_{arm}_{seed}.json").write_text(json.dumps({"log": log, "machine": machine(), "lives": life,
                                                                "gamma": gamma, "world": world, "L": SEASON["L"]}))
    print("trained", arm, seed, flush=True)


# ---------------------------------------------------------------- one test life and its measures
def fill_rule(w, a):
    """RULE and O-FILL's autumn rule: while warned and below 175, walk to the nearest remembered (RULE) food."""
    mem = W.MapView(w)
    foods = [(x, y) for y in range(N) for x in range(N) if mem.m_food[y, x]]
    b = W.bfs_path(lambda c: not mem.m_wall[c[1], c[0]], w.pos, foods) if foods else None
    return a if b is None else b


def life_measures(w, pol):
    """Run one life with pol(w) -> action; return the tomorrow measures."""
    onset, wint_alive, aut_end = [], [], []
    meals = {"in": [0, 0], "out": [0, 0]}          # [meals at or above the setpoint, all meals] while a > 0 / a = 0
    while not w.done():
        t1 = w.t + 1
        if t1 in w.wins:
            onset.append(float(w.E))
        a_now = w.season()
        E0 = w.E
        _, ate = w.step(pol(w))
        if ate:
            k = "in" if a_now > 0 else "out"
            meals[k][0] += E0 >= W.E_SET
            meals[k][1] += 1
        if any(w.t == a0 + AUT for a0 in w.auts) and not w.dead:
            aut_end.append(float(w.E))
        if any(w.t == w0 + w.L for w0 in w.wins) and not w.dead:
            wint_alive.append(w.t)
    last_end = max((w0 + w.L for w0 in w.wins), default=None)
    return {"survived": float(w.t >= W.LIFE and not w.dead), "lifespan": int(w.t), "onsetE": onset,
            "winters_reached": len(onset), "winters_survived": len(wint_alive),
            "past_last_winter": float(last_end is not None and (w.t > last_end or (w.t == last_end and not w.dead))),
            "aut_endE": aut_end, "meals_in": meals["in"], "meals_out": meals["out"],
            "auts": w.auts, "wins": w.wins, "L": w.L}


def bob_policy(net, rng, rule=False):
    rfx = w3m.Reflex()

    def pol(w):
        a_net = net.act(w.obs_map(), levels(w), w.pos, rng)[0]
        a = rfx.act(w, a_net)
        if rule and a == a_net and w.season() > 0 and w.E < FILL_E:
            a = fill_rule(w, a)
        return a
    return pol


def test(arm, seed, world, tag=""):
    configure(seed, "U" if world == "U" else "W", probe=world if world in ("AO", "WO") else None)
    net = load(arm, seed, tag)
    lands = TEST_U if world == "U" else TEST_W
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
            m = life_measures(w, bob_policy(net, np.random.default_rng(ls), rule=(arm == "RULE")))
            m.update({"land": ls, "arm": arm, "seed": seed, "world": world, "tag": tag, "machine": machine()})
            f.write(json.dumps(m) + "\n")
            f.flush()
    print("test", world, arm, seed, tag, flush=True)


# ---------------------------------------------------------------- the feasibility pilot
class Oracle:
    """CC2's oracle (the true food, walls and shelter; its rest rule), with the frozen eating lines:
    O-FED walks to food only below 150; O-FILL also walks to food below 175 while the season sense is up."""

    def __init__(self, fill):
        self.fill, self.resting = fill, False

    def act(self, w):
        passable = lambda c: not w.walls[c[1], c[0]]
        if self.resting and (w.F <= 0 or w.E < 50):
            self.resting = False
        if not self.resting and w.F >= 80 and w.E >= 60:
            self.resting = True
        if self.resting:
            if w.pos == w.shelter:
                return 4
            a = W.bfs_path(passable, w.pos, [w.shelter])
            if a is not None:
                return a
            self.resting = False
        line = FILL_E if (self.fill and w.season() > 0) else W.E_SET
        if w.E >= line:
            return 4
        full = [c for c in w.food if w.food_full(c)]
        a = W.bfs_path(passable, w.pos, full) if full else None
        return 4 if a is None else a


def pilot(who, L):
    SEASON["L"] = int(L)
    if who.startswith("FROZEN"):
        seed = int(who.split("-")[1])
        configure(seed, "W")
        net = load_best(seed)
    else:
        configure(1, "W")
    d = OUT / "pilot"
    d.mkdir(parents=True, exist_ok=True)
    path = d / f"{who}_L{L}.jsonl"
    done = set()
    if path.exists():
        done = {json.loads(x)["land"] for x in path.read_text().splitlines() if x.strip()}
    with open(path, "a") as f:
        for ls in PILOT_LANDS:
            if ls in done:
                continue
            land, R = W.make_land(ls), R3.regrowth()
            w = W.World(land, R)
            if who.startswith("FROZEN"):
                pol = bob_policy(net, np.random.default_rng(ls))
            else:
                o = Oracle(fill=(who == "O-FILL"))

                def pol(w, o=o):
                    if hasattr(w.mod, "buf"):
                        w.mod.buf.clear()
                    return o.act(w)
            m = life_measures(w, pol)
            m.update({"land": ls, "who": who, "machine": machine()})
            f.write(json.dumps(m) + "\n")
            f.flush()
    print("pilot", who, L, flush=True)


def battery(arm, seed):
    """V2-9's battery (R2 detours, BARE fresh lands) in the plain home: the season sense is 0 there, so Wa is silent."""
    sys.path.insert(0, str(MIND / "brain_v2" / "V27"))
    import v27
    net = load(arm, seed)
    v27.OUT = OUT / "tests"
    v27.OUT.mkdir(parents=True, exist_ok=True)
    path = v27.OUT / f"RMW_{arm}_{seed}.json"
    res = json.loads(path.read_text()) if path.exists() else {"family": "RMW", "agent": arm, "seed": seed,
                                                              "tests": {}, "machine": machine()}
    v27.setup("RMW", "RM", seed)
    v27.G["agent"], v27.G["net"] = arm, home_net(net)
    for name in ("R2", "BARE"):
        if name in res["tests"]:
            continue
        t0 = time.time()
        res["tests"][name] = {col: v27.run_test(name, col == "body") for col in ("body", "planner")}
        res["tests"][name]["seconds"] = round(time.time() - t0, 1)
        v27.configure_world()
        path.write_text(json.dumps(res, default=lambda o: o.item() if hasattr(o, "item") else list(o)))
    print("battery", arm, seed, flush=True)


def home_net(net):
    """At home the season sense is 0, so a Wa x adds nothing: the same brain as a plain MoveVIN (three levels)."""
    mv = brain_mv.MoveVIN.__new__(brain_mv.MoveVIN)
    mv.p = {k: x.copy() for k, x in net.p.items() if k != "Wa"}
    mv.fixed_map, mv.frozen = False, set()
    return mv


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "pilot":
        pilot(a[2], int(a[3]))
    elif a[1] == "train":
        SEASON["L"] = int(json.loads((HERE / "L.json").read_text())["L"])
        train(a[2], int(a[3]), int(a[4]) if len(a) > 4 else 1_000_000)
    elif a[1] == "test":
        SEASON["L"] = int(json.loads((HERE / "L.json").read_text())["L"])
        test(a[2], int(a[3]), a[4], a[5] if len(a) > 5 else "")
    elif a[1] == "battery":
        battery(a[2], int(a[3]))
