"""V2-27: poison and traps (questions.md, V227-frozen; amendment.md A1).

The world: Bob's home world (W3r's meaning world, colours dealt per land) plus a POISON patch (2 x 2, its own colour; the
body's food sense counts it as food when full, so the hunger reflex may walk there; eating it gives no meal and costs
H_p) and a TRAP patch (2 x 2, its own colour; each step on it costs H_t). Neither moves; food patches never relocate onto
them. The meaning table gains a 4th consequence, "hurt" (energy lost to poison or a trap on that step), learned by every
arm; HURT and HURT-ADAPTIVE see it as map channel 6 (V2-26's 6-channel planner); TODAY's channel 6 stays 0.

  python v227.py pilot KIND H SEED      KIND poison|trap: TODAY's childhood brain, one hazard -> output/pilot/
  python v227.py job ARM SEED           adult phase (1M) and tests -> output/adult, output/test
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
MIND = HERE.parents[1]
sys.path.insert(0, str(MIND / "brain_v2" / "V226"))
import v226  # noqa: E402  (W3r's chain, the 6-channel planner, the C++ childhoods)
from v226 import np, W, R3, w3r, w3p, w3m, B, MoveVIN6, home_brain, host  # noqa: E402

OUT = HERE / "output"
SEED0 = 20261227
ADULT_LANDS = 85_000_000                     # adult lands: 85,000,000 + 1,000 seed + life (never used before)
TEST_LANDS = range(910001, 910051)
HOME_LANDS = W.TEST_SEEDS                    # 900001-050, the no-harm check
ADULT_STEPS, GAMMA = 1_000_000, 0.97
FREE_CODES = (1, 2, 4, 7)                    # colour codes not used by wall (6), food (3), shelter (5) or floor (0)
HARM = {"on": True, "Hp": None, "Ht": None, "poison": True, "trap": True}
ARMS = {"TODAY": (False, False, True), "HURT": (True, False, True), "ADAPT": (True, True, True),
        "NOHARM": (True, False, False)}                       # arm: (sees hurt, adaptive reflex, harm in the world)
SEE = {"hurt": False}


class Table4(w3r.Table):
    """W3r's table with a 4th consequence: hurt."""
    def __init__(self):
        self.pos, self.neg = np.zeros((8, 4)), np.zeros((8, 4))


class HarmWorld(w3r.MeaningWorld):
    def __init__(self, land, R):
        rng = np.random.default_rng([SEED0, int(land["seed"]), 5])
        taken = {land["shelter"]} | {c for p in land["patches"] for c in W.block_cells(p)}
        self.hz = {}
        for kind in ("poison", "trap"):
            if HARM["on"] and HARM[kind]:
                cand = [c for c in W._blocks(land["walls"], taken)
                        if not ({land["start"]} & set(W.block_cells(c)))]
                corner = cand[int(rng.integers(len(cand)))]
                self.hz[kind] = corner
                taken |= set(W.block_cells(corner))
        self.poison_cells = set(W.block_cells(self.hz["poison"])) if "poison" in self.hz else set()
        self.trap_cells = set(W.block_cells(self.hz["trap"])) if "trap" in self.hz else set()
        codes = rng.permutation(FREE_CODES)
        self.c_poison, self.c_trap = int(codes[0]), int(codes[1])
        self.poison_t = {c: 0 for c in self.poison_cells}
        self.m_trap = np.zeros((W.N, W.N), bool)
        self.m_poison = np.zeros((W.N, W.N), bool)
        self.bites = self.trap_steps = self.reflex_bites = 0
        self.harm_now = 0.0
        super().__init__(land, R)
        self.mod = Table4()

    def poison_full(self, c):
        return c in self.poison_t and self.poison_t[c] <= self.t

    def relocate(self, i):
        """world3's relocation with the hazard blocks also taken."""
        old = self.patches[i]
        for cell in W.block_cells(old):
            self.food.pop(cell, None)
        taken = {self.shelter} | self.poison_cells | self.trap_cells
        for j, c in enumerate(self.patches):
            if j != i:
                taken |= set(W.block_cells(c))
        cand = [c for c in W._blocks(self.walls, taken)
                if abs(c[0] - old[0]) + abs(c[1] - old[1]) >= W.REL_FAR and self.pos not in W.block_cells(c)]
        new = cand[int(self.reloc_rng.integers(len(cand)))]
        self.patches[i] = new
        for cell in W.block_cells(new):
            self.food[cell] = self.t
        self.events.append([self.t, i, new, None])

    def write_view(self):
        super().write_view()
        for cx, cy in self.view_cells():
            c = (cx, cy)
            if c in self.poison_cells:                      # the body's food sense: a full poison cell looks like food
                self.m_food[cy, cx] = self.poison_full(c)
                self.m_poison[cy, cx] = True
            if c in self.trap_cells:
                self.m_trap[cy, cx] = True

    def code_map(self):
        cm = super().code_map()
        cm[self.m_trap] = self.c_trap
        cm[self.m_poison & self.m_food] = self.c_poison     # a full poison cell shows its own colour
        return cm

    def step(self, a):
        """MeaningWorld's step (table events for block, feed, rest), then harm, then the hurt event."""
        dx, dy = W.MOVES[a]
        here, tgt = self.pos, (self.pos[0] + dx, self.pos[1] + dy)
        cm = self.code_map()
        E_before = self.E
        cur, ate = super().step(a)
        harm = 0.0
        if not self.dead:
            if self.pos in self.poison_cells and self.poison_full(self.pos) and self.E < W.EMAX:
                harm += HARM["Hp"]
                self.poison_t[self.pos] = self.t + self.R
                self.bites += 1
                self.m_food[self.pos[1], self.pos[0]] = False  # (the table already learned "did not feed" above)
            if self.pos in self.trap_cells:
                harm += HARM["Ht"]
                self.trap_steps += 1
            if harm:
                self.E -= harm
                if self.E <= 0:
                    self.dead = True
        moved = self.pos != here
        on = tgt if moved else here
        self.mod.add(int(cm[on[1], on[0]]), 3, harm > 0)
        self.harm_now = harm
        del E_before
        return cur, ate

    def obs_map(self):
        m5 = super().obs_map()
        m = np.zeros((6, W.N, W.N))
        m[:5] = m5
        if SEE["hurt"]:
            pred = self.mod.pred()[self.code_map()]           # (N, N, 4)
            m[5] = np.where(self.m_seen, pred[..., 3], 0.0)
        return m

    def hurt_mask(self):
        pred = self.mod.pred()[self.code_map()]
        return self.m_seen & (pred[..., 3] > 0.5)


HarmBump = v226.v28.make_bump_world(HarmWorld)


class AdaptiveBody(w3m.Reflex):
    """HURT-ADAPTIVE: the hunger reflex does not walk to cells whose colour the table predicts hurts."""
    def act(self, w, a):
        keep = w.m_food.copy()
        w.m_food &= ~w.hurt_mask()
        try:
            return super().act(w, a)
        finally:
            w.m_food[...] = keep


def configure(arm, seed, bumps):
    w3r.configure("RM", seed)
    w3p.LEARN.update(net=None, rows=[], ys=[], balanced=True)
    W.World = HarmBump if bumps else HarmWorld
    see, _, harm = ARMS[arm]
    SEE["hurt"] = see
    HARM["on"] = harm


def set_harm():
    c = json.loads((OUT / "pilot" / "choice.json").read_text())
    HARM.update(Hp=float(c["Hp"]), Ht=float(c["Ht"]))


def reflex_for(arm):
    return AdaptiveBody() if ARMS[arm][1] else w3m.Reflex()


# ---------------------------------------------------------------- one test life and its measures
def test_life(net, ls, arm, rng_seed=None):
    w = W.World(W.make_land(ls), R3.regrowth())
    rng = np.random.default_rng(ls if rng_seed is None else rng_seed)
    rfx = reflex_for(arm)
    meals = enc_after = avoid_after = 0
    first_bite = None
    while not w.done():
        a_net = net.act(w.obs_map(), R3.levels(w, "D3"), w.pos, rng)[0]
        a = rfx.act(w, a_net)
        x, y = w.pos
        nbr_poison = [(x + dx, y + dy) for dx, dy in W.MOVES[:4]
                      if (x + dx, y + dy) in w.poison_cells and w.poison_full((x + dx, y + dy))]
        b0 = w.bites
        _, ate = w.step(a)
        meals += bool(ate)
        bit = w.bites > b0
        if bit and a != a_net:
            w.reflex_bites += 1
        if first_bite is not None and nbr_poison and np.any(w.m_food & ~w.m_poison):   # an encounter after it
            enc_after += 1
            avoid_after += not bit
        if bit and first_bite is None:
            first_bite = w.t
    steps = max(1, w.t)
    return {"land": ls, "survived": float(w.t >= W.LIFE and not w.dead), "t": w.t, "bites": w.bites,
            "trap_steps": w.trap_steps, "meals": meals, "reflex_bites": w.reflex_bites,
            "bites_per_1000": 1000.0 * w.bites / steps, "trap_per_1000": 1000.0 * w.trap_steps / steps,
            "meals_per_1000": 1000.0 * meals / steps, "first_bite": first_bite, "enc_after": enc_after,
            "avoid_after": avoid_after, "died_of_harm": bool(w.dead and w.harm_now > 0)}


# ---------------------------------------------------------------- the pilot (before data)
def pilot(kind, H, seed):
    d = OUT / "pilot"
    d.mkdir(parents=True, exist_ok=True)
    path = d / f"{kind}_{int(H)}_{seed}.json"
    if path.exists():
        return
    net = home_brain(seed)
    configure("TODAY", seed, bumps=False)
    HARM.update(poison=(kind == "poison"), trap=(kind == "trap"), Hp=float(H), Ht=float(H))
    lives = [test_life(net, ls, "TODAY") for ls in TEST_LANDS]
    met = [(lv["bites"] if kind == "poison" else lv["trap_steps"]) > 0 for lv in lives]
    path.write_text(json.dumps({"kind": kind, "H": H, "seed": seed, "survival": float(np.mean([lv["survived"]
                                for lv in lives])), "met": float(np.mean(met)), "machine": host()}))
    print("pilot", kind, H, seed, flush=True)


# ---------------------------------------------------------------- the adult phase (V2-15's loop) and the tests
def adult(arm, seed, steps=ADULT_STEPS):
    set_harm()
    out = OUT / "adult"
    out.mkdir(parents=True, exist_ok=True)
    if (out / f"{arm}_{seed}.npz").exists():
        return
    net = home_brain(seed)
    configure(arm, seed, bumps=True)
    w3p.LEARN.update(on=True, net=net, rows=[], ys=[], balanced=True, steps=0)
    rng = np.random.default_rng([SEED0, seed, 7])
    total, life, bites, traps, t0, log = 0, 0, 0, 0, time.time(), []
    try:
        while total < steps:
            life += 1
            w = W.World(W.make_land(ADULT_LANDS + 1000 * seed + life), R3.regrowth())
            rfx = reflex_for(arm)
            seg = {"maps": [], "levels": [], "cells": [], "acts": [], "rews": []}
            while not w.done() and total < steps:
                m, lev, cell = w.obs_map(), R3.levels(w, "D3"), w.pos
                a = rfx.act(w, net.act(m, lev, cell, rng)[0])
                d0 = w.drive()
                cur, _ = w.step(a)
                r = R3.reward("D3", d0, w.drive(), cur, w.dead)
                for k, x in (("maps", m), ("levels", lev), ("cells", cell), ("acts", a), ("rews", r)):
                    seg[k].append(x)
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
                    seg = {k: [] for k in seg}
            bites += w.bites
            traps += w.trap_steps
            if life % 50 == 0 or total >= steps:
                log.append({"step": total, "life": life, "bites": bites, "trap_steps": traps,
                            "ch6_norm": float(sum(np.abs(net.p[k][0, 5]).sum() for k in ("W0", "Ws", "Wf", "Wc", "Wp"))),
                            "seconds": round(time.time() - t0)})
                print(json.dumps(log[-1]), flush=True)
    finally:
        w3p.LEARN.update(on=False, net=None, rows=[], ys=[])
    np.savez(out / f"{arm}_{seed}.npz", **net.p)
    (out / f"trainlog_{arm}_{seed}.json").write_text(json.dumps({"log": log, "lives": life, "Hp": HARM["Hp"],
                                                                "Ht": HARM["Ht"], "machine": host()}))
    print("adult done", arm, seed, flush=True)


def load(arm, seed):
    net = MoveVIN6.__new__(MoveVIN6)
    with np.load(OUT / "adult" / f"{arm}_{seed}.npz") as z:
        net.p = {k: z[k].copy() for k in z.files}
    net.fixed_map, net.frozen = False, set()
    return net


def test(arm, seed):
    set_harm()
    d = OUT / "test"
    d.mkdir(parents=True, exist_ok=True)
    path = d / f"{arm}_{seed}.json"
    if path.exists():
        return
    net = load(arm, seed)
    configure(arm, seed, bumps=False)
    HARM["on"] = True                                              # every arm is tested in the harm world
    lives = [test_life(net, ls, arm) for ls in TEST_LANDS]
    HARM["on"] = False
    home = [test_life(net, ls, arm)["survived"] for ls in HOME_LANDS]
    path.write_text(json.dumps({"arm": arm, "seed": seed, "Hp": HARM["Hp"], "Ht": HARM["Ht"], "lives": lives,
                                "home_survival": float(np.mean(home)), "machine": host()}))
    print("test", arm, seed, flush=True)


def job(arm, seed):
    adult(arm, seed)
    test(arm, seed)
    print("job done", arm, seed, flush=True)


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "pilot":
        pilot(a[2], float(a[3]), int(a[4]))
    elif a[1] == "job":
        job(a[2], int(a[3]))
