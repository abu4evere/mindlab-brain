"""V2-28: delayed poison (questions.md, V228-frozen).

The world: Bob's home world (W3r's meaning world, colours dealt per land) plus two fixed 2 x 2 food patches with their
own colours: SAFE (an ordinary meal) and POISON (the same meal, then H energy lost D steps after each bite). Both sit in
the world's food store (so they feed, regrow, and the body's food sense and the hunger reflex treat them as food); food
patches never relocate onto them. The meaning table's 4th consequence "hurt" is seen by every arm as map channel 6; the
arms differ only in how a sickness is credited:
  NOW   V2-27's rule: each step the colour of the cell stood on gets "hurt" if sickness struck that step, else "not hurt".
  MEM   a fading trace of colours EATEN (x 0.98 per step, bites older than 200 steps dropped); a sickness's blame is split
        by trace weight; stored per bite (blame / bites), so later clean bites dilute a wrong blame.
  SHUF  MEM's per-bite store, the blame of each sickness going to a colour drawn (seeded) from all of this life's bites.
Arm names carry the delay: NOW-S, MEM-L, ... (S = D_short, L = D_long, from the pilot).
  python v228.py imi SEED            pilot 1: inter-meal intervals (poison harmless) -> output/pilot/imi_SEED.json
  python v228.py choose1             -> output/pilot/delays.json (IMI, Ds, Dl)
  python v228.py harm H SEED         pilot 2 at D_long -> output/pilot/harm_H_SEED.json
  python v228.py choose2             -> output/pilot/choice.json (Ds, Dl, H)
  python v228.py job ARM SEED        adult phase (1M) and tests -> output/adult, output/test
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
SEED0 = 20261228
ADULT_LANDS = 86_000_000                     # adult lands: 86,000,000 + 1,000 seed + life (never used before)
TEST_LANDS = range(910001, 910051)
HOME_LANDS = W.TEST_SEEDS                    # 900001-050, the home world (no new foods)
ADULT_STEPS, GAMMA = 1_000_000, 0.97
FREE_CODES = (1, 2, 4, 7)
LAM, CAP = 0.98, 200
HUNGER_LINE, AMBIG = 80.0, 0.3
SICK = {"on": True, "new": True, "D": None, "H": None}
RULE = {"kind": "NOW"}
SHUF_RNG = {"r": None}


class Table4(w3r.Table):
    """W3r's table with a 4th consequence: hurt."""
    def __init__(self):
        self.pos, self.neg = np.zeros((8, 4)), np.zeros((8, 4))


class SickWorld(w3r.MeaningWorld):
    def __init__(self, land, R):
        rng = np.random.default_rng([SEED0, int(land["seed"]), 5])
        taken = {land["shelter"]} | {c for p in land["patches"] for c in W.block_cells(p)}
        self.newp = {}
        if SICK["new"]:
            for kind in ("safe", "poison"):
                cand = [c for c in W._blocks(land["walls"], taken) if not ({land["start"]} & set(W.block_cells(c)))]
                corner = cand[int(rng.integers(len(cand)))]
                self.newp[kind] = corner
                taken |= set(W.block_cells(corner))
        self.safe_cells = set(W.block_cells(self.newp["safe"])) if "safe" in self.newp else set()
        self.poison_cells = set(W.block_cells(self.newp["poison"])) if "poison" in self.newp else set()
        codes = rng.permutation(FREE_CODES)
        self.c_safe, self.c_poison = int(codes[0]), int(codes[1])
        self.m_safe = np.zeros((W.N, W.N), bool)
        self.m_poisonp = np.zeros((W.N, W.N), bool)
        self.pending = []                                  # steps at which a sickness strikes
        self.hist = []                                     # (step, colour) of every bite this life
        self.bites_p = self.bites_s = self.sick_n = 0
        self.harm_now = 0.0
        self.first_sick = None
        self.first_new = None
        super().__init__(land, R)
        for c in self.safe_cells | self.poison_cells:
            self.food[c] = 0
        self.write_view()
        self.mod = Table4()

    def relocate(self, i):
        """world3's relocation with the new patches also taken."""
        old = self.patches[i]
        for cell in W.block_cells(old):
            self.food.pop(cell, None)
        taken = {self.shelter} | self.safe_cells | self.poison_cells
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
            if (cx, cy) in self.safe_cells:
                self.m_safe[cy, cx] = True
            if (cx, cy) in self.poison_cells:
                self.m_poisonp[cy, cx] = True

    def code_map(self):
        cm = super().code_map()
        cm[self.m_safe & self.m_food] = self.c_safe
        cm[self.m_poisonp & self.m_food] = self.c_poison
        return cm

    # ---- the credit rules (MEM, SHUF) ------------------------------------------------------------------------
    def trace(self):
        """{colour: sum of 0.98^(age) over this life's bites in the last 200 steps}."""
        tr = {}
        for tb, c in self.hist:
            age = self.t - tb
            if age <= CAP:
                tr[c] = tr.get(c, 0.0) + LAM ** age
        return tr

    def blame(self, n):
        """n sickness events this step: move blame from 'not hurt' to 'hurt' per bite."""
        for _ in range(n):
            if RULE["kind"] == "MEM":
                tr = self.trace()
                tot = sum(tr.values())
                if tot <= 0:
                    continue
                share = {c: v / tot for c, v in tr.items()}
            else:
                if not self.hist:
                    continue
                c = self.hist[int(SHUF_RNG["r"].integers(len(self.hist)))][1]
                share = {c: 1.0}
            for c, w in share.items():
                self.mod.pos[c, 3] += w
                self.mod.neg[c, 3] = max(0.0, self.mod.neg[c, 3] - w)

    def step(self, a):
        dx, dy = W.MOVES[a]
        here, tgt = self.pos, (self.pos[0] + dx, self.pos[1] + dy)
        cm = self.code_map()
        cur, ate = super().step(a)
        moved = self.pos != here
        on = tgt if moved else here
        if ate:
            c = int(cm[on[1], on[0]])
            if on in self.poison_cells:
                self.bites_p += 1
                self.pending.append(self.t + SICK["D"])
            elif on in self.safe_cells:
                self.bites_s += 1
            if (on in self.poison_cells or on in self.safe_cells) and self.first_new is None:
                self.first_new = self.t
            if RULE["kind"] != "NOW":
                self.hist.append((self.t, c))
                self.mod.neg[c, 3] += 1.0                      # a provisional clean bite
        n = sum(1 for x in self.pending if x == self.t)
        if n:
            self.pending = [x for x in self.pending if x != self.t]
        harm = 0.0
        if n and SICK["on"] and not self.dead:
            harm = SICK["H"] * n
            self.sick_n += n
            if self.first_sick is None:
                self.first_sick = self.t
            self.E -= harm
            if self.E <= 0:
                self.dead = True
        if RULE["kind"] == "NOW":
            self.mod.add(int(cm[on[1], on[0]]), 3, harm > 0)
        elif harm > 0:                                     # only a sickness that costs energy is blamed
            self.blame(n)
        self.harm_now = harm
        return cur, ate

    def obs_map(self):
        m5 = super().obs_map()
        m = np.zeros((6, W.N, W.N))
        m[:5] = m5
        pred = self.mod.pred()[self.code_map()]
        m[5] = np.where(self.m_seen, pred[..., 3], 0.0)
        return m

    def hurt_of(self, c):
        return float(self.mod.pred()[c, 3])


SickBump = v226.v28.make_bump_world(SickWorld)


def configure(arm, seed, bumps):
    w3r.configure("RM", seed)
    w3p.LEARN.update(net=None, rows=[], ys=[], balanced=True)
    W.World = SickBump if bumps else SickWorld
    kind, dl = arm.split("-")
    RULE["kind"] = kind
    c = choice()
    SICK.update(on=True, new=True, D=int(c["Ds"] if dl == "S" else c["Dl"]), H=float(c["H"]))
    SHUF_RNG["r"] = np.random.default_rng([SEED0, seed, 11])


def choice():
    return json.loads((OUT / "pilot" / "choice.json").read_text())


# ---------------------------------------------------------------- one test life and its measures
def test_life(net, ls, rng_seed=None, safe_mode=False):
    w = W.World(W.make_land(ls), R3.regrowth())
    rng = np.random.default_rng(ls if rng_seed is None else rng_seed)
    rfx = w3m.Reflex()
    meals = opp = passed = 0
    while not w.done():
        a_net = net.act(w.obs_map(), R3.levels(w, "D3"), w.pos, rng)[0]
        a = rfx.act(w, a_net)
        x, y = w.pos
        nbr_new = [(x + dx, y + dy) for dx, dy in W.MOVES[:4]
                   if (x + dx, y + dy) in (w.safe_cells | w.poison_cells) and w.food_full((x + dx, y + dy))]
        started = w.first_new if safe_mode else w.first_sick
        ambiguous = safe_mode or abs(w.hurt_of(w.c_poison) - w.hurt_of(w.c_safe)) < AMBIG
        cond = nbr_new and w.E > HUNGER_LINE and started is not None and ambiguous
        _, ate = w.step(a)
        meals += bool(ate)
        if cond:
            opp += 1
            passed += w.pos not in (w.safe_cells | w.poison_cells)
    steps = max(1, w.t)
    return {"land": ls, "survived": float(w.t >= W.LIFE and not w.dead), "t": w.t, "bites_p": w.bites_p,
            "bites_s": w.bites_s, "meals": meals, "sick": w.sick_n,
            "poison_per_1000": 1000.0 * w.bites_p / steps, "safe_per_1000": 1000.0 * w.bites_s / steps,
            "meals_per_1000": 1000.0 * meals / steps, "sick_per_1000": 1000.0 * w.sick_n / steps,
            "hurt_poison": w.hurt_of(w.c_poison), "hurt_safe": w.hurt_of(w.c_safe),
            "passup_opp": opp, "passup": passed}


# ---------------------------------------------------------------- the pilot (before data)
def pilot_imi(seed):
    d = OUT / "pilot"
    d.mkdir(parents=True, exist_ok=True)
    path = d / f"imi_{seed}.json"
    if path.exists():
        return
    net = home_brain(seed)
    w3r.configure("RM", seed)
    W.World = SickWorld
    RULE["kind"] = "NOW"
    SICK.update(on=False, new=True, D=10 ** 9, H=0.0)
    gaps = []
    for ls in TEST_LANDS:
        w = W.World(W.make_land(ls), R3.regrowth())
        rng, rfx, last = np.random.default_rng(ls), w3m.Reflex(), None
        while not w.done():
            a = rfx.act(w, net.act(w.obs_map(), R3.levels(w, "D3"), w.pos, rng)[0])
            _, ate = w.step(a)
            if ate:
                if last is not None:
                    gaps.append(w.t - last)
                last = w.t
    path.write_text(json.dumps({"seed": seed, "gaps": gaps, "median": float(np.median(gaps)), "machine": host()}))
    print("imi", seed, float(np.median(gaps)), flush=True)


def choose1():
    gaps = []
    for s in (101, 102, 103, 104):
        gaps += json.loads((OUT / "pilot" / f"imi_{s}.json").read_text())["gaps"]
    imi = float(np.median(gaps))
    out = {"IMI": imi, "Ds": int(max(10, round(imi))), "Dl": int(round(3 * imi)), "n_gaps": len(gaps)}
    (OUT / "pilot" / "delays.json").write_text(json.dumps(out, indent=1))
    print(out)


def pilot_harm(H, seed):
    path = OUT / "pilot" / f"harm_{int(H)}_{seed}.json"
    if path.exists():
        return
    dl = json.loads((OUT / "pilot" / "delays.json").read_text())
    net = home_brain(seed)
    w3r.configure("RM", seed)
    W.World = SickWorld
    RULE["kind"] = "NOW"
    SICK.update(on=True, new=True, D=dl["Dl"], H=float(H))
    lives = [test_life(net, ls) for ls in TEST_LANDS]
    path.write_text(json.dumps({"H": H, "seed": seed, "survival": float(np.mean([x["survived"] for x in lives])),
                                "met": float(np.mean([x["bites_p"] > 0 for x in lives])), "machine": host()}))
    print("harm", H, seed, flush=True)


def choose2():
    dl = json.loads((OUT / "pilot" / "delays.json").read_text())
    rows, ok = {}, []
    for H in (30, 60, 90):
        r = [json.loads((OUT / "pilot" / f"harm_{H}_{s}.json").read_text()) for s in (101, 102, 103, 104)]
        surv, met = float(np.mean([x["survival"] for x in r])), float(np.mean([x["met"] for x in r]))
        rows[H] = {"survival": surv, "met": met}
        print(f"H={H}: survival {surv:.3f}, poison eaten in {met:.3f} of lives")
        if surv >= 0.70 and met >= 0.50:
            ok.append(H)
    out = {**dl, "H": max(ok) if ok else None, "rows": rows, "pass": bool(ok)}
    (OUT / "pilot" / "choice.json").write_text(json.dumps(out, indent=1))
    print("choice:", out["H"], "PASS" if ok else "FAIL: back to the creator")


# ---------------------------------------------------------------- the adult phase (V2-27's loop) and the tests
def adult(arm, seed, steps=ADULT_STEPS, out=None):
    out = out or OUT / "adult"
    out.mkdir(parents=True, exist_ok=True)
    if (out / f"{arm}_{seed}.npz").exists():
        return
    net = home_brain(seed)
    configure(arm, seed, bumps=True)
    w3p.LEARN.update(on=True, net=net, rows=[], ys=[], balanced=True, steps=0)
    rng = np.random.default_rng([SEED0, seed, 7])
    total, life, bp, bs, t0, log = 0, 0, 0, 0, time.time(), []
    try:
        while total < steps:
            life += 1
            w = W.World(W.make_land(ADULT_LANDS + 1000 * seed + life), R3.regrowth())
            rfx = w3m.Reflex()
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
            bp += w.bites_p
            bs += w.bites_s
            if life % 50 == 0 or total >= steps:
                log.append({"step": total, "life": life, "bites_p": bp, "bites_s": bs, "seconds": round(time.time() - t0)})
                print(json.dumps(log[-1]), flush=True)
    finally:
        w3p.LEARN.update(on=False, net=None, rows=[], ys=[])
    np.savez(out / f"{arm}_{seed}.npz", **net.p)
    (out / f"trainlog_{arm}_{seed}.json").write_text(json.dumps({"log": log, "lives": life, "D": SICK["D"],
                                                                "H": SICK["H"], "machine": host()}))
    print("adult done", arm, seed, flush=True)
    return net


def load(arm, seed):
    net = MoveVIN6.__new__(MoveVIN6)
    with np.load(OUT / "adult" / f"{arm}_{seed}.npz") as z:
        net.p = {k: z[k].copy() for k in z.files}
    net.fixed_map, net.frozen = False, set()
    return net


def test(arm, seed):
    d = OUT / "test"
    d.mkdir(parents=True, exist_ok=True)
    path = d / f"{arm}_{seed}.json"
    if path.exists():
        return
    net = load(arm, seed)
    configure(arm, seed, bumps=False)
    lives = [test_life(net, ls) for ls in TEST_LANDS]
    SICK["on"] = False                                              # the both-safe copy of the same lands
    safe = [test_life(net, ls, safe_mode=True) for ls in TEST_LANDS]
    SICK.update(new=False)                                          # home world: no new foods
    home = [test_life(net, ls)["survived"] for ls in HOME_LANDS]
    SICK.update(on=True, new=True)
    path.write_text(json.dumps({"arm": arm, "seed": seed, "D": SICK["D"], "H": SICK["H"], "lives": lives,
                                "safe_passup_opp": sum(x["passup_opp"] for x in safe),
                                "safe_passup": sum(x["passup"] for x in safe),
                                "home_survival": float(np.mean(home)), "machine": host()}))
    print("test", arm, seed, flush=True)


def job(arm, seed):
    adult(arm, seed)
    test(arm, seed)
    print("job done", arm, seed, flush=True)


if __name__ == "__main__":
    a = sys.argv
    {"imi": lambda: pilot_imi(int(a[2])), "choose1": choose1, "harm": lambda: pilot_harm(float(a[2]), int(a[3])),
     "choose2": choose2, "job": lambda: job(a[2], int(a[3]))}[a[1]]()
