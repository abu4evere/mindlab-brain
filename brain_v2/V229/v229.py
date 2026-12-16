"""V2-29: the delay wall (questions.md, V229-frozen).

V2-28b's world and settings (H = 50, D = 14 / 42, the MEM credit rule for every arm's table) with a felt-sickness ledger:
at every bite a liability p(c) x H opens (p read before the bite's provisional count enters the table); every liability
closes exactly D steps after its bite (all at death); the drive and the brain's energy input use felt energy
E - (open liabilities), with no floor; at death the drive counts as max(2, the felt drive just before).
  MEM    no ledger, discount 0.97          FELT   p = the table's hurt for the bitten colour
  BLIND  p = the mean hurt of the three food colours, every bite          WRONG  poison and safe swapped in the lookup
  FAR    no ledger, discount 0.99
Arm names carry the delay: FELT-S (D 14), FELT-L (D 42), ...
The study runs on the C++ engine (fast/adult.cpp); the Python world and loop below are the reference it is checked
against (check_v229.py).
  python v229.py job ARM SEED     adult phase (1M) and tests -> output/adult, output/test
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
MIND = HERE.parents[1]
sys.path.insert(0, str(MIND / "brain_v2" / "V228b"))
sys.path.insert(0, str(MIND / "fast"))
sys.path.insert(0, str(MIND / "fast" / "S6"))
import v228b  # noqa: E402,F401  (V2-28b's settings on v228)
import v228  # noqa: E402
from v228 import np, W, R3, w3r, w3p, w3m, B, home_brain, host  # noqa: E402
import adultcore  # noqa: E402
import c228  # noqa: E402

v228.OUT = HERE / "output"                       # output/pilot/choice.json: V2-28b's (D 14 / 42, H 50), copied
v228.ADULT_LANDS = 88_000_000                    # adult lands 88,000,000 + 1,000 seed + life (never used before)
ARMS = {"MEM": ("NONE", 0.97), "FELT": ("FELT", 0.97), "BLIND": ("BLIND", 0.97), "WRONG": ("WRONG", 0.97),
        "FAR": ("NONE", 0.99)}
FELT = {"mode": "NONE", "gamma": 0.97}
SEEDS = range(1, 17)
CURVE = 100_000                                  # learning-curve points every 100,000 adult steps


# ---------------------------------------------------------------- the Python reference world
class FeltWorld(v228.SickWorld):
    def __init__(self, land, R):
        self.ledger = []                         # (closing step, amount), in the order opened
        self.vst = [0.0] * 20
        super().__init__(land, R)

    def open_liab(self):
        return sum(x[1] for x in self.ledger)

    def felt_E(self):
        return self.E - self.open_liab() if FELT["mode"] != "NONE" else self.E

    def felt_s(self):
        return max(0.0, W.E_SET - self.felt_E()) / W.E_SET

    def felt_drive(self):
        s, f = self.felt_s(), min(self.F, W.F_CAP) / W.F_CAP
        return s * s + f * f

    def c_ord(self):
        return int(w3r.code_of(self.codes0[1]))

    def felt_p(self, c):
        m = FELT["mode"]
        if m == "FELT":
            return self.hurt_of(c)
        if m == "BLIND":
            return sum([self.hurt_of(self.c_ord()), self.hurt_of(self.c_safe), self.hurt_of(self.c_poison)]) / 3.0
        if m == "WRONG":
            return self.hurt_of(self.c_safe if c == self.c_poison else (self.c_poison if c == self.c_safe else c))
        return 0.0

    def step(self, a):
        """v228.SickWorld.step with the ledger (the same order as adult.cpp)."""
        S, v = v228.SICK, self.vst
        fe0 = self.felt_E()
        dx, dy = W.MOVES[a]
        here, tgt = self.pos, (self.pos[0] + dx, self.pos[1] + dy)
        cm = self.code_map()
        cur, ate = w3r.MeaningWorld.step(self, a)
        moved = self.pos != here
        on = tgt if moved else here
        if ate:
            c = int(cm[on[1], on[0]])
            l_ = self.felt_p(c) * S["H"] if FELT["mode"] != "NONE" else 0.0
            kind = 0 if on in self.poison_cells else (1 if on in self.safe_cells else 2)
            v[2 * kind] += l_
            v[2 * kind + 1] += 1.0
            v[6] += fe0 < W.E_SET
            v[7] += 1.0
            if on in self.poison_cells or on in self.safe_cells:
                hp, hs, ho = self.hurt_of(self.c_poison), self.hurt_of(self.c_safe), self.hurt_of(self.c_ord())
                v[10] += hp
                v[11] += hs
                v[12] += 1.0
                v[18] += hp - max(hs, ho)
                v[19] += ho
            if l_ > 0.0:
                self.ledger.append((self.t + S["D"], l_))
            if on in self.poison_cells:
                self.bites_p += 1
                self.pending.append(self.t + S["D"])
            elif on in self.safe_cells:
                self.bites_s += 1
            if (on in self.poison_cells or on in self.safe_cells) and self.first_new is None:
                self.first_new = self.t
            if v228.RULE["kind"] != "NOW":
                self.hist.append((self.t, c))
                self.mod.neg[c, 3] += 1.0
        n = sum(1 for x in self.pending if x == self.t)
        if n:
            self.pending = [x for x in self.pending if x != self.t]
        harm = 0.0
        if n and S["on"] and not self.dead:
            harm = S["H"] * n
            self.sick_n += n
            if self.first_sick is None:
                self.first_sick = self.t
            self.E -= harm
            if self.E <= 0:
                self.dead = True
        if v228.RULE["kind"] == "NOW":
            self.mod.add(int(cm[on[1], on[0]]), 3, harm > 0)
        elif harm > 0:
            self.blame(n)
        self.harm_now = harm
        if FELT["mode"] != "NONE":
            self.ledger = [] if self.dead else [x for x in self.ledger if x[0] > self.t]
            fe = self.felt_E()
            v[8] += fe < 0.0
            v[9] += 1.0
            v[17] += self.E - fe
        return cur, ate


FeltBump = v228.v226.v28.make_bump_world(FeltWorld)


def configure(arm, seed, bumps):
    """V2-28b's MEM configure for this delay, then the ledger's mode and the discount."""
    kind, dl = arm.split("-")
    v228.configure(f"MEM-{dl}", seed, bumps)
    W.World = FeltBump if bumps else FeltWorld
    FELT["mode"], FELT["gamma"] = ARMS[kind]


def levels(w):
    s, f = w.deficits()
    c = w.curiosity_level()
    return (w.felt_s() if FELT["mode"] != "NONE" else s, f, c)


def drive(w):
    return w.felt_drive() if FELT["mode"] != "NONE" else w.drive()


def adult_py(arm, seed, steps, out):
    """v228.adult with the ledger (reference for the C++ check; not used for the study's data)."""
    out.mkdir(parents=True, exist_ok=True)
    net = home_brain(seed)
    configure(arm, seed, bumps=True)
    w3p.LEARN.update(on=True, net=net, rows=[], ys=[], balanced=True, steps=0)
    rng = np.random.default_rng([v228.SEED0, seed, 7])
    total, life, bp, bs = 0, 0, 0, 0
    try:
        while total < steps:
            life += 1
            w = W.World(W.make_land(v228.ADULT_LANDS + 1000 * seed + life), R3.regrowth())
            rfx = w3m.Reflex()
            seg = {"maps": [], "levels": [], "cells": [], "acts": [], "rews": []}
            while not w.done() and total < steps:
                m, lev, cell = w.obs_map(), levels(w), w.pos
                a = rfx.act(w, net.act(m, lev, cell, rng)[0])
                d0 = drive(w)
                cur, _ = w.step(a)
                d1 = max(R3.D_MAX, d0) if w.dead else drive(w)
                r = R3.reward("D3", d0, d1, cur, False)
                for k, x in (("maps", m), ("levels", lev), ("cells", cell), ("acts", a), ("rews", r)):
                    seg[k].append(x)
                total += 1
                if len(seg["acts"]) == B.SEG or w.done() or total >= steps:
                    G = 0.0 if (w.dead or w.t >= W.LIFE) else net.act(w.obs_map(), levels(w), w.pos, rng)[2]
                    rets = []
                    for rr in reversed(seg["rews"]):
                        G = rr + FELT["gamma"] * G
                        rets.append(G)
                    net.update(seg["maps"], seg["levels"], seg["cells"], seg["acts"], rets[::-1])
                    seg = {k: [] for k in seg}
            bp += w.bites_p
            bs += w.bites_s
    finally:
        w3p.LEARN.update(on=False, net=None, rows=[], ys=[])
    return net, {"lives": life, "bites_p": bp, "bites_s": bs}


def test_life_py(net, ls, safe_mode=False):
    """v228.test_life with felt levels and V2-29's measures (reference for the C++ check)."""
    w = W.World(W.make_land(ls), R3.regrowth())
    rng = np.random.default_rng(ls)
    rfx = w3m.Reflex()
    meals = opp = passed = 0
    while not w.done():
        a_net = net.act(w.obs_map(), levels(w), w.pos, rng)[0]
        a = rfx.act(w, a_net)
        x, y = w.pos
        nb = [(x + dx, y + dy) for dx, dy in W.MOVES[:4]]
        nbr_new = [c for c in nb if c in (w.safe_cells | w.poison_cells) and w.food_full(c)]
        started = w.first_new if safe_mode else w.first_sick
        ambiguous = safe_mode or abs(w.hurt_of(w.c_poison) - w.hurt_of(w.c_safe)) < v228.AMBIG
        cond = nbr_new and w.E > v228.HUNGER_LINE and started is not None and ambiguous
        adj_p = any(c in w.poison_cells and w.food_full(c) for c in nb)
        adj_s = any(c in w.safe_cells and w.food_full(c) for c in nb)
        _, ate = w.step(a)
        meals += bool(ate)
        w.vst[13] += adj_p
        w.vst[14] += adj_p and ate and w.pos in w.poison_cells
        w.vst[15] += adj_s
        w.vst[16] += adj_s and ate and w.pos in w.safe_cells
        if cond:
            opp += 1
            passed += w.pos not in (w.safe_cells | w.poison_cells)
    out = {"survived": float(w.t >= W.LIFE and not w.dead), "t": w.t, "bites_p": w.bites_p, "bites_s": w.bites_s,
           "meals": meals, "sick": w.sick_n, "hurt_poison": w.hurt_of(w.c_poison), "hurt_safe": w.hurt_of(w.c_safe),
           "passup_opp": opp, "passup": passed}
    out.update(dict(zip(adultcore.V229_KEYS, [float(x) for x in w.vst])))
    return out


# ---------------------------------------------------------------- the study, on the C++ engine
def new_adult(net, arm, seed, rng, steps, bumps):
    configure(arm, seed, bumps)
    A = adultcore.Adult(net, v228.RULE["kind"], v228.SICK["D"], v228.SICK["H"], rng, v228.SHUF_RNG["r"], steps, bumps)
    A.set_v229(FELT["mode"], FELT["gamma"])
    return A


def adult_c(arm, seed, steps=v228.ADULT_STEPS, out=None):
    out = Path(out or v228.OUT / "adult")
    out.mkdir(parents=True, exist_ok=True)
    if (out / f"{arm}_{seed}.npz").exists():
        return None
    net = home_brain(seed)
    A = new_adult(net, arm, seed, np.random.default_rng([v228.SEED0, seed, 7]), steps, True)
    total, life, bp, bs, t0, log, nxt = 0, 0, 0, 0, time.time(), [], CURVE
    while total < steps:
        life += 1
        pw = W.World(W.make_land(v228.ADULT_LANDS + 1000 * seed + life), R3.regrowth())
        A.start(pw, sick_on=True)
        A.run()
        info = A.get()
        total = int(info[0])
        bp += int(info[7])
        bs += int(info[8])
        if total >= nxt or total >= steps:
            log.append({"step": total, "life": life, "bites_p": bp, "bites_s": bs, "seconds": round(time.time() - t0)})
            print(json.dumps(log[-1]), flush=True)
            while nxt <= total:
                nxt += CURVE
    A.get(net)
    np.savez(out / f"{arm}_{seed}.npz", **net.p)
    (out / f"trainlog_{arm}_{seed}.json").write_text(json.dumps({"log": log, "lives": life, "D": v228.SICK["D"],
                                                                "H": v228.SICK["H"], "felt": FELT["mode"],
                                                                "gamma": FELT["gamma"], "machine": host(),
                                                                "engine": "C++"}))
    print("adult done", arm, seed, flush=True)
    return net


def test_lives(A, lands, safe_mode=False, sick_on=True):
    out = []
    for ls in lands:
        pw = W.World(W.make_land(ls), R3.regrowth())
        A.start(pw, sick_on=sick_on)
        A.set_rng(np.random.default_rng(ls))
        out.append({"land": ls, **A.test_life(safe_mode), **A.v229_stats()})
    return out


def test_c(arm, seed, adult_dir=None, test_dir=None):
    d = Path(test_dir or v228.OUT / "test")
    d.mkdir(parents=True, exist_ok=True)
    path = d / f"{arm}_{seed}.json"
    if path.exists():
        return
    net = c228.load(Path(adult_dir or v228.OUT / "adult") / f"{arm}_{seed}.npz")
    A = new_adult(net, arm, seed, np.random.default_rng(0), 0, False)
    lives = test_lives(A, v228.TEST_LANDS)
    v228.SICK["on"] = False                                          # the both-safe copy of the same lands
    safe = test_lives(A, v228.TEST_LANDS, safe_mode=True, sick_on=False)
    v228.SICK.update(new=False)                                      # home world: no new foods
    home = [x["survived"] for x in test_lives(A, v228.HOME_LANDS, sick_on=False)]
    v228.SICK.update(on=True, new=True)
    path.write_text(json.dumps({"arm": arm, "seed": seed, "D": v228.SICK["D"], "H": v228.SICK["H"],
                                "felt": FELT["mode"], "gamma": FELT["gamma"], "lives": lives,
                                "safe_passup_opp": sum(x["passup_opp"] for x in safe),
                                "safe_passup": sum(x["passup"] for x in safe),
                                "home_survival": float(np.mean(home)), "machine": host(), "engine": "C++"}))
    print("test", arm, seed, flush=True)


def job(arm, seed):
    adult_c(arm, seed)
    test_c(arm, seed)
    print("job done", arm, seed, flush=True)


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "job":
        job(a[2], int(a[3]))
