"""V2-26: eyes for others (questions.md, V226-frozen; amendment.md A1).

Bob's body gains channel 6, "another Bob": cleared every step, written only inside his 3 x 3 view (1.0 where the other
Bob is, 0.5 where it was one step before). The brain reads 6 channels (MoveVIN6: BEST's MoveVIN with 9 more numbers per
filter, starting at 0). Childhoods: BEST's recipe in the C++ engine (C++ step 5's S5 brains, A1). Adult phase (1M steps)
and tests in Python with the C++ planner (bob_plan_c, 6 channels).

Demonstrators (they move in the world, are seen, never eat, never block): the KNOWER (an oracle: after each food
relocation it walks the shortest way to the moved patch and keeps cycling its four cells) and the NAIVE one (it walks
to where the moved patch used to be, then wanders: it knows only the old food). Each appears next to Bob (within 3
cells) when a patch moves and leaves after W steps.

  python v226.py adult ARM SEED        -> output/adult/{ARM}_{SEED}.npz   (ARM: ALONE SEE COPY NAIVE EXPOSED)
  python v226.py test ARM SEED         -> output/test/{BRAIN}_{SEED}.json
  python v226.py pilot SEED            -> output/pilot/pilot_{SEED}.json  (ALONE's first-discovery times)
"""
from __future__ import annotations

import ctypes
import json
import socket
import sys
import time
from collections import deque
from pathlib import Path

HERE = Path(__file__).parent
MIND = HERE.parents[1]
sys.path.insert(0, str(MIND / "brain_v2" / "V28"))
sys.path.insert(0, str(MIND / "fast"))
import v28  # noqa: E402  (W3r's chain first)
from v28 import w3r, w3p, brain_mv, w3k, w3m, W, B  # noqa: E402
import numpy as np  # noqa: E402
import bobcore  # noqa: E402

R3 = w3k.R3
OUT = HERE / "output"
S5 = MIND / "fast" / "S5" / "output" / "C"
N, K, NC = brain_mv.N, brain_mv.K, 6
SEED0 = 20261226
ADULT_LANDS = 84_000_000                      # adult lands: 84,000,000 + 1,000 seed + life (never used before)
TEST_LANDS = range(910001, 910051)            # Bob's fresh lands
OLD_LANDS = W.TEST_SEEDS                       # W3's test lands (900001-050), the earlier-ability check
ADULT_STEPS, GAMMA, COPY_EVERY, COPY_W, NEAR = 1_000_000, 0.97, 4, 0.5, 3
CFG = {"W": None}                              # the window, from the pilot (output/pilot/window.json)
# arm: (sees channel 6, the demonstrator present, taught to go to it)
ARMS = {"ALONE": (False, "knower", False), "SEE": (True, "knower", False), "COPY": (True, "knower", True),
        "NAIVE": (True, "naive", True), "EXPOSED": (False, None, False)}
LEV = ("W0", "Ws", "Wf", "Wc")


def host():
    try:
        return socket.gethostname()
    except OSError:
        import os
        return os.environ.get("COMPUTERNAME", "?")


# ---------------------------------------------------------------- the 6-channel brain
_lib = bobcore._lib
_P, _I, _D = ctypes.c_void_p, ctypes.c_int, ctypes.c_double
_lib.bob_plan_c.argtypes = [_I, _I, _I, _P, _P, _P, _D, _P, _D, _D, _P, _P, _P, _P, _P, _P, _P]
_lib.bob_backprop_c.argtypes = [_I, _I, _I, _P, _P, _D, _D, _D] + [_P] * 7 + [_I] + [_P] * 7
_lib.bob_plan_c.restype = _lib.bob_backprop_c.restype = None


def _ptr(a):
    return a.ctypes.data


class MoveVIN6(brain_mv.MoveVIN):
    """BEST's MoveVIN reading 6 channels: the same arithmetic as bobcore.plan / backprop with nc = 6."""

    @classmethod
    def from5(cls, p5):
        net = cls.__new__(cls)
        net.p = {}
        for k, x in p5.items():
            x = np.array(x, float)
            if x.ndim == 4:                       # (1, 5, 3, 3) -> (1, 6, 3, 3), channel 6 at 0
                x = np.concatenate([x, np.zeros((1, 1, 3, 3))], 1)
            net.p[k] = x
        net.fixed_map, net.frozen = False, set()
        return net

    def plan(self, maps, levels):
        p = self.p
        maps = np.ascontiguousarray(maps, dtype=np.float64)
        T = maps.shape[0]
        assert maps.shape[1:] == (NC, N, N)
        nlev = len(LEV)
        levels = np.ascontiguousarray(np.asarray(levels, float).reshape(T, -1)[:, :nlev - 1])
        Wst = np.ascontiguousarray(np.stack([p[k].reshape(-1) for k in LEV]))
        Wp = np.ascontiguousarray(p["Wp"].reshape(-1), dtype=np.float64)
        gam = float(1.0 / (1.0 + np.exp(-p["g"][0])))
        r, pas, v = np.empty((T, N, N)), np.empty((T, N, N)), np.empty((T, N, N))
        pn, q = np.empty((4, T, N, N)), np.empty((5, T, N, N))
        vtr, amtr = np.empty((K, T, N, N)), np.empty((K, T, N, N), np.uint8)
        _lib.bob_plan_c(NC, T, nlev, _ptr(maps), _ptr(levels), _ptr(Wst), float(p["br"][0]), _ptr(Wp),
                        float(p["bp"][0]), gam, _ptr(r), _ptr(pas), _ptr(pn), _ptr(vtr), _ptr(amtr), _ptr(q), _ptr(v))
        return (T, None, None, r, pas, list(pn), gam, (maps, levels, nlev, pn, vtr, amtr), q, v)

    def backprop(self, fw, rows, dl, dv):
        p = self.p
        T, _, _, r, pas, _, gam, (maps, levels, nlev, pn, vtr, amtr), q, v = fw
        rows = np.ascontiguousarray(rows, dtype=np.int32)
        dl = np.ascontiguousarray(dl, dtype=np.float64)
        dv = np.ascontiguousarray(dv, dtype=np.float64)
        gW, gWp, scal, gbo = np.empty((nlev, 9 * NC)), np.empty(9 * NC), np.empty(6), np.empty(5)
        _lib.bob_backprop_c(NC, T, nlev, _ptr(maps), _ptr(levels), float(np.exp(p["lb"][0])), float(p["wv"][0]), gam,
                            _ptr(r), _ptr(pas), _ptr(pn), _ptr(vtr), _ptr(amtr), _ptr(q), _ptr(v), len(rows),
                            _ptr(rows), _ptr(dl), _ptr(dv), _ptr(gW), _ptr(gWp), _ptr(scal), _ptr(gbo))
        g = {k: np.zeros_like(x) for k, x in p.items()}
        for j, k in enumerate(LEV):
            g[k] += gW[j].reshape(1, NC, 3, 3)
        g["Wp"] += gWp.reshape(1, NC, 3, 3)
        for i, k in enumerate(("br", "bp", "g", "lb", "wv", "bv")):
            g[k] += scal[i]
        g["bo"] += gbo
        return g


# ---------------------------------------------------------------- the world with another Bob
def social_world(base):
    class Social(base):
        """The home world plus a demonstrator. obs_map gains channel 6 (zero unless SOC['see'])."""
        SOC = {"see": False}

        def __init__(self, land, R):
            self.other, self.other_prev, self.old_corners = None, None, []
            super().__init__(land, R)

        def relocate(self, i):
            self.old_corners.append(self.patches[i])
            super().relocate(i)

        def obs_map(self):
            m5 = super().obs_map()
            m = np.zeros((NC, N, N))
            m[:5] = m5
            if self.SOC["see"] and self.other is not None:
                view = set(self.view_cells())
                if self.other_prev is not None and self.other_prev in view:
                    m[5, self.other_prev[1], self.other_prev[0]] = 0.5
                if self.other in view:
                    m[5, self.other[1], self.other[0]] = 1.0
            return m
    return Social


SocialWorld = social_world(w3r.MeaningWorld)
SocialBump = v28.make_bump_world(SocialWorld)


def bfs_first(walls_fn, start, goals):
    return W.bfs_path(walls_fn, start, goals)


class Demo:
    """A demonstrator for one relocation: kind 'knower' (to the moved patch, then cycling its cells) or 'naive' (to
    the old place, then wandering). Moves after Bob's step; seen through channel 6; never eats; never blocks."""
    CYCLE = ((0, 0), (1, 0), (1, 1), (0, 1))

    def __init__(self, w, kind, ev, old, rng):
        self.kind, self.rng, self.left = kind, rng, CFG["W"]
        self.target = ev[2] if kind == "knower" else old
        self.arrived = False
        x0, y0 = w.pos
        cand = [(x, y) for y in range(N) for x in range(N) if not w.walls[y, x] and (x, y) != w.pos
                and abs(x - x0) + abs(y - y0) <= NEAR]
        self.pos = cand[int(rng.integers(len(cand)))]

    def step(self, w):
        tx, ty = self.target
        block = [(tx + dx, ty + dy) for dx, dy in self.CYCLE]
        free = lambda c: 0 <= c[0] < N and 0 <= c[1] < N and not w.walls[c[1], c[0]]   # noqa: E731
        if self.pos in block and (self.kind == "knower" or not self.arrived):
            self.arrived = True
        if self.kind == "knower" and self.pos in block:
            nxt = block[(block.index(self.pos) + 1) % 4]
            a = W.bfs_path(free, self.pos, [nxt])
        elif self.kind == "naive" and self.arrived:
            opts = [d for d in range(4) if free((self.pos[0] + W.MOVES[d][0], self.pos[1] + W.MOVES[d][1]))]
            a = opts[int(self.rng.integers(len(opts)))] if opts else 4
        else:
            a = W.bfs_path(free, self.pos, block)
        if a is not None and a != 4:
            nx, ny = self.pos[0] + W.MOVES[a][0], self.pos[1] + W.MOVES[a][1]
            if 0 <= nx < N and 0 <= ny < N and not w.walls[ny, nx]:
                return (nx, ny)
        return self.pos


class Life:
    """One life with demonstrators: spawns one after each relocation (kind by arm), moves it, removes it after W."""

    def __init__(self, w, kind, rng):
        self.w, self.kind, self.rng, self.demo, self.n_ev = w, kind, rng, None, 0

    def after_step(self):
        w = self.w
        if self.kind is not None and len(w.events) > self.n_ev:                 # a patch moved this step
            ev = w.events[-1]
            self.demo = Demo(w, self.kind, ev, w.old_corners[-1], self.rng)
            w.other, w.other_prev = self.demo.pos, None
        self.n_ev = len(w.events)
        if self.demo is not None:
            if self.demo.left <= 0:
                self.demo, w.other, w.other_prev = None, None, None
            else:
                nxt = self.demo.step(w)
                w.other_prev, w.other = self.demo.pos, nxt
                self.demo.pos = nxt
                self.demo.left -= 1

    def in_view(self):
        return self.w.other is not None and self.w.other in set(self.w.view_cells())


def configure(arm, seed, bumps):
    w3r.configure("RM", seed)
    w3p.LEARN.update(net=None, rows=[], ys=[], balanced=True)
    W.World = SocialBump if bumps else SocialWorld
    W.World.SOC["see"] = ARMS[arm][0]


def set_window():
    CFG["W"] = int(json.loads((OUT / "pilot" / "window.json").read_text())["W"])


def home_brain(seed):
    with np.load(S5 / f"C_CS_{seed}.npz") as z:
        p5 = {k: z[k].copy() for k in z.files}
    return MoveVIN6.from5(p5)


def imitate(net, m, lev, cell, a, wt):
    fw = net.plan(np.asarray(m)[None], np.asarray(lev, float)[None])
    rows = np.array([cell[1] * N + cell[0]])
    z, _ = net.head(fw, rows)
    pi = B.softmax(z[0])
    d = pi.copy()
    d[a] -= 1.0
    net.apply(net.backprop(fw, rows, (d * wt)[None], np.zeros(1)))


def reveal(w, corner):
    """EXPOSED: the moved patch's cells written into the map memory as if seen now (training only)."""
    for cx, cy in W.block_cells(corner):
        w.m_seen[cy, cx] = True
        w.m_wall[cy, cx] = bool(w.walls[cy, cx])
        w.m_food[cy, cx] = w.food_full((cx, cy))
        w.m_shelter[cy, cx] = (cx, cy) == w.shelter
        w.m_last[cy, cx] = w.t


# ---------------------------------------------------------------- the adult phase (V2-15's loop, with the others)
def adult(arm, seed, steps=ADULT_STEPS):
    set_window()
    out = OUT / "adult"
    out.mkdir(parents=True, exist_ok=True)
    if (out / f"{arm}_{seed}.npz").exists():
        return
    net = home_brain(seed)
    configure(arm, seed, bumps=True)
    w3p.LEARN.update(on=True, net=net, rows=[], ys=[], balanced=True, steps=0)
    yoke = json.loads((out / f"yoke_COPY_{seed}.json").read_text()) if arm == "EXPOSED" else None
    log_yoke = {} if arm == "COPY" else None
    rng = np.random.default_rng([SEED0, seed, 7])
    kind, teach = ARMS[arm][1], ARMS[arm][2]
    total, life, copies, t0, log = 0, 0, 0, time.time(), []
    try:
        while total < steps:
            life += 1
            ls = ADULT_LANDS + 1000 * seed + life
            w = W.World(W.make_land(ls), R3.regrowth())
            lf = Life(w, kind, np.random.default_rng([SEED0, ls, 9]))
            rfx = w3m.Reflex()
            seg = {"maps": [], "levels": [], "cells": [], "acts": [], "rews": []}
            while not w.done() and total < steps:
                m, lev, cell = w.obs_map(), R3.levels(w, "D3"), w.pos
                a_net, _, _ = net.act(m, lev, cell, rng)
                a = rfx.act(w, a_net)
                if teach and total % COPY_EVERY == 0 and lf.in_view():
                    ta = W.bfs_path(lambda c: not w.m_wall[c[1], c[0]], w.pos, [w.other])
                    if ta is not None:
                        imitate(net, m, lev, cell, ta, COPY_W)
                        copies += 1
                d0 = w.drive()
                cur, _ = w.step(a)
                lf.after_step()
                if yoke is not None:
                    for k, ev in enumerate(w.events):
                        off = yoke.get(f"{ls}:{k}")
                        if off is not None and w.t == ev[0] + off:
                            reveal(w, ev[2])
                r = R3.reward("D3", d0, w.drive(), cur, w.dead)
                for k2, x in (("maps", m), ("levels", lev), ("cells", cell), ("acts", a), ("rews", r)):
                    seg[k2].append(x)
                total += 1
                if len(seg["acts"]) == B.SEG or w.done() or total >= steps:
                    if w.dead or w.t >= W.LIFE:
                        G = 0.0
                    else:
                        _, _, G = net.act(w.obs_map(), R3.levels(w, "D3"), w.pos, rng)
                    rets = []
                    for rr in reversed(seg["rews"]):
                        G = rr + GAMMA * G
                        rets.append(G)
                    net.update(seg["maps"], seg["levels"], seg["cells"], seg["acts"], rets[::-1])
                    seg = {k3: [] for k3 in seg}
            if log_yoke is not None:
                for k, ev in enumerate(w.events):
                    if ev[3] is not None:
                        log_yoke[f"{ls}:{k}"] = int(ev[3] - ev[0])
            if life % 50 == 0 or total >= steps:
                log.append({"step": total, "life": life, "copies": copies, "ch6_norm": float(sum(np.abs(net.p[k][0, 5]).sum() for k in LEV + ("Wp",)
                                           if net.p[k].shape[1] > 5)),
                    "seconds": round(time.time() - t0)})
                print(json.dumps(log[-1]), flush=True)
    finally:
        w3p.LEARN.update(on=False, net=None, rows=[], ys=[])
    np.savez(out / f"{arm}_{seed}.npz", **net.p)
    if log_yoke is not None:
        (out / f"yoke_COPY_{seed}.json").write_text(json.dumps(log_yoke))
    (out / f"trainlog_{arm}_{seed}.json").write_text(json.dumps({"log": log, "lives": life, "copies": copies,
                                                                "W": CFG["W"], "machine": host()}))
    print("adult done", arm, seed, flush=True)


# ---------------------------------------------------------------- tests (learning and teaching off)
def test_life(net, ls, kind, see):
    """One fresh-land life; per relocation: first discovery, meals from the moved patch with the demonstrator present
    (the window) and after it left (until that patch's next relocation or the end of life)."""
    w = W.World(W.make_land(ls), R3.regrowth())
    W.World.SOC["see"] = see
    rng = np.random.default_rng(ls)
    lf = Life(w, kind, np.random.default_rng([SEED0, ls, 9]))
    rfx = w3m.Reflex()
    meals = []                                                     # (t, cell)
    while not w.done():
        a = rfx.act(w, net.act(w.obs_map(), R3.levels(w, "D3"), w.pos, rng)[0])
        _, ate = w.step(a)
        if ate:
            meals.append((w.t, w.pos))
        lf.after_step()
    evs = []
    for k, ev in enumerate(w.events):
        t0, i, corner = ev[0], ev[1], ev[2]
        nxt = [e[0] for e in w.events[k + 1:] if e[1] == i]
        end = min(nxt) if nxt else w.t
        cells = set(W.block_cells(corner))
        win = t0 + CFG["W"]
        evs.append({"t": t0, "patch": i, "found": None if ev[3] is None else ev[3] - t0,
                    "meals_present": sum(1 for t, c in meals if t0 < t <= min(win, end) and c in cells),
                    "meals_after": sum(1 for t, c in meals if win < t <= end and c in cells),
                    "after_len": max(0, end - win)})
    return {"land": ls, "survived": float(w.t >= W.LIFE and not w.dead), "t": w.t, "events": evs}


def test(arm, seed, brain=None, ch6_off=False):
    set_window()
    d = OUT / "test"
    d.mkdir(parents=True, exist_ok=True)
    label = (brain or arm) + ("-CH6OFF" if ch6_off else "")
    path = d / f"{label}_{seed}.json"
    if path.exists():
        return
    if brain == "HOME":
        net = home_brain(seed)
    else:
        net = MoveVIN6.__new__(MoveVIN6)
        with np.load(OUT / "adult" / f"{arm}_{seed}.npz") as z:
            net.p = {k: z[k].copy() for k in z.files}
        net.fixed_map, net.frozen = False, set()
    configure(arm, seed, bumps=False)
    kind = "naive" if arm == "NAIVE" else "knower"              # tests: the knower for every arm but NAIVE
    see = ARMS[arm][0] and not ch6_off
    lives = [test_life(net, ls, kind, see) for ls in TEST_LANDS]
    W.World.SOC["see"] = False
    olds = [test_life(net, ls, None, False)["survived"] for ls in OLD_LANDS]
    path.write_text(json.dumps({"label": label, "seed": seed, "W": CFG["W"], "lives": lives,
                                "old_survival": float(np.mean(olds)), "machine": host()}))
    print("test", label, seed, flush=True)


def pilot(seed):
    """ALONE's first-discovery times of moved patches on the test lands (the childhood brain, no others)."""
    d = OUT / "pilot"
    d.mkdir(parents=True, exist_ok=True)
    CFG["W"] = 10 ** 6
    net = home_brain(seed)
    configure("ALONE", seed, bumps=False)
    found = []
    for ls in TEST_LANDS:
        r = test_life(net, ls, None, False)
        found += [e["found"] for e in r["events"]]
    (d / f"pilot_{seed}.json").write_text(json.dumps({"seed": seed, "found": found, "machine": host()}))
    print("pilot", seed, flush=True)


def job(arm, seed):
    adult(arm, seed)
    test(arm, seed)
    if arm == "COPY":
        test(arm, seed, ch6_off=True)
    print("job done", arm, seed, flush=True)


if __name__ == "__main__":
    a = sys.argv
    {"adult": lambda: adult(a[2], int(a[3])), "test": lambda: test(a[2], int(a[3])),
     "pilot": lambda: pilot(int(a[2])), "job": lambda: job(a[2], int(a[3]))}[a[1]]()
